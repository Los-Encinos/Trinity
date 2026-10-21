# Trinity v0.3: contrato del experimento mínimo de Poisson

Identificador: **trinity-poisson-v0.3**. Fecha: 18 de octubre de 2026.
Revisión operativa 3, derivada de draft1. La revisión 1 se interrumpió por un
defecto de supervisión del proceso lanzador de Windows; conserva sus muestras
como no aceptadas. Las revisiones operativas no cambian método, malla, política o tolerancias.
El cierre se acredita por el manifiesto de cada corrida, no por este documento.
Las elecciones siguientes son decisiones experimentales [D], no nuevos postulados.

## 1. Pregunta y alcance

¿La cooperación regional y la activación selectiva reducen trabajo o recursos
en un problema espacial, alcanzando la misma precisión que controles comparables?

Primero se implementará la estructura fija y se verificará externamente. Después
se habilitarán las variantes completa y selectiva. Esta versión usa una sola
malla; no permite inferir complejidad asintótica, aprendizaje, ventaja cuántica ni
rendimiento distribuido. Una pérdida de rendimiento es un resultado válido.

La referencia previa es la [auditoría de v0.2](../docs/Trinity_Evidencia_v0_2.md).
Sus certificados son de aritmética exacta; no certifican operadores de punto flotante.

## 2. Sistema discreto e independencia de la referencia

- Dominio: cubo `[-1/2,1/2]^3`, Dirichlet homogéneo en sus seis caras.
- Malla: siete puntos interiores por eje, `h=1/8`, 343 incógnitas.
- Coordenadas: `(i/8-1/2,j/8-1/2,k/8-1/2)`, `i,j,k=1,...,7`.
- Índice: `q=49(i-1)+7(j-1)+(k-1)`; crece primero `k`.
- Operador: `A=-Laplaciano_h`, stencil de siete puntos, diagonal `6/h²` y
  vecinos interiores `-1/h²`; frontera cero fuera del vector de incógnitas.
- Representación compartida: CSR, índices ordenados, sin duplicados, `float64`.
- Estado inicial: `u0=0`. Orden de operaciones determinista y un hilo numérico.

El constructor externo fija, en los nodos interiores:

```text
u*(x,y,z) = (1-4x²)(1-4y²)(1-4z²)
            [1+x+2y+3z+(1/4)sin(7x+3y-z)]
b = A u*
```

La referencia evita un único modo propio como único caso de prueba. Es una
solución **discreta** manufacturada; no mide el error de discretización de una PDE
continua. El constructor guarda `u*` en el evaluador externo. El ejecutor recibe
solo `A,b`, malla, frontera, estructura, método y presupuestos; ningún campo de
respuesta esperada ni acceso al archivo de referencia. La fórmula publicada permite
reconstruirla: esta separación es de interfaces, no un secreto criptográfico.

Antes de medir: el evaluador ensambla otra matriz mediante suma de Kronecker de
tres operadores 1D, contrasta el stencil, simetría y positividad por Cholesky, y
comprueba `A u*=b` y una solución directa independiente. Su evaluación final usa
el stencil independiente sobre el vector retornado, no el residuo informado por
el ejecutor. Rechaza cambios de dimensiones, NaN/Inf y datos o revisiones distintos.

Tolerancias conjuntas, fijadas antes de las corridas:

```text
||Au-b||2 / ||b||2 <= 1e-10
||u-u*||2 / ||u*||2 <= 1e-8
```

Los denominadores son positivos en este caso y se verifican. La parada del motor
usa solo el residuo, reevaluado al terminar cada iteración. El evaluador decide la
aceptación y conserva ambos errores, incluso en fallos o agotamientos.

## 3. Geometría, responsabilidad y dos Tiers

La raíz E, Tier 0, tiene centro `(0,0,0)` y radio `3/2`; administra el mundo W.
En W, Tier 1, hay tres progenitoras de radio `63/100`:

