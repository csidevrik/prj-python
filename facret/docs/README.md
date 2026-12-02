# Documentación de FACRET

Índice de todos los documentos. Las reglas del proyecto y el índice de decisiones están en [`../claudio.md`](../claudio.md).

## Para empezar
| Documento | Para qué |
|---|---|
| [SETUP.md](SETUP.md) | Instalar y ejecutar la app |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Cómo está construida: capas, router, flujos |
| [ROADMAP.md](ROADMAP.md) | Lo pendiente y lo planeado |

## Por tema
| Carpeta | Contenido |
|---|---|
| [desarrollo/](desarrollo/) | [logging.md](desarrollo/logging.md) (registro de eventos), [helpers.md](desarrollo/helpers.md) (componentes visuales reutilizables), [FLET_BASE_PROMPT.md](desarrollo/FLET_BASE_PROMPT.md) (plantilla general para proyectos Flet), [ventana_propia_y_zonas.md](desarrollo/ventana_propia_y_zonas.md) (barra de título propia y FancyZones; notas para Linux) |
| [facturas/](facturas/) | [clasificador_facturas.md](facturas/clasificador_facturas.md): instalación y problemas del clasificador de correos |
| [etapa/](etapa/) | [cargar_facturas.md](etapa/cargar_facturas.md): procedimiento mensual de la carga en Pago Empresas. [PROMPT_carga_facturas.md](etapa/PROMPT_carga_facturas.md): requerimiento original |
| [contratos/](contratos/) | [DESIGN.md](contratos/DESIGN.md) (diseño del módulo de contratos), [CONTRATOS_ETAPA_MONGO.md](contratos/CONTRATOS_ETAPA_MONGO.md) (contratos e incidentes en MongoDB), [mqtt-monitoring.md](contratos/mqtt-monitoring.md) (monitoreo futuro) |
| [presupuesto/](presupuesto/) | [FASE0](presupuesto/FASE0_ESTRUCTURA_METAMORFICA.md), [FASE1](presupuesto/FASE1_PRESUPUESTO_DEFINITION.md), [plan de cálculo](presupuesto/PLAN_CALCULO_PRESUPUESTO.md) y [preguntas](presupuesto/PREGUNTAS_FASE1_PRESUPUESTO.md) |
| [decisiones/](decisiones/) | Decisiones fechadas (`AAAA-MM-DD_tema.md`). Índice en [`claudio.md`](../claudio.md) |

## Fuera de Git
- `reportes/`: informes de pago en Word y sus CSV (`facturas.csv`, `INVENTARIO_DATOS_ENLACES.csv`, `diagnostico_merge.csv`).
- `data/informes/`: informes y registro del clasificador.
- `logs/`: `facret.log`.
