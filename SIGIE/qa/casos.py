"""Casos de prueba ejecutables de SIGIE (HU refinadas v2.0). Cada caso se documenta y se ejecuta desde aquí."""
import time
from datetime import timedelta

from framework import tc, BASE, CLAVE

T0 = "2026-12-20T10:00:00-05:00"  # reloj de prueba fijo para valores límite
SUM = lambda a, i: {"AL-01": "4001", "AL-02": "4002", "AL-03": "4003", "AL-04": "4004"}[a] + f"{i:04d}"

# =============================================================== HU-011 (P1)
@tc("TC-001", "HU-011/CA1", "Inicio de sesión correcto devuelve token y rol", "Positivo", "EP",
    "Usuario despachador1 existe", "1. POST /api/auth/login con usuario y clave", "despachador1 / (clave de prueba)",
    "HTTP 200, token, rol despachador y expiración a 60 minutos")
def _(c):
    r = c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": CLAVE})
    c.check(r.status == 200, f"HTTP {r.status}")
    c.check(r.json.get("rol") == "despachador" and bool(r.json.get("token")), "token y rol despachador")
    c.check("-05:00" in r.json["expira_en"], f"expiración en hora de Lima: {r.json['expira_en']}")


@tc("TC-002", "HU-011/CA2", "Clave incorrecta y usuario inexistente dan el mismo mensaje", "Negativo", "EP",
    "Ninguna", "1. Login con clave errónea. 2. Login con usuario inexistente", "despachador1 / mala; fantasma / mala",
    "Ambos HTTP 401 con el mismo código y mensaje")
def _(c):
    a = c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": "mala"})
    b = c.api("POST", "/api/auth/login", {"usuario": "fantasma", "clave": "mala"})
    c.check(a.status == 401 and b.status == 401, f"HTTP {a.status} y {b.status}")
    c.check(a.json == b.json, "mismo cuerpo de error (no permite enumerar usuarios)")


@tc("TC-003", "HU-011/CA3", "Cinco fallos consecutivos bloquean la cuenta", "Seguridad", "Transición de estados",
    "Cuenta sin fallos previos", "1. 5 logins con clave errónea. 2. Login con clave correcta", "despachador1",
    "Los 5 primeros HTTP 401; el sexto, aun con clave correcta, HTTP 423 CUENTA_BLOQUEADA")
def _(c):
    st = [c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": "x"}).status for _ in range(5)]
    c.check(st == [401] * 5, f"5 fallos: {st}")
    r = c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": CLAVE})
    c.check(r.status == 423 and r.json["error"]["codigo"] == "CUENTA_BLOQUEADA", f"sexto intento HTTP {r.status}")


@tc("TC-004", "HU-011/CA4", "Token ausente o alterado es rechazado", "Seguridad", "EP",
    "Ninguna", "1. GET /api/interrupciones sin token. 2. Con token alterado", "token = abc.def.ghi",
    "Ambos HTTP 401")
def _(c):
    a = c.api("GET", "/api/interrupciones")
    b = c.api("GET", "/api/interrupciones", token="abc.def.ghi")
    c.check(a.status == 401 and b.status == 401, f"HTTP {a.status} y {b.status}")


@tc("TC-005", "HU-011/CA4", "Token vencido es rechazado", "Seguridad", "EP",
    "Sesión iniciada", "1. Login. 2. Forzar vencimiento (gancho de prueba). 3. GET /api/interrupciones",
    "despachador1", "HTTP 401")
def _(c):
    tok = c._login("despachador1")
    import requests
    requests.post(BASE + "/api/_test/expirar-tokens", timeout=10)
    r = c.api("GET", "/api/interrupciones", token=tok)
    c.check(r.status == 401, f"HTTP {r.status}")


@tc("TC-006", "HU-011/CA5", "Operador no puede crear interrupciones", "Seguridad", "Tabla de decisión",
    "Login operador1", "1. POST /api/interrupciones como operador", "AL-01, FALLA_EQUIPO, +3 h", "HTTP 403 SIN_PERMISO")
def _(c):
    r = c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "FALLA_EQUIPO",
                                              "hora_estimada": c.t(h=3)}, user="operador1")
    c.check(r.status == 403, f"HTTP {r.status}")


@tc("TC-007", "HU-011/CA5", "Matriz rol–operación para endpoints de supervisión", "Seguridad", "Tabla de decisión",
    "Logins de los tres roles", "1. Operador y despachador piden /indicadores y /auditoria. 2. Operador pide /notificaciones",
    "operador1, despachador1", "Todas HTTP 403")
def _(c):
    st = [c.api("GET", p, user=u).status for u in ("operador1", "despachador1") for p in ("/api/indicadores", "/api/auditoria")]
    st.append(c.api("GET", "/api/notificaciones", user="operador1").status)
    c.check(st == [403] * 5, f"HTTP {st}")


@tc("TC-008", "HU-011/CA6", "Un inicio de sesión correcto reinicia el contador de fallos", "Límite", "BVA",
    "Cuenta sin fallos", "1. 4 fallos. 2. Login correcto. 3. 4 fallos. 4. Login correcto", "despachador1",
    "Ninguna cuenta bloqueada; ambos logins correctos HTTP 200")
def _(c):
    for _i in range(4):
        c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": "x"})
    a = c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": CLAVE})
    for _i in range(4):
        c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": "x"})
    b = c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": CLAVE})
    c.check(a.status == 200 and b.status == 200, f"HTTP {a.status} y {b.status}")


@tc("TC-009", "HU-011/CA2", "Intento de inyección en el usuario no concede acceso", "Seguridad", "Error guessing",
    "Ninguna", "1. Login con usuario \"' OR '1'='1\"", "usuario: ' OR '1'='1 ; clave: x", "HTTP 401, sin token")
def _(c):
    r = c.api("POST", "/api/auth/login", {"usuario": "' OR '1'='1", "clave": "x"})
    c.check(r.status == 401 and "token" not in (r.json or {}), f"HTTP {r.status}")


# =============================================================== HU-005 (P1)
@tc("TC-010", "HU-005/CA1", "Dos reportes no crean interrupción", "Límite", "BVA",
    "Alimentador AL-02 sin interrupciones", "1. Reportar 40020001. 2. Reportar 40020002. 3. Listar interrupciones",
    "2 suministros distintos de AL-02", "Ambos reportes Abierto; 0 interrupciones")
def _(c):
    a, b = c.reporte("40020001"), c.reporte("40020002")
    n = c.api("GET", "/api/interrupciones", user="despachador1").json["total"]
    c.check(a.json["estado"] == "Abierto" and b.json["estado"] == "Abierto", "ambos Abierto")
    c.check(n == 0, f"interrupciones creadas: {n}")


@tc("TC-011", "HU-005/CA2", "Tercer reporte de suministro distinto crea interrupción Probable", "Límite", "BVA",
    "AL-02 sin interrupciones", "1. Reportar 3 suministros distintos de AL-02. 2. Consultar la interrupción",
    "40020001, 40020002, 40020003", "Se crea 1 interrupción Probable; los 3 reportes quedan Vinculado")
def _(c):
    r = [c.reporte(SUM("AL-02", i)) for i in (1, 2, 3)]
    iid = r[2].json["interrupcion_id"]
    c.check(bool(iid), f"interrupción creada: {iid}")
    v = c.ver(iid)
    c.check(v["estado"] == "Probable", f"estado {v['estado']}")
    c.check(len(v["reportes"]) == 3, f"reportes vinculados: {v['reportes']}")


@tc("TC-012", "HU-005/CA3", "Reportes repetidos del mismo suministro no suman", "Negativo", "Partición de equivalencia",
    "AL-02 sin interrupciones", "1. Reportar 3 veces 40020001. 2. Listar interrupciones", "mismo suministro x3",
    "Sin interrupción; 1 solo reporte registrado")
def _(c):
    st = [c.reporte("40020001").status for _i in range(3)]
    n = c.api("GET", "/api/interrupciones", user="despachador1").json["total"]
    c.check(st == [201, 200, 200], f"HTTP {st}")
    c.check(n == 0, f"interrupciones: {n}")


@tc("TC-013", "HU-005/CA4", "Con interrupción activa el reporte se vincula a ella", "Positivo", "Flujo E2E",
    "Interrupción activa en AL-01", "1. Crear interrupción en AL-01. 2. Reportar 40010001", "AL-01",
    "Reporte Vinculado a la interrupción existente; sin nuevas interrupciones")
def _(c):
    i = c.conf("AL-01")
    r = c.reporte("40010001")
    c.check(r.json["estado"] == "Vinculado" and r.json["interrupcion_id"] == i["id"], f"{r.json}")
    c.check(c.api("GET", "/api/interrupciones", user="despachador1").json["total"] == 1, "una sola interrupción")


@tc("TC-014", "HU-005/CA5", "Cinco reportes simultáneos crean una sola interrupción", "Concurrencia", "Concurrencia",
    "AL-02 sin interrupciones", "1. Enviar 5 reportes simultáneos de suministros distintos. 2. Listar interrupciones",
    "40020001 a 40020005 en paralelo", "Exactamente 1 interrupción activa y 5 reportes vinculados o abiertos sin duplicar")
def _(c):
    rs = c.par([lambda i=i: c.reporte(SUM("AL-02", i)) for i in range(1, 6)])
    items = c.api("GET", "/api/interrupciones?alimentador=AL-02", user="despachador1").json["items"]
    act = [i for i in items if i["estado"] in ("Probable", "Confirmada", "En atención")]
    c.check(all(r.status == 201 for r in rs), f"HTTP {[r.status for r in rs]}")
    c.check(len(act) == 1, f"interrupciones activas en AL-02: {len(act)}")


@tc("TC-015", "HU-005/CA6", "Reportes de alimentadores distintos no se agrupan", "Negativo", "Partición de equivalencia",
    "Sin interrupciones", "1. Reportar 2 de AL-01, 1 de AL-02, 1 de AL-03", "4 suministros", "Sin interrupciones")
def _(c):
    for n in ("40010001", "40010002", "40020001", "40030001"):
        c.reporte(n)
    c.check(c.api("GET", "/api/interrupciones", user="despachador1").json["total"] == 0, "0 interrupciones")


@tc("TC-016", "HU-005/CA2", "Tercer reporte a los 30 minutos exactos sí agrupa", "Límite", "BVA",
    "AL-02 sin interrupciones; reloj de prueba", "1. Dos reportes en T0. 2. Tercero en T0+30 min", "ventana 30 min",
    "Se crea interrupción Probable")
def _(c):
    c.reporte("40020001", now=T0); c.reporte("40020002", now=T0)
    r = c.reporte("40020003", now="2026-12-20T10:30:00-05:00")
    c.check(bool(r.json.get("interrupcion_id")), f"{r.json}")


@tc("TC-017", "HU-005/CA2", "Tercer reporte a los 31 minutos no agrupa", "Límite", "BVA",
    "AL-02 sin interrupciones; reloj de prueba", "1. Dos reportes en T0. 2. Tercero en T0+31 min", "ventana 30 min",
    "No se crea interrupción")
def _(c):
    c.reporte("40020001", now=T0); c.reporte("40020002", now=T0)
    r = c.reporte("40020003", now="2026-12-20T10:31:00-05:00")
    c.check(r.json.get("interrupcion_id") is None and r.json["estado"] == "Abierto", f"{r.json}")


# =============================================================== HU-007 (P1)
@tc("TC-018", "HU-007/CA1", "Probable pasa a Confirmada", "Positivo", "Transición de estados",
    "Interrupción Probable", "1. Crear Probable con 3 reportes. 2. PATCH estado Confirmada", "AL-02", "HTTP 200, estado Confirmada")
