# Historias de Usuario Base — SIGIE

**Versión:** 1.0 (base, previa a la auditoría) · **Fecha:** 17 de diciembre de 2026
**Fuente:** `2_Lista_requerimientos_SIGIE.md` v1.0

Estas son las historias en su primera redacción. Se auditan en `docs/01_auditoria_HU.md` y se refinan en `4_Historias_Usuario_Refinadas_SIGIE.md`.

---

## HU-001: Reportar falta de luz
**Como** cliente, **quiero** reportar que no tengo luz **para** que la empresa sepa que tengo un problema.
**Criterios de aceptación**
1. Ingreso mi número de suministro y mi teléfono.
2. El sistema guarda mi reporte y me da un número de seguimiento.
3. Si ya reporté, no se duplica.
**Trazabilidad:** RF-001, RF-002, RN-001

## HU-002: Consultar estado de mi suministro
**Como** cliente, **quiero** consultar el estado de mi suministro **para** saber si hay un corte y cuándo vuelve la luz.
**Criterios de aceptación**
1. Ingreso mi número de suministro y veo el estado.
2. Se muestra la hora estimada de restablecimiento.
3. No se muestran mis datos personales.
**Trazabilidad:** RF-003, RNF-002

## HU-003: Registrar interrupción no programada
**Como** despachador, **quiero** registrar una interrupción **para** gestionar la atención.
**Criterios de aceptación**
1. Indico alimentador, causa y hora estimada de restablecimiento.
2. La interrupción queda registrada.
**Trazabilidad:** RF-004

## HU-004: Programar interrupción por mantenimiento
**Como** despachador, **quiero** programar un corte **para** avisar a los clientes con tiempo.
**Criterios de aceptación**
1. Indico alimentador, fecha de inicio y fin.
2. Debe programarse con anticipación suficiente.
3. No puede durar demasiado.
**Trazabilidad:** RF-004, RN-002

## HU-005: Agrupar reportes en una interrupción
**Como** despachador, **quiero** que los reportes de una misma zona se agrupen **para** no atender el mismo problema varias veces.
**Criterios de aceptación**
1. Los reportes del mismo alimentador se asocian a la interrupción activa.
2. Si hay varios reportes y no hay interrupción, el sistema crea una.
**Trazabilidad:** RF-005, RN-007

## HU-006: Asignar cuadrilla
**Como** despachador, **quiero** asignar una cuadrilla a una interrupción **para** que la atienda.
**Criterios de aceptación**
1. Elijo una cuadrilla disponible.
2. Una cuadrilla no puede estar en dos interrupciones.
**Trazabilidad:** RF-006, RN-003

## HU-007: Cambiar el estado de una interrupción
**Como** despachador, **quiero** cambiar el estado de una interrupción **para** reflejar el avance.
**Criterios de aceptación**
1. Los estados son Probable, Confirmada, En atención, Restablecida, Cerrada y Cancelada.
2. No se pueden saltar estados.
**Trazabilidad:** RF-007, RN-004

## HU-008: Cerrar interrupción con métricas
**Como** supervisor, **quiero** cerrar una interrupción y ver su duración y clientes afectados **para** medir el impacto.
**Criterios de aceptación**
1. Al restablecer se calcula la duración.
2. Si dura mucho, se marca como compensable.
3. Una interrupción cerrada no se modifica.
**Trazabilidad:** RF-008, RN-005, RN-006

## HU-009: Notificar a clientes afectados
**Como** cliente, **quiero** recibir una notificación cuando cambie el estado **para** estar informado.
**Criterios de aceptación**
1. Se notifica a los clientes afectados cuando cambia el estado.
2. Se notifica si cambia la hora estimada.
**Trazabilidad:** RF-009

## HU-010: Ver indicadores
**Como** supervisor, **quiero** ver indicadores **para** tomar decisiones.
**Criterios de aceptación**
1. Veo interrupciones activas, clientes afectados y duración promedio.
2. Solo el supervisor puede verlos.
**Trazabilidad:** RF-010, RF-011

## HU-011: Iniciar sesión y control por rol
**Como** personal de la empresa, **quiero** iniciar sesión **para** usar solo lo que me corresponde.
**Criterios de aceptación**
1. Entro con usuario y contraseña.
2. Cada rol solo accede a sus funciones.
**Trazabilidad:** RF-011, RNF-005

## HU-012: Auditar cambios
**Como** supervisor, **quiero** ver el historial de cambios **para** saber quién hizo qué.
**Criterios de aceptación**
1. Cada cambio de estado queda registrado con usuario y fecha.
2. El historial no se puede editar.
**Trazabilidad:** RF-012
