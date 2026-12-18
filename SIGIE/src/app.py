"""SIGIE - Sistema de Gestión de Interrupciones Eléctricas (sistema simple para pruebas).

Implementa las HU refinadas v2.0 (ver entregables/4_Historias_Usuario_Refinadas_SIGIE.md).
Almacenamiento en memoria. Datos sintéticos.
Con SIGIE_ENV=test se habilitan ganchos de prueba: /api/_test/reset, /api/_test/expirar-tokens
y la cabecera X-Test-Now (reloj controlado).
"""
import os
import re
import secrets
import threading
from datetime import datetime, timedelta, timezone

from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # D-25: cuerpo máximo de 16 KB
LOCK = threading.RLock()
TEST_ENV = os.environ.get("SIGIE_ENV") == "test"
LIMA = timezone(timedelta(hours=-5))
ACTIVOS = ("Probable", "Confirmada", "En atención")
ESTADOS = ("Probable", "Confirmada", "En atención", "Restablecida", "Cerrada", "Cancelada")
CAUSAS = ("FALLA_EQUIPO", "CLIMA", "ACCIDENTE_TERCEROS", "SOBRECARGA", "OTRA")
TRANSICIONES = {
    ("Probable", "Confirmada"), ("Probable", "Cancelada"),
    ("Confirmada", "En atención"), ("Confirmada", "Cancelada"),
    ("En atención", "Restablecida"), ("Restablecida", "Cerrada"),
}
USUARIOS_SEED = {
    "operador1": ("Demo#2026", "operador"),
    "despachador1": ("Demo#2026", "despachador"),
    "supervisor1": ("Demo#2026", "supervisor"),
}
S = {}


class ApiError(Exception):
    def __init__(self, status, codigo, mensaje):
        self.status, self.codigo, self.mensaje = status, codigo, mensaje


def reset():
    S.clear()
    sums = {}
    for alim, prefijo, n in (("AL-01", "4001", 10), ("AL-02", "4002", 10), ("AL-03", "4003", 5), ("AL-04", "4004", 3)):
        for i in range(1, n + 1):
            num = f"{prefijo}{i:04d}"
            sums[num] = {"alimentador": alim, "telefono": f"9{(int(num) % 100000000):08d}"[:9],
                         "nombre": f"Titular sintético {num}", "direccion": f"Calle Ficticia {i}"}
    sums["40010010"]["telefono"] = None
    S.update(
        suministros=sums, reportes={}, interrupciones={}, notificaciones=[], auditoria=[],
        cuadrillas={c: "Disponible" for c in ("CU-01", "CU-02", "CU-03")},
        tokens={}, fallos={}, bloqueos={}, seq_rep=0, seq_int=0,
    )


reset()


def now():
    h = request.headers.get("X-Test-Now") if TEST_ENV else None
    if h:
        return datetime.fromisoformat(h).astimezone(timezone.utc)
    return datetime.now(timezone.utc)


def iso(d):
    return d.astimezone(LIMA).isoformat(timespec="seconds") if d else None


def err(status, codigo, mensaje):
    raise ApiError(status, codigo, mensaje)


@app.errorhandler(ApiError)
def _api_error(e):
    return jsonify({"error": {"codigo": e.codigo, "mensaje": e.mensaje}}), e.status


@app.errorhandler(404)
def _404(_):
    return jsonify({"error": {"codigo": "NO_ENCONTRADO", "mensaje": "Recurso no encontrado"}}), 404


@app.errorhandler(413)
def _413(_):
    return jsonify({"error": {"codigo": "CUERPO_DEMASIADO_GRANDE", "mensaje": "El cuerpo supera el máximo de 16 KB"}}), 413


@app.errorhandler(405)
def _405(_):
    return jsonify({"error": {"codigo": "METODO_NO_PERMITIDO", "mensaje": "Método no permitido"}}), 405


@app.errorhandler(Exception)
def _500(_):
    return jsonify({"error": {"codigo": "ERROR_INTERNO", "mensaje": "Error interno"}}), 500


def body():
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        err(422, "FORMATO_INVALIDO", "El cuerpo debe ser un objeto JSON")
    return d