def _(c):
    iid = c.probable("AL-02")
    r = c.estado(iid, "Confirmada")
    c.check(r.status == 200 and r.json["estado"] == "Confirmada", f"HTTP {r.status} {r.json.get('estado')}")


@tc("TC-019", "HU-007/CA1", "Confirmada pasa a En atención con cuadrilla", "Positivo", "Transición de estados",
    "Interrupción Confirmada", "1. Asignar CU-01. 2. PATCH En atención", "AL-01, CU-01", "HTTP 200, estado En atención")
def _(c):
    i = c.conf("AL-01"); c.asignar(i["id"])
    r = c.estado(i["id"], "En atención")
    c.check(r.status == 200 and r.json["estado"] == "En atención", f"HTTP {r.status}")


@tc("TC-020", "HU-007/CA2", "En atención sin cuadrilla es rechazado", "Negativo", "Tabla de decisión",
    "Interrupción Confirmada sin cuadrilla", "1. PATCH En atención", "AL-01", "HTTP 409 SIN_CUADRILLA")
def _(c):
    i = c.conf("AL-01")
    r = c.estado(i["id"], "En atención")
    c.check(r.status == 409 and r.json["error"]["codigo"] == "SIN_CUADRILLA", f"HTTP {r.status} {r.json}")


@tc("TC-021", "HU-007/CA3", "Saltos y retrocesos de estado son rechazados", "Negativo", "Transición de estados",
    "Interrupciones en distintos estados", "1. Confirmada→Restablecida. 2. Probable→En atención. 3. En atención→Confirmada",
    "transiciones inválidas", "Todas HTTP 409 TRANSICION_INVALIDA")
def _(c):
    a = c.conf("AL-01")
    r1 = c.estado(a["id"], "Restablecida")
    p = c.probable("AL-02")
    r2 = c.estado(p, "En atención")
    c.en_atencion(a["id"])
    r3 = c.estado(a["id"], "Confirmada")
    cods = [r.json["error"]["codigo"] for r in (r1, r2, r3)]
    c.check(cods == ["TRANSICION_INVALIDA"] * 3, f"códigos {cods}")


@tc("TC-022", "HU-007/CA4", "Cancelar exige motivo y solo desde Probable o Confirmada", "Negativo", "Tabla de decisión",
    "Interrupciones Confirmada y En atención", "1. Cancelar sin motivo. 2. Con motivo desde Confirmada. 3. Cancelar desde En atención",
    "motivo: Falsa alarma", "422 sin motivo; 200 con motivo; 409 desde En atención")
def _(c):
    a = c.conf("AL-01")
    r1 = c.estado(a["id"], "Cancelada")
    r2 = c.estado(a["id"], "Cancelada", motivo="Falsa alarma")
    b = c.conf("AL-02"); c.en_atencion(b["id"], "CU-02")
    r3 = c.estado(b["id"], "Cancelada", motivo="Falsa alarma")
    c.check([r1.status, r2.status, r3.status] == [422, 200, 409], f"HTTP {[r1.status, r2.status, r3.status]}")


@tc("TC-023", "HU-007/CA5", "Estado fuera de la lista es rechazado", "Negativo", "Partición de equivalencia",
    "Interrupción Confirmada", "1. PATCH estado = Explotada", "estado inválido", "HTTP 422")
def _(c):
    i = c.conf("AL-01")
    r = c.estado(i["id"], "Explotada")
    c.check(r.status == 422, f"HTTP {r.status}")


@tc("TC-024", "HU-007/CA6", "Interrupción Cerrada o Cancelada no admite cambios", "Negativo", "Transición de estados",
    "Una interrupción Cerrada y otra Cancelada", "1. Cerrar una. 2. Cancelar otra. 3. Intentar cambiar cada una", "AL-01, AL-02",
    "Ambas HTTP 409 INTERRUPCION_CERRADA")
def _(c):
    a = c.conf("AL-01"); c.en_atencion(a["id"]); c.estado(a["id"], "Restablecida"); c.estado(a["id"], "Cerrada")
    b = c.conf("AL-02"); c.estado(b["id"], "Cancelada", motivo="Duplicada")
    r1, r2 = c.estado(a["id"], "Confirmada"), c.estado(b["id"], "Confirmada")
    c.check([r1.json["error"]["codigo"], r2.json["error"]["codigo"]] == ["INTERRUPCION_CERRADA"] * 2, f"{r1.status},{r2.status}")


@tc("TC-025", "HU-007/CA7", "Dos cambios simultáneos: solo uno se aplica", "Concurrencia", "Concurrencia",
    "Interrupción Confirmada con cuadrilla", "1. Enviar a la vez En atención y Cancelada", "AL-01, CU-01",
    "Un HTTP 200 y un HTTP 409; estado final coherente")
def _(c):
    i = c.conf("AL-01"); c.asignar(i["id"])
    rs = c.par([lambda: c.estado(i["id"], "En atención"), lambda: c.estado(i["id"], "Cancelada", motivo="Prueba")])
    st = sorted(r.status for r in rs)
    c.check(st == [200, 409], f"HTTP {st}")
    c.check(c.ver(i["id"])["estado"] in ("En atención", "Cancelada"), "estado final válido")


# =============================================================== HU-008 (P2)
def _cerrar(c, alim, inicio_h, rest_extra=None):
    i = c.conf(alim, inicio=c.t(h=inicio_h))
    c.en_atencion(i["id"], "CU-01")
    return i


@tc("TC-026", "HU-008/CA1", "Restablecer con inicio 2 h atrás da 120 min y no compensable", "Positivo", "Flujo E2E",
    "Interrupción En atención con inicio hace 2 h", "1. Restablecer sin restablecida_en", "inicio = ahora-2 h",
    "duracion_min 120, compensable false")
def _(c):
    i = _cerrar(c, "AL-01", -2)
    r = c.estado(i["id"], "Restablecida")
    c.check(r.json["duracion_min"] == 120 and r.json["compensable"] is False, f"{r.json['duracion_min']} min, compensable={r.json['compensable']}")


@tc("TC-027", "HU-008/CA2", "Duración de 240 minutos no es compensable", "Límite", "BVA",
    "Interrupción En atención con inicio hace 5 h", "1. Restablecer con restablecida_en = inicio + 240 min", "240 min",
    "duracion_min 240, compensable false")
def _(c):
    i = _cerrar(c, "AL-01", -5)
    from datetime import datetime
    rest = (datetime.fromisoformat(i["inicio"]) + timedelta(minutes=240)).isoformat()
    r = c.estado(i["id"], "Restablecida", restablecida_en=rest)
    c.check(r.json["duracion_min"] == 240 and r.json["compensable"] is False, f"{r.json['duracion_min']} min, compensable={r.json['compensable']}")


@tc("TC-028", "HU-008/CA2", "Duración de 241 minutos es compensable", "Límite", "BVA",
    "Interrupción En atención con inicio hace 5 h", "1. Restablecer con restablecida_en = inicio + 241 min", "241 min",
    "duracion_min 241, compensable true")
def _(c):
    i = _cerrar(c, "AL-01", -5)
    from datetime import datetime
    rest = (datetime.fromisoformat(i["inicio"]) + timedelta(minutes=241)).isoformat()
    r = c.estado(i["id"], "Restablecida", restablecida_en=rest)
    c.check(r.json["duracion_min"] == 241 and r.json["compensable"] is True, f"{r.json['duracion_min']} min, compensable={r.json['compensable']}")


@tc("TC-029", "HU-008/CA3", "restablecida_en anterior al inicio o futura es rechazada", "Negativo", "BVA",
    "Interrupción En atención", "1. restablecida_en = inicio - 1 min. 2. restablecida_en = ahora + 1 h", "dos valores inválidos",
    "Ambas HTTP 422")
def _(c):
    i = _cerrar(c, "AL-01", -2)
    from datetime import datetime
    antes = (datetime.fromisoformat(i["inicio"]) - timedelta(minutes=1)).isoformat()
    r1 = c.estado(i["id"], "Restablecida", restablecida_en=antes)
    r2 = c.estado(i["id"], "Restablecida", restablecida_en=c.t(h=1))
    c.check([r1.status, r2.status] == [422, 422], f"HTTP {[r1.status, r2.status]}")


@tc("TC-030", "HU-008/CA4", "Clientes afectados = suministros del alimentador", "Positivo", "Partición de equivalencia",
    "Ninguna", "1. Crear interrupción en AL-01, AL-03 y AL-04", "10, 5 y 3 suministros", "clientes_afectados 10, 5 y 3")
def _(c):
    r = [c.conf(a)["clientes_afectados"] for a in ("AL-01", "AL-03", "AL-04")]
    c.check(r == [10, 5, 3], f"{r}")


@tc("TC-031", "HU-008/CA5", "Cerrar deja la interrupción inmodificable y resuelve los reportes", "Positivo", "Flujo E2E",
    "Interrupción con 2 reportes vinculados", "1. Reportar 2 suministros. 2. Restablecer y cerrar. 3. Intentar editar",
    "AL-01", "Reportes Resuelto; cambio posterior HTTP 409 INTERRUPCION_CERRADA")
def _(c):
    i = c.conf("AL-01")
    c.reporte("40010001"); c.reporte("40010002")
    c.en_atencion(i["id"]); c.estado(i["id"], "Restablecida"); c.estado(i["id"], "Cerrada")
    d = c.ver(i["id"])
    rep = c.api("POST", "/api/reportes", {"suministro": "40010001", "telefono": "987654321"})
    c.check(d["estado"] == "Cerrada", "estado Cerrada")
    c.check(rep.status == 201 and rep.json["duplicado"] is False, "los reportes previos ya no bloquean un reporte nuevo (están Resueltos)")
    c.check(c.estado(i["id"], "Cerrada").json["error"]["codigo"] == "INTERRUPCION_CERRADA", "no admite cambios")


@tc("TC-032", "HU-008/CA6", "Tras el cierre el alimentador queda libre", "Positivo", "Flujo E2E",
    "Interrupción cerrada en AL-01", "1. Cerrar. 2. Consultar suministro. 3. Crear nueva interrupción en AL-01", "AL-01",
    "Suministro CON_SERVICIO y nueva interrupción HTTP 201")
def _(c):
    i = c.conf("AL-01"); c.en_atencion(i["id"]); c.estado(i["id"], "Restablecida"); c.estado(i["id"], "Cerrada")
    s = c.api("GET", "/api/suministros/40010001/estado").json
    n = c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "CLIMA", "hora_estimada": c.t(h=2)}, user="despachador1")
    c.check(s["estado_servicio"] == "CON_SERVICIO", s["estado_servicio"])
    c.check(n.status == 201, f"HTTP {n.status}")


# =============================================================== HU-006 (P2)
@tc("TC-033", "HU-006/CA1", "Asignar cuadrilla disponible", "Positivo", "Flujo E2E",
    "Interrupción Confirmada; CU-01 disponible", "1. POST cuadrilla CU-01. 2. GET cuadrillas", "CU-01",
    "HTTP 200 y CU-01 Asignada")
def _(c):
    i = c.conf("AL-01")
    r = c.asignar(i["id"])
    cu = {x["id"]: x["estado"] for x in c.api("GET", "/api/cuadrillas", user="despachador1").json["items"]}
    c.check(r.status == 200 and cu["CU-01"] == "Asignada", f"HTTP {r.status}, CU-01 {cu['CU-01']}")


