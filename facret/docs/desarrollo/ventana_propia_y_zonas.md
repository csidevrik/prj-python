# Barra de título propia y zonas de ventanas (FancyZones) — aprendizaje

**Fecha:** 2026-12-02 · **Estado:** barra propia resuelta; el acomodo de Windows (Snap Layouts) funciona; FancyZones toma el tamaño de la zona pero no su posición (diagnóstico en curso, sin corregir). No impide usar la app.

Este documento junta lo que aprendimos al darle a FACRET (Flet 0.28.3, Windows 11) una barra de título propia y al probarla con FancyZones de PowerToys. Está escrito para repetir la experiencia en otra app o en Linux, y para seguir la investigación pendiente.

---

## 1. Barra de título propia en Flet: lo que funcionó

| Problema | Solución | Por qué |
|---|---|---|
| Esconder la barra de Windows | `page.window.title_bar_hidden = True` | La ventana conserva su borde para cambiar de tamaño |
| **Arrastrar la ventana** desde la barra propia | Envolver la zona libre en `ft.WindowDragArea(content, maximizable=True)` | **No se mueve la ventana a mano** (calcular cuánto se movió el ratón y cambiar la posición: queda trabado o salta). `WindowDragArea` le pide a **Windows** que haga el arrastre nativo, el mismo de su barra normal. Por eso funcionan solos acomodar en un borde, Win + flechas y el doble clic para maximizar |
| La zona de arrastre no respondía en partes vacías | Darle fondo (`bgcolor`) al contenedor | Un contenedor sin fondo solo responde donde hay algo dibujado (texto, ícono) |
| Minimizar a veces necesitaba **dos clics** | Sacar los botones (y el buscador) **fuera** de la zona de arrastre | La zona escucha el doble clic (maximizar): retiene cada clic ~300 ms esperando el segundo. Los botones adentro pierden clics |
| Botones minimizar / maximizar / cerrar | `page.window.minimized = True`, `page.window.maximized = not …`, `page.window.close()` + `page.update()` | Íconos `chrome-*` de Codicons, 46 px de ancho como en Windows 11, cerrar en rojo al pasar el ratón |
| El ícono maximizar/restaurar se desincronizaba | `page.window.on_event`: en `MAXIMIZE`/`UNMAXIMIZE` actualizar el ícono; en `RESTORE` poner `page.window.minimized = False` | Si la ventana cambia "por fuera" (doble clic, Win + ↑, barra de tareas), Flet no lo sabe; y si su valor queda en `True`, el siguiente "minimizar" no envía ningún cambio |
| Interruptor para volver atrás | `gui.CUSTOM_TITLE_BAR = False` | Vuelve la barra normal sin tocar nada más |

Código: `src/components/header/responsive_header.py` (zonas de arrastre) y `src/components/header/window_controls.py` (botones).

**Lo que se pierde:** el menú de acomodo de Windows 11 al pasar el ratón sobre "maximizar" (Snap Layouts). Arrastrar al borde y Win + flechas siguen funcionando.

---

## 2. FancyZones: cómo funciona (lo que importa para una app)

- FancyZones **no mira el ratón directamente**: escucha dos avisos de Windows, `EVENT_SYSTEM_MOVESIZESTART` y `EVENT_SYSTEM_MOVESIZEEND` ("una ventana empezó/terminó de moverse"). Mientras tanto revisa si **Shift** está presionado y sombrea las zonas.
- Al terminar, **ajusta la ventana a la zona** y le deja una marca: la propiedad de ventana `FancyZones_zones` (máscara de bits con la zona; `32` = zona n.º 6).
- Descarta algunas ventanas según su configuración (`%LOCALAPPDATA%\Microsoft\PowerToys\FancyZones\settings.json`): `fancyzones_allowPopupWindowSnap` y `fancyzones_allowChildWindowSnap` en `false` excluyen ventanas "emergentes" e "hijas".
- Lo que acomodó queda en `app-zone-history.json` (por ruta del .exe).

---

