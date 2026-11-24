# Paper IV — Integración, interacción y costes de Trinity

Ficha de planificación. Contribuciones U01–U05; evidencia [E14–E20, TU07 y E21](09_Indice_De_Evidencias.md).

## A. Identidad científica

**Título provisional:** *When Component Benefits Do Not Add Up: Contract Checks and Mechanism Interactions in Trinity*.

**Área:** arquitectura experimental de sistemas, composición de contratos y metodología de evaluación.

**Pregunta:** ¿la combinación de mecanismos correctos preserva sus contratos, interviene realmente en las decisiones y produce efectos adicionales o interferencias medibles respecto de configuraciones parciales?

**Problema formal:** componer observación pública, propuesta, admisión autorizada, cómputo puro, validación y efecto, preservando versiones/recursos/permisos. Definir un resultado científico de cada dominio y contabilizar calidad, costes y actividad. No existe una función objetivo común que permita sumar regret QCD, segundos Poisson y utilidad T07.

**Hipótesis:** composición funcional no implica mejoras aditivas ni superioridad de la configuración completa. Esa hipótesis se examina con controles parciales, equivalentes y trazas de intervención.

**Contribución central candidata independiente:** caracterizar las interacciones y degeneraciones del conjunto, especialmente la interacción CRC×QCD y el coste de activar geometría/crecimiento, preservando la distinción entre ejecución válida y objetivo resuelto.

**Contribuciones secundarias:** (1) matriz explícita de capacidades y rechazo de combinaciones no soportadas; (2) paridad de topología compilada con información equivalente; (3) actividad observada frente a mecanismos habilitados; (4) semántica de ausencia/censura y costes de integración; (5) evidencia de que el brazo completo no maximiza la utilidad observada.

**Exclusiones:** síntesis de los otros tres artículos como supuesta contribución nueva, teorema global de composición, hardware/red distribuida, óptimo dinámico global T07, garantía de seguridad absoluta y escalabilidad general.

## B. Formalización y autoridad

| Objeto / propiedad | Evidencia | Estado |
|---|---|---|
| WorkPolicy/WorkProvider/ResponsibilityProvider y adaptador | [Plataforma](../../docs/Trinity_Plataforma_Unificada_v0_1.md), «Arquitectura» y «Capacidades» | Interfaces definidas/implementadas; no toda combinación está disponible en todo dominio. |
| Propuesta ≠ admisión ≠ publicación | [Implementación TU](../../docs/Trinity_TU_Implementacion_v0_1.md), módulos/domain/execution; protocolo §§0–1 | Contrato explícito y verificación funcional. No demostración de corrección composicional para todos los eventos. |
| Snapshot de topología | Plataforma, «Geometría y topología» | Conserva IDs, mundos, Tier, genealogía, rutas y atributos. Compilación tiene coste y conjunto de consultas declarado. |
| Estado científico/operativo | [Protocolo TU](../../experiments/tu/protocol.md), §§10–11; manifiestos | COMPLETED_VALID no implica `success=True`. UNSUPPORTED y no ejecutado no son fallo científico ni coste cero. |
| Contraste de interacción | [analysis.py](../../src/trinity/platform/tu/analysis.py), líneas 253–285 | $I_i=U_{i,C4}-U_{i,C3}-U_{i,C2}+U_{i,C1}$, SID fijo. Definición completa, exploratoria (`primary=false`). |
| Garantía de composición global | No se encontró prueba general en las fuentes examinadas | **Hipótesis/objetivo pendiente**. Tests y oráculos acreditan los casos ejecutados. Un artículo empírico no debe titularse como prueba formal del sistema. |

## C. Evidencia conjunta

