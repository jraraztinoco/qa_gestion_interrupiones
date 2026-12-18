# Reporte de ejecución de casos de prueba — SIGIE v1.0

## 1. Resumen ejecutivo

- **Fecha de ejecución:** 2026-12-17 (hora de Lima) · **Entorno:** SIGIE v1.0 local, datos sintéticos en memoria, modo de prueba (`SIGIE_ENV=test`).
- **Herramientas:** `requests` (API), `Playwright` + Chromium (17 casos de interfaz: portal del cliente y panel interno), scripts propios en `qa/`.
- **Casos formales:** 97 ejecutados · **PASSED:** 97 · **FAILED:** 0 · **BLOCKED:** 0 · **Éxito:** 100%.
- **Pruebas exploratorias:** 18 hipótesis ejecutadas → 15 hallazgos (3 de severidad Alta, 6 Media, 6 Baja); 3 hipótesis sin hallazgo.
- **Dictamen: NO-GO para producción.** Todos los casos formales pasan, pero las pruebas exploratorias hallaron tres defectos de severidad Alta, uno de ellos en HU-005 (prioridad P1), lo que incumple el criterio de salida (0 defectos abiertos en P1).
- **Condición para pasar a GO:** corregir FIND-01, FIND-02 y FIND-03, repetir los casos de HU-001, HU-005, HU-007 y HU-008 y ejecutar de nuevo las hipótesis HYP-01 a HYP-03.

### Resultados por prioridad

| Prioridad | Casos | PASSED | FAILED | BLOCKED |
|---|---|---|---|---|
| P1 | 40 | 40 | 0 | 0 |
| P2 | 32 | 32 | 0 | 0 |
| P3 | 19 | 19 | 0 | 0 |
| P4 | 6 | 6 | 0 | 0 |

Tiempo total de ejecución automatizada: 13.2 s.

### Observaciones sobre la ejecución

- **Primera corrida:** 79 PASSED y 4 FAILED de 83 (`resultados_qa/corrida_1_resultados.json`). Los 4 fallos (TC-055, TC-057, TC-060, TC-061) fueron **falsos fallos del arnés de pruebas**, no defectos del sistema: esos casos usan un reloj de prueba fijo y se autenticaban con un token emitido con la hora real, que ya figuraba vencido. Se corrigió el arnés y se repitió la corrida completa.
- **Primera corrida del panel:** 93 PASSED y 4 FAILED de 97 (`resultados_qa/corrida_3_panel_primera.json`). Los fallos (TC-092, TC-093, TC-094, TC-089) fueron **errores de datos de mis casos** (usaban el identificador `INT-000001` y el sistema genera `INT-0001`; las HU no fijan el formato), no defectos del sistema. Se corrigieron los casos y se repitió la corrida completa.
- **Reloj de prueba:** la cabecera `X-Test-Now` y los ganchos `/api/_test/*` solo existen con `SIGIE_ENV=test`; permiten probar valores límite de fecha exactos y el vencimiento del token. Deben deshabilitarse fuera de pruebas.
- **Alcance real:** el sistema es una versión simple construida con IA para poder ejecutar las pruebas (acordado con el instructor). Incluye el portal del cliente y un panel interno web por rol (`/panel`); no hay base de datos, navegadores adicionales ni integración real de notificaciones.
- **Anonimización:** en las evidencias, tokens y claves están enmascarados (`***`).

## 2. Resultados por caso de prueba

