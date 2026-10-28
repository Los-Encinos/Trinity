# Contrato experimental SID v0.1

Malla congelada: 16, 64 y 256 operadores; cadena, bifurcación, DAG disperso
(hasta dos predecesores) y denso (todos los predecesores); 0, 1, 10, 50 y 100 %
de fuentes modificadas; cambios locales y distribuidos. Fuera de 0 % se usa
`max(1, ceil(N*p/100))`; se registra el porcentaje efectivo.

Treinta repeticiones medidas por celda y un calentamiento separado por modelo y
celda. Semilla base 2601023; cada muestra registra su semilla. Los tres modelos
reciben el mismo plan, valores iniciales, cambios, operadores, validación, cuota,
manifiesto y salidas (todas las derivadas). Cada muestra comprende dos épocas:
base y actualización. Las fuentes se cambian incrementando su valor entero en 1.

Comparadores: recomposición completa sin consulta de caché; DAG incremental
convencional con SidStore y firmas idénticas; SID con esos mismos contratos y
buzones/rutas Trinity. La estructura SID tiene una hija H existente y estable,
ejecutora de las operaciones. Es un experimento de sobrecoste local con geometría
fija, no de escalabilidad espacial ni de red. Las referencias numéricas se calculan
independientemente fuera de los tres ejecutores.

Se registran corrección, fallos, ejecuciones, reutilizaciones, fuentes cambiadas,
tiempo total, preparación, actualización, planificación/caché, publicación validada,
cierre, máximo de asignaciones Python, mensajes/bytes y pendientes máximos.
Publicación incluye comprobaciones y commit; no se atribuye todo ese tiempo al
validador numérico. Los fallos contienen su causa. El máximo tracemalloc no es RSS.
El tiempo total incluye preparación, referencia independiente y cierre; el conteo
de bytes de evidencia se hace después del intervalo medido. No hay tráfico de red.

Las distribuciones incluyen mediana y percentiles empíricos p05/p95 por celda y
modelo. Son dispersión descriptiva, no intervalos de confianza. Se conservan
también muestras individuales y calentamientos. Una reducción de tamaño o
repeticiones es desarrollo y no cierra P7. No se presupone ventaja de SID.
