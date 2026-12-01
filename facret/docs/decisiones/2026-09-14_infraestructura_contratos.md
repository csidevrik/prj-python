# Decisión: gestión de infraestructura y períodos de contrato

- **Fecha:** 2026-09-14
- **Estado:** vigente, sin implementar
- **Origen:** sección de `claudio.md` (movida el 2026-12-01 sin cambios de fondo)
- **Relacionado:** [`docs/presupuesto/`](../presupuesto/), [`docs/contratos/CONTRATOS_ETAPA_MONGO.md`](../contratos/CONTRATOS_ETAPA_MONGO.md)

## Contexto
Se requiere extender FACRET para gestionar nuevas instalaciones:
- **19 Paradas Inteligentes** (I0276496-I0276525, instaladas 08/09/2026)
- **3 Oficinas EMOV** (I0276542-I0276544, instaladas 09/09/2026)
- **Upgrades de bandwidth** en servicios existentes (IO247963, etc.: 10→25 MBPS)
- **Radares futuros** (comienzan 02/10/2026, aún no activos)

## Complejidad real identificada

**Esto NO es solo "agregar agencias"**, es un problema de gestión de múltiples períodos de contrato:

1. **ETAPA-RE1** (antiguo): Termina 2025-09-06
   - 23 servicios en agencias (CAPULISPAMBA, MAYANCELA, etc.)
2. **ETAPA-RE2** (nuevo): Comienza 2026-09-07
   - 22 nuevas ubicaciones (paradas + oficinas) con servicios
   - Upgrades de bandwidth en servicios migrando de ETAPA-RE1
3. **Presupuesto 2026**: Requiere cálculo por vigencia real
   - Cada servicio tiene `fecha_inicio` y `fecha_fin`
   - Presupuesto = Σ(valor_mensual × meses_vigentes_en_2026)
   - Ejemplo: IO247963 tiene presupuesto en ETAPA-RE1 (ene-sep) + ETAPA-RE2 con upgrade (sep-dic)

## Modelo de datos decidido

1. Agregar `fecha_inicio` / `fecha_fin` a SERVICIO (crítico para el presupuesto).
2. Agregar `periodo_id` a SERVICIO (FK → PERÍODO_CONTRATO).
3. Nueva tabla `PERÍODO_CONTRATO`: id ("ETAPA-RE1", "ETAPA-RE2"), fecha_inicio, fecha_fin, estado.
4. Nueva tabla `HISTORIAL_BANDWIDTH`: cod_serv, bandwidth_anterior, bandwidth_nuevo, fecha_cambio.
5. Renombrar `agencias.json` → `ubicaciones.json` (agencias, paradas, oficinas, radares).

## Estructura de archivos JSON (plan)

```
facret/data/
├── periodos.json              (nuevo)
├── ubicaciones.json           (renombrado)
├── servicios/
│   ├── ETAPA-RE1.json        (actualizar con fecha_inicio/fin, periodo_id)
│   └── ETAPA-RE2.json        (crear con paradas, oficinas, upgrades)
└── historial_bandwidth.json  (nuevo)
```

## Próximos pasos (orden)

1. [ ] Diseñar JSON schemas exactos para cada tabla
2. [ ] Migrar ETAPA-RE1.json al nuevo formato
3. [ ] Crear ETAPA-RE2.json con paradas, oficinas, upgrades
4. [ ] Diseñar menú "Configuración de Infraestructura" (Agencias, Paradas, Oficinas, Radares)
5. [ ] Diseñar UI mockups (modal vs panel lateral)
6. [ ] Implementar código (SOLO después de aprobación)

## Referencias
- Análisis completo: `https://claude.ai/code/artifact/ca1eccbe-9250-48c8-9683-3de33bc5b0bd`
- Datos reales: PDF (instalaciones), Excel (upgrades)
