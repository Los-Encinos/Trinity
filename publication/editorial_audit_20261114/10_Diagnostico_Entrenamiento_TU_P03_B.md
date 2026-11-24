# Diagnóstico del entrenamiento en TU-P03-B

Auditoría posterior del corte histórico, 2026-11-15. Alcance: cuatro candidatos, familia additive. [Cálculos e insumos con SHA-256](verificaciones/diagnostico_p03b.json); [script reproducible](verificaciones/diagnostico_p03b.py).

## Conclusión

Usar optimizadores distintos es legítimo al comparar sistemas de aprendizaje completos. La diferencia de optimizadores, por sí sola, no invalida el resultado ni demuestra una ventaja metodológica indebida. Aquí existe evidencia más específica: el baseline lineal quedó insuficientemente ajustado bajo su receta de entrenamiento. Cambiar únicamente su optimizador a Adam, manteniendo datos, objetivo, inicialización cero, tasa y 100 actualizaciones, reduce el regret por debajo del QCD histórico en los escenarios conservados. Por tanto, la gran brecha original no acredita mayor capacidad expresiva de QCD.

Esto identifica una explicación suficiente para eliminar la brecha en este diagnóstico, sin asignar un porcentaje causal universal a arquitectura, optimización o selección. Los nuevos números son exploratorios: el problema y el resultado histórico ya eran conocidos cuando se eligió el diagnóstico.

## Qué fue igual y qué fue distinto

Se comprobaron los archivos históricos de `main/source_snapshot`: `training.py`, `policies.py`, `selection.py` y `audit.py` coinciden byte a byte con los usados por el script. Los parámetros ganadores de QCD y los parámetros lineales históricos se reprodujeron numéricamente.

| Aspecto | QCD | Baseline llamado linear |
|---|---|---|
| Entrada y etiquetas | 256 ejemplos de entrenamiento y 64 de validación; dos variables | Exactamente los mismos |
| Objetivo de entrenamiento | Brier sobre etiquetas Bernoulli | El mismo Brier |
| Función | Modelo contextual de tres ramas, pesos y fases; 12 parámetros | Regresión logística con intercepto; 3 parámetros |
| Optimizador | Adam, batch completo, β₁=0.9, β₂=0.999, ε=10⁻⁸ | Descenso de gradiente ordinario, batch completo |
| Tasa y pasos | 0.03; 100 actualizaciones por inicialización | 0.03; 100 actualizaciones hasta el último estado evaluado |
| Inicialización | Tres: logits aleatorios N(0,0.1), fases inicialmente cero | Una: todos los parámetros cero |
| Selección por validación | Pasos 0,10,…,100 en cada inicialización; después el mejor de tres | Pasos 0,1,…,100 |
| Modelo usado en main | Congelado desde el piloto | Congelado desde el piloto |

El nombre de configuración `family="xor"` en QCD elige el codificador de dos variables y estados de rama constantes; no cambia los datos additive a XOR. Ningún modelo se entrenó con recompensas o probabilidades verdaderas del test. Ambos predicen probabilidades; la selección posterior maximiza `p̂·recompensa − coste` dentro del mismo soporte válido.

No hay una necesidad arquitectónica que obligue al lineal a usar descenso ordinario: su gradiente admite Adam, como verifica el diagnóstico. Tampoco la tasa nominal 0.03 implica pasos comparables. En el primer paso, las pendientes lineales cambian aproximadamente `(0.001985, −0.000626)` con descenso ordinario y `(0.030000, −0.030000)` con Adam desde cero, por la normalización adaptativa.

Las tres trayectorias QCD suman 300 actualizaciones aplicadas frente a 100 estados actualizados evaluados del lineal. El código calcula además gradientes en los estados finales: 303 evaluaciones de gradiente QCD y 101 lineales; la actualización lineal posterior al estado 100 no se evalúa ni se devuelve. QCD consulta 33 checkpoints de validación y el lineal 101. No todos los aspectos de selección favorecieron a QCD. Estos recuentos no equivalen a tiempo ni coste computacional igualado; el diagnóstico no mide tiempos de entrenamiento.

## Evidencia de ajuste insuficiente y efecto de los reinicios

El generador es `sigmoid(1.5·x₁ − 0.8·x₂)`. La familia lineal contiene exactamente esa función con parámetros `(0,1.5,−0.8)`; que la contenga no garantiza recuperarla con 256 etiquetas ruidosas.

El ajuste histórico produjo `(0.000236, 0.186489, −0.059346)`: probabilidades comprimidas alrededor de 0.5. La validación bajó de 0.250000 a 0.235512 y seguía bajando en cada paso entre 95 y 100. La norma del gradiente de entrenamiento en el parámetro seleccionado era 0.061084. En conjunto con los controles posteriores, esto respalda ajuste insuficiente bajo ese presupuesto, sin afirmar un teorema de convergencia.

