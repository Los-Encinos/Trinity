# Verificación de la plataforma unificada v0.1

Última revisión adicional: **66 pruebas dirigidas aprobadas** (12.19 s), Ruff y
formato aprobados en el alcance trabajado. Se corrigieron la lectura única del
checkpoint verificado, el rechazo previo de un control MLP incompatible con la
matriz factorial, el tipo estricto de versión del esquema, la demanda duplicada
de salidas y la comprobación de coherencia entre cierre técnico y cobertura.
La auditoría de la campaña histórica sigue aprobada: 1214 artefactos, 64/64 trabajos.
Estos ajustes no sobrescriben las fuentes ni las observaciones archivadas. La
regresión completa de 673 pruebas indicada abajo pertenece a su snapshot; esta
última revisión ejecutó las pruebas dirigidas, no otra campaña completa.

Fecha: 12 de noviembre de 2026. Implementación y cierre técnico experimental.
La [guía](Trinity_Plataforma_Unificada_v0_1.md) explica interfaces y límites;
el [protocolo](../experiments/platform/protocol.md) fija comparación y recursos.

## Comprobaciones ejecutadas

- Regresión completa sobre el snapshot de campaña: **673 aprobadas**, 258.47 s.
- Comprobaciones dirigidas posteriores: **63 aprobadas**, 11.58 s (plataforma,
  CRC y protocolo CRC). Incluyen la política inyectada que sólo implementa el puerto
  público, sin depender de atributos privados del planificador.
- Ruff y formato: aprobados para `src`, `tests` y `experiments/platform`.
- `git diff --check`: aprobado.

La primera pasada completa encontró dos fallos en el protocolo CRC, que consultaba
el campo opcional para políticas convencionales. Se corrigió el contrato: no hay
masa pendiente cuando no se construye campo. La regresión congelada posterior pasó.
Se normalizó únicamente formato en test_qcd_core.py para permitir su comprobación.

La revisión global `ruff check .`/`ruff format --check .` sigue detectando problemas
previos en `experiments/compare_scipy_localized.py`, ajeno a esta entrega. No se
presenta ese chequeo global como aprobado.

## Campaña integrada

Corrida: `results/platform_factorial_v0_1_run01`. Estado: `exploratory_complete`.
Configuración: `experiments/platform/factorial.json`.

| Comprobación | Resultado |
|---|---:|
| Variantes factoriales | 16 |
| Mundos independientes F3/compact/16 módulos | 2 |
| Calentamientos | 32 |
| Mediciones | 32 |
| Trabajos completados | 64/64 |
| Trabajos fallidos | 0 |
| Replays de primeras mediciones | 32/32 coincidentes |
| Parejas esferas/topología | 16/16 con igual hash lógico |
| Reutilizaciones SID en mediciones | 720 |
| Artefactos comprobados tras análisis v002 | 1214, sin discrepancias |

El snapshot tiene hash de inventario
`b91786d90a297d4931b9d16ddb7b5901586cb4d8ee5ba018cd97b09beb4fdaca`.
Los workers usaron esas fuentes, no cambios posteriores del árbol de trabajo.
El análisis v002 identifica y conserva su propio código; no modifica observaciones.
Las verificaciones posteriores del árbol actual se registran con hashes en
`results/platform_unification_checks/post_checks.json`.

Todos los brazos alcanzaron éxito 1.0. Existe techo; esta campaña comprueba
composición, actividad e integridad y no establece ventaja, equivalencia estadística
ni generalización. Son dos mundos, una familia y un estrato, con parámetros QCD de
conformidad congelados y sin entrenamiento. Los contrastes factoriales son
descriptivos. El servicio completo incurre en compilación, coordinación y validación;
el supervisor incluye esos costes y el arranque del proceso.

## Conservación

El [catálogo](../experiments/platform/evidence.json) identifica evidencias históricas,
manifiesto de la corrida, inventario de fuentes y bundle local verificado por SHA-256
y CRC ZIP. Se conserva en `artifacts/platform-v0.1/`, con identidad por contenido.
El catálogo está preparado para versionarse; no se creó commit ni respaldo externo.

El bundle contiene fuentes archivadas, configuración, protocolo, observaciones,
supervisores, auditoría, análisis y replays. No reemplaza las campañas previas.
Las fuentes de las campañas QCD/P6 históricas siguen atribuidas a sus snapshots.

Para conservar otra corrida auditada:

```powershell
uv run --locked python experiments/platform/catalog.py --run results/platform_factorial_v0_1_run01
```

## Alcance efectivo

Se verificaron los siete adaptadores y la integración CRC/SID/QCD en P6.
La representación compilada funciona en SID y P6; el crecimiento SID admite
plantillas finitas precertificadas, intención/autoridad vigentes, cuotas y rollback.
Los adaptadores físico, R1 y numérico conservan sus geometrías y contratos nativos.
Solicitudes fuera de esa matriz fallan antes de ejecutar. La recursión general,
transferencia cuántica generacional y encoder QCD universal permanecen abiertos.