## 3. El problema: FACRET toma el TAMAÑO de la zona, pero no su POSICIÓN

Síntoma: al soltar FACRET con Shift sobre una zona, la ventana queda con el tamaño exacto de la zona pero en el lugar donde se soltó el ratón. Pasa en **todas** las zonas de los dos monitores.

### Cómo lo investigamos
1. **Leer sin tocar:** PowerToys corriendo, configuración de FancyZones y estilos de la ventana (`GetWindowLong`). FACRET es una ventana normal (`WS_CAPTION`, `WS_THICKFRAME`, sin `WS_POPUP` ni `WS_EX_TOOLWINDOW`), **igual con barra propia o con la de Windows**. No la descarta por tipo.
2. **Arrastre real con Shift** (`SetCursorPos`, `mouse_event`, `keybd_event`) escuchando `MOVESIZESTART/END` con `SetWinEventHook`, y comparando la posición antes y después.
3. **Ventana de referencia:** una ventana normal de Windows Forms, para confirmar que el método activa FancyZones. ⚠ Tiene que estar en **otro proceso**: en el mismo, el arrastre entra en el ciclo modal de Windows y espera un "soltar el botón" que el propio script bloqueado nunca envía.
4. **Bisección:** ir quitando piezas hasta encontrar la que lo provoca.

### Resultados

| Ventana | Barra | Resultado |
|---|---|---|
| Ventana de referencia (Windows Forms) | Windows | ✅ tamaño y posición de la zona |
| Flet mínima (un texto) | Windows | ✅ |
| Flet mínima + tamaño fijo, + `on_resize`, + ícono | Windows | ✅ |
| Flet mínima + **fuente propia registrada y usada** (en el tema **o** en un solo texto) | Windows | ❌ tamaño sí, posición no |
| Flet mínima + fuente registrada pero sin usar | Windows | ✅ |
| FACRET con barra **de Windows** | Windows | ❌ |
| FACRET con barra **propia** | Propia | ❌ |

**Conclusión hasta hoy:** la causa **no es la barra de título propia**. Es usar una **fuente propia** (Barlow) en una ventana de Flet. Es constante (se repitió en todas las pruebas).

### Lo que dicen los datos
- Windows avisa `MOVESIZESTART` y `MOVESIZEEND` igual que con cualquier ventana.
- FancyZones **sí asigna la zona**: la ventana termina con `FancyZones_zones = 32` tanto cuando sale bien como cuando sale mal.
- Flet recibe un único aviso `moved`, en la posición donde se soltó; después el tamaño cambia y la posición **nunca** cambia.
- La "posición guardada" de Windows (`GetWindowPlacement`) coincide con la posición real: no queda guardado el rectángulo de la zona.

### Lo que SÍ funciona: el acomodo propio de Windows (Snap Layouts)

Observado por el usuario el 2026-12-02 en uno de sus monitores: al **arrastrar FACRET hasta el borde superior** de la pantalla aparece el menú flotante de acomodo de Windows 11. Al pasar sobre una posición, esa casilla se pinta de verde; al soltar, **FACRET queda exactamente en esa posición y con ese tamaño**, con la barra de título propia.

![Menú de acomodo de Windows al llevar FACRET al borde superior: la posición elegida se pinta de verde](img/snap_layouts_menu.jpg)

![FACRET acomodado por Windows en la mitad izquierda del monitor, con su barra de título propia (datos personales tapados)](img/snap_windows_facret.png)

Esto confirma dos cosas:
- **La barra de título propia no impide acomodar la ventana**: el arrastre nativo funciona y Windows la ubica bien.
- El problema es **solo con FancyZones**. La diferencia probable: el menú de Windows lo maneja Windows mismo al terminar el arrastre. FancyZones es otro programa que reacciona a los avisos de Windows y pide el ajuste desde afuera, de forma asíncrona (ver la hipótesis).

