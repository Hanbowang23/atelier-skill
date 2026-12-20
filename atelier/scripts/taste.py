"""Retrieve evidence, not a style prescription. Python 3.10+, offline."""
import argparse
import json
import re
import unicodedata
from pathlib import Path

# Candidate expansion only. Never infer sentiment or transfer a preference from an alias.
FAMILIES = [
    ("海报", "演出主视觉", "活动主视觉", "poster", "招贴"),
    ("界面", "用户界面", "应用界面", "ui", "interface"),
    ("仪表盘", "监控大屏", "数据面板", "dashboard"),
    ("图书", "书籍", "书封", "封面设计"),
    ("包装", "包装设计", "packaging"),
    ("编辑设计", "杂志版式", "刊物"),
]
CHOICES = {"like":"support", "dislike":"counter", "A":"pair", "B":"pair",
           "both":"both", "neither":"neither", "neutral":"neutral", "project":"context"}
STRENGTH = {"高":3,"high":3,"中":2,"medium":2,"低":1,"low":1}

def norm(value):
    return " ".join(unicodedata.normalize("NFKC",str(value)).casefold().split())

def load(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data,dict) or data.get("schema") != 1 or not isinstance(data.get("records"),list):
        raise ValueError("需要 schema 1 档案")
    ids = set()
    for r in data["records"]:
        if not isinstance(r,dict) or not isinstance(r.get("id"),str) or not r["id"].strip() or r["id"] in ids:
            raise ValueError("编号缺失或重复")
        if not isinstance(r.get("scene"),str) or r.get("choice") not in CHOICES:
            raise ValueError("检查记录的场景与选择")
        ids.add(r["id"])
    return data

def validate_studio(data):
    """The offline editor needs a fuller record than read-only search."""
    if type(data["schema"]) is not int or type(data.get("revision")) is not int or not 0 <= data["revision"] < 2**53 - 1:
        raise ValueError("schema 或 revision 不符合手册格式")
    if "profileId" in data and (not isinstance(data["profileId"],str) or not data["profileId"].strip()):
        raise ValueError("profileId 应为非空字符串")
    for r in data["records"]:
        for k in ("title","reason","hypothesis","source","tags","image","imageB"):
            v=r.get(k)
            if k=="tags":
                ok=isinstance(v,list) and all(isinstance(item,str) for item in v)
            elif k in ("image","imageB"):
                ok=v is None or isinstance(v,str) and (not v or re.match(r"^data:image/(jpeg|png|webp);base64,",v))
            elif k=="source":
                ok=isinstance(v,(str,dict))
            else:
                ok=isinstance(v,str)
            if not ok:
                raise ValueError(f"手册记录 {r['id']} 缺失或不支持字段 {k}")

def without_images(value):
    if isinstance(value,list):
        return [without_images(v) for v in value]
    if isinstance(value,dict):
        return {k:without_images(v) for k,v in value.items()
                if k.casefold() not in {"image","imageb","preview","thumbnail","base64","images"}}
    if isinstance(value,str) and value.lstrip().casefold().startswith("data:"):
        return "[omitted]"
    return value

def identifiers(obj):
    """Exact identifiers, including paired candidates and structured references."""
    if isinstance(obj,dict):
        for key in ("id","source","family","projectId","pair","A","B","assetId","workId","fileId","library_file_id","file_id","url"):
            if key in obj:
                yield from identifiers(obj[key])
    elif isinstance(obj,list):
        for value in obj:
            yield from identifiers(value)
    elif isinstance(obj,(str,int)) and norm(obj):
        yield norm(obj)

def protected(obj):
    if isinstance(obj,list):
        return any(map(protected,obj))
    if not isinstance(obj,dict):
        return False
    if any(obj.get(k) for k in ("excluded","holdout","revoked")):
        return True
    return any(protected(obj[k]) for k in ("pair","A","B","source") if k in obj)

