{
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
  if (!v) { avisar("Este dispositivo no tiene voz italiana. Añádela en sus ajustes de idioma o voz."); fin?.(); return false; }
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

for (const el of $$("i[lang=it]")) { el.tabIndex = 0; el.setAttribute("role", "button"); el.title = "Escuchar"; }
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
  b.textContent = on ? "Mostrar el italiano" : "Tapar el italiano";
};

// ---------- Ejercicios escritos ----------
const norm = t => t.toLowerCase().replace(/[’`´]/g, "'").replace(/[.,;:!?¿¡"«»]/g, " ").replace(/'\s+/g, "'").replace(/\s+/g, " ").trim().replace(/^io /, "").normalize("NFC");
const sinAcento = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/'(?= |$)/g, "");
const sinDoble = t => t.replace(/([a-z])\1/g, "$1");
function corregir(li) {
  const i = li.querySelector("input"), fb = li.querySelector(".fb"), ops = i.dataset.a.split("|").map(s => s.trim()), v = norm(i.value);
  li.className = "";
  if (!v) { fb.textContent = ""; return 0; }
  if (ops.some(o => norm(o) === v)) { li.className = "ok"; fb.textContent = "Bien"; return 1; }
  li.className = "mal";
  if (ops.some(o => sinAcento(norm(o)) === sinAcento(v))) fb.textContent = "Casi: revisa los acentos.";
  else if (ops.some(o => sinDoble(sinAcento(norm(o))) === sinDoble(sinAcento(v)))) fb.textContent = "Casi: revisa las dobles.";
  else if (ops.some(o => norm(o).replace(/'/g, " ") === v.replace(/'/g, " "))) fb.textContent = "Casi: revisa el apóstrofo.";
  else fb.textContent = "Todavía no.";
  return 0;
}
for (const f of $$(".drill")) {
  const lis = $$("li", f), nota = f.querySelector(".nota-drill");
  f.onsubmit = e => {
    e.preventDefault();
    const n = lis.reduce((s, li) => s + corregir(li), 0);
    nota.textContent = `${n} de ${lis.length}` + (f.id === "test" ? (n >= 17 ? ". Parte escrita superada." : ". Necesitas 17.") : "");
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
  play.onclick = () => { if (hecho && total) nuevo(); synth?.cancel(); if (!decir(buena)) return; hecho = false; play.textContent = "Repetir"; fb.textContent = "¿Cuál ha sonado?"; };
  for (const o of [a, b]) o.onclick = () => {
    if (hecho) { fb.textContent = "Pulsa primero el botón de escuchar."; return; }
    hecho = true; total++; const ok = o.textContent === buena; bien += ok;
    fb.textContent = `${ok ? "Sí" : "No"}, era «${buena}». Llevas ${bien} de ${total}.`; play.textContent = "Siguiente";
  };
}

// ---------- Casillas, esfuerzo y ritmo ----------
for (const c of $$(".lista input")) { c.checked = leer(c.id) === "1"; c.onchange = () => guardar(c.id, c.checked ? "1" : "0"); }
const areas = ["Fonética", "Gramática", "Vocabulario", "Escuchar, leer", "Producir"];
for (const e of $$(".esf")) e.innerHTML = e.dataset.v.split(",").map((v, n) => `<p>${areas[n]}<span><b style="width:${v / .35}%"></b></span><em>${v} %</em></p>`).join("");
const r = document.getElementById("horas");
if (r) {
  const plural = (n, u, p) => `${String(n).replace(".", ",")} ${n === 1 ? u : p}`;
  const dura = h => { const s = h / r.value; return s < 12 ? plural(Math.max(1, Math.round(s)), "semana", "semanas") : s < 78 ? plural(Math.round(s / 4.35), "mes", "meses") : plural(Math.round(s / 5.2) / 10, "año", "años"); };
  const pinta = () => { document.getElementById("hv").textContent = r.value; [70, 300, 950].forEach((h, n) => document.getElementById("r" + (n + 1)).textContent = dura(h)); guardar("horas", r.value); };
  r.value = leer("horas") || 7; r.oninput = pinta; pinta();
}
}
