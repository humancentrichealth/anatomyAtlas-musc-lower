# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Keep the accepted anatomy and evidence in a deterministic canonical bundle."""
from pathlib import Path
from hashlib import sha256
import io,json,os,struct,subprocess,sys
import author as a
from topology import read_cbor
from semantics import build,ask
from sections import CONTROLS,OPTICS
def ensure(path,value):
    if path.exists():return json.loads(path.read_bytes())
    a.save(path,value);return value


def check_model(folder,leaf,graph,shape):
    env={**os.environ,'SYNTH_INPUT_ROOT':'C:/github','SYNTH_OUTPUT_ROOT':str(a.HERE)}
    fields=[
        ('height_or_length_m',1.001,'Derived'),('body_mass_kg','Unknown','Unknown'),
        ('cortical_bmd_g_cm3','Unknown','Unknown'),
        ('kinematic_solver_regime','Synthetic bilateral gait and intrinsic foot motion','ModelAssumption'),
        ('joint_swing_twist_limits',[.034,.026,-.012,.012],'ModelAssumption'),
        ('musculotendon_actuation_pathways','Patellar mechanism, Achilles pull and plantar aponeurosis registration','ModelAssumption'),
        ('multiscale_strata_l0_l6',['L0','L1','L2','L3','L4','L5','L6QuantumPhysics'],'Derived')]
    arguments={'subject_class':'HumanAnatomy','asset_10d_path':str(leaf),'data_ttl':graph,'shapes_ttl':shape,
               'fields':[{'name':k,'value':v,'claim_basis':b} for k,v,b in fields]}
    messages=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-03-26',
               'capabilities':{},'clientInfo':{'name':a.PRODUCER,'version':'1'}}},
             {'jsonrpc':'2.0','method':'notifications/initialized'},
             {'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':'synth_validate_model','arguments':arguments}}]
    records=subprocess.run([str(a.SYNTH),'mcp'],cwd=folder,env=env,input='\n'.join(map(json.dumps,messages))+'\n',
                 capture_output=True,encoding='utf8',timeout=180,check=True)
    reply=next(r['result'] for r in map(json.loads,filter(lambda l:l.startswith('{'),records.stdout.splitlines())) if r.get('id')==2)
    report=reply.get('structuredContent') or json.loads(reply['content'][0]['text'])
    assert report['status']=='pass' and report['shacl_extension_validation']['conforms'],report
    return report

def authenticate_member_bytes(bundle,output,expected):
    with bundle.open('rb') as stream:
        header=stream.read(64)
        assert header[:4]==b'QBDL'
        index_at,index_size=struct.unpack_from('<QQ',header,12)
        stream.seek(index_at); index=read_cbor(io.BytesIO(stream.read(index_size)))
        entries={r['key']:r for r in index}
        observed={}
        for name in expected:
            member=entries['outputs/'+name]
            stream.seek(member['offset']);blob=stream.read(member['length']);h=sha256(blob).hexdigest()
            assert member['offset']+member['length']<=index_at and h==bytes(member['sha256']).hex()==a.pin(output/name)['sha256']
            observed['outputs/'+name]=h
        return observed


def preview(folder,leaf,bundle,key):
    folder.mkdir(exist_ok=True,parents=True)
    target=folder/'preview'
    if not target.exists():a.native(folder,['preview','--asset',leaf,'--out',target,'--hmc',bundle,'--asset-key',key],'preview.log')
    rec=target/'review-receipt.json'
    report=json.loads(rec.read_bytes())
    assert report['source']['sha256']==a.pin(leaf)['sha256']
    files={r:a.pin(target/(k+'-view-assumed.png')) for r,k in (('front','front'),('side','side'),('threeQuarter','three-quarter'))}
    return files,a.pin(rec)

