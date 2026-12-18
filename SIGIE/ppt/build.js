const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const res = JSON.parse(fs.readFileSync(`${ROOT}/resultados_qa/resultados.json`, "utf8"));
const hip = JSON.parse(fs.readFileSync(`${ROOT}/resultados_qa/exploratorio/hipotesis_resultados.json`, "utf8"));
const casos = res.casos;
const pngSize = (f) => { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; };
const resumen = JSON.parse(fs.readFileSync(`${ROOT}/resultados_qa/resumen.json`, "utf8"));
const sevDe = {}; resumen.findings.forEach((f) => (sevDe[f[0]] = f[3]));
const cnt1 = (sv) => resumen.findings.filter((f) => f[3] === sv).length;
const cnt2 = (sv) => resumen.abiertos.filter((id) => sevDe[id] === sv).length;
const total = casos.length;
const passed = casos.filter((c) => c.estado === "PASSED").length;
const porPrio = {};
casos.forEach((c) => (porPrio[c.prio] = (porPrio[c.prio] || 0) + 1));
const porTipo = {};
casos.forEach((c) => (porTipo[c.tipo] = (porTipo[c.tipo] || 0) + 1));
const hallazgos = hip.filter((h) => h.hallazgo === true).length;
const hipPor = (k) => hip.filter((h) => h.charter === k).length;
const hallPor = (k) => hip.filter((h) => h.charter === k && h.hallazgo === true).length;

const THEME = {
  name: "SIGIE",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2A41", lt1: "FFFFFF", dk2: "0B1F3A", lt2: "EEF2F7",
    accent1: "F2A900", accent2: "2A9D8F", accent3: "D64545", accent4: "3A7CA5", accent5: "6C7A89", accent6: "6FA35A",
    hlink: "3A7CA5", folHlink: "6C7A89",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "SIGIE — Proyecto final QA & Testing Engineering con IA";
pres.author = "[Nombre de la alumna]";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "PORTADA", background: { color: HEX.dk2 }, objects: [],
});
pres.defineSlideMaster({
  title: "CONTENIDO", background: { color: HEX.lt1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9, h: 0.75, fontSize: 26, bold: true, color: C.text2, margin: 0, valign: "middle", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 9.2, y: 5.25, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, fontFace: "Calibri" },
});
pres.defineSlideMaster({
  title: "CIERRE", background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9, h: 0.75, fontSize: 26, bold: true, color: C.background1, margin: 0, valign: "middle", align: "left" }, text: "" } },
  ],
});

const card = (s, x, y, w, h, name, fill) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 }, line: { color: C.background2, width: 0 }, objectName: name });
const txt = (s, t, o) => s.addText(t, Object.assign({ isTextBox: true, margin: 0, fontFace: "Calibri", color: C.text1, valign: "top" }, o));
const bullets = (arr, o = {}) =>
  arr.map((t, i) => ({ text: t, options: Object.assign({ bullet: true, breakLine: i < arr.length - 1, paraSpaceAfter: 6 }, o) }));

// ---------------------------------------------------------------- 1 Portada
pres.addSection({ title: "Portada" });
let s = pres.addSlide({ masterName: "PORTADA", sectionTitle: "Portada" });
txt(s, "PROYECTO FINAL · ESPECIALIZACIÓN EN QA & TESTING ENGINEERING CON IA", { x: 0.6, y: 0.55, w: 8.8, h: 0.35, fontSize: 12, bold: true, color: C.accent1, charSpacing: 2 });
txt(s, "SIGIE", { x: 0.6, y: 1.05, w: 6, h: 1.0, fontSize: 60, bold: true, fontFace: "Cambria", color: C.background1 });
txt(s, "Sistema de Gestión de Interrupciones Eléctricas", { x: 0.6, y: 2.05, w: 8.2, h: 0.5, fontSize: 24, color: C.background1 });
txt(s, "Caso de negocio: LuzAndina Distribución S.A. (empresa ficticia)\nPruebas basadas en riesgos, exploratorias y ejecución con evidencias", { x: 0.6, y: 2.7, w: 8.2, h: 0.8, fontSize: 16, color: C.background2 });
card(s, 0.6, 3.85, 8.8, 1.1, "datos-alumna", HEX.dk1);
txt(s, [
  { text: "Alumna: ", options: { bold: true, color: C.accent1 } }, { text: "[Nombre y apellido]", options: { color: C.background1, breakLine: true } },
  { text: "Repositorio GitHub: ", options: { bold: true, color: C.accent1 } }, { text: "[URL del repositorio del proyecto]", options: { color: C.background1, breakLine: true } },
  { text: "Fecha: ", options: { bold: true, color: C.accent1 } }, { text: "17 de diciembre de 2026", options: { color: C.background1 } },
], { x: 0.85, y: 3.98, w: 8.3, h: 0.85, fontSize: 14, valign: "middle" });
// círculos decorativos de red eléctrica
[[8.1, 0.7], [8.7, 1.1], [8.35, 1.6]].forEach(([x, y], i) => s.addShape(pres.shapes.OVAL, { x, y, w: 0.26, h: 0.26, fill: { color: i === 1 ? C.accent1 : C.accent4 }, line: { color: C.accent4, width: 0 }, objectName: `nodo-${i}` }));
s.addShape(pres.shapes.LINE, { x: 8.23, y: 0.96, w: 0.6, h: 0.27, line: { color: C.accent4, width: 1.5 }, flipV: false, objectName: "enlace-1" });

