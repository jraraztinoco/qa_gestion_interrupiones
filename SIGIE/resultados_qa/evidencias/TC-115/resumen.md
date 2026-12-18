# TC-115 — UI: cualquier perfil ve la sección de reporte y puede reportar un corte; la auditoría registra quién lo hizo

- **Trazabilidad:** HU-001/CA1 (UI, D-29)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.89 s
- **Pasos:** 1. Ingresar con cada perfil y revisar que la sección de reporte se vea. 2. Como operador1 reportar el suministro 40030001. 3. Consultar la auditoría como supervisor
- **Datos:** operador1 / 40030001 / 987654321
- **Resultado esperado:** Los tres perfiles ven la sección; el reporte responde 201 con seguimiento R-000001 y la auditoría lo atribuye a operador1
- **Resultado obtenido:** despachador1 ve la sección de reporte; supervisor1 ve la sección de reporte; operador1 ve la sección de reporte; respuesta del reporte: 201 { "duplicado": false, "estado": "Abierto", "interrupcion_id": null, "seguimiento": "R-000001" }; auditoría: [('CREAR_REPORTE', 'operador1')]
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