| Identidad | Centro | Responsabilidad numérica |
| --- | --- | --- |
| P1 | `(-1/4,0,0)` | parche S1 |
| P2 | `(1/4,0,0)` | parche S2 |
| P3 | `(0,1/4,0)` | parche S3 |
| H | `(0,0,0)`, radio `1/8` | coordinar P1, P2, P3 |

H es una hija explícita de las tres progenitoras, generación 1 y Tier 1. Para cada
progenitora, `||cH-cP||+rH=3/8 < 63/100`. Cada progenitora y H caben en E.
No se necesita un algoritmo general de centroides ni se asume que H ocupa toda
la intersección. H puede intercambiar correcciones autorizadas de los parches;
su bola, sus permisos y los índices de esos datos se registran por separado.

`Si={q: ||xq-cPi|| <= 63/100}`, ordenado por índice global. El prechequeo debe
obtener tamaños `(271,271,271)`, unión de 343 nodos, intersecciones de parejas
`(199,224,224)` en orden `(12,13,23)` e intersección triple de 177. Debe conservar
las listas completas y sus hashes. Este solapamiento es amplio; se informa como
limitación del caso, sin atribuirle generalidad.

Cada Pi administra un mundo Wi con un trabajador Li de Tier 2, centro `cPi` y
radio `627/1000`. El máximo de las distancias de los nodos de Si a cPi es `5/8`,
menor que ese radio. Li ejecuta la factorización y resolución local efectiva;
Pi recibe el resultado interior antes de cooperar con sus pares. Las fronteras
Wi→Pi→H→Pi→E quedan en la traza. E consolida y evalúa el residuo global; H no
ejecuta un solucionador global oculto.

Se reservan tres candidatos opcionales Qi, uno en cada Wi, Tier 2, centro
`cPi+(0,0,1/10)` y radio `1/5`. Son trabajadores interiores explícitos, no hijas
regionales con progenitura inventada. Cada bola cabe en Pi y Li. Su parche Ti
contiene los nodos de su bola; debe haber 19 por candidato y `Ti ⊂ Si`.
Los nacimientos regionales automáticos no forman parte de este experimento.

La admisibilidad se verifica por desigualdades con margen y tolerancia geométrica
absoluta `1e-12`, separada de las tolerancias numéricas. La membresía discreta se
decide con distancias al cuadrado y umbral exacto racional antes de convertir a
`float64`; no puede depender de un redondeo próximo a una superficie.

## 4. Método regional fijo

Se usará una iteración de corrección de Schwarz aditiva amortiguada, sin malla
gruesa. Para cada parche activo D se define la restricción RD y `AD=RD A RDᵀ`.
AD se factoriza mediante Cholesky local y se resuelve por sustituciones triangulares.
No se invierte explícitamente ni se reutiliza una solución calculada con `u*`.

```text
rk = b-Auk
para cada parche activo D: AD dD = RD rk
uk+1 = uk + (1/6) ΣD RDᵀ dD
```

Las correcciones usan el mismo residuo de revisión k; se suman por identidad
`S1,S2,S3,T1,T2,T3`, e índices crecientes. No hay actualización asíncrona con
residuos obsoletos. Una ronda espera todos sus parches activos; deduplicación,
revisión y tarea impiden aplicar una corrección dos veces.

El factor `1/6` permanece igual en todas las variantes. Con hasta seis parches,
cada término es una proyección ortogonal en la métrica de A y su suma tiene
autovalor máximo <=6; la cobertura de S1,S2,S3 evita un núcleo común. Esto justifica
la amortiguación para este operador SPD, pero no sustituye medir convergencia.
No se usará CG estándar con un precondicionador que cambie durante sus iteraciones.

Cada resolución local declara `||AD dD-RD rk||2/max(||RD rk||2,1) <= 1e-12`;
si falla, se conserva el intento y no se acepta el resultado. El certificado
numérico contiene tarea, revisión, parche, hashes de entradas y corrección,
versión de operador y residuo local. El verificador recomputa el residuo con
los datos declarados. Un hash por sí solo no certifica corrección.

