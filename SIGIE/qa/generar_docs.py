"""Genera docs/02..04 y el reporte de ejecución a partir de los resultados reales (resultados.json)."""
import csv
import json
import os
import re
from collections import Counter

R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
res = json.load(open(f"{R}/resultados_qa/resultados.json", encoding="utf-8"))
hyp = json.load(open(f"{R}/resultados_qa/exploratorio/hipotesis_resultados.json", encoding="utf-8"))  # ciclo 2 (reprueba)
hyp1 = json.load(open(f"{R}/resultados_qa/ciclo1/exploratorio_ciclo1/hipotesis_resultados.json", encoding="utf-8"))  # ciclo 1
ab2 = {h["id"]: h["hallazgo"] for h in hyp}
h2 = {h["id"]: h for h in hyp}
corrida1 = json.load(open(f"{R}/resultados_qa/corrida_1_resultados.json", encoding="utf-8"))
corrida3 = json.load(open(f"{R}/resultados_qa/corrida_3_panel_primera.json", encoding="utf-8"))
fall3 = [c["id"] for c in corrida3["casos"] if c["estado"] != "PASSED"]
casos = sorted(res["casos"], key=lambda c: c["id"])
esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
clean = lambda s: "; ".join(p for p in s.split("; ") if not p.startswith("setup:"))

# ------------------------------------------------------------------ 02 casos de prueba
with open(f"{R}/docs/02_casos_prueba.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ID", "Trazabilidad", "Título", "Tipo", "Técnica", "Prioridad RBT", "Precondiciones", "Pasos", "Datos de Entrada", "Resultado Esperado"])
    for c in casos:
        w.writerow([c["id"], c["traza"], c["titulo"], c["tipo"], c["tecnica"], c["prio"], c["precond"], c["pasos"], c["datos"], c["esperado"]])
tipos = Counter(c["tipo"] for c in casos)
md = ["# Diseño de casos de prueba — SIGIE", "",
      "**Base:** `4_Historias_Usuario_Refinadas_SIGIE.md` v2.1 · **Skill aplicada:** `hu-a-criterios-casos` (EP, BVA, tablas de decisión, transición de estados, flujos E2E)",
      f"**Total:** {len(casos)} casos. Cada criterio de aceptación de las 12 historias tiene al menos un caso. Archivo importable: `02_casos_prueba.csv`.", "",
      "## Resumen", "", "| Tipo | Casos |", "|---|---|"] + [f"| {t} | {n} |" for t, n in sorted(tipos.items())]
md += ["", "## Matriz de casos de prueba", "",
       "| ID | Trazabilidad | Título | Tipo | Técnica | Prio | Precondiciones | Pasos | Datos de entrada | Resultado esperado |", "|---|---|---|---|---|---|---|---|---|---|"]
for c in casos:
    md.append("| " + " | ".join(esc(c[k]) for k in ("id", "traza", "titulo", "tipo", "tecnica", "prio", "precond", "pasos", "datos", "esperado")) + " |")
md += ["", "## Notas", "- Los datos son concretos y sintéticos (suministros `40010001` a `40040003`, cuadrillas `CU-01` a `CU-03`).",
       "- Los casos con valores límite de fecha usan el reloj de prueba (`X-Test-Now`) para que el borde sea exacto.",
       "- Cada caso define sus propias precondiciones: el sistema se reinicia a los datos de semilla antes de cada caso."]
open(f"{R}/docs/02_casos_prueba.md", "w", encoding="utf-8").write("\n".join(md) + "\n")

