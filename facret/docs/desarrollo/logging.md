# 📝 Guía: Sistema de Logging

Trazabilidad completa de errores, advertencias e información para facilitar debugging.

---

## 🎯 Características

- ✅ Logs a archivo (`%LOCALAPPDATA%\FACRET\logs\facret.log`, ruta en `logic/app_paths.py`) + consola con colores cuando la hay (el `.exe` no tiene consola)
- ✅ Si la carpeta del log no se puede escribir, la app sigue funcionando sin archivo de registro: el log nunca impide que FACRET abra
- ✅ Rotación automática (10 MB máximo; `facret.log.1` … `.5`). Cada línea lleva fecha y hora
- La ubicación anterior (`facret/logs/`) ya no se usa; los registros viejos quedan ahí
- ✅ 5 niveles: DEBUG, INFO, WARNING, ERROR, CRITICAL
- ✅ Timestamps y nombres de módulo
- ✅ DEBUG siempre a archivo; consola respeta nivel configurado

---

## 📋 Qué escribe hoy la aplicación

| Nivel | Cuándo | Ejemplo |
|---|---|---|
| INFO | Arranque y carpeta de trabajo | `facret.main \| FACRET iniciando - log en ...` |
| INFO | Página abierta o carpeta cambiada | `facret.gui \| Página abierta: Gestión FACS` |
| INFO | Cada mensaje que muestran los paneles de Download FACS y Gestión FACS | `facret.pages.facs_manager_page \| Procesados 103 XML → facturas.json + facturas.csv` |
| WARNING | Estadísticas de carpeta que no se pudieron leer | `facret.logic.folder_stats \| No se pudieron leer...` |
| ERROR | Una acción o descarga que falla, con el detalle completo del error | `facret.pages.facs_downloader_page \| Falló la descarga...` |
| ERROR / CRITICAL | Cualquier error que nadie atrapó, también en hilos | `facret.errores \| Error no atrapado en el hilo ...` |
| DEBUG | Botones que aún no hacen nada (ayuda, perfil, cerrar sesión) | `... (sin implementar)` |

Los scripts (clasificador y carga en ETAPA) escriben en el mismo archivo. Las pruebas escriben en una carpeta temporal (`FACRET_LOG_FILE`), nunca en el log real.

---

## 🚀 Uso Básico

### Importar logger en tu archivo

```python
from logic.logger import get_logger

logger = get_logger(__name__)
```

### Usar en tu código

```python
# INFO — eventos normales
logger.info("Carpeta cargada: D:\\Facturas")
logger.info(f"Se encontraron {count} archivos")

# WARNING — situaciones anómalas pero recuperables
logger.warning("Carpeta vacía, no hay archivos a procesar")

# ERROR — errores que detienen una operación
logger.error(f"No se pudo leer XML: {filepath}")
logger.error(f"Conexión a Outlook fallida: {ex}")

# DEBUG — información detallada para debugging
logger.debug(f"Iterando sobre {len(files)} archivos")
logger.debug(f"Estadísticas: {stats}")

# CRITICAL — errores graves en la aplicación
logger.critical("Fallo crítico: no se pudo inicializar UI")
```

---

## 📂 Archivos de Log

```
facret/
├── logs/
│   ├── facret.log           ← Log actual
│   ├── facret.log.1         ← Backup 1
│   ├── facret.log.2         ← Backup 2
│   └── ...
```

**Rotación:** Cuando `facret.log` alcanza 10 MB, se renombra a `.1` y se crea uno nuevo.

---

## 🎨 Niveles de Log

| Nivel | Color | Cuándo usar | Ejemplo |
|-------|-------|-------------|---------|
| **DEBUG** | Cyan | Información detallada | `"Procesando fila 42 de 100"` |
| **INFO** | Green | Eventos normales | `"Carpeta cargada exitosamente"` |
| **WARNING** | Yellow | Situaciones anómalas | `"Archivo no legible, saltando"` |
| **ERROR** | Red | Errores recuperables | `"Fallo al conectar: {ex}"` |
| **CRITICAL** | Magenta | Errores graves | `"App no puede inicializar"` |

