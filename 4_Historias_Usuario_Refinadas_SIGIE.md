# Historias de Usuario Refinadas — SIGIE

**Versión:** 2.2 (refinada tras la auditoría; anexo 7 agrega el panel interno y el anexo 8 las decisiones del ciclo 2) · **Fecha:** 17 de diciembre de 2026
**Base:** `3_Historias_Usuario_Base_SIGIE.md` v1.0 · **Auditoría:** `docs/01_auditoria_HU.md`
**Uso:** especificación contra la que se construye el sistema y se ejecutan los casos de prueba. Las decisiones `[SUPUESTO]` las tomó el alumno como Product Owner y deben validarse con el negocio.

---

## 1. Decisiones de producto

| ID | Decisión |
|---|---|
| D-01 | El suministro tiene 8 dígitos numéricos y debe existir en el maestro. Si no existe: HTTP 404 `SUMINISTRO_NO_ENCONTRADO`. Formato inválido: HTTP 422 `FORMATO_INVALIDO`. |
| D-02 | Teléfono de 9 dígitos que empieza con 9. Descripción opcional de hasta 200 caracteres. |
| D-03 | Un reporte duplicado (mismo suministro con reporte `Abierto` o `Vinculado`) no crea registro: responde HTTP 200 con `duplicado: true` y el seguimiento existente. Un reporte nuevo responde HTTP 201. |
| D-04 | El seguimiento tiene formato `R-` más 6 dígitos (por ejemplo `R-000001`). |
| D-05 | Estados del reporte: `Abierto`, `Vinculado` (asociado a una interrupción), `Resuelto` (al cerrar o cancelar su interrupción). |
| D-06 | La consulta pública devuelve solo `estado_servicio`, `tipo`, `estado_interrupcion` y `hora_estimada`. Valores de `estado_servicio`: `CON_SERVICIO`, `SIN_SERVICIO`, `CORTE_PROGRAMADO`. Nunca devuelve nombre, dirección ni teléfono. |
| D-07 | Interrupción no programada: alimentador existente, causa de la lista (`FALLA_EQUIPO`, `CLIMA`, `ACCIDENTE_TERCEROS`, `SOBRECARGA`, `OTRA`), hora estimada futura y no mayor a 24 h desde ahora; `inicio` opcional (no futuro y no mayor a 24 h atrás). Nace en estado `Confirmada`. Si el alimentador ya tiene una interrupción activa (`Probable`, `Confirmada`, `En atención`): HTTP 409 `INTERRUPCION_ACTIVA_EXISTENTE`. Una programada `Confirmada` cuyo inicio aún no llega no cuenta como activa (ni para este chequeo, ni para vincular reportes, ni para el estado `SIN_SERVICIO`). |
| D-08 | Interrupción programada: `inicio` con al menos 48 h de anticipación, `fin` posterior a `inicio`, duración máxima de 12 h. Nace `Confirmada`. Si se cruza con otra programada activa del mismo alimentador: HTTP 409 `CRUCE_DE_PROGRAMACION`. Su hora estimada es el `fin`. |
| D-09 | Al registrar un reporte: (a) si el alimentador del suministro tiene una interrupción activa, el reporte pasa a `Vinculado`; (b) si no la tiene y hay 3 o más reportes `Abierto` de suministros distintos del alimentador creados en los últimos 30 minutos (incluido el nuevo), se crea una interrupción `Probable` y se vinculan; (c) en otro caso queda `Abierto`. La creación es atómica: nunca hay dos interrupciones activas en un alimentador. |
| D-10 | Cuadrillas: `CU-01` a `CU-03`. Una cuadrilla está `Disponible` o `Asignada`. Solo se asigna a interrupciones `Confirmada` o `En atención`, con una cuadrilla por interrupción. Se libera al restablecer o cancelar. |
| D-11 | Transiciones válidas: `Probable→Confirmada`, `Probable→Cancelada`, `Confirmada→En atención` (exige cuadrilla), `Confirmada→Cancelada`, `En atención→Restablecida`, `Restablecida→Cerrada`. `Cancelada` exige `motivo`. Cualquier otra: HTTP 409 `TRANSICION_INVALIDA`; sin cuadrilla: 409 `SIN_CUADRILLA`; sobre `Cerrada` o `Cancelada`: 409 `INTERRUPCION_CERRADA`. |
| D-12 | Duración en minutos = `restablecida_en` − `inicio`. `restablecida_en` es opcional (por defecto, ahora; no anterior a `inicio` ni futura). Es compensable si la duración es **mayor a 240 minutos** (240 no lo es). Clientes afectados = suministros del alimentador. En una interrupción `Probable`, `inicio` es la hora del primer reporte vinculado. |
| D-13 | Se registra una notificación (canal `SMS_SIMULADO`) por cada suministro del alimentador cuando la interrupción pasa a `Confirmada`, `En atención`, `Restablecida` o `Cancelada` (si venía de `Confirmada`) y cuando cambia la hora estimada. No se notifica en `Probable`. Si el suministro no tiene teléfono, la notificación se registra con estado `SIN_TELEFONO`. Si la hora estimada no cambia, no se notifica. |
| D-14 | Indicadores: `activas`, `clientes_afectados_activos`, `duracion_promedio_min` (sobre interrupciones `Cerrada`; `null` si no hay) y `compensables` (entre las `Cerrada`). |
| D-15 | Inicio de sesión con usuario y clave; el token dura 60 minutos. Cinco fallos consecutivos bloquean la cuenta 15 minutos (HTTP 423 `CUENTA_BLOQUEADA`). Sin token o token inválido: 401. Rol sin permiso: 403. Ver matriz en la sección 3. |
| D-16 | Se audita la creación de interrupciones, cada cambio de estado, cada asignación y cada cambio de hora estimada, con usuario, acción, antes, después y fecha. No existen operaciones de edición o borrado: `PUT` y `DELETE` responden 405. |
| D-17 | Los errores tienen el formato `{"error": {"codigo": "...", "mensaje": "..."}}`, sin trazas internas. Validación: 422; no encontrado: 404; conflicto: 409. |
| D-18 | Las fechas se envían y reciben en ISO 8601 con offset `-05:00` (hora de Lima). |

