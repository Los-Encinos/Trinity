# Contrato experimental SID + CRC v0.2

La malla CRC es independiente de la malla histórica SID v0.1. No se presenta una
malla CRC como sustitución del cierre SID canónico de 16/64/256, cuatro DAG,
cinco porcentajes, dos localidades y treinta repeticiones.

## Malla CRC congelada

- DAG de 16/64/256 operaciones, familias `fork` y `sparse`, un ejecutor regional
  existente. Dos épocas por muestra; la segunda cambia la mitad inicial de las
  fuentes. Es un control sin correspondencia espacial natural ni beneficio
  geométrico esperado por cambiar la representación.
- Poisson 3³/5³/7³: seis soluciones privadas de un Laplaciano discreto, matriz
  idéntica por perfil, RHS manufacturados sin solución de referencia dentro del
  ejecutor. Segunda época cambia realmente tres RHS. Se certifica residuo relativo
  <=1e-10. Capacidades 1/2/4 hasta la CPU disponible, un hilo BLAS por trabajador.
- Modelos `full`, `sid`, `fifo`, `adaptive`, `crc`, `graph`. Todos usan los mismos
  operadores, validador, fuente, demanda y cuota. Solo `full` deshabilita reutilización.
  `adaptive` no construye el campo geométrico. `graph` usa afinidad compilada de K.
- Un calentamiento y treinta muestras por celda y modelo; orden de modelos rotado.
  Semilla 2601028 + 1000*tamaño + repetición; calentamiento separado.

Se conservan muestras individuales, errores y cuantiles empíricos p05/mediana/p95.
Tiempo total incluye preparación, cómputo, verificación independiente, conteo de
bytes y cierre. CPU acumulada y suma de intervalos de cómputo pueden solaparse:
no son una partición aditiva del tiempo de pared. `process_memory` conserva el
pico RSS del proceso durante su vida, no un pico incremental aislado por muestra;
no se atribuye esa medida al CRC ni se compara como memoria incremental.

Los datos temporales no se usan para escoger pesos del campo en este conjunto.
Las políticas no se promueven automáticamente. Una recomendación requiere dos
sesiones independientes, controles pertinentes, corrección y ahorro neto incluido
el coste de coordinación. Una mejora frente a FIFO no demuestra aporte geométrico.

## Adaptación

La admisión CRC se prueba con estimaciones sintéticas explícitas, incluyendo
rechazo tras una sola observación y rollback ante fallo de activación. No es
evidencia de rentabilidad del estimador.

La etapa `adaptation` ejecuta además el caso `localized-bars` 31³ existente:
fija/completa/selectiva con sus tres controles planos, treinta muestras,
calentamiento y replay en procesos nuevos. Mantiene operadores, tolerancias y
presupuestos del contrato `poisson_localized.md`. El verificador independiente
comprueba stencil, error, residuo, trabajo equivalente y trazas. Se conserva el
resultado negativo de la selectiva como resultado válido del experimento.

## Desarrollo y cierre

`--sizes`, `--numeric-sizes` y `--repetitions` reducidos son desarrollo.
`--skip-regression` nunca acepta la corrida. `--skip-native` impide cerrar
`adaptation` o `all`. `progress.jsonl` conserva muestras completadas durante la
ejecución; una interrupción no equivale a cierre canónico.

El registro comprueba identidad de ambas propuestas y estabilidad de fuentes.
Un error de exportación, regresión, comparación o hash conserva el fallo y deja
`accepted=false`. `advantage_observed=null` significa que no se ha establecido
superioridad; no significa que se haya demostrado equivalencia o ausencia de valor.

Para ejecutar el programa completo en serie:

```powershell
uv run --locked python experiments/run_sid_crc_program.py --output results/sid_crc_program_run01
```

El programa verifica comportamiento CRC y regresión; después ejecuta la malla
SID v0.1 completa y por último CRC `all`, incluida la PDE nativa. `program.json`
indica etapa, PID y cierre; los subdirectorios contienen `progress.jsonl` con
muestras reales. Puede requerir horas: una sola muestra SID densa de 256
operadores, dos épocas y medición tracemalloc, tomó aproximadamente un minuto en
el preflight de desarrollo. No es una estimación general ni una ventaja CRC.
Las etapas son seriales para evitar competencia entre nuestros experimentos.
Cambiar fuentes durante el programa invalida su aceptación. No hay promoción
automática de política ni evaluación completa antes de terminar todas las etapas.
