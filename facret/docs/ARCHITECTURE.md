# 🏛️ Arquitectura de FACRET

## Visión general

FACRET es una aplicación de escritorio (Flet) para descargar, revisar y procesar las facturas XML de ETAPA EP, y para registrarlas en el portal Pago Empresas. Está construida con **separación clara de capas** y **bajo acoplamiento**, para poder probarla y mantenerla.

```
┌────────────────────────────────────────────────────┐
│                   gui.py                           │
│  (Orquestador principal + Router dinámico)         │
├────────────────────────────────────────────────────┤
│  components/    │    pages/           │  config/   │
│  (UI pura)      │    (Vistas UI)      │  (Global)  │
└─────────┬───────┴────────┬────────────┴──────┬─────┘
          │                │                   │
          └────────────────┼───────────────────┘
                           │
                      logic/ (Lógica pura, sin Flet)
                      models/ (Dataclasses)

  scripts/  → puntos de entrada fuera de la app; llaman a logic/
```

**Regla de dependencias** (el grafo no tiene ciclos):

```
gui.py → pages/ → logic/ → models/
             ↘ components/ , config/  (horizontales)
scripts/ → logic/ → models/
```

- `logic/` y `models/` **no importan Flet**: se pueden probar sin abrir la ventana.
- Solo `logic/etapa_playwright.py` importa Playwright. El orquestador de la carga (`logic/cargar_facturas.py`) recibe el "sitio" desde afuera, así las pruebas usan un sitio falso.

---

## 📊 Capas

### Nivel 1: Orquestación (`main.py`, `gui.py`)
- `main.py`: activa el registro de errores no atrapados, escribe el arranque en el log y abre la ventana.
- `gui.py`: arma la ventana y hace de router dinámico.
- `version.py`: la versión de la app (`__version__`), único lugar de donde se lee; `pyproject.toml` debe coincidir (lo vigila `tests/test_version.py`).

```python
def _load_page(page_class_path, flet_page):
    module_path, class_name = page_class_path.rsplit(".", 1)
    module = importlib.import_module(module_path)
    return getattr(module, class_name)(flet_page).build()
```

**Ventaja:** agregar una página = crear `pages/nueva_page.py` + registrarla en `config/menu_config.py`. No se toca `gui.py`.

### Nivel 2: UI (`components/`, `pages/`)

```
components/
├── header/                    # responsive_header (también es la barra de título: ft.WindowDragArea) + app_brand (abejita assets/logo.png), search, tools, window_controls (minimizar/maximizar/cerrar), user_session
├── sidebar.py                 # navegación + almacenamiento de la carpeta de trabajo
├── toolbar.py                 # hamburguesa + breadcrumb
├── working_folder_panel.py    # panel con la carpeta de trabajo
├── settings_panel.py          # temas + acerca de
├── helpers.py                 # chips, tarjetas y filas reutilizables (ver docs/desarrollo/helpers.md)
├── icon.py                    # icon("name"): íconos Codicons (assets/fonts/codicon.ttf), un solo lugar
├── settings_form.py           # piezas genéricas de Configuración: setting_row, settings_group
├── about_window.py            # ventana flotante "Acerca de FACRET" (menú "…" del pie): versión, rutas, créditos, "Copiar datos"
├── info_hint.py               # InfoHint: ficha de descripción a la derecha de una fila (en vez del tooltip, para textos largos)
├── panel.py                   # estilo compacto: page_header, two_column_page, single_column_page, títulos, action_row, key_value_row, stat_tile, botones, search_box, form_field (con validación y máscara), check_field, form_dropdown, ActivityLog, floating_window (FUI)
├── hud_select.py              # HudSelect: selector con lista angosta y ficha HUD de descripción al pasar el cursor (grupos G1–G5)
├── form_base.py               # base común de los formularios flotantes (campos validados, error visible, Guardar/Cancelar)
├── services_form.py           # formularios flotantes Housing, Internet y Datos del contrato nuevo (guardan en servicios.json)
├── catalog_forms.py           # formularios flotantes de catálogos: Proveedor, Contrato y Ubicación (guardan en servicios.json)
└── outlook_folder_picker.py   # árbol de carpetas de Outlook en una ventana flotante (usa logic/outlook_service)

pages/
├── home_page.py               # página principal
├── facs_downloader_page.py    # descarga de adjuntos desde Outlook
├── facs_manager_page.py       # procesamiento de XML → facturas.csv / .json
└── contracts_page.py          # tabla de contratos y servicios del contrato anterior (contracts/*.json) + botón "Administrador de Servicios" (formularios que guardan en servicios.json, contrato nuevo; fuente aparte, aún sin mostrarse en la tabla)
```

**Principio:** un componente = un concepto. Cada página es independiente y tiene `__init__(page)` y `build()`.

