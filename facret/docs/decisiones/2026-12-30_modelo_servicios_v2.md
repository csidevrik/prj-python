# Modelo de datos de servicios, versión 2 (ubicaciones, planes, proveedor y contrato)

**Fecha:** 2026-12-30  
**Estado:** Acordado en conversación; todavía sin programar  
**Autor:** Carlos Sigua + Claude  
**Relación con otros documentos:** complementa a [2026-12-14_base_servicios.md](2026-12-14_base_servicios.md) y a [../PLAN_BASE_SERVICIOS_FASE1A.md](../PLAN_BASE_SERVICIOS_FASE1A.md); no los reemplaza. Donde haya diferencia de modelo, manda este documento.

> **R9.** Este documento describe solo la estructura. Los códigos, valores y nombres reales de los servicios
> no se copian aquí (el repositorio es público); viven en `servicios.json` y en los archivos de origen.

---

## Por qué se rehace el modelo

Al comparar los formularios con los datos reales (lista propia del administrador, inventario de ETAPA e informe
técnico previo al pago) aparecieron cuatro problemas del primer diseño:

1. La **ubicación** se escribía como texto libre en cada servicio, y el mismo sitio aparece en varios servicios
   (el centro de datos tiene cinco; casi todos los radares tienen dos enlaces).
2. El **ancho de banda y el valor** no tenían dónde vivir: pertenecen a un **plan** del proveedor, no al servicio.
3. El **ISP** se pedía en cada enlace de datos, pero siempre es el contratista del contrato.
4. **Código de servicio y fecha de inicio** eran obligatorios, pero hay servicios que existen sin ellos todavía
   (paradas pendientes de instalar).

## Tablas

| Tabla | Contenido |
|---|---|
| `proveedores` | Razón social, RUC, dirección, nombre ante el SERCOP, contacto. El contratista es el primer registro. Se piensa desde ahora porque los reportes de contratación pública pedirán estos datos y cambiar el esquema después es mucho más caro. |
| `contratos` | NUT, código de proceso, objeto, monto, fecha de suscripción, plazo en días (instalación + ejecución), fecha de inicio y fin, `proveedor_id`, estado; certificación presupuestaria y registro de compromiso **por año**, y partida presupuestaria. Reemplaza lo que hoy está suelto en `metadata`. |
| `grupos` | G1–G5 (ya existe). Se agregan **fecha de inicio del servicio propia del grupo** y **área responsable**. La descripción de G4 y G5 pasa a ser la del informe de pago, no la provisional. |
| `ubicaciones` | Modelo general. Campos: id, nombre, **tipo** (agencia, sede, centro de datos, radar, parada inteligente, nodo de proveedor), calle principal, calle secundaria, GPS. «Agencia» es un tipo más. Evoluciona de `agencias.json`. |
| `planes` | Tipo de servicio, nombre del plan, especificaciones según el tipo (ancho de banda en Internet y Datos; fracción de rack, potencia y manos remotas en Housing), valor mensual contractual y `contrato_id`. |
| `servicios` | Código (opcional hasta que exista), tipo, `contrato_id`, `grupo`, `plan_id`, estado, fechas, tecnología, estado operativo, notas, y un bloque de detalle por tipo (abajo). |
| `equipos` | Marca, modelo y serie del equipo de cada enlace, ligados al servicio. Aparte porque un equipo se puede cambiar durante los 36 meses. |
| `eventos`, `pendientes` | Ya existen; sin cambios de fondo. |

## Detalle por tipo de servicio

- **Internet:** una `ubicacion_id`, IP pública, SDWAN. No tiene extremo B.
- **Datos:** `ubicacion_id` (extremo A), `extremo_b_id` **opcional** (ETAPA no informa el otro extremo), VLAN, tipo de enlace. Sin ISP.
- **Housing:** `ubicacion_id`. Es un servicio de alquiler de espacio y energía, no un conjunto de equipos. Rack y U física quedan como datos opcionales de asignación.

## Reglas acordadas