// ---------------------------------------------------------------- 2 Caso de negocio
pres.addSection({ title: "Caso de negocio y sistema" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Caso de negocio y sistema" });
s.addText("Caso de negocio: la luz se corta y nadie sabe qué pasa", { placeholder: "title" });
txt(s, "LuzAndina atiende los cortes con llamadas, redes sociales y hojas separadas.", { x: 0.5, y: 1.1, w: 9, h: 0.35, fontSize: 16, color: C.accent5 });
const dolores = [["Reportes dispersos", "Se anotan por teléfono y redes, sin agruparlos por zona."], ["Atención duplicada", "Se envían cuadrillas dos veces al mismo problema."], ["Cliente a ciegas", "Nadie le dice cuándo vuelve la luz."], ["Sin trazabilidad", "No se mide la duración ni quién cambió qué."]];
dolores.forEach((d, i) => {
  const x = 0.5 + (i % 2) * 4.6, y = 1.65 + Math.floor(i / 2) * 1.35;
  card(s, x, y, 4.4, 1.2, `dolor-${i}`);
  s.addShape(pres.shapes.OVAL, { x: x + 0.2, y: y + 0.3, w: 0.55, h: 0.55, fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 }, objectName: `dolor-num-${i}` });
  txt(s, String(i + 1), { x: x + 0.2, y: y + 0.3, w: 0.55, h: 0.55, fontSize: 18, bold: true, color: C.text2, align: "center", valign: "middle" });
  txt(s, [{ text: d[0], options: { bold: true, fontSize: 16, color: C.text2, breakLine: true } }, { text: d[1], options: { fontSize: 14 } }], { x: x + 0.95, y: y + 0.18, w: 3.3, h: 0.9, valign: "middle" });
});
txt(s, [{ text: "Objetivos: ", options: { bold: true, color: C.text2 } }, { text: "confirmar rápido las interrupciones · evitar duplicidad · informar al cliente · medir duración e impacto · dejar auditoría." }], { x: 0.5, y: 4.5, w: 8.7, h: 0.6, fontSize: 14 });

// ---------------------------------------------------------------- 3 Sistema
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Caso de negocio y sistema" });
s.addText("El sistema a testear: SIGIE", { placeholder: "title" });
const stats = [["12", "historias de usuario"], ["12", "requerimientos funcionales"], ["7", "reglas de negocio"], ["4", "actores (cliente + 3 roles)"]];
stats.forEach((st, i) => {
  const x = 0.5 + i * 2.3;
  card(s, x, 1.2, 2.1, 1.35, `stat-${i}`);
  txt(s, st[0], { x, y: 1.28, w: 2.1, h: 0.75, fontSize: 44, bold: true, fontFace: "Cambria", color: C.accent4, align: "center" });
  txt(s, st[1], { x: x + 0.1, y: 2.0, w: 1.9, h: 0.5, fontSize: 13, align: "center" });
});
txt(s, "Ciclo de vida de una interrupción", { x: 0.5, y: 2.85, w: 9, h: 0.35, fontSize: 18, bold: true, color: C.text2 });
const pasos = ["Reporte del cliente", "Agrupación por alimentador", "Interrupción Confirmada", "Cuadrilla en atención", "Restablecida", "Cerrada y medida"];
pasos.forEach((p, i) => {
  const x = 0.5 + i * 1.5;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 3.35, w: 1.3, h: 0.95, rectRadius: 0.08, fill: { color: i === 5 ? C.accent2 : i === 0 ? C.accent1 : C.text2 }, line: { color: C.text2, width: 0 }, objectName: `paso-${i}` });
  txt(s, p, { x: x + 0.06, y: 3.35, w: 1.18, h: 0.95, fontSize: 12, bold: true, color: i === 0 ? C.text2 : C.background1, align: "center", valign: "middle" });
  if (i < 5) txt(s, "›", { x: x + 1.3, y: 3.5, w: 0.2, h: 0.5, fontSize: 24, bold: true, color: C.accent5, align: "center", valign: "middle" });
});
txt(s, "Versión simple construida con IA solo para ejecutar las pruebas: API REST, portal del cliente, panel interno por rol y datos sintéticos en memoria.", { x: 0.5, y: 4.55, w: 8.7, h: 0.5, fontSize: 14, color: C.accent5 });

