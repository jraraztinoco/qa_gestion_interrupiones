"""Sesiones exploratorias SBTM ejecutadas contra SIGIE. Cada hipótesis se ejecuta de verdad y se guarda su evidencia."""
import json, os, sys, requests
sys.path.insert(0, os.path.dirname(__file__))
import framework as fw

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resultados_qa", "exploratorio"))
os.makedirs(OUT, exist_ok=True)
T0 = "2026-12-20T10:00:00-05:00"
H = []


def hyp(id_, charter, dim, hipotesis, experimento, senal):
    def deco(fn):
        H.append(dict(id=id_, charter=charter, dim=dim, hipotesis=hipotesis, experimento=experimento, senal=senal, fn=fn))
        return fn
    return deco


class C(fw.Ctx):
    def __init__(self):
        super().__init__({})


# ----------------------------------------------------------------- Charter 01
@hyp("HYP-01", "01", "F - Función", "Si la interrupción ya está Restablecida pero su reporte sigue Vinculado, el cliente cuya luz no volvió no podrá reportar de nuevo",
     "Reportar 40010001 durante una interrupción; restablecer; reportar otra vez 40010001", "El segundo reporte responde duplicado=true con el seguimiento viejo")
def _(c):
    i = c.conf("AL-01"); r1 = c.reporte("40010001")
    c.en_atencion(i["id"]); c.estado(i["id"], "Restablecida")
    r2 = c.reporte("40010001")
    return r2.json.get("duplicado") is True and r2.json["seguimiento"] == r1.json["seguimiento"], \
        f"Tras Restablecida, el nuevo reporte respondió HTTP {r2.status} duplicado={r2.json.get('duplicado')} seguimiento={r2.json.get('seguimiento')} (el original)"


@hyp("HYP-02", "01", "T - Tiempo", "Un reporte Abierto antiguo bloquea para siempre al suministro y nunca cuenta para agrupar",
     "Reportar 40020001 en T0; un día después reportar 40020002, 40020003 y de nuevo 40020001", "No se crea Probable aunque 3 clientes reporten el mismo día, y 40020001 recibe duplicado=true")
def _(c):
    r0 = c.reporte("40020001", now=T0)
    t1 = "2026-12-21T10:00:00-05:00"
    c.reporte("40020002", now=t1); c.reporte("40020003", now=t1)
    r3 = c.reporte("40020001", now=t1)
    n = c.api("GET", "/api/interrupciones", user="despachador1", now=t1).json["total"]
    return r3.json.get("duplicado") is True and n == 0, \
        f"24 h después: duplicado={r3.json.get('duplicado')} (seguimiento {r3.json.get('seguimiento')}); interrupciones creadas={n} con 3 suministros distintos reportando"


@hyp("HYP-03", "01", "O - Operación", "Una programada puede pasarse a En atención antes de su hora de inicio y entonces los clientes ven SIN_SERVICIO",
     "Programar a 72 h, asignar cuadrilla, pasar a En atención, consultar un suministro y tratar de restablecer", "estado_servicio SIN_SERVICIO 72 h antes del inicio y una duración medida incoherente al restablecer")
def _(c):
    p = c.api("POST", "/api/interrupciones", {"tipo": "PROGRAMADA", "alimentador": "AL-01", "inicio": c.t(h=72), "fin": c.t(h=76)}, user="despachador1").json
    c.asignar(p["id"]); e = c.estado(p["id"], "En atención")
    s = c.api("GET", "/api/suministros/40010001/estado").json
    r = c.estado(p["id"], "Restablecida")
    return e.status == 200 and s["estado_servicio"] == "SIN_SERVICIO", \
        f"En atención 72 h antes del inicio: HTTP {e.status} ({e.json.get('error', {}).get('codigo', 'aceptado')}); el cliente ve {s['estado_servicio']}; restablecer: HTTP {r.status}, duracion_min={r.json.get('duracion_min')}"


