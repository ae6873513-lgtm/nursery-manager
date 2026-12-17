# -*- coding: utf-8 -*-
import io, glob, os
def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1: raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)
OLD = u'''      var skip = msgAllSkip(ch);
      var isSent = !skip && !!sent[ch.id];
      if(!skip) total++;
      if(isSent) done++;
      var num = digitsPhone(ch.phone);'''
NEW = u'''      var skip = msgAllSkip(ch);
      var num = digitsPhone(ch.phone);
      var reach = (!skip && !!num);
      var isSent = reach && !!sent[ch.id];
      if(reach) total++;
      if(isSent) done++;'''
OLD2 = u'''        + (skip ? '' : '<button class="icon-btn' + (isSent ? ' ok' : '') + '" data-sent="' + ch.id + '">' + (isSent ? 'اتبعت ✓' : 'تم') + '</button>')'''
NEW2 = u'''        + (reach ? '<button class="icon-btn' + (isSent ? ' ok' : '') + '" data-sent="' + ch.id + '">' + (isSent ? 'اتبعت ✓' : 'تم') + '</button>' : '')'''
files = ['nursery-client.html','nursery-manager.html','kidzina.html','first-step.html'] + sorted(glob.glob('n/*.html'))
os.chdir('/tmp/nm')
for f in files:
    s = io.open(f, encoding='utf-8').read()
    s = sub1(s, OLD, NEW, "reach:"+f)
    s = sub1(s, OLD2, NEW2, "btn:"+f)
    io.open(f,'w',encoding='utf-8').write(s)
print("done", len(files))
