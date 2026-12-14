# Base de datos de servicios y eventos por pago

**Fecha:** 2026-12-14  
**Estado:** Vigente, implementación iniciada  
**Autor:** Carlos Sigua + Claude  

---

## Problema

Hoy los servicios existen solo en los PDFs de los informes de pago:
- **P01 (Sep):** 64 servicios (42 base + 22 paradas nuevas)
- **P02 (Oct):** +45 servicios G4 (radares) + 10 paradas nuevas solicitadas (7 instaladas, 3 pendientes por obra civil)
- **P03 (Nov):** 96 servicios según ZIP de ETAPA

Sin una BD centralizada:
- No se sabe qué servicios estaban activos en cada mes
- El historial de problemas (obra civil, instalaciones, duplicados) está disperso
- Cuando cambie administrador, otro tendrá que re-leer todos los PDFs para entender qué pasó

---

## Solución

Una **base de datos de servicios + tabla de eventos** que viva en OneDrive:
- **Central:** todos los servicios del contrato, con tipo, grupo, bandw, fechas
- **Histórica:** qué pasó en cada pago (instalaciones nuevas, problemas, notas)
- **Heredable:** cuando cambies de admin, está todo documentado

### Estructura

#### **Tabla: SERVICIOS** (servicios.db o servicios.json)
```
cod_serv  | tipo      | grupo | bandw    | ubicacion           | f_inicio   | f_fin      | estado
----------|-----------|-------|----------|---------------------|------------|------------|---------
I0247963  | INTERNET  | G1    | 25 MBPS  | CAPULISPAMBA        | 2026-09-07 | 2029-09-06 | activo
I0248620  | INTERNET  | G4    | 15 MBPS  | TIO PULLO           | 2026-10-02 | 2029-09-06 | activo
HOU00013  | HOUSING   | G4    | 0        | DATA CENTER ETAPA   | 2026-10-02 | 2029-09-06 | activo
I0277079  | INTERNET  | G5    | 70 MBPS  | PARADA UDA          | 2026-10-15 | 2029-09-06 | activo
RDD02300  | DATOS     | G4    | 50 MBPS  | CIRCUNVALACION SUR  | 2026-10-02 | 2029-09-06 | activo
```

#### **Tabla: EVENTOS_PAGO**
Qué pasó en cada período con cada servicio o grupo:
```
pago | cod_serv  | evento                  | fecha      | notas
-----|-----------|-------------------------|------------|----------------------------------------------------
P01  | (grupo G5)| INSTALACION_PARADAS_X22 | 2026-09-07 | 22 paradas nuevas instaladas en septiembre
P02  | (grupo G4)| INSTALACION_RADARES_X45 | 2026-10-02 | G4 completo: radares + datos, comenzó 02-oct
P02  | (grupo G5)| INSTALACION_PARADAS_X10 | 2026-10-13 | Se solicitaron 10 paradas, solo 7 instaladas
P02  | (grupo G5)| OBRA_CIVIL_PENDIENTE    | 2026-10-14 | 3 paradas sin fibra por Subgerencia Administrativa
P02  | (grupo G5)| FACTURACION_DUPLICADA   | 2026-10-20 | Algunas paradas facturadas 2x (montos diferentes)
P03  | (general) | FACTURACION_NORMAL      | 2026-11-01 | 96 servicios, sin incidentes
```

---

## Tres fases de llenado

### **Fase 1: Manual, esta semana (Opción A - recomendado)**
- Lees P01 y P02 de los PDFs
- Copias-pegas en un **formulario en la app**
- La app guarda en `servicios.db` (OneDrive)
- **Tiempo:** ~10 minutos
- **Ventaja:** Garantizado sin errores, aprendes la estructura

### **Fase 2: Extracción automática del PDF (Opción B - enero+)**
- Cargas el PDF del informe en la app
- App extrae la **Tabla 5** automáticamente
- Tú revisas y confirmas
- **Tiempo:** ~1 minuto
- **Requisito:** implementar PDF parser en generar_informe_pago.py

### **Fase 3: Mantenimiento mensual**
- Cada mes, después de cerrar un pago:
  - Carga el informe PDF o escribe los nuevos servicios
  - App extrae y guarda
  - Escribes la nota de "qué pasó" en EVENTOS_PAGO
  - **Tiempo:** 2-3 minutos

---

## Cómo se conecta con "Pagos del Contrato"

Cuando visualices un pago en la app:

```
PAGO 03 (Noviembre 2026)
├─ Esperadas: [contar servicios en SERVICIOS 
│              donde F.I.S ≤ 2026-11-01 Y F.F.S ≥ 2026-11-30]
│              → Resultado: 96 servicios
├─ Recibidas: [contar XMLs en P03_...FAC/]
│              → Resultado: 96 facturas
├─ Eventos:   [leer EVENTOS_PAGO donde pago = 'P03']
│              → "FACTURACION_NORMAL, 96 servicios, sin incidentes"
└─ Gráfico: 96/96 = 100% ✅
   Nota: "Todo normal, fecha fin servicio 2029-09-06"
```

---

## Almacenamiento

**Ubicación:** Raíz del contrato en OneDrive  
**Archivo:** `servicios.json` o `servicios.db`  
**Formato recomendado:** JSON (más legible, viaja fácil entre PCs)

```
{
  "servicios": [
    {"cod_serv": "I0247963", "tipo": "INTERNET", "grupo": "G1", ...},
    ...
  ],
  "eventos": [
    {"pago": "P01", "cod_serv": "...", "evento": "...", ...},
    ...
  ]
}
```

---

## Próximos pasos

1. **Hoy:** Diseñar el formulario de carga en la app
2. **Mañana:** Llenar con P01 y P02 (Fase 1)
3. **Diciembre:** Agregar P03 y la nota de qué pasó
4. **Enero:** Implementar extractor PDF (Fase 2)
5. **Mes a mes:** Mantener actualizado

---

## Referencias

- [[gestion_pagos]] — Cómo los pagos se conectan con esta BD
- `docs/presupuesto/FASE0_ESTRUCTURA_METAMORFICA.md` — Diseño anterior de servicios (reutilizar conceptos)
