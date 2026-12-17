#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add cash / Vodafone Cash payment methods to the invoices tab of the nursery pages."""
import io, sys, glob

FILES = sorted(glob.glob('n/*.html')) + ['kidzina.html', 'first-step.html',
                                         'nursery-client.html', 'nursery-manager.html']

P = []  # (old, new)

# 1) CSS
P.append((
".pill.due{background:var(--amber-soft);color:var(--amber)}",
""".pill.due{background:var(--amber-soft);color:var(--amber)}
.pill.pm{background:var(--soft);color:var(--primary-dark)}
.paymix{display:flex;flex-wrap:wrap;gap:6px 14px;margin:10px 2px 0;font-size:12.5px;color:var(--muted)}
.paymix b{color:var(--ink);font-weight:700;margin-inline-start:4px}
.seg.payseg{flex-direction:column;gap:10px;margin-top:4px}
.seg.payseg button{min-height:50px;font-size:15px}"""))

# 2) invoices tab: breakdown line under the two stats
P.append((
"""      <div class="stat ok"><span class="n" id="fPaid">0</span><span class="l">اتحصّل (جنيه)</span></div>
    </div>""",
"""      <div class="stat ok"><span class="n" id="fPaid">0</span><span class="l">اتحصّل (جنيه)</span></div>
    </div>
    <div class="paymix" id="payMix"></div>"""))

# 3) expenses tab: same breakdown under المحصّل
P.append((
"""      <div class="stat warn"><span class="n" id="xDue">0</span><span class="l">لسه متأخر (جنيه)</span></div>
    </div>""",
"""      <div class="stat warn"><span class="n" id="xDue">0</span><span class="l">لسه متأخر (جنيه)</span></div>
    </div>
    <div class="paymix" id="payMixExp"></div>"""))

# 4) add / edit child sheet: payment method field
P.append((
"""    <div class="fl">
      <label class="field" for="fFee">المبلغ الشهري (جنيه)</label>
      <input id="fFee" type="number" inputmode="numeric" min="0" step="50" placeholder="1600">
    </div>""",
"""    <div class="fl">
      <label class="field" for="fFee">المبلغ الشهري (جنيه)</label>
      <input id="fFee" type="number" inputmode="numeric" min="0" step="50" placeholder="1600">
    </div>
    <div class="fl">
      <span class="field">طريقة الدفع (اختياري)</span>
      <div class="seg" id="fPay">
        <button type="button" data-p="cash">تحصيل كاش</button>
        <button type="button" data-p="vf">تحصيل فودافون كاش</button>
      </div>
      <p class="hint" style="margin:8px 2px 0">بتتسجل مع الطفل وتفضل محفوظة، وبتتحدد تلقائي لما تسجّل دفع من تاب الفواتير.</p>
    </div>"""))

# 5) payment chooser sheet
P.append((
"""<div id="toast" role="status" aria-live="polite"></div>""",
"""<div id="paysheet" aria-hidden="true">
  <div class="back" id="paysheetBack"></div>
  <div class="panel" role="dialog" aria-modal="true" aria-labelledby="paysheetTitle">
    <h3 id="paysheetTitle">تحصيل الدفع</h3>
    <p class="sub" id="paysheetInfo">—</p>
    <div class="seg payseg" id="paysheetOpts">
      <button type="button" data-p="cash">تحصيل كاش</button>
      <button type="button" data-p="vf">تحصيل فودافون كاش</button>
    </div>
    <div class="sheet-actions">
      <button class="btn muted" id="paysheetCancel" type="button">إلغاء</button>
    </div>
  </div>
</div>

<div id="toast" role="status" aria-live="polite"></div>"""))

