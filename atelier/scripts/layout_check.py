"""Read-only layout probes for an authorized, already open Playwright page."""
PROBE = r"""async () => {
 await document.fonts.ready;
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 const all=Array.from(document.querySelectorAll('*')), boxes=[], findings=[], fonts=[], layers=[], samples=[];
 const issue=(problem,node,extra={})=>findings.push({problem,node,...extra});
 if(document.documentElement.scrollWidth>innerWidth+1) issue('page-overflow',0);
 // Estimate vertical ink bounds only for simple, untransformed Latin text.
 // Complex shaping and oversized line boxes still need a visual check.
 const pen=document.createElement('canvas').getContext('2d');
 function bounds(r,s,n,el,single){
   if(!single||!pen||!/^[ -~]+$/.test(n.data)||s.writingMode!=='horizontal-tb'||
      s.textTransform!=='none'||s.textShadow!=='none'||s.webkitTextStrokeWidth!=='0px')return r;
   for(let a=el;a;a=a.parentElement){
     const c=getComputedStyle(a);
     if(c.transform!=='none'||c.rotate!=='none'||c.scale!=='none')return r;
   }
   pen.font=[s.fontStyle,s.fontWeight,s.fontSize,s.fontFamily].join(' ');
   const m=pen.measureText(n.data.trim());
   if(!(m.actualBoundingBoxAscent>0)||!Number.isFinite(m.fontBoundingBoxAscent)||
      Math.abs(r.height-m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)>2)return r;
   const base=r.top+m.fontBoundingBoxAscent;
   return {top:base-m.actualBoundingBoxAscent-1,bottom:base+m.actualBoundingBoxDescent+1};
 }
 function invisible(el){
   for(let p=el;p;p=p.parentElement)if(getComputedStyle(p).opacity==='0')return true;
   return false;
 }
 function painted(el,s){
   return s.backgroundImage!=='none'||!['rgba(0, 0, 0, 0)','transparent'].includes(s.backgroundColor)||
     el.matches('img,video,canvas,svg,path,rect');
 }
 all.forEach((el,i)=>{
   const css=getComputedStyle(el);
   if(css.visibility!=='visible'||css.display==='none'||invisible(el))return;
   if(css.pointerEvents==='none' && painted(el,css))layers.push([i,el.getBoundingClientRect()]);
   if(el.matches('img')&&(!el.complete||!el.naturalWidth))issue('image',i);
   if(el.hasAttribute('data-font'))fonts.push([i,el.dataset.font]);
   for(const n of el.childNodes){
     if(n.nodeType!==3||!n.data.trim())continue;
     const range=document.createRange(); range.selectNodeContents(n);
     const lines=[...range.getClientRects()].filter(r=>r.width&&r.height);
     if(!lines.length)continue;
     if(n.data.includes('\uFFFD'))issue('replacement',i);
     if(lines.length>1 && lines.at(-1).width<=parseFloat(css.fontSize)*1.1 &&
        lines.at(-1).top>lines[0].top && /[\u4e00-\u9fff]$/.test(n.data.trim()))
       issue('review-orphan',i);
     for(const r of lines){
       boxes.push({r,i,ink:bounds(r,css,n,el,lines.length===1)});
       if(r.left < -1 || r.right > innerWidth+1)issue('viewport',i);
       for(let p=el;p;p=p.parentElement){
         const s=getComputedStyle(p), b=p.getBoundingClientRect();
         if((['clip','hidden'].includes(s.overflowX)&&(r.left<b.left-1||r.right>b.right+1))||
            (['clip','hidden'].includes(s.overflowY)&&(r.top<b.top-1||r.bottom>b.bottom+1))){
           issue('clip',i,{ancestor:all.indexOf(p)});break;
         }
       }
       const x=(r.left+r.right)/2,y=(r.top+r.bottom)/2;
       const top=document.elementFromPoint(x,y);
       if(top&&top!==el&&!top.contains(el)&&!el.contains(top)&&css.pointerEvents!=='none'){
         const control=el.closest('button,a[href],input,textarea,select,[role=button],[tabindex]');
         if(control&&!control.contains(top))issue('review-hit-target',i,{other:all.indexOf(top)});
         if(!invisible(top)&&painted(top,getComputedStyle(top)))
           issue('review-cover',i,{other:all.indexOf(top)});
       }
     }
   }
 });
 boxes.sort((a,b)=>a.r.top-b.r.top);
 for(let k=0;k<boxes.length;k++){
   const {r,i,ink}=boxes[k];
   for(let j=k+1;j<boxes.length&&boxes[j].r.top<r.bottom-1;j++){
     const b=boxes[j], dx=Math.min(r.right,b.r.right)-Math.max(r.left,b.r.left);
     const dy=Math.min(ink.bottom,b.ink.bottom)-Math.max(ink.top,b.ink.top);
     if(dx>1&&dy>1)issue('review-overlap',i,{other:b.i,width:Math.round(dx)});
   }
 }
 // A noninteractive layer is invisible to elementFromPoint. Confirm paint order via CDP.
 for(const {r,i} of boxes){
   const y=Math.floor((r.top+r.bottom)/2);
   if(y<0||y>=innerHeight)continue;
   for(const t of [.2,.5,.8]){
     const x=Math.floor(r.left+t*r.width);
     if(x<0||x>=innerWidth)continue;
     const hits=layers.filter(([j,b])=>x>=b.left&&x<b.right&&y>=b.top&&y<b.bottom&&
       !all[j].contains(all[i])&&!all[i].contains(all[j])).map(([j])=>j);
     if(hits.length)samples.push([i,x,y,hits]);
   }
 }
 return {findings,fonts,samples,lines:boxes.length};
}"""

def inspect(page):
    result = page.evaluate(PROBE)
    if not result["lines"]:
        result["findings"].append({"problem":"no-text-to-check"})
    targets = result.pop("fonts")
    result["actual_fonts"] = {}
    samples = result.pop("samples")
    if not targets and not samples:
        return result
    session = None
    try:
        session = page.context.new_cdp_session(page)
        send = session.send
        send("DOM.enable")
        send("CSS.enable")
        root = send("DOM.getDocument")["root"]["nodeId"]
        nodes = send("DOM.querySelectorAll", {"nodeId": root, "selector": "*"})["nodeIds"]
        seen = set()
        for i, x, y, hits in samples:
            if i in seen:
                continue
            hit = send("DOM.getNodeForLocation", {"x":x,"y":y,"ignorePointerEventsNone":True})
            if "nodeId" not in hit:
                result["findings"].append({"problem":"cover-unverified","node":i})
                seen.add(i)
            for j in hits:
                if nodes[j] == hit.get("nodeId"):
                    result["findings"].append({"problem":"review-cover","node":i,"other":j})
                    seen.add(i)
                    break
        for i, allowed in targets:
            names = sorted({f["familyName"] for f in send("CSS.getPlatformFontsForNode",
                            {"nodeId":nodes[i]})["fonts"] if f["glyphCount"]})
            result["actual_fonts"][i] = names
            if not names or set(names)-set(map(str.strip,allowed.split("|"))):
                result["findings"].append({"problem":"font" if names else "font-unverified","node":i})
    except Exception as error:
        for kind, needed in (("font",targets),("cover",samples)):
            if needed:
                result["findings"].append({"problem":kind+"-unverified","reason":type(error).__name__})
    finally:
        if session:
            session.detach()
    return result
