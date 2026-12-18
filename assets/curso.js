{
const ca = document.documentElement.lang === "ca", L = (es, c) => ca ? c : es;
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
const leer = k => { try { return localStorage.getItem(k); } catch { return null; } };

// ---------- Audio: la voz italiana del dispositivo ----------
const synth = window.speechSynthesis;
const aviso = document.getElementById("aviso");
let reloj;
const avisar = t => { aviso.textContent = t; aviso.hidden = false; clearTimeout(reloj); reloj = setTimeout(() => aviso.hidden = true, 5000); };
const voz = () => synth?.getVoices().filter(v => /^it/i.test(v.lang)).sort((a, b) => /natural|google|premium|enhanced/i.test(b.name) - /natural|google|premium|enhanced/i.test(a.name))[0];
const limpiar = t => t.replace(/\([^)]*\)/g, " ").replace(/\s+/g, " ").trim();
function decir(texto, fin) {
  const v = voz();
  if (!v) { avisar(L("Este dispositivo no tiene voz italiana. Añádela en sus ajustes de idioma o voz.", "Aquest dispositiu no té veu italiana. Afegeix-la als ajustos d'idioma o veu.")); fin?.(); return false; }
  const u = new SpeechSynthesisUtterance(limpiar(texto));
  u.lang = "it-IT"; u.voice = v; u.rate = .9; u.onend = u.onerror = () => fin?.();
  synth.speak(u);
  return true;
}
function sonar(el, fin) {
  const ya = () => { el.classList.remove("suena"); fin?.(); };
  el.classList.add("suena");
  decir(el.textContent, ya);
}
synth?.getVoices();

for (const el of $$("i[lang=it]")) { el.tabIndex = 0; el.setAttribute("role", "button"); el.title = L("Escuchar", "Escolta"); }
const tocar = e => {
  const el = e.target.closest?.("i[lang=it]");
  if (!el) return;
  if (e.type === "keydown") { if (e.key !== "Enter" && e.key !== " ") return; e.preventDefault(); }
  el.closest("td")?.classList.add("vista");
  synth?.cancel(); $$(".suena").forEach(x => x.classList.remove("suena")); sonar(el);
};
document.addEventListener("click", tocar);
document.addEventListener("keydown", tocar);

for (const b of $$(".todo")) b.onclick = () => {
  synth?.cancel();
  if (!voz()) return decir("");
  const frases = $$("i[lang=it]", b.closest(".dialogo"));
  const sigue = n => frases[n] && sonar(frases[n], () => sigue(n + 1));
  sigue(0);
};

// ---------- Tapar la columna italiana ----------
for (const b of $$(".tapar")) b.onclick = () => {
  const t = b.parentElement, on = t.classList.toggle("tapado");
  $$(".vista", t).forEach(x => x.classList.remove("vista"));
  b.setAttribute("aria-pressed", on);
  b.textContent = on ? L("Mostrar el italiano", "Mostra l'italià") : L("Tapar el italiano", "Tapa l'italià");
};

