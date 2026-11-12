# Convenciones de investigación

La [capa TVS](Trinity_TVS_Guia_Operacion.md) añade manifiestos visuales y un archivo
de fuentes explícito que incluye subpaquetes, estilos, plantillas y datos consumidos.
Separa integridad de la fuente científica, compilación técnica y revisión editorial
humana. Una demo o un render correcto no acredita aceptación científica adicional.

El [experimento clásico Poisson v0.3](../experiments/poisson_v0_3.md) añade
un protocolo comparativo prerregistrado y un ejecutor numérico separado de los
contratos exactos de v0.2. Su manifiesto y sus fuentes archivadas identifican cada
corrida; la implementación por sí sola no acredita ventaja ni cierre científico.

## Alcance de la entrega

Nota de actualización: los párrafos iniciales describen la entrega original.
Las ejecuciones posteriores, incluida [QCD](../experiments/qcd/README.md), mantienen
sus propios manifiestos, datos y estados. Las afirmaciones históricas de ausencia
de experimentos no describen globalmente el repositorio actual.

Se dispone de infraestructura y un núcleo de evaluación de dos y tres cúbits.
Las pruebas deterministas verifican conformidad con fórmulas y convenciones
declaradas en `diseno_fisico.md`. No constituyen evidencia experimental de los
postulados ni una evaluación de ventaja científica. No hay protocolos de investigación
ejecutados ni datos experimentales en esta entrega. El protocolo de verificación
[3Q v0.1](Trinity_Protocolo_3Q_v0_1.md) añade un registro reproducible de funcionamiento
para una configuración fija y sus controles.

El [protocolo de entrelazamiento](Trinity_Protocolo_3Q_Entanglement_v0_1.md) añade
una familia ideal con |00+> y barrido simétrico determinista. Sus resultados
caracterizan predicciones matemáticas; no incluyen ruido ni datos de hardware.

## Separación de materiales

- `references/`: documentos de origen y su procedencia; no modificar originales.
- `experiments/`: futuros protocolos, configuraciones y comandos de reproducción.
- `src/trinity/`: biblioteca, casos, diagnóstico y protocolo de verificación.
- `notebooks/`: instalación y recorrido verificable; sin lógica exclusiva indispensable.
- `results/`: salidas de verificación, ignoradas por Git salvo su README.
- `tests/`: infraestructura, contratos, identidades analíticas y contraste numérico independiente.

Los casos de funcionamiento no utilizan aleatoriedad. Sus parámetros, orden tensorial,
calendario y tolerancias están en el diseño físico y el notebook. Las pruebas ejecutan
notebooks sin modificar sus fuentes y conservan las copias solo en directorios temporales.

## Registro que deberá acompañar cada futuro experimento

Antes de ejecutar investigación, declarar pregunta, observable, protocolo,
configuración, criterio de comparación y aceptación. Conservar parámetros completos,
unidades, tolerancias, precisión y orden de operaciones. Si hay aleatoriedad,
registrar semilla y generador; una semilla por sí sola no garantiza identidad entre
plataformas o bibliotecas.

El comando `uv run --locked python -m trinity verify-3q --output <directorio-nuevo>`
aplica estas convenciones al caso 3Q: registra parámetros, fórmulas, valores y errores
en `report.json`, y procedencia en `manifest.json`. Incluye hashes del PDF, bloqueo,
fuentes, pruebas y protocolo, junto a la revisión Git, cambios pendientes, versiones
y comando exacto. Conserva comprobaciones fallidas y rechaza directorios existentes.
Los hashes identifican las fuentes; conservarlas o registrarlas en Git sigue siendo
necesario para reconstruir una corrida con cambios locales.

El comando `verify-3q-entanglement` conserva además las fuentes identificadas en
`sources.zip`, una tabla CSV y figuras PNG/SVG. Registra hashes de estos artefactos
y del resumen. Una falla numérica conserva los resultados y omite las figuras;
una falla de exportación impide aceptar la corrida aunque las cuentas hayan pasado.
Las curvas densas de las figuras son referencias analíticas y sus marcadores
corresponden a las nueve configuraciones evaluadas.

Cada ejecución deberá identificar fecha y hora con zona, revisión Git y cambios
locales pendientes, hash SHA-256 de `uv.lock`, informe `doctor --json`, configuración
y comando de ejecución. Distinguir datos originales, derivados, figuras y notas.
No inventar valores faltantes. Registrar errores y resultados negativos.

No prometer identidad bit a bit entre sistemas: bibliotecas numéricas, arquitectura
y paralelismo pueden cambiar redondeos. Las tolerancias científicas se decidirán
con cada protocolo; las pruebas del núcleo y del protocolo 3Q usan las tolerancias
de funcionamiento documentadas, sin inferir validez científica de las hipótesis.

## Decisiones científicas pendientes

El protocolo R1 registra una sola generación geométrica, sus intentos y linajes,
contrastes analíticos y cuadratura. Su CLI `verify-recursion-r1` sigue las mismas
convenciones de procedencia y carpeta nueva, e incluye fuentes archivadas y
figuras 3D/cortes 2D. La aceptación usa desigualdades de contención y tolerancias
normalizadas; las imágenes y estimaciones de cuadratura no sustituyen esas pruebas.

Los casos actuales fijan geometrías de referencia, generadores, calendarios y
observables de prueba. La activación circular de parejas es una convención acotada,
no una solución general de selección. Siguen abiertos los volúmenes múltiples,
activación general, formulaciones temporales, descendencia, deduplicación, canales
entre generaciones y comparación experimental. `RESEARCH_ROADMAP.md` registra
su estado, decisiones faltantes, validaciones y condiciones de avance.

La propuesta PDF es la fuente formal conservada. El protocolo de investigación
futuro requiere especificación y revisión propias antes de ejecutarse.
