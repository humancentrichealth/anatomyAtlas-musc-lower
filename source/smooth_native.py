# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Reopen unchanged source profiles with shared smooth vertex indexing."""
import sys
from pathlib import Path
import author as a

def encode(old,new,bundle):
    src=a.HERE/old/'source.vibe'
    code=src.read_text(encoding='utf8')
    # Position and topology source lines are byte-identical; only per-part
    # normal indexing changes to fit the native visitor preview profile.
    assert 'shading:"flat"' in code
    code=code.replace('shading:"flat"','shading:"smooth"')
    a.produce(a.HERE/new,code,bundle)

if __name__=='__main__': encode(*sys.argv[1:])