// ---------------------------------------------------------------- 4 Funcionalidades
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Caso de negocio y sistema" });
s.addText("Principales funcionalidades", { placeholder: "title" });
const funcs = [
  ["Reportar y consultar", "HU-001, 002", "Reporte con seguimiento y duplicados; consulta pública sin datos personales."],
  ["Interrupciones", "HU-003, 004, 005", "No programadas, programadas (48 h, máx. 12 h) y agrupación automática de reportes."],
  ["Cuadrillas y estados", "HU-006, 007", "Una cuadrilla por interrupción y estados con transiciones válidas."],
  ["Cierre y medición", "HU-008, 010", "Duración, clientes afectados, caso compensable (más de 240 min) e indicadores."],
  ["Notificaciones", "HU-009", "Un aviso por suministro al confirmar, atender, restablecer o cambiar la hora."],
  ["Seguridad y auditoría", "HU-011, 012", "Roles, bloqueo de cuenta, token de 60 min y registro inmutable."],
];
funcs.forEach((f, i) => {
  const x = 0.5 + (i % 3) * 3.05, y = 1.2 + Math.floor(i / 3) * 1.95;
  card(s, x, y, 2.9, 1.8, `func-${i}`);
  txt(s, f[1], { x: x + 0.2, y: y + 0.15, w: 2.5, h: 0.25, fontSize: 11, bold: true, color: C.accent4 });
  txt(s, f[0], { x: x + 0.2, y: y + 0.42, w: 2.5, h: 0.35, fontSize: 17, bold: true, color: C.text2 });
  txt(s, f[2], { x: x + 0.2, y: y + 0.82, w: 2.5, h: 0.9, fontSize: 12 });
});

