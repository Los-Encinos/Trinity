# Protocolos experimentales

Los protocolos declaran problema, comparadores y criterios antes de ejecutar;
seguir `docs/reproducibilidad.md`.

La [revisión regional dispersa v0.4](poisson_v0_4_regional.md) separa costes
numéricos, coordinación y certificación sobre 7³, 15³, 31³ y 63³, con controles
equivalentes y un caso conductor de estancamiento nativo. Sus
[resultados y cierre](../docs/Trinity_Resultado_Escalabilidad_v0_4.md) conservan
1.344 intentos, 1.260 mediciones, replay completo y 326 pruebas aprobadas.
`run_poisson_scaling.py` mide y reconstruye; `summarize_poisson_scaling.py` valida
contabilidad y controles y conserva una copia íntegra fuera de `results/`.
La [evaluación preparatoria](poisson_v0_4.md) conserva los costes históricos y
las cotas de memoria que motivaron la revisión de kernels. La capacidad gruesa
es global; este estudio no acredita crecimiento de actores geométricos.

El [contrato mínimo Poisson v0.3](poisson_v0_3.md) fija geometría, operadores,
referencia externa, controles, recursos y activación selectiva. Se implementa en
los módulos `poisson_*` y se ejecuta con `python -m trinity verify-poisson`;
su aceptación depende del manifiesto de una corrida. La [auditoría v0.2](../docs/Trinity_Evidencia_v0_2.md)
identifica y conserva sus evidencias; `audit_architecture_v0_2.py` permite repetir
la comprobación de integridad sin volver a medir el benchmark histórico.

La verificación numérica de funcionamiento 3Q tiene especificación propia en
[Trinity_Protocolo_3Q_v0_1.md](../docs/Trinity_Protocolo_3Q_v0_1.md) y se ejecuta
con `python -m trinity verify-3q --output <directorio-nuevo>`. Su lógica reside en
la biblioteca; los protocolos de investigación posteriores requieren sus propias
preguntas, predicciones y criterios de aceptación.

## Optimización v0.5 y autonomía regional v0.6

Corrida aceptada: `results/trinity_optimization_run01`. Incluye 102 configuraciones,
3.060 mediciones y 204 calentamientos/perfiles sin fallos; replay de 102
configuraciones contrastado con los 3.264 intentos y 350 pruebas de regresión.

- [Resultados y límites](../docs/Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md).
- [Contrato congelado](trinity_optimization_v0_5_v0_6.md).
- [Interfaces y responsabilidades](../docs/Trinity_Optimizacion_Autonomia_Diseno.md).

Con OPENBLAS_NUM_THREADS, OMP_NUM_THREADS y MKL_NUM_THREADS fijados a 1, ejecutar
`run_trinity_optimization.py --stage all --output <carpeta-nueva>`, después
`run_trinity_optimization.py --audit <carpeta>` y
`summarize_trinity_optimization.py <carpeta>`. El paso final
`review_trinity_report.py <carpeta>` publica el informe revisado a partir de
los artefactos de aceptación, las comprobaciones y el análisis independiente.
Los tres pilotos se conservan; ninguno sustituye la corrida canónica.

## Dificultad localizada y crecimiento selectivo

El [caso exploratorio de barras conductoras](poisson_localized.md) provoca
estancamiento regional nativo sin inyectar observaciones. Compara fija, completa
y selectiva, con controles planos que ejecutan el mismo trabajo numérico.
`run_poisson_localized.py --output <carpeta-nueva>` conserva entradas, soluciones,
trazas, supervisión, fuentes y hashes; `--verify <carpeta>` verifica la evidencia.
La [corrida conservada](evidence/poisson_localized_v1/summary.json) y el
[informe](../docs/Trinity_Resultado_Poisson_Localizado.md) limitan las conclusiones
a esta PDE seleccionada exploratoriamente.
