# TC-064 — La auditoría registra creación, asignación, estado y hora

- **Trazabilidad:** HU-012/CA1
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Crear, asignar, cambiar hora y cambiar estado. 2. GET auditoría de la interrupción
- **Datos:** AL-01
- **Resultado esperado:** 4 registros con usuario, acción, antes/después y fecha
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); ['CREAR_INTERRUPCION', 'ASIGNAR_CUADRILLA', 'CAMBIO_HORA_ESTIMADA', 'CAMBIO_ESTADO']; usuario y fecha en todos; antes/después del estado
- **Llamadas registradas:** 5 (ver `request_response.json`; tokens y claves enmascarados)
