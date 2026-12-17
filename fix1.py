# -*- coding: utf-8 -*-
import io, glob, os
def span(s, start, end, new, label):
    i = s.find(start)
    if i < 0: raise SystemExit("FAIL start %s" % label)
    j = s.find(end, i)
    if j < 0: raise SystemExit("FAIL end %s" % label)
    return s[:i] + new + s[j:]
def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1: raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)

NEW = io.open('/tmp/nm/renderMsgAll.txt', encoding='utf-8').read()
files = ['nursery-client.html','nursery-manager.html','kidzina.html','first-step.html'] + sorted(glob.glob('n/*.html'))
os.chdir('/tmp/nm')
for f in files:
    s = io.open(f, encoding='utf-8').read()
    s = span(s, u'  function renderMsgAll(){', u'  function openNextMsg(){', NEW, "renderMsgAll:"+f)
    s = sub1(s, u'''      var ch = state.children[i];
      if(sent[ch.id]) continue;''', u'''      var ch = state.children[i];
      if(sent[ch.id]) continue;
      if(msgAllSkip(ch)) continue;''', "next:"+f)
    s = sub1(s, u'.msgall-row.is-sent{opacity:.6}', u'.msgall-row.is-sent{opacity:.6}\n.msgall-row.is-skip{opacity:.55}', "css:"+f)
    s = sub1(s, u'''    } else if(act==="unpay"){
      delete todayPay()[id];
      toast("تم إلغاء دفع الشهر للطفل");''', u'''    } else if(act==="unpay"){
      delete todayPay()[id];
      renderExp();
      renderRep();
      toast("تم إلغاء دفع الشهر للطفل");''', "unpay:"+f)
    io.open(f,'w',encoding='utf-8').write(s)
    print("fixed", f)
