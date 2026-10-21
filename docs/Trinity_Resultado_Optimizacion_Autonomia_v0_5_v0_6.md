# Trinity v0.5–v0.6: optimización y autonomía regional

Estado de aceptación del protocolo: **aceptado**. La aceptación no exige ventaja de rendimiento.

3264 intentos, 3060 mediciones exitosas; 0 fallos. Replay de 102 configuraciones contra 3264 resultados; 22879 hashes de artefactos verificados.

## Equivalencia y coste de v0.5

Medianas de los cocientes por repetición v0.5/v0.4 para estructura fija. Memoria: cociente entre máximos del proceso observados en cada grupo.

| Malla | Tiempo relativo | Memoria relativa | Muestras |
| --- | ---: | ---: | ---: |
| 7³ | 1.006 | 1.004 | 30 |
| 15³ | 0.968 | 1.006 | 30 |
| 31³ | 0.731 | 1.012 | 30 |
| 63³ | 0.588 | 1.049 | 30 |

Las políticas fija, completa y selectiva cumplen el objetivo de tiempo y memoria en 31³ y 63³. El resumen conserva los cocientes de cada comparación.

La solución, el contenido lógico de los mensajes, el trabajo y el ledger de v0.5 se contrastan con el motor v0.4 conservado. Las optimizaciones son optativas: no sustituyen automáticamente el motor anterior.

## Autonomía y control numéricamente equivalente

La hija regional suma correcciones, las devuelve a sus progenitoras y cada mundo responde ante su envolvente inmediata. FGMRES conserva los vectores particionados. Las semillas interiores ejecutan trabajo local real y tienen geometría, genealogía y Tiers verificados.

| Malla uniforme | Método | Política | Trinity/control: tiempo |
| --- | --- | --- | ---: |
| n7-uniform | direct | fixed | 2.477 |
| n7-uniform | multilevel | fixed | 2.135 |
| n7-uniform | multilevel | full | 2.180 |
| n7-uniform | multilevel | selective | 2.117 |
| n15-uniform | direct | fixed | 1.628 |
| n15-uniform | multilevel | fixed | 2.215 |
| n15-uniform | multilevel | full | 2.121 |
| n15-uniform | multilevel | selective | 2.203 |
| n31-uniform | multilevel | fixed | 1.601 |
| n31-uniform | multilevel | full | 1.490 |
| n31-uniform | multilevel | selective | 1.594 |
| n63-uniform | multilevel | fixed | 1.196 |
| n63-uniform | multilevel | full | 1.181 |
| n63-uniform | multilevel | selective | 1.204 |

Ventaja arquitectónica según el umbral predeclarado: **no demostrada**.

El control plano ejecuta exactamente el mismo trabajo numérico y omite el transporte. Esta ablación identifica su coste; por sí sola no demuestra la inexistencia de otra clase de problemas favorable a la recursión. La comunicación del control sin transporte es cero por definición; su razón de bytes se deja indefinida, sin atribuirle una red física.

## Precisión, activación y límites

Error relativo máximo: 3.252e-10; residuo externo máximo: 4.940e-11; máximo de RSS observado: 355.430 MiB.

La tolerancia global es 1e-10 y la del error 1e-8. El contrato local multinivel usa residuo relativo <=0.5; el directo <=1e-11. La selección depende de tres ventanas regionales de estancamiento. Las activaciones y comparaciones fija/completa/selectiva están en el resumen JSON; no se toma el número de actores como beneficio.

No se infiere complejidad asintótica con cuatro mallas ni equivalencia con ejecución distribuida. Los cambios de método numérico se separan de las optimizaciones de v0.5. No se acreditan propiedades cuánticas.

## Reproducción y evidencia

- [Contrato congelado](../experiments/trinity_optimization_v0_5_v0_6.md)
- [Manifiesto original](../results/trinity_optimization_run01/manifest.json)
- [Aceptación derivada](../artifacts/trinity_optimization_run01_validation.json)
- [Resumen completo](../artifacts/trinity_optimization_run01_summary.json)
- [Tabla CSV](../artifacts/trinity_optimization_run01_summary.csv)
- [Fuentes conservadas](../results/trinity_optimization_run01/sources.zip)

## Cierre revisado

La optimización fija reduce el tiempo total un 26.9% en 31³ y un 41.2% en 63³ frente a v0.4. Los máximos de memoria crecen un 1.2% y un 4.9%, dentro del 5% permitido. En 7³ no se observa una mejora de tiempo y en 15³ la reducción es pequeña; la ventaja queda delimitada a las cargas mayores medidas.

