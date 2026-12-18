# TC-106 — El cuerpo máximo es de 16 KB: 16.384 bytes pasa y 16.385 es rechazado

- **Trazabilidad:** RNF-004 (reprueba FIND-12)
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. POST /api/reportes con un cuerpo de 16.384 bytes. 2. Con 16.385 bytes
- **Datos:** JSON de 16.384 y 16.385 bytes
- **Resultado esperado:** El primero llega a la validación (HTTP 422); el segundo HTTP 413 CUERPO_DEMASIADO_GRANDE con formato uniforme
- **Resultado obtenido:** 16.384 bytes: HTTP 422; 16.385 bytes: HTTP 413
- **Llamadas registradas:** 2 (ver `request_response.json`; tokens y claves enmascarados)