@tc("TC-034", "HU-006/CA2", "Cuadrilla ocupada no se puede asignar", "Negativo", "Partición de equivalencia",
    "CU-01 asignada a otra interrupción", "1. Asignar CU-01 a AL-01. 2. Asignar CU-01 a AL-02", "CU-01",
    "Segunda asignación HTTP 409 CUADRILLA_NO_DISPONIBLE")
def _(c):
    a, b = c.conf("AL-01"), c.conf("AL-02")
    c.asignar(a["id"])
    r = c.asignar(b["id"])
    c.check(r.status == 409 and r.json["error"]["codigo"] == "CUADRILLA_NO_DISPONIBLE", f"HTTP {r.status}")


@tc("TC-035", "HU-006/CA3", "No se asigna en Probable ni en Cerrada", "Negativo", "Tabla de decisión",
    "Interrupciones Probable y Cerrada", "1. Asignar a Probable. 2. Asignar a Cerrada", "CU-02",
    "409 ESTADO_INVALIDO y 409 INTERRUPCION_CERRADA")
def _(c):
    p = c.probable("AL-02")
    a = c.conf("AL-01"); c.en_atencion(a["id"], "CU-01"); c.estado(a["id"], "Restablecida"); c.estado(a["id"], "Cerrada")
    r1, r2 = c.asignar(p, "CU-02"), c.asignar(a["id"], "CU-02")
    c.check([r1.json["error"]["codigo"], r2.json["error"]["codigo"]] == ["ESTADO_INVALIDO", "INTERRUPCION_CERRADA"], f"{r1.status},{r2.status}")


@tc("TC-036", "HU-006/CA4", "Una interrupción no admite dos cuadrillas", "Negativo", "Partición de equivalencia",
    "Interrupción con CU-01", "1. Asignar CU-01. 2. Asignar CU-02 a la misma", "CU-01, CU-02",
    "HTTP 409 INTERRUPCION_CON_CUADRILLA")
def _(c):
    i = c.conf("AL-01"); c.asignar(i["id"], "CU-01")
    r = c.asignar(i["id"], "CU-02")
    c.check(r.status == 409 and r.json["error"]["codigo"] == "INTERRUPCION_CON_CUADRILLA", f"HTTP {r.status}")


@tc("TC-037", "HU-006/CA5", "Cuadrilla inexistente", "Negativo", "Partición de equivalencia",
    "Interrupción Confirmada", "1. Asignar CU-99", "CU-99", "HTTP 404")
def _(c):
    i = c.conf("AL-01")
    r = c.asignar(i["id"], "CU-99")
    c.check(r.status == 404, f"HTTP {r.status}")


@tc("TC-038", "HU-006/CA6", "Asignaciones simultáneas de la misma cuadrilla", "Concurrencia", "Concurrencia",
    "Dos interrupciones Confirmadas", "1. Asignar CU-01 a ambas a la vez", "CU-01, AL-01 y AL-02",
    "Un HTTP 200 y un HTTP 409")
def _(c):
    a, b = c.conf("AL-01"), c.conf("AL-02")
    rs = c.par([lambda: c.asignar(a["id"]), lambda: c.asignar(b["id"])])
    st = sorted(r.status for r in rs)
    c.check(st == [200, 409], f"HTTP {st}")


@tc("TC-039", "HU-006/CA7", "La cuadrilla se libera al restablecer y al cancelar", "Positivo", "Flujo E2E",
    "Dos interrupciones con cuadrilla", "1. Restablecer la primera. 2. Cancelar la segunda (con CU-02). 3. Ver cuadrillas",
    "CU-01, CU-02", "Ambas cuadrillas Disponible")
def _(c):
    a = c.conf("AL-01"); c.en_atencion(a["id"], "CU-01"); c.estado(a["id"], "Restablecida")
    b = c.conf("AL-02"); c.asignar(b["id"], "CU-02"); c.estado(b["id"], "Cancelada", motivo="Reparado por el cliente")
    cu = {x["id"]: x["estado"] for x in c.api("GET", "/api/cuadrillas", user="despachador1").json["items"]}
    c.check(cu["CU-01"] == "Disponible" and cu["CU-02"] == "Disponible", f"{cu}")


# =============================================================== HU-002 (P2)
@tc("TC-040", "HU-002/CA1", "Suministro sin interrupción está CON_SERVICIO", "Positivo", "EP",
    "Sin interrupciones", "1. GET estado de 40010001", "40010001", "CON_SERVICIO, sin hora estimada")
def _(c):
    r = c.api("GET", "/api/suministros/40010001/estado")
    c.check(r.status == 200 and r.json["estado_servicio"] == "CON_SERVICIO" and r.json["hora_estimada"] is None, f"{r.json}")


@tc("TC-041", "HU-002/CA2", "Suministro afectado ve SIN_SERVICIO y hora estimada en Lima", "Positivo", "Flujo E2E",
    "Interrupción Confirmada en AL-01", "1. Crear interrupción. 2. GET estado de 40010003", "40010003",
    "SIN_SERVICIO, estado Confirmada, hora estimada con offset -05:00")
def _(c):
    c.conf("AL-01")
    r = c.api("GET", "/api/suministros/40010003/estado").json
    c.check(r["estado_servicio"] == "SIN_SERVICIO" and r["estado_interrupcion"] == "Confirmada", f"{r}")
    c.check(r["hora_estimada"].endswith("-05:00"), f"hora {r['hora_estimada']}")


@tc("TC-042", "HU-002/CA3", "Corte programado futuro se muestra como CORTE_PROGRAMADO", "Positivo", "Flujo E2E",
    "Programada confirmada en AL-01 a 72 h", "1. Programar. 2. GET estado de 40010001", "AL-01",
    "CORTE_PROGRAMADO con hora estimada = fin")
def _(c):
    fin = c.t(h=76)
    r0 = c.api("POST", "/api/interrupciones", {"tipo": "PROGRAMADA", "alimentador": "AL-01", "inicio": c.t(h=72), "fin": fin}, user="despachador1")
    r = c.api("GET", "/api/suministros/40010001/estado").json
    c.check(r0.status == 201, f"HTTP {r0.status}")
    c.check(r["estado_servicio"] == "CORTE_PROGRAMADO" and r["hora_estimada"] == fin, f"{r}")


@tc("TC-043", "HU-002/CA4", "La consulta pública no filtra datos personales", "Seguridad", "Error guessing",
    "Suministro con y sin interrupción", "1. Consultar 40010001 sin y con interrupción. 2. Revisar campos y texto", "40010001",
    "Solo 5 campos permitidos; sin nombre, dirección ni teléfono")
def _(c):
    a = c.api("GET", "/api/suministros/40010001/estado")
    c.conf("AL-01")
    b = c.api("GET", "/api/suministros/40010001/estado")
    perm = {"suministro", "estado_servicio", "tipo", "estado_interrupcion", "hora_estimada"}
    for r in (a, b):
        c.check(set(r.json) == perm, f"campos {sorted(r.json)}")
        c.check(all(x not in r.text for x in ("Titular", "Calle", "telefono", "direccion", "nombre")), "sin datos personales en el texto")


@tc("TC-044", "HU-002/CA5", "Suministro inexistente o con formato inválido", "Negativo", "EP",
    "Ninguna", "1. GET 99999999. 2. GET 1234567. 3. GET ABCDEFGH", "tres valores", "404, 422 y 422")
def _(c):
    st = [c.api("GET", f"/api/suministros/{n}/estado").status for n in ("99999999", "1234567", "ABCDEFGH")]
    c.check(st == [404, 422, 422], f"HTTP {st}")


@tc("TC-045", "HU-002/CA6", "Interrupción Probable se muestra SIN_SERVICIO sin hora estimada", "Positivo", "Flujo E2E",
    "Interrupción Probable en AL-02", "1. Crear Probable. 2. GET estado de 40020004", "40020004",
    "SIN_SERVICIO, estado Probable, hora_estimada null")
def _(c):
    c.probable("AL-02")
    r = c.api("GET", "/api/suministros/40020004/estado").json
    c.check(r["estado_servicio"] == "SIN_SERVICIO" and r["estado_interrupcion"] == "Probable" and r["hora_estimada"] is None, f"{r}")


# =============================================================== HU-001 (P3)
@tc("TC-046", "HU-001/CA1", "Reporte válido genera seguimiento", "Positivo", "EP",
    "Ninguna", "1. POST /api/reportes", "40010001 / 987654321", "HTTP 201, seguimiento R-nnnnnn, estado Abierto")
def _(c):
    r = c.reporte("40010001")
    import re
    c.check(r.status == 201 and re.fullmatch(r"R-\d{6}", r.json["seguimiento"]) and r.json["estado"] == "Abierto", f"{r.status} {r.json}")


@tc("TC-047", "HU-001/CA2", "Reporte duplicado devuelve el seguimiento existente", "Negativo", "EP",
    "Reporte abierto del mismo suministro", "1. Reportar dos veces 40010001", "40010001",
    "Segundo HTTP 200 con duplicado true y el mismo seguimiento")
def _(c):
    a, b = c.reporte("40010001"), c.reporte("40010001")
    c.check(b.status == 200 and b.json["duplicado"] is True and b.json["seguimiento"] == a.json["seguimiento"], f"{b.status} {b.json}")


@tc("TC-048", "HU-001/CA3", "Suministro con formato inválido", "Negativo", "EP + BVA",
    "Ninguna", "1. Reportar con 7 dígitos, 9 dígitos, letras, vacío, con espacios y numérico", "1234567; 400100011; ABCDEFGH; ''; '4001 001'; 40010001 (número)",
    "Todos HTTP 422")
def _(c):
    vals = ["1234567", "400100011", "ABCDEFGH", "", "4001 001", 40010001]
    st = [c.api("POST", "/api/reportes", {"suministro": v, "telefono": "987654321"}).status for v in vals]
    c.check(st == [422] * 6, f"HTTP {st}")


@tc("TC-049", "HU-001/CA4", "Suministro de 8 dígitos que no existe", "Negativo", "EP",
    "Ninguna", "1. Reportar 99999999", "99999999", "HTTP 404 SUMINISTRO_NO_ENCONTRADO")
def _(c):
    r = c.reporte("99999999")
    c.check(r.status == 404 and r.json["error"]["codigo"] == "SUMINISTRO_NO_ENCONTRADO", f"HTTP {r.status}")


@tc("TC-050", "HU-001/CA5", "Teléfono con formato inválido", "Negativo", "EP + BVA",
    "Ninguna", "1. Reportar con teléfono de 8 dígitos, 10 dígitos, que empieza con 8 y con letras", "98765432; 9876543210; 887654321; 9abcdefgh",
    "Todos HTTP 422")
def _(c):
    st = [c.reporte("40010001", tel=t).status for t in ("98765432", "9876543210", "887654321", "9abcdefgh")]
    c.check(st == [422] * 4, f"HTTP {st}")


@tc("TC-051", "HU-001/CA6", "Descripción de 200 caracteres sí, de 201 no", "Límite", "BVA",
    "Ninguna", "1. Reportar con 200 caracteres. 2. Con 201", "200 y 201 caracteres (con tildes y emoji)",
    "HTTP 201 y luego HTTP 422")
def _(c):
    ok = c.reporte("40010001", descripcion="á" * 199 + "💡")
    mal = c.reporte("40010002", descripcion="a" * 201)
    c.check(ok.status == 201 and mal.status == 422, f"HTTP {ok.status} y {mal.status}")


@tc("TC-052", "HU-001/CA7", "Reporte de suministro afectado se vincula a la interrupción", "Positivo", "Flujo E2E",
    "Interrupción activa en AL-01", "1. Crear interrupción. 2. Reportar 40010005", "AL-01", "Estado Vinculado")