| Pregunta → campaña | Controles y muestra | Resultado | Lectura permitida |
|---|---|---|---|
| ¿Se integran módulos y representaciones? → plataforma factorial v0.1 | 16 variantes SID×CRC×QCD×representación, dos mundos F3/compact/16; 32 medidas +32 warmups | 64/64 válidos, 32/32 replays y 16/16 pares esferas/topología con mismo hash lógico; 720 reutilizaciones | Conformidad y actividad de integración. n=2, parámetros de conformidad, techo 100%; no ventaja ni inferencia factorial general. |
| ¿Integración histórica mejora éxito? → P6 run05 | Cinco brazos, 4320 jobs piloto +360 estrés; 18720 filas anidadas | 100% en solucionables, puerta G2 `pilot_ceiling_or_floor`; no confirmación | Cambio de propuestas sin mejora de éxito. T-noG/T-noH degenerados frente a T-FULL en 936 pares; no sinergia factorial demostrada. |
| ¿Qué cubre TU? → once principales | 30 instancias ×3 medidas/control; 7080 intentos con 1770 warmups | 5310 medidas válidas; auditoría y replay declarado conformes | Once condiciones, no 7080 unidades independientes ni 143 condiciones ejecutadas. |
| ¿La integración completa mejora utilidad? → T07-S low | Ocho brazos admitidos, 50 tareas base +12 llegadas, horizonte 200, cuatro procesadores y ocho recursos | C2 134.3, B0 118.75, C6 124.83 de utilidad media | C2 mayor media; C6 no la supera. Ningún brazo resuelve objetivo global en 30 escenarios. Utilidad parcial, no calidad condicionada a éxito completo. |
| ¿Hay interacción CRC×QCD? → cuatro celdas C1–C4 | Mismas 30 instancias; medias de tres repeticiones | $I=-20.87507$, IC 95% [−31.11727,−11.25490]; 22/30 diferencias de interacción negativas | Interacción negativa en esa implementación/condición. Exploratoria, no ajustada como contraste primario ni generalizable a otras políticas. |
| ¿Cuál es el coste de la configuración completa? → T07 | C6 vs C2 | Política C6 98.363 ms vs C2 14.305 ms | Activar componentes cuesta; comparar misma fase. No equivale a coste total exclusivo de la plataforma. |
| ¿Están activos los mecanismos? → trazas T07 | Primera repetición/instancia, n=30 | QCD interviene en C3/C4/C6; geometría y crecimiento en C5/C6; B1=C1 en 30/30 resultados científicos, C4=C6 en 22/30 | Actividad no garantiza efecto útil. Geometría y crecimiento cambian juntos: no efecto geométrico puro. |

Fuente central: [PDF y fuente](../../output/pdf/Trinity_TU_Resultados_20261114_v007/report.qmd), §§9–11; contraste de interacción en [análisis nativo T07](../../results/tu_main_program_20261113_v001/campaigns/TU-T07-50-low-6459ffb6ec/main/analysis/v001/analysis.json). La auditoría recompuso la media de interacción a partir de las 30 celdas emparejadas; no recalculó experimentos ni convirtió eventos en muestras independientes.

### Significado de los controles y de la interacción

Según el protocolo, C1=SID, C2=SID+CRC, C3=SID+QCD, C4=SID+CRC+QCD; C5 añade geometría/recursividad a C2 y C6 a C4. La configuración ejecutada y sus capacidades prevalecen sobre ese diseño conceptual. B2 solo enumera admisiones instantáneas pequeñas, no es un óptimo dinámico global y no está admitido en T07-S.

La inspección de [Controller.propose](../../src/trinity/platform/tu/policies.py), líneas 103–151, añade una reserva sustantiva: CRC ordena primero y QCD vuelve a ordenar por score, conservando el índice anterior como desempate. **La composición es secuencial; no suma dos señales independientes.** El efecto de CRC puede quedar restringido a empates bajo el segundo ranking. El código coincide byte a byte con el snapshot T07 examinado. La interacción medida describe esa regla concreta; no prueba que «CRC y QCD sean incompatibles» en general. Contar empates y cambios de orden en trazas ya guardadas es el siguiente análisis útil.

### Incertidumbre y contrastes principales