## 5. Comparadores y atribución

| Variante | Qué mantiene y qué permite estudiar |
| --- | --- |
| C-CG | CG convencional de SciPy sobre el mismo A,b; `x0=0`, `rtol=1e-10`, `atol=0`, sin precondicionador. Referencia práctica de coste y precisión. |
| C-HG | Mismo Schwarz, parches, factores, revisiones y orden de suma, organizado como hipergrafo de colas sin registro geométrico Trinity. Aísla coste del motor. |
| T-fija | Trinity con S1,S2,S3 y tres trabajadores interiores activos. |
| T-rotada | T-fija tras rotar todos los centros por `(x,y,z)→(-y,x,z)` y reasignar nodos por esa misma rotación; A,b y malla permanecen fijos. |
| T-completa | Trinity con los seis parches S y T activos desde el principio. |
| T-selectiva | Empieza como T-fija y aplica la política de la sección 6. |

La rotación es una permutación exacta de la malla; conserva tamaños de parches,
cobertura, multiplicidades de solapamiento, espectros y tamaños de sistemas
locales. La referencia asimétrica no rota. Se contrasta alineación espacial bajo
esos controles; una diferencia no prueba superioridad intrínseca de las esferas
frente a cualquier organización. Los contadores verifican esos controles antes
de aceptar la comparación. No se cambia simultáneamente la malla o el solver.

C-HG y T-fija comparten implementaciones de kernels y verificación numérica,
certificados y formato de datos; todas las correcciones intermedias deben coincidir
con tolerancia absoluta/relativa `1e-12`. T-completa y T-selectiva cambian el conjunto
de correcciones, de forma declarada; se evalúan por trabajo hasta igual tolerancia.
C-CG tiene la misma evaluación final y registro de entradas/salidas, pero no
certificados regionales ficticios. Se explicita esa diferencia de auditoría al
interpretar su tiempo. El coste geométrico de C-CG y C-HG es cero.

## 6. Activación selectiva posterior a la validación fija

S1,S2,S3 siempre están activos: crecer nunca deja nodos sin cobertura. Cada Qi
añade una resolución sobre Ti y su corrección útil a la suma; no es solo un actor
adicional. Una vez activado sigue activo hasta terminar. No se cambia la malla.

Cada diez iteraciones completas, k=10,20,..., se calcula para cada Pi:
`rho_i(k)=||RSi rk||2 / ||b||2`. Se solicita Qi si permanece inactivo,
`rho_i(k)>1e-8` y `rho_i(k) >= 0.9 rho_i(k-10)`. Para k=10 se usa rho_i(0).
Se tramitan solicitudes en orden P1,P2,P3 al cerrar la ronda; las aprobadas se
activan en k+1. Factorización, mensajes, validación y memoria de activación se
cobran en esa corrida. El presupuesto puede rechazar capacidad: se registra y
se continúa con la cobertura base hasta converger o agotar límites.

T-completa y T-selectiva usan los mismos seis candidatos y límites. T-fija no
activa candidatos. Si nunca se activa nada o la política resulta peor, se informa.

## 7. Presupuestos, tiempos y contabilidad

Límites por intento: 2.000 iteraciones, 12.000 resoluciones locales, 300 segundos
desde admisión hasta cierre, 512 MiB de memoria residente máxima absoluta,
11 módulos (incluida E), Tier máximo 2 y 128 mensajes pendientes. Un proceso
nuevo por muestra, sin otras variantes concurrentes y con un hilo BLAS/OpenMP.
Los máximos son comunes; el consumo efectivo puede diferir. Los parches opcionales
no se factorizan ni instancian en T-fija. El ensayo termina explícitamente por
precisión, plazo, memoria, presupuesto, error o cancelación.

