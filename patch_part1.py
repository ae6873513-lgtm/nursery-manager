# -*- coding: utf-8 -*-
import io, sys

def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1:
        raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)

def span(s, start, end, new, label):
    i = s.find(start)
    if i < 0: raise SystemExit("FAIL start %s" % label)
    j = s.find(end, i)
    if j < 0: raise SystemExit("FAIL end %s" % label)
    if s.find(start, i+1) >= 0: raise SystemExit("FAIL dup start %s" % label)
    return s[:i] + new + s[j:]

def patch(s):
    # ---- 1) messages section markup ----
    msg_html = u'''  <!-- رسائل -->
  <section id="tab-msg" hidden>
    <div class="seg msgmode" id="msgMode">
      <button type="button" data-mode="one" class="on">طفل واحد</button>
      <button type="button" data-mode="all">كل الأولياء</button>
    </div>

    <div id="msgOne">
      <label class="field" for="msgChild">اختار الطفل</label>
      <select id="msgChild"></select>
      <div class="chips" id="tplChips">
        <button class="chip on" data-tpl="absent">غياب</button>
        <button class="chip" data-tpl="late">تأخير السداد</button>
        <button class="chip" data-tpl="bring">إحضار حاجات</button>
        <button class="chip" data-tpl="thanks">شكر</button>
      </div>
      <textarea class="msgbox" id="msgText" rows="8" dir="rtl" aria-label="نص الرسالة"></textarea>
      <div class="msg-actions">
        <button class="btn" id="copyBtn">نسخ الرسالة</button>
        <a class="btn ghost" id="waBtn" target="_blank" rel="noopener">إرسال على واتساب</a>
      </div>
      <div class="msg-reset"><button class="reset" id="resetMsgBtn" type="button">رجّع النص الأصلي</button></div>
      <p class="hint">النص ده مجرد بداية: عدّله أو اكتب رسالتك من الأول، وزود سبب الغياب أو أي تفاصيل تحبها. وزر واتساب بيبعت النص اللي انت كاتبه، ولو مسجل رقم ولي الأمر بيفتح على الرقم ده.</p>
    </div>

    <div id="msgAll" hidden>
      <div class="chips" id="tplChipsAll">
        <button class="chip on" data-tpl="absent">غياب</button>
        <button class="chip" data-tpl="late">تأخير السداد</button>
        <button class="chip" data-tpl="bring">إحضار حاجات</button>
        <button class="chip" data-tpl="thanks">شكر</button>
      </div>
      <label class="field" for="msgTextAll">نص الرسالة لكل الأولياء</label>
      <textarea class="msgbox" id="msgTextAll" rows="7" dir="rtl" aria-label="نص الرسالة لكل الأولياء"></textarea>
      <p class="hint" style="margin:6px 2px 0">«الاسم» بيتحوّل لاسم الطفل، و«المبلغ» بيتحوّل للمبلغ المتبقي على كل طفل. عدّل النص براحتك قبل ما تبدأ.</p>
      <div class="msg-actions">
        <button class="btn" id="copyAllBtn">نسخ كل الرسايل</button>
        <button class="btn ghost" id="nextBtn">افتح اللي بعده</button>
      </div>
      <div class="msg-reset"><button class="reset" id="resetMsgAllBtn" type="button">رجّع النص الأصلي</button></div>
      <div class="headrow" style="margin-top:14px">
        <div class="sect-title">الأولياء <span id="msgAllCount"></span></div>
        <span class="pill due" id="msgAllProgress">—</span>
      </div>
      <div class="list" id="msgAllList"></div>
      <p class="hint">واتساب من رقم عادي مش بيبعت لكل الناس مرة واحدة، فكل ضغطة على «واتساب» بتفتح محادثة ولي الأمر والرسالة جاهزة — دوس إرسال وارجع، وبعدها «افتح اللي بعده» يوديك للي بعده على طول. وزر «تم» بيعلّم مين اتبعتله النهاردة.</p>
    </div>
  </section>

'''
    s = span(s, u'  <!-- رسائل -->\n  <section id="tab-msg" hidden>', u'  <!-- العاملين -->', msg_html, "msg-html")

    # ---- 2) messages js tweaks ----
    s = sub1(s, u'  var tpl = "absent", msgEdited = false;',
                u'  var tpl = "absent", msgEdited = false, msgMode = "one", msgAllEdited = false;', "tpl-var")

    s = sub1(s, u'''  function outstanding(ch){
    var pay = todayPay();
    return pay[ch.id] ? 0 : feeOf(ch);
  }''', u'''  function outstanding(ch){
    return remainingOf(ch);
  }''', "outstanding")

    s = sub1(s, u'''  function buildMessage(){
    var sel = document.getElementById("msgChild");
    var ch = childById(sel.value) || state.children[0];
    if(!ch) return "مفيش أطفال لسه. أضف طفل من تاب الأطفال، والرسالة هتتكتب باسمه أوتوماتيك.";''',
u'''  function buildMessageFor(ch, opt){
    opt = opt || {};
    var phAmt = (opt.amtText !== undefined);
    if(!ch) return "مفيش أطفال لسه. أضف طفل من تاب الأطفال، والرسالة هتتكتب باسمه أوتوماتيك.";''', "buildMessage-head")

    s = sub1(s, u'''      var out = outstanding(ch);
      var sp = splitOf(ch.id);''',
u'''      var out = phAmt ? 1 : outstanding(ch);
      var amtTxt = phAmt ? opt.amtText : egp(out);
      var sp = splitOf(ch.id);''', "late-out")

    s = sub1(s, u'+ "الإجمالي المتبقي " + egp(out) +', u'+ "الإجمالي المتبقي " + amtTxt +', "amt1")
    s = sub1(s, u'" لـ " + n + "، المتبقي " + egp(out) +', u'" لـ " + n + "، المتبقي " + amtTxt +', "amt2")

    s = sub1(s, u'''    function renderMsg(){
    var ta = document.getElementById("msgText");
    if(!ta) return;
    if(!msgEdited || !ta.value) ta.value = buildMessage();
    syncMsg();
  }''', u'''  function buildMessage(){
    var sel = document.getElementById("msgChild");
    var ch = childById(sel.value) || state.children[0];
    return buildMessageFor(ch, {});
  }

  function renderMsg(){
    if(msgMode === "all"){ renderMsgAll(); return; }
    var ta = document.getElementById("msgText");
    if(!ta) return;
    if(!msgEdited || !ta.value) ta.value = buildMessage();
    syncMsg();
  }''', "renderMsg")
    return s
