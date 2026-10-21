# Trinity v0.4: costes, escalabilidad y estancamiento

Estado: protocolo de continuidad; evaluación inicial y controles de viabilidad.
La validación comparativa de v0.4 requiere un ejecutor regional escalable que
todavía no está implementado. La [v0.3](../docs/Trinity_Resultado_Poisson_v0_3.md)
permanece como referencia histórica.

## Pregunta e hipótesis

¿Existe una clase de problemas donde la organización recursiva de Trinity reduzca
suficiente trabajo computacional o comunicación global como para compensar sus
costes de coordinación y certificación, a igual precisión y garantías declaradas?

La hipótesis nula es que no compensa esos costes en las familias examinadas.
Un resultado negativo cierra la comparación si hay evidencia suficiente; no se
ajustan umbrales, problemas o garantías después de ver qué variante gana.

## Primera etapa: lo que puede concluirse con v0.3

Se reagrupan **por muestra**, antes de calcular medianas:

- Numérico: `compute`.
- Coordinación identificada: `geometry + transport`.
- Auditoría mixta: `audit`, que incluye certificación, trazas y cierre.
- Contrato y `other`: se conservan aparte, sin asignarlos arbitrariamente.

No se suman medianas de fases para reconstruir una mediana total, ni se interpreta
todo `audit` como certificación pura. El sobrecoste de Trinity se compara con
C-HG mediante cocientes emparejados por repetición, con kernels y garantías iguales.

La siguiente instrumentación deberá separar certificación, trazas y cierre y
descomponer `other` en despacho, sincronización y supervisión. Se publicarán CPU,
tiempo de pared y residuos de contabilidad. No se restará certificación de una
corrida y se presentará ese resultado como tiempo medido sin certificación.

## Viabilidad antes del barrido

Mallas: `n=7,15,31,63` puntos interiores por eje, `N=n³`, cubo y frontera de v0.3.
Se calculan tamaños de parches mediante desigualdades enteras exactas, memoria
de matrices densas `8m²` bytes y almacenamiento CSR efectivo. Las estimaciones
densas son cotas de asignación, no mediciones del máximo del proceso.

El ejecutor de v0.3 tiene tamaños constantes y Cholesky densa local; su referencia
también convierte la matriz global a densa. No se ejecutará esa conversión si
su cota ya excede 512 MiB. Un caso omitido por recursos se registra como tal y no
se convierte en un fallo del método geométrico o en un tiempo de solución.

Como control preparatorio, se resolverá cada malla con CG disperso, `u0=0`,
`rtol=1e-10`, `atol=0`, máximo 2.000 iteraciones, un hilo numérico, un calentamiento
y tres repeticiones. Se conservará la fórmula discreta manufacturada de v0.3.
El evaluador contrastará CSR con un stencil independiente y exigirá residuo
relativo `<=1e-10` y error relativo `<=1e-8` en todas las soluciones.
Estas mediciones **no comparan Trinity con CG a escalas nuevas**.

El piloto usa un único proceso: su máximo de memoria es acumulativo y se etiqueta
así; no se presenta como memoria independiente de cada malla. El barrido comparativo
posterior debe usar procesos nuevos y el supervisor del intérprete real.

## Estancamiento medido y elegibilidad

Se añade un diagnóstico preparatorio de Jacobi amortiguado, `omega=2/3`, aplicado
al sistema real con `u0=0` durante 300 pasos. Cada diez pasos se registra
`rho(k)=||b-Au_k||2/||b||2`. Hay estancamiento operativo si, durante tres bloques
consecutivos, `rho(k)>1e-8` y `rho(k)/rho(k-10)>=0.9`.

Es progreso lento observado, no una prueba de divergencia ni un residuo congelado
artificialmente. No se introducen pausas, mensajes perdidos, errores numéricos ni
límites locales deliberadamente agotados para simular necesidad de capacidad.
Un caso que no cumple el criterio permanece como control negativo.

Este diagnóstico caracteriza un **método de referencia de un nivel**. Que Jacobi
se estanque no implica que Trinity lo haga. Antes de afirmar utilidad de activación,
el mismo criterio debe observarse en la variante regional fija, y una capacidad
adicional debe cambiar un operador o aportar trabajo útil identificable.

