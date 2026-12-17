# -*- coding: utf-8 -*-
def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1: raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)

def span(s, start, end, new, label):
    i = s.find(start)
    if i < 0: raise SystemExit("FAIL start %s" % label)
    j = s.find(end, i)
    if j < 0: raise SystemExit("FAIL end %s" % label)
    if s.find(start, i+1) >= 0: raise SystemExit("FAIL dup start %s" % label)
    return s[:i] + new + s[j:]

PAYBLOCK = u'''  /* ---------- طريقة الدفع + المبلغ المدفوع ----------
     كل دفعة بتتسجل بمبلغها: state.pay[الشهر][الطفل] = {p:[{m:"cash",a:500}, ...]}.
     الدفعات القديمة اللي كانت "cash"/"vf"/true لسه مقروءة وبتتحسب سداد كامل. */
  var PAY_LABEL = {cash: "كاش", vf: "فودافون كاش", other: "غير محدد", mix: "كاش + فودافون"};
  function payEntriesOf(chId, mk){
    var k = mk || MK;
    var v = (state.pay && state.pay[k]) ? state.pay[k][chId] : null;
    if(!v) return [];
    if(typeof v === "object"){
      if(Object.prototype.toString.call(v.p) === "[object Array]"){
        return v.p.filter(function(x){ return x && typeof x === "object"; });
      }
      return [];
    }
    return [{m: (v === "cash" || v === "vf") ? v : "other", a: null}];
  }
  function paidAmountOf(chId, mk, fee){
    var sum = 0, f = Number(fee) || 0;
    payEntriesOf(chId, mk).forEach(function(p){
      var a = (p.a === null || p.a === undefined) ? f : Number(p.a);
      if(isFinite(a) && a > 0) sum += a;
    });
    return sum;
  }
  function payMethodOf(chId, mk){
    var list = payEntriesOf(chId, mk);
    if(!list.length) return null;
    var seen = {};
    list.forEach(function(p){ seen[(p.m === "cash" || p.m === "vf") ? p.m : "other"] = true; });
    var keys = Object.keys(seen);
    return keys.length > 1 ? "mix" : keys[0];
  }
  function paySplitOf(pay){
    var out = {cash: 0, vf: 0, other: 0};
    state.children.forEach(function(ch){
      var f = feeOf(ch);
      payEntriesOf(ch.id, MK).forEach(function(p){
        var a = (p.a === null || p.a === undefined) ? f : (Number(p.a) || 0);
        if(p.m === "cash") out.cash += a;
        else if(p.m === "vf") out.vf += a;
        else out.other += a;
      });
    });
    return out;
  }
  function payMixHtml(sp){
    return '<span>كاش <b>' + egp(sp.cash) + '</b></span>'
         + '<span>فودافون كاش <b>' + egp(sp.vf) + '</b></span>'
         + (sp.other ? '<span>غير محدد <b>' + egp(sp.other) + '</b></span>' : '');
  }

'''

