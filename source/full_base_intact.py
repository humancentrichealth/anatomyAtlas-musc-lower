# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Native intact tissue cut with full combined anatomy carried as the exact base tape."""
import json,sys
import author as a
import cavities as c

def optic(tag,parent):
    folder=a.HERE/tag
    mounted=a.HERE/parent/'export/mounted.10d'
    rows=[];out=[]
    for side in ('right','left'):
        exact,_=c.central_plantar(side)
        name=side+'_fdb_unchanged'
        rows.append(a.loft(name,exact,True,2,'linear'))
        var='full_'+name
        rows.append(a.seal(var,name,'unassigned-plantar-adjacent-air',48,side+'-intact-flexor-digitorum-brevis-filling',json.dumps('full_mounted')))
        rows.append(a.inv('plane_'+side,'manifold.configure_interactive_cutaway','{source:'+var+'.asset,plane_abcd:[0,0,1,-0.052]}'))
        for ext,resource in (('.10d',var+'.asset'),('.sdfb',var+'.field'),('.json','plane_'+side+'.descriptor')):
            out.append(f'{{key:"{side}-whole-base-intact-tissue{ext}",resource:{resource}}}')
    produced=a.produce(folder,a.source(rows,out),'whole-base-fdb-view.hmc',[('full_mounted','10d',mounted)])
    from topology import sha_mesh
    checks=[]
    for side in ('right','left'):
        native=produced/(side+'-whole-base-intact-tissue.10d')
        desc=native.with_suffix('.json')
        detail=json.loads(desc.read_bytes())
        assert sha_mesh(native)==sha_mesh(mounted)
        assert detail['source_sha256']==a.pin(native)['sha256'] and detail['cut_wall_triangles']>=200 and detail['lumen_triangles']==0
        checks.append({'side':side,'completeAnatomicalMeshExact':a.pin(native),'localizedIntactField':a.pin(native.with_suffix('.sdfb')),
                       'preservedGeometrySectionSha256':sha_mesh(native),'nativeCutDescriptor':a.pin(desc),
                       'nativeIntactTissueTriangles':detail['cut_wall_triangles'],'nativeLumenTriangles':0})
    a.save(folder/'optical-registration.json',{'fullCombinedAnatomicalSource':a.pin(mounted),'checks':checks,
        'scope':'The native asset retains the entire combined mounted inline geometry byte-for-byte and its unchanged metre frame. Its focused SDFB samples only the actual intact FDB. The primary broad field remains 56; this separate 48 optical source enables a valid typed tissue count.'})

if __name__=='__main__':optic(*sys.argv[1:])