# ------------------------------------------------------------------ 03 estrategia RBT
cnt = lambda pre: sum(1 for c in casos if c["traza"].startswith(pre) and c["tipo"] != "UI")
rows = [  # modulo, I, P, horas, estrategia, justificacion I, justificacion P
    ("HU-005 Agrupar reportes", 4, 5, 1.0, "Exhaustiva + BVA + concurrencia", "Una interrupción no detectada o duplicada retrasa la atención de todos los clientes del alimentador y envía cuadrillas dobles.", "Lógica nueva con ventana de tiempo, umbral y carreras entre reportes simultáneos.", "HU-005/"),
    ("HU-011 Inicio de sesión y roles", 5, 4, 1.0, "Exhaustiva + seguridad + BVA", "Acceso indebido permite cerrar o cancelar interrupciones y ver auditoría.", "Autenticación propia con tokens, bloqueo y matriz de permisos nuevos.", "HU-011/"),
    ("HU-007 Estados de la interrupción", 4, 4, 0.75, "Transición de estados + concurrencia", "Un estado incorrecto engaña al cliente y a la operación.", "Máquina de estados con condiciones (cuadrilla, motivo) y cambios simultáneos.", "HU-007/"),
    ("HU-006 Asignar cuadrilla", 4, 4, 0.75, "Negativas + concurrencia", "Una cuadrilla doble-asignada deja una zona sin atender.", "Recurso compartido con asignaciones simultáneas.", "HU-006/"),
    ("HU-008 Restablecer, cerrar y medir", 4, 3, 0.5, "BVA del umbral + flujo E2E", "Una duración mal medida produce compensaciones erróneas.", "Cálculo con fechas y un umbral exacto.", "HU-008/"),
    ("HU-001 Reportar falta de luz", 4, 3, 0.5, "EP + BVA de formatos + duplicados", "Es el punto de entrada de toda la operación.", "Muchas validaciones de formato y regla de duplicado.", "HU-001/"),
    ("HU-003 Registrar interrupción", 4, 3, 0.25, "BVA de fechas + negativas", "Origen del evento que se comunica a todos los clientes.", "Reglas de hora estimada e inicio con rangos.", "HU-003/"),
    ("HU-002 Consulta pública", 5, 2, 0.5, "Seguridad (PII) + EP", "Exponer datos personales del titular es una brecha.", "Lectura simple, pocos campos.", "HU-002/"),
    ("HU-004 Programar interrupción", 3, 3, 0.25, "BVA de anticipación y duración", "Un corte mal programado tiene alternativa operativa (reprogramar).", "Reglas de fechas con cruce de programaciones.", "HU-004/"),
    ("HU-009 Notificaciones", 3, 3, 0.25, "Flujo E2E + conteos", "Falla la comunicación pero existe la consulta pública.", "Fan-out por suministro con casos sin teléfono.", "HU-009/"),
    ("HU-012 Auditoría", 4, 2, 0.25, "Positiva + seguridad", "La trazabilidad es un objetivo de negocio, pero no frena la operación.", "Registro simple, sin lógica compleja.", "HU-012/"),
    ("RNF-001 Rendimiento de la consulta", 3, 2, 0.25, "Carga de 50 consultas", "Una consulta lenta no impide restablecer el servicio.", "Consulta de lectura en memoria.", "RNF-001"),
    ("Interfaz web: portal del cliente y panel interno", 4, 3, 1.0, "E2E por rol + permisos + errores en pantalla", "Si el panel falla, el personal no puede operar el sistema y no hay forma de ver los permisos por rol.", "Código nuevo de interfaz con sesión, estados en pantalla y llamadas asíncronas.", "PANEL"),
    ("HU-010 Indicadores (+ RNF-004 errores)", 2, 2, 0.25, "Smoke", "Informativo; no afecta la operación.", "Cálculos de agregación simples.", "HU-010/"),
]
nivel = lambda r: ("Crítico (P1)" if r >= 16 else "Alto (P2)" if r >= 10 else "Medio (P3)" if r >= 5 else "Bajo (P4)")
rows.sort(key=lambda x: -(x[1] * x[2]))
tot_h = sum(r[3] for r in rows) + 2.0
assert abs(tot_h - 9.5) < 1e-9
p12 = sum(r[3] for r in rows if r[1] * r[2] >= 10)
hp = {}
for r in rows:
    hp.setdefault(nivel(r[1] * r[2])[-3:-1], 0)
    hp[nivel(r[1] * r[2])[-3:-1]] += r[3]