# 6) helpers next to todayPay()
P.append((
"""  function todayPay(){
    if(!state.pay[MK]) state.pay[MK] = {};
    return state.pay[MK];
  }""",
"""  function todayPay(){
    if(!state.pay[MK]) state.pay[MK] = {};
    return state.pay[MK];
  }

  /* ---------- طريقة الدفع: كاش أو فودافون كاش ----------
     الدفع بيتحفظ لكل شهر لوحده: state.pay[الشهر][الطفل] = "cash" أو "vf".
     الدفعات اللي اتسجلت قبل ما نضيف الطريقة محفوظة بقيمة true، وبتتعرض «غير محدد». */
  var PAY_LABEL = {cash: "كاش", vf: "فودافون كاش", other: "غير محدد"};
  function payMethodOf(chId, mk){
    var k = mk || MK;
    var m = (state.pay && state.pay[k]) ? state.pay[k] : null;
    var v = m ? m[chId] : null;
    if(v === "cash" || v === "vf") return v;
    return v ? "other" : null;
  }
  function setPayMethod(chId, method, mk){
    var k = mk || MK;
    var m = (state.pay && state.pay[k]) ? state.pay[k] : null;
    if(!m || !m[chId]) return;
    m[chId] = method;
  }
  function paySplitOf(pay){
    var out = {cash: 0, vf: 0, other: 0};
    state.children.forEach(function(ch){
      var v = pay ? pay[ch.id] : null;
      if(!v) return;
      var amt = feeOf(ch);
      if(v === "cash") out.cash += amt;
      else if(v === "vf") out.vf += amt;
      else out.other += amt;
    });
    return out;
  }
  function payMixHtml(sp){
    return '<span>كاش <b>' + egp(sp.cash) + '</b></span>'
         + '<span>فودافون كاش <b>' + egp(sp.vf) + '</b></span>'
         + (sp.other ? '<span>غير محدد <b>' + egp(sp.other) + '</b></span>' : '');
  }"""))

# 7) renderFees: counters
P.append((
"""    var due=0, paid=0, total=0, unpaid=0, adjusted=0;""",
"""    var due=0, paid=0, total=0, unpaid=0, adjusted=0, paidCash=0, paidVf=0, paidOther=0;"""))

# 8) renderFees: paid state + method chip
P.append((
"""      var isPaid = !!pay[ch.id];
      if(isPaid) paid += amt; else { due += amt; unpaid++; }
      var pill = isPaid ? '<span class="pill paid">مدفوع</span>' : '<span class="pill due">متأخر</span>';""",
"""      var pm = payMethodOf(ch.id);
      var isPaid = !!pay[ch.id];
      if(isPaid){
        paid += amt;
        if(pm === "cash") paidCash += amt;
        else if(pm === "vf") paidVf += amt;
        else paidOther += amt;
      } else { due += amt; unpaid++; }
      var pill = isPaid
        ? '<span class="pill paid">مدفوع</span>' + (pm ? '<span class="pill pm">' + PAY_LABEL[pm] + '</span>' : '')
        : '<span class="pill due">متأخر</span>';"""))

# 9) renderFees: change-method button in the row foot
P.append((
"""        + '<div class="fee-foot">' + foot
        + '<button class="icon-btn" data-act="amt" data-id="'+ch.id+'">تعديل المبلغ</button>'
        + '</div></div>';""",
"""        + '<div class="fee-foot">' + foot
        + (isPaid ? '<button class="icon-btn" data-act="pmethod" data-id="'+ch.id+'">طريقة الدفع: ' + PAY_LABEL[pm] + '</button>' : '')
        + '<button class="icon-btn" data-act="amt" data-id="'+ch.id+'">تعديل المبلغ</button>'
        + '</div></div>';"""))

# 10) renderFees: render the breakdown
P.append((
"""    document.getElementById("unpaidCount").className = "pill " + (unpaid ? "due" : "paid");
  }""",
"""    document.getElementById("unpaidCount").className = "pill " + (unpaid ? "due" : "paid");
    var mixEl = document.getElementById("payMix");
    if(mixEl) mixEl.innerHTML = payMixHtml({cash: paidCash, vf: paidVf, other: paidOther});
  }"""))

# 11) click actions
P.append((
"""    } else if(act==="pay"){
      todayPay()[id] = true;
      toast("تم تسجيل دفع " + (childById(id)||{}).name);
    } else if(act==="unpay"){""",
"""    } else if(act==="pay"){
      openPaySheet(id); return;
    } else if(act==="pmethod"){
      openPaySheet(id); return;
    } else if(act==="unpay"){"""))

