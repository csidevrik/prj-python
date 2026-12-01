# Decisión: presupuesto versionado

- **Fecha:** 2026-10-25
- **Estado:** vigente, sin implementar (esperando respuestas de Fase 1)
- **Origen:** sección de `claudio.md` (movida el 2026-12-01 sin cambios de fondo)
- **Detalle:** [`docs/presupuesto/`](../presupuesto/) (FASE0, FASE1, plan de cálculo y preguntas)

## El verdadero problema

**No es** calcular presupuestos una sola vez. **Es** mantener presupuestos que **cambian constantemente** sin trabajo manual:
- Cambiar 1 tarifa en Excel obliga a recalcular 100+ servicios.
- Agregar un servicio, más cálculos manuales.
- Cambio de período: todo se recomputa.

## La solución
Un presupuesto que funciona como un **documento versionado** (como Git):
- **v1.0** presupuesto inicial (sep 2026)
- **v1.1** se agregaron 5 servicios (oct)
- **v1.2** se cambió una tarifa (nov)
- **v2.0** inicio de ETAPA-RE2 con cambios masivos

Cada versión se recalcula sola, preserva el histórico, es auditable (qué cambió, cuándo, por qué) y se puede comparar con otra.

```python
presupuesto.cambiar_tarifa_servicio("S015", 150.00, "Upgrade")
# genera v1.2, recalcula todo y audita el cambio
```

## Estructura de datos (concepto)

```
PRESUPUESTO v1.0
├─ servicios[50]   (S001: Ricaurte, $100/mes, 37 meses → $3,610 ...)
├─ total: $385,000

PRESUPUESTO v1.1 (agregados 5 servicios)
├─ servicios[55]
├─ total: $387,500
├─ auditoria: { tipo: "agregar_servicios", cantidad: 5, impacto: +$2,500 }

PRESUPUESTO v1.2 (cambio de tarifa en S015)
├─ total: $390,000
├─ auditoria: { tipo: "cambio_tarifa", servicio: "S015", $100 → $150, impacto: +$1,850 }
```

Comparación automática: `v1.0 → v1.1: +$2,500`, `v1.1 → v1.2: +$1,850`, total acumulado `+$4,350`.

## Fases
1. **Fase 1:** versionado para 1 servicio (leer Excel, crear v1.0, cambios, nuevas versiones, auditoría). 4-6 días.
2. **Fase 2:** escalar a 100+ servicios, reportes consolidados, integrar en la UI. 2-3 días.
3. **Fase 3:** revertir versión, reportes por período, análisis de impacto. 3-5 días.

## Preguntas clave para Fase 1
1. Estructura del Excel: columnas exactas, cantidad de filas, una hoja o varias.
2. Tipos de cambio y frecuencia.
3. Almacenamiento: JSON, base de datos o ambas; ubicación (`data/presupuestos/`).
4. Flujo deseado: hoy "cambio en Excel", mañana ¿cómo?

## Siguiente paso
Responder las preguntas de [`docs/presupuesto/PREGUNTAS_FASE1_PRESUPUESTO.md`](../presupuesto/PREGUNTAS_FASE1_PRESUPUESTO.md) (detalle en [`PLAN_CALCULO_PRESUPUESTO.md`](../presupuesto/PLAN_CALCULO_PRESUPUESTO.md)).
