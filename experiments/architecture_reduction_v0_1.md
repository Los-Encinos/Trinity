# H5: reducción entera concurrente, protocolo v0.1

Estado: protocolo experimental definido antes de ejecutar sus comparaciones.
No mide aprendizaje, aceleración cuántica ni resolución de problemas generales.

Pregunta: ¿qué coste añade la organización geométrica a una reducción exacta
con los mismos datos y operadores en un proceso local?

- Entradas: enteros 1..N, N en {16,64,256}; referencia N(N+1)/2.
- Comparadores: Trinity con hija regional explícita y actores asyncio;
  grafo clásico con productores y buzón agregador; jerarquía clásica de aridad 4.
- Operador idéntico: adición entera binaria, exactamente N-1 aplicaciones.
- Presupuesto común: N+2 módulos simultáneos, profundidad <=100 y hasta 2N
  mensajes pendientes. Una tarea raíz administra la respuesta de cada modelo.
- Cada caso se ejecuta 30 veces, sin paralelizar las mediciones y rotando el
  orden de los tres modelos entre repeticiones. No se descartan observaciones.
- El tiempo total incluye preparación, validación geométrica cuando existe,
  ejecución y cierre. Se separa el tiempo de geometría/estructura. La memoria
  es el pico de asignaciones Python observado por tracemalloc, no RSS del sistema.
- Se registran mensajes realmente enviados, operadores, pico de módulos de
  trabajo activos, tiempo, memoria, respuesta y errores por ejecución.
- Correctitud: resultado exacto, N-1 sumas, presupuestos respetados y ninguna
  tarea asyncio pendiente. Un fallo invalida el caso y se conserva en la tabla.
- Informar mínimo, mediana, máximo y percentiles 5/95 de las 30 observaciones.
  Son cuantiles empíricos, no intervalos de confianza.

Hipótesis nula operativa: no se establece mejora de Trinity sobre los comparadores.
No se usa una prueba de tiempo como umbral funcional ni se infiere ventaja por
una diferencia aislada. Una ventaja científica exigiría otro protocolo con tarea
representativa, incertidumbre y controles adicionales. La jerarquía no implementa
Schwarz ni Poisson: es un comparador clásico de coordinación para esta reducción.

Los comandos con parámetros distintos de la malla/repeticiones anteriores se
etiquetan como ejecuciones personalizadas y no cierran H5 canónico.
