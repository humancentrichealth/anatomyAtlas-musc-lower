# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Generate separated anatomical loft sections using a conservative sampled medial partition."""
from collections import defaultdict
from math import ceil,cos,pi,sin,sqrt
from itertools import product
import json
import author as a
import profiles as p
import cavities as c
from collision_chart import frames, length, mix

FIXED={'flexor-digitorum-brevis',*c.FLEXORS}
SEATS={'tibial-axis','calcaneal-landmark','navicular-landmark'}
# The sample partition creates space between discrete profile rings without
# moving the named axes. The family-specific bound is measured in millimetres.
CELL=16.
OFFSETS=tuple(product(range(-3,4),repeat=3))

def bucket(point):return tuple(int(x//CELL) for x in point)

def side_profile(row):
    path=[]
    for i,(f,g) in enumerate(zip(row,row[1:])):
        cap=4.1 if min(f[1],g[1])<135 else 10.2
        count=max(1,ceil(length(p.subtract(f[:3],g[:3]))/cap))
        path.extend(mix(f,g,j/count) for j in range(count+(i==len(row)-2)))
    return path

def make(side,n,metric=.68):
    file=a.HERE/'depth-stratified-profile-chart-i.json'
    authored=json.loads(file.read_bytes())['profiles']
    base={k:side_profile(row) for k,row in authored.items()}
    for key in c.BURSAE:
        (x,y,z),(rx,ry,rz)=c.BURSAE[key]
        base[key]=side_profile([(x,y-ry*.93,z-1.,rx*.49,rz),
                               (x,y,z,rx+1.5,rz+1.5),(x,y+ry*.93,z+1.,rx*.49,rz)])
    index=defaultdict(list)
    for key,axis in base.items():
        orientation=frames(axis)
        for (x,y,z,rx,rz),(u,v) in zip(axis,orientation):
            entry=(key,(x,y,z),rx,rz,u,v)
            index[bucket((x,y,z))].append(entry)

    targets={}
    for key in authored:
        if key in FIXED or key in SEATS:
            targets[key]=p.path_rings(authored[key],side,32 if key=='flexor-digitorum-brevis' else 24)
            continue
        rings=[]
        axis=base[key]
        group=p.PARTS[key][0]
        for i,((x,y,z,rx,rz),(u,v)) in enumerate(zip(axis,frames(axis))):
            center=(x,y,z)
            key3=bucket(center)
            relevant=[]
            for d in OFFSETS:
                location=tuple(q+h for q,h in zip(key3,d))
                for other,op,ox,oz,ou,ov in index.get(location,()):
                    if other==key:continue
                    delta=p.subtract(op,center)
                    d2=p.dot(delta,delta)
                    if d2<(max(rx,rz)+max(ox,oz)+1.5)**2:
                        if d2<1e-9:continue
                        if other in FIXED or other in SEATS or other in c.BURSAE:
                            rad=sqrt((ox*p.dot(delta,ou))**2+(oz*p.dot(delta,ov))**2)/sqrt(d2)
                            far=sqrt(d2)-rad
                            factor=max(.07,min(.5,(far-.65)/sqrt(d2)))
                        else:
                            factor=metric*.5
                        relevant.append((delta,d2*factor))
            ring=[]
            for j in range(n):
                theta=2*pi*j/n
                desired=p.add(p.mul(u,rx*cos(theta)),p.mul(v,rz*sin(theta)))
                mul=1.
                for d,cut in relevant:
                    reach=p.dot(desired,d)
                    if reach>cut:mul=min(mul,cut/reach)
                ring.append(p.mul(p.point(p.add(center,p.mul(desired,max(.024,mul))),side),.001))
            if side=='right':ring.reverse()
            rings.append(ring)
        targets[key]=rings
    return targets

def triceps_continuation(parts):
    # Ordered native lateral faces meet at one exactly reused cross-section.
    # The independent part leaves are closed for solo inspection; their
    # administrative seam cap is absent from the continuous mounted body.
    soleus=parts['soleus']
    achilles=parts['achilles-tendon']
    height=lambda r:sum(v[1] for v in r)/len(r)
    large=[r for r in soleus if height(r)>.238]
    tendon=[r for r in achilles if height(r)<.228]
    assert len(large)>4 and len(tendon)>6
    seam=tuple(zip(*tendon[0]))
    join=[sum(col)/len(col) for col in seam]
    section=[]
    for j in range(len(tendon[0])):
        i=min(range(len(tendon[0])),
              key=lambda k:sum((large[-1][j][x]-(tendon[0][k][x]+(height(large[-1])-join[1] if x==1 else 0)))**2 for x in range(3)))
        section.append(i)
    n=len(tendon[0])
    rotation=min(range(n),key=lambda offset:sum(min((j+offset-i)%n,(i-j-offset)%n)**2 for j,i in enumerate(section)))
    tendon=[row[rotation:]+row[:rotation] for row in tendon]
    shared=tendon[0]
    parts['soleus']=large+[shared]
    parts['achilles-tendon']=tendon
    return large+tendon,shared
