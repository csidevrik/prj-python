# Roadmap de FACRET

Todo lo pendiente y planeado, en un solo lugar. Cuando algo empieza, pasa a `CHANGELOG.md` → "En Progreso" (regla R2 de `claudio.md`).

**Última actualización:** 1 de diciembre de 2026

## Próximo mes (carga en Pago Empresas)
- [ ] **H:** leer la grilla de búsqueda en una sola lectura (`pagina.evaluate`). Fue el fallo del 26-nov.
- [ ] **A a G:** mejoras de la carga (límite de lote, esperas, etc.). Detalle en [etapa/cargar_facturas.md](etapa/cargar_facturas.md), sección 6.

## Facturas
- [ ] Renombrar notas de crédito (`NOC…`) y retenciones (`RET…`) con su propia nomenclatura (CHANGELOG, paso 6 del 14/10/2026).
- [ ] Opción B: renombrar PDF con el número real de la factura ([decisión 2026-10-05](decisiones/2026-10-05_facturas_fecha_emision_y_nombre_original.md)).
- [ ] Manejar `numDocSustento` faltante en XML de retención.

## Informe de pago
- [ ] Generarlo desde la app con un botón ([decisión 2026-11-11](decisiones/2026-11-11_informe_pago.md)).
- [ ] Salida en PDF o por correo; histórico con versiones.
- [ ] Recibir el período y la carpeta como opciones, en vez de editar el script.
- [ ] Agregar `pandas` y `python-docx` a `pyproject.toml`.

## Interfaz Flet
- [ ] Panel "Cargar facturas" dentro de la app.
- [ ] Página principal con datos reales y un solo buscador.
- [ ] Botones sin función: implementarlos u ocultarlos (ayuda, perfil, cerrar sesión).
- [ ] Vista "Proceso del mes" y nombres de menú más claros.
- [ ] Sacar el nombre y el correo escritos en `components/sidebar.py`.
- [ ] Temas con gradientes (`config/gradients.json`).

## Automatización
- [ ] Notificaciones por correo.
- [ ] Creación automática de documentos.
- [ ] **Fase 2 de pagos:** retenciones + SPI en un PDF → "Generar Pago" (solo con selectores documentados y autorización).

## Contratos y presupuesto
- [ ] Períodos de contrato RE1/RE2, paradas, oficinas y radares ([decisión 2026-09-14](decisiones/2026-09-14_infraestructura_contratos.md)).
- [ ] Presupuesto versionado ([decisión 2026-10-25](decisiones/2026-10-25_presupuesto_versionado.md), detalle en [presupuesto/](presupuesto/)).
- [ ] Incidentes en MongoDB ([contratos/CONTRATOS_ETAPA_MONGO.md](contratos/CONTRATOS_ETAPA_MONGO.md)).
- [ ] Monitoreo MQTT en tiempo real ([contratos/mqtt-monitoring.md](contratos/mqtt-monitoring.md)).

## Orden del código (opcional)
- [ ] Subcarpetas en `logic/` (por ejemplo `etapa/`, `facturas/`).
- [ ] Renombrar las clases "Drive" heredadas de la plantilla.

## Por decidir
- [ ] ¿Volver privado el repositorio de GitHub?
