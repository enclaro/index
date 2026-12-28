const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const root = document.documentElement;
const labels = $$("[data-label]").map((el) => [
  el,
  el.getAttribute("aria-label"),
  el.dataset.label,
]);
const spanishDescription = $("meta[name=description]").content;
function language() {
  const english = location.hash === "#en";
  root.lang = english ? "en" : "es-AR";
  document.title = english
    ? "En Claro · Argentina, explained"
    : "En Claro · Argentina, en claro";
  $("meta[name=description]").content = english
    ? $(".intro p [lang=en]").textContent
    : spanishDescription;
  for (const [el, es, en] of labels)
    el.setAttribute("aria-label", english ? en : es);
  for (const link of $$("[data-lang]"))
    link.setAttribute(
      "aria-current",
      String(link.dataset.lang === (english ? "en" : "es")),
    );
  $(".ec-brand").href = english ? "#en" : "#es";
}
window.addEventListener("hashchange", language);
language();
$(".skip").onclick = (e) => {
  e.preventDefault();
  $("#proyectos").focus();
};
$(".ec-brand").onclick = (e) => {
  e.preventDefault();
  window.scrollTo(0, 0);
};
for (const b of $$("[data-open]"))
  b.onclick = () => {
    $("dialog[open]")?.close();
    document.getElementById(b.dataset.open).showModal();
  };
for (const dlg of $$("dialog")) {
  dlg.querySelector(".close").onclick = () => dlg.close();
  dlg.onclick = (e) => {
    if (e.target !== dlg) return;
    const b = dlg.getBoundingClientRect();
    if (
      e.clientX < b.left ||
      e.clientX > b.right ||
      e.clientY < b.top ||
      e.clientY > b.bottom
    )
      dlg.close();
  };
}
const dawn = $(".dawn");
function setSun(raised) {
  $(".landscape").classList.toggle("raised", raised);
  dawn.setAttribute("aria-pressed", String(raised));
  const english = root.lang === "en";
  dawn.setAttribute(
    "aria-label",
    raised
      ? english
        ? "Lower the sun"
        : "Bajar el sol"
      : english
        ? "Raise the sun"
        : "Hacer subir el sol",
  );
}
dawn.onclick = () => setSun(dawn.getAttribute("aria-pressed") !== "true");
window.addEventListener("hashchange", () =>
  setSun(dawn.getAttribute("aria-pressed") === "true"),
);