def _(c):
    i = c.conf("AL-01")
    r = c.reporte("40010005")
    c.check(r.json["estado"] == "Vinculado" and r.json["interrupcion_id"] == i["id"], f"{r.json}")


# =============================================================== HU-003 (P3)
@tc("TC-053", "HU-003/CA1", "Registrar interrupción no programada", "Positivo", "EP",
    "Login despachador1", "1. POST /api/interrupciones", "AL-01, FALLA_EQUIPO, +3 h",
    "HTTP 201, estado Confirmada, 10 clientes afectados")
def _(c):
    r = c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "hora_estimada": c.t(h=3)}, user="despachador1")
    c.check(r.status == 201 and r.json["estado"] == "Confirmada" and r.json["clientes_afectados"] == 10, f"{r.status} {r.json.get('estado')}")


@tc("TC-054", "HU-003/CA2", "Alimentador inexistente o causa fuera de la lista", "Negativo", "EP",
    "Login despachador1", "1. Alimentador AL-99. 2. Causa MAGIA", "AL-99; MAGIA", "Ambos HTTP 422")
def _(c):
    a = c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-99", "causa": "CLIMA", "hora_estimada": c.t(h=3)}, user="despachador1")
    b = c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "MAGIA", "hora_estimada": c.t(h=3)}, user="despachador1")
    c.check([a.status, b.status] == [422, 422], f"HTTP {[a.status, b.status]}")


@tc("TC-055", "HU-003/CA3", "Hora estimada: pasada, 24 h y 24 h 1 min", "Límite", "BVA",
    "Reloj de prueba fijo", "1. ETA = T0-1 min. 2. ETA = T0+24 h. 3. ETA = T0+24 h 1 min", "T0 = 2026-12-20 10:00 (Lima)",
    "422, 201 y 422")
def _(c):
    def go(eta):
        c.reset()
        return c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "CLIMA", "hora_estimada": eta}, user="despachador1", now=T0).status
    st = [go("2026-12-20T09:59:00-05:00"), go("2026-12-21T10:00:00-05:00"), go("2026-12-21T10:01:00-05:00")]
    c.check(st == [422, 201, 422], f"HTTP {st}")


@tc("TC-056", "HU-003/CA4", "No se crea otra interrupción activa en el mismo alimentador", "Negativo", "Tabla de decisión",
    "Interrupción activa en AL-01 y Probable en AL-02", "1. Crear otra en AL-01. 2. Crear manual en AL-02 con Probable", "AL-01, AL-02",
    "Ambas HTTP 409 INTERRUPCION_ACTIVA_EXISTENTE")
def _(c):
    c.conf("AL-01"); c.probable("AL-02")
    b = lambda a: c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": a, "causa": "CLIMA", "hora_estimada": c.t(h=3)}, user="despachador1")
    r1, r2 = b("AL-01"), b("AL-02")
    c.check([r1.json["error"]["codigo"], r2.json["error"]["codigo"]] == ["INTERRUPCION_ACTIVA_EXISTENTE"] * 2, f"{r1.status},{r2.status}")


@tc("TC-057", "HU-003/CA5", "Inicio: futuro, hace 24 h y hace 24 h 1 min", "Límite", "BVA",
    "Reloj de prueba fijo", "1. inicio = T0+1 min. 2. inicio = T0-24 h. 3. inicio = T0-24 h 1 min", "T0 fijo", "422, 201 y 422")
def _(c):
    def go(ini):
        c.reset()
        return c.api("POST", "/api/interrupciones", {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "CLIMA", "hora_estimada": "2026-12-20T13:00:00-05:00", "inicio": ini}, user="despachador1", now=T0).status
    st = [go("2026-12-20T10:01:00-05:00"), go("2026-12-19T10:00:00-05:00"), go("2026-12-19T09:59:00-05:00")]
    c.check(st == [422, 201, 422], f"HTTP {st}")


@tc("TC-058", "HU-003/CA6", "Sin token y rol operador no pueden crear", "Seguridad", "Tabla de decisión",
    "Ninguna", "1. POST sin token. 2. POST con operador1", "AL-01", "HTTP 401 y HTTP 403")
def _(c):
    body = {"tipo": "NO_PROGRAMADA", "alimentador": "AL-01", "causa": "CLIMA", "hora_estimada": c.t(h=3)}
    a = c.api("POST", "/api/interrupciones", body)
    b = c.api("POST", "/api/interrupciones", body, user="operador1")
    c.check([a.status, b.status] == [401, 403], f"HTTP {[a.status, b.status]}")


# =============================================================== HU-004 (P3)
def _prog(c, ini, fin, alim="AL-01", now=None):
    return c.api("POST", "/api/interrupciones", {"tipo": "PROGRAMADA", "alimentador": alim, "inicio": ini, "fin": fin}, user="despachador1", now=now)


@tc("TC-059", "HU-004/CA1", "Programar un corte válido", "Positivo", "EP",
    "Login despachador1", "1. Programar inicio +72 h, fin +76 h", "AL-01", "HTTP 201, tipo PROGRAMADA, estado Confirmada")
def _(c):
    r = _prog(c, c.t(h=72), c.t(h=76))
    c.check(r.status == 201 and r.json["tipo"] == "PROGRAMADA" and r.json["estado"] == "Confirmada", f"{r.status}")


@tc("TC-060", "HU-004/CA2", "Anticipación: 47 h 59 min no, 48 h sí", "Límite", "BVA",
    "Reloj de prueba fijo", "1. inicio = T0+47h59m. 2. inicio = T0+48h", "T0 fijo", "422 ANTICIPACION_INSUFICIENTE y 201")
def _(c):
    a = _prog(c, "2026-12-22T09:59:00-05:00", "2026-12-22T14:00:00-05:00", now=T0)
    c.reset()
    b = _prog(c, "2026-12-22T10:00:00-05:00", "2026-12-22T14:00:00-05:00", now=T0)
    c.check(a.status == 422 and a.json["error"]["codigo"] == "ANTICIPACION_INSUFICIENTE" and b.status == 201, f"HTTP {a.status} y {b.status}")


@tc("TC-061", "HU-004/CA3", "Duración: 12 h sí, 12 h 1 min no", "Límite", "BVA",
    "Reloj de prueba fijo", "1. duración 12 h. 2. duración 12 h 1 min", "inicio T0+72h", "201 y 422 DURACION_EXCEDIDA")
def _(c):
    a = _prog(c, "2026-12-23T10:00:00-05:00", "2026-12-23T22:00:00-05:00", now=T0)
    c.reset()
    b = _prog(c, "2026-12-23T10:00:00-05:00", "2026-12-23T22:01:00-05:00", now=T0)
    c.check(a.status == 201 and b.status == 422 and b.json["error"]["codigo"] == "DURACION_EXCEDIDA", f"HTTP {a.status} y {b.status}")


@tc("TC-062", "HU-004/CA4", "Fin igual o anterior al inicio", "Negativo", "BVA",
    "Ninguna", "1. fin = inicio. 2. fin = inicio - 1 h", "inicio +72 h", "Ambos HTTP 422")
def _(c):
    ini = c.t(h=72)
    a, b = _prog(c, ini, ini), _prog(c, ini, c.t(h=71))
    c.check([a.status, b.status] == [422, 422], f"HTTP {[a.status, b.status]}")


@tc("TC-063", "HU-004/CA5", "Cruce de programaciones; adyacentes permitidas", "Límite", "BVA",
    "Programada A de 72 h a 76 h en AL-01", "1. B de 74 h a 78 h. 2. C de 76 h a 80 h (adyacente)", "AL-01",
    "B HTTP 409 CRUCE_DE_PROGRAMACION; C HTTP 201")
def _(c):
    _prog(c, c.t(h=72), c.t(h=76))
    b, cc = _prog(c, c.t(h=74), c.t(h=78)), _prog(c, c.t(h=76), c.t(h=80))
    c.check(b.status == 409 and b.json["error"]["codigo"] == "CRUCE_DE_PROGRAMACION" and cc.status == 201, f"HTTP {b.status} y {cc.status}")


# =============================================================== HU-012 (P3)
@tc("TC-064", "HU-012/CA1", "La auditoría registra creación, asignación, estado y hora", "Positivo", "Flujo E2E",
    "Login supervisor", "1. Crear, asignar, cambiar hora y cambiar estado. 2. GET auditoría de la interrupción", "AL-01",
    "4 registros con usuario, acción, antes/después y fecha")
def _(c):
    i = c.conf("AL-01"); c.asignar(i["id"])
    c.api("PATCH", f"/api/interrupciones/{i['id']}/hora-estimada", {"hora_estimada": c.t(h=5)}, user="despachador1")
    c.estado(i["id"], "En atención")
    a = c.api("GET", f"/api/auditoria?entidad_id={i['id']}", user="supervisor1").json["items"]
    acc = [x["accion"] for x in a]
    c.check(acc == ["CREAR_INTERRUPCION", "ASIGNAR_CUADRILLA", "CAMBIO_HORA_ESTIMADA", "CAMBIO_ESTADO"], f"{acc}")
    c.check(all(x["usuario"] == "despachador1" and x["fecha"] for x in a), "usuario y fecha en todos")
    c.check(a[3]["antes"] == {"estado": "Confirmada"} and a[3]["despues"] == {"estado": "En atención"}, "antes/después del estado")


@tc("TC-065", "HU-012/CA2", "El reporte de un cliente se audita como 'publico'", "Positivo", "EP",
    "Ninguna", "1. Reportar. 2. Ver auditoría", "40010001", "Registro CREAR_REPORTE con usuario publico")
def _(c):
    r = c.reporte("40010001")
    a = c.api("GET", f"/api/auditoria?entidad_id={r.json['seguimiento']}", user="supervisor1").json["items"]
    c.check(len(a) == 1 and a[0]["usuario"] == "publico", f"{a}")


@tc("TC-066", "HU-012/CA3", "PUT y DELETE no existen para auditoría ni interrupciones", "Seguridad", "Error guessing",
    "Interrupción creada", "1. PUT y DELETE sobre /auditoria y sobre /interrupciones/{id}", "INT-0001", "Todas HTTP 405")
def _(c):
    i = c.conf("AL-01")
    st = [c.api(m, p, {"x": 1}, user="supervisor1").status for m in ("PUT", "DELETE") for p in ("/api/auditoria", f"/api/interrupciones/{i['id']}")]
    c.check(st == [405] * 4, f"HTTP {st}")


@tc("TC-067", "HU-012/CA4", "Solo el supervisor consulta auditoría; filtro por interrupción", "Seguridad", "Tabla de decisión",
    "Dos interrupciones", "1. Supervisor filtra por INT-0001. 2. Despachador consulta", "INT-0001", "Supervisor ve solo INT-0001; despachador HTTP 403")
def _(c):
    a, b = c.conf("AL-01"), c.conf("AL-02")
    s = c.api("GET", f"/api/auditoria?entidad_id={a['id']}", user="supervisor1").json["items"]
    d = c.api("GET", "/api/auditoria", user="despachador1")
    c.check(all(x["entidad_id"] == a["id"] for x in s) and len(s) == 1, f"{len(s)} registros")
    c.check(d.status == 403, f"despachador HTTP {d.status}")


@tc("TC-068", "HU-012/CA5", "Una transición inválida no deja registro", "Negativo", "Transición de estados",
    "Interrupción Confirmada", "1. Intentar Confirmada→Restablecida. 2. Ver auditoría", "AL-01", "HTTP 409 y 1 solo registro (creación)")
