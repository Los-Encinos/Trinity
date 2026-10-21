# Contrato de optimización v0.5 y autonomía v0.6

Las fuentes y evidencias v0.4 permanecen intactas. Ningún resultado de una
exploración piloto acredita la aceptación de una corrida canónica.

## Etapa 1: equivalencia estricta

OptimizedRegionalPCG conserva el orden de divisiones, reducciones, comprobaciones
regionales (rtol=1e-13, atol=1e-300), rutas y hashes de RegionalPCG. Sus caches son
privadas de un contrato de operador y problema. Por defecto se toman vistas de
solo lectura y se comprueban las huellas al comenzar y terminar: una modificación
invalida el cache y se rechaza. `copy_problem=True` crea una copia privada optativa.
Los buffers temporales se comparten exclusivamente entre callbacks seriales;
los mensajes emitidos poseen bytes inmutables antes de reutilizar esos buffers.
La instrumentación interna desglosa serialización/copia, finitud, hashing de
payload, cadena, estado y certificados. Es un desglose secundario: no se suma
otra vez a las fases exclusivas ni se sustrae del tiempo completo.

Se comparan B-T/O-T fija, completa y selectiva en los siete casos de v0.4. Los
controles HG también tienen pruebas de equivalencia estricta de implementación.
El objetivo de utilidad es tiempo <=0.90 y memoria <=1.05 en 31³ y 63³. Aprobar
la equivalencia no implica cumplir ese objetivo.

## Etapa 2: autonomía numérica clásica

Cada mundo posee una matriz local principal, factores/transferencias privados,
rhs y frontera versionada. WorldSolver.solve recibe rhs, BoundaryState, tolerancia
y SolveBudget; devuelve WorldResult inmutable con residuo verdadero, iteraciones,
estado y digest de evidencia. La referencia externa nunca entra en su contrato.
Los caches tienen duración de instancia. Un hash acredita integridad/replay,
no constituye una prueba matemática de convergencia.

La descomposición es Schwarz aditiva con pesos simétricos 1/sqrt(multiplicidad).
La primera región por identidad es propietaria de cada punto compartido; los
puntos sin región pertenecen a la envolvente. Se mantiene una contribución
diagonal para esos puntos. Se validan primero solucionadores directos en 7³ y
15³. Después se activa el método local multinivel en todos los tamaños.

El ciclo tiene dos suavizados Jacobi antes y después, omega igual al inverso de
la cota por suma absoluta de filas de D^-1 A, agregados espaciales disjuntos
(hasta siete por eje), prolongación constante normalizada, restricción transpuesta
y operador de Galerkin. Los agregados vacíos se eliminan: quedan <=343 incógnitas
gruesas y columnas independientes. La resolución gruesa es directa y certificada.
Los niveles numéricos no son Tiers arquitectónicos.

FGMRES derecho, reinicio 20, dos pasadas MGS, máximo 2.000 iteraciones y tolerancia
global interna 5e-13. El primer piloto mostró que 5e-11 no garantizaba el error
externo en los casos conductores; se endureció uniformemente el criterio antes
de las mediciones canónicas, sin introducir la referencia en el motor.
Se comprueba el residuo verdadero cada diez iteraciones,
al reiniciar y antes de aceptar. Las tolerancias locales constan en el resultado;
el método admite resolución local inexacta mediante su contrato explícito:
1e-11 para los solucionadores directos y 0.5 para los multinivel. Este último
exige reducir al menos a la mitad el residuo local por aplicación y evita resolver
con precisión final un subproblema usado como precondicionador. Nunca
se relajan el residuo global <=1e-10 ni el error externo <=1e-8.

Los vectores de Krylov quedan particionados en sus propietarios; la envolvente
recibe escalares para reducciones. Las filas del operador intercambian sus datos
de frontera mediante permisos explícitos. H suma contribuciones autorizadas,
devuelve REGIONAL_RESULT a Pi y Pi reporta WORLD_RESULT a E. Li responde a Pi
en su mundo inmediato. La matriz fina no se densifica. La responsabilidad de H
es explícita y distinta del volumen de su bola. La salida fina se reúne al cerrar.

