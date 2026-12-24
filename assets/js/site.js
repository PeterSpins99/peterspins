/* PeterSpins — kleine scripts: contact tonen, agenda bijwerken, formulier versturen */
(function () {
  "use strict";

  /* 1. E-mail en telefoon pas na een klik in elkaar zetten (tegen spambots) */
  var parts = {
    mail: ["info", "peterspins", "nl"],
    tel: ["6", "1178", "5809"]
  };

  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text) n.textContent = text;
    return n;
  }

  document.querySelectorAll("[data-reveal]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var slot = btn.parentNode;
      slot.textContent = "";
      if (btn.dataset.reveal === "mail") {
        var addr = parts.mail[0] + "@" + parts.mail[1] + "." + parts.mail[2];
        var a = el("a", { href: "mailto:" + addr }, addr);
        slot.appendChild(a);
        a.focus();
      } else {
        var num = parts.tel.join("");
        var shown = "06 " + num.slice(1, 3) + " " + num.slice(3, 5) + " " + num.slice(5, 7) + " " + num.slice(7);
        var t = el("a", { href: "tel:+31" + num }, shown);
        var wa = el("a", { href: "https://wa.me/31" + num, target: "_blank", rel: "noopener", class: "wa" }, "WhatsApp");
        slot.appendChild(t);
        slot.appendChild(wa);
        t.focus();
      }
    });
  });

  /* 2. Agenda: optredens die voorbij zijn schuiven naar "Laatst gedraaid" */
  var up = document.getElementById("upcoming");
  var past = document.getElementById("past");
  if (up && past) {
    var now = new Date();
    Array.prototype.slice.call(up.querySelectorAll("li[data-end]")).forEach(function (li) {
      var end = new Date(li.dataset.end);
      if (isNaN(end) || end >= now) return;
      if (!li.dataset.private) {
        var item = document.createElement("li");
        item.appendChild(el("time", { datetime: li.querySelector("time").getAttribute("datetime") }, li.dataset.label));
        item.appendChild(document.createTextNode(li.querySelector("strong").textContent));
        if (li.dataset.venue) {
          item.appendChild(document.createTextNode(" · "));
          item.appendChild(li.dataset.venueUrl
            ? el("a", { href: li.dataset.venueUrl, target: "_blank", rel: "noopener" }, li.dataset.venue)
            : document.createTextNode(li.dataset.venue));
        }
        past.insertBefore(item, past.firstChild);
      }
      li.remove();
    });
    while (past.children.length > 6) past.removeChild(past.lastElementChild);
    var empty = document.getElementById("upcoming-empty");
    if (empty) empty.hidden = up.children.length > 0;
  }

  /* 3. Recensies opzij bladeren */
  var q = document.getElementById("quotes");
  if (q) {
    var btns = document.querySelectorAll(".qbtn");
    var step = function () {
      var card = q.querySelector(".quote");
      return card ? card.getBoundingClientRect().width + 40 : q.clientWidth;
    };
    var update = function () {
      btns.forEach(function (b) {
        var dir = Number(b.dataset.q);
        b.disabled = dir < 0 ? q.scrollLeft <= 4 : q.scrollLeft + q.clientWidth >= q.scrollWidth - 4;
      });
    };
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        q.scrollBy({ left: Number(b.dataset.q) * step(), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
      });
    });
    q.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        q.scrollBy({ left: (e.key === "ArrowRight" ? 1 : -1) * step() });
      }
    });
    q.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  /* 4. Formulier versturen zonder de pagina te verlaten */
  var form = document.getElementById("contact-form");
  var status = document.getElementById("form-status");
  if (form && status && window.fetch) {
    form.addEventListener("submit", function (e) {
      if (form.action.indexOf("JOUW_FORMSPREE_ID") !== -1) {
        e.preventDefault();
        status.className = "status err";
        status.textContent = "Het formulier is nog niet gekoppeld. Gebruik voorlopig mail of WhatsApp.";
        return;
      }
      e.preventDefault();
      var btn = form.querySelector("button[type=submit]");
      btn.disabled = true;
      status.className = "status";
      status.textContent = "Bezig met versturen…";
      fetch(form.action, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          status.className = "status ok";
          status.textContent = "Dank je! Je aanvraag is binnen. Je hoort binnen een dag of Peter kan.";
        })
        .catch(function () {
          status.className = "status err";
          status.textContent = "Versturen lukte niet. Probeer het nog eens, of stuur een WhatsApp.";
        })
        .finally(function () { btn.disabled = false; });
    });
  }
})();