// ---------- Ejercicios escritos ----------
const norm = t => t.toLowerCase().replace(/[’`´]/g, "'").replace(/[.,;:!?¿¡"«»]/g, " ").replace(/'\s+/g, "'").replace(/\s+/g, " ").trim().replace(/^io /, "").normalize("NFC");
const sinAcento = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/'(?= |$)/g, "");
const sinDoble = t => t.replace(/([a-z])\1/g, "$1");
function corregir(li) {
  const i = li.querySelector("input"), fb = li.querySelector(".fb"), ops = i.dataset.a.split("|").map(s => s.trim()), v = norm(i.value);
  li.className = "";
  if (!v) { fb.textContent = ""; return 0; }
  if (ops.some(o => norm(o) === v)) { li.className = "ok"; fb.textContent = L("Bien", "Bé"); return 1; }
  li.className = "mal";
  if (ops.some(o => sinAcento(norm(o)) === sinAcento(v))) fb.textContent = L("Casi: revisa los acentos.", "Gairebé: revisa els accents.");
  else if (ops.some(o => sinDoble(sinAcento(norm(o))) === sinDoble(sinAcento(v)))) fb.textContent = L("Casi: revisa las dobles.", "Gairebé: revisa les dobles.");
  else if (ops.some(o => norm(o).replace(/'/g, " ") === v.replace(/'/g, " "))) fb.textContent = L("Casi: revisa el apóstrofo.", "Gairebé: revisa l'apòstrof.");
  else fb.textContent = L("Todavía no.", "Encara no.");
  return 0;
}
for (const f of $$(".drill")) {
  const lis = $$("li", f), nota = f.querySelector(".nota-drill"), min = Math.ceil(lis.length * .85);
  f.onsubmit = e => {
    e.preventDefault();
    const n = lis.reduce((s, li) => s + corregir(li), 0);
    nota.textContent = `${n} de ${lis.length}` + (f.id === "test" ? (n >= min ? L(". Parte escrita superada.", ". Part escrita superada.") : L(`. Necesitas ${min}.`, `. Et calen ${min}.`)) : "");
  };
  f.querySelector(".ver").onclick = () => {
    for (const li of lis) {
      const fb = li.querySelector(".fb"), i = document.createElement("i");
      i.lang = "it"; i.tabIndex = 0; i.setAttribute("role", "button"); i.textContent = li.querySelector("input").dataset.a.split("|")[0].trim();
      fb.replaceChildren(i);
    }
  };
}

// ---------- Pares mínimos ----------
for (const d of $$(".pares")) {
  const pares = d.dataset.p.split(";").map(p => p.split(" ")), [a, b] = $$(".op", d), fb = d.querySelector(".fb"), play = d.querySelector(".play");
  let par, buena, hecho = true, bien = 0, total = 0;
  const nuevo = () => { const antes = par; do par = pares[Math.floor(Math.random() * pares.length)]; while (par === antes); buena = par[Math.random() < .5 ? 0 : 1]; [a.textContent, b.textContent] = par; };
  nuevo();
  play.onclick = () => { if (hecho && total) nuevo(); synth?.cancel(); if (!decir(buena)) return; hecho = false; play.textContent = L("Repetir", "Repeteix"); fb.textContent = L("¿Cuál ha sonado?", "Quina ha sonat?"); };
  for (const o of [a, b]) o.onclick = () => {
    if (hecho) { fb.textContent = L("Pulsa primero el botón de escuchar.", "Prem primer el botó d'escoltar."); return; }
    hecho = true; total++; const ok = o.textContent === buena; bien += ok;
    fb.textContent = L(`${ok ? "Sí" : "No"}, era «${buena}». Llevas ${bien} de ${total}.`, `${ok ? "Sí" : "No"}, era «${buena}». Portes ${bien} de ${total}.`); play.textContent = L("Siguiente", "Següent");
  };
}

// ---------- Casillas, esfuerzo y ritmo ----------
for (const c of $$(".lista input")) { c.checked = leer(c.id) === "1"; c.onchange = () => guardar(c.id, c.checked ? "1" : "0"); }
const areas = L(["Fonética", "Gramática", "Vocabulario", "Escuchar, leer", "Producir"], ["Fonètica", "Gramàtica", "Vocabulari", "Escoltar, llegir", "Produir"]);
for (const e of $$(".esf")) e.innerHTML = e.dataset.v.split(",").map((v, n) => `<p>${areas[n]}<span><b style="width:${v / .35}%"></b></span><em>${v} %</em></p>`).join("");
const r = document.getElementById("horas");
if (r) {
  const plural = (n, u, p) => `${String(n).replace(".", ",")} ${n === 1 ? u : p}`;
  const dura = h => { const s = h / r.value; return s < 12 ? plural(Math.max(1, Math.round(s)), L("semana", "setmana"), L("semanas", "setmanes")) : s < 78 ? plural(Math.round(s / 4.35), "mes", L("meses", "mesos")) : plural(Math.round(s / 5.2) / 10, L("año", "any"), L("años", "anys")); };
  const pinta = () => { document.getElementById("hv").textContent = r.value; [70, 300, 950].forEach((h, n) => document.getElementById("r" + (n + 1)).textContent = dura(h)); guardar("horas", r.value); };
  r.value = leer("horas") || 7; r.oninput = pinta; pinta();
}

// ---------- Cambiar de idioma sin perder la sección ----------
for (const a of $$(".idiomas a, .cambia")) a.addEventListener("click", () => {
  const vista = $$("main h2[id]").filter(h => h.getBoundingClientRect().top < innerHeight / 2).pop();
  a.hash = vista ? vista.id : "";
});
$$(".toc [href], .menu [aria-current]").forEach(a => a.getAttribute("aria-current") && a.scrollIntoView({ block: "nearest", inline: "center" }));
}