def find(data,scene,terms,aliases=(),exclude=(),limit=3):
    exact=norm(scene)
    family={norm(a) for a in aliases}
    for group in FAMILIES:
        if exact in group:
            family.update(group)
    excluded={norm(x) for x in exclude if norm(x)}
    query={norm(x) for x in terms if norm(x)}
    # Block all linked variants, even if a source is reached through a pair.
    links={}
    for r in data["records"]:
        key=norm(r["id"])
        for ident in identifiers(r):
            links.setdefault(ident,set()).add(key)
            links.setdefault(key,set()).add(ident)
        if protected(r):
            excluded.add(key)
    pending=list(excluded)
    while pending:
        for linked in links.get(pending.pop(),()):
            if linked not in excluded:
                excluded.add(linked)
                pending.append(linked)
    groups={}
    for r in data["records"]:
        if protected(r) or not excluded.isdisjoint(identifiers(r)):
            continue
        where=norm(r["scene"])
        affinity=2 if where==exact else 1 if where in family else 0
        if not query and not affinity:
            continue
        # Do not retrieve on inferred hypotheses, arbitrary metadata, IDs, or links.
        hay=norm(" ".join(str(r.get(k,"")) for k in ("title","reason","tags","observations")))
        hits=sorted(x for x in query if x in hay)
        if query and not hits:
            continue
        group=CHOICES[r["choice"]]
        score=(len(hits), bool(str(r.get("reason","")).strip()),
               STRENGTH.get(norm(r.get("strength","")),0), affinity,
               norm(r.get("date","")))
        groups.setdefault(group,[]).append((score,r["id"],r,hits))
    out={}
    for key,entries in sorted(groups.items()):
        entries.sort(key=lambda v:v[1])
        entries.sort(key=lambda v:v[0], reverse=True)
        out[key]=[dict(record=without_images(r), matched=hits,
                       sceneMatch=("cross","related","exact")[score[3]])
                  for score,_,r,hits in entries[:limit or None]]
    return out

def evidence(groups):
    """Compact observations for a fresh judgment. Preserve scope and attribution."""
    fields=("id","scene","title","choice","reason","scope","date","displayOrder")
    for entries in groups.values():
        for row in entries:
            r=row["record"]
            facts={k:r[k] for k in fields if k in r}
            for k in ("source","pair"):
                if k in r:
                    facts[k]=reference(r[k])
            row["record"]=facts
    return groups

def reference(value):
    if isinstance(value,dict):
        return {k:reference(v) for k,v in value.items()
                if k in ("id","source","A","B","fileId","assetId","workId","library_file_id","file_id","url")}
    if isinstance(value,list):
        return [reference(v) for v in value]
    return value

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action", required=True)
    q=sub.add_parser("find")
    q.add_argument("profile",type=Path)
    q.add_argument("scene")
    q.add_argument("terms",nargs="*")
    q.add_argument("--alias",action="append",default=[])
    q.add_argument("--exclude",action="append",default=[])
    q.add_argument("--limit",type=int,default=3,help="per group, 0 for all")
    output=q.add_mutually_exclusive_group()
    output.add_argument("--grouped",action="store_true")
    output.add_argument("--evidence",action="store_true",help="按选择分组，只取原始反馈和出处")
    b=sub.add_parser("build")
    b.add_argument("profile",type=Path)
    b.add_argument("output",type=Path)
    args=p.parse_args()
    try:
        data=load(args.profile)
        if args.action=="find":
            if args.limit<0 or not norm(args.scene):
                p.error("场景不能为空，条数不能为负")
            result=find(data,args.scene,args.terms,args.alias,args.exclude,args.limit)
            if args.evidence:
                result=evidence(result)
            if args.grouped or args.evidence:
                print(json.dumps(result,ensure_ascii=False))
            else:
                for group in ("support","pair","counter","both","neither","context","neutral"):
                    for row in result.get(group,[]):
                        print(json.dumps(row["record"],ensure_ascii=False))
        else:
            validate_studio(data)
            template=(Path(__file__).resolve().parents[1]/"assets"/"studio.html").read_text(encoding="utf-8")
            marker='{"schema":1,"revision":0,"records":[]}'
            if template.count(marker)!=1:
                raise ValueError("预填入口缺失")
            content=json.dumps(data,ensure_ascii=False,allow_nan=False).replace("<",r"\u003c")
            with args.output.open("x",encoding="utf-8") as output:
                output.write(template.replace(marker,content,1))
    except (ValueError,OSError,TypeError) as ex:
        p.error(str(ex))

if __name__=="__main__":
    main()
