# -*- coding: utf-8 -*-
import io, os, sys, glob
sys.path.insert(0, "/tmp/nm")
from patch_part2 import patch2
from patch_part3 import PAYBLOCK, FEES
from patch_part4 import FEEROWS, REP, CSSOLD, CSSNEW

def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1: raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)

def span(s, start, end, new, label):
    i = s.find(start)
    if i < 0: raise SystemExit("FAIL start %s" % label)
    j = s.find(end, i)
    if j < 0: raise SystemExit("FAIL end %s" % label)
    return s[:i] + new + s[j:]

MSG_HTML = io.open('/tmp/nm/msg_html.txt', encoding='utf-8').read()

OPEN_OLD = u'''  function openPaySheet(id){
    var ch = childById(id);
    if(!ch) return;
    payChildId = id;
    var cur = payMethodOf(id);
    var already = !!todayPay()[id];
    document.getElementById("paysheetTitle").textContent = (already ? "طريقة دفع " : "تحصيل من ") + ch.name;
    document.getElementById("paysheetInfo").textContent =
      egp(feeOf(ch)) + " · " + MONTHS[today.getMonth()] + " " + today.getFullYear();
    var box = document.getElementById("paysheetOpts");
    box.querySelectorAll("button").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-p") === cur);
    });
    paysheet.classList.add("on");
    paysheet.setAttribute("aria-hidden","false");
  }'''

OPEN_NEW = u'''  function openPaySheet(id){
    var ch = childById(id);
    if(!ch) return;
    payChildId = id;
    var cur = payMethodOf(id);
    var amt = feeOf(ch), got = paidOf(ch), left = remainingOf(ch);
    document.getElementById("paysheetTitle").textContent = (got > 0 ? "تحصيل باقي " : "تحصيل من ") + ch.name;
    document.getElementById("paysheetInfo").textContent =
      "المطلوب " + egp(amt) + " · اتداين " + egp(got) + " · الباقي " + egp(left)
      + " · " + MONTHS[today.getMonth()] + " " + today.getFullYear();
    var inp = document.getElementById("payAmt");
    if(inp) inp.value = left > 0 ? String(left) : "";
    var hint = document.getElementById("payAmtHint");
    if(hint) hint.textContent = left > 0
      ? "المبلغ اللي في الخانة هو الباقي كله. لو دفع جزء بس، اكتب المبلغ اللي دفعه والباقي هيفضل عليه."
      : "الطفل ده دفع الشهر كله.";
    var box = document.getElementById("paysheetOpts");
    box.querySelectorAll("button").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-p") === cur);
    });
    paysheet.classList.add("on");
    paysheet.setAttribute("aria-hidden","false");
    setTimeout(function(){ if(inp) inp.focus(); }, 80);
  }'''

CH_OLD = u'''  function choosePayMethod(m){
    if(!payChildId || (m !== "cash" && m !== "vf")) return;
    var ch = childById(payChildId);
    var wasPaid = !!todayPay()[payChildId];
    todayPay()[payChildId] = m;
    save();
    closePaySheet();
    renderFees();
    renderExp();
    renderRep();
    toast(wasPaid
      ? ("طريقة دفع " + (ch ? ch.name : "") + " بقت " + PAY_LABEL[m])
      : ("تم تسجيل دفع " + (ch ? ch.name : "") + " · " + PAY_LABEL[m]));
  }'''

CH_NEW = u'''  function choosePayMethod(m){
    if(!payChildId || (m !== "cash" && m !== "vf")) return;
    var ch = childById(payChildId);
    if(!ch) return;
    var inp = document.getElementById("payAmt");
    var raw = inp ? String(inp.value).replace(/[^\\d.]/g, "") : "";
    var val = Math.round(Number(raw));
    var left = remainingOf(ch);
    if(!raw || !isFinite(val) || val <= 0){
      var hint = document.getElementById("payAmtHint");
      if(hint) hint.textContent = "اكتب المبلغ المدفوع (رقم أكبر من صفر).";
      if(inp) inp.focus();
      return;
    }
    if(val > left) val = left;
    if(!state.pay[MK]) state.pay[MK] = {};
    var cur = state.pay[MK][payChildId];
    var box = {p: []};
    if(cur && typeof cur === "object" && Object.prototype.toString.call(cur.p) === "[object Array]"){
      box = cur;
    } else if(cur){
      box.p.push({m: (cur === "cash" || cur === "vf") ? cur : "other", a: null});
    }
    box.p.push({m: m, a: val});
    state.pay[MK][payChildId] = box;
    save();
    closePaySheet();
    renderFees();
    renderExp();
    renderRep();
    var rest = Math.max(0, left - val);
    toast(rest > 0
      ? ("اتسجل " + egp(val) + " من " + ch.name + " · فاضل " + egp(rest))
      : ("تم تحصيل " + egp(val) + " من " + ch.name + " · " + PAY_LABEL[m]));
  }'''

