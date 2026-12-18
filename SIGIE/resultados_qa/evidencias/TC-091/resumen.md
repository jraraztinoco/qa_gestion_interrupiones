# TC-091 — UI: programar con 47 h es rechazado y con 49 h es aceptado

- **Trazabilidad:** HU-004/CA1-CA2 (UI)
- **Prioridad RBT:** P3
- **Estado:** PASSED
- **Duración:** 0.8 s
- **Pasos:** 1. Programada AL-02 inicio +47 h fin +51 h. 2. Programada AL-02 inicio +49 h fin +53 h
- **Datos:** +47 h / +49 h
- **Resultado esperado:** Primero 422 ANTICIPACION_INSUFICIENTE; luego 201 y una fila PROGRAMADA
- **Resultado obtenido:** con 47 h: 422 { "error": { "codigo": "ANTICIPACION_INSUFICIENTE", "mensaje": "La programación requiere al menos 48 h de ; con 49 h: 201 { "alimentador": "AL-02", "causa": "MANTENIMIENTO", "clientes_afectados": 10, "compensable": null, "cuadri; la tabla lista la programada
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
