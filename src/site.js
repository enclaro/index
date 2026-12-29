const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const root = document.documentElement;
const labels = $$("[data-label]").map((el) => [
  el,
  el.getAttribute("aria-label"),
  el.dataset.label,
]);
const offlineEnglish = root.lang === "en";
const toggle = $(".ec-language");
const destinations = $$(".visit").map((a) => [a, a.href]);
function language(selected) {
  const url = new URL(location.href);
  const offline = url.protocol === "file:";
  const englishPath = offline ? offlineEnglish : /^\/en\/?$/.test(url.pathname);
  const english = selected ?? (url.hash === "#en" ||
    (url.hash !== "#es" && (url.searchParams.get("lang") === "en" || englishPath)));
  if (!offline) {
    url.pathname = english ? "/en" : "/";
    if (url.hash === "#es" || url.hash === "#en") url.hash = "";
    if (url.searchParams.has("lang")) url.searchParams.delete("lang");
    if (url.href !== location.href) history.replaceState(null, "", url);
  }
  root.lang = english ? "en" : "es-AR";
  const meta = share[root.lang];
  document.title = meta.title;
  $("link[rel=canonical]").href = meta.url;
  $('meta[property="og:url"]').content = meta.url;
  $('meta[property="og:locale"]').content = meta.locale;
  $("meta[name=description]").content = meta.description;
  for (const [key, text] of [["title", meta.title], ["description", meta.description], ["image:alt", meta.alt]]) {
    $(`meta[property="og:${key}"]`).content = text;
    $(`meta[name="twitter:${key}"]`).content = text;
  }
  for (const [el, es, en] of labels)
    el.setAttribute("aria-label", english ? en : es);
  for (const [link, original] of destinations) {
    const target = new URL(original);
    if (english) target.searchParams.set("lang", "en");
    else target.searchParams.delete("lang");
    link.href = target.href;
    link.hreflang = root.lang;
  }
  toggle.setAttribute("aria-checked", String(english));
  $(".ec-brand").href = english ? "#en" : "#es";
  setSun(dawn.getAttribute("aria-pressed") === "true");
}
toggle.onclick = () => {
  if (location.protocol === "file:") location.hash = root.lang === "en" ? "es" : "en";
  else language(root.lang !== "en");
};
window.addEventListener("hashchange", () => language());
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