// ---------------------------------------------------------------- 5 Proceso con IA
pres.addSection({ title: "Estrategia y diseño de pruebas" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Estrategia y diseño de pruebas" });
s.addText("Cómo se aplicó la IA: de la HU base al reporte", { placeholder: "title" });
const fases = [
  ["1", "Auditar HU", "auditar-requisitos-edge-cases · auditar-hu", "28 hallazgos · 20 edge cases · scorecard INVEST · preguntas Three Amigos"],
  ["2", "HU refinadas y casos", "hu-a-criterios-casos", `29 decisiones · ${total} casos (2 ciclos) con datos concretos`],
  ["3", "Estrategia de riesgos", "estrategia-risk-based-testing", "R = I × P · prioridades P1 a P4 · Go / No-Go"],
  ["4", "Exploratorio", "exploratory-testing-sbtm", `4 charters · ${hip.length} hipótesis SFDPOT`],
  ["5", "Ejecución", "ejecutar-casos-evidencias-ppt", "Evidencia por caso · reporte · dictamen Go / No-Go"],
];
fases.forEach((f, i) => {
  const y = 1.2 + i * 0.77;
  card(s, 0.5, y, 9, 0.67, `fase-${i}`);
  s.addShape(pres.shapes.OVAL, { x: 0.65, y: y + 0.1, w: 0.47, h: 0.47, fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 }, objectName: `fase-num-${i}` });
  txt(s, f[0], { x: 0.65, y: y + 0.1, w: 0.47, h: 0.47, fontSize: 16, bold: true, color: C.text2, align: "center", valign: "middle" });
  txt(s, f[1], { x: 1.3, y: y + 0.05, w: 2.6, h: 0.57, fontSize: 16, bold: true, color: C.text2, valign: "middle" });
  txt(s, [{ text: f[2], options: { fontSize: 11, color: C.accent4, bold: true, breakLine: true } }, { text: f[3], options: { fontSize: 13 } }], { x: 3.95, y: y + 0.04, w: 5.4, h: 0.6, valign: "middle" });
});

// ---------------------------------------------------------------- 6 Estrategia RBT
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Estrategia y diseño de pruebas" });
s.addText("Estrategia por riesgos: R = Impacto × Probabilidad", { placeholder: "title" });
const rb = [["HU-005 Agrupar reportes", 20], ["HU-011 Sesión y roles", 20], ["HU-007 Estados", 16], ["HU-006 Cuadrillas", 16], ["HU-008 Cierre y medición", 12], ["HU-001 Reportar", 12], ["HU-003 Registrar", 12], ["Panel interno web", 12], ["HU-002 Consulta pública", 10], ["HU-004 Programar", 9], ["HU-009 Notificaciones", 9], ["HU-012 Auditoría", 8], ["RNF-001 Rendimiento", 6], ["HU-010 Indicadores", 4]];
const colorDe = (r) => (r >= 16 ? HEX.accent3 : r >= 10 ? HEX.accent1 : r >= 5 ? HEX.accent4 : HEX.accent5);
s.addChart(pres.charts.BAR, [{ name: "Riesgo R", labels: rb.map((x) => x[0]), values: rb.map((x) => x[1]) }], {
  x: 0.4, y: 1.1, w: 5.6, h: 4.1, barDir: "bar", chartColors: rb.map((x) => colorDe(x[1])), showLegend: false, showValue: true, dataLabelPosition: "outEnd",
  dataLabelColor: HEX.dk1, dataLabelFontSize: 10, dataLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, catAxisLabelFontSize: 10, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, valAxisMaxVal: 25, valAxisMinVal: 0, barGapWidthPct: 40,
});
const niv = [["P1 Crítico (16–25)", "3,5 h", `${porPrio.P1} casos`, C.accent3], ["P2 Alto (10–15)", "2,75 h", `${porPrio.P2} casos`, C.accent1], ["P3 Medio (5–9)", "1,0 h", `${porPrio.P3} casos`, C.accent4], ["P4 Bajo (1–4)", "0,25 h", `${porPrio.P4} casos`, C.accent5]];
niv.forEach((n, i) => {
  const y = 1.15 + i * 0.78;
  card(s, 6.2, y, 3.3, 0.68, `nivel-${i}`);
  s.addShape(pres.shapes.OVAL, { x: 6.35, y: y + 0.2, w: 0.28, h: 0.28, fill: { color: n[3] }, line: { color: n[3], width: 0 }, objectName: `nivel-punto-${i}` });
  txt(s, [{ text: n[0], options: { bold: true, fontSize: 13, color: C.text2, breakLine: true } }, { text: `${n[1]} · ${n[2]}`, options: { fontSize: 12 } }], { x: 6.8, y: y + 0.06, w: 2.6, h: 0.56, valign: "middle" });
});
txt(s, "Ventana de 9,5 h: 66 % a P1 y P2.\nTras el ciclo 1: HU-001, HU-008 y panel suben a P1.", { x: 6.2, y: 4.35, w: 3.3, h: 0.8, fontSize: 12, color: C.accent5 });

// ---------------------------------------------------------------- 7 Exploratorios
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Estrategia y diseño de pruebas" });
s.addText("Escenarios exploratorios: lo que los casos no prevén", { placeholder: "title" });
const chs = [
  ["Charter 01", "Reportes e interrupciones", "Personas «cliente impaciente» y «cliente cuya luz no vuelve», con reloj controlado y llamadas simultáneas.", "01"],
  ["Charter 02", "Sesión, roles y bloqueo", "Persona «usuario malicioso»: claves repetidas, cuerpos manipulados y escalada de rol.", "02"],
  ["Charter 03", "Datos y consulta pública", "Dígitos Unicode, cuerpos de 5 MB y HTML en la descripción (persona «operador apurado»).", "03"],
  ["Charter 04", "Panel interno web", "Sesión vencida, doble clic, recarga, solo teclado y celular (persona «operador en terreno»).", "04"],
];
chs.forEach((c, i) => {
  const x = 0.5 + i * 2.28;
  card(s, x, 1.2, 2.16, 3.05, `charter-${i}`);
  txt(s, c[0] + " · 30 min", { x: x + 0.15, y: 1.35, w: 1.9, h: 0.3, fontSize: 11, bold: true, color: C.accent4 });
  txt(s, c[1], { x: x + 0.15, y: 1.68, w: 1.9, h: 0.65, fontSize: 16, bold: true, color: C.text2 });
  txt(s, c[2], { x: x + 0.15, y: 2.4, w: 1.9, h: 1.3, fontSize: 12 });
  txt(s, `${hipPor(c[3])} hipótesis · ${hallPor(c[3])} hallazgos`, { x: x + 0.15, y: 3.8, w: 1.9, h: 0.35, fontSize: 12, bold: true, color: C.accent3 });
});
txt(s, [{ text: `${hip.length} hipótesis SFDPOT ejecutadas → ${hallazgos} hallazgos. `, options: { bold: true, color: C.text2 } }, { text: "Resistieron: concurrencia de interrupciones, escalada de rol por cuerpo y HTML en la interfaz." }], { x: 0.5, y: 4.5, w: 8.8, h: 0.6, fontSize: 14 });

// ---------------------------------------------------------------- 8 Resumen casos
pres.addSection({ title: "Resultados" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Resultados" });
s.addText(`Resumen de los ${total} casos de prueba`, { placeholder: "title" });
const prios = ["P1", "P2", "P3", "P4"];
s.addChart(pres.charts.BAR, [{ name: "Casos", labels: prios.map((p) => p + " " + { P1: "Crítico", P2: "Alto", P3: "Medio", P4: "Bajo" }[p]), values: prios.map((p) => porPrio[p] || 0) }], {
  x: 0.4, y: 1.15, w: 4.6, h: 3.4, barDir: "col", chartColors: [HEX.accent3, HEX.accent1, HEX.accent4, HEX.accent5], showTitle: true, title: "Casos por prioridad", titleColor: HEX.dk1, titleFontSize: 14, titleFontFace: "+mn-lt",
  showLegend: false, showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.dk1, dataLabelFontSize: 11, dataLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, catAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt",
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, barGapWidthPct: 50,
});
const tl = Object.entries(porTipo).sort((a, b) => b[1] - a[1]);
s.addChart(pres.charts.BAR, [{ name: "Casos", labels: tl.map((x) => x[0]), values: tl.map((x) => x[1]) }], {
  x: 5.1, y: 1.15, w: 4.5, h: 3.4, barDir: "bar", chartColors: [HEX.accent4], showTitle: true, title: "Casos por tipo", titleColor: HEX.dk1, titleFontSize: 14, titleFontFace: "+mn-lt",
  showLegend: false, showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.dk1, dataLabelFontSize: 11, dataLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, catAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, barGapWidthPct: 40,
});
txt(s, "Técnicas: partición de equivalencia, valores límite, tablas de decisión, transición de estados, concurrencia y flujos E2E. Cada criterio de aceptación tiene al menos un caso.", { x: 0.5, y: 4.65, w: 9, h: 0.5, fontSize: 13, color: C.accent5 });

// ---------------------------------------------------------------- 9 Ejecutivo
pres.addSection({ title: "Parte 1 · Enfoque ejecutivo" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Parte 1 · Enfoque ejecutivo" });
s.addText("Parte 1 · Resultados a nivel ejecutivo", { placeholder: "title" });
const kp = [[`${passed}/${total}`, "casos formales aprobados", C.accent2], [`${resumen.abiertos.length}/${resumen.findings.length}`, "hallazgos abiertos (riesgo aceptado)", C.accent1], [String(cnt2("Alta")), "de severidad Alta abiertos", C.accent2]];
kp.forEach((k, i) => {
  const x = 0.5 + i * 2.1;
  card(s, x, 1.15, 1.95, 1.35, `kpi-${i}`);
  txt(s, k[0], { x, y: 1.22, w: 1.95, h: 0.75, fontSize: 28, bold: true, fontFace: "Cambria", color: k[2], align: "center" });
  txt(s, k[1], { x: x + 0.1, y: 1.95, w: 1.75, h: 0.5, fontSize: 12, align: "center" });
});
card(s, 6.85, 1.15, 2.65, 1.35, "dictamen", HEX.dk2);
txt(s, "DICTAMEN", { x: 6.85, y: 1.22, w: 2.65, h: 0.3, fontSize: 12, bold: true, color: C.accent1, align: "center" });
txt(s, "GO condicional", { x: 6.85, y: 1.5, w: 2.65, h: 0.65, fontSize: 24, bold: true, fontFace: "Cambria", color: C.background1, align: "center", valign: "middle" });
txt(s, "ciclo 1 fue NO-GO", { x: 6.85, y: 2.15, w: 2.65, h: 0.3, fontSize: 12, color: C.background2, align: "center" });
const sem = [
  [C.accent2, "Seguridad, roles y panel (HU-011)", "Verde: bloqueo también a usuarios inexistentes, sesiones revocadas y panel con aviso de sesión vencida."],
  [C.accent2, "Estados, cuadrillas y cierre (HU-006/007/008)", "Verde: el ciclo completo se cumple y mide bien."],
  [C.accent2, "Reportes del cliente (HU-001/005)", "Verde tras corregir: reincidencia tras restablecer y reportes que vencen a los 30 min."],
  [C.accent2, "Cortes programados (HU-004/008)", "Verde tras corregir: no se activan antes de su hora ni miden duración negativa."],
  [C.accent1, "Riesgo aceptado (D-28)", "Amarillo: reportes anónimos falsos y bloqueo de cuenta por terceros; falta ratificación del PO."],
];
sem.forEach((r, i) => {
  const y = 2.7 + i * 0.5;
  card(s, 0.5, y, 9, 0.44, `semaforo-${i}`);
  s.addShape(pres.shapes.OVAL, { x: 0.65, y: y + 0.09, w: 0.26, h: 0.26, fill: { color: r[0] }, line: { color: r[0], width: 0 }, objectName: `semaforo-luz-${i}` });
  txt(s, [{ text: r[1] + "  ", options: { bold: true, color: C.text2 } }, { text: r[2] }], { x: 1.1, y: y + 0.02, w: 8.3, h: 0.4, fontSize: 12, valign: "middle" });
});

// ---------------------------------------------------------------- 9b ciclo 1 -> ciclo 2
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Parte 1 · Enfoque ejecutivo" });
s.addText("Del NO-GO al GO condicional: ciclo 1 y ciclo 2", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Ciclo 1 (hallazgos)", labels: ["Alta", "Media", "Baja"], values: [cnt1("Alta"), cnt1("Media"), cnt1("Baja")] },
  { name: "Ciclo 2 (abiertos)", labels: ["Alta", "Media", "Baja"], values: [cnt2("Alta"), cnt2("Media"), cnt2("Baja")] },
], { x: 0.4, y: 1.1, w: 5.2, h: 3.7, barDir: "col", chartColors: [HEX.accent3, HEX.accent2], showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
  showTitle: true, title: "Hallazgos por severidad", titleColor: HEX.dk1, titleFontSize: 14, titleFontFace: "+mn-lt", showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.dk1, dataLabelFontSize: 11, dataLabelFontFace: "+mn-lt",
  catAxisLabelColor: HEX.dk1, catAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt", valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, barGapWidthPct: 60 });
[["Ciclo 1", "97 casos aprobados, 15 hallazgos (3 Alta). Dictamen NO-GO.", C.accent3], ["Corrección", "13 hallazgos corregidos, decisiones D-20 a D-29 y nueva entrada con inicio de sesión.", C.accent4], ["Ciclo 2", `${total} casos aprobados (+19 de regresión). Dictamen GO condicional.`, C.accent2]].forEach((r, i) => {
  const y = 1.2 + i * 1.2;
  card(s, 5.9, y, 3.6, 1.05, `ciclo-${i}`);
  s.addShape(pres.shapes.OVAL, { x: 6.05, y: y + 0.33, w: 0.38, h: 0.38, fill: { color: r[2] }, line: { color: r[2], width: 0 }, objectName: `ciclo-punto-${i}` });
  txt(s, [{ text: r[0], options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } }, { text: r[1], options: { fontSize: 12 } }], { x: 6.6, y: y + 0.08, w: 2.8, h: 0.9, valign: "middle" });
});
txt(s, "Los 9 casos de API de regresión fallan en la versión anterior y pasan en la corregida.", { x: 0.5, y: 4.85, w: 8.8, h: 0.3, fontSize: 12, color: C.accent5 });

// ---------------------------------------------------------------- 10 Técnico casos
pres.addSection({ title: "Parte 2 · Explicación técnica" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Parte 2 · Explicación técnica" });
s.addText("Parte 2 · Técnico: casos representativos", { placeholder: "title" });
const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, fontSize: 11, fontFace: "Calibri" } });
const cell = (t, o = {}) => ({ text: t, options: Object.assign({ fontSize: 11, color: HEX.dk1, fontFace: "Calibri", valign: "middle" }, o) });
const rows = [
  [hdr("Caso"), hdr("Qué valida"), hdr("Entrada → resultado obtenido"), hdr("Estado"), hdr("Evidencia")],
  [cell("TC-014 (P1)"), cell("Concurrencia en agrupación"), cell("5 reportes simultáneos en AL-02 → 5×HTTP 201 y 1 sola interrupción activa"), cell("PASSED", { bold: true, color: HEX.accent2 }), cell("evidencias/TC-014/")],
  [cell("TC-099 (P1)"), cell("FIND-02: vencimiento del reporte"), cell("Reporte de T0 y 24 h después 3 suministros → re-reporte HTTP 201 y 1 interrupción Probable (antes 200 duplicado)"), cell("PASSED", { bold: true, color: HEX.accent2 }), cell("evidencias/TC-099/")],
  [cell("TC-101 (P1)"), cell("FIND-03: inicio de programada"), cell("En atención a inicio − 1 min → HTTP 409 AUN_NO_INICIA; en el inicio → 200; duración 240 min"), cell("PASSED", { bold: true, color: HEX.accent2 }), cell("evidencias/TC-101/")],
  [cell("TC-103 (P1)"), cell("FIND-08: revocar sesiones"), cell("Token emitido, 5 fallos de login → el token anterior responde HTTP 401 (antes 200)"), cell("PASSED", { bold: true, color: HEX.accent2 }), cell("evidencias/TC-103/")],
  [cell("TC-097 (P1)"), cell("Permisos en el panel"), cell("Operador fuerza la sección Registrar → servidor responde 403 SIN_PERMISO; no se crea nada"), cell("PASSED", { bold: true, color: HEX.accent2 }), cell("evidencias/TC-097/")],
];
s.addTable(rows, { x: 0.5, y: 1.2, w: 9, colW: [1.1, 1.9, 3.9, 0.8, 1.3], rowH: [0.34, 0.62, 0.62, 0.62, 0.62, 0.62], border: { type: "solid", color: HEX.lt2, pt: 1 }, fill: { color: HEX.lt1 }, margin: [0.04, 0.08, 0.04, 0.08], objectName: "tabla-casos" });
txt(s, "Los casos TC-099, 101 y 103 fallan en la versión anterior. Corridas intermedias con fallos falsos (79/83 y 93/97) fueron errores de mis casos, no del sistema; se corrigieron y se repitió todo.", { x: 0.5, y: 4.7, w: 9, h: 0.5, fontSize: 12, color: C.accent5 });

// ---------------------------------------------------------------- 11 Técnico hallazgos
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Parte 2 · Explicación técnica" });
s.addText("Parte 2 · Técnico: defectos Alta, corrección y reprueba", { placeholder: "title" });
const fd = [
  ["FIND-01 · HU-001/008", "Re-reporte bloqueado tras Restablecida", "Reportar 40010001 → asignar, atender, restablecer → reportar otra vez", "HTTP 200 duplicado=true con el seguimiento viejo (R-000001)", "Reportes se resolvían solo al cerrar. Corrección D-20; reprueba TC-098 PASSED."],
  ["FIND-02 · HU-005", "Reportes Abierto que nunca vencen", "Reporte en T0; 24 h después, 2 suministros más y el primero repite", "duplicado=true y 0 interrupciones con 3 suministros reportando", "Ventana de 30 min no aplicaba al duplicado. Corrección D-23; reprueba TC-099/100 PASSED."],
  ["FIND-03 · HU-004/008", "Programada activada antes de su inicio", "Programar a 72 h → asignar → En atención → Restablecer", "SIN_SERVICIO visible 72 h antes; duracion_min = −4320", "Sin validar el inicio ni duración ≥ 0. Corrección D-24; reprueba TC-101 PASSED."],
];
fd.forEach((f, i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.2, 2.9, 3.85, `hallazgo-${i}`);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.2, y: 1.35, w: 0.7, h: 0.27, rectRadius: 0.05, fill: { color: C.accent3 }, line: { color: C.accent3, width: 0 }, objectName: `sev-${i}` });
  txt(s, "ALTA", { x: x + 0.2, y: 1.35, w: 0.7, h: 0.27, fontSize: 11, bold: true, color: C.background1, align: "center", valign: "middle" });
  txt(s, f[0], { x: x + 1.0, y: 1.35, w: 1.8, h: 0.27, fontSize: 11, bold: true, color: C.accent4, valign: "middle" });
  txt(s, f[1], { x: x + 0.2, y: 1.72, w: 2.5, h: 0.6, fontSize: 15, bold: true, color: C.text2 });
  txt(s, [{ text: "Pasos: ", options: { bold: true } }, { text: f[2], options: { breakLine: true } }, { text: "Obtenido: ", options: { bold: true, color: C.accent3 } }, { text: f[3], options: { breakLine: true } }, { text: "Causa: ", options: { bold: true } }, { text: f[4] }], { x: x + 0.2, y: 2.4, w: 2.5, h: 2.55, fontSize: 11, paraSpaceAfter: 5 });
});

// ---------------------------------------------------------------- 12 Evidencia UI
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Parte 2 · Explicación técnica" });
s.addText("Parte 2 · Evidencia: portal del cliente", { placeholder: "title" });
const sh = (id) => `${ROOT}/resultados_qa/evidencias/${id}/captura_pantalla.png`;
const dims = 900 / 760;
[["TC-081", "Consulta de 40010001: CON_SERVICIO"], ["TC-082", "Reporte enviado: seguimiento R-nnnnnn"]].forEach((t, i) => {
  const h = 3.2, w = h * dims, x = 0.5 + i * 4.6;
  s.addImage({ path: sh(t[0]), x, y: 1.15, w, h, altText: `Captura de pantalla de ${t[0]}: ${t[1]}` });
  txt(s, `${t[0]} · ${t[1]}`, { x, y: 4.45, w: 4.3, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
});
txt(s, "Cada caso guarda su solicitud y respuesta (con tokens enmascarados) en resultados_qa/evidencias/TC-XXX/.", { x: 0.5, y: 4.8, w: 8.8, h: 0.35, fontSize: 12, color: C.accent5 });

// ---------------------------------------------------------------- 12b Evidencia panel
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Parte 2 · Explicación técnica" });
s.addText("Parte 2 · Evidencia: panel interno por rol", { placeholder: "title" });
[["TC-092", "Ciclo completo hasta Cerrada con CU-01", 5.4], ["TC-087", "Operador: solo ve la lista", 3.4]].forEach((t, i) => {
  const f = path.join(__dirname, `crop_${t[0]}.png`); const dm = pngSize(f);
  let w = t[2], h = w * dm.h / dm.w; if (h > 3.15) { h = 3.15; w = h * dm.w / dm.h; }
  const x = i === 0 ? 0.5 : 6.1;
  s.addImage({ path: f, x, y: 1.15, w, h, altText: `Captura de pantalla de ${t[0]}: ${t[1]}` });
  txt(s, `${t[0]} · ${t[1]}`, { x, y: 4.45, w: 5.4, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
});
txt(s, `Panel interno: ${casos.filter((c) => c.tipo === "UI" && c.id >= "TC-084").length} casos de interfaz con Playwright; hallazgos de uso FIND-11 a FIND-15 (sesión vencida sin aviso, doble clic, recarga, teclado y celular).`, { x: 0.5, y: 4.8, w: 8.8, h: 0.4, fontSize: 12, color: C.accent5 });

// ---------------------------------------------------------------- 13 Conclusiones
pres.addSection({ title: "Cierre" });
s = pres.addSlide({ masterName: "CIERRE", sectionTitle: "Cierre" });
s.addText("Conclusiones y recomendaciones", { placeholder: "title" });
card(s, 0.5, 1.2, 4.4, 3.85, "conclusiones", HEX.dk1);
txt(s, "Conclusiones", { x: 0.75, y: 1.35, w: 4, h: 0.35, fontSize: 18, bold: true, color: C.accent1 });
txt(s, bullets([
  `${passed} de ${total} casos formales aprobados (API y ambas interfaces): el sistema cumple las HU refinadas.`,
  "Los defectos graves estaban entre historias, no en los criterios: el ciclo de un reporte tras restablecer y las programadas.",
  "La exploración confirmó las preguntas que la auditoría dejó abiertas.",
  "Ciclo 1: NO-GO (defecto Alta en HU-005). Ciclo 2: GO condicional, sin defectos Alta abiertos.",
  "Corrección y reprueba: 13 de 15 hallazgos cerrados; los 9 casos de API fallan antes y pasan después.",
], { color: C.background1 }), { x: 0.75, y: 1.8, w: 4, h: 3.1, fontSize: 13 });
card(s, 5.1, 1.2, 4.4, 3.85, "recomendaciones", HEX.dk1);
txt(s, "Recomendaciones", { x: 5.35, y: 1.35, w: 4, h: 0.35, fontSize: 18, bold: true, color: C.accent1 });
txt(s, bullets([
  "Ratificar con el PO el riesgo aceptado D-28 (FIND-04 y FIND-06).",
  "Para la versión real: verificación del reportante (OTP) y bloqueo por usuario más origen.",
  "Revisar en la auditoría el ciclo de vida de los datos y las reglas de tiempo.",
  "Mantener la estrategia de riesgos con el historial de defectos (sección 6 de la estrategia).",
], { color: C.background1 }), { x: 5.35, y: 1.8, w: 4, h: 3.1, fontSize: 13 });

(async () => {
  const out = path.join(ROOT, "entregables", "1_Presentacion_SIGIE.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  fs.copyFileSync(out, path.join(ROOT, "resultados_qa", "presentacion_ejecutiva_qa.pptx"));
  console.log("OK", out);
})();