def _(c):
    i = c.conf("AL-01")
    r = c.estado(i["id"], "Restablecida")
    a = c.api("GET", f"/api/auditoria?entidad_id={i['id']}", user="supervisor1").json["items"]
    c.check(r.status == 409 and len(a) == 1, f"HTTP {r.status}, registros {len(a)}")


# =============================================================== HU-009 (P3)
def _notifs(c, iid, **kw):
    return c.api("GET", f"/api/notificaciones?interrupcion_id={iid}", user="despachador1").json["items"]


@tc("TC-069", "HU-009/CA1", "Confirmar interrupción notifica a cada suministro", "Positivo", "Flujo E2E",
    "Ninguna", "1. Crear interrupción en AL-01. 2. Listar notificaciones", "AL-01 (10 suministros)",
    "10 notificaciones CONFIRMADA, canal SMS_SIMULADO")
def _(c):
    i = c.conf("AL-01")
    n = _notifs(c, i["id"])
    c.check(len(n) == 10 and all(x["tipo"] == "CONFIRMADA" and x["canal"] == "SMS_SIMULADO" for x in n), f"{len(n)} notificaciones")


@tc("TC-070", "HU-009/CA2", "Cada cambio de estado notifica a todos los suministros", "Positivo", "Flujo E2E",
    "Ninguna", "1. Crear en AL-03, asignar, En atención, Restablecida. 2. Contar", "AL-03 (5 suministros)",
    "5 por cada estado: CONFIRMADA, EN_ATENCION, RESTABLECIDA (15 en total)")
def _(c):
    i = c.conf("AL-03"); c.en_atencion(i["id"]); c.estado(i["id"], "Restablecida")
    n = _notifs(c, i["id"])
    tipos = {t: sum(1 for x in n if x["tipo"] == t) for t in ("CONFIRMADA", "EN_ATENCION", "RESTABLECIDA")}
    c.check(tipos == {"CONFIRMADA": 5, "EN_ATENCION": 5, "RESTABLECIDA": 5} and len(n) == 15, f"{tipos}")


@tc("TC-071", "HU-009/CA3", "Cambiar la hora estimada notifica; repetir el mismo valor no", "Positivo", "Partición de equivalencia",
    "Interrupción Confirmada en AL-03", "1. Cambiar ETA a +5 h. 2. Repetir el mismo valor", "AL-03",
    "5 notificaciones ETA_ACTUALIZADA; la repetición responde cambio false sin notificar")
def _(c):
    i = c.conf("AL-03")
    eta = c.t(h=5)
    r1 = c.api("PATCH", f"/api/interrupciones/{i['id']}/hora-estimada", {"hora_estimada": eta}, user="despachador1")
    r2 = c.api("PATCH", f"/api/interrupciones/{i['id']}/hora-estimada", {"hora_estimada": eta}, user="despachador1")
    n = [x for x in _notifs(c, i["id"]) if x["tipo"] == "ETA_ACTUALIZADA"]
    c.check(r1.json["cambio"] is True and r2.json["cambio"] is False, "cambio true y luego false")
    c.check(len(n) == 5, f"{len(n)} notificaciones ETA_ACTUALIZADA")


@tc("TC-072", "HU-009/CA4", "Una interrupción Probable no notifica; al confirmarse sí", "Positivo", "Transición de estados",
    "Probable en AL-02", "1. Crear Probable. 2. Listar. 3. Confirmar. 4. Listar", "AL-02 (10 suministros)",
    "0 notificaciones en Probable y 10 al confirmar")
def _(c):
    p = c.probable("AL-02")
    a = len(_notifs(c, p))
    c.estado(p, "Confirmada")
    b = len(_notifs(c, p))
    c.check((a, b) == (0, 10), f"{a} y {b}")


@tc("TC-073", "HU-009/CA5", "Suministro sin teléfono queda SIN_TELEFONO y no frena al resto", "Límite", "EP",
    "AL-01 con 40010010 sin teléfono", "1. Crear interrupción en AL-01. 2. Revisar estados", "40010010",
    "9 REGISTRADA y 1 SIN_TELEFONO")
def _(c):
    i = c.conf("AL-01")
    n = _notifs(c, i["id"])
    sin = [x for x in n if x["estado"] == "SIN_TELEFONO"]
    c.check(len(n) == 10 and len(sin) == 1 and sin[0]["suministro"] == "40010010", f"{len(n)} notificaciones, SIN_TELEFONO: {[x['suministro'] for x in sin]}")


@tc("TC-074", "HU-009/CA6", "Hora estimada inválida o en estado/tipo no permitido", "Negativo", "Tabla de decisión",
    "Confirmada, Probable y Programada", "1. ETA pasada. 2. ETA +25 h. 3. ETA en Probable. 4. ETA en programada", "varios",
    "422, 422, 409 ESTADO_INVALIDO y 409 OPERACION_NO_PERMITIDA")
def _(c):
    i = c.conf("AL-01")
    p = c.probable("AL-02")
    pr = _prog(c, c.t(h=72), c.t(h=76), alim="AL-03").json["id"]
    f = lambda iid, h: c.api("PATCH", f"/api/interrupciones/{iid}/hora-estimada", {"hora_estimada": c.t(h=h)}, user="despachador1")
    r = [f(i["id"], -1), f(i["id"], 25), f(p, 3), f(pr, 3)]
    cods = [x.status for x in r]
    c.check(cods == [422, 422, 409, 409], f"HTTP {cods}")
    c.check(r[2].json["error"]["codigo"] == "ESTADO_INVALIDO" and r[3].json["error"]["codigo"] == "OPERACION_NO_PERMITIDA", "códigos de error")


# =============================================================== HU-010 (P4)
@tc("TC-075", "HU-010/CA1", "Indicadores con dos interrupciones activas", "Positivo", "EP",
    "Interrupciones activas en AL-01 (10) y AL-03 (5)", "1. Crear ambas. 2. GET indicadores", "15 suministros",
    "activas 2, clientes_afectados_activos 15")
def _(c):
    c.conf("AL-01"); c.conf("AL-03")
    r = c.api("GET", "/api/indicadores", user="supervisor1").json
    c.check(r["activas"] == 2 and r["clientes_afectados_activos"] == 15, f"{r}")


@tc("TC-076", "HU-010/CA2", "Sin cerradas: promedio nulo y 0 compensables", "Límite", "EP",
    "Sin interrupciones cerradas", "1. GET indicadores", "ninguna", "duracion_promedio_min null, compensables 0")
def _(c):
    r = c.api("GET", "/api/indicadores", user="supervisor1").json
    c.check(r["duracion_promedio_min"] is None and r["compensables"] == 0, f"{r}")


@tc("TC-077", "HU-010/CA3", "Promedio de duraciones de 60 y 180 minutos", "Positivo", "EP",
    "Dos interrupciones cerradas", "1. Cerrar una de 60 min y otra de 180 min. 2. GET indicadores", "60 y 180",
    "duracion_promedio_min 120 y 0 compensables")
def _(c):
    for alim, h in (("AL-01", -1), ("AL-02", -3)):
        i = c.conf(alim, inicio=c.t(h=h)); c.en_atencion(i["id"], "CU-01"); c.estado(i["id"], "Restablecida"); c.estado(i["id"], "Cerrada")
    r = c.api("GET", "/api/indicadores", user="supervisor1").json
    c.check(r["duracion_promedio_min"] == 120 and r["compensables"] == 0, f"{r}")


@tc("TC-078", "HU-010/CA4", "Despachador y operador no ven indicadores", "Seguridad", "Tabla de decisión",
    "Logins de los roles", "1. GET indicadores con despachador. 2. Con operador", "roles", "Ambos HTTP 403")
def _(c):
    st = [c.api("GET", "/api/indicadores", user=u).status for u in ("despachador1", "operador1")]
    c.check(st == [403, 403], f"HTTP {st}")


# =============================================================== No funcionales
@tc("TC-079", "RNF-001", "50 consultas públicas simultáneas responden en menos de 2 s", "No funcional", "Carga",
    "Ninguna", "1. Lanzar 50 consultas simultáneas a /suministros/40010001/estado. 2. Medir p95", "50 hilos",
    "Todas HTTP 200 y p95 < 2000 ms", prio="P3")
def _(c):
    c.caso["_t"] = time.perf_counter()
    rs = c.par([lambda: c.api("GET", "/api/suministros/40010001/estado") for _i in range(50)])
    ms = sorted(x["ms"] for x in c.calls)
    p95 = ms[int(len(ms) * 0.95) - 1]
    c.check(all(r.status == 200 for r in rs), "50 respuestas HTTP 200")
    c.check(p95 < 2000, f"p95 = {p95} ms (máx {ms[-1]} ms)")


@tc("TC-080", "RNF-004", "Errores con formato uniforme y sin trazas internas", "No funcional", "Error guessing",
    "Ninguna", "1. Cuerpo JSON inválido. 2. Ruta inexistente. 3. Método no permitido", "'{no json' ; /api/nada ; PUT",
    "Todas con {error:{codigo,mensaje}} y sin 'Traceback'", prio="P4")
def _(c):
    rs = [c.api("POST", "/api/reportes", raw="{no json"), c.api("GET", "/api/nada"), c.api("PUT", "/api/reportes", {"a": 1})]
    for r in rs:
        c.check(set(r.json.get("error", {})) == {"codigo", "mensaje"} and "Traceback" not in r.text, f"HTTP {r.status} {r.json}")


# =============================================================== UI (Playwright)
def _ui(c, fn):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 900, "height": 760})
        pg.goto(BASE + "/portal")
        try:
            fn(pg)
        finally:
            pg.screenshot(path=c.caso["_shot"])
            b.close()


@tc("TC-081", "HU-002/CA1", "UI: consultar suministro sin corte", "UI", "Flujo E2E",
    "Portal público disponible", "1. Abrir el portal. 2. Escribir 40010001. 3. Consultar", "40010001",
    "El portal muestra CON_SERVICIO", prio="P2")
def _(c):
    def f(pg):
        pg.fill("#c-sum", "40010001"); pg.click("#c-btn")
        pg.wait_for_function("document.getElementById('c-out').textContent.length>0")
        txt = pg.inner_text("#c-out")
        c.check("CON_SERVICIO" in txt, f"portal muestra: {" ".join(txt.split())[:110]}")
    _ui(c, f)


@tc("TC-082", "HU-001/CA1", "UI: enviar un reporte desde el portal", "UI", "Flujo E2E",
    "Portal público disponible", "1. Completar suministro y teléfono. 2. Enviar", "40010002 / 987654321",
    "El portal muestra un seguimiento R-nnnnnn", prio="P2")
def _(c):
    def f(pg):
        pg.fill("#r-sum", "40010002"); pg.fill("#r-tel", "987654321"); pg.click("#r-btn")
        pg.wait_for_function("document.getElementById('r-out').textContent.length>0")
        txt = pg.inner_text("#r-out")
        import re
        c.check(re.search(r"R-\d{6}", txt) is not None, f"portal muestra seguimiento: {" ".join(txt.split())[:110]}")
    _ui(c, f)


@tc("TC-083", "HU-001/CA3", "UI: el portal informa error ante un suministro inválido", "UI", "EP",
    "Portal público disponible", "1. Escribir 1234 como suministro. 2. Consultar", "1234",
    "El portal muestra el error 422 FORMATO_INVALIDO", prio="P2")
def _(c):
    def f(pg):
        pg.fill("#c-sum", "1234"); pg.click("#c-btn")
        pg.wait_for_function("document.getElementById('c-out').textContent.length>0")
        txt = pg.inner_text("#c-out")
        c.check("422" in txt and "FORMATO_INVALIDO" in txt, f"portal muestra: {" ".join(txt.split())[:110]}")
    _ui(c, f)


