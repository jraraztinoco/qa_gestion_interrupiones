# Auditoría de las Historias de Usuario Base — SIGIE

**Fuente:** `3_Historias_Usuario_Base_SIGIE.md` v1.0, contrastada con `2_Lista_requerimientos_SIGIE.md` v1.0
**Método:** skill `auditar-requisitos-edge-cases` (INVEST, ambigüedades, omisiones, flujos huérfanos, edge cases en 6 categorías).
**Quality Gate 1:** las preguntas al Product Owner se resolvieron como decisiones `D-xx`, marcadas `[SUPUESTO]` porque el PO es el propio alumno. Quedan registradas en la sección 1 de `4_Historias_Usuario_Refinadas_SIGIE.md`.

## 1. Diagnóstico general

**Madurez para QA: requiere aclaraciones.** Las 12 historias tienen trazabilidad a algún requerimiento, pero ninguna se puede probar tal como está escrita: casi todos los criterios usan palabras sin valor medible ("suficiente", "mucho", "varios", "disponible").

| Criterio INVEST | Resultado | Historias con falla |
|---|---|---|
| Independiente | Parcial | HU-005 (necesita HU-003), HU-009 (necesita HU-007), HU-010 y HU-012 (necesitan HU-011) |
| Negociable | Cumple | — |
| Valiosa | Cumple | — |
| Estimable | Parcial | HU-005, HU-009 (reglas sin definir) |
| Pequeña | Parcial | HU-007 mezcla estados, asignación y cancelación |
| Comprobable | **Falla** | HU-001 a HU-012 (criterios sin cifras) |

### 1.1 Scorecard INVEST por historia (1 = deficiente, 5 = óptimo)

| HU | I | N | V | E | S | T | Justificación de E y T |
|---|---|---|---|---|---|---|---|
| 001 | 4 | 4 | 5 | 3 | 4 | 2 | No define formatos ni "no se duplica"; criterios sin valores. |
| 002 | 5 | 4 | 5 | 3 | 5 | 2 | "No se muestran mis datos" no lista campos; falta el caso de corte programado. |
| 003 | 4 | 4 | 5 | 2 | 4 | 2 | Sin reglas de la hora estimada ni de causas; no dice qué pasa si ya hay una interrupción. |
| 004 | 4 | 4 | 4 | 2 | 4 | 2 | "Suficiente" y "demasiado" no son medibles (RN-002 sí da 48 h y 12 h). |
| 005 | 3 | 3 | 4 | 2 | 3 | 2 | "Varios" sin número ni ventana; depende de HU-003; riesgo de concurrencia. |
| 006 | 4 | 4 | 4 | 2 | 4 | 2 | "Disponible" sin definir; no dice cuándo se libera. |
| 007 | 4 | 3 | 4 | 2 | 2 | 2 | Mezcla estados, asignación y cancelación; faltan las transiciones válidas. |
| 008 | 3 | 4 | 5 | 2 | 3 | 2 | "Si dura mucho" sin umbral; sin definir el inicio de la medición. |
| 009 | 3 | 4 | 4 | 3 | 4 | 2 | No dice a quién ni cuándo exactamente; sin manejo de clientes sin teléfono. |
| 010 | 3 | 4 | 4 | 3 | 4 | 2 | "Duración promedio" sin población ni caso vacío. |
| 011 | 5 | 4 | 5 | 2 | 3 | 2 | Sin política de bloqueo, vigencia ni matriz de permisos. |
| 012 | 3 | 4 | 4 | 3 | 4 | 2 | Sin contenido del registro ni mecanismo de inmutabilidad. |

## 2. Hallazgos

