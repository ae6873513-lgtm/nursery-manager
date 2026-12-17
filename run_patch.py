# -*- coding: utf-8 -*-
import sys, glob, io, os
sys.path.insert(0, "/tmp/nm")
from patch_part1 import patch
from patch_part2 import patch2
from patch_part3 import patch3
from patch_part4 import patch4

files = ['nursery-client.html','nursery-manager.html','kidzina.html','first-step.html'] + sorted(glob.glob('n/*.html'))
os.chdir('/tmp/nm')
for f in files:
    raw = io.open(f, encoding='utf-8').read()
    s = patch(raw)
    s = patch2(s)
    s = patch3(s)
    s = patch4(s)
    io.open(f, 'w', encoding='utf-8').write(s)
    print("patched", f, len(raw), "->", len(s))
