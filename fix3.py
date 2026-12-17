# -*- coding: utf-8 -*-
import io, glob, os
def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1: raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)
OLD = u'.msgall-row.is-sent{opacity:.6}\n.msgall-row.is-skip{opacity:.55}'
NEW = u'''.msgall-row.is-sent{opacity:.6}
.msgall-row.is-skip{opacity:.55}
@media (max-width:430px){
  #msgAllList .row.stack .rtop{flex-wrap:wrap;row-gap:8px}
  #msgAllList .row.stack .rtop .rmain{min-width:9em}
  #msgAllList .row.stack .rtop .btn{flex:1 1 auto;min-height:36px}
  #feeList .row.stack .rtop{flex-wrap:wrap;row-gap:8px}
  #feeList .row.stack .rtop .rmain{min-width:9em}
  #feeList .row.stack .rtop .btn{flex:1 1 auto;min-height:36px}
}'''
files = ['nursery-client.html','nursery-manager.html','kidzina.html','first-step.html'] + sorted(glob.glob('n/*.html'))
os.chdir('/tmp/nm')
for f in files:
    s = io.open(f, encoding='utf-8').read()
    s = sub1(s, OLD, NEW, "css2:"+f)
    io.open(f,'w',encoding='utf-8').write(s)
print("done", len(files))
