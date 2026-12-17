#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch 3: first-step.html students invoices get the same cash / Vodafone Cash choice."""
import io

f = 'first-step.html'
t = io.open(f, encoding='utf-8').read()
if 'sPayMethodOf' in t:
    raise SystemExit('already patched')

P = []

# 1) student form: payment method field
P.append(("""      <div class="fl">
        <label class="field" for="stFee">المبلغ الشهري (جنيه)</label>
        <input id="stFee" type="number" inputmode="numeric" min="0" step="50" placeholder="800">
      </div>""",
"""      <div class="fl">
        <label class="field" for="stFee">المبلغ الشهري (جنيه)</label>
        <input id="stFee" type="number" inputmode="numeric" min="0" step="50" placeholder="800">
      </div>
      <div class="fl">
        <span class="field">طريقة الدفع (اختياري)</span>
        <div class="seg" id="stPay">
          <button type="button" data-p="cash">تحصيل كاش</button>
          <button type="button" data-p="vf">تحصيل فودافون كاش</button>
        </div>
        <p class="hint" style="margin:8px 2px 0">بتتسجل مع الطالب وتفضل محفوظة، وبتتحدد تلقائي لما تسجّل دفع من تاب الفواتير.</p>
      </div>"""))

# 2) students invoices: breakdown line
P.append(("""      <div class="stat ok"><span class="n" id="sfPaid">0</span><span class="l">اتحصّل (جنيه)</span></div>
    </div>""",
"""      <div class="stat ok"><span class="n" id="sfPaid">0</span><span class="l">اتحصّل (جنيه)</span></div>
    </div>
    <div class="paymix" id="stPayMix"></div>"""))

# 3) chooser sheet
P.append(("""<div id="toast" role="status" aria-live="polite"></div>""",
"""<div id="stpaysheet" aria-hidden="true">
  <div class="back" id="stpaysheetBack"></div>
  <div class="panel" role="dialog" aria-modal="true" aria-labelledby="stpaysheetTitle">
    <h3 id="stpaysheetTitle">تحصيل الدفع</h3>
    <p class="sub" id="stpaysheetInfo">—</p>
    <div class="seg payseg" id="stpaysheetOpts">
      <button type="button" data-p="cash">تحصيل كاش</button>
      <button type="button" data-p="vf">تحصيل فودافون كاش</button>
    </div>
    <div class="sheet-actions">
      <button class="btn muted" id="stpaysheetCancel" type="button">إلغاء</button>
    </div>
  </div>
</div>

<div id="toast" role="status" aria-live="polite"></div>"""))

# 4) helpers next to sPayStore()
P.append(("""  function stFeeOf(s){
    var v = Number(s && s.fee);
    return (isFinite(v) && v > 0) ? Math.round(v) : 0;
  }""",
"""  function stFeeOf(s){
    var v = Number(s && s.fee);
    return (isFinite(v) && v > 0) ? Math.round(v) : 0;
  }
  function sPayMethodOf(id){
    var v = sPayStore()[id];
    if(v === "cash" || v === "vf") return v;
    return v ? "other" : null;
  }
  function sPaySplitOf(pay){
    var out = {cash: 0, vf: 0, other: 0};
    studentsList().forEach(function(s){
      var v = pay ? pay[s.id] : null;
      if(!v) return;
      var a = stFeeOf(s);
      if(v === "cash") out.cash += a;
      else if(v === "vf") out.vf += a;
      else out.other += a;
    });
    return out;
  }"""))

# 5) renderStudentFees: counters + chip + change button
P.append(("""      var amt = stFeeOf(s), isPaid = !!pay[s.id];
      total += amt;
      if(!amt) noFee++;
      if(isPaid) paid += amt; else { due += amt; unpaid++; }
      var pill = isPaid ? '<span class="pill paid">مدفوع</span>' : '<span class="pill due">متأخر</span>';""",
"""      var amt = stFeeOf(s), isPaid = !!pay[s.id], spm = sPayMethodOf(s.id);
      total += amt;
      if(!amt) noFee++;
      if(isPaid){
        paid += amt;
        if(spm === "cash") paidCash += amt;
        else if(spm === "vf") paidVf += amt;
        else paidOther += amt;
      } else { due += amt; unpaid++; }
      var pill = isPaid
        ? '<span class="pill paid">مدفوع</span>' + (spm ? '<span class="pill pm">' + PAY_LABEL[spm] + '</span>' : '')
        : '<span class="pill due">متأخر</span>';"""))

P.append(("""    var due = 0, paid = 0, total = 0, unpaid = 0, noFee = 0;""",
"""    var due = 0, paid = 0, total = 0, unpaid = 0, noFee = 0, paidCash = 0, paidVf = 0, paidOther = 0;"""))

P.append(("""        + '<div class="fee-foot"><span class="lbl">' + (amt ? "المبلغ الشهري للطالب" : "حدد المبلغ من تاب إضافة طالب") + '</span>'
        + '<button class="icon-btn" data-sact="edit" data-id="' + s.id + '">تعديل المبلغ</button>'""",
"""        + '<div class="fee-foot"><span class="lbl">' + (amt ? "المبلغ الشهري للطالب" : "حدد المبلغ من تاب إضافة طالب") + '</span>'
        + (isPaid ? '<button class="icon-btn" data-stpay="pmethod" data-id="' + s.id + '">طريقة الدفع: ' + PAY_LABEL[spm] + '</button>' : '')
        + '<button class="icon-btn" data-sact="edit" data-id="' + s.id + '">تعديل المبلغ</button>'"""))