def parse_dt(v, campo):
    if not isinstance(v, str):
        err(422, "FORMATO_INVALIDO", f"{campo} debe ser fecha ISO 8601 con zona horaria")
    try:
        d = datetime.fromisoformat(v)
    except ValueError:
        err(422, "FORMATO_INVALIDO", f"{campo} no es una fecha válida")
    if d.tzinfo is None:
        err(422, "FORMATO_INVALIDO", f"{campo} debe incluir zona horaria")
    return d.astimezone(timezone.utc)


def usuario_actual(roles=None, obligatorio=True):
    h = request.headers.get("Authorization", "")
    tok = h[7:] if h.startswith("Bearer ") else None
    info = S["tokens"].get(tok) if tok else None
    if info and info["exp"] <= now():
        info = None
    if not info:
        if obligatorio:
            err(401, "NO_AUTENTICADO", "Token ausente, inválido o vencido")
        return None
    if roles and info["rol"] not in roles:
        err(403, "SIN_PERMISO", "Su rol no permite esta operación")
    return info


def audit(usuario, accion, entidad_id, antes, despues):
    S["auditoria"].append({"id": len(S["auditoria"]) + 1, "usuario": usuario, "accion": accion,
                           "entidad_id": entidad_id, "antes": antes, "despues": despues, "fecha": iso(now())})


def check_suministro(num):
    if not isinstance(num, str) or not re.fullmatch(r"[0-9]{8}", num):  # D-26: solo dígitos ASCII
        err(422, "FORMATO_INVALIDO", "El suministro debe tener 8 dígitos numéricos")
    if num not in S["suministros"]:
        err(404, "SUMINISTRO_NO_ENCONTRADO", "Suministro no encontrado")


def es_activa(i, t):
    if i["estado"] not in ACTIVOS:
        return False
    if i["tipo"] == "PROGRAMADA" and i["estado"] == "Confirmada" and i["inicio"] > t:
        return False
    return True


def activa_de(alim, t):
    for i in S["interrupciones"].values():
        if i["alimentador"] == alim and es_activa(i, t):
            return i
    return None


def sums_de(alim):
    return [n for n, s in S["suministros"].items() if s["alimentador"] == alim]


def notificar(i, tipo):
    t = now()
    for n in sums_de(i["alimentador"]):
        tel = S["suministros"][n]["telefono"]
        S["notificaciones"].append({
            "id": len(S["notificaciones"]) + 1, "interrupcion_id": i["id"], "suministro": n, "tipo": tipo,
            "canal": "SMS_SIMULADO", "estado": "REGISTRADA" if tel else "SIN_TELEFONO", "creada_en": iso(t)})


def vista(i):
    return {"id": i["id"], "tipo": i["tipo"], "alimentador": i["alimentador"], "causa": i["causa"],
            "estado": i["estado"], "inicio": iso(i["inicio"]), "fin": iso(i.get("fin")),
            "hora_estimada": iso(i["hora_estimada"]), "cuadrilla": i["cuadrilla"],
            "clientes_afectados": i["clientes_afectados"], "restablecida_en": iso(i["restablecida_en"]),
            "duracion_min": i["duracion_min"], "compensable": i["compensable"], "motivo": i.get("motivo")}


def nueva_interrupcion(tipo, alim, causa, inicio, eta, fin, creador):
    S["seq_int"] += 1
    i = {"id": f"INT-{S['seq_int']:04d}", "tipo": tipo, "alimentador": alim, "causa": causa, "estado": "Confirmada",
         "inicio": inicio, "fin": fin, "hora_estimada": eta, "cuadrilla": None,
         "clientes_afectados": len(sums_de(alim)), "restablecida_en": None, "duracion_min": None,
         "compensable": None, "creada_por": creador}
    S["interrupciones"][i["id"]] = i
    return i


