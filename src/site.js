const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
for (const button of $$("[data-mode]")) {
  button.onclick = () => {
    $("#catalog").className = button.dataset.mode;
    for (const b of $$("[data-mode]"))
      b.setAttribute("aria-pressed", String(b === button));
  };
}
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
$(".dawn").onclick = () => {
  const landscape = $(".landscape");
  landscape.classList.remove("sailing");
  void landscape.offsetWidth;
  landscape.classList.add("sailing");
};