La autonomía regional queda implementada y validada numéricamente, con cooperación efectiva de las hijas y crecimiento interior admisible. En estos controles continúa siendo más costosa. Se conserva como vía experimental, sin presentarla como sustitución más rápida del motor anterior.

### Activación y estancamiento

La corrida reproduce el estancamiento clásico de n31-high: B-T-selective activa su operador grueso en la iteración 70. Es capacidad numérica global, distinta del crecimiento de actores de v0.6. En los nueve casos regionales nuevos no se alcanzó el disparador de crecimiento selectivo. No se ha demostrado su utilidad ante estancamiento regional nativo. La política tiene pruebas de disparo/denegación y la variante completa ejecuta semillas reales hasta Tier 3; no se confunden esas comprobaciones con una ventaja medida.

| Malla uniforme | Completa/fija: tiempo emparejado | Completa/fija: trabajo |
| --- | ---: | ---: |
| 7³ | 1.815 | 1.358 |
| 15³ | 1.401 | 1.197 |
| 31³ | 1.325 | 1.219 |
| 63³ | 1.406 | 1.410 |

La capacidad completa añade trabajo y tiempo en estos casos. La selectiva conserva la estructura fija al no observar estancamiento. Este resultado desfavorable cierra el experimento sin cerrar la pregunta general sobre otras clases de problemas.

### Costes y alcance de la medición

Cada configuración tiene 30 mediciones, un calentamiento y un perfil en procesos nuevos; un hilo numérico y límites externos de 512 MiB/300 s. Los tiempos completos incluyen preparación y garantías. La dispersión p05/p95 y los detalles por caso están en los artefactos.

En v0.6, other incluye gestión y parte del álgebra vectorial de Krylov sin instrumentación individual. Sus fases numeric son kernels instrumentados, no una separación exhaustiva de todo el cálculo. Las conclusiones de rendimiento usan el tiempo total, sin descontar ese coste ni sumar medianas de fases.

### Verificación y conservación

Regresión final: 350 pruebas aprobadas; Ruff, formato y git diff --check aprobados. Se verificaron además 24 máscaras de semillas contra geometría entera exacta en las cuatro mallas, junto con contención, Tiers, genealogía y conservación de los módulos previos.

Se conservan los pilotos: el primero tuvo 14 fallos de memoria/error; el segundo pasó 102 configuraciones tras corregirlos; el tercero pasó 42 ejecuciones y 21 parejas de equivalencia tras ajustar los buffers. Los casos desplazados ya se usaron durante el piloto: no constituyen una validación estadística independiente de una clase general.

El manifiesto bruto mantiene accepted=false, su estado previo a auditoría. La aceptación posterior es un artefacto derivado ligado a su hash. No se reescribieron las fuentes ni los resultados de la corrida. Esta revisión de presentación se publica separadamente de las 69 fuentes congeladas, conservadas en sources.zip.

- [Regresión final](../artifacts/trinity_optimization_final_checks.json)
- [Geometría numérica exacta](../artifacts/trinity_optimization_geometry_validation.json)
- [Activación y comparación de políticas](../artifacts/trinity_optimization_run01_independent_analysis.json)
- [Integridad de los pilotos conservados](../artifacts/trinity_optimization_pilot_integrity.json)
- [Evidencia completa, ZIP](../artifacts/trinity_optimization_run01_evidence.zip)
- [Hash y CRC de la evidencia](../artifacts/trinity_optimization_run01_evidence.json)
- [Paquete de fuentes y revisión](../artifacts/trinity_optimization_run01_review_sources.zip)
- [Manifiesto de entrega](../artifacts/trinity_optimization_run01_delivery.json)


### Desglose comparable de v0.4 y v0.5

Medianas por fase en milisegundos, estructura fija. La última columna se agrupa por muestra antes de calcular la mediana.

| Malla | Motor | Numérico | Coordinación | Certificación | Trazas | Preparación + cierre + other |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 31³ | B-T-fixed | 98.466 | 51.453 | 151.909 | 45.814 | 38.261 |
| 31³ | O-T-fixed | 69.448 | 25.946 | 114.892 | 35.523 | 32.985 |
| 63³ | B-T-fixed | 3610.658 | 599.354 | 4898.055 | 1134.798 | 795.610 |
| 63³ | O-T-fixed | 2439.034 | 572.281 | 2151.483 | 686.599 | 659.884 |