| Inicialización QCD reproducida | Paso seleccionado | Brier validación | Regret histórico reevaluado |
|---|---:|---:|---:|
| 0 | 30 | 0.183219 | 0.027808 |
| 1 | 30 | 0.183200 | 0.029686 |
| 2, ganadora por validación | 30 | 0.183133 | 0.031105 |

El mejor de tres sí tuvo mayor oportunidad de búsqueda, pero su ganancia de validación frente al primer reinicio fue apenas 0.00008633. El ganador no tuvo el menor regret en los escenarios históricos. Por ello, los reinicios no explican la gran ventaja observada; tampoco se debe seleccionar retrospectivamente el reinicio de menor regret.

## Diagnóstico controlado posterior

Se hicieron dos intervenciones, fijadas antes de ejecutar esta evaluación adicional: (a) Adam desde cero durante 100 actualizaciones con la misma tasa 0.03, Brier, datos y selección por validación en cada paso; (b) conservar descenso ordinario y ampliar el máximo a 10000 actualizaciones, seleccionando por validación. No se usó el test para seleccionar parámetros ni checkpoints. El segundo control aumenta deliberadamente el presupuesto y no representa igualdad de coste.

| Modelo | Paso seleccionado | Brier validación | Regret medio por episodio | MSE frente a probabilidad verdadera |
|---|---:|---:|---:|---:|
| QCD histórico | 30, reinicio 2 | 0.183133 | 0.031105 | 0.001301 |
| Lineal histórico, descenso ordinario | 100 | 0.235512 | 0.935216 | 0.033863 |
| Softmax histórico, temperatura 0.5 | Lineal congelado + calibración | 0.222831 | 0.589777 | 0.024611 |
| Lineal Adam, diagnóstico | 100 | 0.185424 | 0.013979 | 0.000822 |
| Lineal descenso ampliado, diagnóstico | 3021 | 0.183299 | 0.022319 | 0.000933 |

Los parámetros lineales seleccionados fueron `(-0.002773,1.737959,−0.722307)` con Adam y `(0.001987,1.676773,−0.631878)` con descenso ampliado. Ambos recuperan una escala de predicción mucho más próxima al generador. El softmax histórico solo divide los logits lineales por una temperatura elegida entre 0.5, 1 y 2: puede duplicar como máximo las pendientes y no corrige la dirección relativa de los coeficientes; no resuelve el ajuste insuficiente observado.

El efecto sobre decisiones tiene un mecanismo concreto: al usar probabilidades en `p̂·recompensa − coste`, comprimirlas altera el equilibrio entre recompensa y coste, aunque se conserve parte del orden entre probabilidades. El acuerdo con la acción oráculo pasa de 64.67% en el lineal histórico a 95.90% con Adam; QCD obtiene 93.30%. Además, Brier de validación y regret evalúan objetivos diferentes: QCD tiene menor Brier de validación que el lineal Adam, aunque este último logra menor regret histórico.

La reevaluación usa las 30 instancias medidas, una sola vez por modelo, con 100 episodios cada una; excluye warmups. Reproduce las medias publicadas de QCD y linear. Las tres repeticiones temporales no son nuevas muestras de calidad. Todos los escenarios comparten un único dataset de entrenamiento y un único modelo congelado por control: las 30 instancias no estiman variabilidad entre entrenamientos.

## Interpretación científica y acción editorial

Se mantiene el hecho histórico: **el sistema QCD con su receta de entrenamiento superó al sistema lineal con la receta ejecutada**. No se mantiene como inferencia respaldada que la brecha revele una limitación expresiva lineal, una ventaja de representación coherente o superioridad frente a un lineal ajustado adecuadamente. El ejecutor escalar conserva exactamente la calidad de QCD.

La formulación precisa es: «En TU-P03-B additive, QCD superó al baseline logístico bajo las recetas históricas. La auditoría detectó ajuste insuficiente del baseline: un diagnóstico posterior que sustituyó su descenso ordinario por Adam, manteniendo datos y 100 actualizaciones, eliminó e invirtió la diferencia de regret en los escenarios conservados. El contraste histórico evalúa sistemas completos y no identifica un beneficio exclusivo de la arquitectura».

Para una afirmación nueva de superioridad, haría falta una comparación prospectiva que permita optimizadores adecuados a cada modelo, declare presupuestos y reglas de selección, use varios datasets de entrenamiento y reserve nuevos escenarios de evaluación. No es necesario imponer el mismo optimizador; sí dar a cada baseline una oportunidad de ajuste defendible. El diagnóstico actual no reemplaza las filas históricas, sus IC ni sus p-valores, y no hereda su carácter confirmatorio o sus ajustes de multiplicidad.
