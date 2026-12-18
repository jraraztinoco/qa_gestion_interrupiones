# TC-001 — Inicio de sesión correcto devuelve token y rol

- **Trazabilidad:** HU-011/CA1
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. POST /api/auth/login con usuario y clave
- **Datos:** despachador1 / (clave de prueba)
- **Resultado esperado:** HTTP 200, token, rol despachador y expiración a 60 minutos
- **Resultado obtenido:** HTTP 200; token y rol despachador; expiración en hora de Lima: 2026-12-17T21:40:14-05:00
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
