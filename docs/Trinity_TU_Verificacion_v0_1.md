# Trinity TU-0.1 — verificación de implementación

## Resultado y alcance

La regresión completa desde fuentes congeladas aprobó **716 pruebas**. La
revisión posterior del ajuste Holm conserva en la familia los contrastes
primarios sin datos; esa revisión se comprobó con las **39 pruebas TU**, también
desde fuentes congeladas. Son pruebas de software, no 755 instancias científicas
independientes ni campañas de rendimiento.

Ruff y formato pasan sobre `src/`, `tests/` y `experiments/platform/`.
Se comprobaron 16 perfiles de planificación y los ocho perfiles principales
permanecen bloqueados sin los hashes de piloto y preregistración.

| Verificación | Evidencia local |
|---|---|
| Regresión completa, 716 pruebas | `results/tu_final_regression_v0_1_20261112_run03/` |
| Revisión final TU, 39 pruebas | `results/tu_final_review_v0_1_20261112_run04/` |
| Casos deterministas aislados de los ocho adaptadores | `results/tu_conformance_v0_1_20261112_run01/` |
| Inventario pequeño conservable | `experiments/tu/implementation_evidence.json` |

El inventario identifica fuentes, archivos ZIP, logs y alcance por revisión.
Los únicos archivos Python posteriores a la regresión completa fueron
`platform/tu/analysis.py` y su prueba, por la corrección de multiplicidad con
contrastes ausentes. Los snapshots y resultados anteriores se conservaron.
El inventario comprueba que los ejecutables actuales coinciden con el snapshot
de la revisión final.

## Casos verificados

- P01: calendario A–E de duración 13, certificado MILP y rechazo de calendarios
  alterados, tareas omitidas y violaciones de intervalos.
- P02: conservación de A/B ante cambio exclusivo de `z`, recálculo de C/D/E,
  consultas idénticas, enteros, float64 y paridad con oráculo independiente.
- P03: igualdad coherente/escalar a `1e-10`, intervención de fase, soporte vacío,
  permutaciones, acción máxima no autorizada y rechazo de parámetros no finitos.
  El caso unitario identifica B; la familia `near_ties` también verifica cercanía
  de utilidad verdadera, no sólo de probabilidades.
- P04: coincidencias sin fusión de identidades, frontera, solapamiento, movimientos
  y anfitriones; rutas mínimas contra referencias independientes, desconexión,
  costes negativos y snapshots obsoletos.
- P05: reservas, liberación, permiso denegado, incompatibilidades, agotamiento,
  revocación durante ejecución y cancelación explícita.
- P06: interrupción, restauración, cambio de fuente durante ejecución, cómputo
  obsoleto y trabajo sin publicar. Una corrida perturbada censurada conserva su
  estado aunque la pareja limpia haya terminado.
- T07: B1 en S y la agenda completa T07-16; las políticas no reciben la agenda ni
  las tareas todavía no llegadas. C5/C6 consultan responsabilidades reales y no
  crean recursos físicos gratuitos.
- Infraestructura: congelación, ejecución aislada, auditoría, análisis, replay
  después de mover el bundle, corrupción de fuentes, reanudación incompatible,
  estados sin intento y contrastes sin pares disponibles.

## QCD y compatibilidad

No hay cambios en `src/trinity/qcd/`. Las funciones numéricas conservan las
amplitudes complejas, las fases relativas y la recombinación coherente.
El caso manual de paridad produjo error máximo `1.6653345369377348e-16`, y la
perturbación de fase modifica las probabilidades. No se deduce ventaja cuántica
de esas verificaciones.

El compilador SID cambia su recorrido interno a indegrees y adyacencias.
Conserva orden por capas, fingerprint y formato; la prueba de paridad y la
regresión histórica están aprobadas. Los protocolos históricos mantienen su
esquema y sus comandos.

## Límites y estado experimental

No se ejecutaron pilotos ni principales. No hay resultados experimentales de
superioridad, ni una política promocionada automáticamente.

B2 sólo tiene enumeración exacta de admisión instantánea hasta 12 tareas; el
óptimo global dinámico de T07 no está implementado. Los tamaños superiores quedan
`UNSUPPORTED` para ese control. Los modelos T07 iniciales son heurísticas de
priorización con entrenamiento contextual sintético; no están validados como
predictores de la utilidad integral de T07.

Los índices P04 se reconstruyen al publicar sus actualizaciones; esos costes se
registran. No se acredita mantenimiento incremental de BVH. Los porcentajes
de perturbación se materializan en entidades enteras: la agenda y el número real
de recursos/fuentes afectados deben acompañar el porcentaje solicitado.

Los tiempos de recuperación censurados, las métricas no disponibles, los fallos
y las combinaciones bloqueadas conservan sus estados. La memoria es un pico RSS
observado y el CPU del árbol de procesos es muestreado, con cobertura registrada.
El respaldo externo de los bundles no se ha creado ni verificado; `results/`
sigue ignorado por Git. Los inventarios pequeños no sustituyen los ZIP locales.

El comportamiento operativo y los comandos se describen en
[la documentación de implementación](Trinity_TU_Implementacion_v0_1.md).
