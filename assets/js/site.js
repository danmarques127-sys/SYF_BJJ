/* Submit Your Friend Academy: site.js. Vanilla, no dependencies.
   Without JavaScript the menu, schedule, prices, posts and form still work; the events calendar links to the schedule. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function track(name, params) { if (typeof window.gtag === "function") window.gtag("event", name, params); }

  /* ---------- Menu ---------- */
  var toggle = $(".nav-toggle"), nav = $("#site-nav"), desktop = window.matchMedia("(min-width: 1200px)");
  function setNav(open) {
    toggle.setAttribute("aria-expanded", String(open));
    $(".label", toggle).textContent = open ? "Close" : "Menu";
    nav.classList.toggle("is-open", open);
    document.body.classList.toggle("nav-open", open);
  }
  function closeSubs(except) {
    $$(".nav-parent[aria-expanded='true']").forEach(function (b) { if (b !== except) b.setAttribute("aria-expanded", "false"); });
  }
  toggle.addEventListener("click", function () { setNav(toggle.getAttribute("aria-expanded") !== "true"); });
  desktop.addEventListener("change", function () { setNav(false); });
  $$(".nav-parent").forEach(function (b) {
    b.addEventListener("click", function () {
      closeSubs(b);
      b.setAttribute("aria-expanded", String(b.getAttribute("aria-expanded") !== "true"));
    });
  });
  document.addEventListener("click", function (e) {
    if (e.target.closest(".site-header")) return;
    closeSubs();
    if (nav.classList.contains("is-open")) setNav(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var sub = $(".nav-parent[aria-expanded='true']");
    if (sub) { closeSubs(); sub.focus(); }
    else if (nav.classList.contains("is-open")) { setNav(false); toggle.focus(); }
  });

  /* ---------- Dates: always the academy's day, wherever the visitor is ---------- */
  var DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  var now = {};
  new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" })
    .formatToParts(new Date()).forEach(function (p) { now[p.type] = p.value; });
  var today = now.year + "-" + now.month + "-" + now.day, time = now.hour + ":" + now.minute;
  function parse(iso) { var p = iso.split("-"); return new Date(+p[0], p[1] - 1, +p[2], 12); }
  function iso(d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function dayName(s) { return DAYS[parse(s).getDay()]; }

  /* ---------- Schedule: filters, day tabs on phones, today ---------- */
  $$(".timetable").forEach(function (table) {
    var days = $$(".day", table), wrap = $(".days", table), tabs = el("div", "day-tabs");
    tabs.setAttribute("role", "group");
    tabs.setAttribute("aria-label", "Choose a day");
    function pick(name) {
      days.forEach(function (d) { d.classList.toggle("is-picked", d.dataset.day === name); });
      $$("button", tabs).forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.day === name)); });
    }
    days.forEach(function (d) {
      var b = el("button", "", d.dataset.day.slice(0, 3));
      b.type = "button";
      b.dataset.day = d.dataset.day;
      b.setAttribute("aria-label", d.dataset.day);
      b.addEventListener("click", function () { pick(b.dataset.day); });
      tabs.appendChild(b);
      if (d.dataset.day === dayName(today)) d.classList.add("is-today");
    });
    table.insertBefore(tabs, wrap);
    // Phones open on today, or on the next day that has a class of this program.
    var names = days.map(function (d) { return d.dataset.day; }), from = names.indexOf(dayName(today));
    var next = names.slice(from).concat(names).filter(function (n) { return $('[data-day="' + n + '"] [data-groups]', table); })[0];
    pick(next || dayName(today));
    var filters = $(".filters", table);
    if (!filters) return;
    filters.hidden = false;
    days.forEach(function (d) {
      var none = el("li", "slot slot--note", "No class in this group");
      none.dataset.none = "";
      none.hidden = true;
      $("ul", d).appendChild(none);
    });
    filters.addEventListener("click", function (e) {
      var b = e.target.closest("button"), key = b && b.dataset.filter;
      if (!key) return;
      $$("button", filters).forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      days.forEach(function (d) {
        var shown = 0;
        $$("[data-groups]", d).forEach(function (s) {
          s.hidden = key !== "all" && s.dataset.groups.split(" ").indexOf(key) < 0;
          if (!s.hidden) shown++;
        });
        $("[data-none]", d).hidden = shown > 0;
      });
      track("schedule_filter", { filter: key });
    });
  });

  /* ---------- Pop-up notice: once per visitor, and again when the academy changes it ---------- */
  var notice = $("#notice");
  if (notice && notice.showModal) {
    var seen = null;
    try { seen = localStorage.getItem("syf-notice"); } catch (e) { /* storage blocked: show it */ }
    if (seen !== notice.dataset.key) {
      notice.showModal();
      notice.addEventListener("close", function () {
        try { localStorage.setItem("syf-notice", notice.dataset.key); } catch (e) { /* storage blocked */ }
      });
      notice.addEventListener("click", function (e) { if (e.target === notice || e.target.closest("a")) notice.close(); });
    }
  }

  /* ---------- Home panel and events calendar ---------- */
  var source = $("#calendar-data"), data = source && JSON.parse(source.textContent);
  function eventsOn(s) { return data.events.filter(function (e) { return e.date <= s && s <= (e.end || e.date); }); }
  function dayItems(s, from) {
    var list = el("ul", "agenda"), evs = eventsOn(s), closed = evs.some(function (e) { return e.closed; });
    evs.forEach(function (e) {
      var li = el("li", "agenda-event");
      li.appendChild(el("span", "slot-time", e.time || "Event"));
      li.appendChild(el("span", "slot-name", e.title + ". " + e.text));
      list.appendChild(li);
    });
    if (!closed) data.week[dayName(s)].forEach(function (c) {
      if (from && c[0] < from) return;
      var li = el("li");
      li.appendChild(el("span", "slot-time", c[1]));
      li.appendChild(el("span", "slot-name", c[2]));
      list.appendChild(li);
    });
    return list;
  }

  var panel = $("[data-today]");
  if (panel && data) {
    var day = today, list = dayItems(day, time), title = "Still to come today";
    if (!list.children.length) {
      var next = parse(today);
      next.setDate(next.getDate() + 1);
      day = iso(next);
      list = dayItems(day);
      title = "On the mat tomorrow";
    }
    $("h2", panel).textContent = title;
    $("p", panel).replaceWith(el("p", "", dayName(day)), list);
  }

  var cal = $("[data-calendar]");
  if (cal && data) {
    var picked = today, shown = parse(today);
    shown.setDate(1);
    var first = iso(shown);
    var draw = function (focus) {
      cal.textContent = "";
      var month = shown.toLocaleDateString("en-US", { month: "long", year: "numeric" });
      var bar = el("div", "cal-bar"), prev = el("button", "", "Previous"), nextB = el("button", "", "Next"), h = el("h3", "", month);
      h.setAttribute("aria-live", "polite");
      prev.type = nextB.type = "button";
      prev.disabled = iso(shown) <= first;
      var move = function (n, name) {
        return function () {
          shown.setMonth(shown.getMonth() + n);
          picked = iso(shown) === first ? today : iso(shown);
          draw(name);
        };
      };
      prev.addEventListener("click", move(-1, "prev"));
      nextB.addEventListener("click", move(1, "next"));
      bar.append(prev, h, nextB);
      var grid = el("div", "cal-grid");
      DAYS.forEach(function (d) { var s = el("span", "cal-head", d.slice(0, 3)); s.setAttribute("aria-hidden", "true"); grid.appendChild(s); });
      for (var i = 0; i < shown.getDay(); i++) grid.appendChild(el("span"));
      var d = new Date(shown);
      while (d.getMonth() === shown.getMonth()) {
        var s = iso(d), b = el("button", "cal-day", d.getDate()), evs = eventsOn(s);
        b.type = "button";
        b.dataset.date = s;
        b.disabled = s < today;
        b.setAttribute("aria-pressed", String(s === picked));
        b.setAttribute("aria-label", d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" }) + (evs.length ? ", " + evs[0].title : ""));
        if (s === today) b.classList.add("is-today");
        if (evs.length) b.classList.add("has-event");
        grid.appendChild(b);
        d.setDate(d.getDate() + 1);
      }
      grid.addEventListener("click", function (e) {
        var b = e.target.closest(".cal-day");
        if (b) { picked = b.dataset.date; draw("day"); }
      });
      var detail = el("div", "cal-detail");
      detail.setAttribute("aria-live", "polite");
      detail.append(el("h3", "", parse(picked).toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })), dayItems(picked));
      var left = el("div");
      left.append(bar, grid);
      cal.append(left, detail);
      if (focus === "day") $("[data-date='" + picked + "']", cal).focus();
      if (focus === "prev") (prev.disabled ? nextB : prev).focus();
      if (focus === "next") nextB.focus();
    };
    draw();
  }

  /* ---------- Forms (Formspree, or the visitor's email app until the form id is set in data.py) ---------- */
  var RULES = {
    name: [function (v) { return v.length >= 2; }, "Please enter your name."],
    phone: [function (v) { return v.replace(/\D/g, "").replace(/^1(?=\d{10}$)/, "").length === 10; }, "Please enter a 10-digit phone number."],
    email: [function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v); }, "Please enter a valid email address."],
    program: [function (v) { return v !== ""; }, "Please choose a program."],
    child_age: [function (v) { return +v >= 2 && +v <= 17; }, "Please enter your child's age."]
  };
  function check(field) {
    var rule = RULES[field.dataset.validate], ok = rule[0](field.value.trim());
    field.setAttribute("aria-invalid", String(!ok));
    document.getElementById(field.id + "-error").textContent = ok ? "" : rule[1];
    return ok;
  }
  $$(".lead-form").forEach(function (form) {
    var status = $(".form-status", form), button = $("button[type='submit']", form), fields = $$("[data-validate]", form);
    var call = $(".site-footer a[href^='tel:']"), mail = $(".site-footer a[href^='mailto:']");
    fields.forEach(function (f) { f.addEventListener("blur", function () { if (f.getAttribute("aria-invalid") === "true") check(f); }); });
    function say(kind, text) {
      status.className = "form-status is-" + kind;
      status.textContent = text;
      if (kind === "error") status.append(" Please call ", call.cloneNode(true), " or email ", mail.cloneNode(true), ".");
      status.tabIndex = -1;
      status.focus();
    }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      status.textContent = "";
      var bad = fields.filter(function (f) { return !check(f); });
      if (bad.length) { bad[0].focus(); return; }
      if (form.elements._gotcha.value) { say("success", "Thank you! We received your request."); return; }
      var entries = new FormData(form);
      if (form.action.indexOf("mailto:") === 0) {
        var lines = [];
        entries.forEach(function (v, k) { if (k[0] !== "_" && v) lines.push(k.replace(/_/g, " ") + ": " + v); });
        window.location.href = form.action + "?subject=" + encodeURIComponent(entries.get("_subject")) + "&body=" + encodeURIComponent(lines.join("\r\n"));
        say("success", "Your email app should open now. Press send there to finish. If it does not open, call " + call.textContent + ".");
        return;
      }
      button.disabled = true;
      fetch(form.action, { method: "POST", body: entries, headers: { Accept: "application/json" } }).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        form.reset();
        say("success", "Thank you! We received your request and will contact you soon.");
        track("generate_lead", { form_id: form.id });
      }).catch(function () {
        say("error", "Sorry, your request was not sent.");
      }).finally(function () { button.disabled = false; });
    });
  });

  /* ---------- GA4 contact events ---------- */
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a[href]");
    if (!a) return;
    var h = a.href, p = { link_location: a.closest(".mobile-cta") ? "mobile_bar" : a.closest("header") ? "header" : a.closest("footer") ? "footer" : "content", page_path: location.pathname };
    if (h.indexOf("tel:") === 0) track("click_to_call", p);
    else if (h.indexOf("mailto:") === 0) track("email_click", p);
    else if (h.indexOf("query_place_id") > 0) track("review_link_click", p);
    else if (h.indexOf("google.com/maps") > 0) track("directions_click", p);
    else if (h.indexOf("zenplanner.com") > 0) track("booking_click", p);
  });
})();
