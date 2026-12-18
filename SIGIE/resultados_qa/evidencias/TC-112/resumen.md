# TC-112 — UI: el detalle de la interrupción y el estado de las cuadrillas

- **Trazabilidad:** HU-007/CA1; HU-006/CA1 (UI)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.93 s
- **Pasos:** 1. Registrar y asignar CU-01. 2. Clic en la fila. 3. Ver cuadrillas
- **Datos:** INT-0001 / CU-01
- **Resultado esperado:** El detalle muestra INT-0001 y su cuadrilla; la lista de cuadrillas muestra CU-01: Asignada
- **Resultado obtenido:** detalle con INT-0001 y CU-01; cuadrillas: CU-01: Asignada | CU-02: Disponible | CU-03: Disponible
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
