# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Replay physically relevant candidate pairs without another whole broad screen."""
import sys
import json
from pathlib import Path
import author as a
from topology import decode_geometry
from crossings import surface_pair_screen

def verify_pair(folder,names):
    u,f=decode_geometry(folder/(names[0]+'.10d'))
    v,g=decode_geometry(folder/(names[1]+'.10d'))
    all_p=u+v
    all_f=f+[tuple(i+len(u) for i in t) for t in g]
    weld={}
    ids=[weld.setdefault(p,len(weld)) for p in all_p]
    screen=surface_pair_screen(list(weld),[tuple(ids[i] for i in t) for t in all_f],report_limit=500)
    hit=[tuple(1000*sum(v[j] for t in e['triangleVertices'] for v in t)/6 for j in range(3)) for e in screen['firstCrossings']]
    return {'sites':names,'crossings':screen['crossingPairs'],'boundsCentresMm':
            [[round(fn(r[i] for r in hit),3) for i in range(3)] for fn in (min,max)] if hit else []}

if __name__=='__main__':
    directory=a.HERE/sys.argv[1]/'export/constituents'
    start=json.loads((a.HERE/sys.argv[2]).read_bytes())
    observations=[]
    for x in start['cohorts']:
        names=x['constituents']
        if any('recess' in k or 'bursa' in k for k in names):continue
        evidence=verify_pair(directory,names)
        print(evidence,flush=True)
        observations.append(evidence)
    a.save(a.HERE/sys.argv[3],{'observations':observations})