**Estilo "Expediente" (en curso):** `AppTheme.get_theme()` fija para TODA la app la letra (Barlow), y el aspecto por defecto de botones, diálogos (velo crema), tooltips, divisores y barras de desplazamiento; `AppTheme.FONTS` registra las fuentes y `AppTheme.apply_palette()` la paleta de colores (`PALETTES`). Un control solo se ve distinto si su código lo pide, y eso es lo que se va quitando página por página. Gestión FACS y Download FACS ya se arman con `components/panel.py`; las medidas salen de `AppTheme` (`SPACE_*`, `RADIUS`, `ROW_HEIGHT`, `TEXT*`) y los paneles usan `get_panel_style()` (borde fino, sin sombra). Los íconos se piden con `icon("name")`.

### Nivel 3: Lógica de negocio (`logic/`)

Sin dependencias de Flet.

```
logic/
├── app_paths.py               # ÚNICO lugar que decide dónde se escribe: config y datos en %APPDATA%\FACRET, log en %LOCALAPPDATA%\FACRET\logs
├── config_manager.py          # lee y guarda %APPDATA%\FACRET\facs_config.json: guardado seguro, copia .bak y recuperación si se daña
├── settings.py                # valida y guarda una opción de Configuración (save_setting): lo inválido no se guarda
├── logger.py                  # logger único → logs/facret.log (ver docs/desarrollo/logging.md)
├── folder_stats.py            # estadísticas de la carpeta de trabajo
├── outlook_service.py         # ÚNICO lugar que recorre carpetas de Outlook: cuentas, subcarpetas, rutas
├── facs_downloader.py         # descarga adjuntos desde Outlook (usa outlook_service)
├── facs_manager.py            # lectura de XML, renombrado, facturas.csv
├── facs_clasificador.py       # regla agua / telecom / revisar
├── outlook_reader.py          # lee FACS en Outlook y mueve correos
├── contracts_loader.py        # carga contratos y resuelve referencias
├── contracts_writer.py        # actualiza servicios en JSON
├── validators.py              # reglas y formateadores de los campos de servicios (fechas, IP, VLAN, GPS, bandwidth, RUC, monto, código de proceso); funciones puras
├── services_manager.py        # servicios.json del contrato nuevo (OneDrive): grupos, proveedores, contratos, ubicaciones, servicios, eventos, pendientes. Fuente distinta de contracts_loader
├── incidentes_repo.py         # incidentes en MongoDB (plan, ver docs/contratos/)
├── etapa_reglas.py            # IVA, parser de valores, normalización de facturas
├── etapa_csv.py               # lee facturas.csv como FacturaPago
├── etapa_orden_datos.py       # datos de quien registra la orden
├── etapa_playwright.py        # ÚNICO lugar con URLs y selectores de Pago Empresas
└── cargar_facturas.py         # orquestador de la carga por lotes (sin Playwright)
```

### Nivel 3b: Scripts (`scripts/`)

Puntos de entrada fuera de la app (línea de comandos o Programador de tareas). No contienen lógica de negocio: la llaman desde `logic/`.

```
scripts/
├── clasificar_facturas.py      # clasifica correos de ETAPA (ver docs/facturas/)
├── ejecutar_clasificador.bat   # lo ejecuta la tarea programada
├── instalar_tarea.bat          # crea la tarea programada
├── crear_regla_outlook.py/.bat # crea la regla de Outlook
├── cargar_facturas_etapa.py    # carga en Pago Empresas (ver docs/etapa/)
├── diagnostico_etapa.py        # captura y volcado de páginas de ETAPA, solo lectura
├── generar_informe_pago.py     # informe Word previo al pago (datos en reportes/)
└── diagnostico_merge.py        # revisa la unión facturas ↔ inventario
```

### Nivel 4: Datos (`models/`)

Dataclasses simples, sin lógica de negocio.
- `models.py`: documentos (`Factura`, `Retencion`, `NotaCredito`) y contratos (`Contrato`, `GrupoServicios`, `Agencia`, enlaces de internet, datos y housing, `Upgrade`, `Evento`, `Incidente`).
- `factura_pago.py`: `FacturaPago`, `ResultadoCarga`, estados de la carga en ETAPA.

### Nivel 5: Configuración (`config/`)

```
config/
├── theme.py                   # AppTheme (Material Design 3)
├── menu_config.py             # menú de navegación (fuente única)
├── settings_schema.py         # opciones de Configuración (clave, nombre, tipo, grupo): la pantalla se arma desde aquí
├── gradients.json             # gradientes para temas (plan)
├── facs_config.json           # ubicación ANTERIOR de la configuración: solo se copia la primera vez (fuera de Git)
├── facs_config.example.json   # plantilla vacía
└── etapa_orden.example.json   # plantilla de datos de la orden
```

### Pruebas (`tests/`)

pytest, sin navegador ni Outlook: reglas de ETAPA, lector de CSV, orquestador con sitio falso, seguridad de la carga (acciones prohibidas, ver regla R7 de `claudio.md`) y logger. `conftest.py` desvía el log a una carpeta temporal.

```
poetry run pytest
```

---

## 🔄 Flujos clave

### Agregar una página nueva
```
1. Crear pages/nueva_page.py  (class NuevaPage: __init__(page), build())
2. Registrar en config/menu_config.py:
   MenuItem(key="nueva", label="Nueva", page_class="pages.nueva_page.NuevaPage")
3. El router de gui.py la carga solo ✅
```

