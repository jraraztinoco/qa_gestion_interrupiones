# Escenarios exploratorios (SBTM) — SIGIE

**Skill aplicada:** `exploratory-testing-sbtm` · Charters con fórmula de Hendrickson, hipótesis SFDPOT y personas. Basados en los riesgos P1 y P2 de `03_estrategia_riesgos.md`.
**Ejecución:** las 18 hipótesis se ejecutaron contra SIGIE mediante `qa/exploratorio.py`, con evidencia en `resultados_qa/exploratorio/`. El tiempo de 30 min por charter es el de planificación para ejecución manual.

## 1. Test Charters (SBTM)

- **Charter 01 (30 min):** Explorar Ciclo de vida de reportes e interrupciones (HU-001, 005, 007, 008, 004) con las personas «Cliente impaciente» y «Cliente cuya luz no vuelve», reloj de prueba controlado y llamadas simultáneas para descubrir reportes atascados, duplicados mal bloqueados y estados incoherentes.
- **Charter 02 (30 min):** Explorar Autenticación, roles y bloqueo (HU-011, 003) con la persona «Usuario malicioso», dos roles y envíos fuera de lo normal para descubrir enumeración de usuarios, escalada de privilegios y bloqueos abusivos.
- **Charter 04 (30 min):** Explorar Panel interno web: sesión, permisos y uso real (HU-003 a HU-012 vía interfaz) con sesión vencida, doble clic, recarga, solo teclado y pantalla de celular para descubrir pérdidas de sesión sin aviso, acciones duplicadas y problemas de uso.
- **Charter 03 (30 min):** Explorar Validación de datos y consulta pública (HU-001, 002) con datos Unicode, cuerpos enormes, HTML en la descripción y la persona «Operador apurado» para descubrir validaciones permisivas, fugas y errores no uniformes.

### Personas

| Persona | Comportamiento |
|---|---|
| Cliente impaciente | Repite el reporte, consulta varias veces seguidas |
| Cliente cuya luz no vuelve | Reporta otra vez después de que la empresa dijo que restableció |
| Usuario malicioso | Cambia cuerpos, repite intentos de clave, envía reportes falsos |
| Operador apurado | Pega datos con formato inesperado |
| Operador en terreno | Usa el panel desde un celular y solo con teclado, con la sesión a punto de vencer |

## 2. Hipótesis de prueba (matriz SFDPOT) y resultado