# ---------------------------------------------------------------- datos de demostración
def cargar_demo():
    """Carga datos sintéticos coherentes para recorrer todas las opciones de la web.
    Se activa solo fuera de SIGIE_ENV=test (las pruebas parten de un sistema limpio)."""
    t0 = now()
    M = lambda **k: t0 + timedelta(**k)

    def evento(i, usuario, accion, antes, despues, cuando):
        audit(usuario, accion, i["id"], antes, despues)
        S["auditoria"][-1]["fecha"] = iso(cuando)

    def notif(i, tipo, cuando):
        n0 = len(S["notificaciones"])
        notificar(i, tipo)
        for n in S["notificaciones"][n0:]:
            n["creada_en"] = iso(cuando)

    def reporte(num, tel, desc, creado, estado, iid, estado_rep=None):
        S["seq_rep"] += 1
        seg = f"R-{S['seq_rep']:06d}"
        S["reportes"][seg] = {"seguimiento": seg, "suministro": num, "telefono": tel, "descripcion": desc,
                              "estado": estado, "interrupcion_id": iid, "creado": creado,
                              "alimentador": S["suministros"][num]["alimentador"]}
        audit("publico", "CREAR_REPORTE", seg, None, {"suministro": num})
        S["auditoria"][-1]["fecha"] = iso(creado)

    def historica(tipo, alim, causa, inicio, eta, fin, creador, estado, cuadrilla=None, rest=None, motivo=None):
        i = nueva_interrupcion(tipo, alim, causa, inicio, eta, fin, creador)
        i["cuadrilla"] = cuadrilla
        evento(i, creador, "CREAR_INTERRUPCION", None, {"estado": "Confirmada"}, inicio)
        notif(i, "CONFIRMADA", inicio)
        if rest is not None:
            i["restablecida_en"] = rest
            i["duracion_min"] = round((rest - inicio).total_seconds() / 60)
            i["compensable"] = i["duracion_min"] > 240
            evento(i, "despachador1", "CAMBIO_ESTADO", {"estado": "En atención"}, {"estado": "Restablecida"}, rest)
            notif(i, "RESTABLECIDA", rest)
        if estado == "Cerrada":
            evento(i, "despachador1", "CAMBIO_ESTADO", {"estado": "Restablecida"}, {"estado": "Cerrada"},
                   rest + timedelta(minutes=20))
        if estado == "Cancelada":
            i["motivo"] = motivo
            evento(i, "despachador1", "CAMBIO_ESTADO", {"estado": "Confirmada"}, {"estado": "Cancelada"},
                   inicio + timedelta(minutes=25))
            notif(i, "CANCELADA", inicio + timedelta(minutes=25))
        i["estado"] = estado
        return i

    # --- AL-05: alimentador sin interrupciones (suministros con servicio normal)
    for k in range(1, 5):
        num = f"4005{k:04d}"
        S["suministros"][num] = {"alimentador": "AL-05", "telefono": f"97000000{k}", "nombre": f"Titular sintético {num}",
                                 "direccion": f"Calle Ficticia {k}"}

    # --- Historial (casos cerrados, cancelados y programados pasados)
    historica("NO_PROGRAMADA", "AL-03", "SOBRECARGA", M(days=-3, hours=-2), M(days=-3, hours=3), None,
              "despachador1", "Cerrada", "CU-02", rest=M(days=-3, hours=3))            # 300 min: compensable
    historica("NO_PROGRAMADA", "AL-01", "FALLA_EQUIPO", M(days=-2, hours=-1), M(days=-2, hours=1), None,
              "despachador1", "Cerrada", "CU-03", rest=M(days=-2, minutes=30))          # 90 min
    historica("NO_PROGRAMADA", "AL-04", "CLIMA", M(days=-1, hours=-3), M(days=-1), None,
              "despachador1", "Cancelada", motivo="Falsa alarma: fue una falla interna de un predio, no de la red")
    historica("PROGRAMADA", "AL-02", "MANTENIMIENTO", M(days=-5), None, M(days=-5, hours=4),
              "supervisor1", "Cerrada", "CU-01", rest=M(days=-5, hours=4))              # 240 min exactos: no compensable
    historica("NO_PROGRAMADA", "AL-04", "ACCIDENTE_TERCEROS", M(hours=-5), M(hours=-1), None,
              "despachador1", "Restablecida", "CU-02", rest=M(hours=-2, minutes=-30))   # pendiente de cierre

    # --- AL-01: en atención con cuadrilla asignada y 4 reportes vinculados
    i = nueva_interrupcion("NO_PROGRAMADA", "AL-01", "FALLA_EQUIPO", M(hours=-2), M(hours=2), None, "despachador1")
    S["cuadrillas"]["CU-01"] = "Asignada"
    i["cuadrilla"], i["estado"] = "CU-01", "En atención"
    evento(i, "despachador1", "CREAR_INTERRUPCION", None, {"estado": "Confirmada"}, M(hours=-2))
    notif(i, "CONFIRMADA", M(hours=-2))
    evento(i, "despachador1", "ASIGNAR_CUADRILLA", None, {"cuadrilla": "CU-01"}, M(hours=-1, minutes=-45))
    evento(i, "despachador1", "CAMBIO_ESTADO", {"estado": "Confirmada"}, {"estado": "En atención"}, M(hours=-1, minutes=-40))
    notif(i, "EN_ATENCION", M(hours=-1, minutes=-40))
    for k, num in enumerate(("40010001", "40010002", "40010003", "40010004")):
        reporte(num, f"98765432{k}", ("Sin luz desde las 9", "Corte total en toda la cuadra", None, "Se escuchó una explosión")[k],
                M(hours=-2, minutes=-10 + k), "Vinculado", i["id"])

    # --- AL-02: confirmada por el despachador, aún sin cuadrilla
    i = nueva_interrupcion("NO_PROGRAMADA", "AL-02", "CLIMA", M(minutes=-40), M(hours=3), None, "despachador1")
    evento(i, "despachador1", "CREAR_INTERRUPCION", None, {"estado": "Confirmada"}, M(minutes=-40))
    notif(i, "CONFIRMADA", M(minutes=-40))
    reporte("40020001", "987654321", "Tormenta fuerte, se fue la luz", M(minutes=-45), "Vinculado", i["id"])

    # --- AL-03: mantenimiento programado dentro de 3 días
    i = nueva_interrupcion("PROGRAMADA", "AL-03", "MANTENIMIENTO", M(days=3), M(days=3, hours=4), M(days=3, hours=4), "supervisor1")
    evento(i, "supervisor1", "CREAR_INTERRUPCION", None, {"estado": "Confirmada"}, M(hours=-6))
    notif(i, "CONFIRMADA", M(hours=-6))
    reporte("40030002", "955555555", "Parpadeos de luz", M(minutes=-3), "Abierto", None)   # aún no agrupa (1 de 3)

    # --- AL-04: tres reportes de suministros distintos -> interrupción Probable (agrupación automática)
    i = nueva_interrupcion("NO_PROGRAMADA", "AL-04", "OTRA", M(minutes=-20), None, None, "sistema")
    i["estado"] = "Probable"
    evento(i, "sistema", "CREAR_INTERRUPCION", None, {"estado": "Probable"}, M(minutes=-18))
    for k, num in enumerate(("40040001", "40040002", "40040003")):
        reporte(num, f"96000000{k}", None, M(minutes=-20 + k), "Vinculado", i["id"])