## 2. Datos de prueba sintéticos

| Alimentador | Suministros | Observación |
|---|---|---|
| AL-01 | 40010001 a 40010010 (10) | `40010010` sin teléfono registrado |
| AL-02 | 40020001 a 40020010 (10) | |
| AL-03 | 40030001 a 40030005 (5) | |
| AL-04 | 40040001 a 40040003 (3) | |

Cuadrillas `CU-01`, `CU-02`, `CU-03`. Usuarios: `operador1`, `despachador1`, `supervisor1` (claves de prueba de uso interno).

## 3. Matriz de permisos

| Operación | Público | Operador | Despachador | Supervisor |
|---|---|---|---|---|
| Registrar reporte, consultar estado de suministro | Sí | Sí | Sí | Sí |
| Ver interrupciones y cuadrillas | No | Sí | Sí | Sí |
| Crear interrupción, cambiar estado o hora, asignar cuadrilla | No | No | Sí | Sí |
| Ver notificaciones | No | No | Sí | Sí |
| Ver indicadores y auditoría | No | No | No | Sí |

## 4. Interfaz (API REST)

| Método y ruta | HU |
|---|---|
| `POST /api/reportes` | 001 |
| `GET /api/suministros/{numero}/estado` | 002 |
| `POST /api/interrupciones` | 003, 004 |
| `GET /api/interrupciones`, `GET /api/interrupciones/{id}` | 005 |
| `POST /api/interrupciones/{id}/cuadrilla`, `GET /api/cuadrillas` | 006 |
| `PATCH /api/interrupciones/{id}/estado` | 007, 008 |
| `PATCH /api/interrupciones/{id}/hora-estimada`, `GET /api/notificaciones` | 009 |
| `GET /api/indicadores` | 010 |
| `POST /api/auth/login` | 011 |
| `GET /api/auditoria` | 012 |

