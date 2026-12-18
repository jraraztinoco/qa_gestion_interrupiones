# TC-079 — 50 consultas públicas simultáneas responden en menos de 2 s

- **Trazabilidad:** RNF-001
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.07 s
- **Pasos:** 1. Lanzar 50 consultas simultáneas a /suministros/40010001/estado. 2. Medir p95
- **Datos:** 50 hilos
- **Resultado esperado:** Todas HTTP 200 y p95 < 2000 ms
- **Resultado obtenido:** 50 respuestas HTTP 200; p95 = 26.4 ms (máx 31.4 ms)
- **Llamadas registradas:** 50 (ver `request_response.json`; tokens y claves enmascarados)
