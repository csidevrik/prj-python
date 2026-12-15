# Base de datos de servicios y eventos por pago

**Fecha:** 2026-12-14 (estado actualizado el 2026-12-15)  
**Estado:** Vigente, implementación en curso en la rama `facreto-servicios`  
**Autor:** Carlos Sigua + Claude  

---

## Estado actual (rama `facreto-servicios`)

Hoy conviven **dos fuentes de datos separadas**. No se mezclan a propósito:

| | Contrato anterior (23 enlaces) | Contrato nuevo RE-CEP-EMOVEP-2026-03 |
|---|---|---|
| Qué muestra / guarda | La tabla, el detalle, la edición y los eventos de **Contratos ETAPA** | Lo que se registra con el **Administrador de Servicios** |
| Dónde están los datos | `%APPDATA%\FACRET\data\agencias.json` y `contracts\*.json` (se leen con `logic/contracts_loader.py`) | `servicios.json` en OneDrive (ruta abajo) |
| Quién lo escribe | `logic/contracts_writer.py` | `logic/services_manager.py` |
| Modelo | `models/models.py` (`EnlaceInternet`, `EnlaceDatos`, `EnlaceHousing`) | Diccionarios en `servicios.json` (ver más abajo) |

**Qué pasó con la página.** El commit `ad945cd` sobrescribió por error la página original `pages/contracts_page.py` (la del contrato anterior) con una versión vacía. Se restauró desde `ad945cd^` y se le agregó solo el botón **Administrador de Servicios** en la cabecera.

**Consecuencia que hay que tener presente:** el cuadro de búsqueda y la tabla de Contratos ETAPA muestran **solo el contrato anterior de 23 enlaces**. Los servicios que se guardan con los formularios **no aparecen todavía en esa tabla**: se ven abriendo `servicios.json`. Unir las dos vistas es trabajo pendiente y debe decidirse antes de hacerlo.

### Qué hay construido

- `logic/services_manager.py` (`ServicesManager`): lee y guarda `servicios.json`. Tablas dentro del archivo: `grupos`, `servicios`, `eventos`, `pendientes`.
- **Tabla `grupos` (G1–G5)** aparte, con id, nombre, categoría, descripción y activo; el servicio solo guarda el id del grupo y la categoría se toma de la tabla. Si el archivo no la trae, se precarga. Todavía no hay formulario para editar los grupos: se editan en el JSON.
- Tres formularios flotantes (`components/services_form.py`): **Housing**, **Internet** y **Datos**, abiertos desde Contratos ETAPA → Administrador de Servicios → tipo de servicio.
  - **Internet:** una sola ubicación (agencia, dirección, IP pública y GPS opcionales). No tiene dos extremos.
  - **Datos:** dos ubicaciones (extremo A y B) con VLAN opcional; sin IP pública.
  - **Housing:** una ubicación, rack y U física.
  - Si falta la IP pública de un Internet, o las direcciones de un Datos, se anota en `pendientes`.
- Selector de grupo con ficha de descripción (`components/hud_select.py`).
- Campos y botones de los formularios con el estilo de la app (`form_field`, `form_dropdown`, `text_button` en `components/panel.py`).

### Qué falta

- Probar el guardado real de los tres formularios y revisar el `servicios.json` resultante.
- **Alinear el modelo con `models.py`:** los estados aquí son `activo/inactivo/suspendido` y allá `ACTIVE/CANCELED`; faltan `valor_mensual`, `tecnologia`, `isp` (en Internet) y `estado_operativo`. Las fechas ya se llaman `fecha_inicio` y `fecha_fin` en los dos.
- Decidir si las ubicaciones se eligen del catálogo `agencias.json` en vez de escribirse a mano.
- Formulario de catálogo de grupos y opción en Configuración para elegir dónde se guarda `servicios.json`.
- Cargar los servicios de P01 y P02 y los eventos; vista de pendientes; editar y eliminar.
- Decidir cómo se ven juntos el contrato anterior y el nuevo en Contratos ETAPA.

---

## Problema

Hoy los servicios del contrato nuevo existen solo en los PDFs de los informes de pago:
- **P01 (Sep):** 64 servicios (42 base + 22 paradas nuevas)
- **P02 (Oct):** +45 servicios G4 (radares) + 10 paradas nuevas solicitadas (7 instaladas, 3 pendientes por obra civil)
- **P03 (Nov):** 96 servicios según ZIP de ETAPA

Sin una base centralizada:
- No se sabe qué servicios estaban activos en cada mes
- El historial de problemas (obra civil, instalaciones, duplicados) está disperso
- Cuando cambie el administrador, otro tendrá que re-leer todos los PDFs para entender qué pasó

---

## Solución