La medición completa incluye preparación, factorización, geometría, verificaciones,
trazas, resolución y cierre. La construcción externa de b y u* queda fuera y se
cronometra aparte. Exportación/compresión de evidencia queda fuera del total del
solver, se mide aparte y nunca se oculta al informar coste del protocolo completo.

Se registran duraciones exclusivas con reloj monotónico por estas categorías:

1. Contrato y validación de entradas.
2. Selección/registro/creación/reutilización geométrica y activaciones.
3. Transporte: serialización, admisión y procesamiento de sobres.
4. Cálculo: ensamblaje, factorizaciones, resoluciones, sumas y residuos.
5. Auditoría: verificación de certificados, trazas y cierre.
6. Tiempo no atribuido del bucle y espera sin trabajo.

El padre mide tiempo de pared del proceso completo; el hijo mide el intervalo de
admisión a cierre del solver con el mismo tipo de reloj monotónico. Las categorías
desglosan este último y se contabilizan sin intervalos
anidados duplicados. Las latencias de cola se registran aparte y no se suman al
total exclusivo: distintas esperas pueden solaparse. El residuo de contabilidad
debe ser <=1% del total o 1 ms, el mayor; si no, el perfil queda incompleto.

Métricas: residuo/error final, historia de residuos, segundos totales/por fase,
trabajo numérico, mensajes admitidos y rechazados, bytes, máximo de pendientes,
módulos creados/activos/máximo y decisiones de activación. Trabajo numérico incluye
factorizaciones por tamaño, resoluciones por tamaño, aplicaciones del stencil,
visitas a no ceros y sumas de correcciones. Una estimación de FLOP se etiqueta
como estimación y publica su fórmula; no se confunde con ciclos de CPU medidos.

Bytes transmitidos = longitud real de cada sobre serializado en UTF-8 con JSON
canónico (`sort_keys`, separadores compactos, `allow_nan=False`) más arrays
contiguos `float64` little endian, con metadatos de longitud/forma. Se cuenta cada
admisión y reenvío, aunque el proceso comparta memoria. Se informa también copia
física si se mide; estos bytes lógicos no son tráfico de red observado.

En Windows se lee el máximo de working set del proceso hijo mediante
`GetProcessMemoryInfo/PeakWorkingSetSize`, junto al valor previo a la admisión.
Se publican pico absoluto y diferencia respecto al inicial; esta diferencia no
equivale a memoria exclusivamente asignada por Trinity. `tracemalloc` se conserva
como memoria Python separada en un pase de perfil; no sustituye memoria nativa.
Si falta la métrica del SO, se registra como no disponible y no se cierra el hito
de recursos. El padre supervisa plazo y memoria y conserva las salidas parciales.

## 8. Calendario y decisión

Primero: cuatro variantes fijas (C-CG,C-HG,T-fija,T-rotada), una muestra de
calentamiento descartada y 30 repeticiones válidas por variante. Después de su
validación funcional: T-completa y T-selectiva, bajo el mismo esquema. Son 180
muestras medidas al completar ambos hitos. Orden rotativo de variantes por
repetición; semillas no necesarias. Registrar versiones exactas, CPU, SO,
bibliotecas, hilos, comando, hashes de datos/configuración/fuentes y hora UTC.

Una muestra rechazada no se borra ni se reemplaza silenciosamente. Una repetición
adicional necesita identidad e indicación de por qué se añadió; cualquier cambio
del método o de tolerancias crea otra revisión del protocolo antes de medir.
Reportar mediana, p05, p95, mínimo y máximo y cocientes emparejados; los percentiles
empíricos no son intervalos de confianza. El calentamiento queda archivado.

Observable primario: trabajo numérico T-selectiva/T-completa hasta aceptación.
Se considera ahorro operativo de esta política si todas las muestras comparadas
son correctas, las resoluciones locales y visitas a no ceros bajan al menos 10%
y la mediana de tiempo total no empeora más de 5%. Factorizaciones y sus tamaños
se publican para no ocultar trabajo; una mejora en solo una métrica es un resultado
parcial. Las demás comparaciones son diagnósticas: no se seleccionará después
la métrica ganadora para declarar ventaja global.