La capacidad completa crea desde el inicio una semilla interior por Li: dos
progenitoras con centros c ± r/4 e_z y radio r/3, y una hija central de radio r/24.
Se añade una corrección Schwarz local real: resolución directa hasta 343 puntos
y multinivel por encima, para acotar relleno y memoria. Las tolerancias respectivas
son 1e-11 y 0.5, verificadas con residuos verdaderos y FGMRES flexible.
La semilla tiene un mundo propio en Tier 3, hija de generación 1 y progenitoras
de generación 0. Cada hija suma, reparte por propiedad única y devuelve resultados
a las progenitoras, que responden a Li. Los módulos existentes no se mueven.
Cada expansión se prepara en un registro candidato y se confirma tras validar
geometría y responsabilidad numérica. Máximo 32 módulos, Tier 3 y una expansión
por mundo. Si falta presupuesto se continúa sin esa capacidad, registrando la
denegación. La reutilización no crea módulos duplicados.

La política selectiva observa en cada región tres ventanas consecutivas de diez iteraciones
con ratio de residuos >=0.9 y residuo >1e-8. Solo entonces solicita expansión.
Solo solicita expansión la región cuyo residuo verdadero no progresa. Las políticas
fija, completa y selectiva tienen controles externos con el mismo
operador, tolerancias, pesos, semillas y política. El control plano es una
ablación del transporte; no representa una transformación de Trinity.

## Casos y metodología

Siete casos originales: uniformes 7³,15³,31³,63³; inclusión aislante 15³ y 31³;
inclusión conductora 31³. Dos casos adicionales predefinidos: 31³ con inclusión
centrada en (0.1,-0.05,0.05), radio 0.2 y contraste 1e-4 o 1e4. En los reservados
la solución manufacturada es sin(pi*x) sin(2*pi*y) sin(3*pi*z). En todos b=A u*.
Estos casos se fijaron antes del piloto y también se usaron para detectar fallos
de precisión; no son una validación estadística independiente de una clase general.
No se garantiza que produzcan estancamiento.

Cada configuración canónica tiene 30 muestras, un calentamiento y un perfil,
siempre en procesos nuevos. Orden rotado y alternado. Un hilo numérico, 512 MiB
de RSS máximo del proceso y 300 s, supervisados externamente en Windows con PID
y token de admisión. Se conservan fallos; nunca se reemplazan por muestras exitosas.

Tiempo completo del solver incluye preparación, factores, cálculo, comunicación,
certificación, trazas y cierre. process_seconds conserva además arranque y
exportación. Las fases son exclusivas; no se suman medianas para obtener totales.
Los bytes incluyen cabeceras y payload por salto lógico; no son tráfico de red.
Se registran actualizaciones, visitas a operadores/transferencias/factores,
iteraciones locales, factorizaciones, reducciones, mensajes, memoria y activaciones.
Las visitas no son FLOPs ni incluyen automáticamente el coste de construir factores.

El auditor verifica hashes, fuentes estables, todos los resultados frente a la
referencia y un stencil independiente, y cada muestra contra un replay de su
configuración. En parejas B/O exige igualdad binaria, trabajo, comunicación y
ledger; en parejas R/C exige igualdad binaria y trabajo. p05/p95 son dispersión,
no intervalos de confianza. La aceptación derivada no reescribe el manifiesto bruto.

Ventaja arquitectónica: >=10% de mejora total en dos mallas consecutivas, memoria
<=1.05, precisión mantenida y menor trabajo o comunicación total que el control
equivalente. Se informan por separado beneficios de método y de implementación.
Sin ventaja también se cierra el experimento. No se extrapola a transporte
distribuido, aprendizaje, paralelismo, generación geométrica general ni hipótesis
cuánticas.

## Ejecución

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
uv run --locked python experiments/run_trinity_optimization.py --stage all --output results/trinity_optimization_run01
uv run --locked python experiments/run_trinity_optimization.py --audit results/trinity_optimization_run01
```

Las carpetas deben ser nuevas. `--pilot` ejecuta una muestra por configuración y
no permite aceptación canónica. La regresión incluye contratos, alteraciones,
revisiones obsoletas, cancelación, presupuesto y ausencia de mensajes pendientes.