# ---------------------------------------------------------------- HU-011
@app.post("/api/auth/login")
def login():
    d = body()
    u, c = d.get("usuario"), d.get("clave")
    if not isinstance(u, str) or not isinstance(c, str):
        err(422, "FORMATO_INVALIDO", "usuario y clave son obligatorios")
    with LOCK:
        t = now()
        if u in S["bloqueos"] and S["bloqueos"][u] > t:
            err(423, "CUENTA_BLOQUEADA", "Cuenta bloqueada temporalmente")
        reg = USUARIOS_SEED.get(u)
        if not reg or reg[0] != c:
            S["fallos"][u] = S["fallos"].get(u, 0) + 1  # D-21: también para usuarios inexistentes
            if S["fallos"][u] >= 5:
                S["bloqueos"][u] = t + timedelta(minutes=15)
                S["fallos"][u] = 0
                S["tokens"] = {k: v for k, v in S["tokens"].items() if v["usuario"] != u}  # D-22: revoca sesiones
            err(401, "CREDENCIALES_INVALIDAS", "Usuario o clave incorrectos")
        S["fallos"][u] = 0
        tok = secrets.token_urlsafe(24)
        exp = t + timedelta(minutes=60)
        S["tokens"][tok] = {"usuario": u, "rol": reg[1], "exp": exp}
        return jsonify({"token": tok, "rol": reg[1], "expira_en": iso(exp)})


