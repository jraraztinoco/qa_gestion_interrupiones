# TC-030 — Clientes afectados = suministros del alimentador

- **Trazabilidad:** HU-008/CA4
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear interrupción en AL-01, AL-03 y AL-04
- **Datos:** 10, 5 y 3 suministros
- **Resultado esperado:** clientes_afectados 10, 5 y 3
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-03 (HTTP 201); setup: interrupción creada en AL-04 (HTTP 201); [10, 5, 3]
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