Una base de **servicios + grupos + eventos** en un solo `servicios.json` que viva en OneDrive:
- **Central:** todos los servicios del contrato, con tipo, grupo, ancho de banda y fechas
- **Histórica:** qué pasó en cada pago (instalaciones nuevas, problemas, notas)
- **Heredable:** cuando cambie el administrador, queda todo documentado

JSON es solo el formato del archivo: el modelo sigue la disciplina de tablas relacionadas (el servicio apunta al grupo por su id).

### Grupos

| Id | Nombre | Categoría |
|---|---|---|
| G1 | Agencias de mayor afluencia | Enlaces principales |
| G2 | Agencias de menor afluencia | Enlaces principales |
| G3 | Matriz, centro de datos y respaldo | Enlaces principales |
| G4 | Radares | Radares |
| G5 | Paradas inteligentes | Paradas inteligentes |

Las descripciones de G4 y G5 son provisionales. G3 incluye el Internet de respaldo, que solo entra en funcionamiento si cae el enlace de Misicata.

### Tabla de servicios (ejemplo, sin los campos por tipo)

```
cod_serv  | tipo      | grupo | bandwidth | ubicación           | fecha_inicio | fecha_fin  | estado
----------|-----------|-------|-----------|---------------------|--------------|------------|---------
I0247963  | INTERNET  | G1    | 25 MBPS   | CAPULISPAMBA        | 2026-09-07   | 2029-09-06 | activo
HOU00013  | HOUSING   | G4    | 0         | DATA CENTER ETAPA   | 2026-10-02   | 2029-09-06 | activo
RDD02300  | DATOS     | G4    | 50 MBPS   | CIRCUNVALACION SUR  | 2026-10-02   | 2029-09-06 | activo
```

### Tabla de eventos por pago

```
pago | tipo_evento             | fecha      | descripción
-----|-------------------------|------------|----------------------------------------------------
P01  | INSTALACION_PARADAS_X22 | 2026-09-07 | 22 paradas nuevas instaladas en septiembre
P02  | INSTALACION_RADARES_X45 | 2026-10-02 | G4 completo: radares + datos, comenzó 02-oct
P02  | OBRA_CIVIL_PENDIENTE    | 2026-10-14 | 3 paradas sin fibra por Subgerencia Administrativa
P02  | FACTURACION_DUPLICADA   | 2026-10-20 | Algunas paradas facturadas 2x (montos diferentes)
P03  | FACTURACION_NORMAL      | 2026-11-01 | 96 servicios, sin incidentes
```

---

## Fases de llenado

1. **Fase 1, manual:** con los formularios de la app, desde los PDFs de P01 y P02.
2. **Fase 2, extracción del PDF (enero en adelante):** la app lee la Tabla 5 del informe y la persona confirma.
3. **Fase 3, mantenimiento mensual:** al cerrar cada pago, cargar lo nuevo y escribir qué pasó en los eventos.

---

## Cómo se conectará con "Pagos del Contrato" (todavía no existe)

Al ver un pago, la app contaría los servicios esperados (los activos en ese período de `servicios.json`), los comparará con los XML recibidos en la carpeta del pago y mostrará los eventos de ese pago. Ejemplo para P03: 96 esperados, 96 recibidos, 100 %.

---

## Almacenamiento

**Archivo:** `servicios.json`  
**Ruta por defecto:** `C:\Users\csigua\OneDrive\2A-JOB02-EMOVEP\2026\CONTRATOS\CONTRACTUAL\EMOVEP-COMP-2026-006-CP\EJECUCION\DATA\servicios.json`  
**Pendiente:** opción en Configuración para elegir otra ruta.

Estructura:

```json
{
  "metadata": {"contrato": "RE-CEP-EMOVEP-2026-03", "...": "..."},
  "grupos":   [{"id": "G1", "nombre": "...", "categoria": "...", "descripcion": "...", "activo": true}],
  "servicios": [{"cod_serv": "I0247963", "tipo": "INTERNET", "grupo": "G1", "fecha_inicio": "...", "detalles": {}}],
  "eventos":  [{"pago": "P01", "tipo_evento": "...", "fecha": "...", "descripcion": "..."}],
  "pendientes": [{"tipo": "IP_PUBLICA", "cod_serv": "...", "descripcion": "..."}]
}
```

El archivo contiene datos reales del contrato: vive en OneDrive y **no se sube a Git** (R9).

---

## Referencias

- `docs/presupuesto/FASE0_ESTRUCTURA_METAMORFICA.md`: diseño anterior de servicios (reutilizar conceptos)
- `docs/PLAN_BASE_SERVICIOS_FASE1A.md`: plan de la Fase 1A (parte de su diseño cambió; ver su nota inicial)
- `CHANGELOG.md`: entrada "Base de datos de servicios y eventos por pago"