# 12) chooser logic after closeSheet()
P.append((
"""  function closeSheet(){
    sheet.classList.remove("on");
    sheet.setAttribute("aria-hidden","true");
    editId = null;
  }""",
"""  function closeSheet(){
    sheet.classList.remove("on");
    sheet.setAttribute("aria-hidden","true");
    editId = null;
  }

  /* ---------- شيت تحصيل الدفع: كاش أو فودافون كاش ---------- */
  var paysheet = document.getElementById("paysheet");
  var payChildId = null;
  function openPaySheet(id){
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
  }
  function closePaySheet(){
    paysheet.classList.remove("on");
    paysheet.setAttribute("aria-hidden","true");
    payChildId = null;
  }
  function choosePayMethod(m){
    if(!payChildId || (m !== "cash" && m !== "vf")) return;
    var ch = childById(payChildId);
    var wasPaid = !!todayPay()[payChildId];
    todayPay()[payChildId] = m;
    save();
    closePaySheet();
    renderFees();
    renderExp();
    renderRep();
    toast((wasPaid ? "طريقة الدفع بقت " : "تم تسجيل دفع ") + (ch ? ch.name : "") + " · " + PAY_LABEL[m]);
  }"""))

# 13) add-child sheet: method state
P.append((
"""  function setGender(g){""",
"""  var sheetPay = null;
  function setPay(p){
    sheetPay = (p === "cash" || p === "vf") ? p : null;
    var box = document.getElementById("fPay");
    if(!box) return;
    box.querySelectorAll("button").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-p") === sheetPay);
    });
  }

  function setGender(g){"""))

P.append((
"""    setGender(ch ? ch.g : "");""",
"""    setGender(ch ? ch.g : "");
    setPay(ch ? ch.pay : "");"""))

P.append((
"""      if(ch){ ch.name = name; ch.phone = phone; ch.fee = fee; ch.g = sheetGender; ch.example = false; }""",
"""      if(ch){ ch.name = name; ch.phone = phone; ch.fee = fee; ch.g = sheetGender; ch.pay = sheetPay; ch.example = false; }"""))

P.append((
"""      state.children.push({id:id, name:name, phone:phone, fee:fee, g:sheetGender, example:false, since:dayKey(new Date())});""",
"""      state.children.push({id:id, name:name, phone:phone, fee:fee, g:sheetGender, pay:sheetPay, example:false, since:dayKey(new Date())});"""))

# 14) expenses tab breakdown
P.append((
"""    var net = paid - totalExp;""",
"""    var payMixEl = document.getElementById("payMixExp");
    if(payMixEl) payMixEl.innerHTML = payMixHtml(paySplitOf(pay));

    var net = paid - totalExp;"""))

# 15) Excel: per-month method lookup helpers
P.append((
"""  function repPaidOf(mk, id){
    var m = (state.pay && state.pay[mk]) ? state.pay[mk] : null;
    return !!(m && m[id]);
  }""",
"""  function repPaidOf(mk, id){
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
  }"""))

# 16) Excel: method column in the invoices rows
P.append((
"""      feeRows.push([ch.name, repGender(ch), M(amt), paid ? "مدفوع" : "متأخر",""",
"""      var pmk = repPayMethod(mk, ch.id);
      feeRows.push([ch.name, repGender(ch), M(amt), paid ? "مدفوع" : "متأخر",
                    paid ? (pmk ? PAY_LABEL[pmk] : "—") : "","""))

# 17) Excel: summary rows
P.append((
"""      ["المحصّل (جنيه)", M(feePaid)],""",
"""      ["المحصّل (جنيه)", M(feePaid)],
      ["اتحصّل كاش (جنيه)", M(feeSplit.cash)],
      ["اتحصّل فودافون كاش (جنيه)", M(feeSplit.vf)],
      ["اتحصّل من غير تحديد طريقة (جنيه)", M(feeSplit.other)],"""))

P.append((
"""    var expTotal = 0, expRows = [];
    exps.forEach(function(e){""",
"""    var feeSplit = repPaySplit(mk, kids);
    var expTotal = 0, expRows = [];
    exps.forEach(function(e){"""))

