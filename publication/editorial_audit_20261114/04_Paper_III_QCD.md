# Paper III — QCD: selección contextual y representación

Ficha de planificación. Contribuciones Q01–Q06; fuentes [E11–E14 y TU03](09_Indice_De_Evidencias.md).

## A. Identidad científica

**Título provisional:** *Contextual Selection with a Three-Branch Coherent Model: Analytic Bounds, Scalar Equivalence, and Controlled Learning Experiments*.

**Área:** modelos computacionales cuánticos finitos, aprendizaje y selección contextual evaluados mediante simulación clásica.

**Pregunta:** ¿qué función y límites expresa QCD, qué aprende en familias delimitadas y qué parte de sus resultados corresponde al modelo, a la información disponible o a su ejecutor?

**Problema formal:** para alternativas elegibles de firma común, preparar amplitudes $\alpha_a=\sqrt{\pi_a}e^{i\varphi_a}$, aplicar SELECT y recombinación, y estimar una recompensa definida por una lectura. En TU, un modelo de tres ramas internas predice un score por candidato; la acción maximiza $\hat p_a r_a-c_a$ dentro del soporte autorizado. El número de candidatos no es el número de ramas del circuito.

**Hipótesis:** reponderación contextual y fase pueden mejorar un objetivo sensible a interferencia; una implementación escalar equivalente debe reproducir la misma calidad. Ni la hipótesis ni su validación simulada implican ventaja cuántica.

**Contribución central candidata:** un modelo finito completamente especificado con cotas analíticas y un banco de falsación que separa capacidad contextual, representación y ejecución.

**Contribuciones secundarias:** (1) límites A1 contextual, fijo y de soporte reducido; (2) controles de mezcla, fase y marcadores; (3) equivalencia de ejecutores coherente/plano/escalar; (4) evaluación de aprendizaje con resultados beta y XOR de distinto signo; (5) memoria autorizada y su control plano de igual información.

**Alcance:** matrices complejas pequeñas, modelos congelados, datasets sintéticos y bibliotecas discretas. **Exclusiones:** hardware cuántico, garantía de regret online, ventaja asintótica, entrenamiento online, H cuántica, control coherente gratuito de APIs clásicas y transferencia generacional de estados desconocidos.

## B. Formalización

| Elemento | Fuente y estado | Qué demuestra y qué no |
|---|---|---|
| Referencias tipadas y elegibilidad | [Formalización §§4–5](../qcd/v0.3.0/formalizacion.qmd) | Contratos completos en el perfil; una masa relevante no es autorización ni amplitud por definición. |
| REL-02 | Formalización, líneas 187–216 | Conservación clásica por K y política de normalización son operaciones distintas. Prueba completa y conocida; no demuestra aprendizaje de una nube continua. |
| DIN-01 / SELECT | Formalización, líneas 252–261 | $\mathrm{SELECT}=\sum_a\lvert a\rangle\langle a\rvert\otimes U_a$ es unitario si cada $U_a$ es unitario y los proyectores ortogonales cubren el soporte declarado; W lo es por composición. **Demostrada matemáticamente**; técnica conocida. |
| DIN-02 / instrumento | Formalización, líneas 263–280 | Kraus $K_b$ y $\sum_bK_b^\dagger K_b=I$. La normalización condicionada no es una evolución unitaria determinista. Completa. |
| INT-01 | [§7](../qcd/v0.3.0/sections-07-13.qmd), líneas 7–24 | $J=\alpha^\dagger M\alpha$; M hermítica y acotada para efecto $0\le O\le I$ por compresión isométrica. Completa bajo lectura/preparación fijas. |
| INT-02 | §7, líneas 26–34 | $P(0)=[1+\mathrm{Re}(e^{i\phi}\eta)]/2$; visibilidad balanceada $\lvert\eta\rvert$. Derivación completa para dos caminos. No es propiedad nueva de todo modelo Trinity. |
| INT-03 | §7, líneas 36–44 | Al descartar C, $\rho'_D=\sum_a\pi_aU_a\sigma_DU_a^\dagger$ pierde dependencia de fase. Prueba por traza parcial; limita las tareas que pueden explotar interferencia. |
| EJ-01 / A1 | §10.3, líneas 169–197 y [anexo D](../qcd/v0.3.0/annexes.qmd), líneas 116–124 | Gram con espectro 0,1,2; $P_{max}=2/3$, pesos $(\cos^2\beta/2,\sin^2\beta/2,1/2)$. Prueba por Rayleigh y autovectores explícitos. |
| Cota fija y soporte reducido | Mismas secciones | Para beta uniforme en [π/12,5π/12], mejor fijo $1/3+1/\pi$; contextual 2/3. Dos referencias: $[1+\max(\cos\beta,\sin\beta)]/3$. Cotas de ese ansatz/lectura, no de toda computación clásica o cuántica. |
| Aprendizaje, dos relojes y memoria | §§8–9; [protocolo ejecutable](../../experiments/qcd/README.md) | Algoritmos y contratos concretos; no teorema de convergencia, generalización o regret sublineal. |
| Refinamiento isométrico | Anexo D, líneas 122–124 | Igualdad de probabilidades si $U_fJ=JU_c$ y $J^\dagger E_fJ=E_c$. Prueba condicional completa; existencia general de refinamientos Trinity pendiente. |
| Nube angular continua, H cuántica y paseo general | Formalización §§5,6,9 | Propuesta conceptual o formulación parcial. La campaña usa estructuras discretas; no validación universal de esas extensiones. |

