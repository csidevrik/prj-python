# Decisión: leer FechaMaxPago desde los campos adicionales del XML

- **Fecha:** 2026-10-27
- **Estado:** implementada (commit `cfda339`)
- **Origen:** sección de `claudio.md` (movida el 2026-12-01 sin cambios de fondo)
- **Código:** `src/logic/facs_manager.py`, `src/models/models.py`

## Problema
Se buscaba `<FechaMaxPago>` como etiqueta directa, pero en los XML de ETAPA EP es un `campoAdicional`:

```xml
<infoAdicional>
    <campoAdicional nombre="FechaMaxPago">09/11/2026</campoAdicional>
    <campoAdicional nombre="Instalacion">RDD01974</campoAdicional>
    <campoAdicional nombre="Consumo">09/2026</campoAdicional>
</infoAdicional>
```

## Solución
1. `Factura` recibe `fecha_max_pago` (opcional).
2. `extract_fac_register()` lo lee con:
   ```python
   elem = root.find('.//campoAdicional[@nombre="FechaMaxPago"]')
   fecha_max_pago = elem.text if elem is not None else None
   ```
3. El CSV incluye la columna `fecha_max_pago`.

Columnas resultantes de `facturas.csv`: `code_inst, number_fac, value_serv, fecha_emision, fecha_max_pago, name_original`.

## Lección
Verificar siempre la estructura XML real antes de escribir el código. El patrón `.//campoAdicional[@nombre="NombreDelCampo"]` sirve para otros campos adicionales (Consumo, Instalacion, Dir Instal, Medidor).
