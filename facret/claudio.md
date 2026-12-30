# claudio.md: reglas y decisiones del proyecto FACRET

> Este archivo NO se carga automáticamente. Al empezar una sesión, especialmente en otra PC, dile a Claude: **"lee claudio.md"**.

Este archivo tiene cuatro partes:
1. **Reglas**: cómo se trabaja en el proyecto. Valen siempre hasta que otra regla las reemplace de forma explícita.
2. **Decisiones fechadas**: qué se decidió y cuándo. El detalle está en `docs/decisiones/`.
3. **Mapa de documentos**: dónde está cada cosa.
4. **Dónde va cada cosa**: qué se escribe aquí y qué en otros documentos.

---

## Cómo se agregan o cambian reglas

- Cada regla tiene un número y la fecha en que se creó. Una regla nueva va al final con el número siguiente.
- **Una regla nueva no anula las anteriores.** Todas siguen valiendo juntas.
- Si una regla nueva cambia una regla concreta, lo dice: "Reemplaza a R4". La R4 no se borra: se marca **"Reemplazada por R12 (fecha)"**, para que quede el historial.
- Si dos reglas parecen chocar, Claude pregunta antes de actuar.

---

## 1. Reglas

### R1. No avanzar sin autorización explícita (2026-09-13)
Antes de:
- editar o crear archivos de código;
- correr comandos (Bash/PowerShell), instalar dependencias o software (ej. Docker);
- levantar o modificar contenedores o servicios;

Claude debe **explicar qué va a hacer y por qué**, y esperar un **"sí" explícito**. Aprobar una decisión de diseño no es aprobar la instalación de software ni correr scripts: no se encadenan pasos.

**Excepciones:** la documentación (`.md`), las respuestas explicativas y la lectura (leer archivos, `git status`, explorar el repo) no requieren autorización.

**Motivo:** en una sesión anterior, tras unas preguntas de diseño sobre contratos, Claude instaló Docker Desktop, editó archivos, actualizó dependencias y corrió pruebas sin explicar el plan primero. El usuario quiere entender primero y decidir después.

### R2. Anotar en el CHANGELOG antes y después de cada trabajo significativo (2026-10-14)
1. Antes de empezar: escribir en `CHANGELOG.md` → "En Progreso" qué se hará y sus pasos.
2. Hacer los cambios, respetando R1.
3. Al terminar: pasarlo a "Completado" con lo logrado y los errores corregidos.
4. Commit con un mensaje que explique lo hecho (lo hace el usuario, ver R11).

**Motivo:** que la documentación y el código vayan juntos y se sepa qué se hizo, cuándo y por qué.

### R3. No versionar `data/informes/` (2026-10-28)
Contiene datos reales de facturas. Ya está en `.gitignore`.

### R4. La tarea programada del clasificador, activa en una sola PC (2026-10-28)
Solo en la PC principal. Las carpetas de Outlook viajan por IMAP, pero el registro (`procesados.json`) y los informes son locales.

### R5. La regla de Outlook y la tarea programada se crean solo con sus scripts (2026-10-28)
- Regla `ETAPA a FACS`: `src/scripts/crear_regla_outlook.bat`.
- Tarea: `src/scripts/instalar_tarea.bat`.

No se crean ni modifican a mano.

### R6. Remitente de ETAPA: `info@comunicados-etapa.com` (2026-10-28)
Debe coincidir exactamente en la regla de Outlook y en `src/logic/outlook_reader.py`.

### R7. Lo que la carga en Pago Empresas de ETAPA nunca hace (2026-11-26)
- Anular órdenes.
- Usar "Agregar deuda por RUC" (`AGREGARDEUDAPORRUC`).
- Vaciar el carrito con "Todos".
- Pulsar "Generar Pago".
- Tocar órdenes de otras personas.

Una prueba automática (`tests/test_etapa_playwright_solo_lectura.py`) comprueba que esas acciones no aparezcan en el código.

### R8. Nunca escribir ni guardar contraseñas (2026-11-26)
El inicio de sesión y el reCAPTCHA de ETAPA los hace siempre el usuario.

### R9. Los datos reales y personales no se suben a Git (2026-11-28)
El repositorio de GitHub es **público**. Quedan fuera de Git: `reportes/` (incluidos los CSV del informe de pago), `facturas.csv`, `src/config/facs_config.json` (ubicación anterior; la configuración vive ahora en `%APPDATA%\FACRET`, fuera del repositorio; hay plantilla `facs_config.example.json`) y `data/informes/`.

