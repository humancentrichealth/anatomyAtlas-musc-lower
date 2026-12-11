# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Native whole morphology controls and same-frame part relationships."""
import json,sys
import author as a

CONTROLS={
 'coronal-gluteal-thigh-crural-foot':[0.,0.,1.,.009],
 'sagittal-patellar-achilles-plantar-aponeurosis':[1.,0.,0.,.112],
 'axial-midfoot-four-plantar-layers':[0.,1.,0.,-.032],
}
# This supplementary section follows all dorsoplantar levels at one foot station.
OPTICS={'foot-transverse-four-plantar-depths':[0.,0.,1.,-.098]}

def make(tag,leaf):
    rows=[];out=[]
    for i,(key,plane) in enumerate({**CONTROLS,**OPTICS}.items()):
        v='cut'+str(i)
        rows.append(a.inv(v,'manifold.configure_interactive_cutaway','{source:"main",plane_abcd:'+json.dumps(plane)+'}'))
        out.append(f'{{key:"sections/{key}.json",resource:{v}.descriptor}}')
    return a.produce(a.HERE/tag,a.source(rows,out),'whole-morphology-cuts.hmc',[('main','10d',leaf)])

if __name__=='__main__':
    leaf=a.HERE/sys.argv[2]/'export'/(a.SLUG+'.10d')
    make(sys.argv[1],leaf)