- **Ubicación y grupo son cosas distintas.** El grupo clasifica el servicio; la ubicación es el sitio. Una misma ubicación puede tener servicios de grupos diferentes.
- **El plan guarda el valor contractual** (puede tener más de dos decimales). **Cada factura guarda el monto facturado** (dos decimales). Los subtotales del informe de pago salen de lo facturado.
- **Fechas:** manda la lista del administrador, que es la que va en el informe firmado, y no el inventario de ETAPA.
- **Tipo anterior:** el servicio guarda el tipo del contrato nuevo; el tipo del contrato anterior se conserva como dato opcional (hay enlaces de datos que pasaron a Internet).
- **Estado operativo (UP/DOWN):** texto simple, vacío mientras no haya monitoreo. Cuando exista el subproyecto de monitoreo (MQTT) se reemplaza el origen del dato, no la columna.
- **Fecha final del servicio = fecha final del contrato.** Los servicios que arrancan el primer día cuentan 1095 días (365 × 3); los que arrancan después **no** reciben 1095 días nuevos: terminan el mismo día que los primeros. Por eso la fecha final no se escribe servicio por servicio: se toma de `contratos` y el formulario la propone y la bloquea. Una baja anticipada **nunca borra el servicio**: se guarda con tres datos a la vez: el estado pasa a cancelado, una `fecha_baja` (último día que cuenta para el pago) y un evento de baja en el historial (solicitud, aprobación, motivo). La fecha final del contrato no cambia. Un servicio cuenta en el pago de un período si empezó antes de que termine y no tiene baja, o la baja es posterior al inicio del período. La vigencia efectiva usa `fecha_baja` si existe y `fecha_fin` si no.
- **Vigencia:** se calcula en **días** como `fecha_fin − fecha_inicio`, sin sumar uno. Con esa resta los servicios del primer día dan 1095 y los de radares, que empiezan el 2 de octubre, dan 25 días menos. El plazo de 1105 días del contrato incluye 10 días de instalación y se guarda solo como dato informativo.
- **Validación «dentro del contrato»:** usa la fecha de inicio **del grupo** (los radares empiezan después que el resto).
- **Los modelos no se deforman por la tabla.** La tabla de Contratos ETAPA es una vista: las columnas actuales se respetan y lo que aún no existe se muestra vacío. Al hacer clic en una fila se abre el detalle del servicio (el detalle por cada modelo involucrado queda para después).
- **Contratos separados.** La tabla muestra solo el contrato nuevo, sin mezclarlo con el anterior; el anterior quedará como consulta con un selector de contrato.
- **Objetivo de diseño:** con estos datos la app debe poder regenerar las tablas del informe técnico previo al pago (servicios por grupo, detalle con fechas, facturas por servicio, subtotales por grupo y arrastre de saldos por año).

## Regla de importación de los servicios actuales

Un servicio **activo** es el que tiene **código y fecha de inicio**. Aplicada a la lista del administrador da los
**96 servicios** del informe de pago del período 3 (9 en G1, 9 en G2, 4 en G3, 47 en G4 y 27 en G5).

1. La importación se hace **una sola vez**, desde un archivo que queda fuera del repositorio (R9).
2. Antes de guardar se **comprueban los subtotales por grupo y el total contra el informe de pago**; si no cuadran, no se guarda nada.
3. Las **3 paradas pendientes de instalar** (sin código ni fecha) entran en `pendientes`, no como servicios.
4. Las **10 paradas proyectadas para 2028** no se cargan por ahora.
5. Las **ubicaciones** se crean una por nombre normalizado. Los casos dudosos (el mismo sitio escrito de varias formas, o la misma esquina escrita al revés) se listan para que el administrador los apruebe antes de guardar.
6. Las calles de las paradas que no las traen se toman del inventario de ETAPA cruzando por código de servicio.

## Orden de trabajo previsto

1. Proveedores, contratos y ubicaciones. **Hecho el 2026-12-30** (tablas, métodos del gestor y tres formularios; sin edición de registros, sin formulario de certificaciones por año y sin las fechas de inicio y el área responsable de los grupos, que quedan para el paso 3).
2. Planes.
3. Servicios con referencias (y flexibilizar código y fecha de inicio en los formularios).
4. Importación de los 96 con su comprobación.
5. Tabla de Contratos ETAPA sobre `servicios.json` y detalle al hacer clic.
6. Registro de pagos con una factura por servicio y período, y los adicionales del contrato (más adelante).

## Qué no cambia

- `servicios.json` sigue en OneDrive y la página sigue mostrando el contrato anterior hasta el paso 5.
- Los formularios actuales siguen funcionando mientras no se programe el modelo nuevo.