### Cambio de tema
```
settings_panel.py → AppTheme → page.data["on_theme_change"]() → gui.rebuild() (reconstruye toda la UI)
```

### Cambio de carpeta de trabajo
```
save_config({"carpeta_trabajo": path}) → page.data["on_config_change"]()
  → sidebar.refresh_storage_section() → folder_stats → sidebar actualizado sin interrumpir la navegación
```

### Outlook: un solo servicio

```
pages/facs_downloader_page ──► components/outlook_folder_picker ──────┐
logic/facs_downloader ────────────────────────────────────────────────┼─► logic/outlook_service ─► Outlook (COM)
logic/outlook_reader (clasificador) ··· pasará después ················┤
notificaciones por correo (futuro: enviar_correo) ·····················┘
```

- Cada operación del servicio abre su propia conexión COM, así se puede llamar desde cualquier hilo.
- Devuelve datos simples (`FolderNode`), nunca objetos de Outlook; las pruebas usan un Outlook falso.
- Rutas: cortas (`Inbox\...`, Bandeja de entrada principal) o completas (`\\cuenta\...`, cualquier cuenta o bandeja).

### Ventanas flotantes sobre un diálogo
En Flet, al cerrar un diálogo abierto encima de otro se cierran los dos. Por eso el diálogo de abajo se cierra antes de abrir la ventana flotante y se reabre (con una pausa de 0,35 s) cuando esta termina. Ejemplo: Download FACS → Origen → Elegir….

### Proceso mensual de facturas
```
Outlook ──(clasificador, cada hora)──► FACS\TELECOM
   └─► Download FACS (descarga adjuntos) ─► Gestión FACS (XML → facturas.csv)
         ├─► cargar_facturas_etapa.py ─► Pago Empresas de ETAPA (por lotes de 10)
         └─► generar_informe_pago.py ─► reportes/INFORME_PAGO_<MES>.docx
```

---

## 🔬 Comprobaciones de modularidad

| Pregunta | Respuesta |
|---|---|
| ¿Se puede cambiar el tema sin tocar páginas? | Sí: `config/theme.py` |
| ¿Se puede agregar una página sin tocar `gui.py`? | Sí: `menu_config.py` + la página |
| ¿Se puede probar `logic/` sin Flet? | Sí: no importa Flet |
| ¿Hay ciclos de dependencia? | No |
| ¿Se puede probar la carga en ETAPA sin navegador? | Sí: el orquestador recibe un sitio falso |

---

## 🎯 Principios de diseño

1. **Separación de responsabilidades:** `logic/` pura, `pages/` vistas, `components/` UI genérica, `config/` global.
2. **Router dinámico** con `importlib` en lugar de un `if/elif` gigante.
3. **Tema centralizado:** `ft.Text("Hola", color=T.PRIMARY)` en lugar de colores escritos a mano.
4. **Comunicación con eventos** vía `page.data`: `on_navigate`, `on_theme_change`, `on_config_change`.
5. **Un solo logger** (`logic/logger.py`): todo llega a `logs/facret.log`.
6. **Nombres de código en inglés; textos en español** (regla R12 de `claudio.md`): `apply_palette()`, pero "Restablecer predeterminada" en pantalla.
7. **Reutilizar antes de escribir** (regla R13). Cada conocimiento vive en un solo lugar y los demás lo piden:

   | Conocimiento | Dónde vive | Quién lo usa |
   |---|---|---|
   | Qué colores tiene una paleta y cómo se aplica | `AppTheme.apply_palette()` en `config/theme.py` | Configuración (al elegir), `gui.py` (al arrancar), pruebas |
   | Cómo se ve un panel, un título de grupo, un registro | `components/panel.py` | Todas las páginas (Principal, Download FACS, Gestión FACS, Contratos, Configuración) y el selector de carpetas |
   | Cómo se recorre Outlook | `logic/outlook_service.py` | Descarga, selector de carpetas (y luego el clasificador) |

   **Ejemplo:** antes, el panel de Configuración copiaba a mano 5 colores de la paleta al tema. Cambiaban solo esos 5, la paleta no se guardaba y `gui.py` no podía reutilizar esa copia al arrancar. Ahora el panel pide `AppTheme.apply_palette(name)`: el tema cambia **todos** sus colores, y la misma función sirve en los tres lugares.
8. **Colores solo en `config/theme.py`** (regla R14). Fuera de ese archivo los colores se piden por nombre (`T.PRIMARY`). Lo vigila `tests/test_no_hardcoded_colors.py`: un `"#1a73e8"` o `ft.Colors.GREY_50` en cualquier otro archivo hace fallar `pytest` con el archivo y la línea.

### ¿Por qué estas herramientas?
- **Flet:** interfaz de escritorio desde Python, Material Design 3, sin JavaScript.
- **Poetry:** dependencias con archivo de bloqueo.
- **Dataclasses:** fáciles de serializar a JSON, sin ORM.
- **Playwright:** automatiza Pago Empresas conectándose a Chrome por CDP.

---

## 🚀 Próximas mejoras

Ver [ROADMAP.md](ROADMAP.md).

---

**Última actualización:** 1 de diciembre de 2026