---

## 5. Historias

### HU-001: Reportar falta de luz
**Como** cliente, **quiero** reportar que no tengo luz con mi número de suministro **para** que la empresa lo atienda. **Prioridad:** P0 · **Trazabilidad:** RF-001, RF-002, RN-001, D-01 a D-05
- **CA1** Dado el suministro `40010001` y el teléfono `987654321`, cuando envío el reporte, entonces recibo HTTP 201, un seguimiento `R-` + 6 dígitos y el estado `Abierto`.
- **CA2** Dado un suministro con reporte `Abierto`, cuando envío otro reporte, entonces recibo HTTP 200, `duplicado: true` y el mismo seguimiento; no se crea registro.
- **CA3** Dado un suministro de 7 dígitos, de 9 dígitos, con letras o vacío, entonces recibo HTTP 422 `FORMATO_INVALIDO`.
- **CA4** Dado un suministro de 8 dígitos que no existe (`99999999`), entonces recibo HTTP 404 `SUMINISTRO_NO_ENCONTRADO`.
- **CA5** Dado un teléfono que no empieza con 9 o que no tiene 9 dígitos, entonces recibo HTTP 422.
- **CA6** Dada una descripción de 200 caracteres se acepta; de 201 se rechaza con HTTP 422.
- **CA7** Dado un reporte cuyo alimentador tiene interrupción activa, entonces el reporte queda `Vinculado` a ella.

### HU-002: Consultar estado de mi suministro
**Como** cliente, **quiero** consultar el estado con mi número de suministro **para** saber si hay corte y cuándo vuelve la luz. **Prioridad:** P0 · **Trazabilidad:** RF-003, RNF-002, D-06
- **CA1** Dado un suministro sin interrupción, entonces `estado_servicio` es `CON_SERVICIO` y no hay hora estimada.
- **CA2** Dado un suministro con interrupción no programada activa, entonces `estado_servicio` es `SIN_SERVICIO`, con `estado_interrupcion` y `hora_estimada` en hora de Lima.
- **CA3** Dado un suministro con corte programado futuro confirmado, entonces `estado_servicio` es `CORTE_PROGRAMADO` con la hora estimada.
- **CA4** La respuesta nunca contiene nombre, dirección ni teléfono del titular.
- **CA5** Un suministro inexistente devuelve HTTP 404 y un formato inválido devuelve HTTP 422.
- **CA6** Dada una interrupción `Probable`, el cliente ve `SIN_SERVICIO` con `hora_estimada` nula.

### HU-003: Registrar interrupción no programada
**Como** despachador, **quiero** registrar una interrupción **para** gestionar su atención. **Prioridad:** P0 · **Trazabilidad:** RF-004, D-07
- **CA1** Dado el alimentador `AL-01`, causa `FALLA_EQUIPO` y hora estimada dentro de 3 horas, entonces recibo HTTP 201, estado `Confirmada` y los clientes afectados del alimentador.
- **CA2** Dado un alimentador inexistente o una causa fuera de la lista, entonces HTTP 422.
- **CA3** Dada una hora estimada pasada, o mayor a 24 h desde ahora (24 h se acepta, 24 h 1 min se rechaza), entonces HTTP 422.
- **CA4** Dado un alimentador con interrupción activa, entonces HTTP 409 `INTERRUPCION_ACTIVA_EXISTENTE`.
- **CA5** Dado un `inicio` futuro o de más de 24 h atrás, entonces HTTP 422.
- **CA6** Un operador recibe HTTP 403 y quien no tiene token recibe HTTP 401.

