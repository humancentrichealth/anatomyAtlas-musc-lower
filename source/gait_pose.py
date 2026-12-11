# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Two parameterized reference poses of native musculotendon profile geometry."""
from math import sin,cos,pi,dist
import sys
import author as a
import profiles as p

REFERENCE={"right":(0.,0.,0.),"left":(0.,0.,0.)}
SWING={"right":(23.,-9.,11.),"left":(5.,4.,-2.)}

def cuff(y,lo,hi):
    t=max(0.,min(1.,(hi-y)/(hi-lo)))
    return t*t*(3-2*t)

def rotate(q,yz,angle):
    x,y,z=q; py,pz=yz; u=y-py; v=z-pz
    return x,py+u*cos(angle)-v*sin(angle),pz+u*sin(angle)+v*cos(angle)

def posed(q,angles):
    knee,ankle,mtp=(v*pi/180 for v in angles)
    initial=q[1]
    q=rotate(q,(.034,.130),mtp*cuff(-q[2],-.150,-.104)*cuff(initial,.055,.081))
    q=rotate(q,(.099,0.),ankle*cuff(initial,.090,.126))
    return rotate(q,(.480,.004),knee*cuff(initial,.458,.514))

def exercise(tag,partitioned=False):
    rows=[]; outputs=[]; measurements={}
    profiles={}
    if partitioned:
        from profile_partition import make,triceps_continuation
        profiles={side:make(side,12) for side in ('right','left')}
        joined={side:triceps_continuation(profiles[side])[0] for side in profiles}
    for label,angles in (("reference",REFERENCE),("gait-swing",SWING)):
        parts=[]
        for side in ('right','left'):
            if partitioned:
                slot=(label+'-'+side+'-continuous-soleus-achilles').replace('-','_')
                continuous=[[posed(pt,angles[side]) for pt in ring] for ring in joined[side]]
                rows.append(a.loft(slot,continuous,True,2,'linear'))
                parts.append((side+'-continuous-soleus-achilles',slot,p.REGIONS['crural-posterior']))
            for fragment,(region,_,_,path) in p.PARTS.items():
                key=(label+'-'+side+'-'+fragment).replace('-','_')
                rings=profiles[side][fragment] if partitioned else p.path_rings(path,side,12)
                shifted=[[posed(q,angles[side]) for q in row] for row in rings]
                rows.append(a.loft(key,shifted,True,2,'linear'))
                if not partitioned or fragment not in ('soleus','achilles-tendon') and region!='skeletal-landmark':
                    parts.append((side+'-'+fragment,key,p.REGIONS[region]))
                if fragment in ("achilles-tendon","patellar-ligament","plantar-aponeurosis-central","flexor-digitorum-brevis"):
                    old=[tuple(sum(q[k] for q in row)/len(row) for k in range(3)) for row in rings]
                    new=[tuple(sum(q[k] for q in row)/len(row) for k in range(3)) for row in shifted]
                    length=lambda line:sum(dist(first,second) for first,second in zip(line,line[1:]))
                    measurements[label,side,fragment]={
                        'originalEndpoints':(old[0],old[-1]),'posedEndpoints':(new[0],new[-1]),
                        'profileAxisBeforeMetres':length(old),'profileAxisAfterMetres':length(new)}
        slot=label.replace('-','_')
        rows.append(a.display(slot,parts))
        for ext,field in (("10d","container_10d"),("png","turntable_png")):
            outputs.append(f'{{key:"{label}.{ext}",resource:{slot}.{field}}}')
    folder=a.HERE/tag
    exp=a.produce(folder,a.source(rows,outputs),'gait-teaching-poses.hmc')
    record={'statesDegrees':{'reference':REFERENCE,'gait-swing':SWING},
     'jointsInOrder':['knee','talocrural','metatarsophalangeal'],
     'nativeMeshFiles':{key:a.pin(exp/(key+'.10d')) for key in ('reference','gait-swing')},
     'physicalTracks':{'/'.join(k):v for k,v in measurements.items()},
     'scope':'Deterministic teaching pose; locally weighted rotations in the native joint frame. Length changes are geometric measurements, with no attached force or activation calibration.'}
    assert any(dist(r['originalEndpoints'][-1],r['posedEndpoints'][-1])>.030 for k,r in measurements.items() if k[0]=='gait-swing')
    a.save(folder/'pose-receipt.json',record)

if __name__=='__main__':exercise(sys.argv[1],len(sys.argv)>2)
