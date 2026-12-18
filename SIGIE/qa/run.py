"""Ejecuta todos los casos contra el sistema en marcha y guarda evidencias por caso."""
import json
import os
import sys
import time
import traceback
from datetime import datetime, timezone, timedelta

import requests

sys.path.insert(0, os.path.dirname(__file__))
import framework as fw  # noqa: E402
import casos  # noqa: E402,F401

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resultados_qa"))
LIMA = timezone(timedelta(hours=-5))


def main():
    requests.post(fw.BASE + "/api/_test/reset", timeout=10).raise_for_status()
    inicio = datetime.now(LIMA)
    res = []
    orden = {"P1": 1, "P2": 2, "P3": 3, "P4": 4}
    for caso in sorted(fw.CASOS, key=lambda x: (orden[x["prio"]], x["id"])):
        d = os.path.join(OUT, "evidencias", caso["id"])
        os.makedirs(d, exist_ok=True)
        caso["_shot"] = os.path.join(d, "captura_pantalla.png")
        c = fw.Ctx(caso)
        c.reset()
        t0 = time.perf_counter()
        estado, detalle = "PASSED", ""
        try:
            caso["fn"](c)
        except AssertionError as e:
            estado, detalle = "FAILED", str(e)
        except requests.exceptions.ConnectionError as e:
            estado, detalle = "BLOCKED", f"Sin conexión al sistema: {e}"
        except Exception as e:  # error del propio caso o del sistema
            estado, detalle = "FAILED", f"{type(e).__name__}: {e}"
            c.notes.append(traceback.format_exc(limit=2))
        seg = round(time.perf_counter() - t0, 2)
        obtenido = detalle if estado != "PASSED" else "; ".join(n[4:] for n in c.notes)
        r = {k: v for k, v in caso.items() if k not in ("fn", "_shot", "_t")}
        r.update(estado=estado, obtenido=obtenido, segundos=seg, evidencia=f"evidencias/{caso['id']}/",
                 llamadas=len(c.calls))
        res.append(r)
        json.dump(c.calls, open(os.path.join(d, "request_response.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        with open(os.path.join(d, "resumen.md"), "w", encoding="utf-8") as f:
            f.write(f"# {caso['id']} — {caso['titulo']}\n\n- **Trazabilidad:** {caso['traza']}\n- **Prioridad RBT:** {caso['prio']}\n"
                    f"- **Estado:** {estado}\n- **Duración:** {seg} s\n- **Pasos:** {caso['pasos']}\n- **Datos:** {caso['datos']}\n"
                    f"- **Resultado esperado:** {caso['esperado']}\n- **Resultado obtenido:** {obtenido}\n"
                    f"- **Llamadas registradas:** {len(c.calls)} (ver `request_response.json`; tokens y claves enmascarados)\n")
        with open(os.path.join(d, "consola_logs.txt"), "w", encoding="utf-8") as f:
            f.write(f"[{caso['id']}] estado={estado} duración={seg}s\n")
            for ln in c.calls:
                f.write(f"{ln['solicitud']} usuario={ln['usuario']} -> HTTP {ln['http']} ({ln['ms']} ms)\n")
            for n in c.notes:
                f.write(n + "\n")
            if estado != "PASSED":
                f.write("DETALLE: " + detalle + "\n")
        print(f"{caso['id']} {caso['prio']} {estado:7} {seg:6}s  {obtenido[:110]}")
    fin = datetime.now(LIMA)
    json.dump({"inicio": inicio.isoformat(timespec="seconds"), "fin": fin.isoformat(timespec="seconds"),
               "base": fw.BASE, "casos": res}, open(os.path.join(OUT, "resultados.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    tot = len(res)
    print({e: sum(1 for x in res if x["estado"] == e) for e in ("PASSED", "FAILED", "BLOCKED")}, "total", tot)


if __name__ == "__main__":
    main()
