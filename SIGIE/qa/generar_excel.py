"""Consolida las evidencias de los casos y de las pruebas exploratorias en dos libros de Excel (una hoja por caso / hipótesis)."""
import json
import math
import os
import shutil
from PIL import Image as PILImage
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RQ = os.path.join(RAIZ, "resultados_qa")
TMP = "/tmp/xl_imgs"
os.makedirs(TMP, exist_ok=True)

FUENTE = "Arial"
AZUL, GRIS, BLANCO = "0B3D91", "EEF2F7", "FFFFFF"
COLOR_ESTADO = {"PASSED": "D5F0E3", "FAILED": "F8D7DA", "BLOCKED": "FFF3CD"}
borde = Border(*(Side(style="thin", color="CBD5E1"),) * 4)
ANCHOS = {"A": 24, "B": 42, "C": 10, "D": 72, "E": 10}


def f(bold=False, color="12263F", size=10):
    return Font(name=FUENTE, bold=bold, color=color, size=size)


def lineas(texto, ancho):
    return sum(max(1, math.ceil(len(l) / max(ancho, 1))) for l in str(texto).split("\n"))


def preparar(ws):
    for k, v in ANCHOS.items():
        ws.column_dimensions[k].width = v
    ws.sheet_view.showGridLines = False


def titulo(ws, fila, texto):
    ws.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=5)
    c = ws.cell(fila, 1, texto)
    c.font = Font(name=FUENTE, bold=True, color=BLANCO, size=12)
    c.fill = PatternFill("solid", fgColor=AZUL)
    c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[fila].height = 22 if len(texto) < 95 else 36
    return fila + 1


def seccion(ws, fila, texto):
    ws.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=5)
    c = ws.cell(fila, 1, texto)
    c.font = f(True, AZUL, 10)
    c.fill = PatternFill("solid", fgColor=GRIS)
    return fila + 1


def campo(ws, fila, etiqueta, valor, fondo=None):
    a = ws.cell(fila, 1, etiqueta)
    a.font, a.alignment, a.border = f(True), Alignment(vertical="top", wrap_text=True), borde
    ws.merge_cells(start_row=fila, start_column=2, end_row=fila, end_column=5)
    b = ws.cell(fila, 2, str(valor))
    b.font, b.alignment, b.border = f(), Alignment(vertical="top", wrap_text=True), borde
    for col in range(3, 6):
        ws.cell(fila, col).border = borde
    if fondo:
        b.fill = PatternFill("solid", fgColor=fondo)
        b.font = f(True)
    ws.row_dimensions[fila].height = min(409, max(15, 13 * lineas(valor, 150)))
    return fila + 1


def tabla_llamadas(ws, fila, llamadas):
    fila = seccion(ws, fila, f"Llamadas al sistema ({len(llamadas)}) · tokens y claves enmascarados")
    for i, h in enumerate(("Solicitud", "Usuario y cuerpo enviado", "HTTP", "Respuesta", "ms"), 1):
        c = ws.cell(fila, i, h)
        c.font, c.fill, c.border = Font(name=FUENTE, bold=True, color=BLANCO, size=10), PatternFill("solid", fgColor="475569"), borde
    fila += 1
    for ll in llamadas:
        cuerpo = f"usuario: {ll.get('usuario')}\n" + json.dumps(ll.get("cuerpo"), ensure_ascii=False, indent=1)
        if ll.get("reloj_de_prueba"):
            cuerpo += f"\nreloj de prueba: {ll['reloj_de_prueba']}"
        resp = json.dumps(ll.get("respuesta"), ensure_ascii=False, indent=1)
        vals = (ll.get("solicitud"), cuerpo[:3000], ll.get("http"), resp[:3000], ll.get("ms"))
        for i, v in enumerate(vals, 1):
            c = ws.cell(fila, i, v)
            c.font, c.border = Font(name="Consolas" if i in (2, 4) else FUENTE, size=9, color="12263F"), borde
            c.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if i in (3, 5) else None)
        ws.row_dimensions[fila].height = min(409, max(15, 12.5 * max(lineas(vals[0], 22), lineas(vals[1], 40), lineas(vals[3], 70))))
        fila += 1
    return fila