La cota de 2/3 no es una ventaja frente a un algoritmo clásico libre: el ejecutor escalar calcula exactamente la misma expresión. La inversión de fase que lleva éxito a cero demuestra además que concentración o participación no son sinónimos de utilidad.

## C. Evidencia y controles

La campaña histórica cerró 1125 trabajos, 5975 filas, cero salidas científicas inválidas; filas, actualizaciones e inicializaciones no son unidades independientes. En P1/P2 se promedian cinco inicializaciones dentro de cada uno de diez datasets. Los IC usan 10000 remuestreos de datasets, sin ajuste de multiplicidad. Se reagregaron las medias principales desde `runs.csv` sin entrenar de nuevo: [verificación](verificaciones/auditoria_ligera.json).

| Pregunta → experimento | Baseline / unidad | Resultado | Interpretación permitida |
|---|---|---|---|
| ¿Se reproduce la función? → P1 barridos | Oráculo analítico, escalar/plano, fase, desfasado, shots | Conformidad aprobada; controles de óptimo, interferencia y errores | Verificación funcional del modelo. Un barrido con pesos óptimos analíticos no es entrenamiento. |
| ¿Aprende beta? → P1 aprendizaje | best-fixed; 10 datasets, cinco inicializaciones anidadas | Regret joint-C2 0.0000576612 vs fijo 0.0149995; diferencia −0.0149419, IC [−0.0155228, −0.0143675] | Respaldo experimental exploratorio en beta. Scalar reproduce exactamente esa media; no ventaja de representación. |
| ¿Generaliza la predicción beta? → P2 | best-fixed y MLP; 10 datasets | Brier QCD 0.248434 vs fijo 0.243695; diferencia +0.00473913, IC [−0.00105064, 0.0124963] | Peor media, intervalo incluye cero: no afirmar deterioro poblacional demostrado. OOD QCD 0.214605 vs fijo 0.205959 también desfavorable en media. |
| ¿Generaliza XOR? → P2 | best-fixed y MLP; 10 datasets | Brier QCD 0.236298 vs fijo 0.253395 y MLP 0.262039; diferencia frente a fijo −0.0170974, IC [−0.0298132, −0.00525865] | Favorable en este generador y presupuesto. No capacidad expresiva universal; QCD cuesta más que MLP en las medias temporales. |
| ¿Aporta H o la información retenida? → P3 | H/plano con igual memoria; 30 trayectorias de 256 episodios | b32/TTL16: memoria 0.656163 vs sin memoria 0.473003 de utilidad/intento | Beneficio de información/memoria; H y plano empatan en calidad en 11/11 estratos. Eventos no multiplican n. |
| ¿Mejora la organización de composición? → P4 | `h_regional` vs `flat_cache`, búsqueda/capacidad iguales; 10 familias por biblioteca | Calidad empata en 20/20 estratos; razones temporales 0.9884–1.079 | No mejora exclusiva de H. Cache/mediación no equivalen a nuevo algoritmo de búsqueda. |
| ¿P5 acredita solver cuántico? → Poisson QCD | Jacobi y corrección gruesa plana/regional; cinco medidas/PDE | Soluciones válidas; prueba continua separada | Es extensión clásica. En localized n63: Jacobi 3.03267 s, flat_coarse 5.35467, h_coarse 6.36882. No atribuir a QCD capacidad cuántica por compartir campaña. |
| ¿Predice candidatos TU? → P03-B | Coherente, scalar, linear, heuristic, softmax; 30 instancias ×3, 100 episodios anidados, cuatro candidatos/additive | Regret 0.031105 (ambos QCD), 0.93522/0.21631/0.58978 (resto) | Modelo congelado favorable en esta condición. Diferencias de entrenamiento impiden atribuirlo exclusivamente a expresividad o representación. |
| ¿Actúa en integración? → P6 histórico | Cinco brazos; piloto de 60 mundos F1–F5 para contraste, subestratos anidados | QCD cambia 708/936 secuencias de propuestas, sin cambiar éxito; todos los solucionables llegan a 100% | Intervención funcional, techo de éxito y confirmación no ejecutada. IV desarrolla sus consecuencias, no III como resultado nuevo. |

