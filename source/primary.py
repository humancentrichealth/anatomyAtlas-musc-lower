# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Full bilateral native common boundary and same-frame actual fluid cavities."""
import sys
import author as a
import cavities as c
from primary_chart import exterior

def boundary_rows(resampled=False):
    rows=[];full=[];coarse=[]
    for side in ('right','left'):
        name=side+'_grooved_muscular_fascial_boundary'
        rows.append(a.loft(name,exterior(side),True,2,'linear'))
        full.append((name,name))
        if resampled:
            low=name+'_sampling'
            rows.append(a.loft(low,exterior(side,20),True,2,'linear'))
            coarse.append((low,low))
        for key in c.BURSAE:
            label=(side+'_'+key).replace('-','_')
            rows.append(a.loft(label,c.bursa_rows(key,side,True,16),True,2,'linear'))
            full.append((label,label))
            if resampled: coarse.append((label,label))
        for key in c.FLEXORS:
            label=(side+'_'+key+'_fluid').replace('-','_')
            _,fluid,_=c.sleeve_torus(key,side,24)
            rows.append(a.loft(label,fluid,False,2,'linear'))
            full.append((label,label))
            if resampled: coarse.append((label,label))
    rows.append(a.assembly('whole_lower_limbs',full))
    return rows,coarse


def native_primary(tag,direct=True,resampled=False):
    rows,coarse=boundary_rows(resampled)
    rows.append(a.encode('primary','whole_lower_limbs.mesh',a.IRI))
    if direct:
        if resampled: rows.append(a.assembly('whole_sampling',coarse))
        field_input='whole_sampling.mesh' if resampled else 'whole_lower_limbs.mesh'
        rows.append(a.seal('sealed_whole',field_input,'unassigned-composite-musculoskeletal-space',56,'muscular-fascial-tissue','primary'))
        rows.append(a.make_rig('sealed_whole.asset'))
        out=[f'{{key:"{a.SLUG}.10d",resource:rigged.container_10d}}',f'{{key:"{a.SLUG}.sdfb",resource:sealed_whole.field}}']
        if resampled:
            rows.append(a.encode('sampled','whole_sampling.mesh',a.IRI+'#whole-field-sampling-optic'))
            out.append('{key:"whole-field-sampling-optic.10d",resource:sampled}')
    else:
        out=['{key:"mounted.10d",resource:primary}']
    a.produce(a.HERE/tag,a.source(rows,out),'whole-boundary.hmc')

if __name__=='__main__':
    native_primary(sys.argv[1],len(sys.argv)==2 or sys.argv[2]=='resampled',len(sys.argv)>2 and sys.argv[2]=='resampled')
