# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Profiles in millimetres: transverse lateral, superior, anterior. Reference knee at Y=480."""
from math import cos,sin,pi,sqrt

REGIONS={
 'pelvic-flexors':(.76,.31,.36,1.),'gluteal':(.73,.24,.22,1.),'pelvic-rotators':(.62,.28,.36,1.),
 'thigh-anterior':(.82,.34,.34,1.),'thigh-medial':(.75,.35,.42,1.),'thigh-posterior':(.66,.28,.31,1.),
 'crural-anterior':(.81,.33,.30,1.),'crural-lateral':(.66,.30,.34,1.),'crural-posterior':(.72,.31,.35,1.),
 'dorsal':(.75,.40,.36,1.),'plantar-1':(.86,.40,.27,1.),'plantar-2':(.71,.36,.47,1.),
 'plantar-3':(.72,.40,.32,1.),'plantar-4':(.63,.29,.40,1.),'fascia':(.85,.72,.48,1.),
 'skeletal-landmark':(.78,.73,.63,1.),'bursa':(.41,.68,.75,1.),'sheath':(.61,.68,.79,1.)
}

def subtract(a,b): return tuple(x-y for x,y in zip(a,b))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def mul(a,s): return tuple(x*s for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def unit(x): return mul(x,1/sqrt(dot(x,x)))
def point(p,side):
    x,y,z=p
    if side=='right':
        return (-(112+x),y,z)
    # Small neutral coordinate and morphology variations across two independent charts.
    return (115+x*(1+.025*sin(y/195)),y*(1+.004*sin(z/67)),z*(1-.019*sin(y/240)))

def path_rings(path,side,n=16,reversed_shell=False,transported=False):
    rows=[]
    previous_u=None
    for i,pose in enumerate(path):
        p=pose[:3]
        before=path[max(i-1,0)][:3];after=path[min(i+1,len(path)-1)][:3]
        direction=unit(subtract(after,before))
        base=(1.,0.,0.) if abs(direction[0])<.83 else (0.,1.,0.)
        if transported and previous_u is not None:
            base=previous_u
        u=unit(subtract(base,mul(direction,dot(base,direction))))
        previous_u=u
        v=cross(u,direction)
        rx,ry=pose[3:5]
        row=[point(add(p,add(mul(u,rx*cos(2*pi*k/n)),mul(v,ry*sin(2*pi*k/n)))),side)
            for k in range(n)]
        if (side=='right') != reversed_shell: row.reverse()
        rows.append([mul(v,.001) for v in row])
    return rows

# Name, compartment, muscular origins and tendon insertion landmarks, geometric profile.
PARTS={}
def entry(key,group,origin,insertion,*pts):
    PARTS[key]=(group,origin,insertion,pts)

entry("psoas-major","pelvic-flexors","lumbar-transverse-process","lesser-trochanter",(-45,988,20,15,16),(-40,920,24,17,21),(-26,856,23,17,20),(-18,806,8,12,14),(-9,770,-2,5,6))
entry("iliacus","pelvic-flexors","iliac-fossa","lesser-trochanter",(19,933,16,25,14),(2,885,27,26,17),(-7,837,15,17,13),(-10,790,7,8,7),(-9,770,-2,4,5))
entry("gluteus-maximus","gluteal","posterior-ilium","gluteal-tuberosity",(5,904,-25,24,15),(19,875,-44,34,21),(31,836,-56,34,20),(40,791,-44,24,15),(38,747,-35,13,7),(22,711,-27,5,4))
entry("gluteus-medius","gluteal","external-ilium","greater-trochanter",(23,926,-11,18,9),(47,891,-14,23,12),(55,848,-11,21,11),(49,805,-12,12,7),(35,778,-14,5,4))
entry("gluteus-minimus","gluteal","anterior-external-ilium","greater-trochanter",(27,894,3,11,7),(44,854,3,14,8),(44,815,-1,9,5),(33,776,-5,4,3))
entry("tensor-fasciae-latae","gluteal","anterior-superior-iliac-spine","iliotibial-tract",(47,893,28,5,5),(53,841,28,12,11),(56,794,23,10,8),(57,750,16,6,4),(56,714,13,3,2))
entry("iliotibial-tract","fascia","iliac-crest","gerdy-tubercle",(56,872,13,5,1.5),(63,787,9,9,2),(63,681,6,9,2),(52,547,3,8,2),(37,461,15,5,1.5))
entry("piriformis","pelvic-rotators","sacral-ventral-surface","greater-trochanter",(-43,837,-31,4,5),(-8,817,-37,9,9),(17,801,-31,8,6),(34,780,-22,4,3))
entry("superior-gemellus","pelvic-rotators","ischial-spine","trochanteric-fossa",(-17,791,-37,4,4),(9,785,-33,6,5),(33,773,-25,3,2))
entry("obturator-internus","pelvic-rotators","inner-obturator-membrane","trochanteric-fossa",(-36,776,1,8,7),(-27,771,-23,10,7),(-15,770,-42,7,6),(7,768,-35,6,4),(33,766,-24,3,2))
entry("inferior-gemellus","pelvic-rotators","ischial-tuberosity","trochanteric-fossa",(-17,758,-43,4,3),(8,760,-37,6,4),(33,760,-25,3,2))
entry("obturator-externus","pelvic-rotators","outer-obturator-membrane","trochanteric-fossa",(-35,784,11,9,7),(-21,755,11,10,7),(5,743,-2,7,6),(28,757,-24,3,2.5))
entry("quadratus-femoris","pelvic-rotators","ischial-tuberosity","intertrochanteric-crest",(-18,744,-44,4,6),(5,744,-41,8,9),(24,741,-35,7,6),(36,737,-29,3,3))
entry("rectus-femoris","thigh-anterior","anterior-inferior-iliac-spine","patellar-base",(5,839,39,4,4),(1,756,52,15,10),(-1,668,61,17,14),(1,587,56,13,10),(2,519,44,7,6),(1,504,42,6,4))
entry("vastus-lateralis","thigh-anterior","greater-trochanter","lateral-patellar-base",(31,774,25,8,7),(39,699,39,16,15),(42,628,42,17,15),(36,568,35,16,13),(17,510,43,7,5))
entry("vastus-medialis","thigh-anterior","intertrochanteric-line","medial-patellar-base",(-19,767,28,6,5),(-25,690,36,13,12),(-24,602,32,16,15),(-22,541,35,14,12),(-14,506,44,6,5))
entry("vastus-intermedius","thigh-anterior","anterior-femoral-shaft","deep-patellar-base",(2,775,19,7,6),(8,696,31,17,13),(8,621,29,17,12),(7,555,32,13,8),(7,507,38,5,3))
entry("sartorius","thigh-anterior","anterior-superior-iliac-spine","pes-anserinus",(39,879,38,4,4),(16,778,72,5,4),(-15,684,70,7,4),(-37,584,59,5,4),(-39,515,32,4,3),(-25,449,21,3,2))
entry("articularis-genus","thigh-anterior","distal-anterior-femur","suprapatellar-capsule",(0,567,8,4,3),(0,543,12,5,4),(0,522,15,3,2))
entry("pectineus","thigh-medial","superior-pubic-ramus","pectineal-line",(-46,810,21,6,4),(-39,774,22,11,7),(-21,741,14,5,4))
entry("adductor-longus","thigh-medial","pubic-body","linea-aspera",(-49,792,20,5,5),(-42,732,19,14,11),(-35,657,14,13,11),(-13,601,4,5,4))
entry("adductor-brevis","thigh-medial","inferior-pubic-ramus","proximal-linea-aspera",(-42,775,4,6,5),(-36,737,-2,11,9),(-22,689,0,8,6),(-13,666,-2,3,3))
entry("adductor-magnus","thigh-medial","ischiopubic-ramus","adductor-tubercle",(-35,764,-19,9,7),(-38,706,-21,21,14),(-35,640,-17,21,15),(-27,573,-13,14,11),(-21,512,-8,5,4))
entry("gracilis","thigh-medial","inferior-pubic-ramus","pes-anserinus",(-53,769,12,4,3),(-57,689,17,7,6),(-55,598,10,7,6),(-43,534,2,5,4),(-36,475,6,3,2),(-27,442,15,3,2))
entry("biceps-femoris-long-head","thigh-posterior","ischial-tuberosity","fibular-head",(-13,768,-52,5,4),(8,707,-57,15,13),(22,640,-55,16,14),(30,564,-43,10,8),(30,505,-30,5,4),(32,458,-12,4,3))
entry("biceps-femoris-short-head","thigh-posterior","lateral-linea-aspera","fibular-head",(21,670,-30,5,4),(30,620,-36,12,8),(35,567,-35,11,8),(36,514,-25,6,4),(34,458,-12,3,2))
entry("semitendinosus","thigh-posterior","ischial-tuberosity","pes-anserinus",(-21,767,-49,5,4),(-24,711,-58,11,12),(-26,642,-53,11,10),(-28,576,-40,7,6),(-28,511,-26,4,3),(-30,451,12,3,2))
entry("semimembranosus","thigh-posterior","ischial-tuberosity","posteromedial-tibial-condyle",(-12,761,-35,4,3),(-17,704,-43,10,11),(-15,635,-42,14,11),(-15,564,-33,12,10),(-18,503,-22,5,4),(-22,475,-17,4,3))

entry("tibialis-anterior","crural-anterior","lateral-tibial-condyle","medial-cuneiform-first-metatarsal",(-1,458,23,5,4),(1,399,28,13,11),(0,309,26,13,11),(-5,226,22,9,8),(-10,147,16,4,4),(-20,83,51,3,3),(-35,54,94,2,2))
entry("extensor-digitorum-longus","crural-anterior","anterior-fibular-shaft","phalanges-digits-two-to-five",(22,451,19,4,4),(24,387,23,12,9),(22,295,19,11,9),(19,212,14,7,6),(16,119,20,3,3),(9,68,80,2.4,2.6),(12,47,156,2,2))
entry("extensor-hallucis-longus","crural-anterior","mid-anterior-fibula","hallux-distal-phalanx",(13,337,9,3,3),(12,293,11,5,5),(8,235,16,6,5),(1,158,18,3,3),(-8,100,38,2,2),(-25,56,103,2,2),(-36,37,173,1.6,1.6))
entry("fibularis-tertius","crural-anterior","distal-anterior-fibula","fifth-metatarsal",(27,241,9,3,3),(25,199,9,6,5),(24,153,9,4,4),(32,87,30,3,3),(36,43,102,2,2))
entry("fibularis-longus","crural-lateral","fibular-head","first-metatarsal-base",(32,452,-4,5,5),(37,391,1,10,12),(38,314,0,12,14),(36,229,-1,8,9),(35,143,-11,3.4,3.4),(38,95,-14,3,3),(39,63,28,2.9,2.9),(20,47,65,2.7,2.7),(-32,44,95,2.5,2.5))
entry("fibularis-brevis","crural-lateral","distal-fibular-shaft","fifth-metatarsal",(34,320,-7,3,4),(38,260,-10,8,8),(39,188,-11,7,6),(41,114,-10,3,3),(47,72,26,3,3),(42,45,92,2,2))
entry("medial-gastrocnemius","crural-posterior","medial-femoral-condyle","calcaneal-tuberosity",(-17,512,-22,5,4),(-18,451,-33,15,13),(-20,389,-40,18,17),(-15,323,-39,15,14),(-8,267,-31,7,6),(-4,219,-31,4,3),(-3,94,-27,3,4),(-2,54,-34,3,4))
entry("lateral-gastrocnemius","crural-posterior","lateral-femoral-condyle","calcaneal-tuberosity",(19,506,-19,5,4),(19,451,-34,14,12),(18,395,-39,16,15),(15,332,-36,14,12),(8,270,-31,8,6),(5,217,-34,4,3),(4,94,-27,3,4),(4,55,-33,3,4))
entry("soleus","crural-posterior","soleal-line-fibular-head","calcaneal-tuberosity",(-1,459,-16,5,5),(0,389,-22,16,12),(0,323,-23,25,13),(0,263,-20,22,13),(0,205,-26,12,10),(0,138,-28,7,5),(0,57,-32,5,4))
entry("plantaris","crural-posterior","lateral-supracondylar-line","medial-calcaneus",(17,533,-19,4,3),(9,482,-37,6,4),(-2,434,-35,3,2),(-13,362,-37,1.5,1.5),(-15,223,-33,1.4,1.4),(-12,59,-28,1.5,1.5))
entry("popliteus","crural-posterior","lateral-femoral-condyle","posterior-proximal-tibia",(24,489,-15,3,3),(15,472,-20,8,5),(3,453,-16,9,6),(-9,437,-11,3,3))
entry("tibialis-posterior","crural-posterior","posterior-tibia-fibula","navicular-tuberosity",(-6,435,-16,3.5,3.4),(0,360,-14.4,7.,3.5),(0,282,-14.0,7.5,3.5),(-6,210,-13.5,6.7,3.4),(-15,149,-4,3.5,3.5),(-20,100,-2,3.1,3.1),(-31,65,25,2.8,2.8),(-34,52,67,2.7,2.7))
entry("flexor-digitorum-longus","crural-posterior","posteromedial-tibial-shaft","distal-phalanges-two-to-five",(-21,411,-11,3,3),(-24,354,-15,5.6,5.7),(-24,285,-15,6.2,6.5),(-26,215,-13,5.4,4.6),(-23,151,-12,3.1,3.1),(-27,104,-17,2.5,2.5),(-37,68,11,2.6,2.6),(-25,39,64,2.3,2.3),(0,33,99,2.3,2.3),(10,20,169,1.7,1.7))
entry("flexor-hallucis-longus","crural-posterior","posterior-fibula","hallux-distal-phalanx",(20,383,-10,3,3),(21,322,-12,10,8),(18,254,-12,11,8),(9,193,-15,8,6),(-5,147,-19,3.7,3.7),(-16,105,-19,3.3,3.3),(-26,70,-3,3,3),(-30,38,42,2.8,2.8),(-38,30,106,2.5,2.5),(-41,17,180,1.6,1.6))

entry("abductor-hallucis","plantar-1","medial-calcaneal-tubercle","hallux-proximal-phalanx-medial",(-19,23,-11,4,3),(-33,19,24,7,6),(-37,17,73,6,5),(-42,16,126,5,4),(-43,18,157,2.2,2.2))
entry("flexor-digitorum-brevis","plantar-1","medial-calcaneal-tubercle","middle-phalanges-two-to-five",(0,18,-12,3,2),(0,14,18,11,5),(0,14,52,14,6),(0,13,80,13,6),(3,13,106,9,4),(5,16,129,3,2))
entry("abductor-digiti-minimi","plantar-1","lateral-calcaneal-tubercle","fifth-proximal-phalanx-lateral",(17,18,-12,4,3),(28,15,25,8,5),(34,15,65,7,5),(40,16,104,6,4),(39,17,137,2.5,2.5))
entry("quadratus-plantae-medial","plantar-2","medial-plantar-calcaneus","flexor-digitorum-longus-tendon",(-12,26,-8,3,3),(-14,24,13,6,5),(-11,24,37,7,5),(-6,25,63,5,4),(0,26,81,2.5,2.5))
entry("quadratus-plantae-lateral","plantar-2","lateral-plantar-calcaneus","flexor-digitorum-longus-tendon",(14,26,-11,3,3),(11,24,14,6,5),(11,25,42,6,5),(7,26,66,5,4),(1,26,80,2.3,2.3))
for number,x,z in ((1,-24,159),(2,-9,153),(3,9,149),(4,26,142)):
    entry(f"lumbrical-{number}","plantar-2","flexor-digitorum-longus-tendon",f"medial-extensor-expansion-digit-{number+1}",
          (x*.69,24,84+number*3,2.1,2),(x*.88,24,106+number*3,4.8,3.4),(x,25,z-20,3.1,2.6),(x,26,z,1.4,1.4))
for name,x in (("medial",-42),("lateral",-30)):
    entry("flexor-hallucis-brevis-"+name,"plantar-3","cuboid-lateral-cuneiform","hallux-sesamoid-"+name,
          (x*.76,38,68,3,2),(x*.87,35,94,6,4),(x,31,125,5,4),(x,28,147,2.1,2.1))
entry("adductor-hallucis-oblique","plantar-3","metatarsal-bases-two-to-four","lateral-hallux-sesamoid",
      (18,37,77,3,2),(9,35,95,9,5),(-6,33,109,7,5),(-19,30,126,5,4),(-32,28,146,2.1,2))
entry("adductor-hallucis-transverse","plantar-3","mtp-plantar-plates-three-to-five","lateral-hallux-sesamoid",
      (35,30,132,2,2),(20,29,138,5,3),(1,29,143,5,3),(-17,28,145,5,3),(-32,28,146,2,2))
entry("flexor-digiti-minimi-brevis","plantar-3","fifth-metatarsal-base","fifth-proximal-phalanx",
      (37,32,75,2,2),(36,30,95,4,4),(37,28,117,4,3),(37,27,139,1.8,1.8))
for number,x,z in ((1,-16,152),(2,2,147),(3,20,144),(4,34,139)):
    entry(f"dorsal-interosseous-{number}","plantar-4",f"adjacent-metatarsals-{number}-{number+1}",f"proximal-phalanx-{number+1}",
          (x*.85,43,81,2.5,2.5),(x,44,106,5,5),(x,42,128,5,4),(x,35,z,2,2))
for number,x,z in ((1,-2,149),(2,15,145),(3,31,140)):
    entry(f"plantar-interosseous-{number}","plantar-4",f"medial-metatarsal-{number+2}",f"medial-proximal-phalanx-{number+2}",
          (x,39,86,2,2),(x-2,38,108,3,3),(x-2,36,126,3,3),(x-3,32,z,1.6,1.6))
entry("extensor-hallucis-brevis","dorsal","superolateral-calcaneus","hallux-proximal-phalanx-dorsal",
      (19,59,11,3,3),(11,59,38,7,6),(-7,59,72,5,4),(-23,52,115,3,3),(-34,42,151,1.7,1.7))
for number,x,z in ((2,-13,151),(3,4,149),(4,21,146)):
    entry(f"extensor-digitorum-brevis-slip-{number}","dorsal","superolateral-calcaneus",f"dorsal-extensor-expansion-{number}",
          (25,58,12+number*2,2,2),(23,56,39+number*2,6.4,4),(x*.72+6,54,77+number*3,5,4),
          (x,43,117+number*3,2.7,2.7),(x,37,z,1.5,1.5))

entry("plantar-aponeurosis-central","fascia","medial-calcaneal-tubercle","plantar-plates-two-to-five",
      (1,10,-18,5,1.8),(1,6,17,14,1.8),(1,5,56,23,1.7),(2,6,96,28,1.7),(3,8,131,30,1.5))
entry("plantar-aponeurosis-medial","fascia","medial-calcaneal-tubercle","medial-hallux-complex",(-13,11,-14,3,1.2),(-25,8,33,6,1.5),(-34,8,80,7,1.6),(-41,10,145,5,1.1))
entry("plantar-aponeurosis-lateral","fascia","lateral-calcaneal-tubercle","fifth-plantar-plate",(14,10,-16,4,1.3),(25,8,29,6,1.4),(34,8,79,7,1.5),(39,10,131,5,1.1))
entry("medial-plantar-septum","fascia","plantar-aponeurosis","medial-midfoot-fascia",(-15,14,19,1.8,6),(-19,16,50,1.4,9),(-22,16,75,1.5,9),(-24,16,106,1.3,9))
entry("intermediate-plantar-septum","fascia","plantar-aponeurosis","plantar-midfoot-fascia",(14,14,18,1.7,6),(17,16,51,1.4,9),(20,16,78,1.4,9),(23,16,111,1.3,9))
entry("patellar-ligament","fascia","patellar-apex","tibial-tuberosity",(1,479,42,14,3),(1,464,40,13,3),(1,444,35,11,3),(1,431,29,8,2.5))
entry("achilles-tendon","fascia","triceps-surae-common-aponeurosis","calcaneal-tuberosity",(0,269,-40,11,3),(0,220,-39,10,4),(0,159,-37,8,4),(0,101,-32,7,4),(0,56,-33,7,3))

for name,path in {
    "iliac-wing":((11,936,-12,28,9),(15,920,-9,31,9),(10,897,-5,26,9),(3,870,-5,15,8),(6,838,-11,7,7)),
    "femoral-axis":((9,777,-7,15,13),(9,745,-6,11,10),(9,654,-2,10,11),(7,543,-1,12,11),(4,496,-2,19,14)),
    "patella":((1,505,36,9,5),(1,494,40,15,7),(1,480,40,13,6),(1,477,40,6,4)),
    "tibial-axis":((0,477,2,16,10),(0,445,4,14,13),(1,431,8,13,19),(1,417,6,12,14),(0,326,3,8,9),(0,213,1,7,8),(-1,103,1,12,9)),
    "fibular-axis":((30,451,-4,5,5),(29,420,-4,6,6),(29,305,-4,5,5),(27,184,-5,5,5),(29,93,-5,6,6)),
    "calcaneal-landmark":((0,32,-39,15,16),(1,32,-28,18,17),(1,32,-17,17,17),(2,32,7,15,10),(4,32,24,9,7)),
    "navicular-landmark":((-34,51,69,8,8),(-25,48,73,9,9),(-12,45,75,8,7))
}.items():
    entry(name,"skeletal-landmark",name,name,*path)
