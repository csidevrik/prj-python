# Distribución de FACRET: .exe, CI/CD y aviso de actualizaciones

**Fecha:** 2026-12-02
**Estado:** en curso (pasos A y B hechos)

## Problema
Hoy, en cada PC (incluida la del trabajo) hay que clonar el repositorio, tener Python y Poetry y ejecutar `poetry run python src/main.py`. La idea es que una PC desarrolle y las demás solo **instalen y se actualicen**.

## Decisión
1. FACRET se entrega como un **.exe** (con Python adentro) publicado en **GitHub Releases**.
2. **GitHub Actions** prueba cada cambio (CI) y, al crear una etiqueta de versión, compila y publica el .exe (CD).
3. **La app pregunta** al abrir cuál es la última versión publicada y avisa si hay una nueva. No se usa webhook: un webhook es GitHub llamando a un servidor, y las PCs cliente no son servidores. Es la app la que consulta (API pública de Releases).
4. Versionado semántico `MAYOR.MENOR.PARCHE`, comparado número por número (`0.11.0` > `0.1.2`).

## Pasos
| Paso | Qué | Estado |
|---|---|---|
| A | Una sola versión: `src/version.py` (la lee la app); `pyproject.toml` debe coincidir (lo vigila `tests/test_version.py`). Configuración la muestra y el log la anota al arrancar | Hecho |
| B | Configuración fuera del programa, en `%APPDATA%\FACRET`, para que actualizar el .exe no la borre. Ruta fija (como VS Code): no se puede mover desde la app, porque la app necesita saber dónde está antes de leerla. Se edita solo desde la pantalla Configuración, que muestra dónde está el archivo pero no ofrece abrirlo. Guardado seguro, copia `.bak` y recuperación automática si se daña | Hecho |
| C | CI: `.github/workflows/tests.yml` corre `pytest` en Windows en cada push | Pendiente |
| D | El .exe con `flet pack` (PyInstaller), probado a mano en otra PC | Pendiente |
| E | CD: al crear la etiqueta `vX.Y.Z`, GitHub compila y publica el .exe en Releases | Pendiente |
| F | La app avisa "Hay una versión nueva" y abre la descarga | Pendiente |
| G | La app se reemplaza sola (descarga, se cierra, un script cambia los archivos y la reabre) | Pendiente |

## Puntos a tener en cuenta
- **Repositorio público:** el .exe en Releases también será público. A favor: la consulta de versión no necesita token. Si el repositorio pasa a privado, cada PC necesitaría un token guardado, y eso choca con R8. Decidir antes del paso E.
- **PC del trabajo:** un .exe sin firma digital dispara Windows SmartScreen y TI puede bloquearlo. Consultar antes del paso D.
- **Playwright:** se conecta al Chrome instalado (CDP), así que no hay que empaquetar navegadores, pero el .exe crece. Probar en el paso D.
- **Datos personales (R9):** `DEFAULT_CONFIG` en `config_manager.py` tiene un correo personal escrito; al empaquetar, quedaría dentro del .exe público.
- **La versión 0.x** significa "en desarrollo". La `1.0.0` será la primera versión para instalar en todas las PCs.

## Alternativas descartadas
- **Webhook:** requiere un servidor siempre encendido que reciba los avisos; las PCs cliente no lo son.
- **Leer la versión de `pyproject.toml` en tiempo de ejecución:** el .exe no lleva ese archivo. Por eso la app la lee de `src/version.py` y una prueba exige que ambos coincidan.
- **`flet build windows`:** genera una app más "nativa", pero necesita Flutter SDK y Visual Studio en la PC que compila. `flet pack` es más simple para empezar; se puede cambiar después.