| Comparación | Diferencia de utilidad | IC 95% pareado | Holm conservado | Conclusión |
|---|---:|---|---:|---|
| C2 − B0 | +15.54336 | [9.44517,22.03352] | 0.0127987 | Favorable en este corte exploratorio. |
| C5 − B0 | +11.48312 | [6.79881,16.50134] | 0.0127987 | Favorable en este corte; no aísla geometría. |
| C6 − B0 | +6.07998 | [0.37150,12.38435] | 1.0 | Media mayor, sin sostener significación ajustada. |
| C4 − B0 | +6.44825 | [0.65308,12.91414] | 1.0 | No proclamar mejora confirmada a partir del IC descriptivo. |

Fuente: [contrastes del programa](../../output/pdf/Trinity_TU_Resultados_20261114_v007/data/program-comparisons.json). El IC bootstrap, el test de cambios de signo y Holm son procedimientos diferentes; que un IC excluya cero no obliga a que el p ajustado sea menor que 0.05. No reducir la familia de multiplicidad retrospectivamente a las once condiciones editadas.

## D. Costes, versiones y límites de composición

La suma de runners de las once principales es **10.6112928446 h**; los `elapsed_s` internos de manifiesto suman **10.5726700952 h**. La auditoría verificó ambos: tienen fronteras temporales distintas. No es una discrepancia de resultados ni deben sumarse. El piloto complementario de P01/1000 tiene 100 intentos válidos y 2.573 h en manifiesto; se conserva aparte, sin habilitar una principal ni una curva de escalado.

No hay una comparación sistemática de ejecución externa nativa y el mismo adaptador dentro de la plataforma. Por ello no se puede atribuir todo el exceso de tiempo a la capa de integración. CPU y RSS son muestreados, no máximos continuos garantizados; el monitor ambiental P6 tuvo cobertura parcial.

El cierre `CLOSED_BY_SCOPE` fue decidido después de observar resultados/disponibilidad. Conserva 11 principales, un piloto complementario y 131 condiciones sin ejecución en este programa. No es una regla confirmatoria de parada. Los documentos de implementación que dicen «no se ejecutaron principales» describen su entrega anterior, no contradicen las campañas posteriores.

## E. Estado del arte, independencia y dictamen

Antecedentes: contratos composicionales B16 y metodología de evaluación B17; ver [07](07_Estado_Del_Arte_Pendiente.md). APIs, adapters y factoriales son conocidos. La novedad candidata de IV es el conocimiento empírico específico sobre degeneración, actividad y efectos no aditivos de esta composición, acompañado de límites reproducibles. No se confirma prioridad bibliográfica de una nueva teoría de integración.

**Dictamen: Redacción viable con reservas**, si IV adopta esta pregunta propia. Una versión cuyo aporte fuese solo «unimos geometría, SID y QCD» requeriría reestructuración por redundancia.

**Fortalezas:** controles parciales, validador externo, trazas de actividad, diferencias negativas preservadas, interacción estimable con cuatro celdas. **Debilidades:** una condición integral, cero objetivos globales completados, B2 no disponible, C5/C6 confunden geometría y crecimiento, ranking secuencial, corte exploratorio y falta de prueba composicional general.

**Objeciones:** «C6 no gana», «el objetivo no se resolvió», «la interacción se explica por sobrescritura del ranking», «es una suma de benchmarks ya publicados». Se responden delimitando utilidad parcial, investigando trazas existentes y reservando a IV solo resultados conjuntos. La ausencia de superioridad puede ser parte del conocimiento; no sustituye la necesidad de una pregunta original.

**Cuerpo:** separación de autoridades, controles reales, matriz de intervención, degeneración, interacción negativa, utilidad parcial y coste. **Suplemento:** conformidad de adaptadores, perfiles P01–P06 como enlaces/resultados de contexto, snapshots, cobertura completa, piloto complementario y parada. No republicar todas las tablas de I–III.

**Acciones antes de redactar:** caracterizar empates/reordenamiento con trazas; verificar cuatro celdas con mismo modelo/fuentes; expresar supuestos de compatibilidad por interfaz; distinguir medidas de coste de integración de coste total; completar contraste bibliográfico de bancos similares. Solo una afirmación de generalización requiere nuevas condiciones; no deben lanzarse para sustituir un resultado incómodo.
