"""Scientific narrative: numerical statements are bound to frozen source tables."""
# ruff: noqa: E501


def compose(output, profiles, summary, figures, facts):
    def v(profile, control, metric):
        rows = summary[
            (summary.profile == profile) & (summary.control == control) & (summary.metric == metric)
        ]
        if len(rows) != 1:
            raise ValueError(f"ambiguous quantitative claim: {profile}/{control}/{metric}")
        return float(rows.iloc[0]["mean"])

    def n(value):
        return f"{value:.5g}"

    def fig(slug):
        row = next(r for r in figures if r["slug"] == slug)
        width = "140mm" if slug == "01-arquitectura" else "155mm"
        return f'![{row["caption"]} Fuente: [datos de la figura](data/{row["source"]}).](figures/{slug}.png){{#fig-{slug} width={width} fig-alt="{row["alt"]}"}}'

    attempts = sum(p["attempts"] for p in profiles)
    warmups = sum(p["warmups"] for p in profiles)
    main_hours = sum(p["elapsed_s"] for p in profiles) / 3600
    saving = 100 * (1 - v("TU-P02", "sid", "evaluations") / v("TU-P02", "full", "evaluations"))
    ratio = v("TU-P02", "sid", "wall_s") / v("TU-P02", "full", "wall_s")
    w = 100 * (1 - v("TU-P06", "sid_crc", "wasted_work") / v("TU-P06", "restart", "wasted_work"))
    recovery = 100 * (
        1 - v("TU-P06", "sid_crc", "recovery_ticks") / v("TU-P06", "restart", "recovery_ticks")
    )
    text = rf"""---
title: "Trinity unificado: resultados al corte"
lang: es
bibliography: references.bib
fig-cap-location: bottom
tbl-cap-location: top
---

```{{=typst}}
#counter(page).update(1)
```

# Resumen {{.unnumbered}}

::: {{.tvs-preliminary}}

La evaluación al corte de Trinity TU-0.1 conserva once condiciones principales completas: las ocho de la primera tanda y tres familias de planificación con 32 tareas. Cada condición contiene 30 instancias y tres repeticiones medidas por control, además de un calentamiento separado. Se registraron {attempts} intentos válidos, de los cuales {warmups} son calentamientos y {attempts - warmups} repeticiones medidas. La auditoría y el replay fueron conformes en el alcance declarado. Estos intentos no representan {attempts} unidades independientes ni acreditan por sí solos potencia confirmatoria.

Los resultados separan calidad, trabajo lógico y coste real. En P02, SID redujo las evaluaciones medias un {n(saving)} % frente a recomputación completa, pero su tiempo completo fue {n(ratio)} veces mayor; los controles convencionales incrementales reutilizaron el mismo trabajo medio. En P03-B, QCD coherente y escalar empataron en regret medio ({n(v("TU-P03-B", "qcd", "regret"))}) y superaron descriptivamente a los selectores entrenados o fijados de esa condición aditiva. Su equivalencia impide atribuir esa diferencia a una ventaja de representación cuántica. En P06, SID+CRC redujo el trabajo simulado perdido un {n(w)} % y el tiempo de recuperación observado un {n(recovery)} % frente al reinicio completo. En T07, C2 alcanzó la mayor utilidad media al horizonte; ningún brazo completó el objetivo global.

La conclusión es integración funcional verificable con aportes y costes dependientes del dominio. El corte voluntario no completa las 143 condiciones previstas. El piloto de 1000 tareas se conserva como evidencia complementaria y las demás ampliaciones se identifican como no ejecutadas por decisión de alcance. No se declara escalabilidad general, superioridad universal ni ventaja cuántica.

:::

# Convenciones de lectura {{.unnumbered}}

::: {{.tvs-preliminary}}

**Evidencia.** Las cifras provienen de once bundles principales verificados. Los intervalos inferenciales usan instancias como unidades; episodios, consultas, actualizaciones y repeticiones permanecen anidados. Los rombos de las figuras descriptivas representan medias y los segmentos gruesos rangos intercuartílicos, salvo indicación expresa. Los IC pareados se identifican por separado.

**Validez y éxito.** Un resultado contractualmente válido puede no resolver el objetivo completo. T07 presenta precisamente ese caso. En cobertura y rutas, el criterio de éxito del adaptador verifica respuestas frente a la referencia; no significa que todos los destinos sean alcanzables. Las métricas de dominios diferentes no son intercambiables.

**Coste y representación.** Los ticks y el trabajo simulados no son segundos de CPU. El tiempo completo de proceso incluye arranque y evaluación, mientras el operativo excluye el oráculo cuando el adaptador lo separa. Su diferencia no se interpreta íntegramente como coste de plataforma. CPU y RSS son observaciones muestreadas, no máximos continuos garantizados. El esquema de arquitectura es conceptual y la vista PyVista reproduce una entrada archivada.

:::

```{{=typst}}
#pagebreak()
#outline(title: [Contenido], depth: 1)
#pagebreak()
```

# Preguntas y alcance de la evaluación

La unificación se evalúa como una composición de mecanismos con contratos específicos, no como una promesa de que todas las capas deban mejorar cualquier problema. El protocolo organiza preguntas sobre planificación, incrementalidad, selección contextual, cobertura, rutas, contratos, recuperación y ejecución integral [@protocol]. El presente informe responde qué conservaron esas interfaces, qué cambió al activar sus mecanismos y cuánto costó hacerlo en las condiciones efectivamente ejecutadas.

El conjunto principal se fijó por decisión del usuario después de observar la disponibilidad de resultados: ocho principales iniciales y las tres familias P01 de 32 tareas. No fue una regla de parada confirmatoria prerregistrada. Por ello se presenta como corte exploratorio y se conserva la matriz original de 143 condiciones. No se reinterpretan las condiciones no ejecutadas como fallos técnicos o mediciones negativas.

La Tabla de cobertura delimita tamaños nominales, familias, controles y denominadores. En T07, el generador materializa 50 tareas base y 12 llegadas adicionales, es decir, 62 tareas totales en las entradas examinadas. En P05, el tamaño nominal se materializa en ocho solicitudes de tarea; el banco no representa interacción estratégica entre ocho agentes autónomos.

{{{{< include tables/cobertura.qmd >}}}}

{fig("02-cobertura")}

# Método, autoridad y procedencia

## Proponer, admitir y publicar

La política recibe información pública y propone trabajo. La admisión pertenece al dominio, que comprueba dependencias, permisos, versiones, rutas y recursos. La validación determina qué resultados pueden publicarse. El evaluador mantiene información privada para calcular referencias y calidad. Esta separación evita convertir una prioridad o una puntuación en autorización.

{fig("01-arquitectura")}

Las campañas ejecutaron un trabajo medido simultáneo y un hilo numérico. Los procesadores del mundo simulado son un parámetro distinto. Los modelos se congelaron antes de la principal; entrenamiento, validación, piloto y principal utilizan direcciones de semillas distintas. Los controles de una condición comparten instancias. Las fases A y B de P03 pueden compartir escenarios y no se suman como mundos independientes.

El informe conserva fuentes por campaña. Las ocho principales iniciales utilizaron los snapshots de sus pilotos; P01 utilizó la revisión que estrecha el horizonte y las ventanas temporales del MILP mediante un calendario factible y precedencias. Esa modificación conserva problema y límite de 60 s y fue contrastada con el caso manual de óptimo 13 y enumeración pequeña. La regresión conservada de 740 pruebas es evidencia de software, no un experimento de rendimiento ni un tamaño muestral adicional.

## Unidades, contrastes e incertidumbre

Sea $Y_{{icr}}$ una medición de la instancia $i$, el control $c$ y la repetición $r$. La unidad analítica es

$$
\bar Y_{{ic}}=\frac{{1}}{{3}}\sum_{{r=1}}^{{3}}Y_{{icr}},\qquad
D_{{ic}}=\bar Y_{{ic}}-\bar Y_{{i0}}.
$$

Los IC del 95 % remuestrean 10000 veces las instancias emparejadas, sin convertir episodios o consultas en réplicas independientes. Los cocientes temporales inferenciales se calculan en escala logarítmica. Las razones entre medias usadas en la narración son descripciones y se identifican como tales. El test de cambios de signo conserva su supuesto de intercambiabilidad o simetría pareada bajo la hipótesis nula.

Se mantienen los contrastes originales y las familias de multiplicidad del programa: Holm agrupa los primarios de condiciones base por experimento, incluidos los contrastes sin datos. Las sensibilidades permanecen exploratorias. Seleccionar once condiciones para la edición no reduce retrospectivamente esas familias. Los gaps derivados respecto de óptimos certificados son exploratorios. Las métricas ausentes conservan valor nulo y motivo. No se asigna speedup a timeouts ni coste cero a controles no soportados.

{fig("15-contrastes")}

{{{{< include tables/contrastes.qmd >}}}}

# Resultados de planificación: calidad de calendario y coste del óptimo

P01 compara seis controles sobre 32 tareas, manteniendo separadas las familias por capas, bifurcación y reconvergencia. Todas las condiciones principales alcanzaron cobertura completa. El MILP certificó los óptimos pequeños y permite interpretar la distancia de los calendarios convencionales respecto de una referencia exacta del mismo problema. No se extiende esa certificación a 1000 o más tareas.

La ruta crítica y SID reprodujeron el mismo makespan medio en las tres familias: {n(v("TU-P01/layered", "sid", "makespan"))}, {n(v("TU-P01/fork", "sid", "makespan"))} y {n(v("TU-P01/reconvergent", "sid", "makespan"))} ticks, respectivamente. SID+CRC obtuvo {n(v("TU-P01/layered", "sid_crc", "makespan"))}, {n(v("TU-P01/fork", "sid_crc", "makespan"))} y {n(v("TU-P01/reconvergent", "sid_crc", "makespan"))}. La política CRC no mejoró esos calendarios frente a la ruta crítica en las medias observadas. Este resultado mantiene utilidad como control negativo: participar en la ordenación no garantiza una mejor función objetivo.

{fig("04-p01")}

El coste de obtener el óptimo varía por familia. En bifurcación, el MILP consumió {n(v("TU-P01/fork", "milp", "wall_s"))} s de proceso medio frente a {n(v("TU-P01/fork", "critical", "wall_s"))} s de ruta crítica, para makespans medios de {n(v("TU-P01/fork", "milp", "makespan"))} y {n(v("TU-P01/fork", "critical", "makespan"))} ticks. El calendario de mejor calidad no es automáticamente el método de menor coste real.

{{{{< include tables/gaps.qmd >}}}}

# Incrementalidad: trabajo reutilizado y coste del almacén

P02 conserva 1000 nodos enteros, la familia por capas y veinte actualizaciones. La recomputación completa ejecutó {n(v("TU-P02", "full", "evaluations"))} operaciones medias por instancia. Dirty-bit, memoización, SID y SID+CRC ejecutaron {n(v("TU-P02", "sid", "evaluations"))}; la reducción respecto del control completo fue {n(saving)} %. La igualdad del trabajo reutilizado permite separar la ventaja del mecanismo incremental del coste específico de su implementación.

Las actualizaciones modificaron realmente el 4,8 % de las fuentes y afectaron de forma transitiva entre el 84,8 % y el 100 % de los nodos. Esta propagación limita cuánto trabajo puede conservar cualquier control incremental en la carga observada. Los valores proceden de los registros por época y se conservan en el anexo de parámetros realizados.

{fig("05-p02")}

El proceso completo de SID tardó {n(v("TU-P02", "sid", "wall_s"))} s frente a {n(v("TU-P02", "full", "wall_s"))} s de recomputación completa; SID+CRC tardó {n(v("TU-P02", "sid_crc", "wall_s"))} s. La carga utiliza operaciones puras pequeñas, de modo que referencias, historial, verificación y publicación pueden dominar el cómputo ahorrado. Los datos identifican ese sobrecoste en esta carga, pero no prueban que toda operación incremental o todo dominio numérico deba comportarse igual.

La serie float64 y las escalas superiores no forman parte de estas principales. Sus tolerancias o tamaños disponibles en código no constituyen resultados experimentales. Las fracciones de fuentes modificadas y de nodos afectados se conservan por época; no se equipara el porcentaje solicitado a su efecto transitivo.

# Selección QCD: separar función del modelo y representación

P03-A verifica equivalencia; P03-B compara calidad de selección. Ambas condiciones usan cuatro candidatos y la familia aditiva. Los resultados coherentes y escalares se mantienen por debajo de la tolerancia absoluta de $10^{{-10}}$ en los lotes evaluados. La igualdad numérica es el control de que dos ejecutores realizan la misma función, no evidencia de que el modelo haya perdido su interferencia ni de que exista ventaja en hardware.

{fig("07-paridad")}

En P03-B, los regrets medios fueron {n(v("TU-P03-B", "qcd", "regret"))} para QCD coherente y escalar, {n(v("TU-P03-B", "linear", "regret"))} para el control lineal, {n(v("TU-P03-B", "heuristic", "regret"))} para el heurístico y {n(v("TU-P03-B", "softmax", "regret"))} para softmax. Estos resultados favorecen al modelo QCD congelado en la condición observada. El control escalar reproduce esa calidad, por lo que la comparación no identifica una contribución exclusiva de la representación coherente.

{fig("06-p03")}

Los modelos y sus procedimientos de ajuste tienen capacidades y costes distintos. El presupuesto de actualizaciones fijado no demuestra convergencia óptima de cada baseline ni igualdad de coste de entrenamiento. El informe conserva esos parámetros y no reajusta controles después de observar los resultados. Las familias interactiva y de candidatos próximos, los catálogos de 16, 64 y 128 alternativas y la generalización fuera de distribución permanecen sin evaluación principal en este corte.

# Organización espacial y rutas

## Cobertura con predicado común

P04-A compara escaneo, BVH, compilación de consultas declaradas y mapa espacial sobre 64 módulos uniformes. Las respuestas coincidieron con la enumeración independiente en las versiones evaluadas. El tiempo amortizado medio fue {n(v("TU-P04-A", "scan", "amortized_query_s") * 1e6)} microsegundos por consulta para escaneo, {n(v("TU-P04-A", "bvh", "amortized_query_s") * 1e6)} para BVH, {n(v("TU-P04-A", "compiled", "amortized_query_s") * 1e6)} para compilado y {n(v("TU-P04-A", "region_map", "amortized_query_s") * 1e6)} para mapa espacial.

{fig("08-cobertura-espacial")}

La compilación incluye construcción y mantenimiento y se interpreta para el conjunto finito de consultas declarado. No se presenta como un índice universal para puntos nuevos. El mapa espacial y BVH ofrecen otra interfaz de consulta; la igualdad de respuestas en esta carga no vuelve idénticos sus contratos de generalización.

{fig("09-geometria")}

## Rutas sobre enlaces contractuales

P04-B evalúa grafos dispersos de 64 nodos con pesos explícitos no negativos. Dijkstra y la búsqueda jerárquica obtuvieron el mismo coste medio de ruta alcanzable, {n(v("TU-P04-B", "dijkstra", "route_cost"))}. El tiempo completo fue {n(v("TU-P04-B", "dijkstra", "wall_s"))} s para Dijkstra y {n(v("TU-P04-B", "hierarchical", "wall_s"))} s para la jerárquica. En esta escala no se observa una reducción del tiempo medio con la organización jerárquica.

{fig("10-rutas")}

Los conjuntos de consultas y revisiones permanecen anidados dentro de cada instancia. Los enlaces eliminados se expresan como fracción de los enlaces dirigidos restantes, no de los vértices. La conectividad y los destinos no alcanzables se contabilizan en el anexo; una respuesta correcta de «sin ruta» no es una ruta de coste cero ni prueba de conectividad universal.

# Contratos bajo carga baja

P05 evalúa ocho solicitudes con llegadas y plazos. FIFO, EDF, valor/duración y SID+CRC obtuvieron la misma utilidad media, {n(v("TU-P05", "fifo", "utility"))}. MILP obtuvo {n(v("TU-P05", "milp", "utility"))}. La diferencia descriptiva es pequeña en la escala de utilidad utilizada y debe leerse con los contrastes pareados, no como un orden universal entre políticas.

{fig("11-contratos")}

La conformidad observada acredita la aplicación de contratos en estos casos, no una tasa de violación exactamente nula para toda carga posible. La carga baja deja poco espacio para distinguir selectores. La política de revocación impide nuevas admisiones; las tareas ya admitidas conservan el permiso capturado salvo cancelación externa explícita. El informe no incorpora cargas media o alta ni interacción estratégica entre agentes como si se hubieran probado.

# Recuperación: mejora lógica frente a reinicio

P06 conserva pares limpio/perturbado sobre 100 tareas. El reinicio completo desperdició {n(v("TU-P06", "restart", "wasted_work"))} unidades de trabajo medio. El incremental convencional desperdició {n(v("TU-P06", "incremental", "wasted_work"))}, SID {n(v("TU-P06", "sid", "wasted_work"))} y SID+CRC {n(v("TU-P06", "sid_crc", "wasted_work"))}. La mejora respecto de reiniciar todo es clara en el trabajo simulado observado; la proximidad entre SID y el incremental convencional impide atribuirla exclusivamente al almacén SID.

{fig("12-recuperacion")}

Los tiempos medios de recuperación observada fueron {n(v("TU-P06", "restart", "recovery_ticks"))} ticks con reinicio y {n(v("TU-P06", "sid_crc", "recovery_ticks"))} con SID+CRC. El criterio se refiere a la primera finalización válida posterior de un trabajo afectado con recursos y dependencias disponibles. El anexo conserva cuántos registros se recuperaron y cuántos quedaron censurados. Estos tiempos simulados no equivalen a recuperar una red real de procesos ni a persistencia durable.

El tiempo completo medio de SID+CRC fue {n(v("TU-P06", "sid_crc", "wall_s"))} s, próximo al incremental convencional ({n(v("TU-P06", "incremental", "wall_s"))} s). Menos trabajo lógico no se traduce en una reducción proporcional de segundos. También se publican las fracciones realmente aplicadas por el generador; el redondeo de un número pequeño de procesadores o fuentes puede diferir del porcentaje solicitado.

En esta condición se solicitó retirar el 15 % de la capacidad, pero se interrumpió un procesador de cuatro: un 25 % real. El cambio de fuentes solicitado del 5 % se materializó en una fuente de 25, es decir, un 4 %. Los resultados pertenecen a esas realizaciones y no estiman un efecto exacto del 15 % ni una curva de sensibilidad.

# Entorno integral: utilidad parcial e intervención efectiva

T07-S utilizó 50 tareas base y 12 llegadas adicionales, cuatro procesadores simulados, ocho recursos y horizonte 200. Los ocho brazos admitidos completaron sus intentos de forma contractualmente válida. Sin embargo, el criterio de éxito global fue cero en los 30 escenarios de cada brazo. En consecuencia, la calidad condicionada a resolución completa no puede estimarse con esta muestra. La utilidad al horizonte es una medida de resultados parciales válidos.

{fig("13-integral")}

C2 alcanzó la mayor utilidad media observada, {n(v("TU-T07", "C2", "utility"))}, frente a {n(v("TU-T07", "B0", "utility"))} de B0. C6, la configuración completa, obtuvo {n(v("TU-T07", "C6", "utility"))}; no superó la media de C2. El coste medio de política de C6 fue {n(v("TU-T07", "C6", "policy_s") * 1000)} ms frente a {n(v("TU-T07", "C2", "policy_s") * 1000)} ms. La comparación describe esta familia de carga baja y este horizonte; no selecciona una política predeterminada nueva.

{fig("14-intervencion")}

Las trazas permiten distinguir mecanismos habilitados de mecanismos que realmente intervienen: reutilizaciones, inferencias QCD, predicados geométricos y compromisos de crecimiento se cuentan explícitamente. C5 y C6 modifican conjuntamente geometría y crecimiento, por lo que no aíslan un efecto geométrico puro. La capacidad física simulada no aumenta al crear regiones. B2 conserva su límite de admisión instantánea pequeña y no se ejecutó aquí; no representa un óptimo dinámico global.

Los análisis de degeneración y las interacciones estimables se conservan en los JSON nativos. Una pareja con resultados científicos idénticos no demuestra un beneficio de calidad aunque sus costes difieran. Las interacciones se calculan sólo cuando existen las cuatro celdas compatibles, sin extrapolar a combinaciones ausentes.

# Coste completo y límites de atribución

Las once campañas principales acumularon {n(main_hours)} h de tiempo completo de sus runners. Esta suma incluye fases compartidas y cierre, además de calentamientos y repeticiones. No se suma otra vez a los tiempos de los procesos contenidos en esas campañas. El coste de desarrollo, las regresiones de software y los pilotos históricos se mantienen fuera de esa cifra; el piloto complementario se presenta aparte.

{fig("03-coste")}

```{{=typst}}
#pagebreak(weak: true)
```

{{{{< include tables/recursos.qmd >}}}}

El banco no contiene una comparación sistemática entre ejecución nativa externa a la plataforma y el mismo problema dentro del adaptador. Por tanto, el tiempo completo no permite atribuir todo el sobrecoste observado exclusivamente a la capa de composición. Sí permite comparar controles dentro de una condición y observar cuándo el trabajo ahorrado no compensa su gestión. La RSS es un pico observado por proceso y descendientes; no se suman picos de trabajos seriales como si fueran memoria simultánea.

# Cierre voluntario y evidencia complementaria

El usuario fijó el conjunto principal de once condiciones y solicitó terminar únicamente la campaña que estaba activa. Un supervisor externo asumió la vigilancia de tiempo y memoria y suspendió el coordinador exterior para impedir nuevas admisiones. Los workers y fuentes de la campaña activa permanecieron originales. Tras su terminación se retiró el coordinador y se conservó la auditoría del traspaso. El cambio de observador se registra como intervención operativa: no se presenta su telemetría como una serie continua que nunca se midió.

{{{{< include tables/complementario.qmd >}}}}

Ese piloto no se combina con las principales, no habilita una nueva principal y no demuestra escalabilidad. Las condiciones sin ejecutar se distinguen de las fallidas o no soportadas. La decisión de alcance es un cambio explícito del programa experimental; no reescribe su definición ni las hipótesis originales.

Su manifiesto nativo registra {n(facts["supplementary"]["elapsed_s"] / 3600)} h. Esta duración se conserva aparte de las {n(main_hours)} h principales; los registros de cierre y de traspaso precisan su alcance. El identificador completo, los estados de todos los intentos y los presupuestos permanecen en los insumos archivados.

# Discusión y conclusiones

Los resultados respaldan una plataforma que conserva contratos y permite comparar mecanismos con trazabilidad. También muestran por qué la integración no debe evaluarse con un único indicador. P01 separa calendario y coste de certificación; P02 separa trabajo ahorrado y coste incremental; P03 separa el modelo aprendido y su ejecutor; P04 separa consultas y preparación; P06 separa recuperación lógica y segundos; T07 separa validez de ejecución, utilidad parcial y resolución completa.

La interpretación más sólida es específica de las condiciones. Los controles convencionales permanecen necesarios: reprodujeron el trabajo reutilizado de SID en P02, la función QCD mediante el ejecutor escalar y los costes de ruta en P04-B. El aporte de CRC a recuperación no implica mejores calendarios en P01; activar todas las capas no obtuvo la mayor utilidad en T07. Estas diferencias delimitan hipótesis para trabajos posteriores, sin convertir un resultado de un dominio en una regla universal.

El alcance no permite estimar exponentes de escalabilidad: P01 cambia familia a tamaño fijo y los demás perfiles principales sólo cubren un tamaño y familia por pregunta. No se ajustan curvas usando puntos previstos. Tampoco se demuestra potencia confirmatoria, robustez fuera de distribución, ventaja cuántica, transferencia generacional ni recuperación durable de procesos reales. Los modelos se evaluaron congelados y la serie se cerró de forma exploratoria.

La contribución del corte es determinar qué se ejecutó, qué intervino, qué costó y qué evidencia sostiene cada observación. Las limitaciones permanecen junto a los resultados favorables y desfavorables. La plataforma no se declara superior por haber completado la integración, y la ausencia de mejora en un control no invalida por sí sola la corrección de sus contratos.

# Anexos de reproducibilidad

## Cobertura, parámetros y referencias exactas

{{{{< include tables/alcance-programa.qmd >}}}}

{{{{< include tables/procedencia.qmd >}}}}

Las configuraciones completas, las semillas, los parámetros de modelos y los esquemas científicos permanecen en los insumos congelados. Los hashes de fuentes identifican revisiones efectivamente ejecutadas y prevalecen sobre atribuir una corrida únicamente al HEAD de Git. Los bundles originales completos se conservan en sus directorios científicos; el archivo editorial de redibujo no los sustituye. La conservación local y un respaldo externo son estados diferentes: no se afirma haber verificado el segundo.

## Métricas disponibles y actividad de mecanismos

{{{{< include tables/fracciones.qmd >}}}}

{{{{< include tables/censura.qmd >}}}}

{{{{< include tables/disponibilidad.qmd >}}}}

El catálogo de 41 códigos mantiene motivos de ausencia en los CSV nativos. Los tiempos por fase y la actividad adicional de las figuras de descomposición se describen con la primera repetición medida de cada instancia; los tiempos principales se agregan sobre las tres. Los conteos repetidos no se transforman en nuevas unidades independientes. Los contrastes, la censura y los controles sin pares permanecen en los archivos de datos.

## Referencias

::: {{.tvs-references}}

::: {{#refs}}
:::

:::
"""
    (output / "report.qmd").write_text(text, encoding="utf-8")
