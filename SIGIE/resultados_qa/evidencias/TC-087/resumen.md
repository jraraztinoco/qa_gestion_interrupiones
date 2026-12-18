# TC-087 — UI: el operador solo ve la lista de interrupciones

- **Trazabilidad:** HU-011/CA5 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.57 s
- **Pasos:** 1. Ingresar operador1. 2. Revisar secciones visibles
- **Datos:** operador1
- **Resultado esperado:** Solo ve la lista; no ve registrar, gestionar, notificaciones ni supervisión
- **Resultado obtenido:** ve la lista; secciones ocultas: {'sec-login': False, 'sec-sesion': True, 'sec-reporte': True, 'sec-lista': True, 'sec-crear': False, 'sec-gestion': False, 'sec-notif': False, 'sec-sup': False}
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
