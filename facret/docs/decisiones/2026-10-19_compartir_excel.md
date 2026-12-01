# Decisión: cómo compartir el Excel de presupuestos con Claude

- **Fecha:** 2026-10-19
- **Estado:** vigente (paso previo al presupuesto versionado)
- **Origen:** sección de `claudio.md` (movida el 2026-12-01 sin cambios de fondo)
- **Relacionado:** [2026-10-25_presupuesto_versionado.md](2026-10-25_presupuesto_versionado.md)

## Problema
El usuario tiene un Excel ("tabla de verdad") con presupuestos y fórmulas, ubicaciones, servicios, períodos de contrato y el presupuesto prorrateado de 2026. Claude Code no lee `.xlsx` directamente, así que hace falta extraer la estructura.

## Opciones

**Opción A (recomendada): usar claude.ai/chat**
1. Abrir [claude.ai/chat](https://claude.ai/chat).
2. Pegar este prompt y subir el Excel:
   ```
   Tengo un archivo Excel con datos de presupuestos que necesito compartir
   con un agente de desarrollo.

   El archivo contiene:
   - Ubicaciones con códigos de instalación
   - Servicios con rangos de fechas y valores mensuales
   - Períodos de contrato (ETAPA-RE1, ETAPA-RE2)
   - Cálculos de presupuestos prorrateados para 2026

   Extrae la estructura en CSV o JSON preservando:
   - Todas las columnas
   - Las fórmulas o lógica de cálculo (en comentarios si es necesario)
   - Valores numéricos correctos
   ```
3. Copiar la salida (CSV o JSON) y compartirla en la sesión de Claude Code.

**Opción B:** guardar cada hoja como `.csv` desde Excel y compartir los archivos.

**Opción C:** copiar la tabla (Ctrl+C), pegarla en el chat y describir las columnas.

## Siguiente paso
Con la estructura extraída: diseñar los JSON schemas (`ubicaciones.json`, `servicios.json`, `periodos.json`), implementar el cálculo del presupuesto e integrarlo en FACRET.