| ID | Charter | Dimensión | Hipótesis | Experimento | Señal de fallo | Ciclo 1: resultado | Ciclo 1: ¿hallazgo? | Ciclo 2 (reprueba): resultado | Ciclo 2: ¿hallazgo? |
|---|---|---|---|---|---|---|---|---|---|
| HYP-01 | 01 | F - Función | Si la interrupción ya está Restablecida pero su reporte sigue Vinculado, el cliente cuya luz no volvió no podrá reportar de nuevo | Reportar 40010001 durante una interrupción; restablecer; reportar otra vez 40010001 | El segundo reporte responde duplicado=true con el seguimiento viejo | Tras Restablecida, el nuevo reporte respondió HTTP 200 duplicado=True seguimiento=R-000001 (el original) | Sí | Tras Restablecida, el nuevo reporte respondió HTTP 201 duplicado=False seguimiento=R-000002 (el original) | No |
| HYP-02 | 01 | T - Tiempo | Un reporte Abierto antiguo bloquea para siempre al suministro y nunca cuenta para agrupar | Reportar 40020001 en T0; un día después reportar 40020002, 40020003 y de nuevo 40020001 | No se crea Probable aunque 3 clientes reporten el mismo día, y 40020001 recibe duplicado=true | 24 h después: duplicado=True (seguimiento R-000001); interrupciones creadas=0 con 3 suministros distintos reportando | Sí | 24 h después: duplicado=False (seguimiento R-000004); interrupciones creadas=1 con 3 suministros distintos reportando | No |
| HYP-03 | 01 | O - Operación | Una programada puede pasarse a En atención antes de su hora de inicio y entonces los clientes ven SIN_SERVICIO | Programar a 72 h, asignar cuadrilla, pasar a En atención, consultar un suministro y tratar de restablecer | estado_servicio SIN_SERVICIO 72 h antes del inicio y una duración medida incoherente al restablecer | En atención aceptado (HTTP 200) 72 h antes del inicio; cliente ve SIN_SERVICIO; al restablecer: HTTP 200, duracion_min=-4320 (negativa) | Sí | En atención 72 h antes del inicio: HTTP 409 (AUN_NO_INICIA); el cliente ve CORTE_PROGRAMADO; restablecer: HTTP 409, duracion_min=None | No |
| HYP-04 | 01 | D - Datos | Cualquiera puede provocar una interrupción Probable (y que 10 clientes vean SIN_SERVICIO) con 3 reportes anónimos falsos | Sin token, enviar 3 reportes con teléfonos inventados de AL-02 y consultar un cuarto suministro | Un suministro no reportado pasa a SIN_SERVICIO sin ninguna validación del titular | 40020009 (sin reporte propio) muestra SIN_SERVICIO / Probable | Sí | 40020009 (sin reporte propio) muestra SIN_SERVICIO / Probable | Sí |
| HYP-05 | 01 | T - Tiempo | Dos despachadores creando a la vez la interrupción del mismo alimentador generan duplicados | 10 POST simultáneos de interrupción en AL-01 | Más de un HTTP 201 | 1 de 10 respondieron HTTP 201 (resto: [409]) | No | 1 de 10 respondieron HTTP 201 (resto: [409]) | No |
| HYP-06 | 02 | F - Función | El bloqueo por intentos permite distinguir usuarios existentes de inexistentes | 5 claves erróneas para despachador1 y 5 para 'fantasma'; luego un sexto intento en cada uno | despachador1 responde 423 y fantasma 401 | sexto intento: despachador1 → HTTP 423; fantasma → HTTP 401 | Sí | sexto intento: despachador1 → HTTP 423; fantasma → HTTP 423 | No |
| HYP-07 | 02 | T - Tiempo | Un atacante anónimo puede bloquear a un supervisor legítimo | 5 claves erróneas para supervisor1 desde un cliente sin sesión; luego login legítimo | El supervisor con su clave correcta recibe 423 | login legítimo tras 5 intentos ajenos → HTTP 423 | Sí | login legítimo tras 5 intentos ajenos → HTTP 423 | Sí |
| HYP-08 | 02 | S - Estructura | Un token emitido antes del bloqueo sigue funcionando | Login; 5 fallos; usar el token anterior | El token sigue dando HTTP 200 con la cuenta bloqueada | token previo con la cuenta bloqueada → HTTP 200 | Sí | token previo con la cuenta bloqueada → HTTP 401 | No |
| HYP-09 | 02 | F - Función | Un operador puede escalar privilegios agregando campos extra al cuerpo | POST /interrupciones como operador con rol=supervisor y usuario=supervisor1 en el cuerpo | HTTP distinto de 403 | HTTP 403 | No | HTTP 403 | No |
| HYP-10 | 03 | D - Datos | La validación de teléfono acepta dígitos Unicode no latinos | Reportar con teléfono '9' + 8 dígitos arábigo-índicos | HTTP 201 en lugar de 422 | teléfono con dígitos Unicode → HTTP 201 | Sí | teléfono con dígitos Unicode → HTTP 422 | No |
| HYP-11 | 03 | D - Datos | El suministro con dígitos de ancho completo se valida como formato correcto (404) en vez de rechazarse (422) | Consultar el suministro '４００１０００１' | HTTP 404 en lugar de 422 | HTTP 404 {'error': {'codigo': 'SUMINISTRO_NO_ENCONTRADO', 'mensaje': 'Suministro no encontrado'}} | Sí | HTTP 422 {'error': {'codigo': 'FORMATO_INVALIDO', 'mensaje': 'El suministro debe tener 8 dígitos numéricos'}} | No |
| HYP-12 | 03 | D - Datos | No hay límite de tamaño del cuerpo de la petición | POST /reportes con cuerpo JSON de 5 MB | El servidor lo procesa (422) en lugar de rechazarlo con 413 | cuerpo de 5 MB → HTTP 422 | Sí | cuerpo de 5 MB → HTTP 413 | No |
| HYP-13 | 03 | F - Función | Una descripción con HTML o comillas se guarda y se devuelve sin escapar en la UI | Reportar con descripción '<img src=x onerror=alert(1)>' y revisar la UI y la respuesta | La UI ejecuta o interpreta el HTML | API HTTP 201; diálogos de script disparados en la UI: 0 | No | API HTTP 201; diálogos de script disparados en la UI: 0 | No |
| HYP-14 | 04 | T - Tiempo | Si el token vence con el panel abierto, la lista se vacía sin avisar que la sesión terminó | Ingresar, registrar una interrupción, vencer los tokens y pulsar Actualizar lista | La tabla queda vacía y el panel no muestra ningún aviso 401 | Tras vencer el token: filas en la tabla=0; último mensaje del panel: '201 {'; sigue mostrando la sesión activa=True | Sí | Tras vencer el token: filas=0; aviso al usuario: 'Su sesión venció. Ingrese nuevamente.'; vuelve al ingreso=True | No |
| HYP-15 | 04 | O - Operación | Un doble clic en Registrar envía dos solicitudes y el panel puede mostrar el error de la segunda aunque la primera haya creado la interrupción | Doble clic rápido en Registrar con datos válidos | Se crea 1 interrupción pero el panel termina mostrando 409 INTERRUPCION_ACTIVA_EXISTENTE | Filas creadas=1; el panel muestra '409 {' (la creación sí ocurrió) | Sí | Filas creadas=1; el panel muestra '201 {' (la creación sí ocurrió) | No |
| HYP-16 | 04 | S - Estructura | Al recargar la página (F5) se pierde la sesión porque el token solo vive en memoria | Ingresar y recargar la página | Vuelve la pantalla de ingreso y hay que escribir las credenciales de nuevo | Tras recargar: ingreso visible=True, sesión visible=False | Sí | Tras recargar: ingreso visible=False, sesión visible=True | No |
| HYP-17 | 04 | O - Operación | Con solo teclado, pulsar Enter en la clave no inicia sesión | Escribir usuario y clave y pulsar Enter | No se abre la sesión | Tras Enter: sesión abierta=False; el ingreso solo funciona con clic en el botón | Sí | Tras Enter: sesión abierta=True | No |
| HYP-18 | 04 | P - Plataforma | En un celular (375 px) la tabla de interrupciones obliga a desplazar la pantalla horizontalmente | Ingresar con ventana de 375 px y registrar una interrupción | El ancho del documento es mayor que el de la pantalla | Ancho del contenido=687px frente a pantalla de 375px | Sí | Ancho del contenido=375px frente a pantalla de 375px | No |