En otra PC, antes de `git pull`, hay que respaldar esos archivos, porque Git los quita de esa carpeta.

### R10. Mantener este archivo y el orden de `docs/` (2026-12-01)
- Si se crea, mueve o elimina un documento, se actualiza el **Mapa de documentos** de este archivo y `docs/README.md`.
- Cada decisión nueva se escribe en `docs/decisiones/AAAA-MM-DD_tema.md` y se agrega al índice de abajo. Si una decisión cambia otra anterior, la nueva lo dice ("Reemplaza a la del 2026-10-19") y la anterior se marca como reemplazada, sin borrarla.

### R11. Los commits los hace el usuario (2026-12-01)
Por defecto, el usuario hace los commits y el push, y es responsable de ellos. Claude deja los cambios listos, explica qué incluir y propone el mensaje del commit, pero no ejecuta `git commit` ni `git push`.

**Excepción:** si el usuario lo pide explícitamente en ese momento ("haz el commit"), Claude lo hace. Ese permiso vale solo para ese commit, no para los siguientes.

### R12. Nombres de código en inglés (2026-12-02)
Funciones, métodos, clases, variables, constantes y nombres de archivo nuevos van en **inglés** (`apply_palette`, `FloatingWindow`, `outlook_service.py`). En **español** van el texto que ve el usuario, los comentarios, los docstrings, los mensajes del log y los valores que se guardan en archivos de datos o configuración.

El código anterior con nombres en español (sobre todo los módulos de ETAPA de noviembre) se pasa a inglés más adelante, en un trabajo aparte y con autorización.

### R13. Reutilizar antes de escribir (2026-12-02)
Antes de escribir una función, buscar si ya existe una que haga lo mismo y usarla. Lo que se repite en dos lugares pasa a una función genérica en el lugar que le corresponde:
- estilo (colores, paletas, fuentes, medidas) → `config/theme.py`
- piezas visuales → `components/`
- lógica → `logic/`

Una página no copia colores, medidas ni lógica: los pide. Ejemplo y detalle en `docs/ARCHITECTURE.md` → "Principios de diseño".

### R14. Los colores solo se escriben en `config/theme.py` (2026-12-02)
Ningún archivo fuera de `src/config/theme.py` escribe un color a mano: ni `"#1a73e8"` ni `ft.Colors.GREY_50`. Se usa por nombre desde `AppTheme` (`T.PRIMARY`, `T.SURFACE_VARIANT`, `T.ACCENT`…); si el color que hace falta no existe, se agrega en `theme.py` con un comentario de para qué sirve. Así el cambio de paleta llega a toda la app. Se permiten `ft.Colors.TRANSPARENT` (sin color) y `ft.Colors.with_opacity(…, T.ALGO)`.

La cumple sola la prueba `tests/test_no_hardcoded_colors.py`: si alguien escribe un color a mano, `pytest` falla y dice el archivo y la línea. Tamaños y fuentes también se piden por nombre (`T.TEXT`, `T.SPACE_M`, `T.FONT_NUMBERS`), pero todavía quedan números escritos en código viejo y la prueba no los revisa.

---

## 2. Decisiones fechadas