pc = Counter(c["prio"] for c in casos)
md = ["# Estrategia de pruebas basada en riesgos — SIGIE", "",
      "**Skill aplicada:** `estrategia-risk-based-testing` · Modelo R = I × P (1–25). Niveles: Crítico P1 (16–25), Alto P2 (10–15), Medio P3 (5–9), Bajo P4 (1–4).", "",
      "## 1. Contexto y restricciones", "",
      "- **Sistema / Release:** SIGIE v1.0 (sistema de gestión de interrupciones eléctricas de LuzAndina Distribución).",
      "- **Restricción operativa:** entrega el mismo día. Se asume una ventana de 9,5 horas de QA `[SUPUESTO]` (8 h iniciales, ampliadas a 9,5 h al incorporar el panel interno y el charter 04), que incluye 2,0 h de pruebas exploratorias. Las horas son de planificación para ejecución manual; la ejecución real fue automatizada y asistida por IA.",
      "- **Base de la probabilidad:** todo el código es nuevo (sin historial de defectos). P refleja complejidad y concurrencia; hay que recalcularla tras el primer ciclo de defectos.", "",
      "## 2. Matriz de priorización RBT", "",
      "| Orden | Módulo | I | P | R = I×P | Nivel / Prioridad | Casos | Horas | Estrategia QA | Justificación de I | Justificación de P |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for i, r in enumerate(rows, 1):
    n = cnt(r[7]) if r[7] != "RNF-001" else 1
    if r[7] == "PANEL":
        n = sum(1 for c in casos if c["tipo"] == "UI")
    if r[0].startswith("HU-010"):
        n = cnt("HU-010/") + 1
    md.append(f"| {i} | {r[0]} | {r[1]} | {r[2]} | {r[1] * r[2]} | {nivel(r[1] * r[2])} | {n} | {str(r[3]).replace('.', ',')} | {r[4]} | {r[5]} | {r[6]} |")
md += [f"| — | Pruebas exploratorias (4 charters de 30 min) | | | | P1/P2 | " + str(len(hyp)) + " hipótesis | 2,0 | SBTM | Descubrir lo que los casos formales no prevén | |",
       f"| | **Total** | | | | | {len(casos)} casos + {len(hyp)} hipótesis | **{tot_h:g}** | | | |", "",
       "Verificación aritmética: P1 = 3,5 h; P2 = 2,75 h; P3 = 1,0 h; P4 = 0,25 h; exploratorio = 2,0 h; suma = 9,5 h.", "",
       "## 3. Distribución del esfuerzo y riesgo residual", "",
       f"- **Cobertura P1 + P2:** {p12:g} h de 9,5 h = {p12 / 9.5:.1%} del esfuerzo total (objetivo 65–80 %). Si se suman las exploratorias, que apuntan a riesgos P1/P2, llega a {(p12 + 2.0) / 9.5:.1%}.",
       f"- **Casos por prioridad (ejecutados):** P1 = {pc['P1']}, P2 = {pc['P2']}, P3 = {pc['P3']}, P4 = {pc['P4']}.",
       "- **Riesgo residual asumido:** HU-010 (indicadores) solo con prueba de humo; sin pruebas de navegadores distintos de Chromium (el panel se probó en escritorio y en 375 px); sin pruebas de carga sostenida (solo 50 consultas simultáneas); notificaciones sin canal real (SMS simulado); datos solo en memoria (sin pruebas de persistencia ni respaldo).", "",
       "## 4. Criterios de salida (Go / No-Go)", "",
       "- **GO:** 0 defectos críticos o bloqueantes abiertos en P1 y 100 % de los casos P1 ejecutados y aprobados.",
       "- **NO-GO:** cualquier defecto abierto en una historia P1, o tasa de fallo mayor a 10 % en P2.", "",
       "## 5. Mensaje ejecutivo para aprobación", "",
       "> Probaremos primero y con mayor profundidad lo que más daño causa si falla: agrupación de reportes, autenticación y roles, estados de la interrupción y asignación de cuadrillas (66 % del esfuerzo va a riesgos P1 y P2, panel interno incluido). Los indicadores y los mensajes de error quedan con una prueba de humo. No se cubren pruebas de carga sostenida, navegadores adicionales ni un canal real de notificación; ese riesgo residual se acepta para esta versión. La salida a producción requiere cero defectos abiertos en las historias P1."]
md += ["", "## 6. Reevaluación tras el ciclo 1 (probabilidad con historial de defectos)", "",
       "Con los defectos hallados, la **probabilidad (P)** deja de ser una estimación y pasa a tener historial real (escala: «historial frecuente de bugs» = 4 o 5). El impacto (I) no cambia.", "",
       "| Módulo | I | P antes | P después | R antes → después | Nivel después | Hallazgos que justifican el cambio |", "|---|---|---|---|---|---|---|",
       "| HU-001 Reportar falta de luz | 4 | 3 | 4 | 12 → 16 | Crítico (P1) | FIND-01, FIND-10 |",
       "| HU-008 Restablecer, cerrar y medir | 4 | 3 | 4 | 12 → 16 | Crítico (P1) | FIND-01, FIND-03 |",
       "| Panel interno web | 4 | 3 | 4 | 12 → 16 | Crítico (P1) | FIND-11, FIND-12 |",
       "| HU-004 Programar interrupción | 3 | 3 | 4 | 9 → 12 | Alto (P2) | FIND-03 |",
       "| HU-002 Consulta pública | 5 | 2 | 3 | 10 → 15 | Alto (P2) | FIND-11 |",
       "| HU-005 Agrupar reportes | 4 | 5 | 5 | 20 → 20 | Crítico (P1) | FIND-02 (ya estaba en P=5) |",
       "| HU-011 Inicio de sesión y roles | 5 | 4 | 4 | 20 → 20 | Crítico (P1) | FIND-05, FIND-08 (corregidos; P se mantiene hasta repetir) |", "",
       "**Esfuerzo planificado del ciclo 2 (3,0 h):** regresión P1 = 1,5 h; regresión P2 = 0,5 h; regresión P3 = 0,5 h; repetición de las 18 hipótesis exploratorias = 0,5 h. Cobertura P1 + P2 = 2,0 / 3,0 = 66,7 %. La ejecución real fue automatizada y tardó segundos.", "",
       "**Regla de prioridad de los casos del ciclo 2:** el caso hereda el nivel del módulo y se ajusta por la severidad del defecto que verifica (los defectos de uso del panel, de severidad Baja, quedan en P3).", "",
       "**Criterios de salida del ciclo 2:** GO si todos los casos P1 pasan y no hay defectos de severidad Alta abiertos; los hallazgos Medios abiertos solo se aceptan con decisión escrita del Product Owner (D-28)."]
open(f"{R}/docs/03_estrategia_riesgos.md", "w", encoding="utf-8").write("\n".join(md) + "\n")

# ------------------------------------------------------------------ hallazgos
F = [  # id, hipotesis, tipo, severidad, hu, titulo, pasos, causa, recomendacion
    ("FIND-01", "HYP-01", "Bug", "Alta", "HU-001 / HU-008", "El cliente no puede volver a reportar si su reporte sigue Vinculado a una interrupción ya Restablecida",
     "1. Crear interrupción en AL-01. 2. Reportar 40010001 (queda Vinculado). 3. Asignar cuadrilla, En atención, Restablecida. 4. Reportar de nuevo 40010001.",
     "El chequeo de duplicado considera `Abierto` y `Vinculado` sin mirar el estado de la interrupción; los reportes pasan a `Resuelto` solo al Cerrar.",
     "Resolver los reportes al Restablecer, o permitir un reporte nuevo (reincidencia) cuando la interrupción vinculada ya está Restablecida."),
    ("FIND-02", "HYP-02", "Bug", "Alta", "HU-005", "Un reporte Abierto antiguo bloquea al suministro y nunca cuenta para agrupar",
     "1. Reportar 40020001 en T0. 2. Un día después reportar 40020002 y 40020003. 3. Reportar de nuevo 40020001.",
     "La ventana de 30 minutos solo se aplica al conteo, no al bloqueo por duplicado; los reportes `Abierto` no vencen.",
     "Vencer o resolver los reportes Abierto tras la ventana, o contar suministros distintos con reportes activos recientes."),
    ("FIND-03", "HYP-03", "Bug", "Alta", "HU-004 / HU-007 / HU-008", "Una programada puede ponerse En atención antes de su inicio y se mide una duración negativa",
     "1. Programar AL-01 a 72 h. 2. Asignar cuadrilla y pasar a En atención. 3. Consultar un suministro (SIN_SERVICIO). 4. Restablecer sin fecha.",
     "No se valida la transición contra `inicio`; con `restablecida_en` omitido no se valida que sea posterior al inicio (duracion_min = -4320).",
     "Exigir que `En atención` en programadas ocurra desde `inicio` y rechazar duraciones menores a 0."),
    ("FIND-04", "HYP-04", "Duda", "Media", "HU-005 / HU-002", "Reportes anónimos falsos pueden hacer que un alimentador completo figure SIN_SERVICIO",
     "1. Sin token, enviar 3 reportes de AL-02 con teléfonos inventados. 2. Consultar 40020009.",
     "D-09 crea la interrupción Probable sin verificar al reportante y la consulta pública la muestra como corte.",
     "No mostrar Probable al público o exigir verificación (OTP, límite por IP)."),
    ("FIND-05", "HYP-06", "Bug", "Media", "HU-011", "El bloqueo permite distinguir usuarios existentes de inexistentes",
     "1. 5 claves erróneas para despachador1 y 5 para fantasma. 2. Un sexto intento en cada uno.",
     "El contador de fallos solo se lleva para usuarios que existen.",
     "Aplicar el contador y el mensaje igual a usuarios inexistentes."),
    ("FIND-06", "HYP-07", "Duda", "Media", "HU-011", "Un atacante anónimo puede bloquear a un supervisor",
     "1. 5 claves erróneas para supervisor1 sin sesión. 2. Login legítimo con la clave correcta.",
     "El bloqueo es por cuenta, sin criterio de origen.", "Bloqueo por usuario más IP, retardo progresivo o CAPTCHA."),
    ("FIND-07", "HYP-10", "Bug", "Media", "HU-001", "El teléfono acepta dígitos Unicode no latinos",
     "1. POST /api/reportes con teléfono '9' seguido de 8 dígitos arábigo-índicos.", "La expresión regular usa `\\d`, que en Python incluye dígitos Unicode.", "Usar `[0-9]`."),
    ("FIND-08", "HYP-08", "Duda", "Baja", "HU-011", "Un token emitido antes del bloqueo sigue vigente",
     "1. Login. 2. 5 fallos. 3. Usar el token anterior.", "Los tokens no se revocan al bloquear la cuenta.", "Definir si el bloqueo revoca sesiones activas."),
    ("FIND-09", "HYP-11", "Bug", "Baja", "HU-002 / HU-001", "Un suministro con dígitos de ancho completo da 404 en vez de 422",
     "1. GET /api/suministros/４００１０００１/estado.", "Misma causa que FIND-07.", "Usar `[0-9]`."),
    ("FIND-10", "HYP-12", "Bug", "Baja", "RNF-004", "No hay límite de tamaño del cuerpo de la petición",
     "1. POST /api/reportes con cuerpo JSON de 5 MB.", "No se configuró un máximo de contenido.", "Limitar el cuerpo (por ejemplo, 16 KB) y responder 413."),
    ("FIND-11", "HYP-14", "Bug", "Media", "HU-011 / Panel", "El panel no avisa cuando la sesión vence: la lista se vacía en silencio",
     "1. Ingresar y registrar una interrupción. 2. Vence el token. 3. Pulsar Actualizar lista.", "La función que carga la lista no revisa el código 401 ni muestra mensaje; el panel sigue como si hubiera sesión.",
     "Ante 401, mostrar «Su sesión venció» y volver al ingreso."),
    ("FIND-12", "HYP-15", "Bug", "Media", "HU-003 / Panel", "Doble clic en Registrar crea la interrupción pero la pantalla muestra el error 409 de la segunda solicitud",
     "1. Completar el formulario válido. 2. Doble clic en Registrar.", "El botón no se deshabilita mientras la solicitud está en curso y se muestra el último resultado recibido.",
     "Deshabilitar el botón durante la llamada y mostrar un mensaje por cada acción."),
    ("FIND-13", "HYP-16", "Duda", "Baja", "HU-011 / Panel", "Al recargar la página se pierde la sesión",
     "1. Ingresar. 2. Recargar la página.", "El token solo vive en una variable de la página (decisión CA-UI-5).", "Confirmar con el PO si debe conservarse la sesión mientras no venza."),
    ("FIND-14", "HYP-17", "UX", "Baja", "HU-011 / Panel", "La tecla Enter no inicia sesión",
     "1. Escribir usuario y clave. 2. Pulsar Enter.", "Los campos no están dentro de un formulario.", "Usar un formulario para que Enter envíe el ingreso."),
    ("FIND-15", "HYP-18", "UX", "Baja", "Panel", "En celular (375 px) la tabla obliga a desplazar la pantalla horizontalmente",
     "1. Abrir el panel en 375 px. 2. Registrar una interrupción.", "La tabla de 8 columnas no tiene diseño adaptable.", "Contenedor con desplazamiento propio o tarjetas en pantallas pequeñas."),
]
conf = {h["id"]: h["hallazgo"] for h in hyp1}
for f in F:
    assert conf[f[1]] is True, f
sinh = [h for h in hyp1 if h["hallazgo"] is False]
estado_f = lambda f: "Abierto (riesgo aceptado, D-28)" if ab2[f[1]] else "Cerrado: corregido y reprobado en el ciclo 2"
abiertos = [f for f in F if ab2[f[1]]]
cerrados = [f for f in F if not ab2[f[1]]]
sev = Counter(f[3] for f in F)

# ------------------------------------------------------------------ 04 exploratorio
ch = {"01": ("Ciclo de vida de reportes e interrupciones (HU-001, 005, 007, 008, 004)", "las personas «Cliente impaciente» y «Cliente cuya luz no vuelve», reloj de prueba controlado y llamadas simultáneas", "reportes atascados, duplicados mal bloqueados y estados incoherentes"),
      "02": ("Autenticación, roles y bloqueo (HU-011, 003)", "la persona «Usuario malicioso», dos roles y envíos fuera de lo normal", "enumeración de usuarios, escalada de privilegios y bloqueos abusivos"),
      "04": ("Panel interno web: sesión, permisos y uso real (HU-003 a HU-012 vía interfaz)", "sesión vencida, doble clic, recarga, solo teclado y pantalla de celular", "pérdidas de sesión sin aviso, acciones duplicadas y problemas de uso"),
      "03": ("Validación de datos y consulta pública (HU-001, 002)", "datos Unicode, cuerpos enormes, HTML en la descripción y la persona «Operador apurado»", "validaciones permisivas, fugas y errores no uniformes")}
md = ["# Escenarios exploratorios (SBTM) — SIGIE", "",
      "**Skill aplicada:** `exploratory-testing-sbtm` · Charters con fórmula de Hendrickson, hipótesis SFDPOT y personas. Basados en los riesgos P1 y P2 de `03_estrategia_riesgos.md`.",
      "**Ejecución:** las " + str(len(hyp)) + " hipótesis se ejecutaron contra SIGIE mediante `qa/exploratorio.py`, con evidencia en `resultados_qa/exploratorio/`. El tiempo de 30 min por charter es el de planificación para ejecución manual.", "",
      "## 1. Test Charters (SBTM)", ""]
for k, (a, b, c) in ch.items():
    md.append(f"- **Charter {k} (30 min):** Explorar {a} con {b} para descubrir {c}.")
md += ["", "### Personas", "", "| Persona | Comportamiento |", "|---|---|",
       "| Cliente impaciente | Repite el reporte, consulta varias veces seguidas |", "| Cliente cuya luz no vuelve | Reporta otra vez después de que la empresa dijo que restableció |",
       "| Usuario malicioso | Cambia cuerpos, repite intentos de clave, envía reportes falsos |", "| Operador apurado | Pega datos con formato inesperado |", "| Operador en terreno | Usa el panel desde un celular y solo con teclado, con la sesión a punto de vencer |",
       "", "## 2. Hipótesis de prueba (matriz SFDPOT) y resultado", "",
       "| ID | Charter | Dimensión | Hipótesis | Experimento | Señal de fallo | Ciclo 1: resultado | Ciclo 1: ¿hallazgo? | Ciclo 2 (reprueba): resultado | Ciclo 2: ¿hallazgo? |", "|---|---|---|---|---|---|---|---|---|---|"]
for h in hyp1:
    q = h2[h["id"]]
    md.append("| " + " | ".join(esc(x) for x in (h["id"], h["charter"], h["dim"], h["hipotesis"], h["experimento"], h["senal"], h["observado"], "Sí" if h["hallazgo"] else "No", q["observado"], "Sí" if q["hallazgo"] else "No")) + " |")
md += ["", "## 3. Hojas de sesión SBTM", ""]
for k in ("01", "02", "03", "04"):
    ids = [h["id"] for h in hyp1 if h["charter"] == k]
    fs = [f for f in F if f[1] in ids]
    md += [f"### SBTM-0{k} — Charter {k}", f"- **Tester:** ejecución asistida por IA · **Fecha:** {res['inicio'][:10]} · **Entorno:** SIGIE v1.1 local (modo prueba)",
           f"- **Hipótesis ejecutadas:** {', '.join(ids)} · **Hallazgos:** {len(fs)}", "- **Distribución TBS:** no aplica (ejecución por script; el desglose Testing / Bug Investigation / Setup se registra solo en sesiones manuales).", "",
           "| ID | Tipo | Severidad | Descripción | Pasos de reproducción | Evidencia ciclo 1 | Estado tras el ciclo 2 |", "|---|---|---|---|---|---|---|"]
    for f in fs:
        md.append(f"| {f[0]} | {f[2]} | {f[3]} | {esc(f[5])} | {esc(f[6])} | `resultados_qa/ciclo1/exploratorio_ciclo1/{f[1]}_request_response.json` | {estado_f(f)} |")
    sh = [h["id"] for h in hyp1 if h["charter"] == k and h["hallazgo"] is False]
    if sh:
        md.append(f"\nSin hallazgo (el sistema resistió): {', '.join(sh)}.")
    md.append("")
md += ["### Ciclo 2 (reprueba)", "- Las 18 hipótesis se repitieron contra el sistema corregido (columna «Ciclo 2» de la tabla): " + str(len(cerrados)) + " hallazgos quedaron cerrados y " + str(len(abiertos)) + " siguen abiertos como riesgo aceptado (D-28).", "- Evidencia del ciclo 2 en `resultados_qa/exploratorio/`; evidencia del ciclo 1 en `resultados_qa/ciclo1/exploratorio_ciclo1/`.", "", "### Próximos charters sugeridos", "- Reincidencia con reloj real durante una jornada completa.", "- Persistencia y recuperación cuando exista base de datos.", "- Verificación del reportante (OTP) cuando se resuelva FIND-04."]
open(f"{R}/docs/04_escenarios_exploratorios.md", "w", encoding="utf-8").write("\n".join(md) + "\n")

# ------------------------------------------------------------------ 5 reporte de ejecución
est = Counter(c["estado"] for c in casos)
tot = len(casos)
por_prio = {p: Counter(c["estado"] for c in casos if c["prio"] == p) for p in ("P1", "P2", "P3", "P4")}
dur = sum(c["segundos"] for c in casos)
r1 = Counter(c["estado"] for c in corrida1["casos"])
md = ["# Reporte de ejecución de casos de prueba — SIGIE v1.1 (ciclo 1 y ciclo 2)", "",
      "## 1. Resumen ejecutivo", "",
      f"- **Fecha de ejecución:** {res['inicio'][:10]} (hora de Lima) · **Entorno:** SIGIE v1.1 local, datos sintéticos en memoria, modo de prueba (`SIGIE_ENV=test`).",
      "- **Herramientas:** `requests` (API), `Playwright` + Chromium (" + str(sum(1 for c in casos if c["tipo"] == "UI")) + " casos de interfaz: portal del cliente y panel interno), scripts propios en `qa/`.",
      f"- **Casos formales:** {tot} ejecutados · **PASSED:** {est['PASSED']} · **FAILED:** {est['FAILED']} · **BLOCKED:** {est['BLOCKED']} · **Éxito:** {est['PASSED'] / tot:.0%}.",
      f"- **Pruebas exploratorias (ciclo 1):** {len(hyp1)} hipótesis → {len(F)} hallazgos ({sev['Alta']} Alta, {sev['Media']} Media, {sev['Baja']} Baja); {len(sinh)} sin hallazgo.",
      f"- **Ciclo 1 (versión inicial): NO-GO.** 97 casos aprobados, pero 3 defectos de severidad Alta, uno de ellos en HU-005 (prioridad P1).",
      f"- **Ciclo 2 (versión corregida y reprueba):** se corrigieron {len(cerrados)} de los {len(F)} hallazgos, se agregaron 19 casos de regresión (TC-098 a TC-116, incluida la entrada por defecto con inicio de sesión, D-29) y se repitieron las 18 hipótesis. Los 9 casos de API fallan en la versión anterior y pasan en la corregida (`resultados_qa/ciclo2/verificacion_contra_version_anterior.md`).",
      f"- **Dictamen del ciclo 2: GO CONDICIONAL.** Los {por_prio['P1']['PASSED']} casos P1 pasan, no queda ningún defecto de severidad Alta abierto y la exploración ya no halla los 3 defectos críticos. Quedan **{len(abiertos)} hallazgos abiertos de severidad Media** ({', '.join(f[0] for f in abiertos)}: reportes anónimos falsos y bloqueo de cuentas por terceros) que se proponen como riesgo residual aceptado de la v1.0 (D-28, **decisión pendiente de ratificar por el Product Owner**).",
      "- **Condiciones del GO:** que el negocio ratifique el riesgo aceptado D-28 y que, para la versión real, se agregue verificación del reportante (OTP) y bloqueo por usuario más origen.", "",
      "### Resultados por prioridad", "", "| Prioridad | Casos | PASSED | FAILED | BLOCKED |", "|---|---|---|---|---|"]
for p in ("P1", "P2", "P3", "P4"):
    c = por_prio[p]
    md.append(f"| {p} | {sum(c.values())} | {c['PASSED']} | {c['FAILED']} | {c['BLOCKED']} |")
md += ["", f"Tiempo total de ejecución automatizada: {dur:.1f} s.", "",
       "### Observaciones sobre la ejecución", "",
       f"- **Primera corrida:** {r1['PASSED']} PASSED y {r1['FAILED']} FAILED de {len(corrida1['casos'])} (`resultados_qa/corrida_1_resultados.json`). Los 4 fallos (TC-055, TC-057, TC-060, TC-061) fueron **falsos fallos del arnés de pruebas**, no defectos del sistema: esos casos usan un reloj de prueba fijo y se autenticaban con un token emitido con la hora real, que ya figuraba vencido. Se corrigió el arnés y se repitió la corrida completa.",
       f"- **Primera corrida del panel:** {len(corrida3['casos']) - len(fall3)} PASSED y {len(fall3)} FAILED de {len(corrida3['casos'])} (`resultados_qa/corrida_3_panel_primera.json`). Los fallos ({', '.join(fall3)}) fueron **errores de datos de mis casos** (usaban el identificador `INT-000001` y el sistema genera `INT-0001`; las HU no fijan el formato), no defectos del sistema. Se corrigieron los casos y se repitió la corrida completa.",
       "- **Reloj de prueba:** la cabecera `X-Test-Now` y los ganchos `/api/_test/*` solo existen con `SIGIE_ENV=test`; permiten probar valores límite de fecha exactos y el vencimiento del token. Deben deshabilitarse fuera de pruebas.",
       "- **Alcance real:** el sistema es una versión simple construida con IA para poder ejecutar las pruebas (acordado con el instructor). La dirección raíz abre el inicio de sesión; dentro, todos los perfiles reportan cortes y consultan suministros, y cada rol ve sus opciones de gestión (D-29); además hay un portal público sin sesión en `/portal`; no hay base de datos, navegadores adicionales ni integración real de notificaciones.",
       "- **Anonimización:** en las evidencias, tokens y claves están enmascarados (`***`).", "",
       "## 2. Resultados por caso de prueba", "",
       "| ID | Título | Prio | Estado | Resultado esperado | Resultado obtenido | Evidencia |", "|---|---|---|---|---|---|---|"]
for c in sorted(casos, key=lambda x: ({"P1": 1, "P2": 2, "P3": 3, "P4": 4}[x["prio"]], x["id"])):
    md.append(f"| {c['id']} | {esc(c['titulo'])} | {c['prio']} | {c['estado']} | {esc(c['esperado'])} | {esc(clean(c['obtenido']))[:230]} | `{c['evidencia']}` |")
md += ["", "## 3. Defectos y hallazgos de las pruebas exploratorias (ciclo 1) y su estado tras la reprueba (ciclo 2)", "",
       "| ID | Severidad | Tipo | HU | Título | Hipótesis | Estado tras el ciclo 2 |", "|---|---|---|---|---|---|---|"]
for f in F:
    md.append(f"| {f[0]} | {f[3]} | {f[2]} | {f[4]} | {esc(f[5])} | {f[1]} | {estado_f(f)} |")
md.append("")
for f in F:
    h = next(x for x in hyp1 if x["id"] == f[1])
    md += [f"### {f[0]} — {f[5]}", f"- **Severidad / tipo:** {f[3]} / {f[2]} · **Historia:** {f[4]} · **Estado:** {estado_f(f)}",
           f"- **Pasos de reproducción:** {f[6]}", f"- **Resultado observado (ciclo 1):** {h['observado']}",
           f"- **Reprueba (ciclo 2):** {h2[f[1]]['observado']}",
           f"- **Causa raíz preliminar:** {f[7]}", f"- **Recomendación:** {f[8]}", f"- **Evidencia ciclo 1:** `resultados_qa/ciclo1/exploratorio_ciclo1/{f[1]}_request_response.json` · **ciclo 2:** `resultados_qa/exploratorio/{f[1]}_request_response.json`", ""]
md += ["### Hipótesis sin hallazgo en el ciclo 1 (el sistema resistió)", ""] + [f"- **{h['id']}** — {h['hipotesis']}: {h['observado']}" for h in sinh]
md += ["", "## 4. Conclusiones y recomendaciones", "",
       "1. Los casos formales validan que SIGIE cumple las historias refinadas, incluidas las reglas de límites (48 h, 12 h, 240/241 min, 24 h, 30/31 min, 16 KB).",
       "2. Los defectos más importantes no estaban en los criterios escritos sino en los **huecos entre historias** (qué pasa con un reporte tras Restablecer, con reportes viejos o con una programada que se adelanta). La auditoría inicial no los previó; la exploración sí los encontró y las respuestas del PO quedaron como decisiones D-20 a D-28.",
       "3. El ciclo de corrección y reprueba funcionó: los 9 casos de API de regresión fallan en la versión anterior y pasan en la corregida, y las 18 hipótesis se repitieron con evidencia.",
       "4. Quedan abiertos FIND-04 y FIND-06 (severidad Media) como riesgo aceptado D-28; deben revisarse antes de una versión real.",
       "5. Para la versión real: agregar a la auditoría una revisión del ciclo de vida de los datos y de las reglas de tiempo, y recalcular la estrategia de riesgos con el historial de defectos (ya hecho en la sección 6 de `03_estrategia_riesgos.md`)."]
open(f"{R}/entregables/5_Reporte_Ejecucion_Casos_SIGIE.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
open(f"{R}/resultados_qa/reporte_ejecucion_casos.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump({"abiertos": [f[0] for f in abiertos], "findings": F, "estados": est, "por_prio": {k: dict(v) for k, v in por_prio.items()}, "r1": dict(r1)}, open(f"{R}/resultados_qa/resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(dict(est), len(F), dict(sev), {p: sum(v.values()) for p, v in por_prio.items()})
