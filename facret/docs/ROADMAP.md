# Roadmap de FACRET

Todo lo pendiente y planeado, en un solo lugar. Cuando algo empieza, pasa a `CHANGELOG.md` → "En Progreso" (regla R2 de `claudio.md`).

**Última actualización:** 2 de diciembre de 2026

## Distribución (.exe, CI/CD y actualizaciones)
Detalle y razones en [decisión 2026-12-02](decisiones/2026-12-02_distribucion.md).
- [x] **A:** una sola versión (`src/version.py`, igual a `pyproject.toml`), visible en Configuración y en el log.
- [x] **B:** configuración en `%APPDATA%\FACRET`, con guardado seguro y recuperación si se daña.
- [x] **B2:** "Acerca de FACRET" como ventana flotante desde el menú "…" del pie (sale de Configuración).
- [x] **B3:** Configuración armada desde una lista de opciones (`config/settings_schema.py`, al estilo VS Code), con la sección "Datos" (carpeta de trabajo, Outlook) y la ubicación del archivo solo a la vista.
- [x] **D0:** cada cosa en su carpeta de Windows (`logic/app_paths.py`): log en `%LOCALAPPDATA%\FACRET\logs`, contratos y evidencias de la carga en `%APPDATA%\FACRET\data` (02/12/2026).
- [ ] Informes del clasificador automático (`data/informes/`: `informe_*.csv`, `procesados.json`, `tarea.log`) y reportes de los scripts (`reportes/`) siguen dentro del proyecto. Moverlos con su propia decisión: el clasificador es una tarea programada (R4, R5).
- [ ] El .exe debe traer los contratos iniciales (`data/agencias.json`, `data/contracts/`) para la primera vez en una PC nueva; hoy, sin ellos, Contratos ETAPA abre vacía.
- [ ] **C:** CI en GitHub Actions: `pytest` en Windows en cada push.
- [ ] **D:** el .exe con `flet pack`, probado en otra PC (consultar SmartScreen con TI del trabajo).
- [ ] **E:** CD: etiqueta `vX.Y.Z` → GitHub compila y publica el .exe en Releases.
- [ ] **F:** la app avisa cuando hay una versión nueva.
- [ ] **G:** la app se actualiza sola.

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
- [x] Página principal con datos reales; buscador del header que busca páginas (02/12/2026).
- [x] Botones sin función ocultos: ayuda, perfil, cerrar sesión; campana sin número falso (02/12/2026). Implementarlos cuando haga falta.
- [x] Menú lateral con scroll cuando crece (02/12/2026).
- [ ] FancyZones: FACRET toma el tamaño de la zona pero no su posición. Causa: la fuente propia (Barlow), no la barra propia. Diagnóstico y opciones en [desarrollo/ventana_propia_y_zonas.md](desarrollo/ventana_propia_y_zonas.md).
- [x] Barra de título propia del color del tema (02/12/2026) (estilo Logitech/VS Code): esconder la de Windows (`page.window.title_bar_hidden`), arrastrar desde el header (`ft.WindowDragArea`) y botones minimizar/maximizar/cerrar con Codicons (`chrome-*`), colores de `theme.py`. Se pierde el menú de acomodo de Windows 11 al pasar sobre maximizar. Después de B2 y B3.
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
- [ ] Renombrar las clases "Drive" heredadas de la plantilla (`DriveTheme`, `DriveSidebarComponent`…).
- [ ] Opción B de R12: módulos de ETAPA con nombres en inglés.
- [ ] Sacar la conexión COM (`pythoncom.CoInitialize`) de `pages/facs_downloader_page.py` a `logic/outlook_service.py`: la página no debería hablar con Outlook.
- [ ] Unir `components/helpers.py` con `components/panel.py` (de `helpers.py` solo se usa `build_stat_chip`).
- [ ] Documentar el estado global: `AppTheme` (atributos que cambian con la paleta) y `page.data` (callbacks compartidos).
- [ ] Tamaños y fuentes por nombre en el código viejo (`T.TEXT`, `T.SPACE_M`), y luego extender la prueba de R14.

## Por decidir
- [ ] ¿Volver privado el repositorio de GitHub?