@hyp("HYP-04", "01", "D - Datos", "Cualquiera puede provocar una interrupción Probable (y que 10 clientes vean SIN_SERVICIO) con 3 reportes anónimos falsos",
     "Sin token, enviar 3 reportes con teléfonos inventados de AL-02 y consultar un cuarto suministro", "Un suministro no reportado pasa a SIN_SERVICIO sin ninguna validación del titular")
def _(c):
    for i, t in enumerate(("900000001", "900000002", "900000003"), 1):
        c.reporte(SUM(i), tel=t)
    s = c.api("GET", "/api/suministros/40020009/estado").json
    return s["estado_servicio"] == "SIN_SERVICIO", f"40020009 (sin reporte propio) muestra {s['estado_servicio']} / {s['estado_interrupcion']}"


def SUM(i):
    return f"4002{i:04d}"


@hyp("HYP-05", "01", "T - Tiempo", "Dos despachadores creando a la vez la interrupción del mismo alimentador generan duplicados",
     "10 POST simultáneos de interrupción en AL-01", "Más de un HTTP 201")
def _(c):
    rs = c.par([lambda: c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "CLIMA", "hora_estimada": c.t(h=3)}, user="despachador1") for _i in range(10)])
    ok = sum(1 for r in rs if r.status == 201)
    return ok > 1, f"{ok} de 10 respondieron HTTP 201 (resto: {sorted({r.status for r in rs if r.status != 201})})"


# ----------------------------------------------------------------- Charter 02
@hyp("HYP-06", "02", "F - Función", "El bloqueo por intentos permite distinguir usuarios existentes de inexistentes",
     "5 claves erróneas para despachador1 y 5 para 'fantasma'; luego un sexto intento en cada uno", "despachador1 responde 423 y fantasma 401")
def _(c):
    for u in ("despachador1", "fantasma"):
        for _i in range(5):
            c.api("POST", "/api/auth/login", {"usuario": u, "clave": "x"})
    a = c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": "x"})
    b = c.api("POST", "/api/auth/login", {"usuario": "fantasma", "clave": "x"})
    return a.status != b.status, f"sexto intento: despachador1 → HTTP {a.status}; fantasma → HTTP {b.status}"


@hyp("HYP-07", "02", "T - Tiempo", "Un atacante anónimo puede bloquear a un supervisor legítimo",
     "5 claves erróneas para supervisor1 desde un cliente sin sesión; luego login legítimo", "El supervisor con su clave correcta recibe 423")
def _(c):
    for _i in range(5):
        c.api("POST", "/api/auth/login", {"usuario": "supervisor1", "clave": "x"})
    r = c.api("POST", "/api/auth/login", {"usuario": "supervisor1", "clave": fw.CLAVE})
    return r.status == 423, f"login legítimo tras 5 intentos ajenos → HTTP {r.status}"


@hyp("HYP-08", "02", "S - Estructura", "Un token emitido antes del bloqueo sigue funcionando",
     "Login; 5 fallos; usar el token anterior", "El token sigue dando HTTP 200 con la cuenta bloqueada")
def _(c):
    tok = c._login("despachador1")
    for _i in range(5):
        c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": "x"})
    r = c.api("GET", "/api/interrupciones", token=tok)
    return r.status == 200, f"token previo con la cuenta bloqueada → HTTP {r.status}"


@hyp("HYP-09", "02", "F - Función", "Un operador puede escalar privilegios agregando campos extra al cuerpo",
     "POST /interrupciones como operador con rol=supervisor y usuario=supervisor1 en el cuerpo", "HTTP distinto de 403")
def _(c):
    r = c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "CLIMA", "hora_estimada": c.t(h=3), "rol": "supervisor", "usuario": "supervisor1"}, user="operador1")
    return r.status != 403, f"HTTP {r.status}"


# ----------------------------------------------------------------- Charter 03
@hyp("HYP-10", "03", "D - Datos", "La validación de teléfono acepta dígitos Unicode no latinos",
     "Reportar con teléfono '9' + 8 dígitos arábigo-índicos", "HTTP 201 en lugar de 422")