| Fecha | Tema | Estado | Detalle |
|---|---|---|---|
| 2026-09-14 | Infraestructura y períodos de contrato (RE1, RE2, paradas, oficinas) | Vigente, sin implementar | [decisiones/2026-09-14_infraestructura_contratos.md](docs/decisiones/2026-09-14_infraestructura_contratos.md) |
| 2026-10-05 | Fecha de emisión y nombre original en `facturas.csv` | Implementada | [decisiones/2026-10-05_facturas_fecha_emision_y_nombre_original.md](docs/decisiones/2026-10-05_facturas_fecha_emision_y_nombre_original.md) |
| 2026-10-19 | Cómo compartir el Excel de presupuestos con Claude | Vigente | [decisiones/2026-10-19_compartir_excel.md](docs/decisiones/2026-10-19_compartir_excel.md) |
| 2026-10-25 | Presupuesto versionado | Vigente, sin implementar | [decisiones/2026-10-25_presupuesto_versionado.md](docs/decisiones/2026-10-25_presupuesto_versionado.md) |
| 2026-10-27 | FechaMaxPago desde los campos adicionales del XML | Implementada | [decisiones/2026-10-27_fecha_max_pago.md](docs/decisiones/2026-10-27_fecha_max_pago.md) |
| 2026-10-28 | Clasificador automático de facturas (agua, telecom, revisar) | En uso | [decisiones/2026-10-28_clasificador_facturas.md](docs/decisiones/2026-10-28_clasificador_facturas.md) |
| 2026-11-11 | Generador del informe técnico previo al pago | En uso | [decisiones/2026-11-11_informe_pago.md](docs/decisiones/2026-11-11_informe_pago.md) |
| 2026-11-26 | Carga en Pago Empresas: lotes de 10 y mejoras pendientes A a H | En uso | [etapa/cargar_facturas.md](docs/etapa/cargar_facturas.md), secciones 5 y 6 |
| 2026-12-02 | Distribución: .exe en GitHub Releases, CI/CD y aviso de actualizaciones (pasos A a G) | En curso (A y B hechos) | [decisiones/2026-12-02_distribucion.md](docs/decisiones/2026-12-02_distribucion.md) |
| 2026-12-14 | Base de datos de servicios y eventos por pago. En la rama `facreto-servicios`: los formularios guardan en `servicios.json` (contrato nuevo) y la página Contratos ETAPA sigue mostrando el contrato anterior de 23 enlaces (`contracts/*.json`); son fuentes separadas | Implementación en curso (Fase 1A) | [decisiones/2026-12-14_base_servicios.md](docs/decisiones/2026-12-14_base_servicios.md) |
| 2026-12-30 | Modelo de servicios v2: ubicaciones (modelo general), planes, proveedor, contrato y equipos como tablas propias; importación única de los 96 servicios comprobada contra el informe de pago. Complementa la decisión del 2026-12-14 | Acordado; paso 1 hecho (proveedores, contratos y ubicaciones) | [decisiones/2026-12-30_modelo_servicios_v2.md](docs/decisiones/2026-12-30_modelo_servicios_v2.md) |

---

## 3. Mapa de documentos

| Dónde | Qué hay |
|---|---|
| `README.md` | Presentación del proyecto e instalación rápida |
| `CHANGELOG.md` | Qué cambió y cuándo; lo que está en progreso |
| `CONTRIBUTING.md` | Cómo programar en el proyecto: estilo, commits, cómo agregar una página |
| `claudio.md` | Este archivo: reglas, decisiones y mapa |
| `docs/README.md` | Índice de toda la documentación |
| `docs/ARCHITECTURE.md` | Cómo está construida la app: capas, router, flujos |
| `docs/SETUP.md` | Instalación detallada |
| `docs/ROADMAP.md` | Todo lo pendiente y planeado, en un solo lugar |
| `docs/decisiones/` | Decisiones fechadas (ver índice arriba) |
| `docs/desarrollo/` | Guías para programar: `logging.md`, `helpers.md`, plantilla `FLET_BASE_PROMPT.md` |
| `docs/facturas/` | `clasificador_facturas.md`: instalación y problemas del clasificador |
| `docs/etapa/` | `cargar_facturas.md` (procedimiento mensual) y `PROMPT_carga_facturas.md` (requerimiento original) |
| `docs/contratos/` | Diseño de contratos (`DESIGN.md`), MongoDB de incidentes (`CONTRATOS_ETAPA_MONGO.md`) y monitoreo MQTT (`mqtt-monitoring.md`) |
| `docs/presupuesto/` | FASE0, FASE1, plan de cálculo y preguntas del presupuesto |
| `reportes/` (fuera de Git) | Informes de pago en Word y sus CSV: `facturas.csv`, `INVENTARIO_DATOS_ENLACES.csv`, `diagnostico_merge.csv` |

---

## 4. Dónde va cada cosa

| Si es… | Va en… | Ejemplo |
|---|---|---|
| Una forma de trabajar que debe cumplirse siempre | **Regla nueva aquí** (R11, R12…) | "No tocar órdenes ajenas en ETAPA" |
| Algo que se decidió tras analizar opciones | **`docs/decisiones/`** con fecha + una línea en el índice de arriba | "Usaremos lotes de 10" |
| Cómo está construida la app (carpetas, capas, flujos) | **`docs/ARCHITECTURE.md`** | "Las páginas se registran en `menu_config.py`" |
| Pasos para hacer una tarea | **Una guía en `docs/<tema>/`** | Procedimiento mensual de la carga en ETAPA |
| Qué cambió en el código | **`CHANGELOG.md`** | "Paso 3: un solo logger" |
| Algo que se hará más adelante | **`docs/ROADMAP.md`** | Notificaciones por correo |

En resumen: **aquí van solo las reglas y el índice.** Los detalles largos viven en `docs/` y este archivo apunta a ellos.