def bloque_texto(ws, fila, texto, mono=True):
    ws.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=5)
    c = ws.cell(fila, 1, texto[:6000])
    c.font = Font(name="Consolas" if mono else FUENTE, size=9, color="12263F")
    c.alignment, c.border = Alignment(vertical="top", wrap_text=True), borde
    ws.row_dimensions[fila].height = min(409, max(15, 12.5 * lineas(texto[:6000], 165)))
    return fila + 1


def imagen(ws, fila, ruta, etiqueta):
    """Inserta una captura reducida; devuelve la siguiente fila libre."""
    fila = seccion(ws, fila, etiqueta)
    im = PILImage.open(ruta).convert("RGB")
    esc = min(1.0, 780 / im.width, 640 / im.height)
    im = im.resize((int(im.width * esc), int(im.height * esc)))
    tmp = os.path.join(TMP, f"{abs(hash(ruta))}.png")
    im.save(tmp)
    xi = XLImage(tmp)
    ws.add_image(xi, f"A{fila}")
    return fila + math.ceil(im.height / 20) + 2


def leer_json(ruta):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return []


def leer(ruta):
    try:
        return open(ruta, encoding="utf-8").read()
    except Exception:
        return ""


def indice(wb, titulo_txt, subtitulo, filas, cols, anchos):
    ws = wb.active
    ws.title = "Índice"
    ws.sheet_view.showGridLines = False
    ws["A1"] = titulo_txt
    ws["A1"].font = Font(name=FUENTE, bold=True, size=14, color=AZUL)
    ws["A2"] = subtitulo
    ws["A2"].font = f(size=10)
    return ws


def libro_casos():
    datos = json.load(open(os.path.join(RQ, "resultados.json"), encoding="utf-8"))
    casos = datos["casos"]
    wb = Workbook()
    ws = indice(wb, "SIGIE · Evidencias de la ejecución de casos de prueba",
                f"Ciclo 2 · {datos.get('inicio', '')[:10]} · una hoja por caso (TC-XXX). Haga clic en el ID para ir a su hoja.", None, None, None)
    n = len(casos)
    ws["A4"], ws["B4"] = "Casos ejecutados", f"=COUNTA(A9:A{8 + n})"
    ws["A5"], ws["B5"] = "PASSED", f'=COUNTIF(D9:D{8 + n},"PASSED")'
    ws["A6"], ws["B6"] = "FAILED / BLOCKED", f'=COUNTIF(D9:D{8 + n},"FAILED")+COUNTIF(D9:D{8 + n},"BLOCKED")'
    for r in (4, 5, 6):
        ws.cell(r, 1).font, ws.cell(r, 2).font = f(True), f(True)
    heads = ("ID", "Título", "Prioridad", "Estado", "Trazabilidad", "Técnica", "Tiempo (s)")
    for i, h in enumerate(heads, 1):
        c = ws.cell(8, i, h)
        c.font, c.fill, c.border = Font(name=FUENTE, bold=True, color=BLANCO, size=10), PatternFill("solid", fgColor=AZUL), borde
    for k, w in zip("ABCDEFG", (24, 78, 10, 11, 26, 18, 11)):
        ws.column_dimensions[k].width = w
    ws.freeze_panes = "A9"
    for r, c in enumerate(casos, 9):
        vals = (c["id"], c["titulo"], c["prio"], c["estado"], c["traza"], c["tecnica"], float(c["segundos"]))
        for i, v in enumerate(vals, 1):
            x = ws.cell(r, i, v)
            x.font, x.border = f(), borde
            x.alignment = Alignment(vertical="top", wrap_text=(i == 2))
        ws.cell(r, 1).hyperlink = f"#'{c['id']}'!A1"
        ws.cell(r, 1).font = Font(name=FUENTE, color="0563C1", underline="single", size=10)
        ws.cell(r, 4).fill = PatternFill("solid", fgColor=COLOR_ESTADO.get(c["estado"], BLANCO))
    for c in casos:
        h = wb.create_sheet(c["id"])
        preparar(h)
        r = titulo(h, 1, f"{c['id']} · {c['titulo']}")
        h.cell(r, 1, "← Volver al índice").hyperlink = "#'Índice'!A1"
        h.cell(r, 1).font = Font(name=FUENTE, color="0563C1", underline="single", size=9)
        r += 1
        r = campo(h, r, "Estado", c["estado"], COLOR_ESTADO.get(c["estado"]))
        for et, k in (("Trazabilidad", "traza"), ("Prioridad RBT", "prio"), ("Tipo", "tipo"), ("Técnica", "tecnica"),
                      ("Precondiciones", "precond"), ("Pasos", "pasos"), ("Datos de entrada", "datos"),
                      ("Resultado esperado", "esperado"), ("Resultado obtenido", "obtenido")):
            r = campo(h, r, et, c[k])
        r = campo(h, r, "Duración", f"{c['segundos']} s")
        r = campo(h, r, "Carpeta de evidencia", c["evidencia"])
        d = os.path.join(RQ, "evidencias", c["id"])
        llam = leer_json(os.path.join(d, "request_response.json"))
        if llam:
            r = tabla_llamadas(h, r, llam)
        r += 1
        r = seccion(h, r, "Consola del caso (verificaciones)")
        r = bloque_texto(h, r, leer(os.path.join(d, "consola_logs.txt")))
        shot = os.path.join(d, "captura_pantalla.png")
        if os.path.exists(shot):
            r += 1
            r = imagen(h, r, shot, "Captura de pantalla de la interfaz")
    return wb, n


