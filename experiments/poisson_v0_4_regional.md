# Trinity v0.4: revisión regional dispersa, contrato antes del piloto

Este protocolo concreta el barrido posterior de [v0.4](poisson_v0_4.md).
La nueva revisión cambia los kernels de v0.3: no se comparan directamente sus
tiempos. El piloto se conserva separado y no cuenta como confirmación.

## Operador, geometría y capacidad

Malla uniforme: 7³, 15³, 31³, 63³, cubo interior de v0.3, frontera Dirichlet cero.
La solución manufacturada conserva su fórmula; únicamente el evaluador la recibe.
A,b son CSR y un vector. El ejecutor no abre el archivo de referencia.
Una segunda familia en 15³ y 31³ usa difusión 1e-4 dentro de la bola central de
radio .2 y 1 fuera, medias armónicas en las caras. Esto añade un caso de contraste
real, sin pausas, errores ni residuos congelados. El stencil externo se construye
independientemente de la matriz CSR. Tolerancias: residuo relativo <=1e-10,
error relativo <=1e-8. PCG usa margen interno 5e-11, máximo 2000 iteraciones.

Tras el piloto01 se añade un séptimo caso: inclusión central **1e4** en 31³.
La exploración conservada en `artifacts/poisson_v0_4_stagnation_exploration.json`
probó tres heterogeneidades para encontrar estancamiento nativo de PCG: bola
conductora, pared aislante y canal conductor. Solo la primera habilitó el criterio.
Se selecciona para estudiar activación, antes de medir su comparación regional;
no por una ventaja observada. Sus repeticiones validan costes de ese caso concreto,
no generalización a una clase independiente de problemas. El caso de baja
conductividad se conserva como control negativo.

Se conserva el registro estructural E/P1..3/H/L1..3 de v0.3, geometría admisible
y dos Tiers. Cada hoja procesa puntos en su bola de radio .627. Las contribuciones
diagonales se ponderan por multiplicidad y suman en orden L1,L2,L3; la envolvente
atiende puntos no cubiertos a escalas mayores. H coordina, su pequeña bola no
representa todo el dominio. La cooperación solapada implementa un precondicionador
diagonal, SPD: esto mide organización con kernels baratos, no Schwarz exacto.
No hay factor fino denso ni submatrices locales crecientes.

Capacidad candidata: corrección gruesa **global en la envolvente**, no una nueva
bola hija. P es interpolación trilineal a 7³, Ac=PᵀAP, factorización LU dispersa
determinista. M⁻¹=D⁻¹+P Ac⁻¹Pᵀ es SPD. Crear la capacidad requiere construir P,
Ac y su factor; esos tiempos y memoria se incluyen. No se atribuye su utilidad a
una propiedad exclusiva de Trinity: el hipergrafo dispone de la misma capacidad.
Esta revisión prueba activación de un operador; no demuestra crecimiento de actores
regionales. El trabajo útil candidato es la corrección gruesa efectivamente aplicada.

## Controles y garantías

| Modelo | Organización | Capacidad | Garantías durante ejecución |
| --- | --- | --- | --- |
| HG-fixed | plana, E→L→H→E | ninguna | completas |
| T-fixed | E→P→L→P→H→E | ninguna | completas |
| HG-full | plana | desde inicio | completas |
| T-full | recursiva | desde inicio | completas |
| T-selective | recursiva | por estancamiento | completas |
| T-final | recursiva | ninguna | evaluación final |

La comparación HG/T con igual capacidad aísla organización. El cambio de método
full/fixed se informa aparte. T-final es una ablación de garantías y no puede
declararse superior a HG con auditoría completa. Los CG prácticos preparatorios
no tienen certificación por operación; sus tiempos también se mantienen aparte.

Estancamiento nativo: cada diez iteraciones se recalcula b-Au. Tres cocientes
consecutivos >=.9 y residuo >1e-8 habilitan capacidad. Se usa únicamente ese
historial; se activa una sola vez y se reinicia PCG para conservar su validez al
cambiar M. Se registra el episodio que disparó la activación, aunque luego mejore.
Sin episodio nativo no se afirmará que selectiva fue probada bajo estancamiento.

## Instrumentación y evidencia

