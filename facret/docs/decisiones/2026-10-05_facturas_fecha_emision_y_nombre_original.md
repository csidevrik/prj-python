# Decisión: fecha de emisión y nombre original en `facturas.csv`

- **Fecha:** 2026-10-05
- **Estado:** implementada (Opción A)
- **Origen:** sección de `claudio.md` (movida el 2026-12-01 sin cambios de fondo)
- **Código:** `src/logic/facs_manager.py`, `src/models/models.py` (clase `Factura`)

## Problema: discrepancia de nombres en facturas

ETAPA EP envía archivos XML/PDF con **nombres incorrectos** en los correos respecto al contenido real de las facturas.

- Archivo recibido en correo: `FAC065173799_001.xml` / `.pdf` (incorrecto)
- Contenido real dentro del XML: `<numero>FAC001003055432769</numero>` (correcto)
- Código de instalación: `I0247958`
- Fecha de emisión: `02/10/2026` (no se extraía)

**Impacto:** `facturas.csv` tenía duplicados sin auditoría clara y no había forma de relacionar el nombre del archivo recibido con el número correcto.

## Opciones

- **Opción A (elegida):** agregar al CSV la fecha de emisión y el nombre del archivo recibido, sin renombrar archivos.
- **Opción B (backlog):** además renombrar los PDF con el número verdadero, por ejemplo `FAC065173799_001-FAC001003055432769-I0247958.pdf`. Más compleja.

## Lo implementado

1. `Factura` recibe `fecha_emision`.
2. `extract_fac_register()` lee `.//fechaEmision`.
3. `process_all_xml_facs()` agrega `fecha_emision` y el nombre original del archivo a cada registro.

## Orden de operaciones (importante)

Si se renombraba antes de procesar, se perdía el nombre original. Por eso:

```
1. process_all_xml_facs()           ← captura el nombre original
2. rename_files_with_attributes()   ← renombra después
```

Ejemplo de resultado: `I0247958 | FAC001003055432769 | 328.32 | 02/10/2026 | FAC065173799_001.xml`

> Nota posterior: la columna del nombre original se llama hoy `name_original`, y el 2026-10-27 se agregó `fecha_max_pago` (ver [2026-10-27_fecha_max_pago.md](2026-10-27_fecha_max_pago.md)).

## Pendiente (backlog)
- [ ] Opción B: renombrar PDF con nomenclatura extendida (si se necesita)
- [ ] Manejar el campo faltante `.//numDocSustento` en XML de retención
- [ ] Nota IDE: el XPath `.//numDocSustento` marca falso positivo cuando el XML abierto es una factura

## Referencias
- Análisis visual: `https://claude.ai/artifact/HnotUF9XBFZYfxhVPBbXFK`
