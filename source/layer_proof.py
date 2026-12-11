# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Measured plantar-depth anatomy from the partitioned native constituent meshes."""
from pathlib import Path
from statistics import median
import sys
import author as a
import profiles as p
from topology import decode_geometry

GROUPS=['fascia','plantar-1','plantar-2','plantar-3','plantar-4','dorsal']
SITES=(.096,.104,.113,.123)

def crossing_y(geometry,z):
    points,faces=geometry
    values=[]
    for face in faces:
        tri=[points[i] for i in face]
        if max(p[2] for p in tri)<=z or min(p[2] for p in tri)>z:continue
        for p,q in zip(tri,tri[1:]+tri[:1]):
            if (p[2]<z)==(q[2]<z):continue
            t=(z-p[2])/(q[2]-p[2])
            values.append(p[1]+t*(q[1]-p[1]))
    return values

if __name__=='__main__':
    root=a.HERE/sys.argv[1]/'export/constituents'
    result={}
    for side in ('right','left'):
        records={}
        for group in GROUPS:
            parts=[name for name,(g,*_) in p.PARTS.items() if g==group and (group!='fascia' or name.startswith('plantar-aponeurosis'))]
            meshes={name:decode_geometry(root/(side+'-'+name+'.10d')) for name in parts}
            levels={}
            for z in SITES:
                sampled={n:crossing_y(mesh,z) for n,mesh in meshes.items()}
                stream=[d for data in sampled.values() for d in data]
                if stream:levels[z]={'medianMetres':median(stream),'minimumMetres':min(stream),'maximumMetres':max(stream),
                                    'nativeSurfaceIntersectionMembers':[k for k,row in sampled.items() if row]}
            records[group]={'physicalPartNames':parts,'measuredDorsoplantarDepths':levels}
        for z in SITES:
            medians=[records[g]['measuredDorsoplantarDepths'][z]['medianMetres'] for g in GROUPS]
            assert medians==sorted(medians),(side,z,medians)
        result[side]=records
    a.save(a.HERE/sys.argv[2],{'planesAnteriorZMetres':SITES,'sideMeasurements':result,
                'scope':'Positive Y ascends from plantar fascia through anatomical muscle layer medians to the dorsal intrinsic muscles. Each depth is replayed against native triangles; overlapping aggregate depth ranges can occur away from the same transverse seat.'})
