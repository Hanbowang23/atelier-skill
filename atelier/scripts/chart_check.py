"""Check linear chart marker geometry and numeric labels against source values."""
import argparse
from math import isfinite
import json
from pathlib import Path
import sys

def number(x):
    if type(x) not in (int,float) or not isfinite(x):
        raise ValueError("Values must be finite numbers")
    return x

def check(spec):
    # Two real ticks in the same coordinate space as each measured point.
    (v0,p0),(v1,p1)=spec["ticks"]
    for x in (v0,p0,v1,p1):
        number(x)
    tolerance=number(spec["pixelTolerance"])
    rounding=number(spec.get("labelTolerance",0))
    if v0==v1 or p0==p1 or min(tolerance,rounding)<0:
        raise ValueError("Ticks must differ and tolerances cannot be negative")
    expected=spec["source"]
    points=spec["measured"]
    if not isinstance(expected,dict) or not expected or not isinstance(points,dict):
        raise ValueError("Supply nonempty source and measured objects with unique IDs")
    out=[]
    for name in sorted(set(expected)|set(points)):
        issues=[]
        if name not in expected or name not in points:
            out.append(dict(id=name,issues=["missing" if name in expected else "extra"]))
            continue
        value=number(expected[name])
        point=points[name]
        px=number(point["position"])
        target=number(p0+(value-v0)*(p1-p0)/(v1-v0))
        actual=number(v0+(px-p0)*(v1-v0)/(p1-p0))
        if abs(target-px)>tolerance+1e-9:
            issues.append("position")
        if point.get("label") is None:
            issues.append("label-unverified")
        elif abs(number(point["label"])-value)>rounding+1e-12:
            issues.append("label")
        out.append(dict(id=name,source=value,plotted=round(actual,6),
                        deltaPx=round(px-target,4),issues=issues))
    return dict(ok=not any(x["issues"] for x in out),points=out)

def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):
        raise ValueError("Duplicate ID or field")
    return obj

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",help="spec.json or - for stdin")
    src=p.parse_args().input
    try:
        raw=sys.stdin.read() if src=="-" else Path(src).read_text(encoding="utf-8")
        result=check(json.loads(raw,object_pairs_hook=unique))
    except (KeyError,TypeError,ValueError,OSError,OverflowError) as error:
        p.error(str(error))
    print(json.dumps(result,ensure_ascii=False))
    sys.exit(0 if result["ok"] else 1)
