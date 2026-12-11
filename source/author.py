# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Wave59 Template A lineage via the verified Wave60 musculoskeletal and Wave76 native shells."""
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import os
import subprocess
import sys

HERE=Path(__file__).resolve().parent
SYNTH=Path('C:/github/synth/target-prod/debug/synth.exe')
SYNTH_SHA='8f482ddbda9bf10644d927b88e6f6a25159f6f4ace2f8bcd087a06382a177e04'
JOB='MUSC-LOWER'
PRODUCER='w77-p4-musc-lower-pelvis-to-intrinsic-foot'
SLUG='female-bilateral-gluteal-iliopsoas-thigh-crural-compartments-and-four-layer-intrinsic-plantar-dorsal-foot-muscles-aponeurosis-skl2'
IRI=f'urn:qualia:anatomy:medical-atlas:muscular:adult-reference:{SLUG}:r3'
COPYRIGHT='Copyright (c) 2026 Timothy Charles Holborn'
LICENSE='CC BY-NC-ND 4.0'
LICENSE_IRI='https://creativecommons.org/licenses/by-nc-nd/4.0/'
RIGHTS={'copyright':COPYRIGHT,'license':LICENSE,'licenseIri':LICENSE_IRI}
HEADER=f'// {COPYRIGHT}\n// {LICENSE} {LICENSE_IRI}'
NS='https://schema.qualiadb.org/medical-atlas#'
TARGETS={'bursa':'suprapatellar-infrapatellar-synovial-bursa-lumen',
         'sheath':'tarsal-tunnel-retromalleolar-tendon-sheath-lumen',
         'plantar':'plantar-central-intermuscular-compartment-cleft'}


def pin(path):
    path=Path(path).absolute(); data=path.read_bytes()
    return {'path':path.as_posix(),'sha256':sha256(data).hexdigest(),'bytes':len(data)}


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    data=json.dumps({**RIGHTS,**value},indent=2,ensure_ascii=False)+'\n'
    with path.open('x',encoding='utf8',newline='\n') as f: f.write(data)


def native(folder,args,log):
    folder.mkdir(parents=True,exist_ok=True)
    assert pin(SYNTH)['sha256']==SYNTH_SHA
    env={**os.environ,'SYNTH_INPUT_ROOT':'C:/github','SYNTH_OUTPUT_ROOT':str(HERE)}
    out=subprocess.run([str(SYNTH),*map(str,args)],env=env,cwd=folder,capture_output=True,encoding='utf8',timeout=2400)
    with (folder/log).open('x',encoding='utf8') as f: f.write(out.stdout+'\n'+out.stderr)
    if out.returncode: raise RuntimeError(out.stderr)
    return out.stdout


def inv(name,operation,args):
    return f'let {name} = capability.invoke("hypermedia.{operation}",{args});'


def loft(name,rings,caps,samples=2,mode='cubic'):
    rings=[[[round(x,9) for x in p] for p in ring] for ring in rings]
    return inv(name,'manifold.loft','{sections:'+json.dumps(rings,separators=(',',':'))+
               f',interpolation:"{mode}",samples:{samples},caps:{str(caps).lower()}}}')


def assembly(name,parts):
    return inv(name,'manifold.sweep_assembly_profile','{title:"'+name+'",parts:['+
               ','.join(f'{{key:"{key}",mesh:{var}}}' for key,var in parts)+']}')


def source(rows,outputs):
    return '\n'.join([HEADER,'requires [capability("capability.invoke")];',*rows,
                      'let mut asset={files:['+',\n'.join(outputs)+']};',''])


def encode(name,mesh,iri):
    return inv(name,'manifold.compile_10d',f'{{mesh:{mesh},entity_iri:"{iri}"}}')


def produce(folder,vibe,name,inputs=()):
    folder.mkdir(parents=True,exist_ok=True)
    code=folder/'source.vibe'
    if code.exists(): assert code.read_text(encoding='utf8')==vibe
    else: code.write_text(vibe,encoding='utf8',newline='\n')
    bundle=folder/name; out=folder/'export'
    if bundle.exists(): return out
    args=['produce','--profile','files','--quality-profile','production16','--source',code,'--out',bundle,'--export-dir',out]
    for key,kind,path in inputs: args.extend(['--input',key,kind,path])
    native(folder,args,'produce.log')
    return out



def seal(name,mesh,target,resolution,wall,base=None,padding=.003,refine=None):
    args={ 'entity_iri':IRI,'wall_iri':IRI+'#'+wall,'lumen_iri':IRI+'#'+target,
           'resolution':resolution,'padding':padding,'narrow_band_voxels':4.0 }
    items=['mesh:'+mesh]
    if base:
        items.append('base_10d:'+base)
        del args['entity_iri']
    items.extend(k+':'+json.dumps(v) for k,v in args.items())
    if refine:items.extend(''+s for s in refine)
    return inv(name,'manifold.seal_sdf_brick_10d','{'+','.join(items)+'}')


