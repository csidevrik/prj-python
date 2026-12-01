# Decisión: clasificador automático de facturas ETAPA

- **Fecha:** 2026-10-28 (tarea cambiada a cada hora el 2026-11-01)
- **Estado:** en uso en la PC principal
- **Origen:** sección de `claudio.md` (movida el 2026-12-01 sin cambios de fondo). Las reglas operativas siguen en `claudio.md` (R5 a R8).
- **Guía:** [`docs/facturas/clasificador_facturas.md`](../facturas/clasificador_facturas.md)

## Estado
- Archivos: `src/logic/facs_clasificador.py`, `src/logic/outlook_reader.py`, `src/scripts/clasificar_facturas.py` y los scripts de instalación de la tarea y la regla.
- Outlook: regla `ETAPA a FACS` activa. Carpetas `FACS\AGUA`, `FACS\TELECOM` y `FACS\REVISAR` creadas.
- Probado en la PC principal: modo prueba, modo real y tarea programada. La creación de la regla por COM y `ejecutar_clasificador.bat` aún no se habían probado al escribir esta nota.

## Reglas de clasificación
- **AGUA:** existe `campoAdicional Medidor`, o `Instalacion` tiene formato `A` + dígitos (ej. `A0101712`).
- **TELECOM:** `Instalacion` con formato `I0`/`IO` + 6 dígitos o `RDD` + 5 dígitos, y sin `Medidor`.
- **REVISAR:** señales contradictorias, sin `Instalacion`, sin XML o error al leer.

## Decisiones
- Reutiliza `extract_xml_fragment` y `extract_fac_register` de `facs_manager.py` sin modificar ese archivo.
- Informes en `data/informes/informe_AAAA-MM-DD.csv`; registro de procesados en `data/informes/procesados.json`.
- Modo prueba por defecto (no mueve correos). `--real` mueve y registra.
- Bloqueo en `data/informes/.ejecucion.lock` para evitar ejecuciones simultáneas.
- Protección principal contra reprocesar: el correo sale de `FACS`. El registro es respaldo.

## Hallazgo
`process_all_xml_facs` incluiría facturas de agua en `facturas.csv` (ej. `A0101712`). Por eso el CSV de telecom debe generarse solo con los XML clasificados como TELECOM.

## Historial
1. Regla validada con un XML de telecom real: `FAC063848613` (I0273682) → TELECOM.
2. 28/10/2026, modo prueba: 7 correos, Telecom=1, Agua=6, Revisar=0.
3. 28/10/2026, modo real: 7 correos movidos (6 a AGUA, 1 a TELECOM).
4. Tarea `FACRET_ClasificadorETAPA` cada hora (`/SC HOURLY /MO 1`), ejecuta `src/scripts/ejecutar_clasificador.bat`, log en `data/informes/tarea.log`. Cambiada de 5 minutos a 1 hora el 01/11/2026.
