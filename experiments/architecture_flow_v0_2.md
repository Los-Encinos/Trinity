# Comparación prerregistrada de flujos aritméticos v0.2

Pregunta: ¿qué costes tienen tres organizaciones locales para el mismo DAG exacto?
No se plantea como hipótesis una ventaja de Trinity ni transferencia cuántica.

Entradas: enteros 1..N para N=16,64,256. Operaciones: productos por parejas,
suma de esos productos y comparación del total con N³. La salida es booleana;
se verifican además todos los valores intermedios mediante una referencia externa.
El SHA-256 del mismo TaskSpec debe coincidir en los tres modelos.

Modelos: Trinity usa módulos y coordinadora regional con geometría explícita;
grafo convencional usa un trabajador central; jerarquía usa cuatro ramas
gestor/trabajador. Todos ejecutan las mismas versiones de suma, producto y menor
que, con los mismos certificados y verificador independiente. Los tres usan
asyncio real, colas acotadas y el mismo presupuesto máximo de 1.024 módulos,
Tier 100 y 1.024 mensajes pendientes. No tienen que consumir el mismo número
de módulos: esa diferencia es una métrica. La geometría del comparador clásico
cuesta cero y se declara, no se simula como un gasto ficticio.

Treinta repeticiones por tamaño/modelo, 270 mediciones. El orden de los modelos
rota entre repeticiones. Los tiempos incluyen configuración, cómputo, validación,
recolección de trazas y cierre. La compactación/exportación posterior del archivo
de evidencia queda fuera. Cada arquitectura conserva su traza propia; su volumen
y coste de instrumentación forman parte de la medición y deben considerarse al
interpretar la diferencia temporal. Son distribuciones empíricas (mediana, p05,
p95, mínimo y máximo), no intervalos de confianza ni criterios funcionales.

Se registran tiempo, memoria Python con tracemalloc (no RSS), mensajes efectivamente
admitidos en colas, máximo de pendientes, módulos, llamadas a operadores,
nacimientos, reutilizaciones, coste geométrico, resultado, certificados y tareas
pendientes. Una medición falla por respuesta/intermedios incorrectos, error de
validación, presupuesto excedido o recursos no liberados; nunca por ser lenta
dentro de su límite de ejecución de 30 segundos.

La malla personalizada sirve para depuración y no cierra la comparación canónica.
Las conclusiones se limitan a estos flujos, políticas, tamaños y equipo; se conservan
también resultados desfavorables.