def display(tag,parts):
    props=','.join('{key:'+json.dumps(key)+',mesh:'+name+',color:'+json.dumps(color)+',shading:"flat"}'
                   for key,name,color in parts)
    return inv(tag,'manifold.sweep_assembly_profile','{title:'+json.dumps(tag.replace('_',' '))+',parts:['+props+']}')


def make_rig(leaf):
    nodes=[('pelvic-ring',None,0.,[0.,0.,0.,0.])]
    loops=[]
    from profiles import point,mul
    for side in ('right','left'):
        hip=len(nodes);knee=hip+1;ankle=knee+1;midfoot=ankle+1;mtp=midfoot+1
        nodes+=[(side+'-hip',0,.365,[1.7,.55,-.37,.41]),
                (side+'-knee',hip,.39,[2.1,.10,-.11,.14]),
                (side+'-talocrural',knee,.095,[.65,.31,-.22,.26]),
                (side+'-midfoot',ankle,.119,[.23,.18,-.14,.17]),
                (side+'-mtp-chain',midfoot,.055,[.58,.25,-.17,.26])]
        for target,parent in (('bursa',knee),('sheath',ankle),('plantar',midfoot)):
            nodes.append((target+'-'+side,parent,0.,[0.,0.,0.,0.]))
        for toe in range(1,6):nodes.append((side+'-intrinsic-digit-'+str(toe),mtp,.037,[.61,.18,-.16,.16]))
        for key,a_idx,b_idx,first,last in (
             ('extensor-tendon-to-patella',hip,knee,(1,504,42),(1,505,36)),
             ('patellar-tendon-to-tibia',knee,ankle,(1,479,42),(1,431,29)),
             ('achilles-to-calcaneus',knee,ankle,(0,269,-40),(0,56,-33)),
             ('calcaneal-plantar-aponeurosis',ankle,midfoot,(1,10,-18),(3,8,131))):
            loops.append({'iri':IRI+'#'+side+'-'+key,'joint_a':a_idx,'joint_b':b_idx,'closure_type':0,
                          'anchor_a_m':mul(point(first,side),.001),'anchor_b_m':mul(point(last,side),.001),
                          'stiffness_n_m':640.,'damping_n_s_m':14.,'rest_angle_rad':0.,
                          'tolerance_m':.0012,'provenance_word':6,'flags':0})
    for key,parent in (('bursa',2),('sheath',3),('plantar',4)):
        nodes.append((TARGETS[key],parent,0.,[0.,0.,0.,0.]))
    def record(k,parent,length,limits):
        item={'iri':IRI+'#'+k,'bone_length_m':length,'swing_twist_rad':limits,'confidence_q8':168,
              'epistemic_tier':6,'solver_regime':0}
        if parent is not None:item['parent']=parent
        return item
    def struct(values):
        return '{'+','.join(k+':'+json.dumps(v) for k,v in values.items())+'}'
    return inv('rigged','kinetics.compile_skl2_rig','{source:'+leaf+',joints:['+
               ','.join(struct(record(*p)) for p in nodes)+'],loop_closures:['+
               ','.join(struct(p) for p in loops)+']}')


