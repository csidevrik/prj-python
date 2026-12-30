# Changelog

Todos los cambios notables en este proyecto se documentarán en este archivo.

---

## [Unreleased]

### En Progreso 🚧
- **Base de datos de servicios y eventos por pago** (14/12/2026) — registro central de todos los servicios del contrato con historial de cambios
  - `servicios.json` en OneDrive (raíz del contrato): tabla SERVICIOS (cod_serv, tipo, grupo, bandw, ubicacion, f_inicio, f_fin, estado) + tabla EVENTOS_PAGO (qué pasó en cada período: instalaciones, problemas, notas)
  - **Fase 1A (esta semana):** Formulario en la app para llenar manualmente con P01 y P02 (10 min)
  - **Fase 1B (cuando esté seguro):** Crear carpetas automáticas y conectar con "Pagos del Contrato"
  - **Fase 2 (enero):** Extractor PDF para llenar automáticamente desde los informes
  - Decisión: `docs/decisiones/2026-12-14_base_servicios.md`
  - **Modelo v2 acordado (30/12/2026), sin programar:** ubicaciones como modelo general (la agencia es un tipo), planes (ancho de banda y valor), proveedor, contrato y equipos como tablas propias; código y fecha de inicio dejan de ser obligatorios; importación única de los 96 servicios con comprobación de subtotales contra el informe de pago. Decisión: `docs/decisiones/2026-12-30_modelo_servicios_v2.md`
  - **Paso 1 del modelo v2 hecho (30/12/2026):** tablas `proveedores`, `contratos` y `ubicaciones` en `servicios.json` (un archivo anterior las trae vacías), con `add_*` y `get_*` en `ServicesManager`: ids secuenciales (PRV001, CTR001, UBI001), proveedor sin razón social ni RUC repetidos, contrato con proveedor existente y fin ≥ inicio, ubicación con nombre único sin distinguir mayúsculas, tildes ni espacios y con tipo válido (agencia, sede, centro de datos, radar, parada inteligente, nodo de proveedor); `set_certificacion` guarda certificación y compromiso por año. Validadores nuevos (RUC de 13 dígitos, monto con punto decimal, código de proceso). Formularios `ProveedorForm`, `ContratoForm` y `UbicacionForm` (`components/catalog_forms.py`) sobre la nueva base `components/form_base.py`, de la que ahora también cuelgan los de servicios; el selector del Administrador de Servicios los lista en «Catálogos». 23 pruebas nuevas (`tests/test_catalogs.py`); suite completa: 199 pasan. **Sin comprobar en pantalla** los tres formularios nuevos. Pendiente: los formularios de servicios todavía escriben la ubicación como texto libre (paso 3), no hay edición de catálogos ni formulario de certificaciones por año, y los grupos aún no tienen fecha de inicio propia ni área responsable
  - **Tabla `grupos` (G1–G5)** aparte dentro de `servicios.json`, con nombre, categoría y descripción; el servicio solo guarda el id del grupo. Se precarga si el archivo no la tiene. Los formularios leen el desplegable de esa tabla y el nuevo componente `components/hud_select.py` (`HudSelect`) muestra una lista angosta G1–G5 y, al pasar el cursor, una ficha HUD semitransparente (id, título, descripción, categoría) unida por una línea. Se despliega en línea porque `ft.Tooltip` de Flet solo admite texto plano. Se quitó el campo "Categoría grupo" de los formularios Internet y Datos: la categoría sale del grupo
  - **Validación de los formularios (29/12/2026):** `logic/validators.py` con las reglas (fecha real con guiones automáticos AAAA-MM-DD, dentro del período del contrato y fin ≥ inicio; código en mayúsculas sin símbolos; U física y VLAN solo dígitos; IP pública IPv4; GPS `lat, lon`; ancho de banda `25 MBPS`). `form_field` (panel.py) acepta `formatter` (limpia lo escrito en Python), `validator` y `required`, y `check_field` revisa un campo; se probó `ft.InputFilter` para bloquear teclas, pero impedía borrar el último carácter del campo, así que se quitó; el error sale debajo del campo, y el selector de grupo se marca en rojo si falta. Al guardar se revisa todo junto: si falta un obligatorio, hay un dato no válido, el código ya existe o no se puede escribir el archivo, el formulario lo dice (antes fallaba en silencio) y, si el archivo no se pudo escribir, lo agregado en memoria se descarta para poder reintentar. Los textos se guardan sin espacios sobrantes. "U Física" ya no se sale de la ventana. 28 pruebas nuevas (`tests/test_validators.py`, `tests/test_services_form.py`). Primer guardado real probado por el usuario: Housing quedó en `servicios.json`. **Sin comprobar en pantalla:** la máscara de fecha al teclear (el cursor salta al final al corregir un dígito del medio) y la altura del desplegable "Estado", que se veía más alto que los otros campos
  - **Formularios con el estilo de la app:** campos con borde fino y etiqueta flotante (`form_field`, `form_dropdown` en `components/panel.py`) y botones Guardar/Cancelar con `text_button`; se quitó "Siguiente →"
  - **Internet con una sola ubicación** (agencia, dirección, IP pública y GPS opcionales), como `EnlaceInternet` en `models.py`; antes tenía dos extremos por error. Las fechas pasaron a llamarse `fecha_inicio` / `fecha_fin`, igual que en `models.py`
  - **Página Contratos ETAPA restaurada:** el commit `ad945cd` había sobrescrito la página original (lectura de `contracts/*.json`, detalle, edición y eventos del contrato anterior). Se recuperó desde `ad945cd^` y se le agregó el botón "Administrador de Servicios" en la cabecera, que abre los tres formularios y guarda en `servicios.json`
