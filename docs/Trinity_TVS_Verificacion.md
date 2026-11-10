# TVS 1.0: registro de implementación

Fecha: 9 de noviembre de 2026. La entrega implementa el piloto técnico del plan.

## Implementación entregada

- Subpaquete `src/trinity/viz/` con contratos estrictos, CLI, estilo empaquetado,
  exportadores, adaptadores 3Q/R1 y manifiestos verificables.
- Fuentes científicas fijadas por SHA-256; comprobación de artefactos y archivos de
  fuentes originales. No se alteran los exportadores ni CLI científicos existentes.
- Monocromo, curvas analíticas y muestras calculadas, tabla nativa Quarto, geometría
  PyVista, corte exacto y diagrama Graphviz del flujo implementado.
- Proyecto Quarto separado con perfil base carta, plantilla autoral inicial,
  demo sintética separada y archivo completo de fuentes visuales.
- Comandos `doctor`, `build`, `validate` y `review`. La revisión humana debe
  identificar la edición por los hashes de HTML/PDF y no se inventa automáticamente.
- CI documental sintético y trabajo gráfico Windows; flujos definidos, todavía
  no ejecutados en GitHub desde esta sesión.

## Evidencia local

`output/tvs/atlas-validated/` contiene el atlas real 3Q/R1 en HTML y PDF, cuatro registros
de figura, CSV numérico, `sources.zip`, manifiesto y validación. La demo está en
`output/tvs/demo-validated/`. Ambos renders técnicos pasaron sin advertencias de Quarto.
El PDF del atlas tiene cuatro páginas carta; se revisaron las páginas renderizadas
para corregir recortes 3D, etiquetas y tamaño del diagrama. La demo tiene una página.

`validate` confirma integridad técnica. `accepted` permanece falso porque no existe
acta editorial humana; esto no representa fallo de compilación. La construcción
también detectó correctamente una modificación de código durante un intento de
desarrollo, que quedó registrado como fallido en un destino distinto.

Se recuperó Python 3.12.15 con uv y se sincronizaron las dependencias bloqueadas.
El doctor científico informa OK; Graphviz 16.1.1 está instalado y se invocó mediante
`TRINITY_DOT`, y Quarto 1.11.9 generó los documentos. El wheel incluye el estilo y
el catálogo; el estilo se cargó desde una extracción del wheel fuera de `src/`.

Los hashes de los artefactos originales de las dos corridas seleccionadas coinciden
antes y después de construir. Los resultados locales permanecen ignorados por Git.

## Verificación automatizada

Las 11 pruebas nuevas TVS pasaron: corrupción de datos/archivo, aceptación científica,
pin de manifiesto, geometría off-screen, corte exacto, aislamiento del estilo,
dimensiones de PNG, tablas, configuración inválida, rechazo de sobrescritura,
persistencia de fallos y acta editorial ligada a los hashes de la edición.

Ruff y formato pasan en `src/`, `tests/` y `publication/tvs/samples/`.
El chequeo global encuentra problemas preexistentes en
`experiments/compare_scipy_localized.py`; se conserva ese archivo sin cambios.
La regresión completa terminó con **448 pruebas aprobadas en 617,91 s** con
BLAS/OpenMP a un hilo. La primera ejecución se había interrumpido durante el caso
Poisson localizado. Tras el último ajuste de metadatos de exportación volvieron a pasar
las 11 pruebas TVS y los chequeos de estilo. La demo también se reconstruyó
correctamente desde su `sources.zip` en una carpeta aislada.

## Pendientes explícitos

1. Completar y revisar la composición autoral: se detectó Michelangelus, pero faltan
   Courier Prime y TeX Gyre Heros. El perfil autoral bloquea la construcción si no
   están las fuentes, y su plantilla no se certifica sin render y revisión específicos.
2. Registrar la revisión editorial humana del atlas mediante el comando `review`.
3. Localizar evidencia aceptada y auditar su esquema antes de habilitar rendimiento.
   Los candidatos locales del plan no se convierten en resultados aceptados.
4. Evaluar ampliaciones de fase cromática y campos escalares reales cuando exista
   evidencia pertinente. Esta entrega admite el campo sintético únicamente en demo.

No se atribuye conformidad con una revista, ventaja científica nueva ni validación
de hardware a esta integración documental.
