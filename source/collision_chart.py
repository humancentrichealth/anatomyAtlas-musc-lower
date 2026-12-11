# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Separate anatomically adjacent profile bodies with bounded mechanical chart adjustments."""
from itertools import combinations
from math import sqrt,ceil
import json
import profiles as p
import cavities as c

FIXED={'flexor-digitorum-brevis',*c.FLEXORS}
# Preserve documented radial layers: foot displacement is principally lateral.
LAYERS={'plantar-1':(9.,0.9,10.),'plantar-2':(10.,1.2,10.),'plantar-3':(11.,1.65,10.),
        'plantar-4':(12.,1.85,10.),'dorsal':(10.,2.3,9.),'fascia':(6.,1.5,7.),
        'skeletal-landmark':(4.,1.5,4.)}
MARGIN=.42

def length(v):return sqrt(p.dot(v,v))
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def project(v,d):return p.subtract(v,p.mul(d,p.dot(v,d)))

def charts():
    anatomy={key:[list(item) for item in data[3]] for key,data in p.PARTS.items()}
    contact_constraints={}
    for key in c.BURSAE:
        (x,y,z),(rx,ry,rz)=c.BURSAE[key]
        contact_constraints[key]=[[x,y-ry*.86,z-1.,rx*.47,rz+2],[x,y,z,rx+2,rz+2],[x,y+ry*.86,z+1,rx*.47,rz+2]]
    anatomy.update(contact_constraints)
    return anatomy

def frames(path):
    result=[]
    last=None
    for i,x in enumerate(path):
        d=p.unit(p.subtract(path[min(i+1,len(path)-1)][:3],path[max(i-1,0)][:3]))
        if last is None:
            base=(1.,0.,0.) if abs(d[0])<.80 else (0.,1.,0.)
        else:
            base=last
        u=p.unit(project(base,d));v=p.cross(u,d)
        last=u
        result.append((u,v))
    return result

def limit(key,i,older):
    if key in FIXED or key in c.BURSAE: return (0.,0.,0.)
    group=p.PARTS[key][0]
    chart=LAYERS.get(group,(21.,20.,23.))
    if group=='fascia' and older[key][i][1]>85: chart=(11.,9.,9.)
    if group=='skeletal-landmark' and older[key][i][1]>80: chart=(8.,9.,7.)
    if older[key][i][1]<135 and group.startswith('crural'): chart=(10.,6.,10.)
    weight=.68 if i in (0,len(older[key])-1) else 1.
    return p.mul(chart,weight)

def scan_records(anatomy):
    records={}
    for key,seq in anatomy.items():
        sequence=[]
        directions=frames(seq)
        for i,(l,r) in enumerate(zip(seq,seq[1:])):
            steps=max(1,ceil(length(p.subtract(l[:3],r[:3]))/13.))
            for k in range(steps+(i==len(seq)-2)):
                t=k/steps
                q=mix(l,r,t)
                direction=tuple(mix(x,y,t) for x,y in zip(directions[i],directions[i+1]))
                sequence.append((i,t,tuple(q[:3]),tuple(q[3:]),direction))
        records[key]=sequence
    return records

def scout(anatomy):
    # 25-mm bins retain relevant neighboring cross-sections and limit the
    # relaxation cost. Direct exact native triangle checks still gate output.
    from collections import defaultdict
    from itertools import product
    bins=defaultdict(list)
    for key,locations in scan_records(anatomy).items():
        for record in locations:
            x=record[2]
            bin=tuple(int(v//25) for v in x)
            bins[bin].append((key,record))
    for bin,here in bins.items():
        for delta in product(range(-2,3),repeat=3):
            there=tuple(x+y for x,y in zip(bin,delta))
            if there<bin or there not in bins:continue
            pairs=combinations(here,2) if bin==there else product(here,bins[there])
            for (key,a),(other,b) in pairs:
                if key==other or (key in c.BURSAE and other in c.BURSAE):continue
                d=p.subtract(a[2],b[2])
                r2=p.dot(d,d)
                if r2>=(max(a[3])+max(b[3])+MARGIN)**2:continue
                if r2<1e-10:d=(.4,.3,.5);r2=p.dot(d,d)
                d=p.mul(d,1/sqrt(r2))
                support=lambda item:sqrt(sum((r*p.dot(d,u))**2 for r,u in zip(item[3],item[4])))
                left=support(a);right=support(b)
                gap=left+right+MARGIN-sqrt(r2)
                if gap>0:yield key,a,other,b,d,left,right,gap

def separate():
    original=charts()
    state={k:[q.copy() for q in row] for k,row in original.items()}
    mobility={k:[limit(k,i,original) for i in range(len(v))] for k,v in state.items()}
    for iteration in range(20):
        correction={k:[[0.,0.,0.,0.,1.] for q in seq] for k,seq in state.items()}
        hits=0
        for key,a,other,b,d,ra,rb,gap in scout(state):
            hits+=1
            moving_a=key not in FIXED and key not in c.BURSAE
            moving_b=other not in FIXED and other not in c.BURSAE
            if not moving_a and not moving_b:continue
            for name,node,sign,fixed,radius in ((key,a,1,not moving_a,ra),(other,b,-1,not moving_b,rb)):
                if fixed:continue
                j,t=node[:2]
                for i,w in ((j,1.-t),(j+1,t)):
                    if w==0:continue
                    corr=correction[name][i]
                    bounds=mobility[name][i]
                    direction=tuple(q*(1. if cap>=8 else cap/8.) for q,cap in zip(d,bounds))
                    bias=.44 if moving_a and moving_b else .80
                    for q in range(3):corr[q]+=sign*bias*w*min(gap,8.)*direction[q]
                    corr[3]+=w
                    trim=gap*(.34 if iteration<11 else .58)*(1. if moving_a and moving_b else 1.65)/(max(radius,.7))
                    corr[4]=min(corr[4],max(.70,1.-trim*w))
        for name,row in state.items():
            for i,pos in enumerate(row):
                a=original[name][i]; c0=correction[name][i]
                for axis in range(3):
                    m=mobility[name][i][axis]
                    raw=pos[axis]+c0[axis]/max(1.,c0[3]**.6)
                    pos[axis]=max(a[axis]-m,min(a[axis]+m,raw))
                if name in FIXED or name in c.BURSAE: continue
                floor=.43 if p.PARTS[name][0].startswith("plantar") else .50
                for k in (3,4):pos[k]=max(a[k]*floor,pos[k]*c0[4])
        print('separation iteration',iteration+1,'sampled clearance events',hits,flush=True)
    return {k:v for k,v in state.items() if k in p.PARTS}

if __name__=='__main__':
    import author as a
    result=separate()
    a.save(a.HERE/'separated-anatomic-profile-chart.json',{'profiles':result,'preservedUnchanged':sorted(FIXED)})
