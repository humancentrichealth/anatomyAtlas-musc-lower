# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Bind existing measured gait mechanics to exact shared-vertex pose renderings."""
import json
import author as a
from shading_registration import canonical_faces
from topology import inspect_leaf

if __name__=='__main__':
    source=a.HERE/'gait-m-native'
    target=a.HERE/'gait-n-native'
    receipt=source/'pose-receipt.json'
    observed=json.loads(receipt.read_bytes())
    for key in ('reference','gait-swing'):
        before=source/'export'/(key+'.10d')
        after=target/'export'/(key+'.10d')
        assert canonical_faces(before)==canonical_faces(after)
        assert inspect_leaf(after)['meshVertices']<=262144
        observed['nativeMeshFiles'][key]=a.pin(after)
    observed['identicalPhysicalMotionProof']=a.pin(receipt)
    observed['exactGeometryInBothIndexingModes']=True
    a.save(target/'pose-receipt.json',observed)