| ID | Sev. | HU | Hallazgo | Decisión |
|---|---|---|---|---|
| H-01 | Alta | 001 | No se define el formato del número de suministro ni qué pasa si no existe. | D-01 |
| H-02 | Media | 001 | No se define el formato del teléfono ni el largo de la descripción. | D-02 |
| H-03 | Alta | 001 | "No se duplica": no dice qué recibe el cliente en ese caso ni cuándo deja de ser duplicado. | D-03, D-05 |
| H-04 | Baja | 001 | "Número de seguimiento" sin formato. | D-04 |
| H-05 | Alta | 002 | No dice qué ve un cliente cuyo corte es programado a futuro, ni si su alimentador no tiene corte. | D-06 |
| H-06 | Alta | 002 | "No se muestran datos personales" no enumera qué campos están prohibidos. | D-06 |
| H-07 | Alta | 003 | Faltan reglas de la hora estimada (pasado, lejana) y la lista de causas. | D-07 |
| H-08 | Alta | 003 | No dice qué pasa si ya existe una interrupción activa en el alimentador. | D-07 |
| H-09 | Alta | 004 | "Anticipación suficiente" y "demasiado" no tienen valor; la RN-002 sí (48 h y 12 h). | D-08 |
| H-10 | Media | 004 | No se define el cruce entre dos cortes programados del mismo alimentador. | D-08 |
| H-11 | Alta | 005 | "Varios reportes" no tiene valor; RN-007 dice tres, sin ventana de tiempo. | D-09 |
| H-12 | Alta | 005 | Concurrencia: dos terceros reportes simultáneos podrían crear dos interrupciones. | D-09 |
| H-13 | Alta | 006 | "Disponible" no está definido; no dice en qué estados se puede asignar ni cuándo se libera. | D-10 |
| H-14 | Alta | 007 | Faltan las transiciones válidas, el motivo de cancelación y la condición de "En atención". | D-11 |
| H-15 | Alta | 008 | No se define el instante de inicio para medir duración ni cómo se registra una restitución tardía. | D-12 |
| H-16 | Alta | 008 | "Dura mucho" no tiene valor; RN-005 dice 4 horas sin precisar si el límite es "más de" o "desde". | D-12 |
| H-17 | Media | 008 | No se define cómo se calculan los clientes afectados. | D-12 |
| H-18 | Media | 009 | No dice a quién se notifica en una interrupción Probable, ni qué pasa con clientes sin teléfono. | D-13 |
| H-19 | Media | 009 | No evita notificaciones repetidas si el valor no cambió. | D-13 |
| H-20 | Media | 010 | "Duración promedio" no dice sobre qué interrupciones ni qué muestra si no hay ninguna. | D-14 |
| H-21 | Alta | 011 | No hay política de bloqueo, de vigencia del token ni matriz rol–operación. | D-15 |
| H-22 | Media | 012 | No define qué se registra (antes/después), ni cómo se impide editar. | D-16 |
| H-23 | Media | todas | Sin formato de errores ni códigos HTTP. | D-17 |
| H-24 | Baja | todas | Sin definición de zona horaria. | D-18 |

## 3. Escenarios alternativos y omisiones

| ID | Escenario no contemplado | HU |
|---|---|---|
| ALT-01 | El cliente reporta, la luz vuelve y el reporte queda abierto (se resuelve al cerrar la interrupción). | 001, 008 |
| ALT-02 | Se cancela una interrupción Probable (falsa alarma) con sus reportes vinculados. | 007 |
| ALT-03 | Un despachador cancela una interrupción con cuadrilla asignada: la cuadrilla debe liberarse. | 006, 007 |
| ALT-04 | Se cambia la hora estimada de restablecimiento: hay que avisar a los clientes. | 009 |
| ALT-05 | Reporte de un suministro cuyo alimentador tiene un corte programado vigente. | 001, 004 |

## 4. Edge cases

| ID | Categoría | Caso | HU | Severidad |
|---|---|---|---|---|
| EC-01 | Datos | Suministro con 7 y 9 dígitos; con letras; con espacios; vacío. | 001 | Media |
| EC-02 | Datos | Descripción de 200 y 201 caracteres; con emojis y comillas. | 001 | Baja |
| EC-03 | Datos | Teléfono que empieza con 8; de 8 y 10 dígitos. | 001 | Media |
| EC-04 | Límites | Programada con anticipación de 47 h 59 min y de 48 h; duración de 12 h y 12 h 1 min. | 004 | Alta |
| EC-05 | Límites | Duración de 240 y 241 minutos para el umbral compensable. | 008 | Alta |
| EC-06 | Límites | Dos reportes y tres reportes de suministros distintos; el mismo suministro tres veces. | 005 | Media |
| EC-07 | Concurrencia | Cinco reportes simultáneos del mismo alimentador: debe existir una sola interrupción. | 005 | Alta |
| EC-08 | Concurrencia | Dos despachadores asignan la misma cuadrilla a la vez. | 006 | Alta |
| EC-09 | Concurrencia | Dos cambios de estado simultáneos sobre la misma interrupción. | 007 | Alta |
| EC-10 | Seguridad | Operador intenta crear una interrupción; cliente consulta con un número ajeno. | 003, 002 | Alta |
| EC-11 | Seguridad | Token vencido, alterado o ausente; cinco claves erróneas seguidas. | 011 | Alta |
| EC-12 | Seguridad | Respuesta pública que filtra nombre, dirección o teléfono. | 002 | Alta |
| EC-13 | Estado | Modificar una interrupción Cerrada o Cancelada. | 007, 008 | Media |
| EC-14 | Datos | Suministro sin teléfono registrado dentro de un corte: la notificación no debe fallar. | 009 | Media |
| EC-15 | Integración | Auditoría: un intento de editar o borrar un registro. | 012 | Media |

