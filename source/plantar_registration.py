# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Match primary occupant, intact selected tissue and independently opened interface."""
from math import dist,floor
from collections import defaultdict
from itertools import product
import sys,json
from pathlib import Path
from subprocess import run
import author as a
from topology import decode_geometry
from signed_graph import lattice

def nearest(first,second):
    cell=.00006
    def code(p):return tuple(floor(v/cell) for v in p)
    index=defaultdict(list)
    reach=tuple(product((-1,0,1),repeat=3))
    for y in second:index[code(y)].append(y)
    maximum=0; unmatched=0
    for x in first:
        core=code(x)
        candidates=[q for d in reach for q in index[tuple(i+j for i,j in zip(core,d))]]
        if not candidates:unmatched+=1
        else:maximum=max(maximum,min(dist(x,y) for y in candidates))
    return maximum,unmatched

def render(leaf,plane):
    call=[sys.executable,'-B',str(a.HERE/'native_cap_replay.py'),str(leaf),str(leaf.with_suffix('.sdfb')),*map(str,plane)]
    return json.loads(run(call,cwd='C:/github/synth',capture_output=True,encoding='utf8',check=True).stdout)

def registration(tag,whole,out='plantar-registration.json'):
    whole=a.HERE/whole/'export'/(a.SLUG+'.10d')
    plane=[0.,0.,1.,-.052]
    scope={}
    for side in ('right','left'):
        folder=a.HERE/('local-plantar-'+side+'-c')/'export'
        intact=folder/'intact-plantar-filling.10d'
        dissection=folder/'exposed-plantar-central-interface.10d'
        muscle=a.HERE/tag/'export/constituents'/(side+'-flexor-digitorum-brevis.10d')
        q,_=decode_geometry(intact);r,_=decode_geometry(dissection);u,_=decode_geometry(muscle)
        gap,missing=nearest(set(q),set(r));err,missing_full=nearest(set(q),set(u))
        assert not missing and not missing_full and gap<12.e-6 and err<12.e-6,(side,gap,err,missing,missing_full)
        solid=render(intact,plane);void=render(dissection,plane)
        primary_contour=solid['physicalContours'][0]
        opened=next(g for g in void['physicalContours'] if g['enclosedPositiveContour'])
        assert abs(primary_contour['areaM2']-opened['areaM2'])/primary_contour['areaM2']<.002
        points=[t[1] for t in primary_contour['boundsM']]
        # Common intrinsic depth chart measured along the local plantar normal.
        # 0 is deep reference y=48 mm; 1 is plantar fascial surface y=5 mm.
        d_min=(.048-max(points))/.043;d_max=(.048-min(points))/.043
        _,phi,xyz,quant=lattice(intact.with_suffix('.sdfb'))
        seed=quant((sum(t[0] for t in primary_contour['boundsM'])/2,sum(points)/2,.052))
        assert phi(seed)<0.
        occupied=solid['qualifiedTissueCentroids']
        exposed=sum(g['exactContourCentroids'] for g in void['connectedPositiveCapGroups'])
        assert occupied>=200 and exposed>=350
        scope[side]={'dMin':d_min,'dMax':d_max,'physicalThicknessMillimetres':(max(points)-min(points))*1000.,
         'dorsoplantarBoundsMetres':sorted(points),'intact':a.pin(intact),'dissection':a.pin(dissection),'assemblyConstituent':a.pin(muscle),
         'exactRemovedSurfaceMaxVertexDeviationMetres':gap,'actualDonorModelMaxVertexDeviationMetres':err,'noUnmatchedDonorVertex':True,
         'intactSignedOccupiedAnchorMetres':xyz(seed),'intactSignedOccupiedPhiMetres':phi(seed),
         'registeredPlaneABCD':plane,'nativeOccupantContourAreaMm2':primary_contour['areaM2']*1e6,'nativeExposedInterfaceContourAreaMm2':opened['areaM2']*1e6,
         'qualifiedIntactTissueTriangles':occupied,'qualifiedDissectionInterfaceTriangles':exposed,
         'compartmentOccupancy':'tissue-occupied-dissection-interface',
         'exactIntactReplay':solid,'exactDissectionReplay':void}
        print(side,gap,err,scope[side]['physicalThicknessMillimetres'],occupied,exposed,flush=True)
    a.save(a.HERE/out,{'fullPrimary':a.pin(whole),'sides':scope,
             'scope':'Local intermediate plantar compartment window centered on intact flexor digitorum brevis. Adjacent quadratus plantae, intermuscular septa and aponeurosis continue in the active anatomical composition. Exact donor vertices are shared in the same metre frame. Positive dissection is the exposed surface of selective removal. Finite remote field walls are administrative.'})

if __name__=='__main__':registration(*sys.argv[1:])
