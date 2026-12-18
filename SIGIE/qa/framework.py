"""Marco mínimo de ejecución: registro de casos, cliente HTTP con evidencia y enmascarado."""
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import requests

BASE = os.environ.get("SIGIE_URL", "http://127.0.0.1:5055")
LIMA = timezone(timedelta(hours=-5))
CLAVE = "Demo#2026"
CASOS = []

# Prioridad RBT por historia (ver docs/03_estrategia_riesgos.md)
PRIORIDAD = {"HU-011": "P1", "HU-005": "P1", "HU-007": "P1", "HU-006": "P1",
             "HU-008": "P2", "HU-002": "P2", "HU-001": "P2", "HU-003": "P2",
             "HU-004": "P3", "HU-009": "P3", "HU-012": "P3", "HU-010": "P4"}


def tc(id_, traza, titulo, tipo, tecnica, precond, pasos, datos, esperado, prio=None):
    def deco(fn):
        hu = traza.split("/")[0]
        CASOS.append({"id": id_, "traza": traza, "hu": hu, "titulo": titulo, "tipo": tipo, "tecnica": tecnica,
                      "precond": precond, "pasos": pasos, "datos": datos, "esperado": esperado,
                      "prio": prio or PRIORIDAD[hu], "fn": fn})
        return fn
    return deco


def mask(o):
    s = json.dumps(o, ensure_ascii=False)
    s = re.sub(r'("token": ")[^"]+', r'\1***', s)
    s = re.sub(r'("clave": ")[^"]+', r'\1***', s)
    return json.loads(s)


class Resp:
    def __init__(self, r):
        self.status = r.status_code
        self.text = r.text
        try:
            self.json = r.json()
        except Exception:
            self.json = None


class Ctx:
    def __init__(self, caso):
        self.caso, self.calls, self.notes, self.tokens, self.extra_files = caso, [], [], {}, {}
        self.lock = threading.Lock()

    # ---- infraestructura
    def reset(self):
        requests.post(BASE + "/api/_test/reset", timeout=10)
        self.tokens = {}

    def now_dt(self, h=0, m=0):
        return (datetime.now(timezone.utc) + timedelta(hours=h, minutes=m)).replace(microsecond=0)

    def t(self, h=0, m=0):
        return self.now_dt(h, m).astimezone(LIMA).isoformat(timespec="seconds")

    def _login(self, user, now=None):
        k = (user, now)
        if k not in self.tokens:
            h = {"X-Test-Now": now} if now else {}
            r = requests.post(BASE + "/api/auth/login", json={"usuario": user, "clave": CLAVE}, headers=h, timeout=10)
            self.tokens[k] = r.json()["token"]
        return self.tokens[k]

    def api(self, method, path, json_body=None, user=None, now=None, token=None, raw=None):
        h = {}
        tok = token if token is not None else (self._login(user, now) if user else None)
        if tok:
            h["Authorization"] = "Bearer " + tok
        if now:
            h["X-Test-Now"] = now
        t0 = time.perf_counter()
        if raw is not None:
            h["Content-Type"] = "application/json"
            r = requests.request(method, BASE + path, data=raw, headers=h, timeout=20)
        else:
            r = requests.request(method, BASE + path, json=json_body, headers=h, timeout=20)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        resp = Resp(r)
        with self.lock:
            self.calls.append({"solicitud": f"{method} {path}", "usuario": user or ("(token manual)" if token else "(sin token)"),
                               "cuerpo": mask(json_body) if json_body is not None else raw,
                               "reloj_de_prueba": now, "http": resp.status, "respuesta": mask(resp.json) if resp.json is not None else resp.text[:300],
                               "ms": ms})
        return resp

    def check(self, cond, msg):
        if not cond:
            raise AssertionError(msg)
        self.notes.append("OK: " + msg)

    def par(self, fns):
        with ThreadPoolExecutor(max_workers=len(fns)) as ex:
            futs = [ex.submit(f) for f in fns]
            return [f.result() for f in futs]

    # ---- atajos de negocio
    def reporte(self, num, tel="987654321", now=None, **kw):
        return self.api("POST", "/api/reportes", {"suministro": num, "telefono": tel, **kw}, now=now)

    def probable(self, alim="AL-02"):
        pre = {"AL-01": "4001", "AL-02": "4002", "AL-03": "4003"}[alim]
        r = None
        for i in (1, 2, 3):
            r = self.reporte(f"{pre}000{i}")
        return r.json["interrupcion_id"]

    def conf(self, alim="AL-01", horas=3, causa="FALLA_EQUIPO", user="despachador1", **extra):
        body = {"tipo": "NO_PROGRAMADA", "alimentador": alim, "causa": causa, "hora_estimada": self.t(h=horas), **extra}
        r = self.api("POST", "/api/interrupciones", body, user=user)
        self.check(r.status == 201, f"setup: interrupción creada en {alim} (HTTP {r.status})")
        return r.json

    def estado(self, iid, nuevo, user="despachador1", **kw):
        return self.api("PATCH", f"/api/interrupciones/{iid}/estado", {"estado": nuevo, **kw}, user=user)

    def asignar(self, iid, cuad="CU-01", user="despachador1"):
        return self.api("POST", f"/api/interrupciones/{iid}/cuadrilla", {"cuadrilla_id": cuad}, user=user)

    def en_atencion(self, iid, cuad="CU-01"):
        self.asignar(iid, cuad)
        return self.estado(iid, "En atención")

    def ver(self, iid, user="despachador1"):
        return self.api("GET", f"/api/interrupciones/{iid}", user=user).json