Relojes exclusivos de pared y CPU: setup, numérico (incluye transferencias gruesas,
factores y reducciones), coordinación (colas/permisos/copias/agregación de mensajes),
certificación (validación de contribuciones, residuo grueso y hashes de mensajes),
traza (historial/hashes de estado), validación final. El resto queda como other.
Encolado y callbacks son seriales y deterministas; no representan red física.
Los bytes son serialización lógica realmente construida; no son tráfico de red.
Las transferencias gruesas son trabajo numérico centralizado, no mensajes ficticios.

Cada mensaje incluye revisión/secuencia/ruta/tipo, payload inmutable y permisos.
Cola máxima 32. Las certificaciones regionales verifican la ecuación diagonal;
las gruesas verifican Ac z=rc. La validación final siempre usa stencil independiente.
Se publica cadena hash por ronda y hash de estado. No se guardan todos los payloads:
el replay reconstruye cada operación desde A,b y contrasta todos los hashes.
Tras medir el piloto01, los reenvíos locales reutilizan buffers inmutables y su
digest validado. Cada payload nuevo se verifica una vez; cada sobre se enlaza a
su digest en cada ruta. Los bytes lógicos cuentan el payload en cada enlace,
aunque el proceso serial comparta su almacenamiento. No se miden copias físicas
de red. La comparación confirmatoria utiliza esta política en ambos controles.
Las fuentes y entradas quedan archivadas. Replay exacto exige el mismo entorno
numérico; no se postula igualdad binaria entre plataformas distintas.

Trabajo: actualizaciones regionales, visitas de operador fino, transferencias P/Pᵀ,
visitas Krylov (9N por iteración, proxy explícito), solves y factorizaciones gruesas,
reducciones globales. weighted_visits suma esas cuatro clases de visitas, sin
pretender equivalencia en FLOPs o coste físico: no cuenta relleno/solve LU ni
certificación. Toda conclusión de trabajo debe revisar también esos contadores.

## Ejecución y cierre

Piloto01: 31³ uniforme/contraste y 63³ uniforme, una corrida por control, conservada.
Piloto02: 31³ uniforme/inclusión conductora y 63³ uniforme, después de la revisión
de buffers y supervisión. Ambas revisiones mantienen archivos de fuentes propios.
Si revela un fallo, se corrige y se conserva; el barrido confirmatorio solo empieza
tras fijar fuentes, pruebas y contrato. No se eligen mallas tras observar ventaja.
El inicio de `regional_run01` se interrumpió tras 22 calentamientos completos:
los identificadores de actores usaban origen cero y los del registro origen uno.
Se conserva con `interruption.json`, sin mediciones confirmatorias aceptadas.
La revisión final exige igualdad exacta entre actores y módulos geométricos y
prueba el alcance espacial de cada hoja en las cuatro mallas. `regional_run02`
es el intento confirmatorio posterior a esa corrección.
Confirmación: siete casos por seis modelos, 30 repeticiones, orden rotativo, un
calentamiento y un perfil separado (perfil con los mismos contadores y memoria
del SO, sin instrumentación de asignaciones Python). Un proceso nuevo por intento,
un hilo, límite 512 MiB/300 s incluyendo arranque. Se supervisa el PID real.
Un fallo no se reemplaza por una corrida favorable.

La utilidad de recursión requiere >=10% menos tiempo canónico, memoria <=1.05 del
control plano, misma capacidad y garantías, y reducción de trabajo o bytes totales
en dos tamaños consecutivos; reportar cocientes emparejados y p05/p95. Una reducción
solo de mensajes a raíz no basta. La ausencia de ventaja también cierra el estudio.
La corrección exige todas las salidas bajo tolerancias. Los fallos presupuestarios
se conservan y delimitan el dominio validado; no se declara resuelta una malla fallida.
El replay reconstruye una vez cada par caso/modelo determinista y compara la
salida y el ledger completo de **cada** muestra contra esa reconstrucción; no
repite 32 veces operaciones idénticas si ya verificó igualdad de sus hashes.
El cierre requiere revisión de hashes, replay y pruebas, y separa: corrección,
utilidad numérica de capacidad, utilidad de activación y utilidad de recursión.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
uv run --locked python experiments/run_poisson_scaling.py --output results/poisson_v0_4_regional_pilot01 --pilot
uv run --locked python experiments/run_poisson_scaling.py --output results/poisson_v0_4_regional_run02
uv run --locked python experiments/run_poisson_scaling.py --replay results/poisson_v0_4_regional_run02 --every
```
