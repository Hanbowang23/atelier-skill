"""Build an offline paired ballot and compare prior predictions with a human ballot."""
import argparse
import base64
import collections
import hashlib
import json
import io
from pathlib import Path
import secrets

def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",",":")).encode()

def preview(root, filename):
    path=(root/filename).resolve()
    require(path.is_relative_to(root) and path.is_file(), "Images must be inside the manifest directory")
    raw=path.read_bytes()
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        kind="png"
    elif raw.startswith(b"\xff\xd8\xff"):
        kind="jpeg"
    elif raw.startswith(b"RIFF") and raw[8:12]==b"WEBP":
        kind="webp"
    else:
        raise ValueError("Use PNG, JPEG or WebP images")
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise ValueError("Install Pillow before preparing a ballot") from exc
    try:
        with Image.open(io.BytesIO(raw), formats=[kind.upper()]) as img:
            img.verify()
        with Image.open(io.BytesIO(raw), formats=[kind.upper()]) as img:
            require(not getattr(img,"is_animated",False),"Use a static image")
            img.load()
            size=ImageOps.exif_transpose(img).size
    except (OSError,SyntaxError,ValueError,Image.DecompressionBombError) as exc:
        raise ValueError(f"Could not fully decode image {filename}") from exc
    return size, digest(raw), "data:image/"+kind+";base64,"+base64.b64encode(raw).decode()

def check(doc):
    items=doc["items"]
    require(isinstance(items,list) and len(items)>0,"Provide at least one pair")
    require(len({r["id"] for r in items})==len(items),"Duplicate pair ID")
    for row in items:
        require(all(isinstance(row[k],str) and row[k].strip() for k in ("id","block","A","B")),
                "Provide an ID, block and both images")
        require(set(row["calls"])==set(items[0]["calls"]) and isinstance(row["calls"],dict),
                "Use the same prediction methods for every pair")
        require(all(c in ("A","B","?") for c in row["calls"].values()),"Predictions must be A, B or ?")
    return items

def prepare(src, target):
    doc=json.loads(src.read_text(encoding="utf-8"))
    rows=check(doc)
    rng=secrets.SystemRandom()
    blocks=collections.defaultdict(list)
    images={}
    for row in rows:
        blocks[row["block"]].append(row)
        sizes=set()
        for side in "AB":
            size,h,uri=preview(src.resolve().parent,row[side])
            sizes.add(size)
            row[side]=h
            images[h]=uri
        require(len(sizes)==1,"Both images in a pair must have the same dimensions")
        require(row["A"]!=row["B"],"Both images in the pair are identical")
    # Balance sides within each block and across all odd-sized blocks.
    odd=rng.choice([0,1])
    for group in blocks.values():
        rng.shuffle(group)
        n=len(group)
        for i,row in enumerate(group):
            row["left"]="AB"[(i+odd)%2]
        odd=(odd+n)%2
    rng.shuffle(rows)
    doc["salt"]=secrets.token_hex(16)
    payload=encode(doc)
    seal=digest(payload)
    display=[[images[r[r["left"]]],images[r["B" if r["left"]=="A" else "A"]]] for r in rows]
    html=(Path(__file__).resolve().parents[1]/"assets"/"review.html").read_text(encoding="utf-8")
    require(html.count("__ART__")==1 and html.count("__SEAL__")==1,"Missing ballot template marker")
    target.mkdir(mode=0o700,exist_ok=False)
    (target/"lock.json").write_bytes(payload)
    (target/"review.html").write_text(html.replace("__ART__",json.dumps(display))
                                          .replace("__SEAL__",seal),encoding="utf-8")
    print(json.dumps({"seal":seal,"items":len(rows)},ensure_ascii=False))

def evaluate(doc,answers):
    rows=check(doc)
    require(len(answers)==len(rows) and all(c in "LRTBN-" for c in answers),"Check the full answer code")
    votes=[]
    for row,c in zip(rows,answers):
        left=row["left"]
        right="A" if left=="B" else "B"
        votes.append({"L":left,"R":right,"B":"both","T":"neutral","N":"neither","-":"skip"}[c])
    stats={}
    for name in rows[0]["calls"]:
        table=collections.Counter()
        for row,v in zip(rows,votes):
            call=row["calls"][name]
            if v in ("A","B"):
                table["abstain" if call=="?" else "hit" if call==v else "miss"]+=1
        stats[name]={k:table[k] for k in ("hit","miss","abstain")}
    paired={}
    keys=list(stats)
    for i,a in enumerate(keys):
        for b in keys[i+1:]:
            t=collections.Counter()
            for row,v in zip(rows,votes):
                ca,cb=row["calls"][a],row["calls"][b]
                if v in ("A","B") and "?" not in (ca,cb):
                    t["both" if ca==v==cb else "first" if ca==v else "second" if cb==v else "neither"]+=1
            paired[json.dumps([a,b],ensure_ascii=False)]=dict(t)
    return {"totals":dict(collections.Counter(votes)), "positions":dict(collections.Counter(answers)),
            "methods":stats, "paired":paired, "votes":dict(zip([r["id"] for r in rows],votes))}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    q=sub.add_parser("prepare")
    q.add_argument("manifest",type=Path)
    q.add_argument("new_folder",type=Path)
    q=sub.add_parser("score")
    q.add_argument("lock",type=Path)
    q.add_argument("code")
    args=p.parse_args()
    try:
        if args.action=="prepare":
            prepare(args.manifest,args.new_folder)
        else:
            payload=args.lock.read_bytes()
            seal,answers=args.code.strip().split(".")
            require(secrets.compare_digest(seal,digest(payload)), "The code does not match this ballot")
            result=evaluate(json.loads(payload),answers)
            print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,OSError) as ex:
        p.error(str(ex))

if __name__=="__main__":
    main()