### Hipótesis (sin confirmar)
Una **carrera de tiempos**. FancyZones pide el ajuste a la zona de forma asíncrona (lo procesa el hilo de la ventana cuando puede). Si la ventana está ocupada, por ejemplo dibujando texto con la fuente propia mientras se mueve, el ajuste se procesa **antes** de que Windows cierre el arrastre, y el cierre del arrastre vuelve a poner la posición del ratón encima: queda el tamaño de la zona con la posición del ratón. Las apps livianas (Flet mínima, Warp) ganan la carrera.

---

### Duda abierta: ¿de verdad es la fuente?

El usuario duda de que la causa sea Barlow, y es una duda razonable: las pruebas muestran que **la fuente propia está relacionada**, pero no explican **por qué** una fuente movería una ventana. Puede ser la fuente en sí o solo el tiempo extra que toma dibujar con ella. Para separar estas dos cosas, la próxima prueba es:

| Prueba | Cómo | Si funciona… | Si falla… |
|---|---|---|---|
| Fuente del sistema en el tema | `page.theme = ft.Theme(font_family="Arial")` (o "Segoe UI", "Noto Sans" si está instalada), **sin** `page.fonts` | El problema es **cargar una fuente desde assets** | El problema es **cualquier fuente distinta de la predeterminada** |
| Otra fuente propia | Otra `.ttf` en `page.fonts` (por ejemplo Noto Sans) | Es algo de **Barlow** (el archivo) | Es **cargar cualquier fuente propia** |
| FACRET sin Barlow | En `gui.py`: `page.fonts = {**FONTS}` (solo los íconos) | Confirma la fuente en la app real | La causa es otra (los íconos Codicons también son una fuente propia: probar sin ellos) |

## 4. Próximos pasos posibles

1. **Hacer las pruebas de la tabla de arriba.**
2. **Confirmar la carrera** midiendo cuánto tarda la ventana en responder durante el arrastre, con y sin la fuente propia.
3. **Probar otra forma de cargar la fuente** (otra ruta, otro formato o precargarla) por si Flet la vuelve a procesar al cambiar de tamaño.
4. **Corrección desde la app (solo Windows):** al terminar un arrastre, leer `FancyZones_zones` de la propia ventana, calcular el rectángulo de esa zona con el diseño de FancyZones (`applied-layouts.json` + `custom-layouts.json`, relativo al área de trabajo del monitor) y mover la ventana ahí. Funciona, pero depende de detalles internos de FancyZones.
5. **Reportarlo a Flet** con la app mínima de este documento (es reproducible en 10 líneas). Borrador en la sección 7.

### App mínima que lo reproduce
```python
import flet as ft

def main(page: ft.Page):
    page.fonts = {"barlow": "fonts/Barlow-Medium.ttf"}       # fuente propia
    page.add(ft.Text("Texto en Barlow", font_family="barlow"))  # usada

ft.app(target=main, assets_dir="assets")
# Arrastrar con Shift a una zona de FancyZones: toma el tamaño, no la posición.
# Sin las dos líneas de la fuente: funciona.
```

---

## 5. Para Linux

Las ideas de la barra propia valen igual; lo que cambia es **quién manda en la posición de las ventanas**.

- **Barra propia:** `WindowDragArea` usa el arrastre nativo del sistema. En Linux, el plugin de ventanas que usa Flet delega el arrastre en el gestor de ventanas (en GTK, `gtk_window_begin_move_drag`). Igual que en Windows: no mover la ventana a mano.
- **Wayland** (GNOME y KDE recientes): una app **no puede** elegir su posición; solo pide "empezar a mover" y el **compositor** decide dónde queda. Por eso las zonas (las de KDE, o extensiones de GNOME de mosaico/zonas) las aplica el compositor, y es poco probable que exista la carrera de Windows. Ojo: en Wayland, `page.window.left/top` no tienen efecto.
- **X11:** el arrastre usa el mensaje `_NET_WM_MOVERESIZE`; el gestor de ventanas hace el movimiento y aplica sus zonas.
- **Equivalentes de FancyZones:** no hay PowerToys oficial para Linux. Hay alternativas como **KZones** (KDE) y extensiones de GNOME de zonas o mosaico (por ejemplo, *Tiling Shell* o *Tiling Assistant*). Verificar en cada una si respetan ventanas sin barra del sistema.
- **Cómo probar en Linux** (mismo método que aquí):
  1. App mínima de Flet sin fuente propia → ¿se acomoda?
  2. La misma con la fuente propia → ¿se acomoda?
  3. FACRET con `CUSTOM_TITLE_BAR = True` y `False`.
  4. Para automatizar en X11: `xdotool` (mover ratón, mantener teclas) y `xprop`/`wmctrl -lG` para leer posición y tamaño. En Wayland la automatización está restringida a propósito: probar a mano.