Los contrastes TU-P03-B están orientados **baseline QCD → variante**: linear−QCD +0.904111, IC [0.843400,0.964681]; heuristic−QCD +0.185207, IC [0.157666,0.215015]; softmax−QCD +0.558672, IC [0.512137,0.607633]. Holm del programa: 0.00959904 para cada uno. Scalar−QCD es exactamente cero en la tabla. [Fuente](../../output/pdf/Trinity_TU_Resultados_20261114_v007/data/program-comparisons.json). Son comparaciones exploratorias del corte; A y B pueden compartir escenarios y no se suman como réplicas independientes.

### Reserva metodológica decisiva: baseline aditivo

En [selection.py](../../src/trinity/platform/tu/selection.py), el generador additive usa una probabilidad logística lineal que `linear_scores` puede representar exactamente. Usar optimizadores distintos es legítimo al comparar sistemas completos; la reserva exige evidencia concreta sobre el ajuste, no igualdad obligatoria de mecanismos. La [auditoría posterior de entrenamiento](10_Diagnostico_Entrenamiento_TU_P03_B.md) verificó que el lineal histórico usó descenso ordinario desde cero y QCD Adam con tres inicializaciones, con los mismos datos, objetivo Brier y 100 actualizaciones por trayectoria. El lineal agotó su presupuesto mientras su validación seguía mejorando. Al sustituir únicamente su optimizador por Adam, conservando datos, tasa y 100 actualizaciones, el regret medio sobre los escenarios históricos bajó de 0.935216 a 0.013979, frente a 0.031105 de QCD. Los tres reinicios QCD dieron resultados cercanos y no explicaron la gran brecha. Este diagnóstico posterior es exploratorio y no reemplaza el baseline histórico ni sus contrastes. La evidencia respalda superioridad del sistema QCD frente a la receta lineal ejecutada, pero **no una limitación expresiva de la familia lineal ni una ventaja exclusiva de representación coherente**.

## D. Estado del arte

B08/B09/B10 sitúan selección, feedback y gating; B11/B12 sitúan SELECT/LCU; B13/B14, interferencia/preparación; B15 delimita quantum speedup. Véase [07](07_Estado_Del_Arte_Pendiente.md). Técnicas conocidas: superposición, lectura, fases, mixture/gating y entrenamiento por gradiente. Novedad candidata: el diagnóstico A1, el conjunto de restricciones operacionales y la evidencia cruzada modelo/ejecutor. No se confirmó prioridad bibliográfica de A1 ni ventaja cuántica.

Los casos históricos 2Q/3Q parametrizan circuitos convencionales mediante geometría: 82 evaluaciones de entrelazamiento y 9794 checks son conformidad de otra familia, no resultados de aprendizaje QCD ni mecanismo físico nuevo. Pueden ser antecedente/suplemento, con sus límites y preparaciones explícitos.

## E. Dictamen editorial

**Dictamen: Redacción viable con reservas.** Es la línea con formalización analítica más desarrollada, pero debe presentarse como modelo/diagnóstico y evaluación controlada en simulación. Las pruebas algebraicas no bastan para declarar novedad de SELECT; los resultados TU no bastan para ventaja de representación.

**Fortalezas:** cotas verificables, controles de fase/mezcla, ejecutor escalar, separación de entrenamiento/test y resultados beta/XOR no uniformes. **Debilidades:** bajo n de datasets, datos sintéticos, presupuesto de baselines no igualado, ausencia de hardware y de costes físicos de preparación/lectura; novedad del ejemplo aún candidata.

**Objeciones:** «es un circuito pequeño conocido», «scalar obtiene lo mismo», «el baseline lineal no convergió», «se confundió memoria con jerarquía». Deben responderse explícitamente en el cuerpo, no relegarse a limitaciones genéricas.

**Cuerpo:** modelo, pruebas A1/INT, paridad, P1 favorable, P2 beta desfavorable/XOR favorable y coste; TU-P03 como transferencia limitada. **Suplemento:** matrices, gradientes, barridos, shots, memoria y composición; P5 clásico por referencia al I o material técnico. **Excluir:** ventaja cuántica, supremacía, regret teórico, aprendizaje continuo o superioridad de H.

**Pendientes antes de redactar afirmaciones fuertes:** comprobar antecedente más cercano de A1; auditar trazas de optimización existentes; distinguir objetivo analítico, objetivo entrenado y regret medido; cerrar una tabla de coste/parametrización por baseline. Solo si esos análisis no resuelven la comparación, proponer una nueva revisión preregistrada; no borrar la actual.