# ---------------------------------------------------------------- HU-001 / HU-005
@app.post("/api/reportes")
def crear_reporte():
    d = body()
    num, tel, desc = d.get("suministro"), d.get("telefono"), d.get("descripcion")
    if not isinstance(num, str) or not re.fullmatch(r"[0-9]{8}", num):
        err(422, "FORMATO_INVALIDO", "El suministro debe tener 8 dígitos numéricos")
    if not isinstance(tel, str) or not re.fullmatch(r"9[0-9]{8}", tel):
        err(422, "FORMATO_INVALIDO", "El teléfono debe tener 9 dígitos y empezar con 9")
    if desc is not None and (not isinstance(desc, str) or len(desc) > 200):
        err(422, "FORMATO_INVALIDO", "La descripción admite hasta 200 caracteres")
    u = usuario_actual(obligatorio=False)
    with LOCK:
        if num not in S["suministros"]:
            err(404, "SUMINISTRO_NO_ENCONTRADO", "Suministro no encontrado")
        for r in S["reportes"].values():
            if r["suministro"] == num and r["estado"] == "Abierto" and now() - r["creado"] > timedelta(minutes=30):
                r["estado"] = "Vencido"  # D-23: un reporte sin agrupar vence a los 30 minutos
            if r["suministro"] == num and r["estado"] in ("Abierto", "Vinculado"):
                return jsonify({"seguimiento": r["seguimiento"], "estado": r["estado"], "duplicado": True}), 200
        t = now()
        alim = S["suministros"][num]["alimentador"]
        S["seq_rep"] += 1
        seg = f"R-{S['seq_rep']:06d}"
        r = {"seguimiento": seg, "suministro": num, "telefono": tel, "descripcion": desc, "estado": "Abierto",
             "interrupcion_id": None, "creado": t, "alimentador": alim}
        S["reportes"][seg] = r
        act = activa_de(alim, t)
        if act:
            r["estado"], r["interrupcion_id"] = "Vinculado", act["id"]
        else:
            ab = [x for x in S["reportes"].values() if x["alimentador"] == alim and x["estado"] == "Abierto"
                  and t - x["creado"] <= timedelta(minutes=30)]
            if len({x["suministro"] for x in ab}) >= 3:
                inicio = min(x["creado"] for x in ab)
                i = nueva_interrupcion("NO_PROGRAMADA", alim, "OTRA", inicio, None, None, "sistema")
                i["estado"] = "Probable"
                audit("sistema", "CREAR_INTERRUPCION", i["id"], None, {"estado": "Probable"})
                for x in ab:
                    x["estado"], x["interrupcion_id"] = "Vinculado", i["id"]
        audit(u["usuario"] if u else "publico", "CREAR_REPORTE", seg, None, {"suministro": num})
        return jsonify({"seguimiento": seg, "estado": r["estado"], "duplicado": False,
                        "interrupcion_id": r["interrupcion_id"]}), 201


# ---------------------------------------------------------------- HU-002
@app.get("/api/suministros/<num>/estado")
def estado_suministro(num):
    check_suministro(num)
    with LOCK:
        t = now()
        alim = S["suministros"][num]["alimentador"]
        act = activa_de(alim, t)
        if act:
            return jsonify({"suministro": num, "estado_servicio": "SIN_SERVICIO", "tipo": act["tipo"],
                            "estado_interrupcion": act["estado"], "hora_estimada": iso(act["hora_estimada"])})
        prog = [i for i in S["interrupciones"].values() if i["alimentador"] == alim and i["tipo"] == "PROGRAMADA"
                and i["estado"] == "Confirmada" and i["inicio"] > t]
        if prog:
            p = min(prog, key=lambda x: x["inicio"])
            return jsonify({"suministro": num, "estado_servicio": "CORTE_PROGRAMADO", "tipo": "PROGRAMADA",
                            "estado_interrupcion": p["estado"], "hora_estimada": iso(p["hora_estimada"])})
        return jsonify({"suministro": num, "estado_servicio": "CON_SERVICIO", "tipo": None,
                        "estado_interrupcion": None, "hora_estimada": None})