FEES = u'''  function renderFees(){
    var list = document.getElementById("feeList"), html = "";
    var due=0, paid=0, total=0, unpaid=0, adjusted=0, partCount=0;
    var lateHtml = "";
    state.children.forEach(function(ch){
      var amt = feeOf(ch), adj = isAdj(ch);
      var sp = splitOf(ch.id);
      var spLine = sp ? '<div class="splitline">' + splitPartsText(sp) + '</div>' : '';
      total += amt;
      if(adj) adjusted++;
      var pm = payMethodOf(ch.id);
      var got = paidOf(ch), left = remainingOf(ch);
      var full = left <= 0, partial = (!full && got > 0);
      paid += got;
      if(!full){ due += left; unpaid++; if(partial) partCount++; }
      var pill = full
        ? '<span class="pill paid">مدفوع</span>' + (pm ? '<span class="pill pm">' + PAY_LABEL[pm] + '</span>' : '')
        : partial
          ? '<span class="pill part">مدفوع جزئي</span>' + (pm ? '<span class="pill pm">' + PAY_LABEL[pm] + '</span>' : '')
          : '<span class="pill due">متأخر</span>';
      var btn = full
        ? '<button class="btn muted sm" data-act="unpay" data-id="'+ch.id+'">تراجع</button>'
        : partial
          ? '<button class="btn" data-act="pay" data-id="'+ch.id+'">تحصيل الباقي</button>'
            + '<button class="btn muted sm" data-act="unpay" data-id="'+ch.id+'">تراجع</button>'
          : '<button class="btn" data-act="pay" data-id="'+ch.id+'">تسجيل دفع</button>';
      var amtLine = partial
        ? '<div class="rsub fee-amt">متبقي ' + egp(left) + ' من ' + egp(amt) + '</div>'
        : '<div class="rsub fee-amt">' + egp(amt) + '</div>';
      var foot = adj
        ? '<span class="lbl adj">متعدل الشهر ده · بدل ' + egp(ch.fee) + '</span>'
        : '<span class="lbl">زي المبلغ الشهري</span>';
      html += '<div class="row stack"><div class="rtop">'
        + '<div class="avatar">'+esc(initials(ch.name))+'</div>'
        + '<div class="rmain"><div class="rname">'+esc(ch.name)+'</div>'
        + amtLine + spLine + '</div>'
        + pill + btn + '</div>'
        + '<div class="fee-foot">' + foot
        + (got > 0 ? '<button class="icon-btn" data-act="pmethod" data-id="'+ch.id+'">طريقة الدفع: ' + PAY_LABEL[pm] + '</button>' : '')
        + '<button class="icon-btn" data-act="amt" data-id="'+ch.id+'">تعديل المبلغ</button>'
        + '</div></div>';
      if(!full){
        lateHtml += '<div class="row stack"><div class="rtop">'
          + '<div class="avatar">'+esc(initials(ch.name))+'</div>'
          + '<div class="rmain"><div class="rname">'+esc(ch.name)+'</div>'
          + (partial ? '<div class="rsub fee-amt">متبقي ' + egp(left) + ' من ' + egp(amt) + '</div>' : '<div class="rsub fee-amt">' + egp(amt) + '</div>')
          + spLine + '</div>'
          + '<button class="btn sm" data-act="pay" data-id="'+ch.id+'">' + (partial ? 'تحصيل الباقي' : 'تسجيل دفع') + '</button>'
          + '</div></div>';
      }
    });
    if(!state.children.length){
      html = '<div class="empty">مفيش أطفال، فمفيش فواتير لسه.<br>أضف الأطفال والمبلغ الشهري من تاب <b>الأطفال</b>، والإجمالي هيتحسب لوحده.'
        + '<div><button class="btn" data-act="add">+ إضافة طفل</button></div></div>';
      lateHtml = "";
    }
    list.innerHTML = html;
    var lateList = document.getElementById("lateList");
    if(lateList){
      lateList.innerHTML = lateHtml || (state.children.length
        ? '<div class="empty">كل الأطفال دفعوا الشهر ده. مفيش حد متأخر.</div>'
        : '<div class="empty">مفيش أطفال لسه.</div>');
    }
    var latePill = document.getElementById("latePill");
    if(latePill){
      latePill.textContent = unpaid + " متأخر";
      latePill.className = "pill " + (unpaid ? "due" : "paid");
    }
    var lateCount = document.getElementById("lateCount");
    if(lateCount) lateCount.textContent = unpaid ? "(" + unpaid + ")" : "";
    var feeListCount = document.getElementById("feeListCount");
    if(feeListCount) feeListCount.textContent = state.children.length ? "(" + state.children.length + ")" : "";
    document.getElementById("fDue").textContent = due.toLocaleString("en-US");
    document.getElementById("fPaid").textContent = paid.toLocaleString("en-US");
    document.getElementById("feeTotalLine").textContent = "إجمالي الشهر " + egp(total) + " · " + state.children.length + " طفل";
    var adjPill = document.getElementById("adjCount");
    adjPill.textContent = adjusted + " متعدل";
    adjPill.hidden = !adjusted;
    document.getElementById("monthLabel").textContent = MONTHS[today.getMonth()] + " " + today.getFullYear();
    document.getElementById("unpaidCount").textContent = unpaid + " متأخر" + (partCount ? " · " + partCount + " جزئي" : "");
    document.getElementById("unpaidCount").className = "pill " + (unpaid ? "due" : "paid");
    var mixEl = document.getElementById("payMix");
    if(mixEl) mixEl.innerHTML = payMixHtml(paySplitOf(todayPay()));
  }

'''

PAYSHEET_JS = u'''  function openPaySheet(id){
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
  }
  function closePaySheet(){
    paysheet.classList.remove("on");
    paysheet.setAttribute("aria-hidden","true");
    payChildId = null;
  }
  function choosePayMethod(m){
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
  }
'''

def patch3(s):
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

    s = span(s, u'  function renderFees(){', u'  /* ---------- المصروفات ---------- */', FEES, "renderFees")

    # paysheet markup: amount field
    s = sub1(s, u'''    <div class="seg payseg" id="paysheetOpts">
      <button type="button" data-p="cash">تحصيل كاش</button>
      <button type="button" data-p="vf">تحصيل فودافون كاش</button>
    </div>''', u'''    <label class="field" for="payAmt">المبلغ المدفوع</label>
    <input class="payamt" id="payAmt" type="number" inputmode="numeric" min="1" step="1" dir="ltr" aria-label="المبلغ المدفوع">
    <p class="hint" id="payAmtHint" style="margin:8px 2px 12px"></p>
    <div class="seg payseg" id="paysheetOpts">
      <button type="button" data-p="cash">تحصيل كاش</button>
      <button type="button" data-p="vf">تحصيل فودافون كاش</button>
    </div>''', "paysheet-html")

    s = span(s, u'  function openPaySheet(id){', u'  function saveSheet(){', PAYSHEET_JS, "paysheet-js")

    # unpay toast
    s = sub1(s, u'''    } else if(act==="unpay"){
      delete todayPay()[id];
      toast("تم إلغاء الدفع");''', u'''    } else if(act==="unpay"){
      delete todayPay()[id];
      toast("تم إلغاء دفع الشهر للطفل");''', "unpay")

    # expenses totals
    s = sub1(s, u'''    var totalExp = 0, paid = 0, due = 0, pay = todayPay();
    state.children.forEach(function(ch){ var amt = feeOf(ch); if(pay[ch.id]) paid += amt; else due += amt; });''',
u'''    var totalExp = 0, paid = 0, due = 0, pay = todayPay();
    state.children.forEach(function(ch){ paid += paidOf(ch); due += remainingOf(ch); });''', "exp-totals")
    return s
