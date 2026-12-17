# -*- coding: utf-8 -*-
def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1: raise SystemExit("FAIL %s: count=%d" % (label, n))
    return s.replace(old, new)

def patch2(s):
    # ---- 3) all-parents functions appended after fillChildSelect ----
    old_fill = u'''  function fillChildSelect(){
    var sel = document.getElementById("msgChild"), html = "";
    if(!state.children.length){
      sel.innerHTML = '<option value="">— مفيش أطفال —</option>';
      return;
    }
    state.children.forEach(function(ch){
      html += '<option value="'+ch.id+'">'+esc(ch.name)+'</option>';
    });
    sel.innerHTML = html;
  }'''
    new_fill = old_fill + u'''

  /* ---------- الرسائل: كل الأولياء ---------- */
  function sentToday(){
    if(!state.sent || typeof state.sent !== "object") state.sent = {};
    var d = dayKey(today);
    if(!state.sent[d] || typeof state.sent[d] !== "object") state.sent[d] = {};
    if(!state.sent[d][tpl] || typeof state.sent[d][tpl] !== "object") state.sent[d][tpl] = {};
    return state.sent[d][tpl];
  }
  function msgAllTemplate(){
    var dummy = {id: "__all__", name: "«الاسم»", g: "", fee: 0, phone: ""};
    return buildMessageFor(dummy, {amtText: "«المبلغ»"});
  }
  function msgAllText(){
    var ta = document.getElementById("msgTextAll");
    return ta ? ta.value : "";
  }
  function personalize(ch){
    return String(msgAllText())
      .replace(/«الاسم»/g, ch.name)
      .replace(/«المبلغ»/g, egp(remainingOf(ch)));
  }
  function renderMsgAll(){
    var ta = document.getElementById("msgTextAll");
    if(ta && (!msgAllEdited || !ta.value)) ta.value = msgAllTemplate();
    var list = document.getElementById("msgAllList");
    if(!list) return;
    var sent = sentToday(), done = 0, html = "";
    state.children.forEach(function(ch){
      var isSent = !!sent[ch.id];
      if(isSent) done++;
      var num = digitsPhone(ch.phone);
      var body = personalize(ch);
      html += '<div class="row stack msgall-row' + (isSent ? ' is-sent' : '') + '">'
        + '<div class="rtop">'
        + '<div class="avatar">' + esc(initials(ch.name)) + '</div>'
        + '<div class="rmain"><div class="rname">' + esc(ch.name) + '</div>'
        + '<div class="rsub">' + (num ? esc(ch.phone) : "مفيش رقم ولي أمر") + '</div></div>'
        + (num
            ? '<a class="btn sm" target="_blank" rel="noopener" href="https://wa.me/' + num + '?text=' + encodeURIComponent(body) + '">واتساب</a>'
            : '<span class="pill due">مفيش رقم</span>')
        + '<button class="icon-btn' + (isSent ? ' ok' : '') + '" data-sent="' + ch.id + '">' + (isSent ? 'اتبعت ✓' : 'تم') + '</button>'
        + '</div></div>';
    });
    if(!state.children.length){
      html = '<div class="empty">مفيش أطفال لسه.<br>أضف الأطفال من تاب <b>الأطفال</b> وبعدها ابعت للكل من هنا.</div>';
    }
    list.innerHTML = html;
    var pr = document.getElementById("msgAllProgress");
    if(pr){
      pr.textContent = state.children.length ? (done + " من " + state.children.length + " اتبعتوا") : "—";
      pr.className = "pill " + (state.children.length && done === state.children.length ? "paid" : "due");
    }
    var c = document.getElementById("msgAllCount");
    if(c) c.textContent = state.children.length ? "(" + state.children.length + ")" : "";
  }
  function openNextMsg(){
    var sent = sentToday();
    for(var i = 0; i < state.children.length; i++){
      var ch = state.children[i];
      if(sent[ch.id]) continue;
      var num = digitsPhone(ch.phone);
      if(!num) continue;
      window.open("https://wa.me/" + num + "?text=" + encodeURIComponent(personalize(ch)), "_blank");
      toast("فتحنا محادثة " + ch.name);
      return;
    }
    toast("كل الأولياء اتبعتلهم النهاردة");
  }
  function copyAllMsgs(){
    var parts = [];
    state.children.forEach(function(ch){
      if(!digitsPhone(ch.phone)) return;
      parts.push("— " + ch.name + " —\\n" + personalize(ch));
    });
    if(!parts.length){ toast("مفيش أرقام أولياء مسجلة"); return; }
    var txt = parts.join("\\n\\n");
    function done(){ toast("تم نسخ رسايل " + parts.length + " ولي أمر"); }
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(txt).then(done, function(){ fallbackCopy(txt, done); });
    } else fallbackCopy(txt, done);
  }
  function setMsgMode(m){
    msgMode = (m === "all") ? "all" : "one";
    var one = document.getElementById("msgOne"), all = document.getElementById("msgAll");
    if(one) one.hidden = (msgMode !== "one");
    if(all) all.hidden = (msgMode !== "all");
    var box = document.getElementById("msgMode");
    if(box) box.querySelectorAll("button").forEach(function(b){
      b.classList.toggle("on", b.getAttribute("data-mode") === msgMode);
    });
    if(msgMode === "all") renderMsgAll(); else renderMsg();
  }'''
    s = sub1(s, old_fill, new_fill, "fillChildSelect+all")

    # ---- 4) wiring for all-mode ----
    old_wire = u'''  document.getElementById("tplChips").addEventListener("click", function(ev){'''
    new_wire = u'''  document.getElementById("msgMode").addEventListener("click", function(ev){
    var b = ev.target.closest("[data-mode]");
    if(b) setMsgMode(b.getAttribute("data-mode"));
  });
  document.getElementById("tplChipsAll").addEventListener("click", function(ev){
    var c = ev.target.closest(".chip");
    if(!c) return;
    tpl = c.getAttribute("data-tpl");
    msgAllEdited = false;
    document.getElementById("tplChipsAll").querySelectorAll(".chip").forEach(function(x){ x.classList.toggle("on", x === c); });
    document.querySelectorAll("#tplChips .chip").forEach(function(x){ x.classList.toggle("on", x.getAttribute("data-tpl") === tpl); });
    renderMsgAll();
  });
  document.getElementById("msgTextAll").addEventListener("input", function(){ msgAllEdited = true; });
  document.getElementById("resetMsgAllBtn").addEventListener("click", function(){
    msgAllEdited = false; renderMsgAll(); toast("رجّعنا النص الأصلي");
  });
  document.getElementById("copyAllBtn").addEventListener("click", copyAllMsgs);
  document.getElementById("nextBtn").addEventListener("click", openNextMsg);
  document.getElementById("msgAllList").addEventListener("click", function(ev){
    var b = ev.target.closest("[data-sent]");
    if(!b) return;
    var id = b.getAttribute("data-sent");
    var sent = sentToday();
    if(sent[id]) delete sent[id]; else sent[id] = true;
    save();
    renderMsgAll();
  });
  document.getElementById("tplChips").addEventListener("click", function(ev){'''
    s = sub1(s, old_wire, new_wire, "wire-all")
    return s