# ---------------------------------------------------------------- HU-003 / HU-004
@app.post("/api/interrupciones")
def crear_interrupcion():
    u = usuario_actual(("despachador", "supervisor"))
    d = body()
    tipo, alim = d.get("tipo"), d.get("alimentador")
    if tipo not in ("NO_PROGRAMADA", "PROGRAMADA"):
        err(422, "FORMATO_INVALIDO", "tipo debe ser NO_PROGRAMADA o PROGRAMADA")
    if alim not in {s["alimentador"] for s in S["suministros"].values()}:
        err(422, "ALIMENTADOR_INVALIDO", "Alimentador inexistente")
    with LOCK:
        t = now()
        if tipo == "NO_PROGRAMADA":
            causa = d.get("causa")
            if causa not in CAUSAS:
                err(422, "CAUSA_INVALIDA", "Causa fuera de la lista")
            eta = parse_dt(d.get("hora_estimada"), "hora_estimada")
            if eta <= t or eta > t + timedelta(hours=24):
                err(422, "HORA_ESTIMADA_INVALIDA", "La hora estimada debe ser futura y de máximo 24 h")
            inicio = t
            if d.get("inicio") is not None:
                inicio = parse_dt(d["inicio"], "inicio")
                if inicio > t or inicio < t - timedelta(hours=24):
                    err(422, "INICIO_INVALIDO", "El inicio no puede ser futuro ni de más de 24 h atrás")
            if activa_de(alim, t):
                err(409, "INTERRUPCION_ACTIVA_EXISTENTE", "El alimentador ya tiene una interrupción activa")
            i = nueva_interrupcion(tipo, alim, causa, inicio, eta, None, u["usuario"])
        else:
            ini = parse_dt(d.get("inicio"), "inicio")
            fin = parse_dt(d.get("fin"), "fin")
            if fin <= ini:
                err(422, "FIN_INVALIDO", "El fin debe ser posterior al inicio")
            if ini < t + timedelta(hours=48):
                err(422, "ANTICIPACION_INSUFICIENTE", "La programación requiere al menos 48 h de anticipación")
            if fin - ini > timedelta(hours=12):
                err(422, "DURACION_EXCEDIDA", "La duración máxima es de 12 h")
            for o in S["interrupciones"].values():
                if (o["alimentador"] == alim and o["tipo"] == "PROGRAMADA" and o["estado"] in ACTIVOS
                        and ini < o["fin"] and o["inicio"] < fin):
                    err(409, "CRUCE_DE_PROGRAMACION", "Se cruza con otra programación del alimentador")
            i = nueva_interrupcion(tipo, alim, "MANTENIMIENTO", ini, fin, fin, u["usuario"])
        audit(u["usuario"], "CREAR_INTERRUPCION", i["id"], None, {"estado": "Confirmada"})
        notificar(i, "CONFIRMADA")
        return jsonify(vista(i)), 201


@app.get("/api/interrupciones")
def listar_interrupciones():
    usuario_actual(("operador", "despachador", "supervisor"))
    est, alim = request.args.get("estado"), request.args.get("alimentador")
    with LOCK:
        items = [vista(i) for i in S["interrupciones"].values()
                 if (not est or i["estado"] == est) and (not alim or i["alimentador"] == alim)]
    return jsonify({"items": items, "total": len(items)})


def get_int(iid):
    i = S["interrupciones"].get(iid)
    if not i:
        err(404, "INTERRUPCION_NO_ENCONTRADA", "Interrupción no encontrada")
    return i


@app.get("/api/interrupciones/<iid>")
def ver_interrupcion(iid):
    usuario_actual(("operador", "despachador", "supervisor"))
    with LOCK:
        d = vista(get_int(iid))
        d["reportes"] = [r["seguimiento"] for r in S["reportes"].values() if r["interrupcion_id"] == iid]
    return jsonify(d)


# ---------------------------------------------------------------- HU-006
@app.get("/api/cuadrillas")
def cuadrillas():
    usuario_actual(("operador", "despachador", "supervisor"))
    return jsonify({"items": [{"id": k, "estado": v} for k, v in S["cuadrillas"].items()]})


