# TC-043 — La consulta pública no filtra datos personales

- **Trazabilidad:** HU-002/CA4
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Consultar 40010001 sin y con interrupción. 2. Revisar campos y texto
- **Datos:** 40010001
- **Resultado esperado:** Solo 5 campos permitidos; sin nombre, dirección ni teléfono
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); campos ['estado_interrupcion', 'estado_servicio', 'hora_estimada', 'suministro', 'tipo']; sin datos personales en el texto; campos ['estado_interrupcion', 'estado_servicio', 'hora_estimada', 'suministro', 'tipo']; sin datos personales en el texto
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