def _(c):
    r = c.reporte("40010001", tel="9" + "٠" * 8)
    return r.status == 201, f"teléfono con dígitos Unicode → HTTP {r.status}"


@hyp("HYP-11", "03", "D - Datos", "El suministro con dígitos de ancho completo se valida como formato correcto (404) en vez de rechazarse (422)",
     "Consultar el suministro '４００１０００１'", "HTTP 404 en lugar de 422")
def _(c):
    r = c.api("GET", "/api/suministros/４００１０００１/estado")
    return r.status == 404, f"HTTP {r.status} {r.json}"


@hyp("HYP-12", "03", "D - Datos", "No hay límite de tamaño del cuerpo de la petición",
     "POST /reportes con cuerpo JSON de 5 MB", "El servidor lo procesa (422) en lugar de rechazarlo con 413")
def _(c):
    r = c.api("POST", "/api/reportes", raw='{"suministro":"40010001","telefono":"987654321","descripcion":"' + "a" * 5_000_000 + '"}')
    return r.status != 413, f"cuerpo de 5 MB → HTTP {r.status}"


@hyp("HYP-13", "03", "F - Función", "Una descripción con HTML o comillas se guarda y se devuelve sin escapar en la UI",
     "Reportar con descripción '<img src=x onerror=alert(1)>' y revisar la UI y la respuesta", "La UI ejecuta o interpreta el HTML")
def _(c):
    r = c.reporte("40010001", descripcion="<img src=x onerror=alert(1)>")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.goto(fw.BASE + "/portal")
        dialogs = []
        pg.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
        pg.fill("#r-sum", "40010002"); pg.fill("#r-tel", "987654321"); pg.fill("#r-desc", "<img src=x onerror=alert(1)>")
        pg.click("#r-btn"); pg.wait_for_function("document.getElementById('r-out').textContent.length>0")
        pg.wait_for_timeout(300); b.close()
    return len(dialogs) > 0, f"API HTTP {r.status}; diálogos de script disparados en la UI: {len(dialogs)}"


# ----------------------------------------------------------------- Charter 04 (panel interno)
from datetime import datetime, timedelta, timezone


def _pw(hid, fn, ancho=1000, alto=1100):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": ancho, "height": alto}); pg.goto(fw.BASE + "/panel")
        try:
            return fn(pg)
        finally:
            pg.screenshot(path=os.path.join(OUT, hid + "_captura.png"), full_page=True); b.close()


def _ing(pg, u="despachador1"):
    pg.fill("#l-user", u); pg.fill("#l-pass", fw.CLAVE); pg.click("#l-btn"); pg.wait_for_selector("#sec-sesion:not(.hide)")