@app.post("/api/interrupciones/<iid>/cuadrilla")
def asignar(iid):
    u = usuario_actual(("despachador", "supervisor"))
    d = body()
    cid = d.get("cuadrilla_id")
    with LOCK:
        i = get_int(iid)
        if not isinstance(cid, str) or cid not in S["cuadrillas"]:
            err(404, "CUADRILLA_NO_ENCONTRADA", "Cuadrilla no encontrada")
        if i["estado"] in ("Cerrada", "Cancelada"):
            err(409, "INTERRUPCION_CERRADA", "La interrupción ya no admite cambios")
        if i["estado"] not in ("Confirmada", "En atención"):
            err(409, "ESTADO_INVALIDO", "Solo se asigna en Confirmada o En atención")
        if i["cuadrilla"]:
            err(409, "INTERRUPCION_CON_CUADRILLA", "La interrupción ya tiene cuadrilla")
        if S["cuadrillas"][cid] != "Disponible":
            err(409, "CUADRILLA_NO_DISPONIBLE", "La cuadrilla no está disponible")
        S["cuadrillas"][cid] = "Asignada"
        i["cuadrilla"] = cid
        audit(u["usuario"], "ASIGNAR_CUADRILLA", iid, {"cuadrilla": None}, {"cuadrilla": cid})
        return jsonify(vista(i))


# ---------------------------------------------------------------- HU-007 / HU-008
@app.patch("/api/interrupciones/<iid>/estado")
def cambiar_estado(iid):
    u = usuario_actual(("despachador", "supervisor"))
    d = body()
    nuevo = d.get("estado")
    if nuevo not in ESTADOS:
        err(422, "ESTADO_INVALIDO", "Estado fuera de la lista")
    motivo = d.get("motivo")
    if nuevo == "Cancelada" and (not isinstance(motivo, str) or not motivo.strip()):
        err(422, "MOTIVO_OBLIGATORIO", "La cancelación exige motivo")
    with LOCK:
        i = get_int(iid)
        t = now()
        if i["estado"] in ("Cerrada", "Cancelada"):
            err(409, "INTERRUPCION_CERRADA", "La interrupción ya no admite cambios")
        if (i["estado"], nuevo) not in TRANSICIONES:
            err(409, "TRANSICION_INVALIDA", f"No se puede pasar de {i['estado']} a {nuevo}")
        if nuevo == "En atención" and i["tipo"] == "PROGRAMADA" and i["inicio"] > t:
            err(409, "AUN_NO_INICIA", "Una programada no pasa a En atención antes de su hora de inicio")  # D-24
        if nuevo == "En atención" and not i["cuadrilla"]:
            err(409, "SIN_CUADRILLA", "Asigne una cuadrilla antes de pasar a En atención")
        rest = t
        if nuevo == "Restablecida" and d.get("restablecida_en") is not None:
            rest = parse_dt(d["restablecida_en"], "restablecida_en")
            if rest < i["inicio"] or rest > t:
                err(422, "RESTABLECIDA_EN_INVALIDA", "restablecida_en no puede ser anterior al inicio ni futura")
        if nuevo == "Restablecida" and rest < i["inicio"]:
            err(422, "RESTABLECIDA_EN_INVALIDA", "La duración no puede ser negativa")  # D-24
        antes = i["estado"]
        i["estado"] = nuevo
        if nuevo == "Confirmada":
            notificar(i, "CONFIRMADA")
        elif nuevo == "En atención":
            notificar(i, "EN_ATENCION")
        elif nuevo == "Restablecida":
            i["restablecida_en"] = rest
            i["duracion_min"] = round((rest - i["inicio"]).total_seconds() / 60)
            i["compensable"] = i["duracion_min"] > 240
            _liberar(i)
            _resolver_reportes(iid)  # D-20: al restablecer, el cliente puede reportar de nuevo (reincidencia)
            notificar(i, "RESTABLECIDA")
        elif nuevo == "Cancelada":
            i["motivo"] = motivo
            _liberar(i)
            _resolver_reportes(iid)
            if antes == "Confirmada":
                notificar(i, "CANCELADA")
        elif nuevo == "Cerrada":
            _resolver_reportes(iid)
        audit(u["usuario"], "CAMBIO_ESTADO", iid, {"estado": antes}, {"estado": nuevo})
        return jsonify(vista(i))


