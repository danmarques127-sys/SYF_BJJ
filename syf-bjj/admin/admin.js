/* Panel: add and remove rows, warn about unsaved work. */
(function () {
  "use strict";
  var dirty = false;
  document.addEventListener("click", function (e) {
    var add = e.target.closest("[data-add]");
    if (!add) return;
    var list = add.parentNode, i = list.dataset.next++, box = document.createElement("div");
    box.innerHTML = list.querySelector("template").innerHTML.replace(/__i__/g, i);
    var row = box.firstElementChild;
    list.insertBefore(row, add);
    row.querySelector("input:not([type=hidden]),select").focus();
    dirty = true;
  });
  document.addEventListener("input", function (e) {
    if (e.target.closest("[data-guard]")) dirty = true;
    if (/\[remove\]$/.test(e.target.name)) e.target.closest("fieldset").classList.toggle("is-removed", e.target.checked);
  });
  document.addEventListener("submit", function (e) {
    var ask = e.target.dataset.confirm;
    if (ask && !window.confirm(ask)) { e.preventDefault(); return; }
    dirty = false;
    var b = e.submitter;
    if (b) setTimeout(function () { b.disabled = true; b.textContent = "Saving…"; });
  });
  window.addEventListener("beforeunload", function (e) { if (dirty) e.preventDefault(); });
})();
