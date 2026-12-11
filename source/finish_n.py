# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Finalize the exact zero-crossing shared-vertex source after native direct field generation."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
import sys,time
import author as a

ROOT=a.HERE
NATIVE='whole-integrated-n'
ASSEMBLY='mounted-n'
CUTS='whole-optics-n-final'
OPTICS='whole-intact-n'
MATCH='mounted-n-topology.json'
GAIT='gait-m-native'
script=sys.executable

def waiting(path,timeout=2400):
    until=time.monotonic()+timeout
    while not path.is_file():
        if time.monotonic()>until:raise TimeoutError(path)
        time.sleep(8)

def invoke(*args):
    result=run([script,'-B',*args],cwd=ROOT,check=True)
    return result.returncode

def main():
    final=ROOT/NATIVE/'export'/(a.SLUG+'.10d')
    waiting(final)
    waiting(final.with_suffix('.sdfb'))
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs=[
            pool.submit(invoke,'rig_review.py',NATIVE,'native-rig-field-readback-final.json'),
            pool.submit(invoke,'plantar_registration.py',ASSEMBLY,NATIVE,'plantar-registration-final.json'),
            pool.submit(invoke,'whole_registration.py',NATIVE,ASSEMBLY,MATCH,OPTICS),
            pool.submit(invoke,'sections.py',CUTS,NATIVE),
        ]
        for job in jobs:job.result()
    waiting(ROOT/GAIT/'pose-receipt.json')
    invoke('release.py',NATIVE,ASSEMBLY,CUTS,OPTICS,'primary-exact-topology.json',GAIT,
           'mechanical-attachments-n.json','anatomical-layer-replay-n.json',MATCH,'material-view-n')

if __name__=='__main__':main()
