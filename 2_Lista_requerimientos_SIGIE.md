# Lista de requerimientos — SIGIE (Sistema de Gestión de Interrupciones Eléctricas)

**Versión:** 1.0 · **Fecha:** 17 de diciembre de 2026
**Caso de negocio:** LuzAndina Distribución S.A. (empresa ficticia, distribuidora eléctrica regional)
**Tipo de solución:** aplicación web con API REST, para registrar, atender y comunicar cortes de energía.

---

## 1. Propósito

Centralizar el ciclo de vida de una interrupción del suministro eléctrico: desde que un cliente reporta la falta de luz (o la empresa programa un corte por mantenimiento), hasta que se restablece el servicio y se cierra el evento con su duración e impacto medidos. Hoy los reportes llegan por teléfono y redes sociales, se anotan en hojas separadas, no se agrupan por zona y el cliente no sabe cuándo volverá la luz.

## 2. Objetivos de negocio

| ID | Objetivo |
|---|---|
| OBJ-01 | Reducir el tiempo entre el primer reporte y la confirmación de la interrupción. |
| OBJ-02 | Evitar duplicidad de reportes y de cuadrillas enviadas al mismo lugar. |
| OBJ-03 | Informar al cliente el estado y la hora estimada de restablecimiento. |
| OBJ-04 | Medir duración y clientes afectados de cada interrupción, para reportar indicadores y detectar casos compensables. |
| OBJ-05 | Dejar trazabilidad de quién cambió qué y cuándo. |

## 3. Alcance

**Incluido (MVP):** reportes de clientes, interrupciones programadas y no programadas, agrupación por alimentador, cuadrillas, estados, cierre con métricas, notificaciones, indicadores, roles y auditoría.
**Fuera de alcance:** telemetría de red (SCADA), facturación y compensaciones económicas reales, mapas geográficos, app móvil, integración con WhatsApp o SMS reales (las notificaciones se registran en una bandeja simulada).

## 4. Actores

| Actor | Descripción |
|---|---|
| Cliente | Titular de un suministro. No inicia sesión: reporta y consulta con su número de suministro. |
| Operador de atención | Registra reportes recibidos por teléfono. |
| Despachador | Crea y gestiona interrupciones, asigna cuadrillas. |
| Supervisor | Todo lo del despachador, más indicadores y auditoría. |

## 5. Requerimientos funcionales

| ID | Prioridad | Requerimiento |
|---|---|---|
| RF-001 | P0 | El sistema permitirá registrar un reporte de falta de suministro con número de suministro, teléfono de contacto y descripción opcional. |
| RF-002 | P0 | El sistema detectará un reporte duplicado (mismo suministro con un reporte abierto) y no creará otro. |
| RF-003 | P0 | El sistema permitirá consultar el estado de un suministro con su número, sin exponer datos personales. |
| RF-004 | P0 | El sistema permitirá crear interrupciones no programadas y programadas, con alimentador afectado, causa y hora estimada de restablecimiento. |
| RF-005 | P0 | El sistema vinculará cada reporte a la interrupción activa de su alimentador; si no hay y se acumulan reportes suficientes, creará una interrupción en estado Probable. |
| RF-006 | P1 | El sistema permitirá asignar una cuadrilla disponible a una interrupción. |
| RF-007 | P0 | El sistema controlará los estados de la interrupción y sus transiciones válidas. |
| RF-008 | P0 | El sistema permitirá restablecer y cerrar una interrupción, calculando duración y clientes afectados, y marcando las que superen el umbral compensable. |
| RF-009 | P1 | El sistema registrará una notificación para cada cliente afectado cuando cambie el estado o la hora estimada. |
| RF-010 | P1 | El sistema mostrará indicadores: interrupciones activas, clientes afectados, duración promedio y casos compensables. |
| RF-011 | P0 | El sistema autenticará al personal y restringirá cada operación según su rol. |
| RF-012 | P1 | El sistema registrará en una auditoría inmutable cada creación o cambio de estado, con usuario y fecha. |

## 6. Requerimientos no funcionales

| ID | Requerimiento |
|---|---|
| RNF-001 | La consulta pública debe responder en menos de 2 segundos con 50 consultas simultáneas. |
| RNF-002 | La consulta pública no debe mostrar nombre, dirección ni teléfono del titular. |
| RNF-003 | Todas las fechas se almacenan en UTC y se muestran en hora de Lima (UTC-5). |
| RNF-004 | La API debe devolver errores con formato uniforme (código, mensaje) y nunca trazas internas. |
| RNF-005 | Los endpoints internos exigen token; un token vencido o inválido se rechaza. |
| RNF-006 | Los datos de prueba son sintéticos; no se usan datos reales de clientes. |

## 7. Reglas de negocio iniciales

| ID | Regla |
|---|---|
| RN-001 | El número de suministro tiene exactamente 8 dígitos. |
| RN-002 | Una interrupción programada se crea con al menos 48 horas de anticipación y dura como máximo 12 horas. |
| RN-003 | Una cuadrilla solo puede estar en una interrupción activa a la vez. |
| RN-004 | Una interrupción solo avanza por transiciones válidas; no se puede saltar etapas. |
| RN-005 | Si la duración supera 4 horas, la interrupción se marca como compensable. |
| RN-006 | Un cierre es definitivo: una interrupción Cerrada no se modifica. |
| RN-007 | Tres reportes de suministros distintos del mismo alimentador, sin interrupción activa, generan una interrupción Probable. |

## 8. Entidades principales

Suministro (número, alimentador, zona, estado de servicio), Reporte, Interrupción, Cuadrilla, Notificación, Usuario, Registro de auditoría.

## 9. Decisiones pendientes de validación

Umbral de 3 reportes (RN-007), umbral de 4 horas (RN-005), anticipación de 48 horas (RN-002) y canal real de notificación. Se asumen los valores indicados para poder diseñar y probar.

---

## Adenda v1.1 — Canal de uso (hallazgo H-25 de la auditoría)

| ID | Requerimiento |
|---|---|
| RF-13 | El personal (operador, despachador y supervisor) opera el sistema desde un **panel web interno** con inicio de sesión; las secciones visibles dependen del rol. |
| RF-14 | El cliente consulta su suministro y reporta la falta de luz desde un **portal web público** sin iniciar sesión. |
| RF-15 | La dirección raíz del sistema abre el **inicio de sesión**; dentro, **todos los perfiles** pueden reportar un corte y consultar un suministro, además de las opciones propias de su rol (D-29). El portal público sin sesión se mantiene en `/portal`. |
| RNF-007 | La interfaz muestra el código HTTP y el código de error de toda respuesta rechazada, y la autorización se decide siempre en el servidor, no en la pantalla. |

Detalle y criterios de aceptación: secciones 7 y 8 (D-29) de `4_Historias_Usuario_Refinadas_SIGIE.md`.