def _eta(h=2):
    return (datetime.now(timezone(timedelta(hours=-5))) + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M")


@hyp("HYP-14", "04", "T - Tiempo", "Si el token vence con el panel abierto, la lista se vacía sin avisar que la sesión terminó",
     "Ingresar, registrar una interrupción, vencer los tokens y pulsar Actualizar lista", "La tabla queda vacía y el panel no muestra ningún aviso 401")
def _(c):
    def f(pg):
        _ing(pg); pg.select_option("#n-tipo", "NO_PROGRAMADA"); pg.fill("#n-alim", "AL-01"); pg.fill("#n-fin", _eta())
        pg.click("#n-btn"); pg.wait_for_selector("#tbody tr")
        requests.post(fw.BASE + "/api/_test/expirar-tokens"); pg.click("#f-btn"); pg.wait_for_timeout(500)
        filas = pg.locator("#tbody tr").count(); msg = pg.inner_text("#msg").splitlines()[0]
        aviso = pg.inner_text("#aviso") if pg.is_visible("#aviso") else ""
        avisado = "venció" in aviso or "401" in msg  # ciclo 2: el panel muestra el aviso en #aviso y vuelve al ingreso
        return filas == 0 and not avisado, f"Tras vencer el token: filas={filas}; aviso al usuario: '{aviso or msg}'; vuelve al ingreso={pg.is_visible('#sec-login')}"
    return _pw("HYP-14", f)


@hyp("HYP-15", "04", "O - Operación", "Un doble clic en Registrar envía dos solicitudes y el panel puede mostrar el error de la segunda aunque la primera haya creado la interrupción",
     "Doble clic rápido en Registrar con datos válidos", "Se crea 1 interrupción pero el panel termina mostrando 409 INTERRUPCION_ACTIVA_EXISTENTE")
def _(c):
    def f(pg):
        _ing(pg); pg.select_option("#n-tipo", "NO_PROGRAMADA"); pg.fill("#n-alim", "AL-01"); pg.fill("#n-fin", _eta())
        pg.dblclick("#n-btn"); pg.wait_for_timeout(800)
        pg.click("#f-btn"); pg.wait_for_timeout(300)
        filas = pg.locator("#tbody tr").count(); msg = pg.inner_text("#msg").splitlines()[0]
        return filas == 1 and msg.startswith("409"), f"Filas creadas={filas}; el panel muestra '{msg}' (la creación sí ocurrió)"
    return _pw("HYP-15", f)


@hyp("HYP-16", "04", "S - Estructura", "Al recargar la página (F5) se pierde la sesión porque el token solo vive en memoria",
     "Ingresar y recargar la página", "Vuelve la pantalla de ingreso y hay que escribir las credenciales de nuevo")
def _(c):
    def f(pg):
        _ing(pg); pg.reload(); pg.wait_for_timeout(300)
        return pg.is_visible("#sec-login") and not pg.is_visible("#sec-sesion"), f"Tras recargar: ingreso visible={pg.is_visible('#sec-login')}, sesión visible={pg.is_visible('#sec-sesion')}"
    return _pw("HYP-16", f)


@hyp("HYP-17", "04", "O - Operación", "Con solo teclado, pulsar Enter en la clave no inicia sesión",
     "Escribir usuario y clave y pulsar Enter", "No se abre la sesión")
def _(c):
    def f(pg):
        pg.fill("#l-user", "despachador1"); pg.fill("#l-pass", fw.CLAVE); pg.press("#l-pass", "Enter"); pg.wait_for_timeout(600)
        abierta = pg.is_visible("#sec-sesion")
        return not abierta, f"Tras Enter: sesión abierta={abierta}"
    return _pw("HYP-17", f)


@hyp("HYP-18", "04", "P - Plataforma", "En un celular (375 px) la tabla de interrupciones obliga a desplazar la pantalla horizontalmente",
     "Ingresar con ventana de 375 px y registrar una interrupción", "El ancho del documento es mayor que el de la pantalla")
def _(c):
    def f(pg):
        _ing(pg); pg.select_option("#n-tipo", "NO_PROGRAMADA"); pg.fill("#n-alim", "AL-01"); pg.fill("#n-fin", _eta())
        pg.click("#n-btn"); pg.wait_for_selector("#tbody tr")
        sw = pg.evaluate("document.documentElement.scrollWidth"); iw = pg.evaluate("window.innerWidth")
        return sw > iw, f"Ancho del contenido={sw}px frente a pantalla de {iw}px"
    return _pw("HYP-18", f, ancho=375, alto=800)


def main():
    res = []
    for h in H:
        c = C(); c.reset()
        try:
            hallazgo, obs = h["fn"](c)
        except Exception as e:
            hallazgo, obs = None, f"ERROR de ejecución: {type(e).__name__}: {e}"
        d = {k: v for k, v in h.items() if k != "fn"}
        d.update(hallazgo=hallazgo, observado=obs)
        res.append(d)
        json.dump(c.calls, open(os.path.join(OUT, h["id"] + "_request_response.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(h["id"], "HALLAZGO" if hallazgo else ("sin hallazgo" if hallazgo is False else "ERROR"), "|", obs[:140])
    json.dump(res, open(os.path.join(OUT, "hipotesis_resultados.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
