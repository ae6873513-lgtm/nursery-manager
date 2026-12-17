#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch 2: the public demo page (nursery-manager.html) - same feature, its own Excel shape."""
import io

src = io.open('patch.py', encoding='utf-8').read().replace('main()\n', '')
ns = {}
exec(compile(src, 'patch', 'exec'), ns)
P = list(ns['P'])

P[21] = ("""    var feeSheet = [[B("الطفل"), B("ولد/بنت"), B("المبلغ المطلوب"), B("الحالة"), B("المبلغ الشهري"), B("ملاحظة")]];""",
"""    var feeSheet = [[B("الطفل"), B("ولد/بنت"), B("المبلغ المطلوب"), B("الحالة"), B("طريقة الدفع"), B("المبلغ الشهري"), B("ملاحظة")]];""")

P[22] = ("""    feeSheet.push([B("الإجمالي"), "", MB(feeTotal), "", "", ""]);
    feeSheet.push([B("اتحصّل"), "", MB(feePaid), "", "", ""]);
    feeSheet.push([B("متأخر"), "", MB(feeTotal - feePaid), "", "", ""]);
    if(!feeRows.length) feeSheet.splice(1, 0, ["مفيش أطفال مسجلين", "", "", "", "", ""]);""",
"""    feeSheet.push([B("الإجمالي"), "", MB(feeTotal), "", "", "", ""]);
    feeSheet.push([B("اتحصّل"), "", MB(feePaid), "", "", "", ""]);
    feeSheet.push([B("منه كاش"), "", MB(feeSplit.cash), "", "", "", ""]);
    feeSheet.push([B("منه فودافون كاش"), "", MB(feeSplit.vf), "", "", "", ""]);
    if(feeSplit.other) feeSheet.push([B("منه من غير تحديد"), "", MB(feeSplit.other), "", "", "", ""]);
    feeSheet.push([B("متأخر"), "", MB(feeTotal - feePaid), "", "", "", ""]);
    if(!feeRows.length) feeSheet.splice(1, 0, ["مفيش أطفال مسجلين", "", "", "", "", "", ""]);""")

P[23] = ("""    sheets.push({name: "الفواتير", freeze: 1, cols: [22, 9, 15, 10, 15, 20], rows: feeSheet});""",
"""    sheets.push({name: "الفواتير", freeze: 1, cols: [22, 9, 15, 10, 14, 15, 20], rows: feeSheet});""")

f = 'nursery-manager.html'
t = io.open(f, encoding='utf-8').read()
if 'PAY_LABEL' in t:
    print('already patched')
else:
    for i, (old, new) in enumerate(P):
        n = t.count(old)
        if n != 1:
            raise SystemExit('ANCHOR %d x%d in %s:\n%s' % (i, n, f, old[:140]))
        t = t.replace(old, new)
    io.open(f, 'w', encoding='utf-8').write(t)
    print('patched', f)
