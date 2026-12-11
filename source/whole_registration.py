# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Verify full anatomy geometry remains exactly fixed as registered signed optics vary."""
import sys,json
import author as a
from topology import sha_mesh,inspect_leaf

def bind(primary,mounted,screen,optics):
    p=a.HERE/primary/'export'/(a.SLUG+'.10d')
    m=a.HERE/mounted/'export/mounted.10d'
    original=json.loads((a.HERE/screen).read_bytes())
    exact_mesh=sha_mesh(p)
    assert original['source']['sha256']==a.pin(m)['sha256'] and sha_mesh(m)==exact_mesh
    r={**original,'source':a.pin(p),'primaryExactGeometrySectionSha256':exact_mesh,
       'sharedPhysicalScreenProof':a.pin(a.HERE/screen),'topology':inspect_leaf(p)}
    a.save(a.HERE/'primary-exact-topology.json',r)
    folder=a.HERE/optics
    observations={}
    for side in ('right','left'):
        leaf=folder/'export'/(side+'-whole-base-intact-tissue.10d')
        descriptor=leaf.with_suffix('.json')
        x=json.loads(descriptor.read_bytes())
        assert sha_mesh(leaf)==exact_mesh
        assert x['source_sha256']==a.pin(leaf)['sha256'] and x['cut_wall_triangles']>=200 and x['lumen_triangles']==0
        observations[side]={'sameGeometryNativeLeaf':a.pin(leaf),'registeredNativeField':a.pin(leaf.with_suffix('.sdfb')),
                            'nativeDescriptor':a.pin(descriptor),'intactTissueTriangles':x['cut_wall_triangles'],'lumenTriangles':0,
                            'typedPickGroups':x['pick_groups']}
    a.save(folder/'optical-registration.json',{'canonicalPrimary':a.pin(p),'mountedAssembly':a.pin(m),'sharedExactMeshSha256':exact_mesh,
                        'qualifiedIntactTissueViews':observations,
                        'scope':'The complete, exact primary anatomy remains embedded unchanged in both separately named native 48 optics. Only the sampled focal SDF is restricted to the actual unchanged FDB occupant.'})

if __name__=='__main__':bind(*sys.argv[1:])
