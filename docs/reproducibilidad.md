# Convenciones de investigación

## Alcance de la entrega

Se dispone de infraestructura y un núcleo de evaluación de dos y tres cúbits.
Las pruebas deterministas verifican conformidad con fórmulas y convenciones
declaradas en `diseno_fisico.md`. No constituyen evidencia experimental de los
postulados ni una evaluación de ventaja científica. No hay protocolos de investigación
ejecutados ni datos experimentales en esta entrega.

## Separación de materiales

- `references/`: documentos de origen y su procedencia; no modificar originales.
- `experiments/`: futuros protocolos, configuraciones y comandos de reproducción.
- `src/trinity/`: biblioteca, casos de referencia y diagnóstico.
- `notebooks/`: instalación y recorrido verificable; sin lógica exclusiva indispensable.
- `results/`: futuras salidas generadas, ignoradas por Git salvo su README.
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

Cada ejecución deberá identificar fecha y hora con zona, revisión Git y cambios
locales pendientes, hash SHA-256 de `uv.lock`, informe `doctor --json`, configuración
y comando de ejecución. Distinguir datos originales, derivados, figuras y notas.
No inventar valores faltantes. Registrar errores y resultados negativos.

No prometer identidad bit a bit entre sistemas: bibliotecas numéricas, arquitectura
y paralelismo pueden cambiar redondeos. Las tolerancias científicas se decidirán
con cada protocolo; el test de álgebra actual es solo una comprobación de instalación.

## Decisiones científicas pendientes

Los casos actuales fijan geometrías de referencia, generadores, calendarios y
observables de prueba. La activación circular de parejas es una convención acotada,
no una solución general de selección. Siguen abiertos los volúmenes múltiples,
activación general, formulaciones temporales, descendencia, deduplicación, canales
entre generaciones y comparación experimental. `RESEARCH_ROADMAP.md` registra
su estado, decisiones faltantes, validaciones y condiciones de avance.

La propuesta PDF es la fuente formal conservada. El protocolo de investigación
futuro requiere especificación y revisión propias antes de ejecutarse.
