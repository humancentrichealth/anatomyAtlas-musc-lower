# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Re-encode the currently accepted native muscular assembly with its exact material palette."""
import sys
import author as a

def material_overlay(source,tag):
    q=a.HERE/source/'source.vibe'
    vibe=q.read_text(encoding='utf8')
    definition=vibe.split('let mut asset={files:[',1)[0]
    tail='let mut asset={files:[{key:"combined-muscular-material-view.10d",resource:whole_musculature.container_10d},{key:"combined-muscular-material-view.png",resource:whole_musculature.turntable_png}]};\n'
    a.produce(a.HERE/tag,definition+tail,'material-display.hmc')

if __name__=='__main__':material_overlay(*sys.argv[1:])
