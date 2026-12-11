# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Native N3, SHACL, ShEx and matched semantic vaults for bilateral lower-limb muscular anatomy."""
import json
from pathlib import Path
import author as a
import profiles as p

FMA='http://purl.org/sig/ont/fma/fma'
UB='http://purl.obolibrary.org/obo/UBERON_'
LIT=lambda x:json.dumps(x,ensure_ascii=False)
PREFIX=f"""# {a.COPYRIGHT}
# {a.LICENSE} {a.LICENSE_IRI}
@prefix a: <{a.NS}> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""
REFS=(('https://pubmed.ncbi.nlm.nih.gov/18669973/','Cadaver mapping of the intermediate plantar fascia compartment and its actual filling muscles'),
      ('https://pmc.ncbi.nlm.nih.gov/articles/PMC13212641/','Quantitative cadaver anatomy of distinct retromalleolar sheaths and neighboring membranous tissues'),
      ('https://pubmed.ncbi.nlm.nih.gov/1641739/','Human proximal knee joint cavity and variable suprapatellar communication'),
      ('https://pmc.ncbi.nlm.nih.gov/articles/PMC10508328/','Four plantar intrinsic layers and dorsal interosseous relations'))


def part(name):
    return '<'+a.IRI+'#'+name+'>'

def text(path,s):
    if path.exists():
        assert path.read_text(encoding='utf8')==s
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('x',encoding='utf8',newline='\n') as f:f.write(s)
    return path

def ask(folder,vault,query,tag):
    cmd=['sparql','--vault',vault,'--query',query,'--format','json','--limit',512]
    out=folder/(tag+'.log')
    read=out.read_text(encoding='utf-8') if out.exists() else a.native(folder,cmd,out.name)
    return json.JSONDecoder().raw_decode(read.lstrip())[0]['bindings']



QUALIA='https://schema.qualiadb.org/anatomy#'
OCCUPANCY='tissue-occupied-dissection-interface'

def build(folder,parts,clinical,proof,whole):
    root='<'+a.IRI+'>'
    lines=[f'{root} a a:BilateralLowerLimbMusculature ; dct:license <{a.LICENSE_IRI}> ; dct:creator "Timothy Charles Holborn" ; skos:relatedMatch <{UB}0002103> .']
    for url,label in REFS:
        lines.append(f'{root} dct:source <{url}> . <{url}> rdfs:label {LIT(label)} .')
    for side in ('right','left'):
        lines.append(f'{part(side+"-lower-limb")} a a:LowerLimb ; a:partOf {root} .')
        for region in p.REGIONS:
            rid=side+'-'+region
            lines.append(f'{part(rid)} a a:MusculoskeletalSubdivision ; a:partOf {part(side+"-lower-limb")} .')
            if region.startswith('plantar-'):
                lines.append(f'{part(rid)} a:plantarDepthOrdinal {int(region[-1])} .')
        for key,(group,origin,insertion,_) in p.PARTS.items():
            name=side+'-'+key
            place=part(name)
            lines.append(f'{root} a:hasPhysicalConstituent {place} . {place} a:partOf {part(side+"-"+group)} ; '
                         f'a:anatomicalOrigin {part(side+"-"+origin)} ; a:anatomicalInsertion {part(side+"-"+insertion)} ; '
                         f'rdfs:label {LIT(side+" "+key.replace("-"," "))} .')
            if name in parts:
                item=parts[name]
                lines.append(f'{place} a:hmcMemberKey {LIT(item["member"])} ; a:sourceSha256 {LIT(item["sha256"])} .')
    for role,name in a.TARGETS.items():
        item=part(name)
        kind='TeachingDissectionInterface' if role=='plantar' else 'PotentialSynovialFluidSpace'
        lines.append(f'{root} a:namedTarget {item} . {item} a a:{kind} .')
    lines.append(f'{part(a.TARGETS["plantar"])} <{QUALIA}compartmentOccupancy> "{OCCUPANCY}" ; a:fullPrimarySha256 "{whole["sha256"]}" .')
    for side,row in proof.items():
        target=part(side+'-'+a.TARGETS['plantar'])
        lines.append(f'{target} a:partOf {part(a.TARGETS["plantar"])} ; <{QUALIA}compartmentOccupancy> "{OCCUPANCY}" ; '
                     f'<{QUALIA}dMin> {row["dMin"]:.9f} ; <{QUALIA}dMax> {row["dMax"]:.9f} ; '
                     f'a:intactSourceSha256 "{row["intact"]["sha256"]}" ; a:dissectionSourceSha256 "{row["dissection"]["sha256"]}" ; '
                     f'a:confirmedIntactTissueTriangles {row["qualifiedIntactTissueTriangles"]} ; '
                     f'a:qualifiedDissectionInterfaceTriangles {row["qualifiedDissectionInterfaceTriangles"]} .')
    for key,row in clinical.items():
        cut=part(key)
        lines.append(f'{cut} a a:NativeSection ; a:sourceSha256 "{row["sourceLeaf"]["sha256"]}" ; '
                     f'a:fieldSha256 "{row["sourceField"]["sha256"]}" ; a:hmcMemberKey {LIT(row["nativeDescriptorMember"])} ; '
                     f'a:qualifiedLumenTriangles {row["genuineLumenTriangles"]} .')
    for side in ('right','left'):
        key=side+'-continuous-soleus-achilles'
        if key in parts:
            item=parts[key]
            lines.append(f'{part(key)} a a:ContinuousMusculotendinousBody ; a:hmcMemberKey {LIT(item["member"])} ; a:sourceSha256 "{item["sha256"]}" .')
            for fragment in ('soleus','achilles-tendon'):
                lines.append(f'{part(side+"-"+fragment)} a:regionOf {part(key)} .')
        for fragment in ('flexor-retinaculum','superior-extensor-retinaculum','retromalleolar-relationships'):
            key=side+'-'+fragment
            if key in parts:
                item=parts[key]
                lines.append(f'{part(key)} a a:RegisteredAnatomicalDetail ; a:partOf {part(side+"-lower-limb")} ; a:hmcMemberKey {LIT(item["member"])} ; a:sourceSha256 "{item["sha256"]}" .')
    if parts:
        viewset=part('registered-active-anatomy')
        lines.append(f'{root} a:activeNativeAssembly {viewset} .')
        for key in ('combined-muscular-display','bilateral-foot-display','plantar-1-view','plantar-2-view','plantar-3-view','plantar-4-view','dorsal-view'):
            item=parts[key]
            view=part(key)
            lines.append(f'{viewset} a:hasDisplayChoice {view} . {view} a:hmcMemberKey {LIT(item["member"])} ; a:sourceSha256 "{item["sha256"]}" .')
        key='osseous-reference-landmarks'
        if key in parts:
            item=parts[key]
            lines.append(f'{viewset} a:hasReferenceOverlay {part(key)} . {part(key)} a:hmcMemberKey {LIT(item["member"])} ; a:sourceSha256 "{item["sha256"]}" .')
        chosen=part('combined-muscular-display')
        lines.append(f'{root} a:recommendedInteriorDisplay {chosen} .')
    lines.extend((
        f'{part("right-patella")} skos:relatedMatch <{FMA}24486> .',
        f'{part("right-achilles-tendon")} skos:relatedMatch <{FMA}258847> .',
        f'{part("right-medial-gastrocnemius")} skos:relatedMatch <{FMA}22556>, <{UB}0001665> .',
        f'{part(a.TARGETS["bursa"])} skos:relatedMatch <{FMA}75408>, <{FMA}43795> .',
    ))
    graph=PREFIX+'\n'.join(lines)+'\n'
    shape=PREFIX+'@prefix sh: <http://www.w3.org/ns/shacl#> .\n'+f'''
a:MuscleAtlasShape a sh:NodeShape ; sh:targetNode {root} ; sh:property a:TargetShape, a:PartShape .
a:TargetShape a sh:PropertyShape ; sh:path a:namedTarget ; sh:minCount 3 ; sh:maxCount 3 ; sh:nodeKind sh:IRI .
a:PartShape a sh:PropertyShape ; sh:path a:hasPhysicalConstituent ; sh:minCount {len(p.PARTS)*2} ; sh:nodeKind sh:IRI .
'''
    text(folder/'element.n3',graph)
    text(folder/'element.shacl.ttl',shape)
    text(folder/'element.shex',PREFIX+f'PREFIX a: <{a.NS}>\n<MuscleAtlasShape> {{ a:namedTarget IRI{{3}} ; a:hasPhysicalConstituent IRI{{{len(p.PARTS)*2}}} }}\n')
    text(folder/'element.rules.n3',PREFIX+'{ ?muscle a:partOf ?region . ?region a:partOf ?limb . } => { ?muscle a:registeredAnatomicalMember ?limb . } .\n')
    text(folder/'authorship.n3',PREFIX+f'{root} dct:creator "Timothy Charles Holborn" ; dct:license <{a.LICENSE_IRI}> .\n')
    strata=['Gross signed continuum','Parented gait and tendon insertions','Synovial and fascial teaching surfaces','No molecular calibration','Continuous muscular and collagen anatomy','Bilateral adult teaching chart','L6QuantumPhysics']
    manifest=[f'# {a.COPYRIGHT}',f'# {a.LICENSE} {a.LICENSE_IRI}','schema: yaml-ld-q42/v2','id: '+LIT(a.IRI),'strata:']
    manifest.extend(f'  {"L"+str(i) if i<6 else "L6QuantumPhysics"}: {LIT(q)}' for i,q in enumerate(strata))
    text(folder/'manifest.q42.yaml','\n'.join(manifest)+'\n')
    native={}
    for stem in ('element',a.SLUG):
        vault=folder/(stem+'.q42')
        if not vault.exists():a.native(folder,['compile','--source',folder/'element.n3','--out',vault,'--format','n3'],stem+'-compile.log')
        scope=ask(folder,vault,f'SELECT ?p WHERE {{ {root} <{a.NS}hasPhysicalConstituent> ?p }}',stem+'-constituents')
        targets=ask(folder,vault,f'SELECT ?p WHERE {{ {root} <{a.NS}namedTarget> ?p }}',stem+'-targets')
        occ=ask(folder,vault,f'SELECT ?p ?label WHERE {{ ?p <{QUALIA}compartmentOccupancy> ?label }}',stem+'-occupancy')
        assert len(scope)==2*len(p.PARTS) and len(targets)==3 and len(occ)==3
        native[stem]={'nativeVault':a.pin(vault),'physicalConstituents':scope,'targetIris':targets,'occupiedScopes':occ}
    refs=(('FMA','FMA/fma.q42',FMA+'24486','patella'),('UBERON','uberon/uberon.q42',UB+'0001665','triceps surae'))
    for tag,key,iri,word in refs:
        path=Path('C:/github/ontology/biomedical')/key
        values=ask(folder,path,f'SELECT ?label WHERE {{ <{iri}> <http://www.w3.org/2000/01/rdf-schema#label> ?label }}',tag+'-reference')
        assert any(word in r['?label'].lower() for r in values),(tag,iri,values)
        native[tag]={'reference':iri,'labels':values}
    report=folder/'native-semantic-replay.json'
    if not report.exists():a.save(report,native)
    return graph,shape
