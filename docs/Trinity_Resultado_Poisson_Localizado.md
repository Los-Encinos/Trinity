# Poisson localizado: activación nativa sin ventaja selectiva en este caso

Corrida del 28 de octubre de 2026. El caso de barras conductoras en 31³ reproduce
estancamiento regional nativo y crecimiento parcial. La política selectiva acaba
con menos módulos que la completa, pero consume más iteraciones, visitas y tiempo
que ambas alternativas. Este resultado corresponde exclusivamente a esta PDE,
seleccionada mediante exploración; no establece una clasificación general de políticas.

## Evidencia y controles

- [Protocolo, selección, definición de la PDE y comandos](../experiments/poisson_localized.md).
- [Resumen derivado y ventanas del detector](../experiments/evidence/poisson_localized_v1/summary.json).
- [30 intentos completos](../experiments/evidence/poisson_localized_v1/rows.json).
- [Manifiesto, entorno y hashes](../experiments/evidence/poisson_localized_v1/manifest.json).
- [Snapshot de fuentes](../experiments/evidence/poisson_localized_v1/sources.zip).
- [Entrada común y referencia externa](../experiments/evidence/poisson_localized_v1/n31-localized-bars/input.npz).

Son seis configuraciones: las tres políticas regionales y sus tres controles
planos. Cada una tiene un calentamiento, tres medidas y un replay en proceso
nuevo: 30 intentos sin fallos. El verificador exige igualdad binaria de solución,
trabajo, historias y activaciones entre cada ejecución regional y su control.
Entre repeticiones de una configuración exige además ledger, rutas y comunicación
idénticos. Las entradas, soluciones y registros del supervisor están conservados.

Todas usan el mismo A,b, inicio cero, FGMRES con reinicio 20, partición, pesos,
multilevel y tolerancias: exterior 5e-13 y local 0.5. Presupuesto común de 2000
iteraciones exteriores, 300 s, 512 MiB de RSS, 32 módulos y Tier máximo 3.
Los procesos usan un hilo numérico; el mecanismo existente supervisa RSS y tiempo.
La referencia manufacturada nunca se pasa al solver.

## Mediciones

Los contadores e iteraciones se repitieron exactamente. Tiempos completos del
solver, incluidos preparación, crecimiento y certificación; tres medidas por fila.
Los rangos son mínimos y máximos observados, no intervalos de confianza.

| Política | Iteraciones | Expansiones | Módulos finales | Visitas ponderadas | Mediana, s | Rango, s | RSS máximo, bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fija | 333 | 0 | 8 | 3 338 508 527 | 7.833 | 7.800–7.907 | 102 232 064 |
| Completa | 273 | 3 al inicio | 17 | 2 194 472 619 | 6.833 | 6.801–7.032 | 107 073 536 |
| Selectiva | 413 | 2 durante la resolución | 14 | 5 275 636 895 | 14.344 | 14.029–14.736 | 110 239 744 |

`weighted_visits` conserva la definición existente y los desgloses están en
`rows.json`: incluye visitas a operadores, transferencias, factores y actualizaciones.
No equivale a FLOPs ni cuenta todo el coste de construir factores. El mismo trabajo
numérico se garantiza entre cada política y su control plano; entre políticas se
mantienen los kernels y el contrato, y se mide el consumo diferente de trabajo.

El máximo error relativo observado es 1.460e-10; el máximo residuo relativo
verificado mediante el stencil independiente es 4.551e-13. Todas las soluciones
cumplen error <=1e-8 y residuo <=1e-10. Todos los procesos quedan dentro del
presupuesto de recursos.

## Qué activa el detector

La selectiva solicita su primera expansión en la región 2, iteración 70. Las
observaciones regionales en 40,50,60,70 son respectivamente 0.007937299288465026,
0.007554882391232942, 0.006845345774174629 y 0.006741463913470289. Los tres
cocientes superan 0.9 y los residuos posteriores superan 1e-8. La trayectoria
regional de la selectiva hasta esta decisión coincide exactamente con la fija.
En esos mismos checkpoints, el residuo global es 1.0820098337957841e-4,
1.0535383498635077e-4, 3.4212500144866945e-5 y 3.405784469230964e-5:
no satisface las tres ventanas de estancamiento. La primera decisión es
específicamente regional.

La región 3 se expande en la iteración 130: en 100,110,120,130 registra
0.0007324297947792773, 0.0007222597672911213, 0.0008831112086186673 y
0.0008769695292943618. También satisface el detector sin inyección de datos.
El ledger y las activaciones confirman la creación de módulos Tier 3 durante
la resolución; las solicitudes posteriores reutilizan capacidad existente.

Las barras están alrededor de (-0.25,0,0), mientras que las expansiones observadas
son en las regiones 2 y 3. Los residuos usan propiedad única y se normalizan por
el b de cada región; además la PDE está acoplada globalmente. Este experimento
no demuestra que el detector localice la heterogeneidad física ni la expansión
más útil. Tampoco se atribuye cada variación del residuo únicamente al crecimiento.

## Conclusión acotada

En este caso la selectiva ahorra una expansión respecto de la completa, pero
realiza 1.580 veces las visitas de la fija y 2.404 veces las de la completa.
Incluso el RSS máximo observado de la selectiva es mayor. La completa obtiene
el menor trabajo y la menor mediana temporal de las tres en esta máquina.

Se ha añadido un caso reproducible para evaluar una decisión regional real,
incluido un resultado desfavorable a la selectiva. No acredita ventaja arquitectónica:
los controles planos reproducen el cálculo, y tres muestras temporales de una
sola PDE exploratoria no permiten extrapolar a otras mallas, medios, máquinas,
ejecución distribuida, aprendizaje o hipótesis cuánticas.

## Verificación de la entrega

`run_poisson_localized.py --verify experiments/evidence/poisson_localized_v1`
verificó los 30 intentos, los hashes, la equivalencia con controles planos,
el crecimiento parcial nativo y los replays deterministas. Las fuentes
permanecieron estables durante la corrida. `pytest -q` terminó con **412 pruebas
aprobadas en 216.31 s**, incluidas las dos regresiones nuevas del operador y del
crecimiento real. Ruff aprobó los tres archivos Python modificados o añadidos.