def anatomy(tag,mode):
    import profiles as p
    import cavities as c
    rows=[];parts=[];by_layer={};names=[]
    corrected=mode in ('separated','primary-separated','stratified','primary-stratified','partitioned','primary-partitioned','whole-partitioned','intact-whole-partitioned','projected-partitioned')
    primary=mode in ('primary','primary-separated','primary-stratified','primary-partitioned')
    chart='depth-stratified-profile-chart.json' if 'stratified' in mode else 'separated-anatomic-profile-chart.json'
    overrides=json.loads((HERE/chart).read_bytes())['profiles'] if corrected else {}
    parts_to_export=[]
    hide_landmarks=mode in ('whole-partitioned','intact-whole-partitioned','projected-partitioned')
    n=12 if primary else 16
    for side in ('right','left'):
        partition={}
        if 'partitioned' in mode:
            from profile_partition import make,triceps_continuation
            partition=make(side,12)
            if hide_landmarks:
                triceps,seam=triceps_continuation(partition)
                source_var=side+'_continuous_soleus_achilles'
                rows.append(loft(source_var,triceps,True,2,'linear'))
                parts.append((side+'-continuous-soleus-achilles',source_var,p.REGIONS['crural-posterior']))
                triceps_asset=source_var+'_native'
                rows.append(encode(triceps_asset,source_var,IRI+'#'+side+'-continuous-soleus-achilles'))
                parts_to_export.append(f'{{key:"constituents/{side}-continuous-soleus-achilles.10d",resource:{triceps_asset}}}')
        for key,(region,org,ins,path) in p.PARTS.items():
            name=(side+'_'+key).replace('-','_')
            local_n=32 if key=='flexor-digitorum-brevis' else (24 if key in c.FLEXORS else n)
            rings=partition.get(key)
            if not rings:
                rings=p.path_rings(overrides.get(key,path),side,local_n,transported=corrected and key not in (set(c.FLEXORS)|{'flexor-digitorum-brevis'}))
            if primary and key=='flexor-digitorum-brevis':
                _,rings=c.central_plantar(side,32)
            rows.append(loft(name,rings,True,2,'linear'))
            if not hide_landmarks or region!='skeletal-landmark' and key not in ('soleus','achilles-tendon'):
                parts.append((side+'-'+key,name,p.REGIONS[region]))
            by_layer.setdefault(region,[]).append((side+'-'+key,name,p.REGIONS[region]))
            names.append((name,side,key))
            if corrected and not primary:
                field=name+'_constituent'
                rows.append(encode(field,name,IRI+'#'+side+'-'+key))
                parts_to_export.append(f'{{key:"constituents/{side}-{key}.10d",resource:{field}}}')
        for key in c.BURSAE:
            var=(side+'_'+key).replace('-','_')
            rows.extend([loft(var+'_outer',c.bursa_rows(key,side,False,16),True,2,'linear'),
                         loft(var+'_inner',c.bursa_rows(key,side,True,16),True,2,'linear')])
            parts.extend([(var+'-wall',var+'_outer',p.REGIONS['bursa']),(var+'-fluid-void',var+'_inner',p.REGIONS['bursa'])])
    rows.append(display('whole_musculature',parts))
    if hide_landmarks:
        rows.append(display('osseous_landmarks',by_layer['skeletal-landmark']))
    outputs=[]
    if mode in ('whole-partitioned','intact-whole-partitioned'):
        rows.append(encode('complete_muscular_base','whole_musculature.mesh',IRI))
        if mode=='whole-partitioned':
            from primary import boundary_rows
            field_rows,_=boundary_rows()
            rows.extend(field_rows)
            rows.append(seal('system_signed','whole_lower_limbs.mesh','unassigned-composite-musculoskeletal-space',56,
                             'whole-muscular-fascial-continuum','complete_muscular_base'))
            rows.append(make_rig('system_signed.asset'))
            outputs.extend([f'{{key:"{SLUG}.10d",resource:rigged.container_10d}}',
                            f'{{key:"{SLUG}.sdfb",resource:system_signed.field}}'])
        else:
            for side in ('right','left'):
                src=side+'_flexor_digitorum_brevis'
                item=side+'_intact_region'
                rows.append(seal(item,src,'unassigned-plantar-adjacent-air',48,side+'-intact-flexor-digitorum-brevis-filling','complete_muscular_base'))
                cut=side+'_intact_cut'
                rows.append(inv(cut,'manifold.configure_interactive_cutaway','{source:'+item+'.asset,plane_abcd:[0,0,1,-0.052]}'))
                for ext,resource in (('.10d',item+'.asset'),('.sdfb',item+'.field'),('.json',cut+'.descriptor')):
                    outputs.append(f'{{key:"{side}-whole-base-intact-tissue{ext}",resource:{resource}}}')
        parts_to_export=[]
    elif primary:
        rows += [inv('base','manifold.compile_10d','{mesh:whole_musculature.mesh,entity_iri:"'+IRI+'"}'),
                 seal('brick','whole_musculature.mesh','unassigned-composite-musculoskeletal-space',56,'musculoskeletal-tissue','base'),
                 make_rig('brick.asset')]
        outputs=[f'{{key:"{SLUG}.10d",resource:rigged.container_10d}}',f'{{key:"{SLUG}.sdfb",resource:brick.field}}',
                 '{key:"whole-muscular-parts.png",resource:whole_musculature.turntable_png}']
    else:
        rows += [encode('base','whole_musculature.mesh',IRI),
                 display('whole_foot_muscle_layers',sum((by_layer[k] for k in ('plantar-1','plantar-2','plantar-3','plantar-4','dorsal')),[]))]
        outputs += ['{key:"mounted.10d",resource:base}','{key:"whole-muscular-parts.png",resource:whole_musculature.turntable_png}',
                    '{key:"bilateral-foot-muscles.10d",resource:whole_foot_muscle_layers.container_10d}',
                    '{key:"bilateral-foot-muscles.png",resource:whole_foot_muscle_layers.turntable_png}']
        for layer in ('plantar-1','plantar-2','plantar-3','plantar-4','dorsal'):
            var=layer.replace('-','_')
            rows.append(display(var,by_layer[layer]))
            outputs.extend([f'{{key:"layers/{layer}.10d",resource:{var}.container_10d}}',f'{{key:"layers/{layer}.png",resource:{var}.turntable_png}}'])
    if hide_landmarks:
        outputs += ['{key:"osseous-reference-landmarks.10d",resource:osseous_landmarks.container_10d}',
                    '{key:"osseous-reference-landmarks.png",resource:osseous_landmarks.turntable_png}']
    outputs.extend(parts_to_export)
    produce(HERE/tag,source(rows,outputs),'musculature.hmc')


if __name__=='__main__':
    import sys
    anatomy(sys.argv[1],sys.argv[2])
