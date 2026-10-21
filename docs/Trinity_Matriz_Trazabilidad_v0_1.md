# Matriz de trazabilidad H1-H5

Fuentes: **C** = `references/Trinity_Comportamiento_v0_1.md`, **V** =
`references/Esferas_Cartesianas_v2_0.md`, **Q** = propuesta PDF v0.1.1.
Las marcas corresponden a las fuentes; las decisiones operativas están identificadas
como experimentales en el protocolo H1-H5. El resultado de cada corrida se obtiene
de sus comprobaciones y de la regresión, no de una marca fija en esta tabla.

| Requisito | Fuente/sección y estado | Implementación previa | Implementación actual / prueba | Resultado observable | Limitación |
| --- | --- | --- | --- | --- | --- |
| I1 identidad | C 14.7 [P], MOD-01 [A] | IDs de Sphere/R1 | structure; test_raw_duplicate_ids_and_missing_envelope_detected | IDs únicos; rechazo atómico | IDs locales al snapshot |
| I2 geometría fija | C 2.6 [A], I2 [P] | Sphere frozen | verify_structure(previous=...); test_history_detects_geometrically_valid_rewrite_and_lost_genealogy | se detecta reescritura incluso contenida | requiere snapshot previo para comparar historia |
| I3 herencia interior | C 2.3 [A], Q Prop.8.1 | R1 parejas | márgenes independientes; test_triple_reference_and_pairwise_overlap_is_insufficient | desigualdad en todas las progenitoras | candidato explícito para >=3 |
| I4 contexto | C 4.2 [A], I4 [P] | ausente | StructuralRegistry; test_atomic_negative_births | mundo y Tier compatibles | sin migración entre mundos |
| I5 generación | C 4.3 [P] | G0/G1 de R1 | test_pair_context_generation_and_independent_containment | generación aumenta sin cambiar Tier | convención experimental de semillas g=0 |
| I6 anfitrión único | C 14.7 [P] | ausente | test_independent_verifier_detects_corruption | anfitrión único y cadena acíclica a raíz | sin reparentado |
| I7 mundos contenidos | C 4.1 [A], I7 [P] | ausente | test_embed_uses_ball_extent_and_latitude_equations; test_atomic_negative_births | centro más radio dentro de envolvente | float64, unidades compartidas |
| I8 genealogía | C 5.4-5.5 [A], I8 [P] | linajes R1 | test_independent_verifier_detects_corruption; test_coincident_children_keep_distinct_lineages_and_unequal_radii_supported | DAG y rechazo de coprogenitoras ancestrales | sin edición histórica |
| I9 relaciones separadas | C 5.3 [A], I9 [P] | ausente | ActorRuntime; test_e04_unsubscribe_is_selective_and_preserves_structure | retirar enlace no elimina progenitura | memoria solo durante ejecución |
| I10 retirada aislada | C 6.3 [A], I10 [P] | ausente | test_e04_unsubscribe_is_selective_and_preserves_structure | B y C continúan | contribución pendiente de A se retira por política v0.1 |
| I11 reporte | C 7.2 [P], I11 [P] | ausente | WorldExecutor; test_e05_deep_delegation_no_skips_and_exact_return | paso por envolvente inmediata | transporte local |
| I12 cierre | C 10.1 [A], I12 [P] | ausente | TaskContract; test_e09_invalid_result_is_not_completed_and_correction_uses_new_contract | solo cierra tras validar | certificado entero de prueba |
| E01 suma | C 15.1 | ausente | test_e01_e10_atomic_deduplication_and_delivery_order | 1+1=2 | no acredita aprendizaje |
| E02 16 módulos | C 15.2 | ausente | protocolo H3/E02; test_e02_sixteen_modules_e08_certified_partial_completion_and_cancellation | interior selectivo y cooperación | fixture declarada |
| E03 espera horizontal | C 15.3 | ausente | test_e03_local_completion_waits_for_regional_cooperation | A espera sin reporte prematuro | operador fijo |
| E04 tres progenitoras | C 15.4 | ausente | test_e04_unsubscribe_is_selective_and_preserves_structure | retirada sin pérdida de linaje | candidata geométrica explícita |
| E05 Tier100 | C 15.5 | ausente | test_e05_deep_delegation_no_skips_and_exact_return | resultado exacto con cadena completa | profundidad física acotada |
| E06 imposible | C 15.6 | controles R1 | test_atomic_negative_births; protocolo H1/E06 | tangencia rechazada, estado intacto | sin rutas ficticias |
| E07 privilegios | C 15.7 | ausente | test_e07_permissions_context_revisions_conflicts_and_task_isolation | rechaza acceso sin permiso | no es aislamiento de memoria del proceso |
| E08 cierre parcial | C 15.8 | ausente | test_e02_sixteen_modules_e08_certified_partial_completion_and_cancellation | certificado de 12, cancelación de 4 auxiliares | 12/16 no es regla general |
| E09 fallo/revisión | C 15.9 | ausente | test_e09_operator_exception_fails_locally_and_actor_can_handle_new_task; test_e09_invalid_result_is_not_completed_and_correction_uses_new_contract | fallo local y nueva revisión válida | revisión explícita, no heurística |
| E10 duplicación | C 15.10 | ausente | test_e01_e10_atomic_deduplication_and_delivery_order | efecto aplicado una vez | historial de IDs en memoria |
| Semilla | V 2,4,8 [V] | sin implementación | seed; test_seed_axis_reference_and_whole_ball_envelope | 259 instancias, 229 bolas | interpretación resuelta por errata v0.1; fuente original intacta |
| Envolvente | V 1,8 [V], C 2.2 | advertencia documental | embed_seed; test_embed_uses_ball_extent_and_latitude_equations | centros 3r, bolas completas 4r | interpretación resuelta por errata v0.1; fuente original intacta |
| Wireframe | V 3.2 [V] | ausente | latitude_point; test_embed_uses_ball_extent_and_latitude_equations | paralelo en XZ según ecuaciones | errata v0.1; intención visual de la prosa pendiente de revisión editorial |
| Crecimiento | C 11 [A/P/D] | una generación R1 | GrowthManager; tests/test_growth.py | capacidad reutilizada, presupuestos y atomicidad | política programada v0.1 |
| Utilidad | C 15.11, Q 9.3 [V] | sin comparación | architecture_benchmark; tests/test_architecture_benchmark.py | respuesta y costes de tres modelos | solo reducción entera, sin ventaja afirmada |

## Estado de aceptación

En `report.json`, cada comprobación registra nombre, referencia y resultado.
`manifest.json` cierra únicamente los hitos solicitados cuando la regresión,
procedencia, comprobaciones y exportación pasan. Las fuentes V conservan las tres
contradicciones literalmente. Su interpretación operativa y estado de resolución
se documentan en `docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md`; por ello,
la conformidad del prototipo con la errata y la conformidad literal de la fuente se
reportan por separado.
