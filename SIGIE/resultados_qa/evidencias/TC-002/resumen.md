# TC-002 — Clave incorrecta y usuario inexistente dan el mismo mensaje

- **Trazabilidad:** HU-011/CA2
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Login con clave errónea. 2. Login con usuario inexistente
- **Datos:** despachador1 / mala; fantasma / mala
- **Resultado esperado:** Ambos HTTP 401 con el mismo código y mensaje
- **Resultado obtenido:** HTTP 401 y 401; mismo cuerpo de error (no permite enumerar usuarios)
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
