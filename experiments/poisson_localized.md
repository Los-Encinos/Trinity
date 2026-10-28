# Poisson con barras conductoras localizadas

Caso exploratorio `localized-bars-v1`, malla 31³, Dirichlet homogéneo en el cubo
[-0.5,0.5]³. Se resuelve -div(k grad u)=b por diferencias finitas, con promedio
armónico en las caras. k=10⁴ en la intersección de la esfera de centro
(-0.25,0,0), radio 0.25, con barras paralelas a x: los índices enteros base cero
de y y z cumplen ambos índice módulo 4 < 2. Fuera de esa intersección k=1.
Es una definición de malla fija, no una familia usada para demostrar escalabilidad.
La matriz es simétrica definida positiva: pesos de cara positivos y borde Dirichlet.

La solución manufacturada es sin(pi X) sin(2 pi Y) sin(3 pi Z), con X,Y,Z en
[0,1]; b=A u*. Solo el supervisor recibe la referencia para comprobar el error.
El solver recibe A y b. Un stencil independiente de la construcción CSR comprueba
también el residuo, incluidos los bordes.

## Selección y alcance

La selección fue exploratoria, después de probar inclusiones esféricas a la
izquierda, centro (-0.25,0,0): en 15³ radios 0.12/0.2, y en 31³ radios 0.2/0.3,
contrastes 10⁴,10⁻⁴,10⁶,10⁻⁶ (16 candidatos). Ninguno produjo elegibilidad; el
de 31³, radio 0.2 y contraste 10⁶ falló el certificado grueso. Después se probaron
cinco campos en 31³: cáscara aislante, barras conductoras, islas conductoras,
campo binario aleatorio y pared aislante. Solo las barras produjeron elegibilidad
en esa búsqueda. Esta descripción registra la selección original y no pretende
convertirla en una validación independiente. La evidencia conservada abajo
corresponde a la comparación del caso seleccionado, no a los candidatos descartados.

No se modifica el detector: cuatro observaciones reales, separadas diez
iteraciones, con tres cocientes consecutivos >=0.9 y residuos posteriores >1e-8.
Los residuos regionales usan propiedad única y denominador ||b_región||₂
(con el fallback global del solver). La detección refleja esa normalización y el
acoplamiento global: no identifica automáticamente la ubicación de las barras.
La primera activación debe reproducir exactamente la trayectoria fija previa.
El test de integración ejecuta la PDE sin inyectar observaciones ni forzar activaciones.

## Comparación

Fija, completa y selectiva usan los mismos A,b, valor inicial cero, FGMRES flexible
con reinicio 20, bloques regionales, pesos, método multilevel y kernels de semillas.
Tolerancias: exterior 5e-13, mundos regionales 0.5; semillas directas 1e-11 o
multilevel 0.5 según su tamaño. Aceptación externa: residuo <=1e-10 y error <=1e-8.
Presupuesto común: 2000 iteraciones exteriores, 300 s, RSS del proceso <=512 MiB,
32 módulos y Tier máximo 3. Los límites temporales y RSS se supervisan en procesos
nuevos con el mecanismo existente de PID/token. El coste de crear semillas se incluye.

Cada política tiene además un control plano C con exactamente el mismo trabajo
numérico; se exige solución binaria, contadores de trabajo, activaciones e historias
idénticos a su ejecución regional R. Entre políticas cambia la capacidad y por ello
se mide el trabajo consumido: no se afirma igualdad de visitas realizadas ni FLOPs.
`weighted_visits` es el contador existente, que incluye visitas y actualizaciones,
no mide FLOPs ni todo el coste de las factorizaciones. Se guardan los contadores
desglosados, comunicación lógica, memoria, fases y tiempos completos.

Una repetición de calentamiento, tres medidas por configuración, orden rotado e
invertido, y un replay en proceso nuevo para cada configuración: 30 intentos en
total. La comparación temporal es descriptiva, sin intervalos de confianza ni
criterio de aceptación de ventaja arquitectónica. Se exige repetir las soluciones,
trabajo, historias, activaciones, ledger y comunicación entre procesos. Los fallos se conservan y no se
sustituyen; si falla la validación, no se sella un resultado verificado.

## Reproducción

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
uv run --locked python experiments/run_poisson_localized.py --output output/poisson-localized-new
uv run --locked python experiments/run_poisson_localized.py --verify output/poisson-localized-new
uv run --locked pytest tests/test_poisson_localized.py
```

El directorio de salida debe ser nuevo. Se conservan entradas, referencias,
soluciones, muestras completas, trazas y supervisión por intento, resumen,
entorno y versiones, fuentes ZIP y hashes SHA-256. `--verify` comprueba hashes,
integridad del snapshot, cobertura de intentos, equivalencia, repetición y
precisión; una nueva ejecución reproduce además el cálculo. Los hashes detectan
alteraciones accidentales, no son una firma de autenticidad.

Este caso permite medir activación nativa y costes de las tres políticas en una
sola PDE elegida exploratoriamente. No demuestra superioridad general, localización
óptima, ventaja distribuida, aprendizaje ni efectos cuánticos.
