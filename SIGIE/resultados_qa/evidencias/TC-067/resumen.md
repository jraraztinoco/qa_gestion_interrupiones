# TC-067 — Solo el supervisor consulta auditoría; filtro por interrupción

- **Trazabilidad:** HU-012/CA4
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Supervisor filtra por INT-0001. 2. Despachador consulta
- **Datos:** INT-0001
- **Resultado esperado:** Supervisor ve solo INT-0001; despachador HTTP 403
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-02 (HTTP 201); 1 registros; despachador HTTP 403
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