- **Distribución, paso D0: cada cosa en su carpeta de Windows** (02/12/2026) — en un .exe la carpeta del programa es de solo lectura (o temporal), así que nada se escribe ahí
  - `logic/app_paths.py`: único lugar que decide las rutas (`config_dir`, `data_dir`, `log_file`, `etapa_state_file`, `etapa_loads_dir`)
  - Log: `%LOCALAPPDATA%\FACRET\logs\facret.log`, aparte de la configuración. Si no se puede escribir, la app abre igual sin archivo de registro; sin consola (el .exe), no se intenta escribir en ella
  - Contratos (`agencias.json`, `contracts/`) y la carpeta de la carga en Pago Empresas (`informes/cargas/`: evidencias, `carga_*.csv`, `ejecucion_*.log`): `%APPDATA%\FACRET\data\`. La primera vez se copian los que había en `facret/data/`; los originales no se borran y nunca se sobrescribe lo ya copiado
  - Sin datos de contratos, Contratos ETAPA abre vacía en lugar de fallar
  - El estado de una carga en curso sigue en `%LOCALAPPDATA%\FACRET\etapa_estado.json`, ahora pedido a `app_paths`
  - Las pruebas usan carpetas temporales (`FACRET_DATA_DIR` además de `FACRET_CONFIG_DIR` y `FACRET_LOG_FILE`): 7 pruebas nuevas en `tests/test_app_paths.py`
  - No se movieron los informes del clasificador automático (`data/informes/`) ni `reportes/`: quedan anotados en el ROADMAP
- **Barra de título propia del color del tema** (02/12/2026) — se esconde la barra de Windows (`page.window.title_bar_hidden`) y el header es la barra, con los colores de la paleta
  - Arrastre: `ft.WindowDragArea` alrededor del header le pide a Windows el arrastre nativo; funcionan acomodar la ventana en un borde y el doble clic para maximizar/restaurar. Probado arrastrando con el ratón real
  - `components/header/window_controls.py`: minimizar, maximizar/restaurar y cerrar (46 px, Codicons `chrome-*`); cerrar se pone rojo de Windows (`AppTheme.WINDOW_CLOSE_HOVER`). El ícono maximizar/restaurar sigue los cambios hechos por fuera (doble clic, Win + flechas, barra de tareas)
  - La abejita de FACRET reemplaza al ícono de Codicons: `assets/logo.png`, recortada de `favicon.png` sin la palabra (los originales no cambian)
  - `gui.CUSTOM_TITLE_BAR = False` vuelve a la barra normal de Windows sin tocar nada más
  - Corregido (02/12/2026): minimizar a veces necesitaba dos clics. Los botones de ventana, las herramientas y el buscador quedaban dentro de la zona de arrastre, que espera un posible doble clic (maximizar) antes de pasar cada clic; ahora la zona de arrastre es solo la marca y los espacios libres
  - Corregido (02/12/2026): clic en un resultado del buscador del header no abría la página si el clic duraba más de 0,2 s (la lista se escondía al perder el foco la caja). Ahora se cierra con una capa invisible detrás, como un menú desplegable: clic fuera la cierra, clic en un resultado lo abre
  - El buscador del header también encuentra "Configuración", "Acerca de FACRET" y cada opción de Configuración (carpeta de trabajo, remitente, paleta…), que llevan a Configuración
- **Distribución, paso B3: Configuración armada desde una lista de opciones** (02/12/2026) — al estilo de VS Code
  - `config/settings_schema.py`: la lista de opciones (clave, nombre, tipo, grupo, descripción). Agregar una opción = una línea. Las claves guardadas no cambian (`carpeta_trabajo`, `carpeta_outlook`, `correo_remitente`, `paleta`)
  - `logic/settings.py`: `save_setting()` valida antes de guardar (la carpeta existe, el correo tiene forma de correo, la carpeta de Outlook empieza por la bandeja, la paleta existe). Si el valor no sirve, no se guarda nada y se dice por qué
  - `components/settings_form.py`: fila "nombre y descripción · valor · botón" y panel de grupo, genéricos
  - Configuración: **Datos** (carpeta de trabajo con "Cambiar…"; dónde está el archivo de configuración, solo a la vista), **Outlook** (carpeta de correo con el árbol de Outlook; remitente con "Editar", el diálogo no se cierra si el correo no es válido) y **Apariencia** (paletas)
  - La barra de carpeta de trabajo de arriba guarda con la misma validación; cambiar la carpeta en Configuración actualiza la barra y el menú lateral
- **Distribución, paso B2: "Acerca de FACRET" en ventana flotante** (02/12/2026) — `components/about_window.py`, con la misma ventana FUI del selector de carpetas (`floating_window`). Se abre desde el menú "…" del pie del menú lateral y sale de Configuración, que queda solo con la paleta (la sección "Datos" llega en B3). Muestra la versión de FACRET, Flet y Python, dónde están la configuración y el registro, y los créditos (Codicons CC BY 4.0, Barlow OFL). "Copiar datos" deja la versión y las rutas en el portapapeles para reportar un problema desde otra PC. ROADMAP: barra de título propia del color del tema, para después de B3
- **Distribución, paso B: configuración fuera del programa y a prueba de daños** (02/12/2026) — `logic/config_manager.py` (autorizado para este cambio)
  - Vive en `%APPDATA%\FACRET\facs_config.json`: actualizar o reinstalar FACRET no la borra, y es la misma ruta en todas las PCs. Se edita solo desde Configuración
  - Primera vez: se copia la configuración anterior (`src/config/facs_config.json`); la original no se borra
  - Guardado seguro: archivo temporal + cambio de golpe (`os.replace`), con reintentos si otro proceso lo tiene abierto; cada guardado deja la versión anterior en `facs_config.json.bak`
  - Si el archivo se daña (JSON inválido): se aparta como `facs_config.dañado-AAAAMMDD-HHMMSS.json`, se recupera la copia `.bak` (o los valores por defecto) y al abrir aparece el aviso "Configuración recuperada" con la línea y columna del error. Si Windows no deja leerlo, no se guarda encima. Antes, un JSON dañado hacía que el siguiente guardado reemplazara toda la configuración por los valores por defecto
  - Los valores que falten se completan con los valores por defecto. Sin el correo personal en los valores por defecto (R9)
  - Las pruebas usan una carpeta temporal (`FACRET_CONFIG_DIR` en `tests/conftest.py`), nunca `%APPDATA%`: 10 pruebas nuevas en `tests/test_config_manager.py`
- **Distribución, paso A: una sola versión** (02/12/2026) — `src/version.py` es el único lugar de donde la app lee su versión (`0.1.0`); Configuración → Acerca de la muestra (antes decía "1.0.0" escrito a mano) y el log la anota al arrancar. `tests/test_version.py` exige que `pyproject.toml` diga lo mismo y prueba la comparación número por número (`0.11.0` > `0.1.2`). Plan completo (pasos A a G) en ROADMAP → "Distribución" y en [decisiones/2026-12-02_distribucion.md](docs/decisiones/2026-12-02_distribucion.md)
- **Menú lateral con scroll** (02/12/2026) — si el menú crece y no cabe, la lista de opciones (o los resultados de búsqueda) se desplaza; el buscador y el pie quedan fijos. Con 4 opciones se ve igual que antes. Probado con 20 opciones falsas
- **ROADMAP** (02/12/2026): secciones "Distribución" y más puntos en "Orden del código" (revisión de patrones de diseño)
- **Estilo "Expediente" en toda la app** (02/12/2026) — en 4 pasos, el estilo vive en `config/theme.py` y los componentes lo heredan
  - Paso 1, tema global: letra Barlow Medium para todo el texto, Barlow Condensed para títulos y Consolas para números (`FUENTE_TEXTO`, `FUENTE_TITULOS`, `FUENTE_NUMEROS`); las fuentes se registran desde `AppTheme.FUENTES`. Estilo por defecto de Flet para botones (esquinas de 4), diálogos (velo crema), tooltips, divisores y barras de desplazamiento
  - Paletas (02/12/2026): las paletas pasan a `config/theme.py` (`PALETTES`), con "FACRET" (el turquesa de siempre) primera y predeterminada. `AppTheme.apply_palette()` cambia todos los colores, también fondos, bordes y alias legacy. La elegida se guarda en la configuración (`paleta`) y se aplica al arrancar. Configuración marca la activa con la barra tomate y tiene "Restablecer predeterminada"
  - Nombres en inglés (regla R12) en el código de esta sesión: `theme.py` (medidas, fuentes, paletas), `components/icon.py` (antes `icono.py`), `components/panel.py`, `components/outlook_folder_picker.py` (antes `selector_carpetas_outlook.py`), `logic/outlook_service.py`, lo nuevo de `logic/facs_downloader.py`, las dos páginas FACS y sus pruebas. Los textos en pantalla y las claves guardadas en la configuración no cambian
  - `components/info_hint.py` (02/12/2026): ficha de información que aparece a la DERECHA de una fila (no tapa las filas de arriba ni de abajo), con fondo blanco algo opaco, borde fino y letra del color de la paleta suavizado. Aparece tras 0,5 s quieto sobre la fila y se va al salir. La usan las acciones de Gestión FACS en lugar del tooltip estándar; los botones de solo ícono siguen con el tooltip corto
  - Corregido (02/12/2026): los tooltips se veían con letra blanca sobre fondo transparente desde el paso 1. El fondo propio (`decoration`) de `TooltipTheme` no se aplica en Flet 0.28; se vuelve al tooltip estándar y solo se alarga la espera a 0,8 s para que no aparezca al cruzar las listas
  - Paso 2, marco de la app (02/12/2026): header ("FACRET" en letra condensada, buscador en español, íconos Codicons), barra de ruta (`FACRET › PÁGINA`), barra de carpeta de trabajo (ruta en letra de ancho fijo) y menú lateral (filas compactas, la página abierta con barra tomate, almacenamiento con números en ancho fijo). Sin colores ni medidas escritos a mano: todo sale de `AppTheme` y de `components/panel.py`. Los íconos del menú se definen por nombre Codicons en `config/menu_config.py`. El menú marca la página abierta aunque se llegue desde otro lado (engranaje, botón de la principal). Se quita el botón "Nueva acción" del menú, que no hacía nada. Nuevo `search_box()` en `panel.py` (lupa siempre visible), usado por los tres buscadores: header, menú y selector de carpetas. `AppTheme.SOFT_BACKGROUND` reemplaza al alias `GREY_100` en código nuevo
  - Paso 3, páginas (02/12/2026): Principal, Contratos y Configuración con las mismas piezas de `components/panel.py` (encabezado de una línea, paneles de borde fino, títulos de panel, botones e íconos Codicons, números en letra de ancho fijo). Piezas nuevas reutilizables: `single_column_page()`, `action_row()` (Gestión FACS ya la usa), `key_value_row()`, `stat_tile()`, y `page_header()` acepta un botón a la derecha. `AppTheme.TEXT_FIGURE` para cifras destacadas
    - Principal: se quitan las cifras fijas en 0 y la "Actividad reciente" que siempre estaba vacía; ahora muestra la última descarga real (correos, descargados, saltados, fecha) guardada por Download FACS y una lista "Flujo de trabajo" que lleva a cada página
    - Contratos: buscador común, Agregar/Editar/Eliminar con Codicons (Editar y Eliminar tenues hasta elegir un servicio), tabla compacta con códigos, montos y fechas en ancho fijo, la fila elegida con tinte tomate y el detalle a la derecha como ficha "etiqueta valor". Corregido: el total mensual no cambiaba al buscar
    - Configuración: tarjetas de paleta con borde fino; la activa con barra y ✓ tomate. "Acerca de" muestra también la paleta activa
  - Marco sin funciones falsas (02/12/2026): la campana ya no muestra el "3" inventado (vuelve cuando haya avisos reales). Se esconden Ayuda, el avatar con Perfil/Cerrar sesión del header y esas mismas opciones del menú "…" del pie del menú lateral (queda Configuración); `user_session.py` queda listo para cuando tengan función. El buscador del header ahora busca páginas del menú con la misma función que el menú lateral (`menu_config.search_menu()`), muestra los resultados en una lista flotante bajo la caja y Enter abre el primero
  - Paso 4, guardia de colores (02/12/2026): `tests/test_no_hardcoded_colors.py` revisa todo `src/` y falla, con archivo y línea, si encuentra un color escrito a mano fuera de `config/theme.py` (`"#…"` o `ft.Colors.X`; se permiten `TRANSPARENT` y `with_opacity` con colores del tema). Regla R14 en `claudio.md`. Se corrige el último caso: el fondo del área de contenido en `gui.py` (`GREY_50` → `SURFACE_VARIANT`, sigue la paleta). Con esto termina el estilo "Expediente" en 4 pasos
- **Servicio de Outlook y selector de carpetas** (02/12/2026)
  - `logic/outlook_service.py`: único lugar que habla con Outlook para carpetas. Lista todas las cuentas y bandejas por niveles (`cuentas()`, `subcarpetas()`), resuelve rutas cortas (`Inbox\...`) y completas (`\\cuenta\...`) con `obtener_carpeta()`. Cada operación abre su propia conexión, para poder usarse desde cualquier hilo. La descarga ya lo usa; el clasificador y el envío de correos pasarán después
  - `components/panel.py`: `ventana_flotante()` con rasgos FUI (esquinas en L, velo crema, títulos condensados)
  - `components/selector_carpetas_outlook.py`: árbol de carpetas con cantidad de correos, carga por niveles, búsqueda y la carpeta elegida resaltada en naranja. Download FACS lo abre con "Elegir…" en el diálogo de Origen
  - `config/theme.py`: `ACENTO` (naranja), `VELO` (crema) y `FUENTE_TITULOS` (Barlow Condensed, OFL, en `assets/fonts/`)
  - El árbol solo muestra carpetas de correo visibles: deja fuera Calendario, Contactos, Tareas, Notas y las carpetas internas ocultas
  - Probado contra el Outlook real (solo lectura): cuenta, bandejas y `FACS\TELECOM` (244 correos) en 2,4 s. Flet cierra los dos diálogos al cerrar el de arriba y, si Origen se reabre al instante, la página queda en negro: Origen se cierra antes de abrir el selector y se reabre con una pausa de 0,35 s
- **Download FACS compacta y con mejoras de descarga** (01/12/2026)
  - Mismo estilo que Gestión FACS: panel en 3 pasos (Origen, Qué descargar, Descargar) y registro a la derecha con la hora
  - Botones comunes en `components/panel.py`: `boton_texto` (ícono + palabra, borde fino) para la acción principal de una sección y `boton_icono` (16 px, color de texto, fondo al pasar el ratón) para los de solo ícono
  - Origen (carpeta de Outlook y remitente) como texto, editable con el botón "Editar" en un diálogo; se quita el campo "destinatario", que la descarga nunca usaba
  - `logic/facs_downloader.py`: filtro "desde una fecha", opción "si ya existe: saltar o guardar copia" (saltar evita los duplicados) y resultado con correos revisados, archivos descargados y saltados. El recorrido de correos es una función aparte, probada sin Outlook (`tests/test_facs_downloader.py`)
  - Resumen de la última descarga guardado en la configuración (`ultima_descarga`)
  - Error claro si la carpeta de Outlook no existe: dice cuál falta y qué carpetas hay en ese nivel (antes: "Array index out of bounds"). Los nombres de carpeta ya no distinguen mayúsculas
- **Interfaz más compacta: piloto en Gestión FACS** (01/12/2026)
  - `config/theme.py`: medidas comunes (espacios 4/8/12/16, esquinas de 4, filas de 30, bordes finos sin sombra) en un solo lugar. `get_card_style()` no cambia, así las demás páginas se ven igual por ahora
  - Gestión FACS: las 8 tarjetas pasan a una lista compacta en 4 pasos (Revisar, Limpiar, Renombrar, Procesar), con la descripción en un tooltip; se quita la tarjeta "Carpeta de trabajo", que no hacía nada
  - Las acciones que borran o renombran piden confirmación mostrando la carpeta; mientras una acción corre, las demás se desactivan
  - El registro mantiene su forma, ocupa la derecha y todo el alto, y cada mensaje lleva la hora
  - Títulos de grupo diferenciados (línea, franja y número en círculo); se quita el ícono ⚠, el tooltip avisa que pide confirmación
  - Íconos Codicons (los de VS Code, v0.0.45, CC BY 4.0) como fuente en `assets/fonts/codicon.ttf`, usados con `components/icono.py`; las páginas piden el ícono por nombre sin saber de qué librería viene
- **Limpieza y orden del proyecto** — paso 1 de 7 (28/11/2026)
  - Fuera de Git (siguen en disco): `facturas.csv`, `diagnostico_merge.csv`, `INVENTARIO_DATOS_ENLACES.csv`, `reportes/` y `src/config/facs_config.json`, por contener datos reales o personales en un repositorio público
  - Plantilla vacía `src/config/facs_config.example.json`
  - En otra PC: respaldar esos archivos antes de `git pull`, porque Git los quita de esa carpeta
  - Paso 3: un solo logger (`logic/logger.py`) que escribe de verdad en `logs/facret.log`: arranque, páginas abiertas, acciones, avisos y errores con detalle, incluidos los de hilos; se elimina `utils/logger.py`. También se borran las carpetas vacías de Poppler y `src/build/` (compilación de abril, se regenera al compilar)
  - Paso 4 (01/12/2026): documentación ordenada por temas en `docs/` (desarrollo, etapa, facturas, contratos, presupuesto, decisiones), con índice `docs/README.md` y `docs/ROADMAP.md`. `claudio.md` queda con las reglas numeradas y fechadas, y un índice de las decisiones fechadas (`docs/decisiones/`). Se eliminan `features.md` (repetía este CHANGELOG) y `modularidad.md` (lo útil pasa a `docs/ARCHITECTURE.md`). Los CSV del informe de pago pasan a `reportes/` y los dos scripts del informe buscan sus datos ahí, en cualquier PC
  - Paso 2: eliminados `src/poppler-24.08.0/` (474 archivos, ningún código lo usaba), `_legacy/` e `image/README/`; quitada la dependencia `pdf2image` (y con ella Pillow). Quedan en el historial de Git
- **Panel "Cargar facturas" (registro automático en Pago Empresas de ETAPA)** — Playwright + Flet, por lotes, con control de IVA y reanudación
  - Fase 1 (commit `104cae1`): modelos, reglas de IVA y parser de valores (formatos "1.151,15", "1151,15" y "$ 1151.15"), y lector de `facturas.csv`, con tests sin navegador
  - Fase 3 (lectura): `logic/etapa_playwright.py` con login manual, abrir órdenes, captura y volcado de la página, más `scripts/diagnostico_etapa.py`. Sin escribir nada en ETAPA
  - Fase 4-5 en curso: carga por lotes de 10 en la orden nueva, con revisión de órdenes abiertas ajenas, reanudación desde `etapa_estado.json` y confirmación `SI` antes de cada lote. Órdenes anuladas y ajenas nunca se tocan
  - Fase 7 en curso: `crear_orden` en `logic/etapa_playwright.py`, con validación previa de datos de quien registra (`logic/etapa_orden_datos.py`), confirmación del usuario antes de guardar y detección de la orden nueva por diferencia de ids. Sin ejecutar contra el sitio hasta autorización
  - Primera carga real (26/11/2026): lote de 50 guardado y verificado; el segundo lote falló por una carrera al leer la grilla de búsqueda (mejora H pendiente)
  - Procedimiento mensual, inventario de archivos y mejoras pendientes en `docs/etapa/cargar_facturas.md`
  - Dependencias nuevas: `playwright` (runtime), `pytest` (desarrollo) y Chromium descargado por Playwright
  - Diseño completo en `C:\Users\adminos\.claude\plans\glittery-toasting-pudding.md`
- **Clasificador automático de facturas ETAPA** — separa telecom, agua y revisar leyendo el XML del correo
  - `src/logic/facs_clasificador.py` — regla de clasificación sobre el XML, sin Outlook
  - `src/logic/outlook_reader.py` — lee `FACS` en Outlook clásico y mueve correos a `AGUA`, `TELECOM` o `REVISAR`
  - `src/scripts/clasificar_facturas.py` — punto de entrada; modo prueba por defecto, registro de procesados e informe diario en `data/informes/`
  - `src/scripts/instalar_tarea.bat` — crea la tarea programada cada hora
  - `src/scripts/crear_regla_outlook.bat` y `.py` — crea la regla `ETAPA a FACS` en Outlook clásico
  - Guía de instalación y solución de problemas en `docs/facturas/clasificador_facturas.md`
  - `data/informes/` excluido de Git por contener datos reales de facturas
- **Paso 6: Mejorar `rename_files_with_attributes()` para NC y Retenciones** (14/10/2026)
  - ❌ Actualmente: solo renombra facturas (formato: `FAC{estab}{ptoEmi}{secue}-{codigo}`)
  - ✨ Mejora: detectar tipo (factura/NC/retención) y aplicar nomenclatura específica
  
  **Nomenclatura por tipo:**
  - Factura: `FAC{estab}{ptoEmi}{secue}-{codigo}` (ej: FAC001003000404284-I0273682)
  - Nota de Crédito: `NOC{estab}{ptoEmi}{secue}-{codigo}` (ej: NOC001003000404284-I0205929)
  - Retención: `RET{estab}{ptoEmi}{secue}` (ej: RET001200000034150)
  
  **Cambios técnicos:**
  1. Crear helper `build_noc_filename()` para NC
  2. Crear helper `build_ret_filename()` para retenciones
  3. Actualizar `rename_files_with_attributes()` para detectar tipo y llamar helper correspondiente
  4. Usar `detect_document_type_etapa()` para detectar tipo
  
  **Beneficio:** Archivos organizados y fáciles de auditar por tipo de documento

### Features ✨
- **Logging Profesional** — Sistema centralizado con 5 niveles (DEBUG, INFO, WARNING, ERROR, CRITICAL)
  - Logs a archivo (`logs/facret.log`) + consola con colores
  - Rotación automática (10 MB máximo)
  - Timestamps y identificación de módulo
- **Helpers Reutilizables** — 6 componentes visuales genéricos en `components/helpers.py`
  - `build_stat_chip()` — chips etiqueta/valor
  - `build_status_text()` — texto con color por estado
  - `build_info_row()` — fila de información
  - `build_divider_section()` — secciones con divider
  - `build_action_card()` — tarjetas de acción
  - `build_labeled_field()` — campos con etiqueta
- **File Picker en Download FACS** — Botón "Explorar" para seleccionar carpetas
  - Opción 1: Copiar/pegar path (mantiene funcionalidad existente)
  - Opción 2: Diálogo nativo de selección (NUEVO)
- **Sincronización de Carpeta de Trabajo** — Compartida entre Download FACS y Gestión FACS
  - Actualiza automáticamente en sidebar sin interrumpir navegación
  - Usa `page.data["on_config_change"]` para comunicación desacoplada
- **Estadísticas en Tiempo Real en Sidebar** — Muestra tamaño, archivos, carpetas
  - Cálculo recursivo con `logic/folder_stats.py`
  - Se actualiza al guardar configuración
  - Formatea MB/GB automáticamente

### Completado ✅
- **Mejora de Docstrings: `detect_document_type_etapa()`** (14/10/2026)
  - ✅ Expandido docstring con parámetros, retorno, excepciones y ejemplo
  - ✅ Enriquecido mensajes de error con contexto específico
  - ✅ Separado manejo de ValueError (validación) vs Exception (parseo)
  - ✅ Mensajes ahora indican qué codDoc es válido (01, 04)
  - Beneficio: Mejor debugging y documentación profesional

### Improvements 🔧
- **Reducción de Duplicación** — ~50 líneas de código eliminadas
  - Helpers visuales centralizados
  - Fácil mantenimiento de componentes comunes
- **Arquitectura Modular** — Puntuación 8.5/10
  - Sin código muerto
  - Separación clara de capas
  - Bajo acoplamiento entre módulos
- **Documentación Consolidada** — Estructura profesional para GitHub
  - Archivos Markdown organizados en `docs/`
  - CONTRIBUTING.md para guía de desarrollo
  - ARCHITECTURE.md para visión técnica
- **Auditoría de Facturas Mejorada** — `facs_manager.py` (Octubre 2026)
  - Extrae `fechaEmision` del XML de cada factura
  - Registra `archivo_original` (nombre en el correo vs. nombre real)
  - CSV now incluye 5 columnas: code_inst, number_fac, value_serv, fecha_emision, archivo_original
  - Resuelve problema: ETAPA EP envía archivos con nombres incorrectos
  - Orden de operaciones: procesar XMLs ANTES de renombrar (preserva nombres originales)

### Documentation 📚
- `GUIA_LOGGING.md` — Cómo usar el sistema de logging
- `GUIA_HELPERS.md` — Cómo usar helpers reutilizables
- `ANALISIS_MODULARIDAD.md` — Análisis arquitectónico del proyecto
- `PROPUESTA_ESTRUCTURA_GITHUB.md` — Plan de reorganización formal

### Bug Fixes 🐛
- Corregido: `_estado_color()` removida sin actualizar usos
- Corregido: `_op_color()` removida sin actualizar usos

---

## [0.1.0] — 26 Julio 2026

### Initial Release 🚀

**Features:**
- Router dinámico con `importlib` — agregar páginas sin tocar `gui.py`
- Componentes reutilizables (header, sidebar, toolbar, settings)
- Sistema de temas Material Design 3 — cambio en tiempo real
- Módulo de Contratos ETAPA — tabla de 22 servicios
- Descarga de facturas desde Outlook — vía `win32com`
- Gestión y procesamiento de XML — renombrado, deduplicación, CSV/JSON
- Página principal con dashboard de resumen

**Architecture:**
- Separación clara: logic (sin Flet) | pages | components | models | config
- Tema centralizado en `AppTheme` — sin hardcoding de colores
- Menú de navegación en `menu_config.py` — fuente única de verdad
- Sistema de eventos vía `page.data` — desacoplamiento entre componentes
- Modelos como dataclasses simples — sin lógica de UI

**Data Model:**
- `Agencia` — 22 sedes y ubicaciones
- `Contrato` — ETAPA-RE1 con 22 servicios (internet + datos)
- `EnlaceInternet` y `EnlaceDatos` — tipos de servicio
- `Evento` — historial de cambios por servicio

**Documentation:**
- `README.md` — quick start e instalación
- `FLET_BASE_PROMPT.md` — template base para proyectos Flet
- `CONTRACTS_DESIGN.md` — diseño del módulo de contratos
- `MQTT_MONITOR_PROMPT.md` — especificación futura

---

## Notas sobre Versionado

- **Formato**: Semantic Versioning (MAJOR.MINOR.PATCH)
- **Canales**: development branch `facreto` → releases en tag
- **Próxima versión planeada**: 0.2.0 con MQTT monitoring

---

**Última actualización:** 26 de Julio 2026