### HU-004: Programar interrupción por mantenimiento
**Como** despachador, **quiero** programar un corte **para** avisar a los clientes con tiempo. **Prioridad:** P0 · **Trazabilidad:** RF-004, RN-002, D-08
- **CA1** Dado un inicio dentro de 72 h y un fin 4 h después, entonces HTTP 201, tipo `PROGRAMADA`, estado `Confirmada`.
- **CA2** Dado un inicio con menos de 48 h de anticipación, entonces HTTP 422 `ANTICIPACION_INSUFICIENTE`. Con 48 h exactas se acepta.
- **CA3** Dada una duración de 12 h se acepta; de 12 h 1 min se rechaza con HTTP 422 `DURACION_EXCEDIDA`.
- **CA4** Dado un fin igual o anterior al inicio, entonces HTTP 422.
- **CA5** Dado un cruce con otra programada activa del mismo alimentador, entonces HTTP 409 `CRUCE_DE_PROGRAMACION`.
- **CA6** Dada una programada futura, los suministros del alimentador ven `CORTE_PROGRAMADO` (HU-002 CA3).

### HU-005: Agrupar reportes en una interrupción
**Como** despachador, **quiero** que los reportes de un mismo alimentador se agrupen **para** no atender el mismo problema varias veces. **Prioridad:** P0 · **Trazabilidad:** RF-005, RN-007, D-09
- **CA1** Dados 2 reportes de suministros distintos de `AL-02` sin interrupción activa, entonces ambos quedan `Abierto` y no se crea interrupción.
- **CA2** Dado el tercer reporte de un suministro distinto en 30 minutos, entonces se crea una interrupción `Probable` y los 3 reportes quedan `Vinculado`.
- **CA3** Dados 3 reportes del mismo suministro, entonces no se crea interrupción (solo cuentan suministros distintos).
- **CA4** Dada una interrupción activa en el alimentador, un nuevo reporte se vincula a ella sin crear otra.
- **CA5** Dados 5 reportes simultáneos de suministros distintos del mismo alimentador, entonces existe exactamente una interrupción activa.
- **CA6** Los reportes de alimentadores distintos no se agrupan entre sí.

### HU-006: Asignar cuadrilla
**Como** despachador, **quiero** asignar una cuadrilla **para** que atienda la interrupción. **Prioridad:** P1 · **Trazabilidad:** RF-006, RN-003, D-10
- **CA1** Dada la cuadrilla `CU-01` disponible y una interrupción `Confirmada`, entonces HTTP 200 y `CU-01` queda `Asignada`.
- **CA2** Dada una cuadrilla `Asignada`, entonces HTTP 409 `CUADRILLA_NO_DISPONIBLE`.
- **CA3** Dada una interrupción `Probable` o `Restablecida`, entonces HTTP 409 `ESTADO_INVALIDO`; si está `Cerrada` o `Cancelada`, HTTP 409 `INTERRUPCION_CERRADA`.
- **CA4** Dada una interrupción que ya tiene cuadrilla, entonces HTTP 409 `INTERRUPCION_CON_CUADRILLA`.
- **CA5** Una cuadrilla inexistente devuelve HTTP 404.
- **CA6** Dadas dos asignaciones simultáneas de `CU-01` a interrupciones distintas, solo una se acepta.
- **CA7** Al restablecer o cancelar la interrupción, la cuadrilla vuelve a `Disponible`.

### HU-007: Cambiar el estado de una interrupción
**Como** despachador, **quiero** cambiar el estado **para** reflejar el avance de la atención. **Prioridad:** P0 · **Trazabilidad:** RF-007, RN-004, D-11
- **CA1** `Probable→Confirmada` y `Confirmada→En atención` (con cuadrilla) responden HTTP 200 con el nuevo estado.
- **CA2** `Confirmada→En atención` sin cuadrilla responde HTTP 409 `SIN_CUADRILLA`.
- **CA3** Un salto (`Confirmada→Restablecida`, `Probable→En atención`) o un retroceso responde HTTP 409 `TRANSICION_INVALIDA`.
- **CA4** `Cancelada` exige `motivo` (HTTP 422 si falta) y solo se permite desde `Probable` o `Confirmada`.
- **CA5** Un estado fuera de la lista responde HTTP 422.
- **CA6** Cualquier cambio sobre una interrupción `Cerrada` o `Cancelada` responde HTTP 409 `INTERRUPCION_CERRADA`.
- **CA7** Dos cambios simultáneos sobre la misma interrupción: solo uno se aplica y el otro recibe HTTP 409.