def libro_exploratorio():
    h2 = json.load(open(os.path.join(RQ, "exploratorio", "hipotesis_resultados.json"), encoding="utf-8"))
    h1 = {h["id"]: h for h in json.load(open(os.path.join(RQ, "ciclo1", "exploratorio_ciclo1", "hipotesis_resultados.json"), encoding="utf-8"))}
    res = json.load(open(os.path.join(RQ, "resumen.json"), encoding="utf-8"))
    finds = {x[1]: x for x in res["findings"]}
    abiertos = set(res["abiertos"])
    wb = Workbook()
    ws = indice(wb, "SIGIE · Pruebas exploratorias (SBTM)",
                "Charters 01 a 04 · 18 hipótesis · ciclo 1 (versión inicial) y ciclo 2 (reprueba tras las correcciones). Una hoja por hipótesis.", None, None, None)
    n = len(h2)
    ws["A4"], ws["B4"] = "Hipótesis", f"=COUNTA(A9:A{8 + n})"
    ws["A5"], ws["B5"] = "Con hallazgo en ciclo 1", f'=COUNTIF(D9:D{8 + n},"Sí")'
    ws["A6"], ws["B6"] = "Hallazgos abiertos en ciclo 2", f'=COUNTIF(E9:E{8 + n},"Abierto*")'
    for r in (4, 5, 6):
        ws.cell(r, 1).font, ws.cell(r, 2).font = f(True), f(True)
    heads = ("ID", "Dimensión SFDPOT", "Charter", "Hallazgo ciclo 1", "Estado en ciclo 2", "Hallazgo", "Severidad")
    for i, h in enumerate(heads, 1):
        c = ws.cell(8, i, h)
        c.font, c.fill, c.border = Font(name=FUENTE, bold=True, color=BLANCO, size=10), PatternFill("solid", fgColor=AZUL), borde
    for k, w in zip("ABCDEFG", (28, 24, 9, 16, 34, 12, 11)):
        ws.column_dimensions[k].width = w
    ws.freeze_panes = "A9"

    def estado2(h):
        fd = finds.get(h["id"])
        if not fd:
            return "Sin hallazgo"
        return "Abierto (riesgo aceptado D-28)" if fd[0] in abiertos else "Cerrado: corregido y reprobado"

    for r, h in enumerate(h2, 9):
        fd = finds.get(h["id"])
        vals = (h["id"], h["dim"], h["charter"], "Sí" if h1[h["id"]]["hallazgo"] else "No", estado2(h), fd[0] if fd else "—", fd[3] if fd else "—")
        for i, v in enumerate(vals, 1):
            x = ws.cell(r, i, v)
            x.font, x.border = f(), borde
        ws.cell(r, 1).hyperlink = f"#'{h['id']}'!A1"
        ws.cell(r, 1).font = Font(name=FUENTE, color="0563C1", underline="single", size=10)
        e = vals[4]
        ws.cell(r, 5).fill = PatternFill("solid", fgColor="FFF3CD" if e.startswith("Abierto") else "D5F0E3")
    for h in h2:
        s = wb.create_sheet(h["id"])
        preparar(s)
        fd = finds.get(h["id"])
        r = titulo(s, 1, f"{h['id']} · Charter {h['charter']} · {h['dim']}")
        s.cell(r, 1, "← Volver al índice").hyperlink = "#'Índice'!A1"
        s.cell(r, 1).font = Font(name=FUENTE, color="0563C1", underline="single", size=9)
        r += 1
        r = campo(s, r, "Hipótesis", h["hipotesis"])
        r = campo(s, r, "Experimento / ataque", h["experimento"])
        r = campo(s, r, "Señal de fallo (oráculo)", h["senal"])
        r = seccion(s, r, "Ciclo 1 · versión inicial")
        o1 = h1[h["id"]]
        r = campo(s, r, "Resultado", "HALLAZGO CONFIRMADO" if o1["hallazgo"] else "Sin hallazgo", "F8D7DA" if o1["hallazgo"] else "D5F0E3")
        r = campo(s, r, "Observado", o1["observado"])
        if fd:
            r = campo(s, r, "Hallazgo", f"{fd[0]} · {fd[2]} · Severidad {fd[3]} · {fd[4]}")
            r = campo(s, r, "Descripción", fd[5])
            r = campo(s, r, "Pasos de reproducción", fd[6])
            r = campo(s, r, "Causa raíz preliminar", fd[7])
            r = campo(s, r, "Recomendación", fd[8])
        r = seccion(s, r, "Ciclo 2 · reprueba con la versión corregida")
        e = estado2(h)
        r = campo(s, r, "Resultado", "HALLAZGO AÚN PRESENTE" if h["hallazgo"] else "Sin hallazgo", "FFF3CD" if h["hallazgo"] else "D5F0E3")
        r = campo(s, r, "Estado del hallazgo", e)
        r = campo(s, r, "Observado", h["observado"])
        llam = leer_json(os.path.join(RQ, "exploratorio", f"{h['id']}_request_response.json"))
        if llam:
            r += 1
            r = tabla_llamadas(s, r, llam)
        for ciclo, d in (("Ciclo 1", os.path.join(RQ, "ciclo1", "exploratorio_ciclo1")), ("Ciclo 2", os.path.join(RQ, "exploratorio"))):
            shot = os.path.join(d, f"{h['id']}_captura.png")
            if os.path.exists(shot):
                r += 1
                r = imagen(s, r, shot, f"Captura de pantalla · {ciclo}")
    return wb, n


if __name__ == "__main__":
    for nombre, fn in (("Evidencias_Casos_SIGIE.xlsx", libro_casos), ("Evidencias_Exploratorios_SIGIE.xlsx", libro_exploratorio)):
        wb, n = fn()
        ruta = os.path.join(RQ, nombre)
        wb.save(ruta)
        shutil.copy(ruta, os.path.join(RAIZ, "entregables", nombre))
        print(nombre, n, "hojas de detalle", round(os.path.getsize(ruta) / 1e6, 1), "MB")