def _liberar(i):
    if i["cuadrilla"]:
        S["cuadrillas"][i["cuadrilla"]] = "Disponible"


def _resolver_reportes(iid):
    for r in S["reportes"].values():
        if r["interrupcion_id"] == iid:
            r["estado"] = "Resuelto"


# ---------------------------------------------------------------- HU-009
@app.patch("/api/interrupciones/<iid>/hora-estimada")
def cambiar_eta(iid):
    u = usuario_actual(("despachador", "supervisor"))
    d = body()
    nueva = parse_dt(d.get("hora_estimada"), "hora_estimada")
    with LOCK:
        i = get_int(iid)
        t = now()
        if i["estado"] in ("Cerrada", "Cancelada"):
            err(409, "INTERRUPCION_CERRADA", "La interrupción ya no admite cambios")
        if i["tipo"] == "PROGRAMADA":
            err(409, "OPERACION_NO_PERMITIDA", "No se modifica la hora de una programada")
        if i["estado"] not in ("Confirmada", "En atención"):
            err(409, "ESTADO_INVALIDO", "Solo en Confirmada o En atención")
        if nueva <= t or nueva > t + timedelta(hours=24):
            err(422, "HORA_ESTIMADA_INVALIDA", "La hora estimada debe ser futura y de máximo 24 h")
        if nueva == i["hora_estimada"]:
            return jsonify({**vista(i), "cambio": False})
        antes = iso(i["hora_estimada"])
        i["hora_estimada"] = nueva
        notificar(i, "ETA_ACTUALIZADA")
        audit(u["usuario"], "CAMBIO_HORA_ESTIMADA", iid, {"hora_estimada": antes}, {"hora_estimada": iso(nueva)})
        return jsonify({**vista(i), "cambio": True})


@app.get("/api/notificaciones")
def notificaciones():
    usuario_actual(("despachador", "supervisor"))
    sm, iid = request.args.get("suministro"), request.args.get("interrupcion_id")
    with LOCK:
        items = [n for n in S["notificaciones"] if (not sm or n["suministro"] == sm)
                 and (not iid or n["interrupcion_id"] == iid)]
    return jsonify({"items": items, "total": len(items)})


# ---------------------------------------------------------------- HU-010 / HU-012
@app.get("/api/indicadores")
def indicadores():
    usuario_actual(("supervisor",))
    with LOCK:
        t = now()
        act = [i for i in S["interrupciones"].values() if es_activa(i, t)]
        cer = [i for i in S["interrupciones"].values() if i["estado"] == "Cerrada"]
        prom = round(sum(i["duracion_min"] for i in cer) / len(cer), 1) if cer else None
        return jsonify({"activas": len(act), "clientes_afectados_activos": sum(i["clientes_afectados"] for i in act),
                        "duracion_promedio_min": prom, "compensables": sum(1 for i in cer if i["compensable"])})


@app.route("/api/auditoria", methods=["GET"])
def auditoria():
    usuario_actual(("supervisor",))
    eid = request.args.get("entidad_id")
    with LOCK:
        items = [a for a in S["auditoria"] if not eid or a["entidad_id"] == eid]
    return jsonify({"items": items, "total": len(items)})


# ---------------------------------------------------------------- ganchos de prueba y UI
if TEST_ENV:
    @app.post("/api/_test/reset")
    def _t_reset():
        with LOCK:
            reset()
        return jsonify({"ok": True})

    @app.post("/api/_test/expirar-tokens")
    def _t_exp():
        with LOCK:
            for v in S["tokens"].values():
                v["exp"] = datetime.now(timezone.utc) - timedelta(seconds=1)
        return jsonify({"ok": True})


@app.get("/")
@app.get("/panel")
def panel():
    """Entrada por defecto: formulario de inicio de sesión y, dentro, las opciones según el rol (D-29)."""
    return send_from_directory(app.static_folder, "panel.html")


@app.get("/portal")
def portal():
    """Portal público de consulta y reporte sin sesión (se mantiene para clientes sin usuario)."""
    return send_from_directory(app.static_folder, "index.html")


if not TEST_ENV and os.environ.get("SIGIE_SEED", "1") != "0":
    cargar_demo()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5055")), threaded=True)