P.append(("""    if(tl) tl.textContent = "إجمالي الشهر " + egp(total) + " · " + sts.length + " طالب" + (noFee ? (" · " + noFee + " من غير مبلغ") : "");
    paintStudentStats();""",
"""    if(tl) tl.textContent = "إجمالي الشهر " + egp(total) + " · " + sts.length + " طالب" + (noFee ? (" · " + noFee + " من غير مبلغ") : "");
    var stMix = document.getElementById("stPayMix");
    if(stMix) stMix.innerHTML = payMixHtml({cash: paidCash, vf: paidVf, other: paidOther});
    paintStudentStats();"""))

# 6) students pay click -> chooser
P.append(("""      if(act === "pay"){
        sPayStore()[id] = true;
        toast("تم تسجيل دفع " + ((studentById(id) || {}).name || ""));
      } else {""",
"""      if(act === "pay" || act === "pmethod"){
        openStPaySheet(id);
        return;
      } else {"""))

# 7) chooser logic after the nursery one
P.append(("""  function choosePayMethod(m){""",
"""  /* ---------- شيت تحصيل دفعة الطالب: كاش أو فودافون كاش ---------- */
  var stpaysheet = document.getElementById("stpaysheet");
  var stPayId = null;
  function openStPaySheet(id){
    var s = studentById(id);
    if(!s) return;
    stPayId = id;
    var cur = sPayMethodOf(id);
    var already = !!sPayStore()[id];
    document.getElementById("stpaysheetTitle").textContent = (already ? "طريقة دفع " : "تحصيل من ") + s.name;
    document.getElementById("stpaysheetInfo").textContent = egp(stFeeOf(s)) + " · " + mkTitle(MK);
    var box = document.getElementById("stpaysheetOpts");
    box.querySelectorAll("button").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-p") === cur);
    });
    stpaysheet.classList.add("on");
    stpaysheet.setAttribute("aria-hidden", "false");
  }
  function closeStPaySheet(){
    stpaysheet.classList.remove("on");
    stpaysheet.setAttribute("aria-hidden", "true");
    stPayId = null;
  }
  function chooseStPayMethod(m){
    if(!stPayId || (m !== "cash" && m !== "vf")) return;
    var s = studentById(stPayId);
    var wasPaid = !!sPayStore()[stPayId];
    sPayStore()[stPayId] = m;
    save();
    closeStPaySheet();
    renderStudentFees();
    renderStudentList();
    toast((wasPaid ? "طريقة الدفع بقت " : "تم تسجيل دفع ") + (s ? s.name : "") + " · " + PAY_LABEL[m]);
  }
  document.getElementById("stpaysheetCancel").addEventListener("click", closeStPaySheet);
  document.getElementById("stpaysheetBack").addEventListener("click", closeStPaySheet);
  document.getElementById("stpaysheetOpts").addEventListener("click", function(ev){
    var pb = ev.target.closest("button[data-p]");
    if(pb) chooseStPayMethod(pb.getAttribute("data-p"));
  });

  function choosePayMethod(m){"""))

# 8) student form: method state
P.append(("""  var stEditId = null;
  function openStudentForm(id){""",
"""  var stEditId = null;
  var stPaySel = null;
  function setStPay(p){
    stPaySel = (p === "cash" || p === "vf") ? p : null;
    var box = document.getElementById("stPay");
    if(!box) return;
    box.querySelectorAll("button").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-p") === stPaySel);
    });
  }
  document.getElementById("stPay").addEventListener("click", function(ev){
    var b = ev.target.closest("button[data-p]");
    if(!b) return;
    var v = b.getAttribute("data-p");
    setStPay(stPaySel === v ? null : v);
  });
  function openStudentForm(id){"""))

P.append(("""    document.getElementById("stFee").value = s ? (stFeeOf(s) || "") : "";
    document.getElementById("stErr").textContent = "";""",
"""    document.getElementById("stFee").value = s ? (stFeeOf(s) || "") : "";
    setStPay(s ? s.pay : "");
    document.getElementById("stErr").textContent = "";"""))

P.append(("""      if(s){ s.name = name; s.phone = phone; s.fee = fee; }""",
"""      if(s){ s.name = name; s.phone = phone; s.fee = fee; s.pay = stPaySel; }"""))

P.append(("""        name: name, phone: phone, fee: fee, since: dayKey(new Date())""",
"""        name: name, phone: phone, fee: fee, pay: stPaySel, since: dayKey(new Date())"""))

for i, (old, new) in enumerate(P):
    n = t.count(old)
    if n != 1:
        raise SystemExit('ANCHOR %d x%d:\n%s' % (i, n, old[:140]))
    t = t.replace(old, new)

io.open(f, 'w', encoding='utf-8').write(t)
print('patched', f, 'with', len(P), 'changes')