---

## 💡 Ejemplos Prácticos

### En logic/folder_stats.py

```python
from logic.logger import get_logger

logger = get_logger(__name__)

def get_folder_stats(folder_path):
    logger.debug(f"Analizando carpeta: {folder_path}")
    
    try:
        path = Path(folder_path)
        if not path.exists():
            logger.warning(f"Carpeta no existe: {folder_path}")
            return None
        
        num_files = len(list(path.rglob("*")))
        logger.info(f"Encontrados {num_files} items")
        return FolderStats(...)
    
    except Exception as e:
        logger.error(f"Error: {e}")
        return None
```

### En pages/

```python
from logic.logger import get_logger

logger = get_logger(__name__)

class MiPagina:
    def _on_button_click(self, e):
        try:
            logger.debug("Usuario hizo clic en botón")
            # ... lógica ...
            logger.info("Operación exitosa")
        except Exception as ex:
            logger.error(f"Error: {ex}")
```

---

## 🔍 Leer Logs

### Opción 1: Desde archivo

```bash
# Ver últimas 50 líneas
tail -50 facret/logs/facret.log

# Ver todos los errores
grep ERROR facret/logs/facret.log

# Ver todos los eventos
cat facret/logs/facret.log
```

### Opción 2: En consola (mientras corre la app)

```
INFO | facret | Carpeta cargada: D:\Facturas
DEBUG | facret.folder_stats | Analizando carpeta...
INFO | facret.folder_stats | Encontrados 42 items
WARNING | facret.contracts_loader | Carpeta vacía
ERROR | facret | Fallo al conectar Outlook: [Exception]
```

---

## ⚠️ Buenas Prácticas

### ✅ Haz esto

```python
# Logs con información útil
logger.info(f"Descargados {count} archivos de {folder}")
logger.error(f"Fallo al guardar: {ex.__class__.__name__}: {ex}")
logger.debug(f"Estadísticas: {stats}")
```

### ❌ No hagas esto

```python
# Logs genéricos sin contexto
logger.info("Listo")
logger.error("Error")

# Logs con valores vacíos
logger.info(f"Resultado: {result}")  # ← Si result es None, confuso
```

---

## 🔧 Configuración Avanzada

### Cómo está armado

- `logic/logger.py` es el **único** logger (el antiguo `utils/logger.py` se eliminó).
- Se configura solo al importarse: archivo en DEBUG y consola en INFO.
- `get_logger(__name__)` devuelve un logger hijo de `facret` (por ejemplo `facret.logic.facs_manager`), así que todo llega al mismo archivo.
- `main.py` llama a `registrar_errores_no_atrapados()` para que los errores no atrapados, también los de hilos, queden en el log.
- Dentro de un `except`, usa `logger.exception("qué se intentaba")`: guarda el mensaje y el detalle completo del error.
- Para escribir en otro archivo, define la variable de entorno `FACRET_LOG_FILE` antes de arrancar.

### Niveles disponibles

```python
logging.DEBUG       # ← Máxima información
logging.INFO        # ← Normal (default)
logging.WARNING     # ← Solo advertencias+
logging.ERROR       # ← Solo errores+
logging.CRITICAL    # ← Errores graves
```

---

## 📊 Estadísticas

- **Archivo actual:** `facret/logs/facret.log`
- **Tamaño máximo:** 10 MB
- **Backups mantenidos:** 5 archivos
- **Total máximo:** 50 MB histórico

---

## ✅ Checklist: Agregar Logging a una Página

- [ ] Importar: `from logic.logger import get_logger`
- [ ] Crear instancia: `logger = get_logger(__name__)`
- [ ] INFO para eventos normales
- [ ] WARNING para situaciones anómalas
- [ ] ERROR en bloques try/except
- [ ] DEBUG para operaciones detalladas
- [ ] Probar: ejecutar y verificar logs en consola

---

**Última actualización:** 30 de noviembre de 2026