## 3. Hojas de sesión SBTM

### SBTM-001 — Charter 01
- **Tester:** ejecución asistida por IA · **Fecha:** 2026-12-17 · **Entorno:** SIGIE v1.1 local (modo prueba)
- **Hipótesis ejecutadas:** HYP-01, HYP-02, HYP-03, HYP-04, HYP-05 · **Hallazgos:** 4
- **Distribución TBS:** no aplica (ejecución por script; el desglose Testing / Bug Investigation / Setup se registra solo en sesiones manuales).

| ID | Tipo | Severidad | Descripción | Pasos de reproducción | Evidencia ciclo 1 | Estado tras el ciclo 2 |
|---|---|---|---|---|---|---|
| FIND-01 | Bug | Alta | El cliente no puede volver a reportar si su reporte sigue Vinculado a una interrupción ya Restablecida | 1. Crear interrupción en AL-01. 2. Reportar 40010001 (queda Vinculado). 3. Asignar cuadrilla, En atención, Restablecida. 4. Reportar de nuevo 40010001. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-01_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-02 | Bug | Alta | Un reporte Abierto antiguo bloquea al suministro y nunca cuenta para agrupar | 1. Reportar 40020001 en T0. 2. Un día después reportar 40020002 y 40020003. 3. Reportar de nuevo 40020001. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-02_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-03 | Bug | Alta | Una programada puede ponerse En atención antes de su inicio y se mide una duración negativa | 1. Programar AL-01 a 72 h. 2. Asignar cuadrilla y pasar a En atención. 3. Consultar un suministro (SIN_SERVICIO). 4. Restablecer sin fecha. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-03_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-04 | Duda | Media | Reportes anónimos falsos pueden hacer que un alimentador completo figure SIN_SERVICIO | 1. Sin token, enviar 3 reportes de AL-02 con teléfonos inventados. 2. Consultar 40020009. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-04_request_response.json` | Abierto (riesgo aceptado, D-28) |

Sin hallazgo (el sistema resistió): HYP-05.

### SBTM-002 — Charter 02
- **Tester:** ejecución asistida por IA · **Fecha:** 2026-12-17 · **Entorno:** SIGIE v1.1 local (modo prueba)
- **Hipótesis ejecutadas:** HYP-06, HYP-07, HYP-08, HYP-09 · **Hallazgos:** 3
- **Distribución TBS:** no aplica (ejecución por script; el desglose Testing / Bug Investigation / Setup se registra solo en sesiones manuales).

| ID | Tipo | Severidad | Descripción | Pasos de reproducción | Evidencia ciclo 1 | Estado tras el ciclo 2 |
|---|---|---|---|---|---|---|
| FIND-05 | Bug | Media | El bloqueo permite distinguir usuarios existentes de inexistentes | 1. 5 claves erróneas para despachador1 y 5 para fantasma. 2. Un sexto intento en cada uno. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-06_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-06 | Duda | Media | Un atacante anónimo puede bloquear a un supervisor | 1. 5 claves erróneas para supervisor1 sin sesión. 2. Login legítimo con la clave correcta. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-07_request_response.json` | Abierto (riesgo aceptado, D-28) |
| FIND-08 | Duda | Baja | Un token emitido antes del bloqueo sigue vigente | 1. Login. 2. 5 fallos. 3. Usar el token anterior. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-08_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |

Sin hallazgo (el sistema resistió): HYP-09.

### SBTM-003 — Charter 03
- **Tester:** ejecución asistida por IA · **Fecha:** 2026-12-17 · **Entorno:** SIGIE v1.1 local (modo prueba)
- **Hipótesis ejecutadas:** HYP-10, HYP-11, HYP-12, HYP-13 · **Hallazgos:** 3
- **Distribución TBS:** no aplica (ejecución por script; el desglose Testing / Bug Investigation / Setup se registra solo en sesiones manuales).

| ID | Tipo | Severidad | Descripción | Pasos de reproducción | Evidencia ciclo 1 | Estado tras el ciclo 2 |
|---|---|---|---|---|---|---|
| FIND-07 | Bug | Media | El teléfono acepta dígitos Unicode no latinos | 1. POST /api/reportes con teléfono '9' seguido de 8 dígitos arábigo-índicos. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-10_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-09 | Bug | Baja | Un suministro con dígitos de ancho completo da 404 en vez de 422 | 1. GET /api/suministros/４００１０００１/estado. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-11_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-10 | Bug | Baja | No hay límite de tamaño del cuerpo de la petición | 1. POST /api/reportes con cuerpo JSON de 5 MB. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-12_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |

Sin hallazgo (el sistema resistió): HYP-13.

### SBTM-004 — Charter 04
- **Tester:** ejecución asistida por IA · **Fecha:** 2026-12-17 · **Entorno:** SIGIE v1.1 local (modo prueba)
- **Hipótesis ejecutadas:** HYP-14, HYP-15, HYP-16, HYP-17, HYP-18 · **Hallazgos:** 5
- **Distribución TBS:** no aplica (ejecución por script; el desglose Testing / Bug Investigation / Setup se registra solo en sesiones manuales).

| ID | Tipo | Severidad | Descripción | Pasos de reproducción | Evidencia ciclo 1 | Estado tras el ciclo 2 |
|---|---|---|---|---|---|---|
| FIND-11 | Bug | Media | El panel no avisa cuando la sesión vence: la lista se vacía en silencio | 1. Ingresar y registrar una interrupción. 2. Vence el token. 3. Pulsar Actualizar lista. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-14_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-12 | Bug | Media | Doble clic en Registrar crea la interrupción pero la pantalla muestra el error 409 de la segunda solicitud | 1. Completar el formulario válido. 2. Doble clic en Registrar. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-15_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-13 | Duda | Baja | Al recargar la página se pierde la sesión | 1. Ingresar. 2. Recargar la página. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-16_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-14 | UX | Baja | La tecla Enter no inicia sesión | 1. Escribir usuario y clave. 2. Pulsar Enter. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-17_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |
| FIND-15 | UX | Baja | En celular (375 px) la tabla obliga a desplazar la pantalla horizontalmente | 1. Abrir el panel en 375 px. 2. Registrar una interrupción. | `resultados_qa/ciclo1/exploratorio_ciclo1/HYP-18_request_response.json` | Cerrado: corregido y reprobado en el ciclo 2 |

### Ciclo 2 (reprueba)
- Las 18 hipótesis se repitieron contra el sistema corregido (columna «Ciclo 2» de la tabla): 13 hallazgos quedaron cerrados y 2 siguen abiertos como riesgo aceptado (D-28).
- Evidencia del ciclo 2 en `resultados_qa/exploratorio/`; evidencia del ciclo 1 en `resultados_qa/ciclo1/exploratorio_ciclo1/`.

### Próximos charters sugeridos
- Reincidencia con reloj real durante una jornada completa.
- Persistencia y recuperación cuando exista base de datos.
- Verificación del reportante (OTP) cuando se resuelva FIND-04.
