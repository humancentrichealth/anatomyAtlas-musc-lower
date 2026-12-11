# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Prove that native smooth indexing preserves every geometric face of validated M."""
from collections import Counter
from pathlib import Path
import json
import author as a
from topology import decode_geometry,inspect_leaf

def canonical_faces(leaf):
    vertices,faces=decode_geometry(leaf)
    def cycle(t):
        values=tuple(vertices[i] for i in t)
        return min(values,values[1:]+values[:1],values[2:]+values[:2])
    return Counter(cycle(t) for t in faces)

if __name__=='__main__':
    before=a.HERE/'mounted-m/export/mounted.10d'
    after=a.HERE/'mounted-n/export/mounted.10d'
    prior=a.HERE/'mounted-m-topology.json'
    proof=json.loads(prior.read_bytes())
    m=inspect_leaf(before); n=inspect_leaf(after)
    assert proof['source']['sha256']==a.pin(before)['sha256'] and proof['properCrossingCount']==0
    assert canonical_faces(before)==canonical_faces(after),"Native shading change altered exact directed faces"
    assert m['meshTriangles']==n['meshTriangles'] and n['meshVertices']<=262144
    facts=proof.copy()
    facts.update({'source':a.pin(after),'topology':n,'identicalDirectedTriangleMultiset':True,
                  'nativeSharedVertexIndexing':{'sourceVertices':m['meshVertices'],'runtimeVertices':n['meshVertices']},
                  'sameGeometryProof':a.pin(prior)})
    a.save(a.HERE/'mounted-n-topology.json',facts)
    print(n['meshTriangles'],m['meshVertices'],n['meshVertices'],flush=True)
