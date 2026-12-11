# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Selected tissue, recess and sleeve sources in the bilateral anatomical frame."""
import json,sys
import author as a
import profiles as p
import cavities as c

def mean(rows):
    return tuple(sum(v[k] for row in rows for v in row)/sum(map(len,rows)) for k in range(3))

def leaf_outputs(key,var):
    return [f'{{key:"{key}.10d",resource:{var}.asset}}',f'{{key:"{key}.sdfb",resource:{var}.field}}']

def slice_view(out,rows,key,var,plane):
    name='cut_'+var
    rows.append(a.inv(name,'manifold.configure_interactive_cutaway',
                      '{source:'+var+'.asset,plane_abcd:'+json.dumps(plane)+'}'))
    out.append(f'{{key:"sections/{key}.json",resource:{name}.descriptor}}')

def probe(tag,side,role):
    rows=[];out=[]; specs={}
    if role=='bursa':
        for key,(center,span) in c.BURSAE.items():
            local=key.replace('-','_')
            rows.extend([a.loft(local+'_outer',c.bursa_rows(key,side,False,16),True,2,'linear'),
                         a.loft(local+'_inner',c.bursa_rows(key,side,True,16),True,2,'linear'),
                         a.assembly(local,[('wall',local+'_outer'),('lumen',local+'_inner')])])
            level=p.point(center,side)[1]*.001
            plane=[0.,1.,0.,-level]
            var='sealed_'+local
            rows.append(a.seal(var,local+'.mesh',a.TARGETS[role],48,side+'-'+key+'-synovial-wall'))
            out.extend(leaf_outputs(key,var))
            cut='offset-axial-'+side+'-'+key
            slice_view(out,rows,cut,var,plane)
            specs[cut]={'planeABCD':plane,'key':key,'anchors':[p.mul(p.point(center,side),.001)],'mode':'enclosed-model-recess'}
    if role=='sheath':
        for key in c.FLEXORS:
            local=key.replace('-','_')
            support,fluid,y=c.sleeve_torus(key,side)
            rows.extend([a.loft(local+'_bed',support,True,2,'linear'),
                         a.loft(local+'_fluid',fluid,False,2,'linear'),
                         a.assembly(local,[('wall',local+'_bed'),('annular-lumen',local+'_fluid')])])
            var='sealed_'+local
            plane=[0.,1.,0.,-y]
            rows.append(a.seal(var,local+'.mesh',a.TARGETS[role],48,side+'-'+key+'-registered-synovial-wall'))
            out.extend(leaf_outputs(key,var))
            cut='offset-axial-'+side+'-'+key+'-sheath'
            slice_view(out,rows,cut,var,plane)
            anchors=[p.mul(p.add(q,r),.5) for q,r in zip(fluid[2],fluid[7])]
            specs[cut]={'planeABCD':plane,'key':key,'anchors':anchors,'mode':'enclosed-separate-tendon-sheath'}
    if role=='plantar':
        exact,bed=c.central_plantar(side,remote_extension=.0085)
        rows.extend([a.loft('registered_muscle',exact,True,2,'linear'),
                     a.loft('exact_removed_volume',exact[::-1],True,2,'linear'),
                     a.loft('registered_bed',bed,True,2,'linear'),
                     a.assembly('opened_central_bed',[('preserved-tissue','registered_bed'),('removed-fdb-volume','exact_removed_volume')])])
        plane=[0.,0.,1.,-.052]
        for key,item,label,wall in (('intact-plantar-filling','registered_muscle','unassigned-plantar-adjacent-air','intact-flexor-digitorum-brevis-filling'),
                                    ('exposed-plantar-central-interface','opened_central_bed.mesh',a.TARGETS[role],'registered-central-bed-fascial-wall')):
            var=key.replace('-','_')
            rows.append(a.seal(var,item,label,48,side+'-'+wall))
            out.extend(leaf_outputs(key,var))
            cut='offset-foot-transverse-'+side+'-'+key
            slice_view(out,rows,cut,var,plane)
            specs[cut]={'planeABCD':plane,'key':key,'anchors':[mean([exact[2]])],
                        'mode':'intact-occupied-tissue' if key.startswith('intact') else 'tissue-occupied-dissection-interface'}
    folder=a.HERE/tag
    folder.mkdir(exist_ok=True,parents=True)
    a.save(folder/'sites.json',{'side':side,'role':role,'sites':specs})
    a.produce(folder,a.source(rows,out),'registered-targets.hmc')

if __name__=='__main__':
    probe(*sys.argv[1:4])