### HU-008: Restablecer, cerrar y medir
**Como** supervisor, **quiero** restablecer y cerrar una interrupción con su duración y clientes afectados **para** medir el impacto. **Prioridad:** P0 · **Trazabilidad:** RF-008, RN-005, RN-006, D-12
- **CA1** Dada una interrupción `En atención` con `inicio` 2 horas atrás, al pasar a `Restablecida` la duración es de 120 minutos y no es compensable.
- **CA2** Dada una duración de 240 minutos, `compensable` es falso; de 241 minutos, es verdadero.
- **CA3** Dado un `restablecida_en` anterior al `inicio` o futuro, entonces HTTP 422.
- **CA4** Los `clientes_afectados` son los suministros del alimentador (por ejemplo, 10 en `AL-01`).
- **CA5** `Restablecida→Cerrada` deja la interrupción inmodificable y los reportes vinculados pasan a `Resuelto`.
- **CA6** Después del cierre, el alimentador queda libre para una nueva interrupción y los suministros vuelven a `CON_SERVICIO`.

### HU-009: Notificar a clientes afectados
**Como** cliente, **quiero** recibir una notificación cuando cambie el estado **para** estar informado. **Prioridad:** P1 · **Trazabilidad:** RF-009, D-13
- **CA1** Al confirmarse una interrupción en `AL-01` se registran 10 notificaciones, una por suministro, con canal `SMS_SIMULADO`.
- **CA2** Cada cambio a `En atención`, `Restablecida` o `Cancelada` registra una notificación por suministro.
- **CA3** Un cambio de hora estimada registra una notificación por suministro; si la hora no cambió, no registra ninguna.
- **CA4** Una interrupción `Probable` no genera notificaciones.
- **CA5** El suministro `40010010`, sin teléfono, recibe una notificación con estado `SIN_TELEFONO` y no interrumpe al resto.
- **CA6** Una hora estimada de un cambio debe ser futura y de máximo 24 h; si no, HTTP 422. Solo aplica a interrupciones `Confirmada` o `En atención` no programadas (otro estado: HTTP 409 `ESTADO_INVALIDO`; programada: HTTP 409 `OPERACION_NO_PERMITIDA`).

### HU-010: Ver indicadores
**Como** supervisor, **quiero** ver indicadores **para** tomar decisiones. **Prioridad:** P1 · **Trazabilidad:** RF-010, D-14
- **CA1** Con 2 interrupciones activas (10 y 5 suministros), `activas` es 2 y `clientes_afectados_activos` es 15.
- **CA2** Sin interrupciones cerradas, `duracion_promedio_min` es `null` y `compensables` es 0.
- **CA3** Con cerradas de 60 y 180 minutos, el promedio es 120.
- **CA4** Los indicadores solo los ve el supervisor: despachador y operador reciben HTTP 403.

### HU-011: Iniciar sesión y control por rol
**Como** personal, **quiero** iniciar sesión **para** usar solo lo que me corresponde. **Prioridad:** P0 · **Trazabilidad:** RF-011, RNF-005, D-15
- **CA1** Con usuario y clave correctos recibo un token válido por 60 minutos y mi rol.
- **CA2** Con clave incorrecta recibo HTTP 401 con el mismo mensaje para usuario inexistente y clave errónea.
- **CA3** Tras 5 fallos consecutivos, la cuenta se bloquea 15 minutos (HTTP 423), incluso con la clave correcta.
- **CA4** Un token ausente, alterado o vencido recibe HTTP 401.
- **CA5** Cada operación respeta la matriz de permisos de la sección 3 (HTTP 403 si el rol no corresponde).
- **CA6** Un inicio de sesión correcto reinicia el contador de fallos.