El cierre de v0.3 exige evidencia completa y comparaciones válidas, no cumplir
ese umbral de ahorro. Si alguna variante no converge bajo el presupuesto, se
registra el fallo y no se compara su tiempo de abandono con tiempos de solución
como si hubiera alcanzado igual precisión. No se omiten resultados desfavorables.

## 9. Entregables y puertas de cierre

| Hito | Evidencia requerida | Estado al redactar |
| --- | --- | --- |
| P0 | v0.2 identificada, hashes y copia de los siete archivos | Verificada; véase auditoría enlazada |
| P1 | perfil por fases, bytes y memoria del proceso | Pendiente de implementación |
| P2 | interfaz numérica, geometría y solución externa; dos Tiers con trabajo | Pendiente de implementación |
| P3 | cuatro variantes fijas y controles intermedios | Pendiente de ejecución |
| P4 | completa/selectiva con registro de capacidad útil | Pendiente de ejecución |
| P5 | informe con costes, fallos, límites y siguiente decisión | Pendiente |

La implementación deberá añadir un contrato numérico versionado, separado de
`TaskSpec` y `exact-arithmetic-v1`, que actualmente aceptan enteros/booleanos y
`sum@1,product@1,lt@1`. No se degradará esa validación para introducir arrays.
Debe añadir operadores `poisson-residual@1`, `patch-factor@1`, `patch-solve@1` y
`patch-combine@1`, payloads tipados e inmutables y un verificador independiente.
Una corrida aceptada requiere además regresión de los protocolos existentes.

Salidas previstas: `report.json`, `manifest.json`, `regression.json`, `summary.md`,
`benchmark.csv`, `history.csv`, arrays del problema/soluciones, listas de parches,
`sources.zip` y `evidence.zip`. El manifiesto incluye hashes de cada salida y las
fuentes exactas, incluso con cambios locales; el evaluador conserva su referencia
separada del proceso ejecutor. Comando canónico:

```powershell
uv run --locked python -m trinity verify-poisson --stage all --output results/poisson_v0_3_run03
```

La carpeta debe ser nueva. `--stage fixed`, otra cantidad de `--repetitions` o
`--skip-regression` permiten depurar y conservar evidencia, pero no cierran v0.3.
El retorno es 0 para una corrida canónica aceptada, 1 para una corrida no aceptada
y 2 para argumentos o registro inválidos. Una excepción de ejecución nunca se
interpreta como éxito.

Auditoría posterior sin repetir las mediciones:

```powershell
uv run --locked python experiments/audit_poisson_v0_3.py results/poisson_v0_3_run03
uv run --locked python experiments/audit_poisson_v0_3.py results/poisson_v0_3_run03 --replay
```

La segunda forma reconstruye las rondas, los certificados y la solución de cada
muestra usando únicamente los archivos conservados.

### Precisiones operativas de la revisión 1

Estas precisiones no cambian malla, método, tolerancias, política ni umbrales:

- `seconds` mide admisión, revalidación, registro geométrico, kernels, auditoría,
  trazas y cierre del solver. `process_seconds` del padre incluye además arranque,
  importaciones, lectura de archivos y exportación del hijo. Ambos se publican.
- El trabajo del evaluador y la compresión final se cronometran aparte. Las fases
  exclusivas usan un solo reloj, y `other` es el tiempo restante del solver:
  bucle, despacho fuera del sobre y supervisión de recursos. Se publica completo.
- Los buzones son colas reales acotadas con despacho serial determinista. Los
  kernels usan SciPy; no se promete paralelismo físico. El registro de estructura
  y sus verificadores se reutilizan desde v0.2; el ejecutor numérico es una clase
  distinta de `TrinityEngine`, cuyo contrato sigue siendo aritmética exacta.
