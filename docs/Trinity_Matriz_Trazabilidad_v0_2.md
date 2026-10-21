# Trazabilidad de la arquitectura integrada v0.2

Fuente C: `references/Trinity_Comportamiento_v0_1.md`. Las marcas son documentales.
El estado de una corrida se obtiene del informe; esta matriz no fija resultados.

| Requisito | Fuente/condición | Evidencia ejecutable | Límite |
| --- | --- | --- | --- |
| Identidad, geometría, mundos, Tiers y genealogía | C 2–5, I1–I8 [A/P] | `legacy-H1-H4`, invariantes y corrupción deliberada | centroides generales abiertos |
| Trabajo solicitado sin respuesta precargada | C 8.2,9.1 [A/P] | `A2-primary`, contratos y certificados del DAG | operadores enteros deterministas |
| Once tipos de mensaje | C 7.4–7.5 [P] | `A2/messages/all_eleven`, admisiones y efectos reales | transporte en proceso |
| Mediación y paso por fronteras | C 7.2–7.3 [A/D], 9.5 | `A2-primary`, `A2-depth` | mediación de envolvente elegida, no teorema de conectividad |
| Deduplificación y revisión | C 7.7 [P], E10 | `A2-order`, veinte semillas con dos tareas | sin recuperación de proceso |
| Finalización y responsabilidad | C 9.4,10.1–10.3 [A/P], I11–I12 | `A2-primary`, oráculo externo y valores intermedios | no certificador de tareas arbitrarias |
| Retirada aislada | C 6.3,12.3 [A/D], I9–I10 | `A2-relations`, B y C continúan, A se retira | la retirada no debilita el contrato |
| Relaciones duraderas y condicionadas | C 7.6,12.2–12.5 [P/D] | `A2-relations`, suspensión/reactivación y dos tareas | metadatos de sesión |
| Reutilización y crecimiento activo | C 11.2–11.7 [P/D] | `A2-primary`, `A2-order`, `A2-rollback` | R1 automático; candidato múltiple explícito |
| Fallos y cancelación | C 13.2–13.4 [P/D], E09 | `A2-cancel`, `A2-faults` | deadlines activos, sin reintento implícito |
| Privilegios y certificados | C 5.3,8.5,10.3 [A/P], E07 | `A2-forgeries` | permisos lógicos, no aislamiento de memoria |
| Costes reproducibles | C 15.11 [V] | `A2-benchmark`, iguales contratos/operadores/validadores | coste de coordinación, sin ventaja afirmada |
| Semilla y discrepancias | C OPEN-11 [V], errata v0.1 | auditoría heredada, `errata_conformity` calculada | fuente literal preservada |

Decisiones experimentales registradas: OPEN-02 semillas explícitas; OPEN-03 identidad
por intención y coordinadoras compartidas con tareas aisladas; OPEN-04 mediación
inmediata; OPEN-05 memoria de sesión; OPEN-06 demanda explícita de coordinadora;
OPEN-07 aceptación serial, deduplicación y plazos; OPEN-08 enteros y salida booleana;
OPEN-09 certificación aritmética acotada. Siguen abiertos el caso general de
OPEN-01, aprendizaje OPEN-10 y significado cuántico OPEN-12.
