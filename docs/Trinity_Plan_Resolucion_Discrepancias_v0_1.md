# Plan y errata controlada de discrepancias documentales

Versión: **0.1**  
Fecha: 18 de octubre de 2026  
Alcance: geometría de la semilla visual de `Esferas_Cartesianas_v2_0.md`.

Este documento fija cómo interpretar y verificar tres contradicciones de la fuente.
Las copias de referencia se conservan literalmente para mantener trazabilidad. Las
decisiones aquí registradas son erratas operativas para el prototipo; no atribuyen
una corrección editorial a los autores originales.

## Resoluciones

| ID | Discrepancia | Resolución operativa | Evidencia de aceptación | Estado |
| --- | --- | --- | --- | --- |
| DOC-SEED-COUNT | La fuente llama únicas a las 259 esferas de 7 grupos de 37; algunas posiciones coinciden. | Distinguir **259 instancias** (IDs y linajes) de **229 bolas geométricas distintas**. La cuenta independiente agrupa coincidencias exactas esperadas en origen y ejes: `259 - 6 - 18 - 6 = 229`; multiplicidades: 220×1, 8×4, 1×7. No fusionar instancias. | Auditoría de semilla y referencia independiente por coincidencias de ejes; tolerancia normalizada `1e-12`. | Resuelta para interpretación y código; fuente original preservada. |
| DOC-ENVELOPE | La fuente limita centros exteriores a `2r`, fija centros a distancia máxima `3r` y da una envolvente de bolas `3r`. | Usar la ecuación de centros: `max ||c_i|| = 3r`. Como cada bola tiene radio `r`, la cota de la **unión de bolas completas** es `max (||c_i|| + r) = 4r`. `A=3r` solo describe la extensión radial de centros; no contiene todas las bolas. La incrustación escala con `4r` y margen configurable. | Cálculo independiente de centro más radio y prueba de `embed_seed`; ningún módulo se acepta si sale de su envolvente. | Resuelta para interpretación y código; fuente original preservada. |
| DOC-PARALLELS | La prosa orienta los paralelos al plano XY, pero la construcción fija `y` y genera el círculo en XZ. | En la versión 0.1 prevalecen las ecuaciones reproducibles: `y = y_c + r cos(phi)`, `rho = r sin(phi)`, círculo `(x_c + rho cos(t), y, z_c + rho sin(t))`, paralelo al plano XZ. Si se confirma que XY era la intención visual, una revisión futura debe cambiar explícitamente ejes, ecuaciones y pruebas. | Puntos de prueba satisfacen la esfera y mantienen `y` constante; variaciones de `x,z` describen el círculo. | Resuelta para interpretación del prototipo; intención visual original pendiente de revisión editorial. |

## Secuencia de cierre

1. Mantener hashes de las fuentes originales y revisar esta errata cuando cambie la
   versión de referencia; nunca editar una copia archivada como si fuera fuente.
2. Validar las cuentas y cotas con una implementación de referencia independiente
   de la función que genera la semilla.
3. Ejecutar pruebas positivas y negativas de identidad, contención y ecuaciones de
   wireframe; conservar cada resultado con la corrida.
4. Ejecutar regresión completa, Ruff, formato y el protocolo H1-H5 en un directorio
   de resultados nuevo.
5. Cerrar la resolución solo si las pruebas pasan y los hashes de las fuentes no
   cambiaron. Reportar por separado la conformidad de la fuente original y la
   conformidad con esta errata: la primera sigue siendo `false` por las frases
   contradictorias preservadas.

## Límites

La resolución de DOC-PARALLELS fija qué ecuación sigue este prototipo; no determina
si el diseño visual pretendido era XY o XZ. La cuenta de 229 depende de que las
coincidencias se definan por posición y radio, no por identidad o linaje. La cota
`4r` aplica a bolas de radio `r` cuyos centros están a distancia no mayor de `3r`.