DEMO_FEES = io.open('/tmp/nm/demo_fees.txt', encoding='utf-8').read()
DEMO_FEEROWS = io.open('/tmp/nm/demo_feerows.txt', encoding='utf-8').read()
DEMO_FEEHEAD = io.open('/tmp/nm/demo_feehead.txt', encoding='utf-8').read()
DEMO_FEETOT = io.open('/tmp/nm/demo_feetot.txt', encoding='utf-8').read()

PAYSH_OLD = u'''    <div class="seg payseg" id="paysheetOpts">
      <button type="button" data-p="cash">تحصيل كاش</button>
      <button type="button" data-p="vf">تحصيل فودافون كاش</button>
    </div>'''
PAYSH_NEW = u'''    <label class="field" for="payAmt">المبلغ المدفوع</label>
    <input class="payamt" id="payAmt" type="number" inputmode="numeric" min="1" step="1" dir="ltr" aria-label="المبلغ المدفوع">
    <p class="hint" id="payAmtHint" style="margin:8px 2px 12px"></p>
    <div class="seg payseg" id="paysheetOpts">
      <button type="button" data-p="cash">تحصيل كاش</button>
      <button type="button" data-p="vf">تحصيل فودافون كاش</button>
    </div>'''

def patch_common(s):
    # messages markup
    s = span(s, u'  <!-- رسائل -->\n  <section id="tab-msg" hidden>', u'  <!-- العاملين -->', MSG_HTML, "msg-html")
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
    # payments core
    s = span(s, u'  /* ---------- طريقة الدفع: كاش أو فودافون كاش ----------', u'  /* ---------- مبلغ الشهر ----------', PAYBLOCK, "payblock")
    s = sub1(s, u'''  function isAdj(ch){
    var v = amtOverride(ch.id);
    return v !== null && v !== ch.fee;
  }''', u'''  function isAdj(ch){
    var v = amtOverride(ch.id);
    return v !== null && v !== ch.fee;
  }
  function paidOf(ch){
    var f = feeOf(ch);
    return Math.min(f, paidAmountOf(ch.id, MK, f));
  }
  function remainingOf(ch){
    var f = feeOf(ch);
    return Math.max(0, f - paidOf(ch));
  }''', "paidOf")
    # paysheet markup + js
    s = sub1(s, PAYSH_OLD, PAYSH_NEW, "paysheet-html")
    s = sub1(s, OPEN_OLD, OPEN_NEW, "openPaySheet")
    s = sub1(s, CH_OLD, CH_NEW, "choosePayMethod")
    # unpay + expenses
    s = sub1(s, u'''    } else if(act==="unpay"){
      delete todayPay()[id];
      toast("تم إلغاء الدفع");''', u'''    } else if(act==="unpay"){
      delete todayPay()[id];
      toast("تم إلغاء دفع الشهر للطفل");''', "unpay")
    s = sub1(s, u'''    var totalExp = 0, paid = 0, due = 0, pay = todayPay();
    state.children.forEach(function(ch){ var amt = feeOf(ch); if(pay[ch.id]) paid += amt; else due += amt; });''',
u'''    var totalExp = 0, paid = 0, due = 0, pay = todayPay();
    state.children.forEach(function(ch){ paid += paidOf(ch); due += remainingOf(ch); });''', "exp-totals")
    # rep helpers
    s = sub1(s, u'''  function repPaidOf(mk, id){
    var m = (state.pay && state.pay[mk]) ? state.pay[mk] : null;
    return !!(m && m[id]);
  }
  function repPayMethod(mk, id){
    var m = (state.pay && state.pay[mk]) ? state.pay[mk] : null;
    var v = m ? m[id] : null;
    if(v === "cash" || v === "vf") return v;
    return v ? "other" : null;
  }
  function repPaySplit(mk, kids){
    var out = {cash: 0, vf: 0, other: 0};
    (kids || []).forEach(function(ch){
      var v = repPayMethod(mk, ch.id);
      if(!v) return;
      var a = repFeeOf(mk, ch);
      if(v === "cash") out.cash += a;
      else if(v === "vf") out.vf += a;
      else out.other += a;
    });
    return out;
  }''', REP, "rep-fns")
    s = sub1(s, u'      if(repPaidOf(mk, ch.id)) paid += a;', u'      paid += repPaidAmountOf(mk, ch, a);', "repMonthData")
    s = sub1(s, CSSOLD, CSSNEW, "css")
    return s