# =============================================================== Panel interno (Playwright) — HU-003/004/006/007/008/009/010/011/012 vía interfaz web
from datetime import datetime as _dt, timezone as _tz

_LIMA = _tz(timedelta(hours=-5))
_clima = lambda h: (_dt.now(_LIMA) + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M")


def _panel(c, fn, ancho=1000, alto=1100, ruta="/panel"):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": ancho, "height": alto})
        pg.goto(BASE + ruta)
        try:
            fn(pg)
        finally:
            pg.screenshot(path=c.caso["_shot"], full_page=True)
            b.close()


def _accion(pg, selector):
    """Hace clic y espera a que el panel muestre el resultado de la llamada."""
    pg.evaluate("document.getElementById('msg').textContent=''")
    pg.click(selector)
    pg.wait_for_function("document.getElementById('msg').textContent.length>0")
    return pg.inner_text("#msg")


def _login(pg, user, clave=None):
    pg.fill("#l-user", user); pg.fill("#l-pass", clave or CLAVE)
    return _accion(pg, "#l-btn")


def _visibles(pg):
    ids = ("sec-login", "sec-sesion", "sec-reporte", "sec-lista", "sec-crear", "sec-gestion", "sec-notif", "sec-sup")
    return {i: pg.is_visible("#" + i) for i in ids}


def _crear_nopro(pg, alim="AL-01", h=2):
    pg.select_option("#n-tipo", "NO_PROGRAMADA"); pg.fill("#n-alim", alim)
    pg.select_option("#n-causa", "FALLA_EQUIPO"); pg.fill("#n-fin", _clima(h))
    return _accion(pg, "#n-btn")


@tc("TC-084", "HU-011/CA1 (UI)", "UI: el despachador inicia sesión y ve solo sus secciones", "UI", "Flujo E2E",
    "Panel disponible; usuario despachador1", "1. Abrir /panel. 2. Ingresar despachador1 y su clave. 3. Revisar secciones visibles",
    "despachador1 / (clave de prueba)", "Muestra el rol despachador, la gestión de interrupciones y las notificaciones; no muestra supervisión", prio="P1")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); v = _visibles(pg)
        c.check(pg.inner_text("#s-rol") == "despachador", "rol mostrado: despachador")
        c.check(v["sec-crear"] and v["sec-gestion"] and v["sec-notif"] and v["sec-lista"], "ve crear, gestionar, notificaciones y lista")
        c.check(not v["sec-sup"] and not v["sec-login"], "no ve supervisión ni el formulario de login")
    _panel(c, f)


@tc("TC-085", "HU-011/CA2 (UI)", "UI: clave incorrecta no inicia sesión y muestra el error", "UI", "EP",
    "Panel disponible", "1. Ingresar despachador1 con clave errónea", "despachador1 / Clave#Mala1",
    "Muestra 401 CREDENCIALES_INVALIDAS y sigue en la pantalla de ingreso", prio="P1")
def _(c):
    def f(pg):
        m = _login(pg, "despachador1", "Clave#Mala1")
        c.check("401" in m and "CREDENCIALES_INVALIDAS" in m, f"panel muestra: {" ".join(m.split())[:110]}")
        c.check(pg.is_visible("#sec-login") and not pg.is_visible("#sec-sesion"), "permanece en el ingreso")
    _panel(c, f)


@tc("TC-086", "HU-011/CA3 (UI)", "UI: cinco intentos fallidos bloquean la cuenta", "UI", "Transición de estados",
    "Cuenta sin fallos previos", "1. Cinco ingresos con clave errónea. 2. Ingresar con la clave correcta", "supervisor1",
    "El sexto ingreso, aun con la clave correcta, muestra 423 CUENTA_BLOQUEADA", prio="P1")
def _(c):
    def f(pg):
        for _i in range(5):
            _login(pg, "supervisor1", "Clave#Mala1")
        m = _login(pg, "supervisor1")
        c.check("423" in m and "CUENTA_BLOQUEADA" in m, f"panel muestra: {" ".join(m.split())[:110]}")
        c.check(not pg.is_visible("#sec-sesion"), "no se abre la sesión")
    _panel(c, f)


@tc("TC-087", "HU-011/CA5 (UI)", "UI: el operador solo ve la lista de interrupciones", "UI", "Tabla de decisión",
    "Usuario operador1", "1. Ingresar operador1. 2. Revisar secciones visibles", "operador1",
    "Solo ve la lista; no ve registrar, gestionar, notificaciones ni supervisión", prio="P1")
def _(c):
    def f(pg):
        _login(pg, "operador1"); v = _visibles(pg)
        c.check(v["sec-lista"], "ve la lista")
        c.check(not any(v[k] for k in ("sec-crear", "sec-gestion", "sec-notif", "sec-sup")), f"secciones ocultas: {v}")
    _panel(c, f)


@tc("TC-088", "HU-011/CA6 (UI)", "UI: el supervisor ve todo y cerrar sesión devuelve al ingreso", "UI", "Flujo E2E",
    "Usuario supervisor1", "1. Ingresar supervisor1. 2. Revisar secciones. 3. Cerrar sesión", "supervisor1",
    "Ve las 5 secciones de trabajo; al salir, solo queda el ingreso y la tabla se vacía", prio="P2")
def _(c):
    def f(pg):
        _login(pg, "supervisor1"); v = _visibles(pg)
        c.check(all(v[k] for k in ("sec-lista", "sec-crear", "sec-gestion", "sec-notif", "sec-sup")), "ve todas las secciones")
        pg.click("#s-salir")
        v = _visibles(pg)
        c.check(v["sec-login"] and not any(v[k] for k in ("sec-lista", "sec-crear", "sec-gestion", "sec-notif", "sec-sup")), "tras salir solo ve el ingreso")
        c.check(pg.locator("#tbody tr").count() == 0, "la tabla queda vacía")
    _panel(c, f)


@tc("TC-089", "HU-003/CA1 (UI)", "UI: el despachador registra una interrupción no programada", "UI", "Flujo E2E",
    "Sesión de despachador; AL-01 sin interrupción activa", "1. Elegir NO_PROGRAMADA, AL-01, FALLA_EQUIPO, hora estimada en 2 h. 2. Registrar",
    "AL-01 / FALLA_EQUIPO / ahora + 2 h", "Muestra HTTP 201 y la tabla lista INT-0001 en estado Confirmada", prio="P2")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); m = _crear_nopro(pg)
        c.check(m.startswith("201"), f"panel muestra: {" ".join(m.split())[:110]}")
        fila = pg.locator("#tbody tr").first.inner_text()
        c.check("INT-0001" in fila and "Confirmada" in fila and "AL-01" in fila, f"fila: {' '.join(fila.split())}")
    _panel(c, f)


@tc("TC-090", "HU-003/CA3 (UI)", "UI: hora estimada en el pasado es rechazada", "UI", "BVA",
    "Sesión de despachador", "1. Registrar no programada con hora estimada 1 h antes de ahora", "AL-01 / ahora - 1 h",
    "Muestra 422 HORA_ESTIMADA_INVALIDA y la tabla sigue vacía", prio="P2")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); m = _crear_nopro(pg, h=-1)
        c.check("422" in m and "HORA_ESTIMADA_INVALIDA" in m, f"panel muestra: {" ".join(m.split())[:110]}")
        c.check(pg.locator("#tbody tr").count() == 0, "no se crea ninguna fila")
    _panel(c, f)


@tc("TC-091", "HU-004/CA1-CA2 (UI)", "UI: programar con 47 h es rechazado y con 49 h es aceptado", "UI", "BVA",
    "Sesión de despachador", "1. Programada AL-02 inicio +47 h fin +51 h. 2. Programada AL-02 inicio +49 h fin +53 h", "+47 h / +49 h",
    "Primero 422 ANTICIPACION_INSUFICIENTE; luego 201 y una fila PROGRAMADA", prio="P3")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); pg.select_option("#n-tipo", "PROGRAMADA"); pg.fill("#n-alim", "AL-02")
        pg.fill("#n-inicio", _clima(47)); pg.fill("#n-fin", _clima(51)); m1 = _accion(pg, "#n-btn")
        c.check("422" in m1 and "ANTICIPACION_INSUFICIENTE" in m1, f"con 47 h: {" ".join(m1.split())[:110]}")
        pg.fill("#n-inicio", _clima(49)); pg.fill("#n-fin", _clima(53)); m2 = _accion(pg, "#n-btn")
        c.check(m2.startswith("201"), f"con 49 h: {" ".join(m2.split())[:110]}")
        c.check("PROGRAMADA" in pg.locator("#tbody tr").first.inner_text(), "la tabla lista la programada")
    _panel(c, f)


@tc("TC-092", "HU-006/007/008 (UI)", "UI: ciclo completo de una interrupción desde el panel", "UI", "Flujo E2E",
    "Sesión de despachador", "1. Registrar. 2. Asignar CU-01. 3. En atención. 4. Restablecida. 5. Cerrada", "AL-01 / CU-01",
    "La fila pasa por Confirmada, En atención, Restablecida y Cerrada con cuadrilla CU-01 y duración numérica", prio="P1")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); _crear_nopro(pg); pg.fill("#g-id", "INT-0001")
        pg.select_option("#g-cuad", "CU-01"); m = _accion(pg, "#g-asignar")
        c.check(m.startswith("200"), f"asignar: {" ".join(m.split())[:110]}")
        for est in ("En atención", "Restablecida", "Cerrada"):
            pg.select_option("#g-estado", est); m = _accion(pg, "#g-cambiar")
            c.check(m.startswith("200"), f"{est}: {" ".join(m.split())[:110]}")
        fila = " ".join(pg.locator("#tbody tr").first.inner_text().split())
        c.check("Cerrada" in fila and "CU-01" in fila, f"fila final: {fila}")
        c.check(pg.locator("#tbody tr").first.locator("td").nth(6).inner_text().strip() not in ("-", ""), "muestra la duración medida")
    _panel(c, f)


@tc("TC-093", "HU-007/CA3 (UI)", "UI: pasar a En atención sin cuadrilla es rechazado", "UI", "Tabla de decisión",
    "Interrupción Confirmada sin cuadrilla", "1. Registrar. 2. Cambiar a En atención sin asignar cuadrilla", "INT-0001",
    "Muestra 409 SIN_CUADRILLA y la fila sigue en Confirmada", prio="P1")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); _crear_nopro(pg); pg.fill("#g-id", "INT-0001")
        pg.select_option("#g-estado", "En atención"); m = _accion(pg, "#g-cambiar")
        c.check("409" in m and "SIN_CUADRILLA" in m, f"panel muestra: {" ".join(m.split())[:110]}")
        c.check("Confirmada" in pg.locator("#tbody tr").first.inner_text(), "la fila sigue Confirmada")
    _panel(c, f)


@tc("TC-094", "HU-007/CA5 (UI)", "UI: cancelar exige motivo", "UI", "Tabla de decisión",
    "Interrupción Confirmada", "1. Cancelar sin motivo. 2. Cancelar con motivo 'Falsa alarma confirmada'", "INT-0001",
    "Primero 422 MOTIVO_OBLIGATORIO; luego 200 y la fila queda Cancelada", prio="P1")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); _crear_nopro(pg); pg.fill("#g-id", "INT-0001"); pg.select_option("#g-estado", "Cancelada")
        m1 = _accion(pg, "#g-cambiar")
        c.check("422" in m1 and "MOTIVO_OBLIGATORIO" in m1, f"sin motivo: {" ".join(m1.split())[:110]}")
        pg.fill("#g-motivo", "Falsa alarma confirmada"); m2 = _accion(pg, "#g-cambiar")
        c.check(m2.startswith("200"), f"con motivo: {" ".join(m2.split())[:110]}")
        c.check("Cancelada" in pg.locator("#tbody tr").first.inner_text(), "la fila queda Cancelada")
    _panel(c, f)


