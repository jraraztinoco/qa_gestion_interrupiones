# TC-080 — Errores con formato uniforme y sin trazas internas

- **Trazabilidad:** RNF-004
- **Prioridad RBT:** P4
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Cuerpo JSON inválido. 2. Ruta inexistente. 3. Método no permitido
- **Datos:** '{no json' ; /api/nada ; PUT
- **Resultado esperado:** Todas con {error:{codigo,mensaje}} y sin 'Traceback'
- **Resultado obtenido:** HTTP 422 {'error': {'codigo': 'FORMATO_INVALIDO', 'mensaje': 'El cuerpo debe ser un objeto JSON'}}; HTTP 404 {'error': {'codigo': 'NO_ENCONTRADO', 'mensaje': 'Recurso no encontrado'}}; HTTP 405 {'error': {'codigo': 'METODO_NO_PERMITIDO', 'mensaje': 'Método no permitido'}}
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