## 5. Preguntas críticas para el refinamiento (Three Amigos)

**Para el Product Owner**
1. ¿Desde cuántos reportes de suministros distintos, y en qué ventana de tiempo, se presume una interrupción, y puede un cliente ver ese estado público antes de que el despachador la confirme?
2. Cuando una interrupción pasa a Restablecida pero un cliente sigue sin luz, ¿puede volver a reportar y se abre un nuevo reporte, o se le informa el reporte anterior?

**Para el Tech Lead / Arquitecto**
3. ¿Cómo se garantiza, bajo concurrencia, que un alimentador tenga una sola interrupción activa y que una cuadrilla no se asigne dos veces (bloqueo, restricción única, transacción)?
4. ¿El bloqueo de cuenta se aplica por usuario o por IP, cuánto dura el token y qué códigos HTTP se devuelven (401, 403, 423) sin permitir enumerar usuarios?

## 6. Respuestas del Product Owner

Las 18 decisiones D-01 a D-18 de la sección 1 del documento refinado responden los hallazgos H-01 a H-24. Quedan pendientes de validación real con el negocio: umbral de 3 reportes y ventana de 30 minutos (D-09), umbral compensable de 4 horas (D-12) y canal real de notificación (D-13). Las preguntas 2 y 4 no quedaron cerradas del todo en la v2.0 y se retoman en las pruebas exploratorias.


## 7. Anexo de auditoría — canal de atención (panel interno web)

**Hallazgo H-25 (Alta, categoría Omisión de requisito):** las 12 HU base describen funciones del personal (registrar, programar, asignar, cambiar estados, notificaciones, indicadores, auditoría) pero no definen el **canal** por el que se usan. Sin esa definición, la primera versión del sistema solo ofreció esas funciones por API y la web solo atendía al cliente. Riesgo: el personal no puede operar el sistema y no hay una vía visible para validar los permisos por rol.

**Hallazgos H-26 a H-28 (Media), detectados al revisar la definición del panel:**
- H-26: no se define qué pasa en pantalla cuando la sesión vence con el panel abierto (afecta HU-011).
- H-27: no se define la protección ante doble clic en acciones críticas como registrar o cambiar estado (concurrencia de interfaz; afecta HU-003 y HU-007).
- H-28: no se definen requisitos de uso: teclado (Enter para ingresar), celular y conservación de la sesión al recargar.

**Edge cases nuevos:**

| ID | Categoría | Caso límite concreto | Severidad |
|---|---|---|---|
| EC-16 | Seguridad | Operador muestra por consola la sección de registro y pulsa Registrar | Alta |
| EC-17 | Tiempo | Token vence con el panel abierto y se pulsa Actualizar lista | Media |
| EC-18 | Concurrencia | Doble clic en Registrar con datos válidos | Media |
| EC-19 | Entorno | Pantalla de 375 px con la tabla de 8 columnas | Baja |
| EC-20 | Operación | Enter en el campo de clave en vez del botón | Baja |

**Preguntas nuevas para el Product Owner (Three Amigos):** (1) ¿La sesión debe conservarse al recargar la página o basta con volver a ingresar? (2) ¿El panel debe usarse desde celular en terreno?


## 8. Reauditoría tras el ciclo 1 (respuestas del Product Owner)

Los hallazgos de las exploratorias confirmaron las preguntas que la sesión Three Amigos había dejado abiertas (ciclo de un reporte tras restablecer, vigencia de reportes y reglas de las programadas). Las respuestas quedaron como decisiones **D-20 a D-28** (`4_Historias_Usuario_Refinadas_SIGIE.md`, anexo 8).

| Hallazgo H- | Decisión | Resultado |
|---|---|---|
| H-26 (sesión vencida sin aviso) | D-27 | Aviso y regreso al ingreso |
| H-27 (doble clic) | D-27 | Acción bloqueada mientras está en curso |
| H-28 (teclado, celular, recarga) | D-27 | Enter inicia sesión, pantalla adaptable y sesión conservada al recargar |
| Pregunta PO 1 del anexo 7 | D-27 | La sesión se conserva mientras la pestaña esté abierta |
| Pregunta PO 2 del anexo 7 | D-27 | El panel debe funcionar en celular (375 px) |

**Lección de calidad:** la auditoría inicial (24 hallazgos) no previó ninguno de los 3 defectos Alta; los descubrió la exploración. Para la próxima auditoría conviene sumar una revisión específica del **ciclo de vida de los datos** (qué pasa con cada registro cuando cambia el estado de su padre) y de las **reglas de tiempo** (vigencia, vencimiento y ventanas).
