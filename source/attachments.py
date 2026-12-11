# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Three-dimensional attachment witnesses from decoded native constituent triangles."""
from pathlib import Path
from math import dist
import json,sys
import author as a
import profiles as p
from topology import decode_geometry

def closest_point(x,a,b,c):
    ab=p.subtract(b,a); ac=p.subtract(c,a); ap=p.subtract(x,a)
    d1=p.dot(ab,ap);d2=p.dot(ac,ap)
    if d1<=0 and d2<=0:return a
    bp=p.subtract(x,b);d3=p.dot(ab,bp);d4=p.dot(ac,bp)
    if d3>=0 and d4<=d3:return b
    v1=d1*d4-d3*d2
    if v1<=0 and d1>=0 and d3<=0:return p.add(a,p.mul(ab,d1/(d1-d3)))
    cp=p.subtract(x,c);d5=p.dot(ab,cp);d6=p.dot(ac,cp)
    if d6>=0 and d5<=d6:return c
    v2=d5*d2-d1*d6
    if v2<=0 and d2>=0 and d6<=0:return p.add(a,p.mul(ac,d2/(d2-d6)))
    v3=d3*d6-d5*d4
    if v3<=0 and d4>=d3 and d5>=d6:
        return p.add(b,p.mul(p.subtract(c,b),(d4-d3)/((d4-d3)+(d5-d6))))
    f=1/(v1+v2+v3)
    return p.add(a,p.add(p.mul(ab,v2*f),p.mul(ac,v1*f)))

def focus(src,destination,near):
    qa,fa=decode_geometry(src);qb,fb=decode_geometry(destination)
    apts={q for q in qa if dist(q,near)<.040}
    bpts={q for q in qb if dist(q,near)<.040}
    def measure(verts,mesh,faces):
        triangles=[tuple(mesh[i] for i in f) for f in faces if any(dist(mesh[i],near)<.040 for i in f)]
        result=(float('inf'),None,None)
        for v in verts:
            for t in triangles:
                q=closest_point(v,*t)
                d=dist(v,q)
                if d<result[0]:result=d,v,q
        return result
    ab=measure(apts,qb,fb);ba=measure(bpts,qa,fa)
    stamp=min((ab,(ba[0],ba[2],ba[1])),key=lambda pair:pair[0])
    return {'source':a.pin(src),'recipient':a.pin(destination),'modelFocusMetres':near,'nearestPointPairMetres':stamp[1:],
            'sampledBidirectionalSurfaceDistanceMm':stamp[0]*1000.}

CASES={
 'rectus-femoris-to-patella':('rectus-femoris','patella',(1,505,39)),
 'patellar-ligament-to-patella':('patellar-ligament','patella',(1,478,40)),
 'patellar-ligament-to-tibia':('patellar-ligament','tibial-axis',(1,431,26)),
 'achilles-to-calcaneus':('achilles-tendon','calcaneal-landmark',(0,47,-34)),
 'aponeurosis-to-calcaneus':('plantar-aponeurosis-central','calcaneal-landmark',(1,13,-19)),
 'soleus-to-achilles':('soleus','achilles-tendon',(0,208,-34)),
 'tibialis-posterior-to-navicular':('tibialis-posterior','navicular-landmark',(-34,52,67)),
 'quadratus-plantae-to-fdl':('quadratus-plantae-medial','flexor-digitorum-longus',(0,28,80)),
}

if __name__=='__main__':
    folder=a.HERE/sys.argv[1]/'export/constituents'
    data={}
    for side in ('right','left'):
        for role,(left,right,seat) in CASES.items():
            src=folder/(side+'-'+left+'.10d');dst=folder/(side+'-'+right+'.10d')
            evidence=focus(src,dst,p.mul(p.point(seat,side),.001))
            print(side,role,evidence['sampledBidirectionalSurfaceDistanceMm'],flush=True)
            data[side+'-'+role]=evidence
    a.save(a.HERE/sys.argv[2],{'attachmentWitnesses':data,
        'scope':'Nearest exact decoded coordinates within each insertion seat. The exact witness labels support scoped contacts and remaining model gaps.'})