## Barrido comparativo posterior

Primero se necesita una versión con operador disperso o sin matriz global densa,
parches de tamaño acotado y verificación local vectorizada independiente de los
kernels. Su corrección se contrasta con v0.3 en `7³`; es una revisión numérica
nueva, que se mide también en los comparadores, no una continuación de sus tiempos.

Se mantienen dos familias separadas:

1. Refinamiento en dominio fijo: cambian N y los grados de libertad por región.
2. Aumento de regiones con trabajo local acotado: cambian actores y fronteras.

La ejecución local actual es serial: esas familias miden escalado del algoritmo
y de la coordinación, no strong/weak scaling paralelo ni aceleración distribuida.
No se cambian simultáneamente profundidad, solapamiento y tamaño local sin una
ablación que permita atribuir el resultado.

Controles necesarios:

| Control | Contraste |
| --- | --- |
| CG disperso y una alternativa precondicionada documentada | referencia práctica |
| Mismo método y partición en hipergrafo | coste del motor |
| Mismo trabajo y topología plana frente a dos Tiers | coordinación recursiva |
| Mismos candidatos: fija, completa y selectiva | utilidad de capacidad adicional |
| Auditoría completa frente a evaluación final | coste de garantías distintas |

La última fila es una ablación diagnóstica; no autoriza comparar motores con
garantías distintas como si fueran equivalentes. La auditoría externa final
permanece siempre activa. El tiempo canónico de utilidad incluye las garantías
acordadas para ambos motores.

En todas las variantes se fijan A,b, tolerancias, precisión, partición, cobertura,
solapamiento, operadores locales, orden de suma, hardware, hilos y presupuestos.
La profundidad se varía solo en su comparación dedicada. Se registran mensajes
y bytes locales, interregionales y a la raíz por separado, reducciones globales,
solves por tamaño, factorizaciones, aplicaciones de operador y memoria del SO.
Menos mensajes a la raíz no basta si aumenta más el tráfico total o el trabajo.

La certificación completa debe usar un registro reproducible acotado: hashes y
operaciones verificables, con checkpoints y reglas de reconstrucción declaradas.
No se conservan todos los vectores de todos los mensajes por defecto a `63³`;
cambiar esa política exige comprobar reconstrucción y cuantificar sus costes.

## Cierre y criterio de utilidad

El barrido posterior requiere 30 repeticiones por combinación, orden rotativo,
un calentamiento y un perfil separado, fuentes estables y procesos nuevos.
Límites iniciales: 512 MiB y 300 s por intento, registrados antes de medir. La
selección de topologías y tamaño máximo de parche se fijará antes de ejecutar
esa etapa; hasta entonces no hay aceptación comparativa de v0.4.

Se considerará evidencia de utilidad en una clase previamente fijada si Trinity
reduce al menos 10% el tiempo total del solver, manteniendo precisión y garantías,
sin aumentar más de 5% la memoria máxima, en al menos dos tamaños consecutivos;
además debe bajar trabajo ponderado por tamaño o comunicación total. Se publican
cocientes emparejados, dispersión y todos los fallos. Una mejora solo de cómputo
con peor tiempo completo se registra como parcial. No se extrapola una ley
asintótica a partir de cuatro tamaños.

La puerta de activación exige estancamiento nativo de la variante fija, decisión
basada exclusivamente en su historial observable, capacidad útil y comparación
con fija/completa bajo los mismos presupuestos. Un problema que no se estanque
no demuestra ni refuta esa capacidad; se conserva como control negativo.

La primera etapa se reproduce mediante:

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
uv run --locked python experiments/assess_poisson_scaling.py --output results/poisson_v0_4_preflight_run01
```

El resultado identifica costes observados, límites de memoria calculados y
controles numéricos preparatorios. No sustituye la implementación ni el cierre
del barrido regional posterior.

Referencias de implementación: [SciPy CG](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.cg.html)
y [sumas de Kronecker dispersas](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.kronsum.html).
