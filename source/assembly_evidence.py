# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from collections import defaultdict
from itertools import product
from math import floor,dist
import author as a
from topology import decode_geometry

def match_visual(combined,components,shared_seams=False):
    decoded,original_faces=decode_geometry(combined)
    # Material-aware compilation may duplicate positions for flat shading.
    ids={}
    for p in decoded:
        ids.setdefault(p,len(ids))
    verts=list(ids)
    faces=[tuple(ids[decoded[i]] for i in f) for f in original_faces]
    # Position quantization bounds are computed independently for the combined
    # native member and each retained standalone member.
    quantum=lambda vs:sum(((max(v[i] for v in vs)-min(v[i] for v in vs))/65535)**2 for i in range(3))**.5
    whole_quantum=quantum(verts)
    cell=2.e-5
    def bucket(p):
        return tuple(floor(x/cell) for x in p)
    grid=defaultdict(list)
    for i,p in enumerate(verts):grid[bucket(p)].append(i)
    surface={tuple(sorted(f)) for f in faces}
    offsets=tuple(product((-1,0,1),repeat=3))
    reports={}
    for name,asset in components.items():
        v,t=decode_geometry(asset);tolerance=whole_quantum+quantum(v)+1.e-7
        lookup=[]
        for p in v:
            key=bucket(p)
            candidates=[i for delta in offsets for i in grid[tuple(x+y for x,y in zip(key,delta))]]
            if not candidates:
                lookup.append((None,float('inf'))); continue
            i=min(candidates,key=lambda j:dist(p,verts[j]))
            lookup.append((i,dist(p,verts[i])))
        kept=0
        ignored=0
        for tri in t:
            matched=[lookup[i][0] for i in tri]
            if all(i is not None for i in matched) and all(lookup[i][1]<=tolerance for i in tri) and tuple(sorted(matched)) in surface:
                kept+=1
            elif shared_seams and (name.endswith('-soleus') or name.endswith('-achilles-tendon')):
                ys=[v[i][1] for i in tri]
                if max(ys)<.235 and min(ys)>.209:ignored+=1
        assert kept+ignored==len(t),(name,kept,ignored,len(t))
        if ignored:assert ignored==12,(name,ignored)
        reports[name]={'nativeSource':a.pin(asset),'sourceTriangleCount':len(t),
                      'matchedCombinedTriangles':kept,'intentionalIndependentSeamCapTriangles':ignored,'maximumMatchedVertexDeviationMetres':max(d for _,d in lookup if d<=tolerance),
                      'combinedCoordinateEncodingBoundMetres':tolerance}
    return reports