### HU-012: Auditar cambios
**Como** supervisor, **quiero** ver el historial de cambios **para** saber quién hizo qué. **Prioridad:** P1 · **Trazabilidad:** RF-012, D-16
- **CA1** Cada creación, cambio de estado, asignación y cambio de hora estimada genera un registro con usuario, acción, antes, después y fecha.
- **CA2** Un reporte de cliente se audita con el usuario `publico`.
- **CA3** `PUT` y `DELETE` sobre auditoría o interrupciones responden HTTP 405.
- **CA4** La consulta de auditoría puede filtrarse por la interrupción; solo la ve el supervisor (HTTP 403 para otros).
- **CA5** Un intento fallido (por ejemplo, una transición inválida) no genera registro de cambio.

---

## 6. Criterios clave en Gherkin (esquemas con valores límite)

```gherkin
Característica: HU-001 Reportar falta de luz

  Esquema del escenario: Validar el formato del número de suministro
    Dado que el cliente completa el reporte con teléfono "987654321"
    Cuando envía el suministro "<suministro>"
    Entonces el sistema responde HTTP <http> con código "<codigo>"

    Ejemplos:
      | suministro | http | codigo                     |
      | 40010001   | 201  | (seguimiento R-nnnnnn)     |
      | 1234567    | 422  | FORMATO_INVALIDO           |
      | 400100011  | 422  | FORMATO_INVALIDO           |
      | ABCDEFGH   | 422  | FORMATO_INVALIDO           |
      | 99999999   | 404  | SUMINISTRO_NO_ENCONTRADO   |

  Escenario: Reporte duplicado
    Dado que el suministro "40010001" tiene un reporte en estado "Abierto"
    Cuando el cliente envía otro reporte para "40010001"
    Entonces el sistema responde HTTP 200 con duplicado true y el mismo seguimiento
    Y no se crea un nuevo registro

Característica: HU-004 Programar interrupción

  Esquema del escenario: Validar anticipación y duración
    Dado que el despachador está autenticado
    Cuando programa un corte con anticipación de <anticipacion> y duración de <duracion>
    Entonces el sistema responde HTTP <http> con código "<codigo>"

    Ejemplos:
      | anticipacion | duracion  | http | codigo                    |
      | 47 h 59 min  | 4 h       | 422  | ANTICIPACION_INSUFICIENTE |
      | 48 h         | 4 h       | 201  | (Confirmada)              |
      | 72 h         | 12 h      | 201  | (Confirmada)              |
      | 72 h         | 12 h 1 min| 422  | DURACION_EXCEDIDA         |

Característica: HU-008 Medir duración y compensación

  Esquema del escenario: Marcar interrupciones compensables
    Dado una interrupción En atención con inicio hace <duracion> minutos
    Cuando el despachador la restablece con esa duración
    Entonces el sistema registra compensable "<compensable>"

    Ejemplos:
      | duracion | compensable |
      | 239      | false       |
      | 240      | false       |
      | 241      | true        |

Característica: HU-005 Agrupar reportes

  Esquema del escenario: Crear interrupción Probable por reportes
    Dado un alimentador "AL-02" sin interrupción activa
    Cuando llegan <n> reportes de suministros distintos en 30 minutos
    Entonces el sistema crea <creadas> interrupción(es) Probable

    Ejemplos:
      | n | creadas |
      | 1 | 0       |
      | 2 | 0       |
      | 3 | 1       |
      | 5 | 1       |

Característica: HU-007 Concurrencia en cambios de estado

  Escenario: Dos cambios simultáneos sobre la misma interrupción
    Dado una interrupción Confirmada con cuadrilla asignada
    Cuando se envían a la vez "En atención" y "Cancelada"
    Entonces una petición responde HTTP 200 y la otra HTTP 409
    Y el estado final es uno solo de los dos
```


---

