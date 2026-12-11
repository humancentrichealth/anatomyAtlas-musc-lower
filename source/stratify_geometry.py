# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Mechanical layout corrections preserving four plantar depth intervals and individual compartments."""
import json
import author as a
import profiles as p
import cavities as c

def revised():
    source=json.loads((a.HERE/'separated-anatomic-profile-chart.json').read_bytes())['profiles']
    for key in (*c.FLEXORS,'flexor-digitorum-brevis','tibial-axis','calcaneal-landmark','navicular-landmark'):
        source[key]=[list(q) for q in p.PARTS[key][3]]
    for key,row in source.items():
        group=p.PARTS[key][0]
        # Foot supports are anisotropic: broad transverse muscle footprints,
        # narrow depth axes and rounded low-profile terminal tendon slips.
        for i,pose in enumerate(row):
            x,y,z,rx,rz=pose
            if group=='plantar-1' and key!='flexor-digitorum-brevis':
                pose[:]=[x+(4.5 if x>0 else -4.5),min(18,max(15,y)),z,rx*.83,min(rz,3.2)]
            if group=='plantar-2':
                lane=25.5 if key.startswith('quadratus') else 26.9
                pose[:]=[x,lane,z,rx*.78,min(rz,2.1)]
            if group=='plantar-3':
                lane=34.4
                if 'transverse' in key:lane=30.4
                if 'oblique' in key:lane=36.8
                if 'flexor-hallucis' in key:lane=33.1
                if key=='flexor-hallucis-brevis-medial': x-=8.5
                pose[:]=[x,lane,z,rx*.82,min(rz,1.6)]
            if group=='plantar-4':
                lane=43.1 if 'dorsal' in key else 39.7
                pose[:]=[x,lane,z,rx*.81,min(rz,1.55)]
            if group=='dorsal':
                lane=57.1 if 'hallucis' in key else (49.5+1.65*int(key[-1])+(5.0 if key.endswith('-4') else 0.0))
                pose[:]=[x,lane-(max(0,z-110))*.27,z,rx*.74,min(rz,2.0)]
            if key=='rectus-femoris' and i==len(row)-1:
                pose[:]=[1.,502.7,41.2,5.1,3.0]
            if key.startswith('quadratus-plantae') and i==len(row)-1:
                pose[:]=[-13.0+(2.2 if 'lateral' in key else 0.),30.4,85.8,1.8,1.25]
            if key=='achilles-tendon' and i==len(row)-1:
                pose[:]=[0,49.0,-38,5.8,2.8]
            if key=='patellar-ligament' and i==0:
                pose[:]=[1.,473.8,40.,7.3,2.2]
            if key=='patellar-ligament' and i==len(row)-1:
                pose[:]=[1.,431.,27.3,7.5,2.2]
            if key=='achilles-tendon' and i==0:
                pose[:]=[0,269,-34.8,8.2,2.7]
            if key=='achilles-tendon' and i==1:
                pose[:]=[0,220,-35.7,8.8,3.2]
            if key=='plantar-aponeurosis-central' and i==0:
                pose[:]=[1.,15.2,-20.1,5.,1.7]
            if key=='iliacus' and i==len(row)-1:
                pose[:]=[-4.7,769.5,-1.7,3.2,2.8]
            if key=='psoas-major' and i==len(row)-1:
                pose[:]=[-12.7,770.4,-2.6,3.9,3.5]
            if key=='semimembranosus':
                pose[0]+=4.2
                pose[2]+=7.5
                if i>=len(row)-2:
                    pose[0]-=4.5
                    pose[2]+=4.0
            if key=='gracilis' and i>=len(row)-3:
                pose[0]-=5.0
                pose[2]+=8.0
            if key=='fibularis-longus' and i>=len(row)-2:
                pose[1]+=3.6
            if key=='plantaris' and i in (2,3,4):
                pose[0]-=9.7
                pose[2]+=8.5
            if key=='soleus':
                pose[2]=[-25.,-30.,-32.,-31.,-32.,-32.,-32.][i]
                pose[4]=min(pose[4],7.0)
            if key=='popliteus':
                pose[2]+=7.5
                pose[4]*=.68
            if key=='obturator-externus':
                if i in (0,1):
                    pose[1]-=12.0
                    pose[2]+=4.0
                if i==2:
                    pose[1]-=11.0
                    pose[2]-=3.0
                if i==len(row)-1:
                    pose[1]-=9.0
                    pose[2]+=3.0
            if key=='inferior-gemellus' and i>=len(row)-2:
                pose[1]+=4.0
            if key=='fibular-axis' and i in (1,2,3):
                pose[0]+=2.1
            if key=='navicular-landmark':
                pose[2]+=6.8
    return source

if __name__=='__main__':
    a.save(a.HERE/'depth-stratified-profile-chart-i.json',{'profiles':revised(),'preservedUnchanged':[*c.FLEXORS,'flexor-digitorum-brevis']})
