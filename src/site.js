const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const root = document.documentElement;
const labels = $$("[data-label]").map((el) => [
  el,
  el.getAttribute("aria-label"),
  el.dataset.label,
]);
const spanishDescription = $("meta[name=description]").content;
const toggle = $(".ec-language");
const destinations = $$(".visit").map((a) => [a, a.href]);
function language() {
  const url = new URL(location.href);
  const english =
    url.hash === "#en" ||
    (url.hash !== "#es" && url.searchParams.get("lang") === "en");
  root.lang = english ? "en" : "es-AR";
  document.title = english
    ? "En Claro · Argentina, explained"
    : "En Claro · Argentina, en claro";
  $("meta[name=description]").content = english
    ? $(".intro p [lang=en]").textContent
    : spanishDescription;
  for (const [el, es, en] of labels)
    el.setAttribute("aria-label", english ? en : es);
  for (const [link, original] of destinations) {
    const target = new URL(original);
    if (english) target.searchParams.set("lang", "en");
    link.href = target.href;
    link.hreflang = root.lang;
  }
  toggle.setAttribute("aria-checked", String(english));
  $(".ec-brand").href = english ? "#en" : "#es";
  setSun(dawn.getAttribute("aria-pressed") === "true");
}
toggle.onclick = () => {
  location.hash = root.lang === "en" ? "es" : "en";
};
window.addEventListener("hashchange", language);
$(".skip").onclick = (e) => {
  e.preventDefault();
  $("#proyectos").focus();
};
$(".ec-brand").onclick = (e) => {
  e.preventDefault();
  window.scrollTo(0, 0);
};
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
language();