## 7. Anexo — Panel interno web (versión 2.1)

**Decisión D-19 (respuesta del PO a H-25):** el personal opera SIGIE desde un **panel web interno** en `/panel`, con inicio de sesión. Las secciones visibles dependen del rol, pero **la autorización la decide siempre el servidor** (la pantalla solo oculta lo que no corresponde).

| Sección del panel | Operador | Despachador | Supervisor | HU |
|---|---|---|---|---|
| Lista de interrupciones (filtro por estado) | Sí | Sí | Sí | HU-007 |
| Registrar / programar interrupción | No | Sí | Sí | HU-003, HU-004 |
| Gestionar: asignar cuadrilla, cambiar estado, hora estimada | No | Sí | Sí | HU-006, HU-007, HU-008 |
| Notificaciones | No | Sí | Sí | HU-009 |
| Indicadores y auditoría | No | No | Sí | HU-010, HU-012 |

**Criterios de aceptación de la interfaz (CA-UI):**
- **CA-UI-1:** tras ingresar, el panel muestra el usuario y el rol, y solo las secciones de la tabla anterior.
- **CA-UI-2:** toda respuesta de error del servidor se muestra con su código HTTP y su código de error (por ejemplo `422 HORA_ESTIMADA_INVALIDA`).
- **CA-UI-3:** al cerrar sesión se muestra solo el ingreso y la tabla de interrupciones se vacía.
- **CA-UI-4:** si el servidor responde `403 SIN_PERMISO`, no se crea ni cambia nada, aunque la sección se haya forzado a mostrar.
- **CA-UI-5 `[SUPUESTO]`:** la sesión no se conserva al recargar la página (el token vive solo en memoria); el usuario vuelve a ingresar.

```gherkin
Característica: Panel interno por rol

  Esquema del escenario: Secciones visibles según el rol
    Dado que ingreso al panel con el usuario "<usuario>"
    Cuando el servidor devuelve el rol "<rol>"
    Entonces veo las secciones "<secciones>" y no veo "<ocultas>"

    Ejemplos:
      | usuario      | rol         | secciones                                | ocultas                          |
      | operador1    | operador    | lista                                    | registrar, gestionar, notificaciones, supervisión |
      | despachador1 | despachador | lista, registrar, gestionar, notificaciones | supervisión                   |
      | supervisor1  | supervisor  | todas                                    | ninguna                          |
```

**Preguntas del Three Amigos aún abiertas (se verifican en exploratorio):** conducta con sesión vencida, doble clic, teclado y celular (H-26 a H-28).


---

## 8. Anexo — Decisiones del ciclo 2 (respuestas del PO a los hallazgos del ciclo 1)

| ID | Decisión | Responde a | HU afectada |
|---|---|---|---|
| D-20 | Al pasar a **Restablecida**, los reportes vinculados pasan a Resuelto; un cliente que reporta de nuevo genera un reporte nuevo (reincidencia). | FIND-01 | HU-001, HU-008 |
| D-21 | El bloqueo por 5 intentos fallidos se aplica también a usuarios inexistentes (misma respuesta 401 y luego 423). | FIND-05 | HU-011 |
| D-22 | Al bloquear una cuenta se revocan sus tokens vigentes. | FIND-08 | HU-011 |
| D-23 | Un reporte sin agrupar **vence a los 30 minutos** (30 min exactos sigue vigente; 31 min ya vence) y deja de bloquear al suministro. | FIND-02 | HU-001, HU-005 |
| D-24 | Una programada no pasa a En atención antes de su hora de inicio (`409 AUN_NO_INICIA`); la duración nunca es negativa. | FIND-03 | HU-004, HU-007, HU-008 |
| D-25 | El cuerpo de una solicitud admite como máximo 16 KB (`413 CUERPO_DEMASIADO_GRANDE`). | FIND-12 | RNF-004 |
| D-26 | Suministro y teléfono aceptan solo dígitos ASCII `0-9`. | FIND-10, FIND-11 | HU-001, HU-002 |
| D-27 | El panel conserva la sesión al recargar mientras la pestaña siga abierta, avisa cuando la sesión vence y bloquea las acciones mientras están en curso (evita el doble clic). Reemplaza a CA-UI-5. | FIND-11 a 15 del panel | HU-011, HU-003 |
| D-28 | **Riesgo aceptado en v1.0:** reportes anónimos pueden crear una interrupción Probable (FIND-04) y un atacante puede bloquear una cuenta con intentos fallidos (FIND-06). Mitigación prevista para la versión real: verificación del reportante (OTP) y bloqueo por usuario más origen. | FIND-04, FIND-06 | HU-005, HU-011 |
| D-29 | **Entrada por defecto con inicio de sesión:** la dirección raíz (`/`) abre siempre el formulario de usuario y clave; sin sesión no se ve ninguna otra opción. Dentro, **todos los perfiles** (operador, despachador, supervisor) ven la sección «Reportar un corte o consultar un suministro», además de las opciones propias de su rol. El reporte hecho con sesión queda auditado a nombre del usuario. El portal sin sesión se mantiene en `/portal` para clientes sin usuario. | Pedido del usuario del sistema | HU-001, HU-002, HU-011 |