@tc("TC-095", "HU-009/CA1 (UI)", "UI: el despachador ve las notificaciones generadas", "UI", "Flujo E2E",
    "Sesión de despachador; AL-01 con 10 suministros", "1. Registrar interrupción en AL-01. 2. Ver notificaciones", "AL-01",
    "El panel muestra una lista con total mayor que 0", prio="P3")
def _(c):
    def f(pg):
        import re
        _login(pg, "despachador1"); _crear_nopro(pg); pg.click("#no-btn")
        pg.wait_for_function("document.getElementById('no-out').textContent.length>0")
        t = pg.inner_text("#no-out"); n = int(re.search(r"total (\d+)", t).group(1))
        c.check(t.startswith("200") and n > 0, f"panel muestra: {" ".join(t.split())[:110]}")
    _panel(c, f)


@tc("TC-096", "HU-010/CA1; HU-012/CA1 (UI)", "UI: el supervisor ve indicadores y auditoría", "UI", "Flujo E2E",
    "Sesión de supervisor; una interrupción registrada", "1. Registrar. 2. Ver indicadores. 3. Ver auditoría", "AL-01",
    "Indicadores con 1 activa; auditoría con total mayor que 0", prio="P4")
def _(c):
    def f(pg):
        import re
        _login(pg, "supervisor1"); _crear_nopro(pg)
        pg.click("#i-btn"); pg.wait_for_function("document.getElementById('sup-out').textContent.length>0")
        t1 = pg.inner_text("#sup-out")
        c.check(t1.startswith("200") and '"activas": 1' in t1, f"indicadores: {' '.join(t1.split())[:80]}")
        pg.evaluate("document.getElementById('sup-out').textContent=''"); pg.click("#a-btn")
        pg.wait_for_function("document.getElementById('sup-out').textContent.length>0")
        t2 = pg.inner_text("#sup-out"); n = int(re.search(r"total (\d+)", t2).group(1))
        c.check(n > 0, f"auditoría: total {n}")
    _panel(c, f)


@tc("TC-097", "HU-011/CA5 (UI)", "UI/seguridad: el operador no puede registrar aunque fuerce la pantalla", "UI", "Seguridad",
    "Sesión de operador", "1. Ingresar operador1. 2. Mostrar por consola la sección de registro. 3. Registrar una interrupción", "operador1 / AL-01",
    "El servidor responde 403 SIN_PERMISO y no se crea la interrupción", prio="P1")
def _(c):
    def f(pg):
        _login(pg, "operador1")
        pg.evaluate("document.getElementById('sec-crear').classList.remove('hide')")
        m = _crear_nopro(pg)
        c.check("403" in m and "SIN_PERMISO" in m, f"panel muestra: {" ".join(m.split())[:110]}")
        c.check(pg.locator("#tbody tr").count() == 0, "no se crea ninguna interrupción")
    _panel(c, f)


# =============================================================== CICLO 2 — regresión de los defectos corregidos (reprueba)
def _mas(base, **kw):
    from datetime import datetime
    return (datetime.fromisoformat(base) + timedelta(**kw)).isoformat()


@tc("TC-098", "HU-001/CA4; HU-008/CA5 (reprueba FIND-01)", "Un cliente puede reportar de nuevo después de Restablecida", "Positivo", "Flujo E2E",
    "Interrupción activa en AL-01 con el reporte de 40010001 vinculado", "1. Reportar 40010001. 2. Asignar, En atención y Restablecida. 3. Reportar de nuevo 40010001",
    "40010001 / 987654321", "El segundo reporte responde HTTP 201, duplicado=false y un seguimiento nuevo", prio="P1")
def _(c):
    i = c.conf("AL-01"); r1 = c.reporte("40010001")
    c.en_atencion(i["id"]); c.estado(i["id"], "Restablecida")
    r2 = c.reporte("40010001")
    c.check(r2.status == 201 and r2.json["duplicado"] is False, f"HTTP {r2.status}, duplicado={r2.json.get('duplicado')}")
    c.check(r2.json["seguimiento"] != r1.json["seguimiento"], f"seguimiento nuevo {r2.json['seguimiento']} (antes {r1.json['seguimiento']})")


@tc("TC-099", "HU-005/CA2 (reprueba FIND-02)", "Un reporte sin agrupar vence y no bloquea ni impide agrupar", "Positivo", "EP",
    "Sin interrupciones en AL-02", "1. Reportar 40020001 en T0. 2. 24 h después reportar 40020002 y 40020003. 3. Reportar de nuevo 40020001",
    "40020001, 40020002, 40020003", "El re-reporte responde 201 (no duplicado) y se crea 1 interrupción Probable", prio="P1")
def _(c):
    c.reporte("40020001", now=T0)
    t1 = _mas(T0, hours=24)
    c.reporte("40020002", now=t1); c.reporte("40020003", now=t1)
    r = c.reporte("40020001", now=t1)
    c.check(r.status == 201 and r.json["duplicado"] is False, f"re-reporte HTTP {r.status}, duplicado={r.json.get('duplicado')}")
    n = c.api("GET", "/api/interrupciones", user="despachador1", now=t1).json["total"]
    c.check(n == 1, f"interrupciones creadas: {n}")


@tc("TC-100", "HU-005/CA2 (reprueba FIND-02)", "Vencimiento del reporte: 30 min sigue duplicado y 31 min ya no", "Límite", "BVA",
    "Reporte Abierto de 40020001 en T0", "1. Reportar 40020001 en T0+30 min. 2. Reportar 40020001 en T0+31 min", "T0+30 min / T0+31 min",
    "A 30 min HTTP 200 duplicado=true; a 31 min HTTP 201 duplicado=false", prio="P1")
def _(c):
    c.reporte("40020001", now=T0)
    a = c.reporte("40020001", now=_mas(T0, minutes=30))
    c.check(a.status == 200 and a.json["duplicado"] is True, f"a 30 min: HTTP {a.status}, duplicado={a.json.get('duplicado')}")
    b = c.reporte("40020001", now=_mas(T0, minutes=31))
    c.check(b.status == 201 and b.json["duplicado"] is False, f"a 31 min: HTTP {b.status}, duplicado={b.json.get('duplicado')}")


@tc("TC-101", "HU-004/CA5; HU-007/CA4 (reprueba FIND-03)", "Una programada no pasa a En atención antes de su inicio", "Límite", "BVA",
    "Programada AL-01 inicio T0+72 h, fin T0+76 h creada en T0 con cuadrilla CU-01", "1. En atención en inicio − 1 min. 2. En atención en el inicio exacto. 3. Restablecida a las T0+76 h",
    "inicio = T0+72 h", "Primero HTTP 409 AUN_NO_INICIA; luego 200; al restablecer duracion_min 240 y compensable=false", prio="P1")
def _(c):
    p = c.api("POST", "/api/interrupciones", {"tipo": "PROGRAMADA", "alimentador": "AL-01", "inicio": _mas(T0, hours=72), "fin": _mas(T0, hours=76)}, user="despachador1", now=T0).json
    c.api("POST", f"/api/interrupciones/{p['id']}/cuadrilla", {"cuadrilla_id": "CU-01"}, user="despachador1", now=T0)
    a = c.api("PATCH", f"/api/interrupciones/{p['id']}/estado", {"estado": "En atención"}, user="despachador1", now=_mas(T0, hours=72, minutes=-1))
    c.check(a.status == 409 and a.json["error"]["codigo"] == "AUN_NO_INICIA", f"inicio − 1 min: HTTP {a.status}")
    b = c.api("PATCH", f"/api/interrupciones/{p['id']}/estado", {"estado": "En atención"}, user="despachador1", now=_mas(T0, hours=72))
    c.check(b.status == 200, f"en el inicio exacto: HTTP {b.status}")
    r = c.api("PATCH", f"/api/interrupciones/{p['id']}/estado", {"estado": "Restablecida"}, user="despachador1", now=_mas(T0, hours=76))
    c.check(r.status == 200 and r.json["duracion_min"] == 240 and r.json["compensable"] is False, f"restablecer: HTTP {r.status}, duracion_min={r.json.get('duracion_min')}")


@tc("TC-102", "HU-011/CA3 (reprueba FIND-05)", "Un usuario inexistente se bloquea igual que uno existente", "Seguridad", "EP",
    "Ninguna", "1. Cinco logins de fantasma con clave errónea. 2. Sexto login", "fantasma / Clave#Mala1",
    "Los 5 primeros HTTP 401 y el sexto HTTP 423 CUENTA_BLOQUEADA, igual que para un usuario existente", prio="P1")
def _(c):
    st = [c.api("POST", "/api/auth/login", {"usuario": "fantasma", "clave": "Clave#Mala1"}).status for _i in range(5)]
    c.check(st == [401] * 5, f"5 fallos: {st}")
    r = c.api("POST", "/api/auth/login", {"usuario": "fantasma", "clave": "Clave#Mala1"})
    c.check(r.status == 423 and r.json["error"]["codigo"] == "CUENTA_BLOQUEADA", f"sexto intento HTTP {r.status}")


@tc("TC-103", "HU-011/CA3 (reprueba FIND-08)", "El bloqueo de cuenta revoca los tokens ya emitidos", "Seguridad", "Transición de estados",
    "Despachador con sesión iniciada", "1. Iniciar sesión y guardar el token. 2. Cinco logins fallidos. 3. Usar el token anterior", "despachador1",
    "El token anterior responde HTTP 401 NO_AUTENTICADO", prio="P1")
def _(c):
    tok = c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": CLAVE}).json["token"]
    ok = c.api("GET", "/api/interrupciones", token=tok)
    c.check(ok.status == 200, f"antes del bloqueo: HTTP {ok.status}")
    for _i in range(5):
        c.api("POST", "/api/auth/login", {"usuario": "despachador1", "clave": "Clave#Mala1"})
    r = c.api("GET", "/api/interrupciones", token=tok)
    c.check(r.status == 401, f"token anterior tras el bloqueo: HTTP {r.status}")


@tc("TC-104", "HU-001/CA3 (reprueba FIND-10)", "Un teléfono con dígitos no latinos es rechazado", "Negativo", "EP",
    "Ninguna", "1. Reportar con teléfono escrito en dígitos arábigo-índicos", "9 seguido de 8 dígitos arábigo-índicos",
    "HTTP 422 FORMATO_INVALIDO", prio="P2")
def _(c):
    tel = "9" + "".join(chr(0x0660 + int(d)) for d in "87654321")
    r = c.reporte("40010001", tel=tel)
    c.check(r.status == 422 and r.json["error"]["codigo"] == "FORMATO_INVALIDO", f"HTTP {r.status}")


@tc("TC-105", "HU-002/CA3 (reprueba FIND-11)", "Un suministro con dígitos de ancho completo es rechazado con 422", "Negativo", "EP",
    "Ninguna", "1. Consultar el suministro escrito con dígitos de ancho completo", "４００１０００１",
    "HTTP 422 FORMATO_INVALIDO (antes 404)", prio="P2")
def _(c):
    r = c.api("GET", "/api/suministros/４００１０００１/estado")
    c.check(r.status == 422 and r.json["error"]["codigo"] == "FORMATO_INVALIDO", f"HTTP {r.status}")


