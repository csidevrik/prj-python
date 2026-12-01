# Decisión: generador automático del informe técnico previo al pago

- **Fecha:** 2026-11-11
- **Estado:** en uso (script por línea de comandos)
- **Origen:** sección de `claudio.md` (movida el 2026-12-01). Actualizado ese día: los CSV pasaron de la raíz de `facret/` a `reportes/`.
- **Código:** `src/scripts/generar_informe_pago.py`, `src/scripts/diagnostico_merge.py`

## Problema
El informe de pago de 100+ facturas se armaba a mano (Excel → Word, tablas y formatos): 2-3 horas por período.

## Solución
`generar_informe_pago.py` convierte las facturas en un Word con estructura profesional.

**Archivos que necesita (en `facret/reportes/`, fuera de Git):**
- `facturas.csv`: generado por la app (`code_inst, number_fac, value_serv, fecha_emision, fecha_max_pago, name_original`).
- `INVENTARIO_DATOS_ENLACES.csv`: maestro de servicios (`GRUPO, COD.SERV, UBICACION, TIPO UPGRADE, BANDW, V.SERVICIO, F.I.S, F.F.S`).

**Proceso:**
1. Lee las facturas (ej. 103 en octubre) y el inventario (96 servicios).
2. Une por `COD.SERV`.
3. Genera el Word: encabezados contractuales, servicios por grupo (G1 a G5), detalle de facturas, subtotales por grupo y total general.
4. Lo guarda en `reportes/INFORME_PAGO_<MES>_<AÑO>.docx`.

**Resultado:** de 2-3 horas a 3 segundos. Octubre 2026: 103 facturas, $11,965.11, 100 % de datos completos.

## Uso mensual
1. Copiar el `facturas.csv` del mes a `facret/reportes/`.
2. Cambiar en el script `PERIODO = "NOVIEMBRE 2026"`.
3. Ejecutar `poetry run python src/scripts/generar_informe_pago.py`.

## Decisiones de diseño
- **Unión por COD.SERV:** las facturas traen `code_inst` y el inventario `COD.SERV` (mismo código). `how='left'` asegura que aparezcan todas las facturas aunque falten en el inventario.
- **Ubicaciones con comas:** se leen con `quotechar='"'`; `on_bad_lines='skip'` descarta líneas malformadas.
- **Fechas seriales de Excel:** el inventario usa números (46272 = 2026-09-07); se convierten desde el 30/12/1899.

## Validación
`poetry run python src/scripts/diagnostico_merge.py` muestra registros con y sin coincidencia y campos en blanco, y guarda `reportes/diagnostico_merge.csv`. Octubre 2026: 103 de 103 con coincidencia, 0 en blanco.

## Pendiente
- Integrar la generación en la app Flet (un botón).
- Salida en PDF o envío por correo.
- Histórico de informes con versiones.
- `pandas` y `python-docx` no están en `pyproject.toml`.
