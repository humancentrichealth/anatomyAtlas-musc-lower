# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Registered medial ankle retinacular sheet and each distinct tendon-side synovial surface."""
from math import pi
import sys
import author as a
import profiles as p
import cavities as c

RAILS={
 'flexor-retinaculum':((-31.4,109.0,3.3,4.2,1.24),(-38.1,96.0,-6.7,6.3,1.38),
                     (-40.1,79.0,-11.0,7.5,1.36),(-36.9,65.0,-20.5,6.1,1.30),
                     (-28.9,53.0,-26.0,4.0,1.14)),
 'superior-extensor-retinaculum':((-23,128,15,4,1.1),(-9,128,25,5.4,1.2),
                                 (9,128,27,5.4,1.2),(26,128,17,4,1.1))
}

def make(tag):
    rows=[];out=[]
    for side in ('right','left'):
        parts=[]
        for name,poses in RAILS.items():
            var=(side+'_'+name).replace('-','_')
            rows.append(a.loft(var,p.path_rings(poses,side,28,transported=True),True,2,'linear'))
            rows.append(a.encode(var+'_native',var,a.IRI+'#'+side+'-'+name))
            out.append(f'{{key:"{side}-{name}.10d",resource:{var}_native}}')
            parts.append((name,var,[.91,.72,.54,1.]))
        for i,name in enumerate(c.FLEXORS):
            var=(side+'_'+name).replace('-','_')
            _,fluid,_=c.sleeve_torus(name,side,24)
            rows.append(a.loft(var,fluid[::-1],False,2,'linear'))
            parts.append((name+'-synovial-interval',var,([.33,.65,.78,1.],[.48,.72,.79,1.],[.32,.60,.64,1.])[i]))
        name=side+'_retromalleolar_relationships'
        rows.append(a.display(name,parts))
        for ext,field in (('.png','turntable_png'),('.10d','container_10d')):
            out.append(f'{{key:"{side}-retromalleolar-relationships{ext}",resource:{name}.{field}}}')
    a.produce(a.HERE/tag,a.source(rows,out),'retinacular-attachments.hmc')

if __name__=='__main__':make(sys.argv[1])