- H suma correcciones y entrega a cada Pi sus índices de salida exclusivos. Cada
  nodo se atribuye a la primera Pi que lo cubre, en orden P1,P2,P3; una porción
  exclusiva puede estar vacía. Los tres Li ejecutan trabajo sobre Si completo.
- Se conserva un calentamiento y un pase adicional con `tracemalloc` por variante;
  ambos quedan fuera de las 180 muestras medidas y etiquetados en el informe.
- El archivo de evidencia contiene, por muestra, un registro de mensajes y
  certificados y blobs inmutables de arrays. El evaluador verifica sus hashes,
  reconstruye sobres/bytes y reproduce todas las rondas desde b para comprobar
  que los certificados corresponden a la tarea real. La solución de referencia
  se archiva en la sección del evaluador y no se entrega al hijo.
- Las solicitudes de Qi cruzan Li→Pi, obtienen decisión y registran la adición
  interior admisible antes de empezar a resolver Ti. Se contabiliza por separado
  el trabajo de cada Li/Qi. Un candidato sin trabajo no prueba capacidad útil.
- Las visitas a no ceros incluyen las del operador global y las matrices locales;
  auditoría y factorizaciones se informan aparte junto a sus tiempos/tamaños.
  Estimaciones de FLOP: Cholesky `m³/3`; dos sustituciones `2m²`, por parche de m nodos.
- Los campos `P0`–`P5` solo pasan a `verified` con todos los controles, la regresión,
  las 180 muestras y estabilidad de fuentes aprobados. Un resultado contrario a
  la hipótesis de ahorro sigue permitiendo ese cierre.

Corrección operativa de la revisión 2: el intérprete hijo anuncia su PID y espera
confirmación antes de admitir el problema. El padre abre y supervisa ese proceso
real, que puede ser distinto del lanzador del entorno virtual en Windows. La
identidad se comprueba contra el PID archivado de la muestra; un plazo agotado
termina el árbol del lanzador y su intérprete. La corrida interrumpida
`results/poisson_v0_3_run01` no se usa para sustituir ni completar muestras de la
revisión 2. Sus 117 ejecuciones completas quedan conservadas con el motivo.

La revisión 3 añade reintentos de E/S acotados a diez segundos en el intercambio
de arranque: Windows/OneDrive puede bloquear transitoriamente un archivo recién
creado. Esto sucede antes de admitir el problema; no altera ni reemplaza una
medición numérica. `results/poisson_v0_3_run02` se interrumpió con 29 ejecuciones
terminadas, siete fallidas por esa lectura, y queda conservada como no aceptada.
La corrida de revisión 3 vuelve a ejecutar la regresión y todas sus muestras.

Se mantiene fuera del alcance aprendizaje, refinamiento de malla, transporte
distribuido, recuperación tras reinicio y generación geométrica general.
La línea cuántica conserva protocolos y criterios propios.

## Fuentes y decisiones

- [Comportamiento v0.1](../references/Trinity_Comportamiento_v0_1.md), §§16.2 y 16.5:
  motivación de Poisson, Schwarz, tres progenitoras y dos Tiers.
- [Arquitectura v0.2](../docs/Trinity_Protocolo_Arquitectura_v0_2.md) y
  [comparación aritmética](architecture_flow_v0_2.md): interfaces y contabilidad previas.
- [Templates for the Solution of Linear Systems, §5.4](https://www.netlib.org/templates/templates.pdf):
  referencia de métodos de descomposición de dominios y Schwarz aditivo.
- [SciPy: CG](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.cg.html):
  contrato SPD y criterio `norm(b-Ax) <= max(rtol*norm(b),atol)` del control convencional.

Las coordenadas, método amortiguado, política, presupuestos y umbrales de esta
versión son elecciones del experimento; las referencias no los imponen ni validan
la utilidad de Trinity.
