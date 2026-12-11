# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Local chart regions for patellar bursae, individual tendon sleeves and central plantar stroma."""
from math import sin,cos,pi,sqrt
import profiles as p

BURSAE={
    'suprapatellar-recess':((2.,526.,23.),(17.,17.5,3.1)),
    'deep-infrapatellar-bursa':((1.7,455.,26.2),(13.0,10.2,2.6))
}

def bursa_rows(key,side,inner,detail=24):
    center,span=BURSAE[key]
    cx,cy,cz=center
    rx,ry,rz=span
    margin=0 if inner else 1.45
    levels=[-1.,-.91,-.77,-.57,-.32,0.,.32,.57,.77,.91,1.]
    direction=-1 if inner else 1
    rows=[]
    for t0 in levels:
        t=t0*direction
        f=sqrt(1.-.95*t*t)
        stations=[]
        for j in range(detail):
            theta=2*pi*j/detail
            # Shallow flattened synovial sac, gently curved with its patellar seat.
            x=cx+(rx+margin)*f*cos(theta)
            z=cz+1.4*t+.65*f*cos(theta)**2+(rz+margin)*f*sin(theta)
            stations.append(p.mul(p.point((x,cy+(ry+margin)*t,z),side),.001))
        if side=='right': stations.reverse()
        rows.append(stations)
    return rows


FLEXORS=('tibialis-posterior','flexor-digitorum-longus','flexor-hallucis-longus')

def tendon_rows(key,side,n=24):
    return p.path_rings(p.PARTS[key][3],side,n)

def sleeve_mesh(key,side,n=24):
    tendon=tendon_rows(key,side,n)
    if key=='tibialis-posterior': i,j=4,7
    else: i,j=4,7
    rings=tendon[i:j+1]
    centers=[tuple(sum(row[k][d] for k in range(n))/n for d in range(3)) for row in rings]
    # Inner parietal reflection returns directly onto the unchanged native tendon
    # surface at each finite sleeve end. There are no detached tube proxies.
    gaps=[0.,.00085,.00085,0.]
    outer_wall=.0010
    def radial(row,center,offset):
        return [p.add(item,p.mul(p.unit(p.subtract(item,center)),offset)) for item in row]
    outer=[radial(row,center,gap+outer_wall) for row,center,gap in zip(rings,centers,gaps)]
    inner=[radial(row,center,gap) for row,center,gap in zip(rings,centers,gaps)]
    # The scoring sleeve uses a registered tendon segment plus a closed outer
    # wall, preserving the annular relationship in the orthogonal center cut.
    return outer,inner,rings


def central_plantar(side,count=32,remote_extension=.0027):
    path=p.PARTS['flexor-digitorum-brevis'][3]
    full=p.path_rings(path,side,count)
    outer=p.path_rings([(x,y,z,rx+2.6,ry+2.1) for x,y,z,rx,ry in path],side,count)
    # The end of the native connective mantle sits beyond the registered muscle.
    def extend(rings):
        start=[p.subtract(q,p.mul(p.unit(p.subtract(b,a)),remote_extension)) for q,a,b in zip(rings[0],rings[0],rings[1])]
        end=[p.add(q,p.mul(p.unit(p.subtract(b,a)),remote_extension)) for q,a,b in zip(rings[-1],rings[-2],rings[-1])]
        return [start]+rings+[end]
    return full,extend(outer)

def sleeve_torus(key,side,steps=28):
    tendon=tendon_rows(key,side,steps)
    base=tendon[5]; nxt=tendon[6]
    def midpoint(row):
        return tuple(sum(q[i] for q in row)/len(row) for i in range(3))
    center=midpoint(base)
    next_center=midpoint(nxt)
    stations=[]
    radii=[(0.12,.00075),(0.23,.00120),(0.40,.00134),(0.55,.00123),(0.69,.00070)]
    for t,width in radii:
        ray=[]; mids=[]
        sample=p.add(center,p.mul(p.subtract(next_center,center),t))
        for a,b in zip(base,nxt):
            hit=p.add(a,p.mul(p.subtract(b,a),t))
            normal=p.unit(p.subtract(hit,sample))
            ray.append(p.add(hit,p.mul(normal,.00031)))
            mids.append(p.add(hit,p.mul(normal,width+.00031)))
        stations.append((ray,mids))
    inner=[r for r,_ in stations]
    outer=[r for _,r in stations]
    closed=inner+outer[::-1]+[inner[0]]
    # Native mesh profiles loop through the annulus and its sleeve reflections.
    start=0.05; end=.74; sections=[]
    for t in (start,.24,.43,.57,end):
        row=[]
        sample=p.add(center,p.mul(p.subtract(next_center,center),t))
        for a,b in zip(base,nxt):
            hit=p.add(a,p.mul(p.subtract(b,a),t))
            row.append(p.add(hit,p.mul(p.unit(p.subtract(hit,sample)),.0036)))
        sections.append(row)
    level=(center[1]+next_center[1])*.5
    return sections,closed,level