# 18) Excel: invoices sheet header, widths and totals
P.append((
"""    var feeSheet = [[B("الطفل"), B("ولد/بنت"), B("المبلغ المطلوب"), B("الحالة"),
                     B("رسوم التسجيل"), B("الزي"), B("المصاريف الدراسية"),
                     B("المبلغ الشهري"), B("ملاحظة")]];""",
"""    var feeSheet = [[B("الطفل"), B("ولد/بنت"), B("المبلغ المطلوب"), B("الحالة"), B("طريقة الدفع"),
                     B("رسوم التسجيل"), B("الزي"), B("المصاريف الدراسية"),
                     B("المبلغ الشهري"), B("ملاحظة")]];"""))

P.append((
"""    feeSheet.push([B("الإجمالي"), "", MB(feeTotal), "", MB(partTot.reg), MB(partTot.uni), MB(partTot.tui), "", ""]);
    feeSheet.push([B("اتحصّل"), "", MB(feePaid), "", "", "", "", "", ""]);
    feeSheet.push([B("متأخر"), "", MB(feeTotal - feePaid), "", "", "", "", "", ""]);
    if(unsplitTotal) feeSheet.push([B("من غير تقسيم"), "", MB(unsplitTotal), "", "", "", "", "", ""]);
    if(!feeRows.length) feeSheet.splice(1, 0, ["مفيش أطفال مسجلين", "", "", "", "", "", "", "", ""]);""",
"""    feeSheet.push([B("الإجمالي"), "", MB(feeTotal), "", "", MB(partTot.reg), MB(partTot.uni), MB(partTot.tui), "", ""]);
    feeSheet.push([B("اتحصّل"), "", MB(feePaid), "", "", "", "", "", "", ""]);
    feeSheet.push([B("منه كاش"), "", MB(feeSplit.cash), "", "", "", "", "", "", ""]);
    feeSheet.push([B("منه فودافون كاش"), "", MB(feeSplit.vf), "", "", "", "", "", "", ""]);
    if(feeSplit.other) feeSheet.push([B("منه من غير تحديد"), "", MB(feeSplit.other), "", "", "", "", "", "", ""]);
    feeSheet.push([B("متأخر"), "", MB(feeTotal - feePaid), "", "", "", "", "", "", ""]);
    if(unsplitTotal) feeSheet.push([B("من غير تقسيم"), "", MB(unsplitTotal), "", "", "", "", "", "", ""]);
    if(!feeRows.length) feeSheet.splice(1, 0, ["مفيش أطفال مسجلين", "", "", "", "", "", "", "", "", ""]);"""))

P.append((
"""    sheets.push({name: "الفواتير", freeze: 1, cols: [22, 9, 15, 10, 14, 12, 17, 15, 20], rows: feeSheet});""",
"""    sheets.push({name: "الفواتير", freeze: 1, cols: [22, 9, 15, 10, 14, 14, 12, 17, 15, 20], rows: feeSheet});"""))

# 19) listeners for the chooser + the add-child method segment
P.append((
"""  document.getElementById("sheetCancel").addEventListener("click", closeSheet);""",
"""  document.getElementById("paysheetCancel").addEventListener("click", closePaySheet);
  document.getElementById("paysheetBack").addEventListener("click", closePaySheet);
  document.getElementById("paysheetOpts").addEventListener("click", function(ev){
    var pb = ev.target.closest("button[data-p]");
    if(pb) choosePayMethod(pb.getAttribute("data-p"));
  });
  var fPayBox = document.getElementById("fPay");
  if(fPayBox) fPayBox.addEventListener("click", function(ev){
    var pb = ev.target.closest("button[data-p]");
    if(!pb) return;
    var v = pb.getAttribute("data-p");
    setPay(sheetPay === v ? null : v);
  });
  document.getElementById("sheetCancel").addEventListener("click", closeSheet);"""))


def main():
    for f in FILES:
        t = io.open(f, encoding='utf-8').read()
        if 'PAY_LABEL' in t:
            print('SKIP already patched', f)
            continue
        for old, new in P:
            n = t.count(old)
            if n != 1:
                raise SystemExit('ANCHOR x%d in %s:\n%s' % (n, f, old[:120]))
            t = t.replace(old, new)
        io.open(f, 'w', encoding='utf-8').write(t)
        print('patched', f)

main()