def patch_demo_tail(s):
    s = span(s, u'  function renderFees(){', u'  /* ---------- المصروفات ---------- */', DEMO_FEES, "demo-renderFees")
    s = sub1(s, u'''    var feeTotal = 0, feePaid = 0, feeRows = [];
    kids.forEach(function(ch){
      var amt = repFeeOf(mk, ch), paid = repPaidOf(mk, ch.id);
      feeTotal += amt; if(paid) feePaid += amt;
      var pmk = repPayMethod(mk, ch.id);
      feeRows.push([ch.name, repGender(ch), M(amt), paid ? "مدفوع" : "متأخر",
                    paid ? (pmk ? PAY_LABEL[pmk] : "—") : "",
                    M(Number(ch.fee) || 0), amt === (Number(ch.fee) || 0) ? "" : "متعدل الشهر ده"]);
    });''', DEMO_FEEROWS, "demo-feerows")
    s = sub1(s, u'''    var feeSheet = [[B("الطفل"), B("ولد/بنت"), B("المبلغ المطلوب"), B("الحالة"), B("طريقة الدفع"), B("المبلغ الشهري"), B("ملاحظة")]];''', DEMO_FEEHEAD, "demo-feehead")
    s = sub1(s, u'''    feeSheet.push([B("الإجمالي"), "", MB(feeTotal), "", "", "", ""]);
    feeSheet.push([B("اتحصّل"), "", MB(feePaid), "", "", "", ""]);
    feeSheet.push([B("منه كاش"), "", MB(feeSplit.cash), "", "", "", ""]);
    feeSheet.push([B("منه فودافون كاش"), "", MB(feeSplit.vf), "", "", "", ""]);
    if(feeSplit.other) feeSheet.push([B("منه من غير تحديد"), "", MB(feeSplit.other), "", "", "", ""]);
    feeSheet.push([B("متأخر"), "", MB(feeTotal - feePaid), "", "", "", ""]);
    if(!feeRows.length) feeSheet.splice(1, 0, ["مفيش أطفال مسجلين", "", "", "", "", "", ""]);
    sheets.push({name: "الفواتير", freeze: 1, cols: [22, 9, 15, 10, 14, 15, 20], rows: feeSheet});''', DEMO_FEETOT, "demo-feetot")
    return s

