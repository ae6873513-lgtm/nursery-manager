# -*- coding: utf-8 -*-
def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1: raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)

REP = u'''  function repPaidOf(mk, id){
    var m = (state.pay && state.pay[mk]) ? state.pay[mk] : null;
    return !!(m && m[id]);
  }
  function repPaidAmountOf(mk, ch, fee){
    return Math.min(Number(fee) || 0, paidAmountOf(ch.id, mk, fee));
  }
  function repPayMethod(mk, id){
    return payMethodOf(id, mk);
  }
  function repPaySplit(mk, kids){
    var out = {cash: 0, vf: 0, other: 0};
    (kids || []).forEach(function(ch){
      var f = repFeeOf(mk, ch);
      payEntriesOf(ch.id, mk).forEach(function(p){
        var a = (p.a === null || p.a === undefined) ? f : (Number(p.a) || 0);
        if(p.m === "cash") out.cash += a;
        else if(p.m === "vf") out.vf += a;
        else out.other += a;
      });
    });
    return out;
  }'''

FEEROWS = u'''    var feeTotal = 0, feePaid = 0, feeRows = [], partTot = {reg: 0, uni: 0, tui: 0}, unsplitTotal = 0;
    kids.forEach(function(ch){
      var amt = repFeeOf(mk, ch), got = repPaidAmountOf(mk, ch, amt), left = Math.max(0, amt - got);
      var sp = splitOf(ch.id, mk);
      feeTotal += amt; feePaid += got;
      if(sp){ partTot.reg += sp.reg; partTot.uni += sp.uni; partTot.tui += sp.tui; }
      else unsplitTotal += amt;
      var pmk = repPayMethod(mk, ch.id);
      feeRows.push([ch.name, repGender(ch), M(amt),
                    left <= 0 ? "مدفوع" : (got > 0 ? "مدفوع جزئي" : "متأخر"),
                    M(got), M(left),
                    got > 0 ? (pmk ? PAY_LABEL[pmk] : "—") : "",
                    sp ? M(sp.reg) : "", sp ? M(sp.uni) : "", sp ? M(sp.tui) : "",
                    M(Number(ch.fee) || 0), amt === (Number(ch.fee) || 0) ? "" : "متعدل الشهر ده"]);
    });'''

CSSOLD = u'''.pill.needg{background:var(--amber-soft);color:var(--amber);border:0;font:inherit;font-size:11px;
  padding:3px 8px;border-radius:999px;font-weight:600;cursor:pointer;white-space:nowrap}'''
CSSNEW = CSSOLD + u'''
.pill.part{background:var(--amber-soft);color:#92400e}
.icon-btn.ok{background:#dcfce7;color:#166534}
.msgall-row.is-sent{opacity:.6}
.msgall-row.is-sent .rname{text-decoration:line-through}
.msgmode{margin-bottom:14px}
#paysheet input.payamt{width:100%;box-sizing:border-box;font:inherit;font-size:19px;font-weight:700;
  padding:12px;border-radius:13px;border:1px solid var(--line);background:#fff;color:var(--ink);text-align:center}
#paysheet input.payamt:focus{outline:2px solid var(--primary);outline-offset:1px}'''

def patch4(s):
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

    s = sub1(s, CSSOLD, CSSNEW, "css")
    return s
