# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Inspect exact source shells and classify nonadjacent contacts by anatomical part."""
from pathlib import Path
from collections import Counter
import sys
import author as a
import profiles as p
import cavities as c
from topology import decode_geometry,inspect_leaf
from crossings import surface_pair_screen

def review(path,folder=None):
    points,faces=decode_geometry(path)
    welding={}
    indices=[welding.setdefault(v,len(welding)) for v in points]
    screen=surface_pair_screen(list(welding),[tuple(indices[i] for i in f) for f in faces],report_limit=25000)
    groups=[]
    if folder:
        for side in ('right','left'):
            merged=(folder/'constituents'/(side+'-continuous-soleus-achilles.10d'))
            if merged.exists(): groups.extend([side+'-continuous-soleus-achilles']*inspect_leaf(merged)['meshTriangles'])
            for key in p.PARTS:
                if str(folder.parent.name) in ('mounted-j','mounted-k','mounted-l','mounted-m','mounted-n') and p.PARTS[key][0]=='skeletal-landmark':continue
                if merged.exists() and key in ('soleus','achilles-tendon'):continue
                leaf=folder/'constituents'/(side+'-'+key+'.10d')
                size=inspect_leaf(leaf)['meshTriangles']
                groups.extend([side+'-'+key]*size)
            for key in c.BURSAE:
                groups.extend([side+'-'+key+'-wall']*352+[side+'-'+key+'-lumen']*352)
        assert len(groups)==len(faces),(len(groups),len(faces))
    cohorts=Counter()
    for r in screen['firstCrossings']:
        i,j=r['triangles']
        if folder:
            pair=tuple(sorted((groups[i],groups[j])))
            cohorts[pair]+=1
            r['constituents']=pair
    return {'source':a.pin(path),'topology':inspect_leaf(path),
            'properCrossingCount':screen['crossingPairs'],'screenedPairs':screen['testedPairs'],
            'cohorts':[{'constituents':k,'count':v} for k,v in cohorts.most_common()],
            'firstCoordinates':screen['firstCrossings'][:45]}

if __name__=='__main__':
    path=Path(sys.argv[1]).resolve(); parent=path.parent if len(sys.argv)>3 else None
    result=review(path,parent)
    out=a.HERE/sys.argv[2];a.save(out,result)
    print(result['properCrossingCount'],result['screenedPairs'],result['cohorts'][:15],flush=True)