| ID | Título | Prio | Estado | Resultado esperado | Resultado obtenido | Evidencia |
|---|---|---|---|---|---|---|
| TC-001 | Inicio de sesión correcto devuelve token y rol | P1 | PASSED | HTTP 200, token, rol despachador y expiración a 60 minutos | HTTP 200; token y rol despachador; expiración en hora de Lima: 2026-12-17T20:19:49-05:00 | `evidencias/TC-001/` |
| TC-002 | Clave incorrecta y usuario inexistente dan el mismo mensaje | P1 | PASSED | Ambos HTTP 401 con el mismo código y mensaje | HTTP 401 y 401; mismo cuerpo de error (no permite enumerar usuarios) | `evidencias/TC-002/` |
| TC-003 | Cinco fallos consecutivos bloquean la cuenta | P1 | PASSED | Los 5 primeros HTTP 401; el sexto, aun con clave correcta, HTTP 423 CUENTA_BLOQUEADA | 5 fallos: [401, 401, 401, 401, 401]; sexto intento HTTP 423 | `evidencias/TC-003/` |
| TC-004 | Token ausente o alterado es rechazado | P1 | PASSED | Ambos HTTP 401 | HTTP 401 y 401 | `evidencias/TC-004/` |
| TC-005 | Token vencido es rechazado | P1 | PASSED | HTTP 401 | HTTP 401 | `evidencias/TC-005/` |
| TC-006 | Operador no puede crear interrupciones | P1 | PASSED | HTTP 403 SIN_PERMISO | HTTP 403 | `evidencias/TC-006/` |
| TC-007 | Matriz rol–operación para endpoints de supervisión | P1 | PASSED | Todas HTTP 403 | HTTP [403, 403, 403, 403, 403] | `evidencias/TC-007/` |
| TC-008 | Un inicio de sesión correcto reinicia el contador de fallos | P1 | PASSED | Ninguna cuenta bloqueada; ambos logins correctos HTTP 200 | HTTP 200 y 200 | `evidencias/TC-008/` |
| TC-009 | Intento de inyección en el usuario no concede acceso | P1 | PASSED | HTTP 401, sin token | HTTP 401 | `evidencias/TC-009/` |
| TC-010 | Dos reportes no crean interrupción | P1 | PASSED | Ambos reportes Abierto; 0 interrupciones | ambos Abierto; interrupciones creadas: 0 | `evidencias/TC-010/` |
| TC-011 | Tercer reporte de suministro distinto crea interrupción Probable | P1 | PASSED | Se crea 1 interrupción Probable; los 3 reportes quedan Vinculado | interrupción creada: INT-0001; estado Probable; reportes vinculados: ['R-000001', 'R-000002', 'R-000003'] | `evidencias/TC-011/` |
| TC-012 | Reportes repetidos del mismo suministro no suman | P1 | PASSED | Sin interrupción; 1 solo reporte registrado | HTTP [201, 200, 200]; interrupciones: 0 | `evidencias/TC-012/` |
| TC-013 | Con interrupción activa el reporte se vincula a ella | P1 | PASSED | Reporte Vinculado a la interrupción existente; sin nuevas interrupciones | {'duplicado': False, 'estado': 'Vinculado', 'interrupcion_id': 'INT-0001', 'seguimiento': 'R-000001'}; una sola interrupción | `evidencias/TC-013/` |
| TC-014 | Cinco reportes simultáneos crean una sola interrupción | P1 | PASSED | Exactamente 1 interrupción activa y 5 reportes vinculados o abiertos sin duplicar | HTTP [201, 201, 201, 201, 201]; interrupciones activas en AL-02: 1 | `evidencias/TC-014/` |
| TC-015 | Reportes de alimentadores distintos no se agrupan | P1 | PASSED | Sin interrupciones | 0 interrupciones | `evidencias/TC-015/` |
| TC-016 | Tercer reporte a los 30 minutos exactos sí agrupa | P1 | PASSED | Se crea interrupción Probable | {'duplicado': False, 'estado': 'Vinculado', 'interrupcion_id': 'INT-0001', 'seguimiento': 'R-000003'} | `evidencias/TC-016/` |
| TC-017 | Tercer reporte a los 31 minutos no agrupa | P1 | PASSED | No se crea interrupción | {'duplicado': False, 'estado': 'Abierto', 'interrupcion_id': None, 'seguimiento': 'R-000003'} | `evidencias/TC-017/` |
| TC-018 | Probable pasa a Confirmada | P1 | PASSED | HTTP 200, estado Confirmada | HTTP 200 Confirmada | `evidencias/TC-018/` |
| TC-019 | Confirmada pasa a En atención con cuadrilla | P1 | PASSED | HTTP 200, estado En atención | HTTP 200 | `evidencias/TC-019/` |
| TC-020 | En atención sin cuadrilla es rechazado | P1 | PASSED | HTTP 409 SIN_CUADRILLA | HTTP 409 {'error': {'codigo': 'SIN_CUADRILLA', 'mensaje': 'Asigne una cuadrilla antes de pasar a En atención'}} | `evidencias/TC-020/` |
| TC-021 | Saltos y retrocesos de estado son rechazados | P1 | PASSED | Todas HTTP 409 TRANSICION_INVALIDA | códigos ['TRANSICION_INVALIDA', 'TRANSICION_INVALIDA', 'TRANSICION_INVALIDA'] | `evidencias/TC-021/` |
| TC-022 | Cancelar exige motivo y solo desde Probable o Confirmada | P1 | PASSED | 422 sin motivo; 200 con motivo; 409 desde En atención | HTTP [422, 200, 409] | `evidencias/TC-022/` |
| TC-023 | Estado fuera de la lista es rechazado | P1 | PASSED | HTTP 422 | HTTP 422 | `evidencias/TC-023/` |
| TC-024 | Interrupción Cerrada o Cancelada no admite cambios | P1 | PASSED | Ambas HTTP 409 INTERRUPCION_CERRADA | 409,409 | `evidencias/TC-024/` |
| TC-025 | Dos cambios simultáneos: solo uno se aplica | P1 | PASSED | Un HTTP 200 y un HTTP 409; estado final coherente | HTTP [200, 409]; estado final válido | `evidencias/TC-025/` |
| TC-033 | Asignar cuadrilla disponible | P1 | PASSED | HTTP 200 y CU-01 Asignada | HTTP 200, CU-01 Asignada | `evidencias/TC-033/` |
| TC-034 | Cuadrilla ocupada no se puede asignar | P1 | PASSED | Segunda asignación HTTP 409 CUADRILLA_NO_DISPONIBLE | HTTP 409 | `evidencias/TC-034/` |
| TC-035 | No se asigna en Probable ni en Cerrada | P1 | PASSED | 409 ESTADO_INVALIDO y 409 INTERRUPCION_CERRADA | 409,409 | `evidencias/TC-035/` |
| TC-036 | Una interrupción no admite dos cuadrillas | P1 | PASSED | HTTP 409 INTERRUPCION_CON_CUADRILLA | HTTP 409 | `evidencias/TC-036/` |
| TC-037 | Cuadrilla inexistente | P1 | PASSED | HTTP 404 | HTTP 404 | `evidencias/TC-037/` |
| TC-038 | Asignaciones simultáneas de la misma cuadrilla | P1 | PASSED | Un HTTP 200 y un HTTP 409 | HTTP [200, 409] | `evidencias/TC-038/` |
| TC-039 | La cuadrilla se libera al restablecer y al cancelar | P1 | PASSED | Ambas cuadrillas Disponible | {'CU-01': 'Disponible', 'CU-02': 'Disponible', 'CU-03': 'Disponible'} | `evidencias/TC-039/` |
| TC-084 | UI: el despachador inicia sesión y ve solo sus secciones | P1 | PASSED | Muestra el rol despachador, la gestión de interrupciones y las notificaciones; no muestra supervisión | rol mostrado: despachador; ve crear, gestionar, notificaciones y lista; no ve supervisión ni el formulario de login | `evidencias/TC-084/` |
| TC-085 | UI: clave incorrecta no inicia sesión y muestra el error | P1 | PASSED | Muestra 401 CREDENCIALES_INVALIDAS y sigue en la pantalla de ingreso | panel muestra: 401 { "error": { "codigo": "CREDENCIALES_INVALIDAS", "mensaje": "Usuario o clave incorrectos" } }; permanece en el ingreso | `evidencias/TC-085/` |
| TC-086 | UI: cinco intentos fallidos bloquean la cuenta | P1 | PASSED | El sexto ingreso, aun con la clave correcta, muestra 423 CUENTA_BLOQUEADA | panel muestra: 423 { "error": { "codigo": "CUENTA_BLOQUEADA", "mensaje": "Cuenta bloqueada temporalmente" } }; no se abre la sesión | `evidencias/TC-086/` |
| TC-087 | UI: el operador solo ve la lista de interrupciones | P1 | PASSED | Solo ve la lista; no ve registrar, gestionar, notificaciones ni supervisión | ve la lista; secciones ocultas: {'sec-login': False, 'sec-sesion': True, 'sec-lista': True, 'sec-crear': False, 'sec-gestion': False, 'sec-notif': False, 'sec-sup': False} | `evidencias/TC-087/` |
| TC-092 | UI: ciclo completo de una interrupción desde el panel | P1 | PASSED | La fila pasa por Confirmada, En atención, Restablecida y Cerrada con cuadrilla CU-01 y duración numérica | asignar: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": null, "cuadril; En atención: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable":  | `evidencias/TC-092/` |
| TC-093 | UI: pasar a En atención sin cuadrilla es rechazado | P1 | PASSED | Muestra 409 SIN_CUADRILLA y la fila sigue en Confirmada | panel muestra: 409 { "error": { "codigo": "SIN_CUADRILLA", "mensaje": "Asigne una cuadrilla antes de pasar a En atención" } }; la fila sigue Confirmada | `evidencias/TC-093/` |
| TC-094 | UI: cancelar exige motivo | P1 | PASSED | Primero 422 MOTIVO_OBLIGATORIO; luego 200 y la fila queda Cancelada | sin motivo: 422 { "error": { "codigo": "MOTIVO_OBLIGATORIO", "mensaje": "La cancelación exige motivo" } }; con motivo: 200 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": null, "cuadril; | `evidencias/TC-094/` |
| TC-097 | UI/seguridad: el operador no puede registrar aunque fuerce la pantalla | P1 | PASSED | El servidor responde 403 SIN_PERMISO y no se crea la interrupción | panel muestra: 403 { "error": { "codigo": "SIN_PERMISO", "mensaje": "Su rol no permite esta operación" } }; no se crea ninguna interrupción | `evidencias/TC-097/` |
| TC-026 | Restablecer con inicio 2 h atrás da 120 min y no compensable | P2 | PASSED | duracion_min 120, compensable false | 120 min, compensable=False | `evidencias/TC-026/` |
| TC-027 | Duración de 240 minutos no es compensable | P2 | PASSED | duracion_min 240, compensable false | 240 min, compensable=False | `evidencias/TC-027/` |
| TC-028 | Duración de 241 minutos es compensable | P2 | PASSED | duracion_min 241, compensable true | 241 min, compensable=True | `evidencias/TC-028/` |
| TC-029 | restablecida_en anterior al inicio o futura es rechazada | P2 | PASSED | Ambas HTTP 422 | HTTP [422, 422] | `evidencias/TC-029/` |
| TC-030 | Clientes afectados = suministros del alimentador | P2 | PASSED | clientes_afectados 10, 5 y 3 | [10, 5, 3] | `evidencias/TC-030/` |
| TC-031 | Cerrar deja la interrupción inmodificable y resuelve los reportes | P2 | PASSED | Reportes Resuelto; cambio posterior HTTP 409 INTERRUPCION_CERRADA | estado Cerrada; los reportes previos ya no bloquean un reporte nuevo (están Resueltos); no admite cambios | `evidencias/TC-031/` |
| TC-032 | Tras el cierre el alimentador queda libre | P2 | PASSED | Suministro CON_SERVICIO y nueva interrupción HTTP 201 | CON_SERVICIO; HTTP 201 | `evidencias/TC-032/` |
| TC-040 | Suministro sin interrupción está CON_SERVICIO | P2 | PASSED | CON_SERVICIO, sin hora estimada | {'estado_interrupcion': None, 'estado_servicio': 'CON_SERVICIO', 'hora_estimada': None, 'suministro': '40010001', 'tipo': None} | `evidencias/TC-040/` |
| TC-041 | Suministro afectado ve SIN_SERVICIO y hora estimada en Lima | P2 | PASSED | SIN_SERVICIO, estado Confirmada, hora estimada con offset -05:00 | {'estado_interrupcion': 'Confirmada', 'estado_servicio': 'SIN_SERVICIO', 'hora_estimada': '2026-12-17T22:19:56-05:00', 'suministro': '40010003', 'tipo': 'NO_PROGRAMADA'}; hora 2026-12-17T22:19:56-05:00 | `evidencias/TC-041/` |
| TC-042 | Corte programado futuro se muestra como CORTE_PROGRAMADO | P2 | PASSED | CORTE_PROGRAMADO con hora estimada = fin | HTTP 201; {'estado_interrupcion': 'Confirmada', 'estado_servicio': 'CORTE_PROGRAMADO', 'hora_estimada': '2026-12-20T23:19:56-05:00', 'suministro': '40010001', 'tipo': 'PROGRAMADA'} | `evidencias/TC-042/` |
| TC-043 | La consulta pública no filtra datos personales | P2 | PASSED | Solo 5 campos permitidos; sin nombre, dirección ni teléfono | campos ['estado_interrupcion', 'estado_servicio', 'hora_estimada', 'suministro', 'tipo']; sin datos personales en el texto; campos ['estado_interrupcion', 'estado_servicio', 'hora_estimada', 'suministro', 'tipo']; sin datos person | `evidencias/TC-043/` |
| TC-044 | Suministro inexistente o con formato inválido | P2 | PASSED | 404, 422 y 422 | HTTP [404, 422, 422] | `evidencias/TC-044/` |
| TC-045 | Interrupción Probable se muestra SIN_SERVICIO sin hora estimada | P2 | PASSED | SIN_SERVICIO, estado Probable, hora_estimada null | {'estado_interrupcion': 'Probable', 'estado_servicio': 'SIN_SERVICIO', 'hora_estimada': None, 'suministro': '40020004', 'tipo': 'NO_PROGRAMADA'} | `evidencias/TC-045/` |
| TC-046 | Reporte válido genera seguimiento | P2 | PASSED | HTTP 201, seguimiento R-nnnnnn, estado Abierto | 201 {'duplicado': False, 'estado': 'Abierto', 'interrupcion_id': None, 'seguimiento': 'R-000001'} | `evidencias/TC-046/` |
| TC-047 | Reporte duplicado devuelve el seguimiento existente | P2 | PASSED | Segundo HTTP 200 con duplicado true y el mismo seguimiento | 200 {'duplicado': True, 'estado': 'Abierto', 'seguimiento': 'R-000001'} | `evidencias/TC-047/` |
| TC-048 | Suministro con formato inválido | P2 | PASSED | Todos HTTP 422 | HTTP [422, 422, 422, 422, 422, 422] | `evidencias/TC-048/` |
| TC-049 | Suministro de 8 dígitos que no existe | P2 | PASSED | HTTP 404 SUMINISTRO_NO_ENCONTRADO | HTTP 404 | `evidencias/TC-049/` |
| TC-050 | Teléfono con formato inválido | P2 | PASSED | Todos HTTP 422 | HTTP [422, 422, 422, 422] | `evidencias/TC-050/` |
| TC-051 | Descripción de 200 caracteres sí, de 201 no | P2 | PASSED | HTTP 201 y luego HTTP 422 | HTTP 201 y 422 | `evidencias/TC-051/` |
| TC-052 | Reporte de suministro afectado se vincula a la interrupción | P2 | PASSED | Estado Vinculado | {'duplicado': False, 'estado': 'Vinculado', 'interrupcion_id': 'INT-0001', 'seguimiento': 'R-000001'} | `evidencias/TC-052/` |
| TC-053 | Registrar interrupción no programada | P2 | PASSED | HTTP 201, estado Confirmada, 10 clientes afectados | 201 Confirmada | `evidencias/TC-053/` |
| TC-054 | Alimentador inexistente o causa fuera de la lista | P2 | PASSED | Ambos HTTP 422 | HTTP [422, 422] | `evidencias/TC-054/` |
| TC-055 | Hora estimada: pasada, 24 h y 24 h 1 min | P2 | PASSED | 422, 201 y 422 | HTTP [422, 201, 422] | `evidencias/TC-055/` |
| TC-056 | No se crea otra interrupción activa en el mismo alimentador | P2 | PASSED | Ambas HTTP 409 INTERRUPCION_ACTIVA_EXISTENTE | 409,409 | `evidencias/TC-056/` |
| TC-057 | Inicio: futuro, hace 24 h y hace 24 h 1 min | P2 | PASSED | 422, 201 y 422 | HTTP [422, 201, 422] | `evidencias/TC-057/` |
| TC-058 | Sin token y rol operador no pueden crear | P2 | PASSED | HTTP 401 y HTTP 403 | HTTP [401, 403] | `evidencias/TC-058/` |
| TC-081 | UI: consultar suministro sin corte | P2 | PASSED | El portal muestra CON_SERVICIO | portal muestra: 200 { "estado_interrupcion": null, "estado_servicio": "CON_SERVICIO", "hora_estimada": null, "suministro": "40 | `evidencias/TC-081/` |
| TC-082 | UI: enviar un reporte desde el portal | P2 | PASSED | El portal muestra un seguimiento R-nnnnnn | portal muestra seguimiento: 201 { "duplicado": false, "estado": "Abierto", "interrupcion_id": null, "seguimiento": "R-000001" } | `evidencias/TC-082/` |
| TC-083 | UI: el portal informa error ante un suministro inválido | P2 | PASSED | El portal muestra el error 422 FORMATO_INVALIDO | portal muestra: 422 { "error": { "codigo": "FORMATO_INVALIDO", "mensaje": "El suministro debe tener 8 dígitos numéricos" } } | `evidencias/TC-083/` |
| TC-088 | UI: el supervisor ve todo y cerrar sesión devuelve al ingreso | P2 | PASSED | Ve las 5 secciones de trabajo; al salir, solo queda el ingreso y la tabla se vacía | ve todas las secciones; tras salir solo ve el ingreso; la tabla queda vacía | `evidencias/TC-088/` |
| TC-089 | UI: el despachador registra una interrupción no programada | P2 | PASSED | Muestra HTTP 201 y la tabla lista INT-0001 en estado Confirmada | panel muestra: 201 { "alimentador": "AL-01", "causa": "FALLA_EQUIPO", "clientes_afectados": 10, "compensable": null, "cuadril; fila: INT-0001 NO_PROGRAMADA AL-01 Confirmada - 10 - No | `evidencias/TC-089/` |
| TC-090 | UI: hora estimada en el pasado es rechazada | P2 | PASSED | Muestra 422 HORA_ESTIMADA_INVALIDA y la tabla sigue vacía | panel muestra: 422 { "error": { "codigo": "HORA_ESTIMADA_INVALIDA", "mensaje": "La hora estimada debe ser futura y de máximo ; no se crea ninguna fila | `evidencias/TC-090/` |
| TC-059 | Programar un corte válido | P3 | PASSED | HTTP 201, tipo PROGRAMADA, estado Confirmada | 201 | `evidencias/TC-059/` |
| TC-060 | Anticipación: 47 h 59 min no, 48 h sí | P3 | PASSED | 422 ANTICIPACION_INSUFICIENTE y 201 | HTTP 422 y 201 | `evidencias/TC-060/` |
| TC-061 | Duración: 12 h sí, 12 h 1 min no | P3 | PASSED | 201 y 422 DURACION_EXCEDIDA | HTTP 201 y 422 | `evidencias/TC-061/` |
| TC-062 | Fin igual o anterior al inicio | P3 | PASSED | Ambos HTTP 422 | HTTP [422, 422] | `evidencias/TC-062/` |
| TC-063 | Cruce de programaciones; adyacentes permitidas | P3 | PASSED | B HTTP 409 CRUCE_DE_PROGRAMACION; C HTTP 201 | HTTP 409 y 201 | `evidencias/TC-063/` |
| TC-064 | La auditoría registra creación, asignación, estado y hora | P3 | PASSED | 4 registros con usuario, acción, antes/después y fecha | ['CREAR_INTERRUPCION', 'ASIGNAR_CUADRILLA', 'CAMBIO_HORA_ESTIMADA', 'CAMBIO_ESTADO']; usuario y fecha en todos; antes/después del estado | `evidencias/TC-064/` |
| TC-065 | El reporte de un cliente se audita como 'publico' | P3 | PASSED | Registro CREAR_REPORTE con usuario publico | [{'accion': 'CREAR_REPORTE', 'antes': None, 'despues': {'suministro': '40010001'}, 'entidad_id': 'R-000001', 'fecha': '2026-12-17T19:20:00-05:00', 'id': 1, 'usuario': 'publico'}] | `evidencias/TC-065/` |
| TC-066 | PUT y DELETE no existen para auditoría ni interrupciones | P3 | PASSED | Todas HTTP 405 | HTTP [405, 405, 405, 405] | `evidencias/TC-066/` |
| TC-067 | Solo el supervisor consulta auditoría; filtro por interrupción | P3 | PASSED | Supervisor ve solo INT-0001; despachador HTTP 403 | 1 registros; despachador HTTP 403 | `evidencias/TC-067/` |
| TC-068 | Una transición inválida no deja registro | P3 | PASSED | HTTP 409 y 1 solo registro (creación) | HTTP 409, registros 1 | `evidencias/TC-068/` |
| TC-069 | Confirmar interrupción notifica a cada suministro | P3 | PASSED | 10 notificaciones CONFIRMADA, canal SMS_SIMULADO | 10 notificaciones | `evidencias/TC-069/` |
| TC-070 | Cada cambio de estado notifica a todos los suministros | P3 | PASSED | 5 por cada estado: CONFIRMADA, EN_ATENCION, RESTABLECIDA (15 en total) | {'CONFIRMADA': 5, 'EN_ATENCION': 5, 'RESTABLECIDA': 5} | `evidencias/TC-070/` |
| TC-071 | Cambiar la hora estimada notifica; repetir el mismo valor no | P3 | PASSED | 5 notificaciones ETA_ACTUALIZADA; la repetición responde cambio false sin notificar | cambio true y luego false; 5 notificaciones ETA_ACTUALIZADA | `evidencias/TC-071/` |
| TC-072 | Una interrupción Probable no notifica; al confirmarse sí | P3 | PASSED | 0 notificaciones en Probable y 10 al confirmar | 0 y 10 | `evidencias/TC-072/` |
| TC-073 | Suministro sin teléfono queda SIN_TELEFONO y no frena al resto | P3 | PASSED | 9 REGISTRADA y 1 SIN_TELEFONO | 10 notificaciones, SIN_TELEFONO: ['40010010'] | `evidencias/TC-073/` |
| TC-074 | Hora estimada inválida o en estado/tipo no permitido | P3 | PASSED | 422, 422, 409 ESTADO_INVALIDO y 409 OPERACION_NO_PERMITIDA | HTTP [422, 422, 409, 409]; códigos de error | `evidencias/TC-074/` |
| TC-079 | 50 consultas públicas simultáneas responden en menos de 2 s | P3 | PASSED | Todas HTTP 200 y p95 < 2000 ms | 50 respuestas HTTP 200; p95 = 17.8 ms (máx 20.4 ms) | `evidencias/TC-079/` |
| TC-091 | UI: programar con 47 h es rechazado y con 49 h es aceptado | P3 | PASSED | Primero 422 ANTICIPACION_INSUFICIENTE; luego 201 y una fila PROGRAMADA | con 47 h: 422 { "error": { "codigo": "ANTICIPACION_INSUFICIENTE", "mensaje": "La programación requiere al menos 48 h de ; con 49 h: 201 { "alimentador": "AL-02", "causa": "MANTENIMIENTO", "clientes_afectados": 10, "compensable": n | `evidencias/TC-091/` |
| TC-095 | UI: el despachador ve las notificaciones generadas | P3 | PASSED | El panel muestra una lista con total mayor que 0 | panel muestra: 200 · total 10 [ { "canal": "SMS_SIMULADO", "creada_en": "2026-12-17T19:20:02-05:00", "estado": "REGISTRADA",  | `evidencias/TC-095/` |
| TC-075 | Indicadores con dos interrupciones activas | P4 | PASSED | activas 2, clientes_afectados_activos 15 | {'activas': 2, 'clientes_afectados_activos': 15, 'compensables': 0, 'duracion_promedio_min': None} | `evidencias/TC-075/` |
| TC-076 | Sin cerradas: promedio nulo y 0 compensables | P4 | PASSED | duracion_promedio_min null, compensables 0 | {'activas': 0, 'clientes_afectados_activos': 0, 'compensables': 0, 'duracion_promedio_min': None} | `evidencias/TC-076/` |
| TC-077 | Promedio de duraciones de 60 y 180 minutos | P4 | PASSED | duracion_promedio_min 120 y 0 compensables | {'activas': 0, 'clientes_afectados_activos': 0, 'compensables': 0, 'duracion_promedio_min': 120.0} | `evidencias/TC-077/` |
| TC-078 | Despachador y operador no ven indicadores | P4 | PASSED | Ambos HTTP 403 | HTTP [403, 403] | `evidencias/TC-078/` |
| TC-080 | Errores con formato uniforme y sin trazas internas | P4 | PASSED | Todas con {error:{codigo,mensaje}} y sin 'Traceback' | HTTP 422 {'error': {'codigo': 'FORMATO_INVALIDO', 'mensaje': 'El cuerpo debe ser un objeto JSON'}}; HTTP 404 {'error': {'codigo': 'NO_ENCONTRADO', 'mensaje': 'Recurso no encontrado'}}; HTTP 405 {'error': {'codigo': 'METODO_NO_PERM | `evidencias/TC-080/` |
| TC-096 | UI: el supervisor ve indicadores y auditoría | P4 | PASSED | Indicadores con 1 activa; auditoría con total mayor que 0 | indicadores: 200 { "activas": 1, "clientes_afectados_activos": 10, "compensables": 0, "duraci; auditoría: total 1 | `evidencias/TC-096/` |

## 3. Defectos y hallazgos de las pruebas exploratorias

| ID | Severidad | Tipo | HU | Título | Hipótesis |
|---|---|---|---|---|---|
| FIND-01 | Alta | Bug | HU-001 / HU-008 | El cliente no puede volver a reportar si su reporte sigue Vinculado a una interrupción ya Restablecida | HYP-01 |
| FIND-02 | Alta | Bug | HU-005 | Un reporte Abierto antiguo bloquea al suministro y nunca cuenta para agrupar | HYP-02 |
| FIND-03 | Alta | Bug | HU-004 / HU-007 / HU-008 | Una programada puede ponerse En atención antes de su inicio y se mide una duración negativa | HYP-03 |
| FIND-04 | Media | Duda | HU-005 / HU-002 | Reportes anónimos falsos pueden hacer que un alimentador completo figure SIN_SERVICIO | HYP-04 |
| FIND-05 | Media | Bug | HU-011 | El bloqueo permite distinguir usuarios existentes de inexistentes | HYP-06 |
| FIND-06 | Media | Duda | HU-011 | Un atacante anónimo puede bloquear a un supervisor | HYP-07 |
| FIND-07 | Media | Bug | HU-001 | El teléfono acepta dígitos Unicode no latinos | HYP-10 |
| FIND-08 | Baja | Duda | HU-011 | Un token emitido antes del bloqueo sigue vigente | HYP-08 |
| FIND-09 | Baja | Bug | HU-002 / HU-001 | Un suministro con dígitos de ancho completo da 404 en vez de 422 | HYP-11 |
| FIND-10 | Baja | Bug | RNF-004 | No hay límite de tamaño del cuerpo de la petición | HYP-12 |
| FIND-11 | Media | Bug | HU-011 / Panel | El panel no avisa cuando la sesión vence: la lista se vacía en silencio | HYP-14 |
| FIND-12 | Media | Bug | HU-003 / Panel | Doble clic en Registrar crea la interrupción pero la pantalla muestra el error 409 de la segunda solicitud | HYP-15 |
| FIND-13 | Baja | Duda | HU-011 / Panel | Al recargar la página se pierde la sesión | HYP-16 |
| FIND-14 | Baja | UX | HU-011 / Panel | La tecla Enter no inicia sesión | HYP-17 |
| FIND-15 | Baja | UX | Panel | En celular (375 px) la tabla obliga a desplazar la pantalla horizontalmente | HYP-18 |

### FIND-01 — El cliente no puede volver a reportar si su reporte sigue Vinculado a una interrupción ya Restablecida
- **Severidad / tipo:** Alta / Bug · **Historia:** HU-001 / HU-008
- **Pasos de reproducción:** 1. Crear interrupción en AL-01. 2. Reportar 40010001 (queda Vinculado). 3. Asignar cuadrilla, En atención, Restablecida. 4. Reportar de nuevo 40010001.
- **Resultado observado:** Tras Restablecida, el nuevo reporte respondió HTTP 200 duplicado=True seguimiento=R-000001 (el original)
- **Causa raíz preliminar:** El chequeo de duplicado considera `Abierto` y `Vinculado` sin mirar el estado de la interrupción; los reportes pasan a `Resuelto` solo al Cerrar.
- **Recomendación:** Resolver los reportes al Restablecer, o permitir un reporte nuevo (reincidencia) cuando la interrupción vinculada ya está Restablecida.
- **Evidencia:** `resultados_qa/exploratorio/HYP-01_request_response.json`

### FIND-02 — Un reporte Abierto antiguo bloquea al suministro y nunca cuenta para agrupar
- **Severidad / tipo:** Alta / Bug · **Historia:** HU-005
- **Pasos de reproducción:** 1. Reportar 40020001 en T0. 2. Un día después reportar 40020002 y 40020003. 3. Reportar de nuevo 40020001.
- **Resultado observado:** 24 h después: duplicado=True (seguimiento R-000001); interrupciones creadas=0 con 3 suministros distintos reportando
- **Causa raíz preliminar:** La ventana de 30 minutos solo se aplica al conteo, no al bloqueo por duplicado; los reportes `Abierto` no vencen.
- **Recomendación:** Vencer o resolver los reportes Abierto tras la ventana, o contar suministros distintos con reportes activos recientes.
- **Evidencia:** `resultados_qa/exploratorio/HYP-02_request_response.json`

### FIND-03 — Una programada puede ponerse En atención antes de su inicio y se mide una duración negativa
- **Severidad / tipo:** Alta / Bug · **Historia:** HU-004 / HU-007 / HU-008
- **Pasos de reproducción:** 1. Programar AL-01 a 72 h. 2. Asignar cuadrilla y pasar a En atención. 3. Consultar un suministro (SIN_SERVICIO). 4. Restablecer sin fecha.
- **Resultado observado:** En atención aceptado (HTTP 200) 72 h antes del inicio; cliente ve SIN_SERVICIO; al restablecer: HTTP 200, duracion_min=-4320 (negativa)
- **Causa raíz preliminar:** No se valida la transición contra `inicio`; con `restablecida_en` omitido no se valida que sea posterior al inicio (duracion_min = -4320).
- **Recomendación:** Exigir que `En atención` en programadas ocurra desde `inicio` y rechazar duraciones menores a 0.
- **Evidencia:** `resultados_qa/exploratorio/HYP-03_request_response.json`

### FIND-04 — Reportes anónimos falsos pueden hacer que un alimentador completo figure SIN_SERVICIO
- **Severidad / tipo:** Media / Duda · **Historia:** HU-005 / HU-002
- **Pasos de reproducción:** 1. Sin token, enviar 3 reportes de AL-02 con teléfonos inventados. 2. Consultar 40020009.
- **Resultado observado:** 40020009 (sin reporte propio) muestra SIN_SERVICIO / Probable
- **Causa raíz preliminar:** D-09 crea la interrupción Probable sin verificar al reportante y la consulta pública la muestra como corte.
- **Recomendación:** No mostrar Probable al público o exigir verificación (OTP, límite por IP).
- **Evidencia:** `resultados_qa/exploratorio/HYP-04_request_response.json`

### FIND-05 — El bloqueo permite distinguir usuarios existentes de inexistentes
- **Severidad / tipo:** Media / Bug · **Historia:** HU-011
- **Pasos de reproducción:** 1. 5 claves erróneas para despachador1 y 5 para fantasma. 2. Un sexto intento en cada uno.
- **Resultado observado:** sexto intento: despachador1 → HTTP 423; fantasma → HTTP 401
- **Causa raíz preliminar:** El contador de fallos solo se lleva para usuarios que existen.
- **Recomendación:** Aplicar el contador y el mensaje igual a usuarios inexistentes.
- **Evidencia:** `resultados_qa/exploratorio/HYP-06_request_response.json`

### FIND-06 — Un atacante anónimo puede bloquear a un supervisor
- **Severidad / tipo:** Media / Duda · **Historia:** HU-011
- **Pasos de reproducción:** 1. 5 claves erróneas para supervisor1 sin sesión. 2. Login legítimo con la clave correcta.
- **Resultado observado:** login legítimo tras 5 intentos ajenos → HTTP 423
- **Causa raíz preliminar:** El bloqueo es por cuenta, sin criterio de origen.
- **Recomendación:** Bloqueo por usuario más IP, retardo progresivo o CAPTCHA.
- **Evidencia:** `resultados_qa/exploratorio/HYP-07_request_response.json`

### FIND-07 — El teléfono acepta dígitos Unicode no latinos
- **Severidad / tipo:** Media / Bug · **Historia:** HU-001
- **Pasos de reproducción:** 1. POST /api/reportes con teléfono '9' seguido de 8 dígitos arábigo-índicos.
- **Resultado observado:** teléfono con dígitos Unicode → HTTP 201
- **Causa raíz preliminar:** La expresión regular usa `\d`, que en Python incluye dígitos Unicode.
- **Recomendación:** Usar `[0-9]`.
- **Evidencia:** `resultados_qa/exploratorio/HYP-10_request_response.json`

### FIND-08 — Un token emitido antes del bloqueo sigue vigente
- **Severidad / tipo:** Baja / Duda · **Historia:** HU-011
- **Pasos de reproducción:** 1. Login. 2. 5 fallos. 3. Usar el token anterior.
- **Resultado observado:** token previo con la cuenta bloqueada → HTTP 200
- **Causa raíz preliminar:** Los tokens no se revocan al bloquear la cuenta.
- **Recomendación:** Definir si el bloqueo revoca sesiones activas.
- **Evidencia:** `resultados_qa/exploratorio/HYP-08_request_response.json`

### FIND-09 — Un suministro con dígitos de ancho completo da 404 en vez de 422
- **Severidad / tipo:** Baja / Bug · **Historia:** HU-002 / HU-001
- **Pasos de reproducción:** 1. GET /api/suministros/４００１０００１/estado.
- **Resultado observado:** HTTP 404 {'error': {'codigo': 'SUMINISTRO_NO_ENCONTRADO', 'mensaje': 'Suministro no encontrado'}}
- **Causa raíz preliminar:** Misma causa que FIND-07.
- **Recomendación:** Usar `[0-9]`.
- **Evidencia:** `resultados_qa/exploratorio/HYP-11_request_response.json`

### FIND-10 — No hay límite de tamaño del cuerpo de la petición
- **Severidad / tipo:** Baja / Bug · **Historia:** RNF-004
- **Pasos de reproducción:** 1. POST /api/reportes con cuerpo JSON de 5 MB.
- **Resultado observado:** cuerpo de 5 MB → HTTP 422
- **Causa raíz preliminar:** No se configuró un máximo de contenido.
- **Recomendación:** Limitar el cuerpo (por ejemplo, 16 KB) y responder 413.
- **Evidencia:** `resultados_qa/exploratorio/HYP-12_request_response.json`

### FIND-11 — El panel no avisa cuando la sesión vence: la lista se vacía en silencio
- **Severidad / tipo:** Media / Bug · **Historia:** HU-011 / Panel
- **Pasos de reproducción:** 1. Ingresar y registrar una interrupción. 2. Vence el token. 3. Pulsar Actualizar lista.
- **Resultado observado:** Tras vencer el token: filas en la tabla=0; último mensaje del panel: '201 {'; sigue mostrando la sesión activa=True
- **Causa raíz preliminar:** La función que carga la lista no revisa el código 401 ni muestra mensaje; el panel sigue como si hubiera sesión.
- **Recomendación:** Ante 401, mostrar «Su sesión venció» y volver al ingreso.
- **Evidencia:** `resultados_qa/exploratorio/HYP-14_request_response.json`

### FIND-12 — Doble clic en Registrar crea la interrupción pero la pantalla muestra el error 409 de la segunda solicitud
- **Severidad / tipo:** Media / Bug · **Historia:** HU-003 / Panel
- **Pasos de reproducción:** 1. Completar el formulario válido. 2. Doble clic en Registrar.
- **Resultado observado:** Filas creadas=1; el panel muestra '409 {' (la creación sí ocurrió)
- **Causa raíz preliminar:** El botón no se deshabilita mientras la solicitud está en curso y se muestra el último resultado recibido.
- **Recomendación:** Deshabilitar el botón durante la llamada y mostrar un mensaje por cada acción.
- **Evidencia:** `resultados_qa/exploratorio/HYP-15_request_response.json`

### FIND-13 — Al recargar la página se pierde la sesión
- **Severidad / tipo:** Baja / Duda · **Historia:** HU-011 / Panel
- **Pasos de reproducción:** 1. Ingresar. 2. Recargar la página.
- **Resultado observado:** Tras recargar: ingreso visible=True, sesión visible=False
- **Causa raíz preliminar:** El token solo vive en una variable de la página (decisión CA-UI-5).
- **Recomendación:** Confirmar con el PO si debe conservarse la sesión mientras no venza.
- **Evidencia:** `resultados_qa/exploratorio/HYP-16_request_response.json`

### FIND-14 — La tecla Enter no inicia sesión
- **Severidad / tipo:** Baja / UX · **Historia:** HU-011 / Panel
- **Pasos de reproducción:** 1. Escribir usuario y clave. 2. Pulsar Enter.
- **Resultado observado:** Tras Enter: sesión abierta=False; el ingreso solo funciona con clic en el botón
- **Causa raíz preliminar:** Los campos no están dentro de un formulario.
- **Recomendación:** Usar un formulario para que Enter envíe el ingreso.
- **Evidencia:** `resultados_qa/exploratorio/HYP-17_request_response.json`

### FIND-15 — En celular (375 px) la tabla obliga a desplazar la pantalla horizontalmente
- **Severidad / tipo:** Baja / UX · **Historia:** Panel
- **Pasos de reproducción:** 1. Abrir el panel en 375 px. 2. Registrar una interrupción.
- **Resultado observado:** Ancho del contenido=687px frente a pantalla de 375px
- **Causa raíz preliminar:** La tabla de 8 columnas no tiene diseño adaptable.
- **Recomendación:** Contenedor con desplazamiento propio o tarjetas en pantallas pequeñas.
- **Evidencia:** `resultados_qa/exploratorio/HYP-18_request_response.json`

### Hipótesis sin hallazgo (el sistema resistió)

- **HYP-05** — Dos despachadores creando a la vez la interrupción del mismo alimentador generan duplicados: 1 de 10 respondieron HTTP 201 (resto: [409])
- **HYP-09** — Un operador puede escalar privilegios agregando campos extra al cuerpo: HTTP 403
- **HYP-13** — Una descripción con HTML o comillas se guarda y se devuelve sin escapar en la UI: API HTTP 201; diálogos de script disparados en la UI: 0

## 4. Conclusiones y recomendaciones

1. Los casos formales validan que SIGIE cumple las historias refinadas, incluidas las reglas de límites (48 h, 12 h, 240/241 min, 24 h, 30 min).
2. Los defectos más importantes no estaban en los criterios escritos sino en los **huecos entre historias** (qué pasa con un reporte tras Restablecer, qué pasa con reportes viejos, qué pasa si una programada se adelanta). La auditoría inicial no los anticipó: las preguntas 2 y 4 de la sesión Three Amigos quedaron abiertas y la exploración las confirmó.
3. Corregir FIND-01 a FIND-03 antes de cualquier salida, y decidir con el negocio FIND-04 y FIND-06 (diseño de reportes anónimos y de bloqueo de cuentas).
4. Sustituir `\d` por `[0-9]` en las validaciones (FIND-07 y FIND-09) y limitar el tamaño del cuerpo (FIND-10).
5. El panel interno tiene hallazgos de uso (FIND-11 a FIND-15): sesión vencida sin aviso, doble clic, recarga, teclado y celular. Ninguno es de severidad Alta, pero FIND-11 y FIND-12 deben corregirse porque afectan operaciones críticas.
6. Antes de construir el sistema real: agregar a las HU el ciclo de reportes tras Restablecer y las reglas de las programadas, y repetir la estrategia de riesgos con historial real de defectos.