@tc("TC-106", "RNF-004 (reprueba FIND-12)", "El cuerpo máximo es de 16 KB: 16.384 bytes pasa y 16.385 es rechazado", "Límite", "BVA",
    "Ninguna", "1. POST /api/reportes con un cuerpo de 16.384 bytes. 2. Con 16.385 bytes", "JSON de 16.384 y 16.385 bytes",
    "El primero llega a la validación (HTTP 422); el segundo HTTP 413 CUERPO_DEMASIADO_GRANDE con formato uniforme", prio="P3")
def _(c):
    mk = lambda n: '{"a":"' + "x" * (n - 8) + '"}'
    a = c.api("POST", "/api/reportes", raw=mk(16384))
    c.check(a.status == 422, f"16.384 bytes: HTTP {a.status}")
    b = c.api("POST", "/api/reportes", raw=mk(16385))
    c.check(b.status == 413 and set(b.json["error"]) == {"codigo", "mensaje"} and b.json["error"]["codigo"] == "CUERPO_DEMASIADO_GRANDE", f"16.385 bytes: HTTP {b.status}")


@tc("TC-107", "HU-011/CA4 (UI, reprueba FIND-11 del panel)", "UI: al vencer la sesión el panel avisa y vuelve al ingreso", "UI", "Flujo E2E",
    "Sesión de despachador abierta", "1. Ingresar. 2. Vence el token. 3. Pulsar Actualizar lista", "despachador1",
    "Muestra «Su sesión venció. Ingrese nuevamente.» y solo queda el ingreso", prio="P2")
def _(c):
    import requests

    def f(pg):
        _login(pg, "despachador1")
        requests.post(BASE + "/api/_test/expirar-tokens")
        pg.click("#f-btn"); pg.wait_for_selector("#aviso:not(.hide)")
        c.check("venció" in pg.inner_text("#aviso"), f"aviso: {pg.inner_text('#aviso')}")
        c.check(pg.is_visible("#sec-login") and not pg.is_visible("#sec-sesion"), "vuelve al ingreso")
    _panel(c, f)


@tc("TC-108", "HU-003/CA1 (UI, reprueba FIND-12 del panel)", "UI: el doble clic en Registrar crea una sola interrupción y muestra 201", "UI", "Concurrencia",
    "Sesión de despachador; AL-01 libre", "1. Completar el formulario. 2. Doble clic en Registrar", "AL-01 / FALLA_EQUIPO / ahora + 2 h",
    "Una sola fila y el panel muestra HTTP 201", prio="P2")
def _(c):
    def f(pg):
        _login(pg, "despachador1")
        pg.select_option("#n-tipo", "NO_PROGRAMADA"); pg.fill("#n-alim", "AL-01"); pg.select_option("#n-causa", "FALLA_EQUIPO"); pg.fill("#n-fin", _clima(2))
        pg.dblclick("#n-btn"); pg.wait_for_timeout(900)
        m = " ".join(pg.inner_text("#msg").split())
        c.check(m.startswith("201"), f"el panel muestra: {m[:60]}")
        c.check(pg.locator("#tbody tr").count() == 1, "una sola interrupción en la lista")
    _panel(c, f)


@tc("TC-109", "HU-011/CA1 (UI, reprueba FIND-13)", "UI: recargar la página conserva la sesión", "UI", "Flujo E2E",
    "Sesión de supervisor abierta", "1. Ingresar supervisor1. 2. Recargar la página", "supervisor1",
    "Sigue la sesión con el rol supervisor y la lista cargada", prio="P3")
def _(c):
    def f(pg):
        _login(pg, "supervisor1"); pg.reload(); pg.wait_for_selector("#sec-sesion:not(.hide)")
        c.check(pg.inner_text("#s-rol") == "supervisor" and not pg.is_visible("#sec-login"), "sesión y rol conservados")
    _panel(c, f)


@tc("TC-110", "HU-011/CA1 (UI, reprueba FIND-14)", "UI: la tecla Enter inicia sesión", "UI", "EP",
    "Panel disponible", "1. Escribir usuario y clave. 2. Pulsar Enter", "despachador1", "Se abre la sesión", prio="P3")
def _(c):
    def f(pg):
        pg.fill("#l-user", "despachador1"); pg.fill("#l-pass", CLAVE); pg.press("#l-pass", "Enter")
        pg.wait_for_selector("#sec-sesion:not(.hide)", timeout=3000)
        c.check(pg.inner_text("#s-rol") == "despachador", "sesión abierta con Enter")
    _panel(c, f)


@tc("TC-111", "Panel (UI, reprueba FIND-15)", "UI: en pantalla de 375 px no hay desplazamiento horizontal de la página", "UI", "EP",
    "Sesión de despachador en pantalla de celular", "1. Ingresar con ventana de 375 px. 2. Registrar una interrupción", "375 × 800 px",
    "El ancho del contenido no supera el de la pantalla", prio="P3")
def _(c):
    def f(pg):
        _login(pg, "despachador1")
        pg.select_option("#n-tipo", "NO_PROGRAMADA"); pg.fill("#n-alim", "AL-01"); pg.fill("#n-fin", _clima(2)); _accion(pg, "#n-btn")
        sw, iw = pg.evaluate("document.documentElement.scrollWidth"), pg.evaluate("window.innerWidth")
        c.check(sw <= iw, f"ancho del contenido {sw} px frente a pantalla de {iw} px")
    _panel(c, f, ancho=375, alto=800)


@tc("TC-112", "HU-007/CA1; HU-006/CA1 (UI)", "UI: el detalle de la interrupción y el estado de las cuadrillas", "UI", "Flujo E2E",
    "Sesión de despachador; una interrupción con CU-01 asignada", "1. Registrar y asignar CU-01. 2. Clic en la fila. 3. Ver cuadrillas", "INT-0001 / CU-01",
    "El detalle muestra INT-0001 y su cuadrilla; la lista de cuadrillas muestra CU-01: Asignada", prio="P2")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); _crear_nopro(pg); pg.fill("#g-id", "INT-0001"); pg.select_option("#g-cuad", "CU-01"); _accion(pg, "#g-asignar")
        pg.click("#tbody tr"); pg.wait_for_selector("#d-out:not(.hide)")
        d = pg.inner_text("#d-out")
        c.check("INT-0001" in d and "CU-01" in d, "detalle con INT-0001 y CU-01")
        pg.click("#cu-btn"); pg.wait_for_function("document.getElementById('cu-out').textContent.length>0")
        c.check("CU-01: Asignada" in pg.inner_text("#cu-out"), f"cuadrillas: {' | '.join(pg.inner_text('#cu-out').splitlines())}")
    _panel(c, f)


@tc("TC-113", "HU-007/CA1 (UI)", "UI: filtrar la lista por alimentador", "UI", "EP",
    "Sesión de despachador; interrupciones en AL-01 y AL-02", "1. Registrar en AL-01 y AL-02. 2. Filtrar por AL-02", "AL-02",
    "La tabla muestra solo la interrupción de AL-02", prio="P3")
def _(c):
    def f(pg):
        _login(pg, "despachador1"); _crear_nopro(pg, "AL-01"); _crear_nopro(pg, "AL-02")
        c.check(pg.locator("#tbody tr").count() == 2, "dos interrupciones en la lista")
        pg.fill("#f-alim", "AL-02"); pg.click("#f-btn"); pg.wait_for_function("document.querySelectorAll('#tbody tr').length===1")
        c.check("AL-02" in pg.locator("#tbody tr").first.inner_text(), "solo AL-02")
    _panel(c, f)


# =============================================================== CICLO 2 — entrada por defecto con inicio de sesión (D-29)
@tc("TC-114", "HU-011/CA1 (UI, D-29)", "UI: la dirección raíz abre el inicio de sesión y no muestra ninguna opción antes de ingresar", "UI", "EP",
    "Sistema recién levantado; sin sesión", "1. Abrir la dirección raíz (/). 2. Revisar qué secciones se ven", "Ruta /",
    "Solo se ve el formulario de inicio de sesión; reportes, lista y gestión permanecen ocultos", prio="P1")
def _(c):
    def f(pg):
        v = _visibles(pg)
        c.check(v["sec-login"] and not any(x for k, x in v.items() if k != "sec-login"), f"secciones visibles: {[k for k, x in v.items() if x]}")
        c.check(not pg.is_visible("#sec-reporte"), "la sección de reporte no se ve sin sesión")
        c.check(pg.locator("#tbody tr").count() == 0, "la tabla no muestra interrupciones")
    _panel(c, f, ruta="/")


@tc("TC-115", "HU-001/CA1 (UI, D-29)", "UI: cualquier perfil ve la sección de reporte y puede reportar un corte; la auditoría registra quién lo hizo", "UI", "Tabla de decisión",
    "Usuarios operador1, despachador1 y supervisor1", "1. Ingresar con cada perfil y revisar que la sección de reporte se vea. 2. Como operador1 reportar el suministro 40030001. 3. Consultar la auditoría como supervisor",
    "operador1 / 40030001 / 987654321", "Los tres perfiles ven la sección; el reporte responde 201 con seguimiento R-000001 y la auditoría lo atribuye a operador1", prio="P1")
def _(c):
    def f(pg):
        for u in ("despachador1", "supervisor1"):
            _login(pg, u); c.check(pg.is_visible("#sec-reporte"), f"{u} ve la sección de reporte")
            pg.click("#s-salir")
        _login(pg, "operador1"); c.check(pg.is_visible("#sec-reporte"), "operador1 ve la sección de reporte")
        pg.fill("#pr-sum", "40030001"); pg.fill("#pr-tel", "987654321"); pg.fill("#pr-desc", "Sin luz desde las 20:00")
        pg.click("#pr-btn"); pg.wait_for_function("document.getElementById('pr-out').textContent.length>0")
        t = pg.inner_text("#pr-out")
        c.check("201" in t and "R-000001" in t, f"respuesta del reporte: {' '.join(t.split())[:100]}")
    _panel(c, f, ruta="/")
    a = c.api("GET", "/api/auditoria?entidad_id=R-000001", user="supervisor1")
    reg = [x for x in (a.json or {}).get("items", []) if x["accion"] == "CREAR_REPORTE"]
    c.check(len(reg) == 1 and reg[0]["usuario"] == "operador1", f"auditoría: {[(x['accion'], x['usuario']) for x in reg]}")


@tc("TC-116", "HU-002/CA1 (UI, D-29)", "UI: dentro de la sesión se consulta el estado de un suministro con y sin corte", "UI", "EP",
    "Sesión de despachador; un corte confirmado en AL-02", "1. Ingresar despachador1. 2. Consultar 40010001 (sin corte). 3. Registrar un corte en AL-02 y consultar 40020001",
    "40010001 / 40020001", "40010001 muestra CON_SERVICIO; 40020001 muestra SIN_SERVICIO", prio="P2")
def _(c):
    def f(pg):
        _login(pg, "despachador1")
        pg.fill("#pc-sum", "40010001"); pg.click("#pc-btn"); pg.wait_for_function("document.getElementById('pc-out').textContent.length>0")
        c.check("CON_SERVICIO" in pg.inner_text("#pc-out"), "40010001 con servicio")
        _crear_nopro(pg, "AL-02")
        pg.fill("#pc-sum", "40020001"); pg.evaluate("document.getElementById('pc-out').textContent=''")
        pg.click("#pc-btn"); pg.wait_for_function("document.getElementById('pc-out').textContent.length>0")
        c.check("SIN_SERVICIO" in pg.inner_text("#pc-out"), "40020001 sin servicio")
    _panel(c, f, ruta="/")