---

## 6. Para la comunidad de Flet

La idea es contarle a los desarrolladores de Flet (que usa Flutter por debajo) lo que encontramos, para que Flet mejore aunque no sea una necesidad de todos. Antes de publicarlo:
1. Hacer las pruebas de la "Duda abierta" (sección 3): el reporte es mucho más útil si dice si pasa con cualquier fuente o solo con fuentes cargadas desde assets.
2. Probar con la última versión de Flet (aquí: 0.28.3) por si ya está corregido.
3. Buscar si ya existe un reporte parecido en https://github.com/flet-dev/flet/issues ("FancyZones", "window position", "custom font").
4. Completar la versión de PowerToys (Configuración de PowerToys → General).

El reporte se publica desde la cuenta de GitHub del usuario, cuando él lo decida.

## 7. Borrador del reporte (en inglés, para GitHub de Flet)

```markdown
### Window loses its position (keeps only the size) when snapped with PowerToys FancyZones if a custom font is used

**Environment:** Flet 0.28.3 (flet-desktop), Python 3.12, Windows 11 Pro 22621, PowerToys FancyZones (version: TODO), two monitors 2560x1440.

**Steps:**
1. Run the minimal app below.
2. Drag the window by its (native) title bar, hold Shift so FancyZones shows its zones, drop it on a zone.

**Expected:** the window takes the zone's size AND position (as any native window, and as a minimal Flet app without a custom font does).

**Actual:** the window takes the zone's size, but stays where the mouse was released.

**Minimal repro:**
    import flet as ft

    def main(page: ft.Page):
        page.fonts = {"barlow": "fonts/Barlow-Medium.ttf"}
        page.add(ft.Text("Custom font", font_family="barlow"))

    ft.app(target=main, assets_dir="assets")

Removing the two font lines makes it work every time.

**What we measured (scripted drags with Shift, WinEvent hook):**
| Window | Result |
|---|---|
| Native WinForms window | OK |
| Minimal Flet app | OK (4 zones, 2 monitors) |
| + fixed size, + on_resize, + window icon | OK |
| + custom font registered AND used (theme or one Text) | size OK, position NOT applied |
| + custom font registered but not used | OK |
| Same with title_bar_hidden=True + WindowDragArea | size OK, position NOT applied |

- EVENT_SYSTEM_MOVESIZESTART/END are raised normally; FancyZones does assign the zone (window property `FancyZones_zones` is set in both the good and bad cases).
- Flet receives a single `moved` window event at the drop position; then the size changes and the position never does.
- Windows 11 Snap Layouts (drag to the top edge) works fine in all cases.

**Hypothesis:** a race — FancyZones applies the zone placement asynchronously; if the Flutter window is still busy (e.g. laying out text with the custom font), the placement is processed before the move/size loop ends and the loop's final position overwrites it.
```

## 8. Lecciones de método
- **Medir antes de corregir:** la primera intuición ("es la barra propia") era falsa; la bisección lo mostró en pocas pruebas.
- **Una referencia conocida** (una ventana normal) confirma que la herramienta de prueba sirve antes de culpar a la app.
- **Seguridad al automatizar ratón y teclado:** avisar antes, no arrastrar si no se encontró la ventana, soltar siempre Shift y el botón al final, y nunca crear la ventana de prueba en el mismo proceso que el script.
