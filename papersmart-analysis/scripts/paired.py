"""Descriptive comparisons only. Pair CSV headers: group,baseline,comparison. IDs must match the data key exactly."""
import csv,json,hashlib,math,argparse
from pathlib import Path

def compare(data,pairs,key,value):
    def rows(p):
        with p.open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    scores={}
    for r in rows(data):
        k=r[key]
        if not k or k in scores or not math.isfinite(float(r[value])):
            raise ValueError('invalid/duplicate data: '+str(k))
        scores[k]=float(r[value])
    result=[]
    seen=set()
    for r in rows(pairs):
        g,b,c=(r[k] for k in ('group','baseline','comparison'))
        if not g or b==c or (b,c) in seen or (c,b) in seen:
            raise ValueError('invalid or duplicated comparison')
        seen.add((b,c))
        result.append(dict(group=g,baseline=b,comparison=c,delta=scores[c]-scores[b]))
    if not result:raise ValueError('empty pairing')
    return dict(input_sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in (data,pairs)],
                metric=value,n=len(result),groups=len({r['group'] for r in result}),
                higher=sum(r['delta']>0 for r in result),ties=sum(r['delta']==0 for r in result),
                unused=sorted(set(scores)-{x for pair in seen for x in pair}),rows=result)
if __name__=='__main__':
    c=argparse.ArgumentParser(description=__doc__)
    for k in ('data','pairs'):c.add_argument(k,type=Path)
    for k in ('key','value'):c.add_argument('--'+k,required=True)
    a=c.parse_args()
    print(json.dumps(compare(**vars(a)),ensure_ascii=False,indent=2))