def patch_client_tail(s):
    s = span(s, u'  function renderFees(){', u'  /* ---------- المصروفات ---------- */', FEES, "renderFees")
    s = sub1(s, u'''    var feeTotal = 0, feePaid = 0, feeRows = [], partTot = {reg: 0, uni: 0, tui: 0}, unsplitTotal = 0;
    kids.forEach(function(ch){
      var amt = repFeeOf(mk, ch), paid = repPaidOf(mk, ch.id);
      var sp = splitOf(ch.id, mk);
      feeTotal += amt; if(paid) feePaid += amt;
      if(sp){ partTot.reg += sp.reg; partTot.uni += sp.uni; partTot.tui += sp.tui; }
      else unsplitTotal += amt;
      var pmk = repPayMethod(mk, ch.id);
      feeRows.push([ch.name, repGender(ch), M(amt), paid ? "مدفوع" : "متأخر",
                    paid ? (pmk ? PAY_LABEL[pmk] : "—") : "",
                    sp ? M(sp.reg) : "", sp ? M(sp.uni) : "", sp ? M(sp.tui) : "",
                    M(Number(ch.fee) || 0), amt === (Number(ch.fee) || 0) ? "" : "متعدل الشهر ده"]);
    });''', FEEROWS, "fee-rows")
    s = sub1(s, u'''    var feeSheet = [[B("الطفل"), B("ولد/بنت"), B("المبلغ المطلوب"), B("الحالة"), B("طريقة الدفع"),
                     B("رسوم التسجيل"), B("الزي"), B("المصاريف الدراسية"),
                     B("المبلغ الشهري"), B("ملاحظة")]];''',
u'''    var feeSheet = [[B("الطفل"), B("ولد/بنت"), B("المبلغ المطلوب"), B("الحالة"), B("المدفوع"), B("المتبقي"), B("طريقة الدفع"),
                     B("رسوم التسجيل"), B("الزي"), B("المصاريف الدراسية"),
                     B("المبلغ الشهري"), B("ملاحظة")]];''', "fee-head")
    s = sub1(s, u'''    feeSheet.push([B("الإجمالي"), "", MB(feeTotal), "", "", MB(partTot.reg), MB(partTot.uni), MB(partTot.tui), "", ""]);
    feeSheet.push([B("اتحصّل"), "", MB(feePaid), "", "", "", "", "", "", ""]);
    feeSheet.push([B("منه كاش"), "", MB(feeSplit.cash), "", "", "", "", "", "", ""]);
    feeSheet.push([B("منه فودافون كاش"), "", MB(feeSplit.vf), "", "", "", "", "", "", ""]);
    if(feeSplit.other) feeSheet.push([B("منه من غير تحديد"), "", MB(feeSplit.other), "", "", "", "", "", "", ""]);
    feeSheet.push([B("متأخر"), "", MB(feeTotal - feePaid), "", "", "", "", "", "", ""]);
    if(unsplitTotal) feeSheet.push([B("من غير تقسيم"), "", MB(unsplitTotal), "", "", "", "", "", "", ""]);
    if(!feeRows.length) feeSheet.splice(1, 0, ["مفيش أطفال مسجلين", "", "", "", "", "", "", "", "", ""]);
    sheets.push({name: "الفواتير", freeze: 1, cols: [22, 9, 15, 10, 14, 14, 12, 17, 15, 20], rows: feeSheet});''',
u'''    feeSheet.push([B("الإجمالي"), "", MB(feeTotal), "", MB(feePaid), MB(feeTotal - feePaid), "", MB(partTot.reg), MB(partTot.uni), MB(partTot.tui), "", ""]);
    feeSheet.push([B("اتحصّل"), "", "", "", MB(feePaid), "", "", "", "", "", "", ""]);
    feeSheet.push([B("منه كاش"), "", "", "", MB(feeSplit.cash), "", "", "", "", "", "", ""]);
    feeSheet.push([B("منه فودافون كاش"), "", "", "", MB(feeSplit.vf), "", "", "", "", "", "", ""]);
    if(feeSplit.other) feeSheet.push([B("منه من غير تحديد"), "", "", "", MB(feeSplit.other), "", "", "", "", "", "", ""]);
    feeSheet.push([B("متأخر"), "", "", "", "", MB(feeTotal - feePaid), "", "", "", "", "", ""]);
    if(unsplitTotal) feeSheet.push([B("من غير تقسيم"), "", MB(unsplitTotal), "", "", "", "", "", "", "", "", ""]);
    if(!feeRows.length) feeSheet.splice(1, 0, ["مفيش أطفال مسجلين", "", "", "", "", "", "", "", "", "", "", ""]);
    sheets.push({name: "الفواتير", freeze: 1, cols: [22, 9, 15, 12, 12, 12, 14, 14, 12, 17, 15, 20], rows: feeSheet});''', "fee-totals")
    return s

files = ['nursery-client.html','nursery-manager.html','kidzina.html','first-step.html'] + sorted(glob.glob('n/*.html'))
os.chdir('/tmp/nm')
for f in files:
    raw = io.open(f, encoding='utf-8').read()
    demo = (f == 'nursery-manager.html')
    s = patch_common(raw)
    # late branch variant
    if demo:
        s = sub1(s, u'''      var out = outstanding(ch);
      if(!out){''', u'''      var out = phAmt ? 1 : outstanding(ch);
      var amtTxt = phAmt ? opt.amtText : egp(out);
      if(!out){''', "late-out-B")
        s = sub1(s, u'" لـ " + n + "، المتبقي " + egp(out) +', u'" لـ " + n + "، المتبقي " + amtTxt +', "amt2")
        s = patch_demo_tail(s)
    else:
        s = sub1(s, u'''      var out = outstanding(ch);
      var sp = splitOf(ch.id);''', u'''      var out = phAmt ? 1 : outstanding(ch);
      var amtTxt = phAmt ? opt.amtText : egp(out);
      var sp = splitOf(ch.id);''', "late-out-A")
        s = sub1(s, u'+ "الإجمالي المتبقي " + egp(out) +', u'+ "الإجمالي المتبقي " + amtTxt +', "amt1")
        s = sub1(s, u'" لـ " + n + "، المتبقي " + egp(out) +', u'" لـ " + n + "، المتبقي " + amtTxt +', "amt2")
        s = patch_client_tail(s)
    s = patch2(s)
    io.open(f, 'w', encoding='utf-8').write(s)
    print("patched", f, len(raw), "->", len(s))
