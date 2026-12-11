# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Measure typed triangles in exact source contour and replay signed paths."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
import json,sys
import author as a
from signed_graph import flood,lattice

def one(folder,name,spec):
    descriptor=folder/'export/sections'/(name+'.json')
    native=json.loads(descriptor.read_bytes())
    leaf=folder/'export'/(spec['key']+'.10d')
    field=leaf.with_suffix('.sdfb')
    quote=run([sys.executable,'-B',str(a.HERE/'native_cap_replay.py'),str(leaf),str(field),
               *map(str,spec['planeABCD'])],cwd='C:/github/synth',check=True,capture_output=True,encoding='utf8',timeout=300)
    value=json.loads(quote.stdout)
    assert value['rawTissueTriangles']==native['cut_wall_triangles'] and value['rawLumenTriangles']==native['lumen_triangles']
    assert native['source_sha256']==a.pin(leaf)['sha256']==value['leafSha256']
    typed={str(p['surface_region']):p['iri'] for p in native['pick_groups']}
    genuine=sum(p['exactContourCentroids'] for p in value['connectedPositiveCapGroups'])
    role=spec['mode']
    signed=None
    if not role.startswith('intact'):
        candidates=spec['anchors']
        dims,phi,xyz,idx=lattice(field)
        nearby=[]
        for seed in candidates:
            cell=idx(seed)
            for i in range(-1,2):
                for j in range(-1,2):
                    for k in range(-1,2):
                        nearby.append((cell[0]+i,cell[1]+j,cell[2]+k))
        neighbors=[v for v in nearby if all(0<=v[d]<dims[d] for d in range(3)) and phi(v)>0]
        signed=flood(field,[xyz(v) for v in sorted(set(neighbors),key=phi,reverse=True)][:24],role) if neighbors else None
    print(name,value['rawTissueTriangles'],value['rawLumenTriangles'],genuine,signed and (signed['positiveVisitedNodes'],signed['boundaryReached']),flush=True)
    return {**spec,'sourceLeaf':a.pin(leaf),'sourceField':a.pin(field),'nativeDescriptor':a.pin(descriptor),'pickIris':typed,
            'nativeDescriptorMember':'outputs/sections/'+name+'.json',
            'genuineLumenTriangles':genuine,'unqualifiedLumenTriangles':value['rawLumenTriangles']-genuine,
            'fieldRoute':signed,'exactApertureReplay':value}

if __name__=='__main__':
    folders=[a.HERE/t for t in sys.argv[1:]]
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures={name:pool.submit(one,folder,name,spec) for folder in folders for name,spec in json.loads((folder/'sites.json').read_bytes())['sites'].items()}
        a.save(a.HERE/'physical-targets-a.json',{'targetSections':{name:job.result() for name,job in futures.items()}})