def freeze(args):
    whole,mounted,cuts,foot,topology,gait,contacts,layers,active_topology,material=args
    root=a.HERE
    whole,mounted,cuts,gait=(root/p for p in (whole,mounted,cuts,gait))
    smooth_gait=root/'gait-n-native'
    if (smooth_gait/'pose-receipt.json').exists():gait=smooth_gait
    graphdir=root/'canonical'
    whole_leaf=whole/'export'/(a.SLUG+'.10d')
    full=a.pin(whole_leaf)
    mounts=mounted/'export'
    scope=('Bilateral registered pelvic, thigh, crural, dorsal foot and four plantar-layer musculature. Separate patellar and retromalleolar synovial spaces, and an occupied intermediate plantar compartment.')
    open_scope=('Synthetic adult teaching anatomy. The separately selectable osseous overlay provides same-frame surface landmarks and finite chart clearances, with exact soleus–Achilles shared geometry. The 56 field represents the complete supporting muscular/fascial envelope and registered synovial regions. The primary inline mesh preserves resolved individual muscular, fasciotendinous and synovial geometry. The suprapatellar regional view closes its measured finite field outside the selected plane; its communication with the remaining knee joint varies and the complete joint is beyond this crop. The two plantar donor regions remain filled in life; the separate exposed interfaces depict teaching removal. Gait poses are geometric with model limits and no clinical load calibration.')
    proof_file=root/'physical-targets-final.json'
    plantar_file=root/'plantar-registration-final.json'
    registered=json.loads(plantar_file.read_bytes())['sides']
    local=json.loads(proof_file.read_bytes())['targetSections']
    check=json.loads((root/topology).read_bytes())
    assert check['source']['sha256']==full['sha256'] and check['properCrossingCount']==0,(check['properCrossingCount'],topology)
    anatomical_screen=json.loads((root/active_topology).read_bytes())
    assert anatomical_screen['source']['sha256']==a.pin(mounted/'export/mounted.10d')['sha256']
    assert anatomical_screen['properCrossingCount']==0, (active_topology,anatomical_screen['properCrossingCount'])
    anatomy={}
    for path in (mounts/'constituents').glob('*.10d'):
        anatomy[path.stem]={'member':'outputs/constituents/'+path.name,**a.pin(path)}
    for key,relative in {'combined-muscular-display':str(root/material/'export/combined-muscular-material-view.10d'),'bilateral-foot-display':'bilateral-foot-muscles.10d',
                         **{k+'-view':'layers/'+k+'.10d' for k in ('plantar-1','plantar-2','plantar-3','plantar-4','dorsal')}}.items():
        anatomy[key]={'member':'outputs/anatomical-views/'+key+'.10d',**a.pin(mounts/relative)}
    p=mounts/'osseous-reference-landmarks.10d'
    anatomy[p.stem]={'member':'outputs/anatomical-views/'+p.name,**a.pin(p)}
    distal=root/'medial-ankle-retinacula-a/export'
    for p in distal.glob('*.10d'):
        anatomy[p.stem]={'member':'outputs/anatomical-views/'+p.name,**a.pin(p)}
    graph,shape=build(graphdir,anatomy,local,registered,full)
    specs={
        whole_leaf.name:whole_leaf,whole_leaf.with_suffix('.sdfb').name:whole_leaf.with_suffix('.sdfb'),
        **{item['member'].removeprefix('outputs/'):Path(item['path']) for item in anatomy.values()},
        **{n:graphdir/n for n in ('element.n3','element.q42',a.SLUG+'.q42','manifest.q42.yaml','element.shacl.ttl','element.shex','element.rules.n3','authorship.n3','native-semantic-replay.json')},
        **{'verification/'+p.name:p for p in (proof_file,plantar_file,root/topology,root/'native-rig-field-readback-final.json',
                                             root/contacts,root/layers,root/active_topology,gait/'pose-receipt.json')},
    }
    for p in distal.glob('*.png'):specs['anatomical-views/'+p.name]=p
    seam=root/('triceps-native-shared-seam-'+mounted.name.rsplit('-',1)[-1]+'.json')
    assert seam.is_file()
    specs['verification/triceps-native-shared-seam.json']=seam
    for p in gait.glob('export/*.*'):specs['gait/'+p.name]=p
    footing=root/foot
    for p in (footing/'export').glob('*whole-base-intact*'):specs['whole-registered-optics/'+p.name]=p
    if (footing/'optical-registration.json').exists():
        specs['verification/whole-base-optical-registration.json']=footing/'optical-registration.json'
    specs['anatomical-views/combined-muscular-material-view.png']=root/material/'export/combined-muscular-material-view.png'
    specs['anatomical-views/osseous-reference-landmarks.10d']=mounts/'osseous-reference-landmarks.10d'
    for p in mounts.glob('*.png'):specs['anatomical-views/'+p.name]=p
    for p in (mounts/'layers').glob('*.png'):specs['anatomical-views/'+p.name]=p
    for name,row in local.items():
        leaf,field,section=(Path(row[k]['path']) for k in ['sourceLeaf','sourceField','nativeDescriptor'])
        specs['sections/'+name+'.json']=section
        specs['registered/'+name+'.10d']=leaf
        specs['registered/'+name+'.sdfb']=field
        if row['mode']=='intact-occupied-tissue':
            assert row['exactApertureReplay']['rawTissueTriangles']>=200
        else:
            assert row['genuineLumenTriangles']>=350 and row['exactApertureReplay']['rawTissueTriangles']>=200 and not row['fieldRoute']['boundaryReached']
    plane_review={}
    for name,plane in {**CONTROLS,**OPTICS}.items():
        mem='sections/'+name+'.json'
        path=cuts/'export'/mem
        row=json.loads(path.read_bytes())
        assert row['source_sha256']==full['sha256']
        assert row['cut_wall_triangles']>=200
        specs[mem]=path
        plane_review[name]={'member':'outputs/'+mem,'exactPlaneABCD':plane,'nativeTissueTriangles':row['cut_wall_triangles'],
                            'unassignedRawCapTriangles':row['lumen_triangles'],'scoreTarget':False,
                            'scope':'Exact morphology control; typed targets use registered independent sections.'}
    for p in root.glob('*.py'):specs['authoring/'+p.name]=p
    for p in (whole,mounted,cuts,gait,root/material,root/foot):specs['authoring/'+p.name+'.vibe']=p/'source.vibe'
    for p in root.glob('local-*'):
        if any(Path(row['sourceLeaf']['path']).parent.parent==p for row in local.values()):
            specs['authoring/'+p.name+'.vibe']=p/'source.vibe'
    manifest=root/'active-composition.json'
    ensure(manifest,{'entityIri':a.IRI,'activeNativeAssembly':a.IRI+'#registered-active-anatomy','geometry':anatomy,
                     'identityMetreTransform':[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]})
    specs['verification/active-composition.json']=manifest
    inputs=[];outputs=[]
    for i,(key,val) in enumerate(specs.items()):
        kind=val.suffix[1:] if val.suffix!='.py' else 'text'
        short='m'+str(i)
        inputs.append((short,kind,os.path.relpath(val,graphdir)))
        outputs.append(f'{{key:{json.dumps(key)},kind:{json.dumps(kind)},input:{json.dumps(short)}}}')
    bundle=graphdir/(a.SLUG+'.hmc')
    exp=a.produce(graphdir,a.source([],outputs),bundle.name,inputs)
    strict=graphdir/'strict'/bundle.name
    if not strict.exists():a.native(strict.parent,['produce','--reopen',bundle,'--out',strict,'--export-dir',strict.parent/'export'],'strict.log')
    assert a.pin(strict)['sha256']==a.pin(bundle)['sha256']
    auth=authenticate_member_bytes(bundle,exp,specs)
    assert auth==authenticate_member_bytes(strict,strict.parent/'export',specs)
    source=exp/whole_leaf.name
    primary_views,primary_rec=preview(graphdir,source,bundle,'outputs/'+source.name)
    native_verify=graphdir/'native-output-verification.json'
    if not native_verify.exists():
        report=json.loads(a.native(graphdir,['verify-outputs',exp],'verify-outputs.log'))
        assert report['overall_technical_status']=='pass'
        ensure(native_verify,report)
    native_model=graphdir/'native-model-validation.json'
    if not native_model.exists():ensure(native_model,check_model(graphdir,source,graph,shape))
    active=graphdir/'active-display'
    active.mkdir(exist_ok=True)
    selections=ask(active,exp/'element.q42',f'SELECT ?key ?hash WHERE {{ <{a.IRI}> <{a.NS}recommendedInteriorDisplay> ?view . ?view <{a.NS}hmcMemberKey> ?key . ?view <{a.NS}sourceSha256> ?hash }}','recommended-view')
    assert len(selections)==1
    active_key=selections[0]['?key']
    active_asset=exp/active_key.removeprefix('outputs/')
    assert auth[active_key]==selections[0]['?hash']
    secondary_views,secondary_rec=preview(active,active_asset,bundle,active_key)
    from assembly_evidence import match_visual
    muscular={n:exp/item['member'].removeprefix('outputs/') for n,item in anatomy.items()
              if item['member'].startswith('outputs/constituents/') and n.startswith(('right-','left-')) and 'landmark' not in n and not n.endswith(('femoral-axis','fibular-axis','tibial-axis','iliac-wing','patella'))}
    source_matches=match_visual(active_asset,muscular,shared_seams=True)
    active_report=active/'native-replay.json'
    ensure(active_report,{'queryReadback':selections,'memberSha256':auth[active_key],
                          'nativePreview':secondary_rec,'resolvedNativeConstituentSurfaces':source_matches,'threeViews':secondary_views,'activeSource':a.pin(active_asset)})
    verify=graphdir/'strict-member-readback.json';ensure(verify,{'canonical':a.pin(bundle),'strict':a.pin(strict),'memberDigests':auth})
    refs=[a.pin(p) for p in (proof_file,plantar_file,root/topology,root/'native-rig-field-readback-final.json',root/contacts,root/layers,root/active_topology,
                             graphdir/'native-semantic-replay.json',native_verify,native_model,active_report,verify,seam,gait/'pose-receipt.json')]
    pinset={'leaf':a.pin(source),'field':a.pin(source.with_suffix('.sdfb')),'bundle':a.pin(bundle),
            'elementVault':a.pin(graphdir/'element.q42'),'structureVault':a.pin(graphdir/(a.SLUG+'.q42'))}
    row={'job':a.JOB,'assetId':a.IRI,'producer':a.PRODUCER,'scope':scope,'openScope':open_scope,'mode':'repaired',
         'packageRoot':root.as_posix(),'files':pinset,'threeViews':primary_views,'strictHmc':a.pin(strict),'reviewEvidence':refs}
    selection=root/'selection.json'
    a.save(selection,{'rows':[row]})
    claims=[a.pin(selection),*pinset.values(),*refs,*primary_views.values(),primary_rec,a.pin(strict),*secondary_views.values(),secondary_rec]
    claims.extend(a.pin(exp/name) for name in specs)
    targets={}
    for role,target in a.TARGETS.items():
        associated={n:r for n,r in local.items() if (('bursa' in n or 'suprapatellar' in n) if role=='bursa' else
                    ('sheath' in n if role=='sheath' else 'exposed-plantar' in n))}
        key,nextrow=next(iter(associated.items()))
        for value in associated.values():
            plane=value['planeABCD']
            original=CONTROLS['coronal-gluteal-thigh-crural-foot' if role=='plantar' else 'axial-midfoot-four-plantar-layers']
            value['planeRegistration']={'referenceNormalAndOffset':original,'selectedNormalAndOffset':plane,
                                         'normalAngleDegrees':0.0,'planeOffsetMetres':original[3]-plane[3]}
        targets[a.IRI+'#'+target]={'mode':('tissue-occupied-dissection-interface' if role=='plantar' else 'enclosed-regional'),
          'member':nextrow['nativeDescriptorMember'],'sourceSha256':nextrow['sourceLeaf']['sha256'],'genuineLumenTriangles':nextrow['genuineLumenTriangles'],
          'qualifiedBilateralSections':associated,'boundaryComparison':a.pin(plantar_file if role=='plantar' else proof_file)}
        if role=='plantar':targets[a.IRI+'#'+target]['intactDissectionEvidence']=registered
    members={m['path']:{k:m[k] for k in ('path','sha256')} for m in claims}
    a.save(root/'producer-handoff.json',{'job':a.JOB,'assetId':a.IRI,'producer':a.PRODUCER,'scope':scope,'openScope':open_scope,
         'selection':a.pin(selection),'selectionSha256':a.pin(selection)['sha256'],'memberKey':'outputs/'+source.name,
         'targetReviews':targets,'planeReviews':plane_review,'reopenMatch':True,'artifacts':list(members.values())})

if __name__=='__main__':
    freeze(sys.argv[1:])
