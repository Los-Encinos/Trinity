# Trazabilidad P6

| Concepto | Implementación real | Verificación / métrica |
|---|---|---|
| Esferas, mundos, contención | qcd.geometry + p6.spatial.registry | contención, movimiento, anfitrión |
| Consulta espacial | SphereIndex / BVHIndex | igualdad de conjuntos y predicado exacto |
| Inferencia QCD | qcd.training.evaluate_model | contraste contra qcd.quantum.execute; pesos/fases/scores |
| Control contextual | qcd.training.fit_mlp/mlp_predict, heurística | validación separada; mismo input y presupuesto |
| H/plano | qcd.coordination.HCoordinator/FlatMediator | mismo estado, decisiones, rutas, TTL y capacidad |
| Contratos simbólicos | p6.simulator.admissibility | caducidad, revocación precommit, versión, propietario/ruta |
| Composición simbólica | p6.policies.Planner | misma búsqueda; efecto primitivo revalidado |
| Oráculo | p6.oracle.reference_effect/solve | BFS independiente y reproducción de certificados |
| Generadores | p6.generators | familias, particiones, semillas y etiquetas de imposibilidad |
| Recursos | qcd.audit.supervised + p6.campaign | proceso aislado; RSS/25ms; timeout; un hilo |
| Fuentes y reanudación | p6.campaign | snapshot, hashes, intentos preservados |
| Inferencia estadística | p6.analysis | clústeres, degeneración, cobertura, Holm y guardas |
| Campos/intersecciones informacionales | not_implemented | sin atribución |
| H con política regional diferente | not_implemented | ablación degenerada, sin atribución |
| Hardware / ventaja cuántica | fuera de alcance | simulación clásica declarada |
