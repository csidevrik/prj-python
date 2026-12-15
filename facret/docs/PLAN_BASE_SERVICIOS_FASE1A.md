# Plan: Base de Servicios, Fase 1A (esta semana)

**Objetivo:** Crear `servicios.json` en OneDrive con todos los servicios de P01 y P02 + eventos.  
**Tiempo estimado:** 10 minutos de entrada de datos + 2 horas de código  
**Estado:** En progreso (rama `facreto-servicios`)

> **Nota del 2026-12-15: el diseño cambió respecto a este plan.** El estado vigente está en
> [decisiones/2026-12-14_base_servicios.md](decisiones/2026-12-14_base_servicios.md). Lo que ya no coincide:
> - **Ruta:** `servicios.json` va en `...\EMOVEP-COMP-2026-006-CP\EJECUCION\DATA\`, no en la raíz del contrato.
> - **No hay página nueva** `services_manager_page.py` ni opción de menú: los formularios (Housing, Internet, Datos, uno por tipo) se abren como ventanas flotantes desde **Contratos ETAPA → Administrador de Servicios**.
> - **Contratos ETAPA sigue mostrando el contrato anterior de 23 enlaces** (`contracts/*.json`); lo que se guarda en `servicios.json` no aparece en esa tabla todavía.
> - Los **grupos** son una tabla aparte dentro de `servicios.json`, y **Internet tiene una sola ubicación** (solo Datos tiene extremo A y B).
> - Las fechas se llaman `fecha_inicio` y `fecha_fin`.

---

## Paso 1: Crear el archivo `servicios.json` en OneDrive

**Ubicación:** carpeta `EJECUCION\DATA` del contrato.  
**Ruta:** `C:\Users\csigua\OneDrive\2A-JOB02-EMOVEP\2026\CONTRATOS\CONTRACTUAL\EMOVEP-COMP-2026-006-CP\EJECUCION\DATA\servicios.json`

**Estructura inicial (vacío):**
```json
{
  "metadata": {
    "contrato": "RE-CEP-EMOVEP-2026-03",
    "fecha_creacion": "2026-12-14",
    "duracion_meses": 36,
    "servicio_inicio": "2026-09-07",
    "servicio_fin": "2029-09-06"
  },
  "servicios": [],
  "eventos": []
}
```

---

## Paso 2: Formulario en la app para agregar servicios

**Nueva página/diálogo:** "Administrador de Servicios"  
**Ubicación en la app:** Menú lateral → Configuración → Administrador de Servicios (o un botón en "Pagos del Contrato")

**Campos del formulario:**
```
[ Código de servicio    ] (ej: I0247963)
[ Tipo                  ] (dropdown: INTERNET, DATOS, HOUSING)
[ Grupo                 ] (dropdown: G1, G2, G3, G4, G5)
[ Ancho de banda        ] (ej: 25 MBPS)
[ Ubicación             ] (ej: CAPULISPAMBA)
[ Fecha inicio          ] (date picker: 2026-09-07)
[ Fecha fin             ] (date picker: 2029-09-06)
[ Estado                ] (dropdown: activo, inactivo, suspendido)

[Guardar]  [Cancelar]
```

**Funcionalidad:**
- Guardar uno a uno → se agrega a `servicios.json`
- Validación: cod_serv no duplicado, fechas lógicas
- Después de guardar, el formulario se limpia para el siguiente
- Botón "Ver lista" para revisar lo que llevas añadido

---

## Paso 3: Llenar con P01 y P02 (10 minutos)

### **De P01 (Tabla 5, página 3 de PAGO01):**

Copia estos 64 servicios en el formulario. **Rápido:** todos tienen la misma fecha inicio (2026-09-07) y fin (2029-09-06).

**Grupo G1 (9 servicios):**
```
I0247963 | INTERNET | G1 | 25 MBPS | CAPULISPAMBA
I0247964 | INTERNET | G1 | 25 MBPS | MAYANCELA
I0247965 | INTERNET | G1 | 25 MBPS | TTERRESTRE
I0247968 | INTERNET | G1 | 25 MBPS | PARQUE LA MADRE
I0247956 | INTERNET | G1 | 25 MBPS | SAN JOAQUIN
I0247958 | INTERNET | G1 | 25 MBPS | CDIT
I0247970 | INTERNET | G1 | 25 MBPS | U.FLAGRANCIA
I0276544 | INTERNET | G1 | 25 MBPS | EDEC
I0257124 | INTERNET | G1 | 25 MBPS | 03 PUENTES
```

**Grupo G2 (9 servicios):** Similar, 15 MBPS + 1 DATOS + 1 DATOS

**Grupo G3 (4 servicios):**
```
I0205929 | INTERNET | G3 | 420 MBPS | EMOV EDIFICIO PRINCIPAL
I0242176 | INTERNET | G3 | 25 MBPS | EMOV EP - DATA CENTER ETAPA
I0248142 | INTERNET | G3 | 15 MBPS | ENLACE PARA CONTINGENCIA
RDD02235 | DATOS | G3 | 40 MBPS | PSEUDOWIRE CONTINGENCIA
```

**Grupo G5 (22 paradas):** De I0273682 a I0276525, todas 70 MBPS INTERNET.

---

### **De P02 (Tabla 5, páginas 3-4 de PAGO02):**

**Nuevos en octubre (no estaban en P01):**

**Grupo G4 (45 servicios nuevos desde 2026-10-02):**
```
HOU00013 | HOUSING | G4 | 0 | TIO PULLO Y DEL CEBOLLAR, DATA CENTER ETAPA EP
I0248620 | INTERNET | G4 | 15 MBPS | TIO PULLO Y DEL CEBOLLAR, DATA CENTER ETAPA EP
RDD02300 | DATOS | G4 | 50 MBPS | CIRCUNVALACION SUR - Y CAMINO A TURI
RDD02301 | DATOS | G4 | 2 MBPS | AUTOPISTA CUENCA-AZOGUEZ- Y UCUBAMBA
... (hasta RDD02344)
```

**Nuevas paradas G5 (10 solicitadas en octubre, 7 instaladas):**
```
I0277068 | INTERNET | G5 | 70 MBPS | Parada U. Cuenca | 2026-10-13
I0277070 | INTERNET | G5 | 70 MBPS | Parada La Salle | 2026-10-13
I0277074 | INTERNET | G5 | 70 MBPS | Parada de UPS | 2026-10-14
I0277075 | INTERNET | G5 | 70 MBPS | Parada Parque UNE | 2026-10-02
I0277077 | INTERNET | G5 | 70 MBPS | Parada Parque UNE | 2026-10-02
I0277078 | INTERNET | G5 | 70 MBPS | Parada Parque Victor J. Cuesta | 2026-10-02
I0277079 | INTERNET | G5 | 70 MBPS | Parada UDA | 2026-10-15
```

**3 paradas pendientes (obra civil):** No las agrego aún (estado = "pendiente_instalacion")

---

## Paso 4: Agregar eventos en P01 y P02

**Nueva interfaz:** Un campo de texto largo (o modal) para agregar eventos:

```
[ Período          ] (dropdown: P01, P02, P03, ...)
[ Tipo de evento   ] (dropdown: INSTALACION, PROBLEMA, NOTA, DUPLICADO, etc.)
[ Fecha            ] (date picker)
[ Descripción      ] (texto largo)
[ Servicios afectados ] (opcional: lista de cod_serv)

[Guardar evento]
```

**Eventos para agregar:**

**P01:**
```
Evento: INSTALACION_BASE
Fecha: 2026-09-07
Desc: "Activación inicial del contrato. 42 servicios base (G1, G2, G3) + 22 paradas nuevas solicitadas en septiembre. Todos activos sin incidentes."
Servicios: (todos los de P01)
```

**P02:**
```
Evento: INSTALACION_G4
Fecha: 2026-10-02
Desc: "Grupo G4 completo: radares + datos. 45 servicios nuevos para control de tránsito. Inicio desde 2 de octubre."
Servicios: (todos los RDD02300-RDD02344, HOU00013, I0248620)

Evento: INSTALACION_PARADAS_X7
Fecha: 2026-10-13
Desc: "7 de 10 paradas solicitadas por MEMO SCS-2026-0351-M fueron instaladas (I0277068, I0277070, I0277074, I0277075, I0277077, I0277078, I0277079)."

Evento: OBRA_CIVIL_PENDIENTE
Fecha: 2026-10-14
Desc: "3 paradas sin instalación por pendencia de trabajo de acometida de fibra a cargo de Subgerencia Administrativa (I0277068 U. Cuenca quizás esté ya, revisar). Instalarlas una vez terminen los trabajos."

Evento: FACTURACION_COMPLETADA
Fecha: 2026-11-11
Desc: "P02 pagado con 113 facturas (incluidos ajustes y duplicados de paradas). Total $11,965.11."
```

---

## Paso 5: Implementación en la app

### **Archivos a crear/modificar:**

1. **`logic/services_manager.py`** (nuevo)
   - `load_servicios(archivo_json)` → lee de OneDrive
   - `save_servicios(servicios, eventos)` → escribe a OneDrive
   - `add_servicio(cod_serv, tipo, grupo, bandw, ubicacion, f_inicio, f_fin, estado)` → valida y agrega
   - `add_evento(pago, tipo_evento, fecha, descripcion, servicios_afectados)` → agrega evento
   - `get_servicios_por_pago(pago)` → devuelve servicios activos ese período

2. **`pages/services_manager_page.py`** (nueva página)
   - Formulario de servicios (como arriba)
   - Lista de servicios agregados (tabla)
   - Formulario de eventos
   - Botón "Guardar todo"

3. **`config/menu_config.py`**
   - Agregar opción de menú: "Administrador de Servicios" (icono: Codicons.database)

4. **`logic/facs_manager.py`** (modificar)
   - Cuando visualices un pago, llama a `services_manager.get_servicios_por_pago(pago)` para saber cuántos se esperaban

---

## Paso 6: Conexión con "Pagos del Contrato" (Fase 1B)

Una vez que `servicios.json` está lleno:

```python
# En la página de pagos
esperadas = len(services_manager.get_servicios_por_pago("P02"))  # 113
recibidas = len([f for f in listdir(carpeta_p02) if f.endswith(".xml")])  # 103 inicialmente
eventos = services_manager.get_eventos_pago("P02")
# → "P02 (Oct): 113 esperadas, 113 pagadas. Obra civil retrasó 3 paradas."
```

---

## Checklist

- [ ] Crear `servicios.json` en OneDrive (vacío)
- [ ] Crear `logic/services_manager.py` con funciones de lectura/escritura
- [ ] Crear `pages/services_manager_page.py` con formularios
- [ ] Agregar opción en menú lateral
- [ ] **Llenar P01:** 64 servicios + evento de activación
- [ ] **Llenar P02:** 45 de G4 + 7 paradas nuevas + 4 eventos
- [ ] Verificar que `servicios.json` está en OneDrive y bien formado
- [ ] Prueba: cargar desde otra PC (si es posible)
- [ ] Documentar en CHANGELOG que Fase 1A completada

---

## Notas

- Si copiar-pegar 100+ servicios a mano es tedioso, podemos hacer un script Python temporal que lea los PDFs y genere el JSON automático. Pero la lectura manual enseña la estructura.
- Los eventos son el valor real: documentar qué pasó (obra civil, problemas) para que el próximo admin sepa.
- Una vez lleno P01 y P02, la Fase 1B (crear carpetas automáticas) es 10 líneas de código.