```gherkin
Característica: Reincidencia y vencimiento de reportes

  Esquema del escenario: Un cliente reporta de nuevo
    Dado que el suministro "40010001" tiene un reporte <situacion_del_reporte>
    Cuando el cliente reporta otra vez el suministro "40010001"
    Entonces el sistema responde HTTP <http> con duplicado "<duplicado>"

    Ejemplos:
      | situacion_del_reporte                              | http | duplicado |
      | Vinculado a una interrupción En atención           | 200  | true      |
      | Vinculado a una interrupción ya Restablecida       | 201  | false     |
      | Abierto desde hace 30 minutos                      | 200  | true      |
      | Abierto desde hace 31 minutos                      | 201  | false     |

Característica: Inicio de una programada

  Esquema del escenario: Pasar a En atención según el momento
    Dado una programada con inicio "T0+72 h" y una cuadrilla asignada
    Cuando el despachador pasa a En atención en "<momento>"
    Entonces el sistema responde HTTP <http> <codigo>

    Ejemplos:
      | momento      | http | codigo         |
      | inicio − 1 min | 409 | AUN_NO_INICIA |
      | inicio       | 200  | -              |
```


### Criterios de aceptación de D-29 (Gherkin)

```gherkin
Característica: Entrada por defecto con inicio de sesión y reporte desde cualquier perfil

  Escenario: AC-D29-01 - La raíz muestra solo el inicio de sesión
    Dado que no hay una sesión iniciada
    Cuando se abre la dirección "/"
    Entonces solo se ve el formulario de usuario y clave
    Y las secciones de reporte, lista, gestión, notificaciones y supervisión permanecen ocultas

  Esquema del escenario: AC-D29-02 - Todos los perfiles pueden reportar un corte
    Dado que ingresó el usuario "<usuario>" con rol "<rol>"
    Entonces ve la sección "Reportar un corte o consultar un suministro"
    Cuando reporta el suministro "40030001" con teléfono "987654321"
    Entonces el sistema responde "HTTP 201" con un seguimiento "R-000001"
    Y la auditoría registra CREAR_REPORTE a nombre de "<usuario>"

    Ejemplos:
      | usuario      | rol         |
      | operador1    | operador    |
      | despachador1 | despachador |
      | supervisor1  | supervisor  |

  Escenario: AC-D29-03 - Consultar un suministro dentro de la sesión
    Dado que ingresó "despachador1" y el alimentador AL-02 tiene un corte confirmado
    Cuando consulta los suministros "40010001" y "40020001"
    Entonces "40010001" muestra CON_SERVICIO y "40020001" muestra SIN_SERVICIO
```

Casos que la verifican: TC-114, TC-115 y TC-116.
