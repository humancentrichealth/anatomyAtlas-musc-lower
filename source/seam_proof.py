# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Exact native topology proof at the soleus–Achilles musculotendinous seam."""
from pathlib import Path
from math import dist
from collections import Counter
import sys
import author as a
from topology import decode_geometry

def boundary_mesh(leaf):
    vertices,faces=decode_geometry(leaf)
    return vertices,[tuple(vertices[i] for i in f) for f in faces]

def close(p,q,tol=2.8e-5):return dist(p,q)<=tol

def measure(folder):
    records={}
    for side in ('right','left'):
        folder=Path(folder)
        source=folder/(side+'-soleus.10d')
        tendon=folder/(side+'-achilles-tendon.10d')
        merged=folder/(side+'-continuous-soleus-achilles.10d')
        sv,sf=boundary_mesh(source);tv,tf=boundary_mesh(tendon);mv,mf=boundary_mesh(merged)
        # No caps from isolated optical leaves become interior overlapping faces.
        identity={p:q for p in set(sv) if .209<p[1]<.235 for q in set(tv)
                  if .209<q[1]<.235 and close(p,q)}
        assert len(identity)==13,(side,len(identity))
        rim=[p for p in identity if any(close(p,q) for q in mv)]
        assert len(rim)==12,(side,len(rim))
        correspond={p:min(mv,key=lambda z:dist(p,z)) for p in rim}
        assert max(dist(a,b) for a,b in correspond.items())<2.8e-5
        ids=set(correspond.values())
        edges=Counter(tuple(sorted((u,v))) for t in mf for u,v in zip(t,t[1:]+t[:1]) if u in ids and v in ids)
        assert len(edges)==12 and all(n==2 for n in edges.values()),(side,edges)
        records[side]={'soleusRegionalLeaf':a.pin(source),'achillesRegionalLeaf':a.pin(tendon),'continuousMusculotendinousLeaf':a.pin(merged),
                'sameFrameSeamVertexCount':len(rim),'weldedSeamEdgeCount':len(edges),'allSeamEdgesHaveTwoFaces':True,
                'maxNativeRegistrationDeviationMetres':max(dist(x,y) for x,y in correspond.items()),
                'seamMeanYMetres':sum(q[1] for q in rim)/len(rim)}
    return records

if __name__=='__main__':
    a.save(a.HERE/sys.argv[2],{'sides':measure(a.HERE/sys.argv[1]/'export/constituents')})
