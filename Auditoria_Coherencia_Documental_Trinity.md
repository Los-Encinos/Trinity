# Auditoría de coherencia documental de Trinity

Inspección del 19/11/2026, America/Mexico_City. El corpus comprende fuentes de formulación, protocolos operativos, contratos de intercambio y documentos de reporte que definen la lectura de sus métricas. Las auditorías previas sirven de antecedente. Cada ficha se fundamenta en declaraciones del corpus primario. La unidad de análisis es una decisión, definición o contrato en el ámbito en que se enuncia.

Se distingue un acuerdo de arquitectura de una propuesta, un resultado matemático condicionado, una decisión de perfil, una conformidad técnica o una hipótesis experimental. La especificación de comportamiento marca sus acuerdos con [A] y diferencia [P], [D] y [V]. SID declara que heredar una propuesta conserva su estado. La edición QCD 0.3.0 mantiene los 19 ND como PROPUESTA para revisión. Los protocolos ejecutables se usan como declaraciones de alcance, reglas y límites de sus perfiles. [Condición documental de Comportamiento, L15–24](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:15>) · [SID, §1, L17–21](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:17>) · [QCD 0.3.0, estado, L312–328](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:312>).

Las citas son extractos continuos de los archivos locales. Los bloques preservan el texto fuente, incluidas fórmulas y marcas Markdown. En el PDF original la ubicación identifica folio impreso, página física y líneas de extracción, numeradas desde uno en cada página, contando líneas vacías. Se usó `pdftotext -enc UTF-8 -layout references/Trinity_Propuesta_v0_1_1.pdf -`. La extracción lineal conserva los símbolos disponibles y el folio conserva la disposición tipográfica de las ecuaciones. El PDF coincide con SHA-256 `69dd9de5e51c5396834f21bab2dcfd02fb1c3bb0b87755e8fb43aabed6de0a53` y el protocolo TU con `2e5d5a2b0a9a031fea126a9cd71de98277943da40cee8ec262dd6df89363f4b3`. [Procedencia del PDF](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/README.md:3>) · [Procedencia del protocolo TU](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/source.json:2>).

En A se distingue fecha de portada, fecha de formulación, corte editorial, fecha de corrida y fecha de autor del último registro Git encontrado para ese archivo. La fecha de modificación del sistema de archivos queda fuera de la atribución. Una fecha ausente se marca «fecha no verificable», aunque exista un registro de Git o de corrida. Cuando dos versiones comparten fecha o alguna carece de ella, se usa el vínculo documental de antecedente y revisión cuando es explícito. El orden de las fichas sigue componentes y no afirma un orden temporal entre fuentes de la misma fecha. Incluir una ampliación compatible en el índice deja constancia de que se examinó y descartó como contradicción real.

## A. Inventario documental

Las claves de la primera columna se usan en B. Cuando una fuente se cita solo para fechar otra, delimitar su autoridad o precisar una decisión, la tabla indica ese papel.

| Clave y archivo | Fecha y evidencia | Versión / revisión | Componente | Autoridad o estado declarado |
|---|---|---|---|---|
| PDF · [references/Trinity_Propuesta_v0_1_1.pdf](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_v0_1_1.pdf>) | 14/10/2026 · portada, p. PDF 1, L16–21 | v0.1 en portada · v0_1_1 en nombre | Geometría y operadores | Primera propuesta de trabajo. Postulados de modelado, con ejemplos analíticos. |
| SR · [references/README.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/README.md:3>) | fecha no verificable · L3–12 | procedencia sin versión propia | Geometría y operadores | Fecha y copia de la propuesta. Hash conservado. |
| V · [references/Esferas_Cartesianas_v2_0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:3>) | 17/10/2026 · L3–5 | 2.0 | Geometría visual | Especificación de referencia. La errata delimita tres afirmaciones. |
| B · [references/Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:8>) | 17/10/2026 · L8–24 | 0.1 | Arquitectura y mensajes | Borrador técnico. [A] registra acuerdos de sesión. [P], [D] y [V] conservan autoridad distinta. |
| G · [docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:3>) | 17/10/2026 · L3–4 | 0.1, R2 y QG1 candidatos | Generaciones y transferencia | Propuesta pendiente de implementación. L35–43 separa hipótesis de convenciones. |
| DF · [docs/diseno_fisico.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/diseno_fisico.md:1>) | fecha no verificable · L1–18 | diseño del núcleo | Geometría y operadores | Traducción operativa de ecuaciones y parámetros de prueba. En Git, 20/10/2026 (4c1c2ea). |
| R · [docs/Trinity_Protocolo_Recursividad_R1_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Recursividad_R1_v0_1.md:1>) | fecha no verificable · L1–17 | R1 0.1 | Generaciones geométricas | Protocolo de una transición G0→G1. Corrida fechada el 17/10 en VER, L3–7. En Git, 20/10/2026 (4c1c2ea). |
| QG · [docs/Trinity_Protocolo_3Q_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_3Q_v0_1.md:1>) | fecha no verificable · L1–27 | 3Q 0.1 | Operadores y orden | Protocolo numérico. Corrida fechada el 17/10 en VER, L39–43. En Git, 20/10/2026 (4c1c2ea). |
| QT · [docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md:1>) | fecha no verificable · L1–29 | 3Q Entanglement 0.1 | Operadores y orden | Familia de pruebas analíticas/deterministas. Corrida fechada el 17/10 en VER, L83–87. En Git, 20/10/2026 (4c1c2ea). |
| VER · [docs/verificacion.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/verificacion.md:3>) | fecha no verificable · L3–7, L39–43 y L83–87 | registro acumulado | Procedencia experimental | Fechas de corridas y alcance de verificación. No constituye aprobación general del diseño. |
| E · [docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:3>) | 18/10/2026 · L3–10 | 0.1 | Geometría visual | Errata operativa del prototipo. Preserva la referencia y la intención visual pendiente. |
| A1 · [docs/Trinity_Protocolo_Arquitectura_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_1.md:1>) | 18/10/2026 · L1–7 | arquitectura 0.1 | Geometría, mundos y mensajes | Protocolo de comportamiento acotado y sus decisiones de prueba. |
| A2 · [docs/Trinity_Protocolo_Arquitectura_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_2.md:1>) | 18/10/2026 · L1–9 | arquitectura 0.2 | Arquitectura aritmética | Protocolo integrado. Preserva interfaces, referencias y límites de v0.1. |
| PF · [experiments/poisson_v0_3.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/poisson_v0_3.md:1>) | 18/10/2026 · L1–18 | Poisson 0.3 | Arquitectura numérica | Decisiones experimentales, una malla y referencia externa. |
| PO · [experiments/poisson_v0_4_regional.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/poisson_v0_4_regional.md:1>) | fecha no verificable · L1–23 | Poisson 0.4 regional | Arquitectura numérica | Protocolo de barrido con núcleos nuevos y piloto separado. En Git, 20/10/2026 (4c1c2ea). |
| O · [docs/Trinity_Optimizacion_Autonomia_Diseno.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Optimizacion_Autonomia_Diseno.md:1>) | fecha no verificable · L1–14, L41–74 | Poisson 0.5–0.6 | Contratos regionales, mundos y Tiers | Diseño experimental clásico separado. En Git, 20/10/2026 (4c1c2ea). |
| RM · [docs/RESEARCH_ROADMAP.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/RESEARCH_ROADMAP.md:70>) | fecha no verificable · §§1–6, L70–191. §Cierre, L201 | agenda sin versión propia | Geometría y transferencias | Agenda abierta. El 19/10/2026 fecha el cierre clásico del apartado final, no toda la agenda. |
| SP · [references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:5>) | 23/10/2026 · L5–21 | SID 0.1 | SID | Especificación propuesta para revisión. Las reglas nuevas están marcadas [P]. |
| SF · [docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:3>) | 23/10/2026 · L3–9 y L33–44 | SID físico 0.1 | SID | Diseño de perfil implementable. Distingue recomendaciones de reglas históricas. |
| S · [docs/Trinity_Protocolo_SID_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:1>) | fecha no verificable · L1–16 | SID 0.1 | SID | Perfil operativo sid-regional-strict-v1. En Git, 28/10/2026 (f296e4f). |
| SE · [experiments/sid_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/sid_v0_1.md:1>) | fecha no verificable · L1–19 | malla SID 0.1 | SID y evaluación | Protocolo histórico. En Git, 28/10/2026 (f296e4f). |
| C · [references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:4>) | 23/10/2026 · L4–7 | CRC 0.1 | CRC | Borrador de investigación. Candidaturas y agenda P01–P15. |
| I · [docs/Trinity_Investigacion_Estructura_Optima_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:3>) | 24/10/2026 · L3–5 | 0.1 | Estructura, SID, CRC y cuántica | Análisis de investigación y respuestas condicionadas. Sin adopción de arquitectura. |
| SC · [docs/Trinity_SID_CRC_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:1>) | fecha no verificable · L1–14 | SID+CRC 0.2 | SID, CRC y ejecución | Perfil descrito con base anterior del 28/10. En Git, 02/11/2026 (5b1a125). |
| CE · [experiments/crc_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/crc_v0_2.md:1>) | fecha no verificable · L1–21 | CRC 0.2 | Diseño experimental CRC | Malla congelada distinta de la histórica SID. En Git, 02/11/2026 (5b1a125). |
| Q0 · [references/Trinity_Propuesta_Red_Neuronal_Cuantica_Concentracion_Direccional_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_Red_Neuronal_Cuantica_Concentracion_Direccional_v0.1.md:4>) | 24/10/2026 · L4–6 | 0.1.0 | QCD | Hipótesis y formalización inicial. Incluye los antecedentes continuo y discreto. |
| Q2 · [references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md:7>) | 24/10/2026 · L7–9 y L733–741 | 0.2.0 | QCD | Edición formal e ilustrada, propuesta y pendiente de validación. Misma fecha declarada que QCD 0.1.0. |
| ND · [references/Trinity_QCD_v0.2/Trinity_QCD_Agenda_Necesidades_Definitorias.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Agenda_Necesidades_Definitorias.md:5>) | 06/11/2026 · L5–7 y L22 | agenda ND-01–19 | QCD | Agenda abierta. Separa PENDIENTE, PROPUESTA, APROBADA y VALIDADA. |
| P1 · [docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md:3>) | 09/11/2026 · L3–11 | informe ND 0.1 | QCD | Propuesta de investigación con paseo recomendado como primer modelo. |
| RF · [docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:3>) | 09/11/2026 · L3–20 | informe ND 0.2 | QCD | Reformulación explícita del informe ND. No es una aprobación de la formalización QCD. |
| QA · [docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:3>) | 10/11/2026 · L3 y L439–449 | ampliación v0.2 A1 | QCD y CRC | Propuesta de aprendizaje, memoria, participación y pruebas diagnósticas. |
| Q3 · [publication/qcd/v0.3.0/formalizacion.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:20>) | 10/11/2026 · fecha de corte, L20–22 | QCD 0.3.0 | QCD y arquitectura | Fuente maestra para revisión científica. La cabecera conserva r3. |
| Q3B · [publication/qcd/v0.3.0/sections-07-13.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:20>) | 10/11/2026 · corte heredado de Q3, L20–22 | QCD 0.3.0, §§7–13 | QCD y contratos | Parte de la misma edición. L312–328 declara el estado y alcance. |
| Q3C · [publication/qcd/v0.3.0/annexes.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/annexes.qmd:77>) | 10/11/2026 · corte en Q3 y anexo C, L77 | QCD 0.3.0, anexos | QCD y trazabilidad | Registro de decisiones de consolidación propuestas, entre ellas DC-01–DC-10. |
| Q3R · [publication/qcd/v0.3.0/README.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/README.md:1>) | 10/11/2026 · edición base L1–4. R2–r4 L85–126, sin fecha propia | 0.3.0 · r2/r3/r4 editoriales | QCD, revisiones de publicación | Cadena editorial documentada. Aprobaciones científica y editorial humanas pendientes. |
| ER · [publication/qcd/v0.3.0/edition_overrides.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/edition_overrides.json:1>) | fecha no verificable · L1–8 | migración editorial r4 | QCD, procedencia | Registro de hashes y autorización editorial. No cambia cláusulas científicas. |
| QJ · [publication/qcd/v0.3.0/contracts.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/contracts.json:23>) | 10/11/2026 · corte heredado de Q3. Estado propio L23–24, L126–127 | 0.3.0, contratos candidatos | QCD y formatos | Interfaces e invariantes propuestos. Casos finitos. |
| QS · [publication/qcd/v0.3.0/episode.schema.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/episode.schema.json:3>) | 10/11/2026 · edición 0.3.0 según L3 y Q3, L20–22 | EpisodePlan, esquema 1 | QCD e intercambio | Esquema exacto finito de A1. L91–96 fija evaluación exacta y shots nulo. |
| QE · [experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md:4>) | 10/11/2026 · L4–6 y L12–21 | plan exploratorio 0.1.0 | QCD y métricas | Propuesta para revisión. Prerregistro pendiente en la fuente. |
| QX · [experiments/qcd/README.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:1>) | fecha no verificable · L1–5 y L66–86 | ejecutable 0.2.0 | QCD, P1–P5 | Registra decisiones acordadas para la campaña del 11/11. En Git, 11/11/2026 (763042f). |
| QXT · [experiments/qcd/traceability.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/traceability.md:21>) | fecha no verificable · L21–35 | trazabilidad 0.3.0 y campaña P1–P5 | QCD y registro | Convenciones de resultados. La fecha 11/11 corresponde a la campaña. En Git, 11/11/2026 (763042f). |
| P6 · [experiments/p6/source_protocol_v0.1.0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/source_protocol_v0.1.0.md:3>) | 11/11/2026 · L3–6 y L381–391 | propuesta P6 0.1.0 | QCD, P6 | Propuesto, no ejecutado como esa edición. Condiciones de congelación y confirmación. |
| P6X · [experiments/p6/protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:1>) | fecha no verificable · L1–9, 11/11 fecha el plan base | P6 0.2.1 | QCD, P6 y contratos | Protocolo operativo de plan acordado. r0.2.1 modifica orquestación. En Git, 11/11/2026 (7c03567). |
| PJ · [experiments/p6/traceability.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/traceability.md:1>) | fecha no verificable · L1–16 | trazabilidad P6 | QCD y contratos | Alcance de mecanismos y validación. En Git, 11/11/2026 (7c03567). |
| PU · [docs/Trinity_Plataforma_Unificada_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:1>) | fecha no verificable · L1–7, 12/11 fecha el plan | plataforma unificada 0.1 | Integración | Descripción operativa de adaptadores, capacidades y contratos. |
| UV · [docs/Trinity_Unificacion_Verificacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Unificacion_Verificacion_v0_1.md:13>) | 12/11/2026 · L13 | plataforma unificada 0.1 | Integración | Registro de cierre técnico exploratorio. |
| PX · [experiments/platform/protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/platform/protocol.md:1>) | 12/11/2026 · L1–4 | unificación exploratoria 0.1 | Integración | Protocolo de contratos, control y comparación descriptiva. |
| TU · [experiments/tu/protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:3>) | 12/11/2026 · L3–9 | TU-0.1 | TU, experimentos y métricas | Fecha de formulación. Propuesta de diseño. Se conserva su hash fuente. |
| TS · [experiments/tu/source.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/source.json:2>) | fecha no verificable · L2–4 | registro de procedencia | TU | Origen y SHA-256 del protocolo conservado. |
| MET · [experiments/tu/metrics.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/metrics.json:2>) | fecha no verificable · L2–12. Relación con TI, L11–15 | catálogo TU-0.1, 41 códigos | TU y métricas | Definiciones estructuradas. CAL-03 en L122–127 y ROB-04 en L212–217. |
| TI · [docs/Trinity_TU_Implementacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:3>) | fecha no verificable · L3–20 | implementación experimental TU-0.1 | TU y contratos | Documenta perfiles, restricciones y métodos. No enmienda el protocolo de formulación. |
| TV · [docs/Trinity_TU_Verificacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:13>) | fecha no verificable · L13–26 y L67–85, corridas 12/11 | verificación TU-0.1 | TU, límites y evidencia | Conformidad con límites declarados, anterior a los pilotos que cita el programa. |
| T1 · [docs/Trinity_TU_Pilotos_20261113.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Pilotos_20261113.md:1>) | fecha no verificable · L1–7 y L54–56, corte de corridas 13/11 | pilotos iniciales TU-0.1 | TU y métricas | Informe preliminar de pilotos y cobertura. El sufijo no certifica fecha de redacción. |
| T2 · [docs/Trinity_TU_Pilotos_20261113_v002.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Pilotos_20261113_v002.md:1>) | fecha no verificable · L1–14 y L59–65, corte de corridas 13/11 | pilotos TU-0.1, revisión 2 | TU y métricas | Cierre actualizado, conserva cortes y cuotas lógicas por perfil. |
| TM · [publication/tu/v0.1.0/manuscript.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/manuscript.qmd:12>) | 13/11/2026 · corte declarado en TMD, L12 | pilotos TU, edición v0.1.0 | TU y métricas | Informe exploratorio. Delimita estimandos del piloto. |
| TMD · [publication/tu/v0.1.0/publication.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/publication.json:12>) | 13/11/2026 · fecha de corte, L12–14 | metadatos de edición piloto | TU | Distingue corte y estado de pilotos de la aprobación. |
| TP · [docs/Trinity_TU_Programa_Principales_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:1>) | fecha no verificable · L1–3 y L13–29 | programa principal TU-0.1 | TU, prerregistro y análisis | Protocolo de operación y puertas del programa, separado de la definición de cada corrida. |
| TPJ · [experiments/tu/main_program_20261113_v001.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/main_program_20261113_v001.json:4>) | 14/11/2026 · L4, creación UTC. 13/11 en America/Mexico_City | definición v001 | TU, programa | Marca de creación de la definición, no fecha de aprobación científica. |
| TR · [publication/tu/results_20261114_v001/README.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/results_20261114_v001/README.md:1>) | 14/11/2026 · fecha de corte, L1 | resultados v001 | TU | Edición de resultados para el corte. No sustituye contratos congelados. |

Los protocolos 3Q/R1 y SID se ordenan por sus relaciones explícitas, no por fecha de redacción inferida de una corrida. En QCD, las revisiones r2–r4 descritas en el README son editoriales. Las fichas de diseño siguen vinculadas al corte científico del 10/11. En TU se distingue el protocolo formulado el 12/11, los perfiles de apertura, los cortes de pilotos y la fecha UTC de creación del programa de principales. [Revisiones editoriales QCD, L85–126](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/README.md:85>) · [Definición del programa TU, L1–5](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/main_program_20261113_v001.json:1>).

## B. Índice de discrepancias

| Identificador | Tema | Documentos 1 / 2 (claves de A) | Tipo de conflicto o diferencia | Estado de resolución |
|---|---|---|---|---|
| [DOC-001](#doc-001) | Identidad de las 259 esferas y cardinalidad de la unión | V / B | Matemática y semántica de identidad | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-002](#doc-002) | Cotas de los centros y envolvente de las bolas | V / B | Contradicción matemática | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-003](#doc-003) | Plano de los paralelos de latitud | V / E | Contradicción matemática entre prosa y ecuación | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-004](#doc-004) | Centroide volumétrico frente al centro de máxima holgura | PDF / I | Cambio de objetivo geométrico propuesto | Existe una propuesta posterior sin aprobación formal |
| [DOC-005](#doc-005) | Umbral de nacimiento y contención matemática | B / A1 | Cambio de criterio de aceptación | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-006](#doc-006) | Progenitoras de generaciones mixtas frente a frontera homogénea | B / G | Restricción de alcance genealógico | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-007](#doc-007) | Intersección superficial, nacimiento volumétrico y autorización | PDF / B | Ampliación compatible de predicados geométricos | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-008](#doc-008) | Geometría inmutable y movimiento en escenarios P6/TU | B / P6 | Cambio de alcance y frontera de identidad | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-009](#doc-009) | Cúbit por esfera frente a registro de posiciones | PDF / Q2 | Cambio de modelo físico en propuestas distintas | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-010](#doc-010) | Preparación 3Q, acoplamiento de pares y entrelazamiento | QG / QT | Cambio de instancia y condición inicial | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-011](#doc-011) | Registro cuántico acumulado y canal de frontera | PDF / G | Ampliación compatible de transformaciones | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-012](#doc-012) | Cooperación entre pares sin hija regional | A2 / SF | Diferencia de contrato de enrutamiento | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-013](#doc-013) | Cobertura de mensajes y versión de la carga | A1 / A2 | Ampliación compatible del contrato de transporte | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-014](#doc-014) | Firma SID como conjunto frente a secuencia con multiplicidad | SP / SF | Cambio de formulación del manifiesto de lecturas | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-015](#doc-015) | Reuso por revisión exacta y equivalencia por valor | SP / S | Especialización del contrato de validez | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-016](#doc-016) | DAG estricto frente a ciclos explícitos y recurrencia por épocas | S / SC | Ampliación compatible de dependencias | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-017](#doc-017) | Selección del ejecutor por coste integral frente a binding autorizado | SP / S | Restricción de planificación SID | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-018](#doc-018) | Dominio y medida del campo de relevancia | C / SC | Especialización espacial y de unidades | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-019](#doc-019) | Composición de señales CRC y prioridad ante costes y equidad | C / SC | Cambio de política de planificación | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-020](#doc-020) | Respaldo ante masa cero, caducidad y ausencia de elegibles | SC / Q3 | Diferencia de contrato de decisión entre CRC y QCD | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-021](#doc-021) | Paseo direccional frente a participación coherente de servicios | P1 / RF | Cambio de arquitectura y contrato de referencia | Existe una propuesta posterior sin aprobación formal |
| [DOC-022](#doc-022) | Papel computacional de H frente a un enlace de linaje opcional | B / P1 | Cambio de interpretación arquitectónica | Existe una propuesta posterior sin aprobación formal |
| [DOC-023](#doc-023) | Masa de referencia y logit con el mismo símbolo s | RF / QA | Cambio de nomenclatura matemática | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-024](#doc-024) | Enmascarar alternativas frente a cambiar la dimensión de Fourier | QA / QE | Cambio de contrato de lectura en el diagnóstico A1 | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-025](#doc-025) | Valor nulo o cero en el contador de shots exactos | QJ / QXT | Cambio de convención de intercambio | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-026](#doc-026) | Umbrales de aprendizaje A1 frente a aceptación de una campaña exploratoria | QA / QX | Cambio de criterio experimental | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-027](#doc-027) | Alcance de las ablaciones espaciales de P6 | P6 / PU | Ampliación compatible del significado de geometría | No es una contradicción real; corresponde a una ampliación compatible |
| [DOC-028](#doc-028) | Garantía de antigüedad del dispatcher y admisión TU | SC / TI | Diferencia de política y garantías entre perfiles | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-029](#doc-029) | Definición de B2 como óptimo dinámico o referencia instantánea | TU / TI | Cambio de alcance del oráculo | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-030](#doc-030) | Índices P04 para consultas nuevas, compilación y mantenimiento | TU / TI | Cambio de alcance en la variante de topología | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-031](#doc-031) | Recuperación de nivel de servicio frente a finalización de trabajo afectado | TU / TM | Cambio de criterio operacional de una métrica | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-032](#doc-032) | Regret de P03 y la información admisible del óptimo de referencia | MET / TM | Tensión semántica de métrica y comparador | Contradicción vigente sin resolución |
| [DOC-033](#doc-033) | Evaluaciones por episodio de actualización frente a acumulado de P02 | TU / TM | Cambio de ventana y agregación de medida | Resuelta únicamente para un prototipo o perfil específico |
| [DOC-034](#doc-034) | Revocación de acceso durante una acción comprometida | TU / TI | Cambio de semántica de permisos y momento de commit | Resuelta únicamente para un prototipo o perfil específico |

## C. Discrepancias documentales detalladas

<a id="doc-001"></a>

### DISCREPANCIA DOC-001 — Identidad de las 259 esferas y cardinalidad de la unión

Documento 1: "references/Esferas_Cartesianas_v2_0.md"

Fecha del documento: 17/10/2026.

Ubicación: §4.3, unión y total, L90–94. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:90>).

Declaración citada:

````text
«
Para evitar la renderización duplicada y el sobrelapado de mallas, la estructura completa $\mathcal{E}$ comprende la unión de **7 conjuntos de esferas geométricamente únicos**:

$$\mathcal{E} = \mathcal{V}_0 \cup \left( \bigcup_{k=1}^{3} \mathcal{V}_k \right) \cup \left( \bigcup_{k=1}^{3} \mathcal{H}_k \right)$$

*   **Total de esferas en la escena 3D**: $7 \text{ planos} \times 37 \text{ esferas/plano} = 259 \text{ esferas}$.
»
````

Documento 2: "references/Trinity_Comportamiento_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §2.2, geometría base, L123. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:123>).

Declaración citada:

````text
«
La especificación visual *Esferas Cartesianas de la Vida en 3D*, v2.0 (17-10-2026), define una retícula hexagonal local de rango tres con 37 centros, proyectada sobre siete conjuntos de orientación. La cifra \(7\times37=259\) describe **instancias generadas por esos conjuntos**, no demuestra por sí sola que existan 259 bolas de centro y radio distintos; coincidencias adicionales requieren deduplicación geométrica si se interpretan como un único objeto.
»
````

Explicación de la discrepancia:

Matemática y semántica de identidad. El documento visual llama únicos a los siete conjuntos y da el producto 7×37 como total de la unión. La unicidad de los conjuntos como conjuntos no implica disjunción de sus elementos. Comportamiento cuenta instancias y advierte de coincidencias. En el origen ya basta un centro común para refutar la lectura de 259 bolas distintas. La errata fija 229 bolas por centro y radio, con multiplicidades 220×1, 8×4 y 1×7. Conservar módulos e identidades afecta genealogía y permisos aun cuando coincidan centros.

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md" · 18/10/2026 · §Resoluciones, DOC-SEED-COUNT, L16. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:16>).

````text
«
| DOC-SEED-COUNT | La fuente llama únicas a las 259 esferas de 7 grupos de 37; algunas posiciones coinciden. | Distinguir **259 instancias** (IDs y linajes) de **229 bolas geométricas distintas**. La cuenta independiente agrupa coincidencias exactas esperadas en origen y ejes: `259 - 6 - 18 - 6 = 229`; multiplicidades: 220×1, 8×4, 1×7. No fusionar instancias. | Auditoría de semilla y referencia independiente por coincidencias de ejes; tolerancia normalizada `1e-12`. | Resuelta para interpretación y código; fuente original preservada. |
»
````

Posibilidades documentadas:

Contar instancias de generación o clases geométricas, según el objeto declarado. La errata preserva IDs y solo agrupa la cuenta geométrica. Ambas cuentas responden preguntas diferentes.

Consecuencias para futuras pruebas:

Una comprobación matemática puede contar coincidencias de las retículas rotadas y una de conformidad puede comprobar que el recuento geométrico no fusione registros.

<a id="doc-002"></a>

### DISCREPANCIA DOC-002 — Cotas de los centros y envolvente de las bolas

Documento 1: "references/Esferas_Cartesianas_v2_0.md"

Fecha del documento: 17/10/2026.

Ubicación: §7, condiciones de exactitud, condición 4, L214. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:214>).

Declaración citada:

````text
«
4. **Envolvente esférica exterior**: El conjunto de centros de las esferas más externas de cada plano está estrictamente acotado por la esfera de radio $2r = 2.2$, y los bordes exteriores de los anillos envolventes yacen en la esfera $S_A$ de radio $A = 3.3$.
»
````

Documento 2: "references/Trinity_Comportamiento_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §8, condición 4 de exactitud, L127. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:127>).

Declaración citada:

````text
«
**Nota de trazabilidad [V].** En el texto visual de referencia se denomina \(A=3r\) a la cota de los centros de la retícula. Esa cota **no** delimita todas las bolas de radio \(r\): una bola cuyo centro está a \(3r\) del origen puede alcanzar \(4r\). La envolvente de cualquier semilla debe verificarse considerando **centro más radio**. Este documento señala la diferencia sin modificar silenciosamente la especificación fuente.
»
````

Explicación de la discrepancia:

Contradicción matemática. La condición visual acota centros exteriores por 2r y sitúa el borde en 3r. La fórmula de centros del mismo documento admite (q,s)=(3,0), con norma 3r. Añadir una bola de radio r da alcance radial 4r. Comportamiento distingue extensión de centros y contención de bolas completas. La diferencia modifica la escala admisible de una semilla en un anfitrión, en particular si se exige margen positivo.

[§2, retícula y alcance radial, L29–39 de Esferas_Cartesianas_v2_0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:29>) · [§Semilla e identidades, L93–95 de formalizacion.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:93>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md" · 18/10/2026 · §Resoluciones, DOC-ENVELOPE, L17. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:17>).

````text
«
| DOC-ENVELOPE | La fuente limita centros exteriores a `2r`, fija centros a distancia máxima `3r` y da una envolvente de bolas `3r`. | Usar la ecuación de centros: `max ||c_i|| = 3r`. Como cada bola tiene radio `r`, la cota de la **unión de bolas completas** es `max (||c_i|| + r) = 4r`. `A=3r` solo describe la extensión radial de centros; no contiene todas las bolas. La incrustación escala con `4r` y margen configurable. | Cálculo independiente de centro más radio y prueba de `embed_seed`; ningún módulo se acepta si sale de su envolvente. | Resuelta para interpretación y código; fuente original preservada. |
»
````

Posibilidades documentadas:

Usar 3r para describir centros y 4r para contener la semilla completa según la errata. Una subinstancia puede usar otro radio si su contención se certifica, como precisa la formalización QCD.

Consecuencias para futuras pruebas:

Se distingue por desigualdad geométrica de contención y por conformidad de una incrustación completa.

<a id="doc-003"></a>

### DISCREPANCIA DOC-003 — Plano de los paralelos de latitud

Documento 1: "references/Esferas_Cartesianas_v2_0.md"

Fecha del documento: 17/10/2026.

Ubicación: §3.2, paralelos, L61–63. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:61>).

Declaración citada:

````text
«
1.  **Paralelos (Líneas de Latitud)**: Para un valor fijo de colatitud $\phi_i = \frac{i \pi}{M_y}$ (con $i = 1, 2, \dots, M_y - 1$):
    $$\mathbf{P}_i(\theta) = \begin{pmatrix} u_{q,s} + r \sin\phi_i \cos\theta \\ v_{q,s} + r \cos\phi_i \\ r \sin\phi_i \sin\theta \end{pmatrix}, \quad \theta \in [0, 2\pi)$$
    Cada paralelo es una circunferencia en 3D de radio $r_i = r \sin\phi_i$ paralela al plano de la flor local.
»
````

Documento 2: "docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md"

Fecha del documento: 18/10/2026.

Ubicación: §Resoluciones, DOC-PARALLELS, L18. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:18>).

Declaración citada:

````text
«
| DOC-PARALLELS | La prosa orienta los paralelos al plano XY, pero la construcción fija `y` y genera el círculo en XZ. | En la versión 0.1 prevalecen las ecuaciones reproducibles: `y = y_c + r cos(phi)`, `rho = r sin(phi)`, círculo `(x_c + rho cos(t), y, z_c + rho sin(t))`, paralelo al plano XZ. Si se confirma que XY era la intención visual, una revisión futura debe cambiar explícitamente ejes, ecuaciones y pruebas. | Puntos de prueba satisfacen la esfera y mantienen `y` constante; variaciones de `x,z` describen el círculo. | Resuelta para interpretación del prototipo; intención visual original pendiente de revisión editorial. |
»
````

Explicación de la discrepancia:

Contradicción matemática entre prosa y ecuación. La prosa alinea el círculo de latitud con el plano de la flor local. La retícula se coloca en z=0 y la fórmula de un paralelo mantiene y constante mientras varían x y z. En ese marco la prosa apunta a XY y la ecuación a XZ. La elección afecta wireframe y convenciones de visualización, sin alterar por sí sola la retícula de centros.

[§3, centro de una esfera local, L43–45 de Esferas_Cartesianas_v2_0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Esferas_Cartesianas_v2_0.md:43>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md" · 18/10/2026 · §Límites, L37–40. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:37>).

````text
«
La resolución de DOC-PARALLELS fija qué ecuación sigue este prototipo; no determina
si el diseño visual pretendido era XY o XZ. La cuenta de 229 depende de que las
coincidencias se definan por posición y radio, no por identidad o linaje. La cota
`4r` aplica a bolas de radio `r` cuyos centros están a distancia no mayor de `3r`.
»
````

Posibilidades documentadas:

La errata adopta XZ para v0.1. Conserva una revisión de ejes, ecuaciones y pruebas como posibilidad condicionada a confirmar que XY era la intención visual.

Consecuencias para futuras pruebas:

La pertenencia a un plano se comprueba algebraicamente. La intención gráfica requiere evidencia autoral o editorial.

<a id="doc-004"></a>

### DISCREPANCIA DOC-004 — Centroide volumétrico frente al centro de máxima holgura

Documento 1: "references/Trinity_Propuesta_v0_1_1.pdf"

Fecha del documento: 14/10/2026.

Ubicación: §8.2, ecuación (14), folio 11, página física 12, líneas 44–50 de extracción. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_v0_1_1.pdf>).

Declaración citada:

````text
«
8.2. Construcción candidata por regiones interiores
   Proponemos una regla concreta para estudiar matemáticamente el crecimiento hacia dentro. Para una
intersección activa 𝐴 con 𝑉𝐴 > 0, consideramos la región convexa 𝐾𝐴 = ⋂𝑖∈𝐴 𝐵𝑖 y su centroide

                                                      1
                                            m𝐴 =        ∫ x 𝑑3 𝑥.                                             (14)
                                                     𝑉𝐴 𝐾𝐴
»
````

Documento 2: "docs/Trinity_Investigacion_Estructura_Optima_v0_1.md"

Fecha del documento: 24/10/2026.

Ubicación: §4.2, formulación de máxima holgura, L134–141. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:134>).

Declaración citada:

````text
«
**Respuesta recomendada para maximizar holgura geométrica:**

\[
\begin{aligned}
\max_{c,\delta}\quad&\delta\\
\text{sujeto a}\quad&\|c-c_i\|_2+\delta\le r_i,\quad i\in P.
\end{aligned}
\]
»
````

Explicación de la discrepancia:

Cambio de objetivo geométrico propuesto. La primera construcción fija el centro como primer momento normalizado del volumen común. La recomendación SOCP optimiza el mínimo margen respecto de todas las progenitoras. Pueden coincidir por simetría, como en las parejas iguales de R1, y separarse en configuraciones generales. Comportamiento enumera opciones y deja abierta la elección. La optimización resuelve el problema de máxima holgura bajo su propio objetivo. Su texto exige versionar la adopción de esa regla.

[§2.5, construcción general, L155–165 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:155>) · [§1, fórmula de pareja igual, L19–31 de Trinity_Protocolo_Recursividad_R1_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Recursividad_R1_v0_1.md:19>) · [§4.2, límites de adopción, L145–149 de Trinity_Investigacion_Estructura_Optima_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:145>).

Estado de resolución documental:

- Existe una propuesta posterior sin aprobación formal.

Evidencia de resolución (si existe):

No se encontró resolución formal documentada.

Posibilidades documentadas:

Centroide del volumen, centro de una bola interior máxima u otro punto interior. Con holgura positiva se conserva la fórmula de radio r_H=ηδ. La opción de máxima holgura necesita tratamiento de empates y certificado numérico para una adopción general.

Consecuencias para futuras pruebas:

Una comparación matemática o simulada de centros, radios y márgenes distingue las reglas una vez fijados progenitoras y criterio. Elegir el objetivo de diseño es previo a un juicio normativo.

<a id="doc-005"></a>

### DISCREPANCIA DOC-005 — Umbral de nacimiento y contención matemática

Documento 1: "references/Trinity_Comportamiento_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §2.3, contención de bolas cerradas, L137–143. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:137>).

Declaración citada:

````text
«
Una hija \(H=B(\mathbf c_H,r_H)\) está garantizadamente contenida en todas las progenitoras cuando:

\[
\boxed{\|\mathbf c_H-\mathbf c_i\|+r_H\le r_i\quad\text{para todo }i\in P.}
\]

Esta condición es necesaria y suficiente para la inclusión de una bola cerrada en cada bola progenitora. La mera tangencia o una intersección sin interior tridimensional no autoriza crear una hija de radio positivo.
»
````

Documento 2: "docs/Trinity_Protocolo_Arquitectura_v0_1.md"

Fecha del documento: 18/10/2026.

Ubicación: §H1, márgenes y generación, L47–53. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_1.md:47>).

Declaración citada:

````text
«
- Se verifica la bola completa con distancia entre centros más radio. Los márgenes
  se normalizan por el radio contenedor; una hija requiere margen >1e-12.
  Un margen no negativo <=1e-12 se marca `unresolved_near_boundary` y se rechaza.
  Las envolventes admiten contención exacta con margen cero; no se corrigen centros.
- La generación automática usa únicamente R1 para parejas de radios iguales.
  Las ternas y los radios desiguales usan candidatos explícitos certificados;
  no se presenta el promedio de centros como un centroide general.
»
````

Explicación de la discrepancia:

Cambio de criterio de aceptación. La desigualdad de inclusión permite igualdad. El protocolo distingue inclusión de la envolvente y certificación de una hija. Para la hija impone margen normalizado estrictamente mayor que 10⁻¹² y registra márgenes pequeños no negativos como no resueltos. Una candidata matemáticamente contenida puede quedar fuera de la construcción aceptada por ese perfil. La tolerancia no redefine la inclusión exacta.

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Protocolo_Recursividad_R1_v0_1.md" · fecha no verificable · §2, clasificación de fronteras, L62–74. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Recursividad_R1_v0_1.md:62>).

````text
«
Selección y admisibilidad son independientes. Una pareja seleccionada produce:

| Estado | Conducta |
| --- | --- |
| `generated` | Pareja circular, radio positivo y ambos márgenes/r > 1e-12; hija incorporada a G1 |
| `inactive_coincident` | d=0; volumen positivo, exclusión por la política de R1 |
| `inactive_tangent` | d=2r; volumen cero |
| `inactive_separate` | d>2r; volumen cero |
| `unresolved_near_boundary` | Pareja circular con candidato cuya contención positiva no se resuelve al umbral; candidato conservado e hija ausente de G1 |

La selección vacía genera G1 vacía. No se detectan ni activan automáticamente
otras parejas. La clasificación de fronteras reutiliza el contrato existente,
sin redondear distancias a coincidencia o tangencia.
»
````

Posibilidades documentadas:

Inclusión exacta de la bola cerrada, frente a aceptación operacional con margen certificado. R1 también requiere pareja circular de radio común. El protocolo distingue el caso de la envolvente, donde admite margen cero.

Consecuencias para futuras pruebas:

Conformidad contractual cerca de la frontera y verificación algebraica de contención son comprobaciones distintas. La simple inclusión no certifica admisión en ese perfil.

<a id="doc-006"></a>

### DISCREPANCIA DOC-006 — Progenitoras de generaciones mixtas frente a frontera homogénea

Documento 1: "references/Trinity_Comportamiento_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §4.3, regla genealógica candidata, L237–245. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:237>).

Declaración citada:

````text
«
### 4.3. Generación genealógica

La variable \(g\) registra generaciones dentro de un contexto por descendencia regional. Para una semilla de módulos puede adoptarse \(g=0\); si H nace de progenitoras con generaciones definidas, una convención posible es:

\[
g(H)=1+\max_{i\in P(H)}g(i).
\]

**[P]** Esta convención no constituye por sí misma una regla geométrica; sirve para construir un orden genealógico sin ciclos. Los módulos que inician un mundo interior reciben una generación local inicial, independiente de la generación externa de su envolvente.
»
````

Documento 2: "docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §3.1, frontera y simultaneidad, L47–56. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:47>).

Declaración citada:

````text
«
### 3.1 Frontera, selección y simultaneidad geométrica

Gn contiene exclusivamente los registros nacidos en n. El archivo acumulado An
contiene G0,...,Gn. Solo Gn puede aportar progenitoras a Gn+1. No se reutilizan
parejas antiguas ni se seleccionan parejas entre generaciones.

Antes de construir una transición se fija Sn, una lista de parejas no repetidas de
Gn. Todas las hijas se calculan desde una instantánea inmutable de Gn; ninguna
hija participa en su propia transición. La selección no se deduce automáticamente
de detectar una intersección.
»
````

Explicación de la discrepancia:

Restricción de alcance genealógico. La convención general 1+max(g) asigna una generación a progenitoras con generaciones definidas. La transición R2 restringe la selección a registros nacidos en Gn y descarta cruces de fronteras. Comportamiento no obliga a que todo constructor acepte pares de generaciones mixtas. R2 especializa el dominio y no redefine Tier ni impone la frontera a toda cooperación.

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md" · 17/10/2026 · §2, procedencia de las reglas, L35–43. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:35>).

````text
«
| Centroide, holgura, contracción y contención | Construcción candidata de Trinity y consecuencia matemática, verificadas en R1 |
| Progenitoras exclusivamente en Gn | Elección propuesta del protocolo R2 |
| Parejas circulares explícitas de radios iguales | Restricción de alcance heredada y elección R2 |
| Ciclo cuadrado, semillas y valores de eta | Elecciones del protocolo, sin rango universal |
| Un cúbit por registro de esfera y ancilla en cero | Hipótesis de representación y elección QG1 |
| Dos pulsos XX y ZZ, parametrizados por el solapamiento progenitor | Hipótesis de dinámica entre generaciones |
| Unitariedad, isometrías y canales CPTP | Estructuras de teoría cuántica estándar, fuentes al final |
| Orden tensorial, tolerancias, límites y estados de parada | Convenciones de implementación |
| Radios desiguales, fusión, selección óptima y mecanismo físico | Problemas pendientes |
»
````

Posibilidades documentadas:

Genealogía general ordenada por máximo y recurrencia síncrona de una frontera. La última necesita selección de parejas explícita y distingue el archivo acumulado del conjunto que puede reproducirse.

Consecuencias para futuras pruebas:

Una comprobación de conformidad distingue selección R2 de un registro de genealogía general. La selección general sigue siendo cuestión de diseño.

<a id="doc-007"></a>

### DISCREPANCIA DOC-007 — Intersección superficial, nacimiento volumétrico y autorización

Documento 1: "references/Trinity_Propuesta_v0_1_1.pdf"

Fecha del documento: 14/10/2026.

Ubicación: §3.1, activación, ecuación (1), folio 6, página física 7, líneas 8–11 de extracción. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_v0_1_1.pdf>).

Declaración citada:

````text
«
                               𝛼(𝐴; 𝒢) ∈ {0, 1},      𝛼(𝐴; 𝒢) = 1 ⟹ 𝐼𝐴 ≠ ∅.                                    (1)

No se exige la implicación inversa: es posible desactivar intersecciones para controlar redundancias, com-
plejidad u orden de procesamiento.
»
````

Documento 2: "references/Trinity_Comportamiento_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §2.3, intersección y contención, L131–143. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:131>).

Declaración citada:

````text
«
Para bolas progenitoras \(B_i=B(\mathbf c_i,r_i)\), su región común se expresa como:

\[
\Omega_P=\bigcap_{i\in P}B_i,\qquad |P|\ge 2.
\]

Una hija \(H=B(\mathbf c_H,r_H)\) está garantizadamente contenida en todas las progenitoras cuando:

\[
\boxed{\|\mathbf c_H-\mathbf c_i\|+r_H\le r_i\quad\text{para todo }i\in P.}
\]

Esta condición es necesaria y suficiente para la inclusión de una bola cerrada en cada bola progenitora. La mera tangencia o una intersección sin interior tridimensional no autoriza crear una hija de radio positivo.
»
````

Explicación de la discrepancia:

Ampliación compatible de predicados geométricos. La activación de un operador en la primera propuesta implica intersección de superficies. La condición de una hija se formula sobre bolas cerradas y volumen común. Una bola estrictamente dentro de otra tiene solapamiento volumétrico sin contacto superficial. El primer predicado gobierna activación, el segundo nacimiento. B además exige autorización separada para comunicar.

[§6.6, activación, L356–358 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:356>) · [§1, soporte de R1, L19–25 de Trinity_Protocolo_Recursividad_R1_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Recursividad_R1_v0_1.md:19>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_Investigacion_Estructura_Optima_v0_1.md" · 24/10/2026 · §4.4, predicados diferenciados, L168–176. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:168>).

````text
«
### 4.4 La admisibilidad superficial y la volumétrica no son la misma regla

R1, ecuación (1), exige intersección de superficies para activar operadores. R3 admite hijas por volumen común positivo. Si una bola pequeña está estrictamente dentro de otra, comparten volumen pero sus superficies no se cortan.

**Respuesta:** registrar predicados distintos:

- `surface_support_admissible`: soporte de la familia cuántica de R1.
- `positive_common_slack`: nacimiento volumétrico de R3.
- `authorized_transport`: uso operativo de un canal.
»
````

Posibilidades documentadas:

Soporte por superficie, construcción por contención y permiso de transporte. R1 usa parejas circulares en su constructor acotado. El orden de operadores se declara aparte de estos predicados.

Consecuencias para futuras pruebas:

Un caso de contención estricta distingue las condiciones matemáticas. Una prueba contractual puede distinguir permiso de comunicación de ambos certificados.

<a id="doc-008"></a>

### DISCREPANCIA DOC-008 — Geometría inmutable y movimiento en escenarios P6/TU

Documento 1: "references/Trinity_Comportamiento_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §2.6, invariabilidad, L167–169. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:167>).

Declaración citada:

````text
«
### 2.6. Invariabilidad de las esferas existentes [A]

La construcción de una nueva hija **no mueve ni cambia de radio** a sus progenitoras. La geometría individual, una vez registrada, permanece fija en este modelo. La creación de más módulos modifica la colección de objetos, no la identidad geométrica de los anteriores.
»
````

Documento 2: "experiments/p6/source_protocol_v0.1.0.md"

Fecha del documento: 11/11/2026.

Ubicación: §5.2, familias F2 y F3, L134–135. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/source_protocol_v0.1.0.md:134>).

Declaración citada:

````text
«
| F2 | Espacial | Módulos, zonas u objetos cambian de posición, solapan regiones o dejan de estar contenidos | Geometría y actualización |
| F3 | Autorización | Permisos revocados, expirados, versión incompatible, cambio de anfitrión | Contratos y mediación |
»
````

Explicación de la discrepancia:

Cambio de alcance y frontera de identidad. La arquitectura de comportamiento fija geometría individual después del registro. F2 propone escenarios donde módulos, zonas u objetos cambian posición. El protocolo P6 versiona/reconstruye el registro por evento y mantiene contención. P04-A de TU también contempla movimiento y cambio de anfitrión. La transición entre snapshots es un contrato particular de escenario. Sin una regla general de identidad entre snapshots, estos documentos no autorizan cambiar centro o radio de una esfera existente en el núcleo.

[§Comportamiento por prueba, P04-A, L58 de Trinity_TU_Implementacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:58>) · [§Geometría y topología, cambios públicos, L94–99 de Trinity_Plataforma_Unificada_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:94>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"experiments/p6/protocol.md" · fecha no verificable · §Mundo y semántica, snapshots de eventos, L43–47. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:43>).

````text
«
Antes de cada decisión se aplican eventos observables; después de la propuesta
se aplican eventos de frontera y se revalidan snapshot, proveedor, permiso,
caducidad exclusiva, versión, ruta, precondiciones y alcance. Un snapshot
obsoleto se rechaza completo. Un movimiento reconstruye un registro válido;
las regiones de responsabilidad permanecen contenedoras de sus miembros.
»
````

Posibilidades documentadas:

Registro fijo en el modelo de comportamiento y perturbaciones espaciales entre snapshots válidos en P6/P04-A. Queda por distinguir en la arquitectura general reubicación de una identidad geométrica, reemplazo por otra entidad y movimiento de objetos del escenario.

Consecuencias para futuras pruebas:

Conformidad de contención, revisión, rutas y decisiones obsoletas tras un evento. Para juzgar identidad geométrica entre snapshots se necesita su regla normativa.

<a id="doc-009"></a>

### DISCREPANCIA DOC-009 — Cúbit por esfera frente a registro de posiciones

Documento 1: "references/Trinity_Propuesta_v0_1_1.pdf"

Fecha del documento: 14/10/2026.

Ubicación: §3.2, ecuación (2), folio 6, página física 7, líneas 26–36 de extracción. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_v0_1_1.pdf>).

Declaración citada:

````text
«
3.2. Subsistemas y estructura completa
   Se asocia inicialmente un cúbit ℋ𝑖 ≃ ℂ2 a cada esfera. La representación de primera generación
queda determinada por

                                                                       𝑁
                                   ℳ = (𝒢, ℋ, ℐ, 𝒰, ℛ),        ℋ = ⨂ ℋ𝑖 .                                      (2)
                                                                      𝑖=1

Aquí 𝒰 es la familia de operaciones activadas y ℛ una familia de reglas entre generaciones. Más adelan-
te deberán añadirse las condiciones iniciales, el calendario de ejecución y los observables de salida. La
expresión (2) es una convención estructural del modelo, no un teorema de mecánica cuántica.
»
````

Documento 2: "references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md"

Fecha del documento: 24/10/2026.

Ubicación: §3.2, espacio de rutas y registros, L184–200. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md:184>).

Declaración citada:

````text
«
Sea \(K_i\) el número de regiones direccionales de la esfera \(S_i\). La base del espacio de rutas es

\[
\mathcal B_R=\{|i,k\rangle:
1\le i\le N,\ 1\le k\le K_i\}.
\]

Definimos

\[
\mathcal H_R=\operatorname{span}(\mathcal B_R).
\]

Añadimos un registro de control de transición ("moneda cuántica") \(\mathcal H_C\) y opcionalmente un registro de datos cuánticos \(\mathcal H_D\):

\[
\boxed{\mathcal H=\mathcal H_R\otimes\mathcal H_C\otimes\mathcal H_D.}
»
````

Explicación de la discrepancia:

Cambio de modelo físico en propuestas distintas. El PDF toma un factor de dimensión dos por esfera, con dimensión 2^N en la representación inicial. El paseo QCD construye una base de posiciones/direcciones y la multiplica por control y datos. La cantidad de esferas no fija por sí sola su dimensión final. Son representaciones de objetos distintos. La revisión que elige SELECT dentro de QCD se trata aparte en DOC-021.

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_Investigacion_Estructura_Optima_v0_1.md" · 24/10/2026 · §1, distinción de espacios, L15–17. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:15>).

````text
«
1. **La geometría debe generar información operacional identificable.** Si el campo o el operador utilizan únicamente atributos ya compilados a un grafo, ese grafo puede reproducirlos. La comparación pertinente incluye un control con esos mismos atributos.
2. **SID resuelve validez; CRC propone decisiones.** La relevancia no habilita dependencias, no permite mezclar revisiones y no certifica respuestas.
3. **La propuesta original y la direccional usan espacios de estados distintos.** Un cúbit por esfera produce un producto tensorial; un caminante distribuido entre esferas produce un espacio de posiciones cuya dimensión crece como el número de puertos. Una simulación pequeña del segundo no acredita las capacidades del primero.
»
````

Posibilidades documentadas:

Producto de subsistemas locales para acoplamientos entre esferas, o espacio de posiciones para un caminante. Las dos fuentes los presentan como elecciones de modelado.

Consecuencias para futuras pruebas:

Un cálculo de dimensiones y observables identifica el contrato que cumple cada modelo. Una comparación empírica requiere una tarea que justifique el mapeo.

<a id="doc-010"></a>

### DISCREPANCIA DOC-010 — Preparación 3Q, acoplamiento de pares y entrelazamiento

Documento 1: "docs/Trinity_Protocolo_3Q_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: Introducción, alcance de la preparación, L10–14. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_3Q_v0_1.md:10>).

Declaración citada:

````text
«
Verificar que dos operaciones de pareja, parametrizadas por solapamientos de
esferas y con generadores no conmutativos, producen estados diferentes al invertir
su orden. El registro tiene tres cúbits; para la preparación elegida, la dinámica
admite una descripción efectiva de dos cúbits. Se comprobará explícitamente la
separabilidad del tercero.
»
````

Documento 2: "docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §1, objetivo, procedencia y alcance, L8–14. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md:8>).

Declaración citada:

````text
«
## 1. Objetivo, procedencia y alcance

Verificar las predicciones analíticas de dos operaciones de pareja sobre |00+>,
comparar ambos órdenes y caracterizar nueve separaciones simétricas. AB produce
entrelazamiento genuinamente tripartito en el dominio principal; BA conserva la
separabilidad de 3 respecto a 12. El caso anterior con |000> conserva su identidad
y se utiliza como control.
»
````

Explicación de la discrepancia:

Cambio de instancia y condición inicial. La lectura reducida del ensayo anterior depende de la preparación. El protocolo posterior toma |00+⟩ y estudia entrelazamiento genuinamente tripartito en AB y separabilidad de 3 respecto de 12 en BA. Conserva |000⟩ como control. Los generadores de pares no adquieren soporte fundamental de tres cuerpos por producir un estado tripartito.

[§7.2, soportes y orden, folio 11, página física 12, líneas 10–13 de extracción de Trinity_Propuesta_v0_1_1.pdf](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_v0_1_1.pdf>) · [§2, separación de instancias, L25–39 de Trinity_Protocolo_3Q_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_3Q_v0_1.md:25>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md" · fecha no verificable · §1, distinción de elecciones y límites, L16–29. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md:16>).

````text
«
| Elemento | Procedencia | Alcance |
| --- | --- | --- |
| Intersecciones, volumen y fracción para bolas iguales | Definición existente | Propuesta Trinity, ecuaciones (5)-(6) |
| Regla theta=lambda*g | Hipótesis propuesta | Ecuación (7); se verifica su cálculo, no un mecanismo físico |
| Generadores XX12 y ZZ23 | Definición existente | Sección 7.2 |
| Geometría, selección, preparación, fortalezas, observables y malla | Elección del protocolo | Familia definida en este documento |
| Entropía, negatividad, clasificación pura y 3-tangle | Definiciones existentes | Teoría cuántica; referencias bibliográficas al final |
| Orden tensorial, umbrales, precisión y formato de registro | Convención de implementación | Contratos de este protocolo |
| Asimetría completa, ruido, triples, generaciones y utilidad comparativa | Problema pendiente | Roadmap; sin inferencias a partir de esta verificación |

No se implementan interacciones fundamentales de tres cuerpos, radios diferentes,
canales adicionales, hardware ni generaciones. La palabra dinámica se refiere a
la composición secuencial declarada, sin asignar tiempos físicos ni un Hamiltoniano
continuo. El número de cúbits entrelazados no identifica la cardinalidad de una
»
````

Posibilidades documentadas:

Ensayo de orden con la preparación anterior y familia simétrica o fija con |00+⟩. El PDF permite calendarios explícitos y señala la no conmutatividad genérica de los generadores. La instancia de tangencia/espaciado pertenece a cada protocolo.

Consecuencias para futuras pruebas:

Una comprobación analítica del estado reducido o de 3-tangle distingue las preparaciones y calendarios. No hace falta escoger una como regla universal.

<a id="doc-011"></a>

### DISCREPANCIA DOC-011 — Registro cuántico acumulado y canal de frontera

Documento 1: "references/Trinity_Propuesta_v0_1_1.pdf"

Fecha del documento: 14/10/2026.

Ubicación: §8.4, estados entre generaciones, folio 12, página física 13, líneas 50–58 de extracción. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_v0_1_1.pdf>).

Declaración citada:

````text
«
8.4. Estados cuánticos entre generaciones
    El nivel 𝑛 posee un espacio ℋ𝑛 de dimensión 𝐷𝑛 . Si la generación siguiente incorpora grados de
libertad, una transferencia de estados puros puede describirse por una isometría 𝑉𝑛 ∶ ℋ𝑛 → ℋ𝑛+1 que
satisface 𝑉𝑛† 𝑉𝑛 = 𝕀ℋ𝑛 , lo cual exige 𝐷𝑛+1 ≥ 𝐷𝑛 . Una implementación natural consiste en añadir ancillas
con un estado fijo y actuar con una unidad conjunta.
    Si la jerarquía reduce grados de libertad, no existe una isometría preservadora de información para
todos los estados desde un espacio de mayor dimensión a uno de menor dimensión. Debe utilizarse una
descripción con matrices de densidad y un canal ℰ𝑛 ∶ 𝒟(ℋ𝑛 ) → 𝒟(ℋ𝑛+1 ) completamente positivo y
preservador de traza. Por ejemplo, ℰ𝑛 (𝜌) = Trdescartados [𝑊 𝜌𝑊 † ] cuando la transformación lo permita.
»
````

Documento 2: "docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §5.3, mapa de frontera, L239–245. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:239>).

Declaración citada:

````text
«
Para estudiar una transformación Gn -> Gn+1 se prepara el mismo conjunto de
ancillas y se descartan TODAS las progenitoras después de sus pulsos:

\[
\Phi_n(\rho_n)=\operatorname{Tr}_{G_n}
\left[U_n(\rho_n\otimes|0\cdots0\rangle\langle0\cdots0|)U_n^\dagger\right].
\]
»
````

Explicación de la discrepancia:

Ampliación compatible de transformaciones. La propuesta inicial distingue una isometría hacia un espacio mayor de un canal cuando se reducen grados de libertad. R2/QG1 concreta traza parcial de progenitoras, y en el modelo acumulado las mantiene durante la evolución ampliada. Con el mismo calendario y sin interacción futura con ancestros, la reducción puede coincidir. Con reutilización de ancestros no se garantiza una dinámica cerrada en la frontera.

[§Modelo acumulado, isometría, L188–204 de Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:188>) · [§6.2, familia alternativa, L305–321 de Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:305>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md" · 17/10/2026 · §5.3, pérdida de información y equivalencia, L255–265. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:255>).

````text
«
Por construcción, Phi es CPTP. Los padres se descartan una vez al final; no se
aplican canales independientes por hija ni se usa rho_i tensor rho_j para
reemplazar un estado conjunto posiblemente correlacionado. Si no nacen hijas,
el espacio de salida geométrica es trivial y la simulación termina explícitamente.

Este modelo tiene una semántica de pérdida de información diferente de la del
archivo cuántico acumulado. Si se usa la misma secuencia de operaciones de frontera,
puede contrastarse con reducir el modelo acumulado: los ancestros que ya no
interactúan pueden trazarse antes o después sin cambiar el resultado restante.
Si se reintroducen interacciones con ancestros, esa equivalencia deja de estar
garantizada y no se asumirá dinámica cerrada sobre la frontera.
»
````

Posibilidades documentadas:

Registro acumulado V_n=U_n J_n con ancillas fijas y mapa CPTP de frontera. El mismo documento propone contrastar correlaciones de pulsos XX/ZZ e intercambio parcial cuando el objetivo sea transferencia coherente. Ninguno define una herencia general aprobada.

Consecuencias para futuras pruebas:

Una comprobación de isometría, completitud de Kraus y reducción compara las dos descripciones bajo el calendario fijado. La elección de significado de herencia necesita una decisión física.

<a id="doc-012"></a>

### DISCREPANCIA DOC-012 — Cooperación entre pares sin hija regional

Documento 1: "docs/Trinity_Protocolo_Arquitectura_v0_2.md"

Fecha del documento: 18/10/2026.

Ubicación: §Decisiones experimentales v0.2, mediación de pares, L69–71. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_2.md:69>).

Declaración citada:

````text
«
- Si una pareja de bolas se separa o es tangente, la envolvente puede mediar.
  `envelope_mediation` identifica esa ruta y no genera una hija ficticia. Un fallo
  de presupuesto o de activación no se convierte en mediación para eludir el límite.
»
````

Documento 2: "docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md"

Fecha del documento: 23/10/2026.

Ubicación: §3, decisión 3, L37. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:37>).

Declaración citada:

````text
«
3. **Rutas:** SID usa `sid-regional-strict-v1`. Sin hija autorizada existente o creable se registra `WAITING(reason=BLOCKED_ROUTE)`; no se usa `envelope_mediation` para unir pares. El perfil v0.2 conserva su mediación. Delegar y reportar por envolventes inmediatas sigue permitido.
»
````

Explicación de la discrepancia:

Diferencia de contrato de enrutamiento. Para pares separados o tangentes, arquitectura aritmética v0.2 permite mediación de envolvente y no crea una hija ficticia. SID estricto mantiene la espera por ruta bloqueada cuando carece de hija autorizada existente o creable. El plan preserva expresamente la mediación del perfil anterior y la comunicación jerárquica por envolventes. La elección cambia progreso y rutas admitidas si se mezclan adaptadores.

[§7.3, mediación regional, L377–381 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:377>) · [§4, rutas, L114–116 de Trinity_Sistema_Inteligente_Dependencias_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:114>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Protocolo_SID_v0_1.md" · fecha no verificable · Introducción, convivencia de perfiles, L12–16. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:12>).

````text
«
`TrinityEngine`, `TaskSpec`, `MessageV2` y sus certificados conservan su semántica.
Ambos perfiles comparten el bucle de entrega `mailbox.serve`; la política y el
ciclo de vida de v0.2 permanecen en su motor. SID no usa mediación de envolvente
para unir pares del mismo mundo. Los resultados entre mundos pasan por cada
envolvente inmediata y requieren puertos de importación explícitos.
»
````

Posibilidades documentadas:

Mediación explícita, bloqueo sin ruta y, en Comportamiento, posible cadena de hijas preexistentes. La cadena permanece como alternativa investigada en OPEN-04. Ninguna de las reglas da licencia para eludir presupuesto.

Consecuencias para futuras pruebas:

Conformidad de enrutamiento y permisos con el mismo escenario y perfil identificado. Una ruta general para pares sin hija requeriría acuerdo previo.

<a id="doc-013"></a>

### DISCREPANCIA DOC-013 — Cobertura de mensajes y versión de la carga

Documento 1: "docs/Trinity_Protocolo_Arquitectura_v0_1.md"

Fecha del documento: 18/10/2026.

Ubicación: §H2-H3, contrato Message, L88–91. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_1.md:88>).

Declaración citada:

````text
«
El contrato `Message` conserva los diez campos de la especificación. El prototipo
acepta contribuciones enteras y UNSUBSCRIBE; rechaza los otros tipos, incluidos
intentos de lectura de estado privado. La envolvente autoriza explícitamente las
tareas y sus participantes. La geometría no activa permisos.
»
````

Documento 2: "docs/Trinity_Protocolo_Arquitectura_v0_2.md"

Fecha del documento: 18/10/2026.

Ubicación: §Contratos y fronteras, MessageV2, L41–46. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Arquitectura_v0_2.md:41>).

Declaración citada:

````text
«
Cada uno de los once tipos documentales se admite en un buzón real. Los sobres
`MessageV2` conservan los diez campos, con payloads inmutables y tipados. Solo
el actor destinatario acepta y aplica efectos. Deduplicación y efectos no tienen
`await`; una misma identidad con contenido distinto se rechaza. La traza registra
también los rechazos. Son permisos lógicos dentro de un proceso Python, no una
barrera de memoria ni autenticación remota.
»
````

Explicación de la discrepancia:

Ampliación compatible del contrato de transporte. El primer prototipo conserva diez campos lógicos y admite un subconjunto de tipos. v0.2 amplía a los once tipos mediante payloads tipados. SID añade a las cargas época, revisión de plan, intento y referencias. Mantener el sobre lógico o los tipos nominales no significa que las cargas o la semántica de revisión sean intercambiables. El plan mantiene interfaces separadas y la ampliación de arreglos exige revisión de sobre adicional.

[§10, contenido de mensajes, L251–265 de Trinity_Sistema_Inteligente_Dependencias_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:251>) · [§Base y compatibilidad, códecs, L21–27 de Trinity_SID_CRC_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:21>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md" · 23/10/2026 · §3, decisión 2 de compatibilidad, L36. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:36>).

````text
«
2. **Compatibilidad:** mantener `TaskSpec`, `MessageV2`, certificados y CLI existentes. Introducir `SidPlan`, `SidMessage` y `SidEngine`; no cambiar silenciosamente el significado de `revision` de v0.2.
»
````

"docs/Trinity_Protocolo_SID_v0_1.md" · fecha no verificable · Introducción, interfaces preservadas, L12–16. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:12>).

````text
«
`TrinityEngine`, `TaskSpec`, `MessageV2` y sus certificados conservan su semántica.
Ambos perfiles comparten el bucle de entrega `mailbox.serve`; la política y el
ciclo de vida de v0.2 permanecen en su motor. SID no usa mediación de envolvente
para unir pares del mismo mundo. Los resultados entre mundos pasan por cada
envolvente inmediata y requieren puertos de importación explícitos.
»
````

Posibilidades documentadas:

Subconjunto histórico, sobre v0.2 y contrato SID versionado. La especificación SID retiene los tipos de transporte existentes en su propuesta. Los campos adicionales identifican otro nivel de admisión.

Consecuencias para futuras pruebas:

Una comprobación de conformidad de versión y tipos distingue compatibilidad del sobre y compatibilidad de carga.

<a id="doc-014"></a>

### DISCREPANCIA DOC-014 — Firma SID como conjunto frente a secuencia con multiplicidad

Documento 1: "references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md"

Fecha del documento: 23/10/2026.

Ubicación: §6, fórmula del manifiesto L_y, L144–149. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:144>).

Declaración citada:

````text
«
Para cada valor derivado se registra un manifiesto de lecturas:

\[
L_y=\bigl(p,\operatorname{oprev}(y),
\{(x,r(x)):x\in D_{\mathrm{activo}}(y)\}\bigr).
\]
»
````

Documento 2: "docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md"

Fecha del documento: 23/10/2026.

Ubicación: §5, firma y coherencia de revisiones, L110–114. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:110>).

Declaración citada:

````text
«
### Firma y coherencia de revisiones

La firma incluye revisión de esquema/códec, contexto y plan, operador y revisión, parámetros, contrato numérico y lista ordenada de referencias de entrada. Debe conservar posición y multiplicidad de operandos. El hash es un índice; el candidato se compara con su representación canónica completa.

La compatibilidad se verifica contra las fuentes transitivas elegidas por la época, no solo contra `epoch_id` de un registro ni contra su valor. Memoizar esta comprobación por registro y época evita recorrer repetidamente el mismo subgrafo. Los manifiestos no se reescriben para hacer válida una combinación antigua.
»
````

Explicación de la discrepancia:

Cambio de formulación del manifiesto de lecturas. La formulación con llaves y D_activo expresa una colección de pares fuente/revisión. Tomada como firma completa, no distingue orden ni lecturas repetidas. El plan operativo exige lista ordenada y conserva posición y multiplicidad, además de los contextos y contratos. El conjunto continúa siendo útil para dependencias, pero no identifica los operandos de un operador no conmutativo.

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Protocolo_SID_v0_1.md" · fecha no verificable · §Contratos y propiedad, firma operativa, L27–33. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:27>).

````text
«
`publish_batch` verifica entradas exactas, intento, delegación, contrato y validador
independiente antes de publicar todas las salidas en un tramo sin await.
La identidad semántica incluye contexto, época y operación; cambiar `message_id`
no autoriza otra publicación. Los registros reutilizados mantienen época y
referencias originales. La firma conserva orden y multiplicidad, plan, revisión de
operador, parámetros y contratos. Los hashes solo localizan candidatos: se compara
también la firma completa y se valida recursivamente el manifiesto fuente.
»
````

Posibilidades documentadas:

Manifiesto relacional para pertenencia, firma posicional para evaluación/reuso. El protocolo fija explícitamente la segunda para igualdad de firma y usa hash para localizar, con comparación completa.

Consecuencias para futuras pruebas:

Una comprobación contractual con operador sensible al orden o a repetición distingue firmas que un conjunto colapsaría.

<a id="doc-015"></a>

### DISCREPANCIA DOC-015 — Reuso por revisión exacta y equivalencia por valor

Documento 1: "references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md"

Fecha del documento: 23/10/2026.

Ubicación: §7, firma y equivalencia condicionada, L174–178. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:174>).

Declaración citada:

````text
«
**[P]** La reutilización exacta exige igualdad de la firma de evaluación: operador, entradas, parámetros y contrato. En el perfil inicial, cualquier cambio de plan invalida la reutilización salvo equivalencia certificada entre planes. Coincidir en el valor numérico sin revisar procedencia no basta para declarar igualdad semántica.

Una caché puede indexar esa firma con un resumen criptográfico, pero la corrección se define por igualdad de los datos canónicos, no por suponer imposible una colisión. Si se usa un índice resumido, debe existir comprobación suficiente del registro recuperado.

Cuando un cambio produce el mismo resultado observable, SID puede detener propagación adicional solo si el contrato permite equivalencia por valor y conserva la nueva procedencia. Los operadores sensibles a revisión, tiempo o historial deben declarar esos elementos como entradas; no pueden usar esta reducción automáticamente.
»
````

Documento 2: "docs/Trinity_Protocolo_SID_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §Contratos y propiedad, revisiones fuente, L22–25. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:22>).

Declaración citada:

````text
«
`SidStore.source` valida autoridad, dominio y procedencia importada, y crea una
revisión monotónica nueva incluso si el número no cambia. Abrir época es otra
operación. Debe proporcionarse el manifiesto completo, incluidas fuentes ajenas
a la demanda, para que una época nunca consulte «el último valor».
»
````

Explicación de la discrepancia:

Especialización del contrato de validez. La propuesta permite detener propagación solo si el contrato autoriza equivalencia por valor y conserva nueva procedencia. El perfil operativo genera revisión aun con el mismo número y requiere manifiesto completo. Ambos concuerdan para operadores sensibles a revisión. El perfil inicial no reclama la equivalencia opcional. En el servicio de scoring se conserva ValueRef únicamente cuando contenido y procedencia no cambian.

[§Arquitectura y contratos, ScoringService, L57–61 de Trinity_Plataforma_Unificada_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:57>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md" · 23/10/2026 · §3, decisión 8, L42–44. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:42>).

````text
«
8. **Reutilización:** igualdad de representación canónica y validez recursiva. Cambio de plan invalida caché; mismo valor numérico con distinta procedencia no permite cortar propagación automáticamente.

Estas son decisiones recomendadas de este plan, no reglas históricas atribuidas a los autores. Se documentarán junto con las limitaciones del perfil antes del primer cierre.
»
````

Posibilidades documentadas:

Igualdad canónica bajo el perfil estricto. Equivalencia por valor bajo un contrato adicional explícito. Mantener un mismo objeto por identidad semántica sin cambios no equivale a descartar una revisión recibida.

Consecuencias para futuras pruebas:

Conformidad con dos valores iguales de procedencia distinta. La equivalencia de nuevos contratos requiere especificar observables y procedencia.

<a id="doc-016"></a>

### DISCREPANCIA DOC-016 — DAG estricto frente a ciclos explícitos y recurrencia por épocas

Documento 1: "docs/Trinity_Protocolo_SID_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: Introducción, perfil inicial, L3–6. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:3>).

Declaración citada:

````text
«
Perfil implementado: `sid-regional-strict-v1`. Un proceso y un bucle asyncio,
operadores puros síncronos, DAG de dependencias potenciales, épocas fijadas y
escalares `integer`, `boolean` y `float64` finitos. Unidades dimensionales con
escala racional positiva; sin unidades afines ni conversión implícita.
»
````

Documento 2: "docs/Trinity_SID_CRC_v0_2.md"

Fecha del documento: fecha no verificable.

Ubicación: §Grupos, guardas y recurrencia, L100–110. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:100>).

Declaración citada:

````text
«
`compile_plan(..., groups=(GroupSpec(...),))` contrae grupos Jacobi declarados en
una operación de varias salidas, con inicialización, escalas, tolerancias de
residuo e incremento y presupuestos. No publica iterados. Los ciclos sin grupo
siguen rechazados. `CoordinatedJacobi` usa puertos iterativos explícitos autorizados
por cada envolvente; el ancestro responsable coordina intercambios `PROGRESS`
tipados por cada frontera. Solo el lote convergente se publica. Los pasos también
comparten capacidad; el coordinador no ocupa una plaza de cálculo mientras espera.

`evaluate_recurrence` despliega estados temporales en épocas SID. Cada estado crea
una revisión nueva con vínculo histórico `previous`; ese vínculo no es una
dependencia instantánea ni sustituye el manifiesto corriente.
»
````

Explicación de la discrepancia:

Ampliación compatible de dependencias. El perfil inicial acepta DAG y rechaza ciclos instantáneos. SID+CRC añade grupos Jacobi declarados que se colapsan en operaciones, y recurrencias que despliegan estados por épocas. El DAG se conserva para operaciones o grupos resultantes. Se mantiene el rechazo para ciclos sin contrato, sin equiparar un vínculo temporal con una dependencia instantánea.

[§9.2, aceptación de grupos, L225–241 de Trinity_Sistema_Inteligente_Dependencias_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:225>) · [§Guardas, especialización, L112–115 de Trinity_SID_CRC_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:112>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md" · 23/10/2026 · §15.1, secuencia prevista, L403–407. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:403>).

````text
«
### 15.1. Perfil de implementación propuesto

La primera implementación debe usar fuentes fijadas por época, operadores deterministas, dependencias conservadoras, rutas regionales ya admitidas, autoridad única de publicación y validación explícita. Comenzar con DAG; rechazar ciclos hasta implementar el contrato de grupos. Un simulador en memoria puede comprobar semántica, pero no certificar persistencia durable.

Después pueden añadirse grupos iterativos, dependencia condicional optimizada, actualización de estimaciones por observación y selección adaptativa de ejecutores. La comparación experimental precede a cualquier afirmación de ventaja de una política aprendida.
»
````

Posibilidades documentadas:

DAG, grupo contractual simultáneo y recurrencia temporal con estado. Un grupo exige criterio de residuo/incremento y presupuesto. La especialización de guardas con fuente fija se documenta como otra extensión explícita.

Consecuencias para futuras pruebas:

Conformidad del compilador y comprobación matemática de la convergencia en el dominio declarado. No se sigue una garantía de error para grupos generales.

<a id="doc-017"></a>

### DISCREPANCIA DOC-017 — Selección del ejecutor por coste integral frente a binding autorizado

Documento 1: "references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md"

Fecha del documento: 23/10/2026.

Ubicación: §8, selección y coste, L199–209. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:199>).

Declaración citada:

````text
«
La decisión tiene dos etapas. Primero se filtra por corrección, permisos y admisibilidad. Después se selecciona entre candidatos válidos. Una política de referencia determinista prioriza: trabajo necesario para desbloquear una salida, plazo más cercano, menor coste estimado total y desempate por identificador. El envejecimiento de solicitudes evita postergaciones cuando el presupuesto y las dependencias permiten progresar.

Si hay varios ejecutores compatibles, se compara:

\[
\widehat C(f,M)=\widehat C_{\mathrm{cálculo}}+
\widehat C_{\mathrm{comunicación}}+
\widehat C_{\mathrm{espera}}+\widehat C_{\mathrm{gestión}}.
\]

Los sumandos deben expresarse en una unidad común, por ejemplo tiempo estimado, o convertirse mediante una política documentada. Para tareas nuevas se usa una estimación declarada y conservadora; no se inventan mediciones. Las observaciones posteriores pueden actualizar promedios por tipo y tamaño de trabajo, registrando versión y número de muestras del estimador.
»
````

Documento 2: "docs/Trinity_Protocolo_SID_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §Contratos y propiedad, coste y ExecutionBinding, L39–49. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_SID_v0_1.md:39>).

Declaración citada:

````text
«
Las estimaciones de coste son declaradas. El planificador ordena trabajo listo por
necesidad de demanda, coste e ID; cada época tiene un único plazo y un conjunto
finito de operaciones. Las secuencias de eventos registran antigüedad. No hay
aprendizaje ni entradas nuevas que puedan postergar indefinidamente una operación.
Los consumidores se programan al completarse sus dependencias, sin barrera por nivel.

`ExecutionBinding` separa autoridad y ejecutor. El propietario del plan es la
envolvente inmediata y autoriza las salidas derivadas del perfil inicial. Las
fuentes pueden tener otras autoridades. Las capacidades pueden restringirse por
ejecutor. La creación utiliza `GrowthManager`, geometría verificada y rollback de
estructura e intenciones; el cierre libera reservas sin borrar genealogía.
»
````

Explicación de la discrepancia:

Restricción de planificación SID. La propuesta separa admisibilidad y elección entre ejecutores por cálculo, comunicación, espera y gestión. El protocolo local declara costes, un plazo por época y separa ejecutor autorizado de autoridad de publicación. SID+CRC mide costes de cálculo para ordenar. Una media de observaciones de cálculo no implementa por sí sola la comparación de colocaciones de la propuesta.

[§Campo y señales, L65–74 de Trinity_SID_CRC_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:65>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md" · 23/10/2026 · §3, prioridad inicial, L41–44. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:41>).

````text
«
7. **Política inicial:** prioridad determinista por necesidad de salida, plazo, coste estimado declarado e ID. Registrar antigüedad para evitar postergación; estimaciones sin muestras se identifican como declaradas. No incorporar aprendizaje en este cierre.
8. **Reutilización:** igualdad de representación canónica y validez recursiva. Cambio de plan invalida caché; mismo valor numérico con distinta procedencia no permite cortar propagación automáticamente.

Estas son decisiones recomendadas de este plan, no reglas históricas atribuidas a los autores. Se documentarán junto con las limitaciones del perfil antes del primer cierre.
»
````

Posibilidades documentadas:

Colocación explícita y orden determinista en el perfil acotado. Coste integral como diseño candidato para varios ejecutores con unidades comparables y observaciones. Faltan contratos de estimación y reasignación para la segunda opción.

Consecuencias para futuras pruebas:

Conformidad de bindings y observaciones reproducibles de espera, cálculo y comunicación. Hace falta cerrar el modelo de coste antes de decidir adaptación.

<a id="doc-018"></a>

### DISCREPANCIA DOC-018 — Dominio y medida del campo de relevancia

Documento 1: "references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md"

Fecha del documento: 23/10/2026.

Ubicación: §3.2, dominios candidatos, L132–157. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:132>).

Declaración citada:

````text
«
### 3.2 Dominio geométrico [PENDIENTE]

La idea inicial sobre superficie se expresa como:

\[
R:S^2\times\mathbb T\longrightarrow\mathbb R_{\geq0},
\qquad (p,t)\mapsto R(p,t).
\]

Sin embargo, la superficie no es la única posibilidad legítima:

1. **Superficie:** \(\Omega=S^2\); apropiada si la localización angular es lo relevante.
2. **Volumen:** \(\Omega=B^3\); apropiado si los datos y las intersecciones ocupan regiones volumétricas.
3. **Discreto:** \(\Omega=V\), un conjunto finito de regiones, celdas o unidades con pesos; apropiado para un primer prototipo verificable.
4. **Híbrido:** regiones discretas con una interpolación continua para visualización o integración, siempre distinguiendo la señal medida de su representación gráfica.

Para una esfera concreta de centro \(c_i\in\mathbb R^3\) y radio \(r_i>0\), la transformación local a global puede escribirse:

\[
F_i(u)=c_i+r_i u,
\quad u\in S^2\ \text{o}\ B^3.
\]

Esto **no redefine** la construcción geométrica de Trinity: únicamente proporciona coordenadas locales si la especificación vigente las permite.

**Recomendación para un MVP:** empezar con un dominio **discreto finito** derivado de entidades que Trinity ya identifica y conservar la opción de superficie o volumen como extensión. Así se evita inventar una parametrización física del problema antes de demostrar que existe.
»
````

Documento 2: "docs/Trinity_SID_CRC_v0_2.md"

Fecha del documento: fecha no verificable.

Ubicación: §Campo y señales, responsabilidades discretas, L54–63. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:54>).

Declaración citada:

````text
«
El trabajo se identifica por mundo, tarea, huella de plan, época y operación; un
lote de varias salidas cuenta una sola vez. El dominio discreto usa medida de
conteo y responsabilidades K no negativas con suma uno por trabajo. `m = K s`
conserva masa. La geometría coincidente no fusiona módulos. Una frontera de
delegación debe enumerar cada trabajo lógico una sola vez; el campo no descubre
automáticamente equivalencias entre subproblemas.

El mapeo inicial asigna cada operación a su ejecutor existente. Se pueden
proporcionar responsabilidades explícitas. Un ejecutor aún no creado produce
respaldo convencional hasta que exista una geometría admisible.
»
````

Explicación de la discrepancia:

Especialización espacial y de unidades. CRC v0.1 abre superficie, volumen, dominio discreto e híbrido y recomienda la opción discreta para el MVP. El perfil SID+CRC fija medida de conteo y m=Ks con columnas de K normalizadas. QCD define intensidad por ángulo sólido y deja el área física como elección con factor r_i². Las magnitudes tienen dominios y unidades distintos. Un mismo valor numérico de densidad no conserva masa física entre radios si se omite el factor. El paso de masa discreta a probabilidad de participación introduce otra normalización.

[§3.7, elemento de área, L261–276 de Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:261>) · [§3.1, unidades y radios, L44–48 de Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:44>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"publication/qcd/v0.3.0/formalizacion.qmd" · 10/11/2026 (fecha de corte de la edición) · §Campo y medida, integración y conservación, L181–193. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:181>).

````text
«
## Campo y medida

**Definición REL-01 [P].** Para contexto clásico autorizado $z$, entrada $x$ y parámetros $\theta$, $R_i(u;z,x,\theta)\ge0$ es intensidad de relevancia. No es una amplitud ni satisface por definición una ley de Born. Se adopta medida angular $d\Omega$; si se elige área física, debe incluirse $r_i^2d\Omega$ y declararse el cambio de unidades.

## Masas y agregación

$$
m_{ik}=\int_{\Omega_{ik}} R_i(u)\,d\Omega,\qquad A_i=\sum_km_{ik}.
$$ {#eq-masas}

Una masa discretizada se usa directamente. Una densidad media se multiplica por área una sola vez. Normalizar una política pierde escala absoluta: campos proporcionales pueden dar la misma participación y distinta carga. Por ello $A_i$ se conserva como dato separado. El CRC proporciona observaciones clásicas versionadas; su conservación espacial por lote no implica constancia temporal ante tareas nuevas o terminadas [@trinity-crc; @trinity-sid].

**Proposición REL-02 [M].** Si $m=Kq$, $K_{ij}\ge0$, $q_j\ge0$ y $\sum_iK_{ij}=1$, entonces $\sum_im_i=\sum_jq_j$. Basta intercambiar sumas. No se deduce que una softmax conserve esa masa ni que el campo implementado aprenda por recompensa.
»
````

Posibilidades documentadas:

Conteo para trabajos discretos, dΩ para perfil direccional o r_i²dΩ cuando se declara área física. La propuesta CRC incluye volumen y representación híbrida. Puede entregarse masa discreta ya integrada, sin multiplicarla otra vez por área.

Consecuencias para futuras pruebas:

Conservación de suma bajo K y cuadratura ponderada separan los contratos. La selección de medida para una aplicación depende de dónde se define su intensidad.

<a id="doc-019"></a>

### DISCREPANCIA DOC-019 — Composición de señales CRC y prioridad ante costes y equidad

Documento 1: "references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md"

Fecha del documento: 23/10/2026.

Ubicación: §4.2, prioridad candidata, L341–359. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:341>).

Declaración citada:

````text
«
### 4.2 Política candidata de priorización [HIPÓTESIS]

Una política sencilla de evaluación regional puede construir \(M_i\), identificar las regiones de mayor masa de relevancia y ordenar **solo las tareas elegibles asociadas**. Otra opción es una puntuación por tarea:

\[
Q_j(t)=\frac{s_j(t)+\eta\,H_j(t)}{\varepsilon+\widehat C_j(t)}
+\gamma\,A_j(t),
\qquad j\in\mathcal E(t),
\]

con:

- \(s_j\): relevancia propia estimada de la tarea.
- \(H_j\): información contextual de la región, definida de forma que se documente y controle el posible **doble conteo** de \(s_j\).
- \(\widehat C_j\): coste previsto en una escala compatible.
- \(A_j\): mecanismo de envejecimiento o equidad.
- \(\eta,\gamma,\varepsilon\): parámetros de política, pendientes de calibración.

Esta expresión **no está adoptada**. Es una familia de políticas para investigar. Como \(H_j\) podría derivarse de las mismas señales que \(s_j\), el experimento debe medir si la geometría incorpora información nueva o simplemente reetiqueta una prioridad convencional.
»
````

Documento 2: "docs/Trinity_SID_CRC_v0_2.md"

Fecha del documento: fecha no verificable.

Ubicación: §Campo y señales, política operativa, L65–84. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:65>).

Declaración citada:

````text
«
Para el perfil CRC, `Derivation.estimated_cost` declara segundos. Una estimación
histórica en otra unidad debe convertirse antes de activar este perfil.

La criticidad cuenta salidas demandadas únicas alcanzables; la compilación de
ese indicador usa el orden topológico. El coste es una estimación en segundos,
primero declarada y después media aritmética de observaciones por plan/operación.
Los registros distinguen costes declarados y medidos. `engine.observe` admite
residuo, escala y ganancia de una autoridad o ejecutor autorizado, con trazabilidad.
El residuo normalizado se transforma mediante `r/(1+r)`; su uso no demuestra que
sea una cota del error de la solución. Ganancia desconocida permanece `None`.

Las actualizaciones son lotes por ámbito con secuencia, versión de mapeo y
estimador; duplicados idénticos se ignoran, colisiones se rechazan. Las señales
caducan a los cinco segundos; campo nulo, vencido o inválido usa respaldo SID.
Las contribuciones terminales se retiran. No hay difusión ni un temporizador que
regenere relevancia sin observaciones. Lambda predeterminada es 1.

La prioridad adaptativa es relevancia/coste; CRC añade contexto regional
excluyendo la contribución propia. La equidad reside en admisión, por lo que
ninguna puntuación puede suprimirla. Las decisiones y observaciones se registran.
»
````

Explicación de la discrepancia:

Cambio de política de planificación. La propuesta combina relevancia, contexto, coste y edad en Q_j(t), con envejecimiento aditivo y pesos pendientes. El perfil posterior separa la equidad de la puntuación, usa relevancia/coste y excluye la contribución propia al evaluar contexto. La señal de base cuenta salidas demandadas únicas. El residuo observado se transforma y la ganancia desconocida conserva ausencia explícita. Esto cambia el ranking y la garantía de servicio frente a un único término aditivo. No se calibra con ello la combinación U, D y G del diseño original.

[§3.5, señales, L205–227 de Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:205>) · [§5.3, equivalencia del grafo, L233–249 de Trinity_Investigacion_Estructura_Optima_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:233>) · [§Malla congelada, controles, L17–20 de crc_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/crc_v0_2.md:17>) · [§Configuración y modelos, relojes de TTL, L107–111 de Trinity_Plataforma_Unificada_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:107>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_SID_CRC_v0_2.md" · fecha no verificable · §Políticas disponibles, cuota y antigüedad, L40–45. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:40>).

````text
«
Las políticas disponibles son `sid`, `fifo`, `adaptive`, `crc` y `graph`.
`adaptive` usa señales sin construir geometría; `graph` implementa el control de
afinidad compilada con las mismas responsabilidades. CRC no recibe el almacén.
`Dispatcher` comparte su cuota entre todas las épocas, revalida lecturas y plazos
al reservar y libera reservas al acabar. Cada octavo despacho atiende al más
antiguo admisible. La garantía supone duraciones finitas y elegibilidad persistente.
»
````

Posibilidades documentadas:

Combinación ponderada postulada, prioridad adaptativa sin geometría y prioridad CRC con contexto. El control graph conserva las mismas responsabilidades y permite atribuir diferencias de representación sin introducir datos distintos. La selección, por contrato, opera después de la elegibilidad.

Consecuencias para futuras pruebas:

Comparación matemática del contexto con el control compilado y prueba de secuencias de admisión bajo las hipótesis declaradas. La utilidad de ponderar U/D/G requiere calibración previa.

<a id="doc-020"></a>

### DISCREPANCIA DOC-020 — Respaldo ante masa cero, caducidad y ausencia de elegibles

Documento 1: "docs/Trinity_SID_CRC_v0_2.md"

Fecha del documento: fecha no verificable.

Ubicación: §Campo y señales, respaldo y vigencia, L76–84. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:76>).

Declaración citada:

````text
«
Las actualizaciones son lotes por ámbito con secuencia, versión de mapeo y
estimador; duplicados idénticos se ignoran, colisiones se rechazan. Las señales
caducan a los cinco segundos; campo nulo, vencido o inválido usa respaldo SID.
Las contribuciones terminales se retiran. No hay difusión ni un temporizador que
regenere relevancia sin observaciones. Lambda predeterminada es 1.

La prioridad adaptativa es relevancia/coste; CRC añade contexto regional
excluyendo la contribución propia. La equidad reside en admisión, por lo que
ninguna puntuación puede suprimirla. Las decisiones y observaciones se registran.
»
````

Documento 2: "publication/qcd/v0.3.0/formalizacion.qmd"

Fecha del documento: 10/11/2026 (fecha de corte de la edición).

Ubicación: §Logits, temperatura y soporte, L212–216. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:212>).

Declaración citada:

````text
«
## Logits, temperatura y soporte

Se evalúa softmax con log-sum-exp después de aplicar la máscara. En C0, masa elegible cero usa uniforme elegible como respaldo explícitamente registrado; en C2, prior total cero usa el mismo respaldo. Es una elección P de este perfil de conformidad, no una resolución empírica. Si $E=\varnothing$, se devuelve abstención sin preparar estado. NaN, Inf y masas negativas son errores, no respaldos.

Se permite $\pi_a=(1-\varepsilon)p_a+\varepsilon\bar\mu_a$, $0\le\varepsilon<1$, con prior elegible normalizado. El suelo uniforme asegura $\pi_a\ge\varepsilon/|E|$, pero no probabilidad positiva de toda respuesta: la interferencia puede anularla. Temperatura no tiene aquí significado termodinámico. La relevancia no se interpreta como probabilidad calibrada de acierto.
»
````

Explicación de la discrepancia:

Diferencia de contrato de decisión entre CRC y QCD. CRC vuelve a la prioridad SID ante campo nulo, inválido o vencido. QCD propone uniforme elegible para masa nula C0 o prior total nulo C2, error para entradas no finitas o negativas y abstención si no hay elegibles. El primer contrato entrega orden de trabajo y el segundo una distribución para un episodio. Compartir R o K no autoriza transportar el respaldo de un contrato al otro. También difieren reloj de caducidad y momento de congelación.

[§3.1, respaldo condicionado, L53–57 de Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:53>) · [§Límites, extensiones, L135–141 de Trinity_SID_CRC_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:135>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md" · 23/10/2026 · §3.8, alternativas con normalizador cero, L294–296. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:294>).

````text
«
\(P_R(A,t)\) sería una **masa probabilística inducida por una política de selección de regiones**, salvo que otra semántica esté formalmente justificada. No mide, por sí sola, la probabilidad de obtener una respuesta correcta ni representa una medición cuántica.

Si \(Z(t)=0\), la política debe establecer expresamente un comportamiento de respaldo: distribución uniforme entre tareas elegibles, prioridad convencional o ausencia de actualización; **no** dividir entre cero.
»
````

"publication/qcd/v0.3.0/annexes.qmd" · 10/11/2026 (fecha de corte de la edición) · Anexo C, DC-09 y estado de propuesta, L74–77. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/annexes.qmd:74>).

````text
«
| DC-09 | Respaldo uniforme elegible ante masa/prior total cero. | Alternativa abierta A1; elección P para conformidad. |
| DC-10 | Alias solo equivalentes bajo transporte de fase/lectura. | Conservación de masa de RF/A1. |

: Decisiones de consolidación propuestas, fecha 10-11-2026. La autorización para redactar no sustituye revisión científica de estas decisiones. {#tbl-decisiones}
»
````

Posibilidades documentadas:

Prioridad convencional, distribución uniforme elegible o abstención bajo las condiciones de cada fuente. El uniforme se fija para conformidad QCD como propuesta, no como política empíricamente superior. El filtrado exponencial y el muestreo siguen como variantes de CRC.

Consecuencias para futuras pruebas:

Conformidad de masa cero, conjunto elegible vacío, versión vencida y datos inválidos. La comparación de utilidad necesita una tarea y una interfaz de respaldo común.

<a id="doc-021"></a>

### DISCREPANCIA DOC-021 — Paseo direccional frente a participación coherente de servicios

Documento 1: "docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md"

Fecha del documento: 09/11/2026.

Ubicación: §Dictamen y alcance, L5–7. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md:5>).

Declaración citada:

````text
«
## Dictamen y alcance

La vía más defendible es construir primero un **paseo discreto de un solo caminante, con puertos reversibles y operaciones locales**, derivado de una geometría Trinity identificada. Hay una instancia de cuatro esferas de la semilla que admite las 16 amplitudes sugeridas en E1. Su interferencia puede verificarse exactamente. Esto proporciona un control de funcionamiento, pero no demuestra una contribución propia de la recursividad ni ventaja cuántica.
»
````

Documento 2: "docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md"

Fecha del documento: 09/11/2026.

Ubicación: §1, corrección de enfoque, L5–9. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:5>).

Declaración citada:

````text
«
## 1. Dictamen y corrección de enfoque

La interpretación ampliada es matemáticamente viable, pero necesita una separación más cuidadosa entre **relevancia**, **referencia**, **participación de operaciones**, **coordinación regional** y **lectura de resultados**. El paseo cuántico fue una elección de modelo añadida en el informe anterior. Su reversibilidad y su interferómetro son correctos como ejemplos particulares, pero no demuestran que represente el mecanismo pretendido por Trinity. Se retira su condición de núcleo recomendado por defecto.

La alternativa mejor fundamentada es una **arquitectura híbrida de referencias tipadas**: la geometría y las hijas regionales organizan y autorizan cooperación; un campo explícito informa la relevancia; un catálogo asocia referencias con operaciones conocidas; varios mecanismos de participación —clásico, probabilístico, coherente o hamiltoniano— se comparan bajo el mismo contrato de tarea. Como primera realización cuántica se propone estudiar **control coherente de operaciones con lectura conjunta de control y datos**. La combinación lineal heraldada y la amplificación se investigan como variantes con requisitos adicionales, no como capacidades gratuitas.
»
````

Explicación de la discrepancia:

Cambio de arquitectura y contrato de referencia. La primera respuesta ND privilegia un caminante con puertos reversibles y un registro de posición. La reformulación retira su papel predeterminado y propone control coherente de operaciones con lectura conjunta. El destino direccional pasa de obligatorio en el desplazamiento a opcional en un contrato de servicio sin desplazamiento. La biyección es propiedad de S en el paseo, no condición de existencia de toda referencia. El catálogo añade firma, propietario, control y ruta autorizada. El prototipo de tres referencias puede usar un registro lógico sin representar saltos espaciales.

[§3.5, puertos reversibles y moneda, L302–320 de Trinity_QCD_Formalizacion_v0.2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md:302>) · [§Referencias, anclaje de destino, L157–165 de formalizacion.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:157>) · [§3.3, mecanismos, L86–95 de Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:86>) · [§Evidencia, extensiones fuera de alcance, L84–86 de README.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:84>).

Estado de resolución documental:

- Existe una propuesta posterior sin aprobación formal.

Evidencia de resolución (si existe):

Los siguientes pasajes documentan la reformulación y su alcance propuesto.

"docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md" · 09/11/2026 · ND-06, sustitución propuesta del contrato, L201–207. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:201>).

````text
«
### ND-06. Participación reversible sin desplazamiento obligatorio

**Qué cambia.** Se conserva exigir validez física de toda operación cerrada. La biyección de un catálogo de puertos solo se exige cuando el backend contiene un desplazamiento; deja de ser condición universal de una referencia.

**Propuesta P/M.** Sustituir el contrato principal `PortPermutation` por `ParticipationPlan`: catálogo de alternativas, capacidades de control, registros objetivo, orden, workspace e inversos disponibles. Para operaciones conocidas de igual firma, SELECT es unitario por bloques, aunque una referencia tenga un solo sentido semántico. U_r† invierte una transformación de datos; no requiere que exista una referencia de comunicación B→A con el mismo significado. Distinguir inverso matemático de autorización arquitectónica.

Casos vacíos se resuelven por una identidad local o salida de abstención explícita. Estados de control no utilizados por una codificación en bits reciben bloques identidad. Varias referencias a la misma operación siguen siendo estados ortogonales; su aliasado puede afectar la recombinación si no se consolida. Consolidar alias exige preservar la masa de relevancia y revisar fases; no fusionar bases a posteriori mediante un mapa muchos-a-uno.
»
````

"publication/qcd/v0.3.0/formalizacion.qmd" · 10/11/2026 (fecha de corte de la edición) · §Paseo como realización particular, L282–284. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:282>).

````text
«
## Paseo como realización particular

El modelo histórico conserva $\mathcal H_R=\operatorname{span}\{|i,k\rangle\}$ y $U_t=S_GC_t$. Si el desplazamiento es una permutación total biyectiva de configuraciones válidas y cada moneda es unitaria, U es unitario. Puertos sin salida necesitan espera, reflexión o ampliación admitida; no enlaces inventados. Su dimensión $q d_D\sum_iK_i$ y sus ocupaciones solo describen este backend. Los paseos tienen antecedentes propios [@portugal2016; @dernbach2019]; no agotan las referencias operacionales de Trinity.
»
````

"publication/qcd/v0.3.0/sections-07-13.qmd" · 10/11/2026 (fecha de corte de la edición) · §Estado de la propuesta, L312–316. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:312>).

````text
«
# Estado de la propuesta {#sec-estado}

## Resoluciones documentales

Esta edición especifica un núcleo de referencias operacionales, nubes y mediación H, delimita el paseo, fija notación y desarrolla demostraciones finitas. Los ocho conflictos principales se registran en el anexo C y las 28 afirmaciones de consolidación en claims.json. «Especificado para revisión» no significa APROBADA o VALIDADA: los 19 registros siguen como PROPUESTA.
»
````

Posibilidades documentadas:

Conservar el paseo para propagación reversible, o usar referencias operacionales con SELECT y recombinación para participación de servicios. La reformulación también documenta selección clásica, mezcla, LCU heraldada y Hamiltoniano conjunto como mecanismos con recursos y semánticas diferentes. El protocolo exploratorio selecciona el circuito finito para sus pruebas y deja el paseo fuera de alcance.

Consecuencias para futuras pruebas:

Demostrar biyección y unitariedad de desplazamiento para el paseo, y control/lectura/compatibilidad de firmas para SELECT. Equivalencia de resultados requiere una misma tarea y observables declarados.

<a id="doc-022"></a>

### DISCREPANCIA DOC-022 — Papel computacional de H frente a un enlace de linaje opcional

Documento 1: "references/Trinity_Comportamiento_v0_1.md"

Fecha del documento: 17/10/2026.

Ubicación: §7.3, mediación ordinaria, L377–381. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:377>).

Declaración citada:

````text
«
### 7.3. Principio de mediación regional

**[A]** La forma ordinaria de cooperación entre pares de un mismo mundo utiliza una hija regional admisible. A no tiene que transmitir directamente a B todos sus estados: puede depositar o enviar una contribución a H; H la coordina con las contribuciones de B y produce resultados según su protocolo.

Si no existe intersección geométrica admisible entre A y B, la versión base no crea una hija regional ficticia. **[D]** Se investigará si la cooperación debe realizarse por una cadena de hijas regionales preexistentes, mediante una solicitud a la madre envolvente o si tal cooperación queda fuera de alcance.
»
````

Documento 2: "docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md"

Fecha del documento: 09/11/2026.

Ubicación: ND-04, catálogo inicial de capacidades, L92–104. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md:92>).

Declaración citada:

````text
«
**Solución P.** Mantener un multigrafo tipado y un catálogo de capacidades:

| Relación | Capacidad inicial QCD | Restricción |
|---|---|---|
| Intersección circular dentro del mismo mundo | Par reversible de puertos, con testigo compartido | No fusionar los modos de llegada. |
| Progenitora–hija regional R1 | Metadatos de generación; canal opcional solo en extensión registrada | Hija en el mismo Tier; contención no es intersección superficial. |
| Anfitrión–miembro de mundo interior | Interfaz reversible de frontera, solo en ensayo de Tiers | Host único, Tier incrementado y contención verificada. |
| Vecindad sin intersección | Inactiva inicialmente | Activación exige definición independiente existente o hipótesis nueva identificada. |
| Coincidencia/tangencia/separación | Sin canal circular | Preservar identidades y diagnóstico; no crear conectividad automática. |

La geometría decide admisibilidad; QCD propone amplitudes y operaciones. Cada relación posee `capabilities`, `channel_policy_version` y justificación; un mismo par puede tener varios tipos sin duplicar inadvertidamente el mismo canal. Heredar parámetros significa compartir números clásicos entrenables, no estados cuánticos. Generación y Tier siguen siendo variables diferentes.

**Ejemplo.** Dos progenitoras en (0,0,0),(1,0,0), r=1, generan por R1 una hija en (1/2,0,0) de radio 1/4. La hija está estrictamente dentro de ambas; sus superficies no las cortan. Por ello, el canal circular de ND-03 no conecta automáticamente la hija: habilitar un canal de linaje es una hipótesis operacional adicional.
»
````

Explicación de la discrepancia:

Cambio de interpretación arquitectónica. Comportamiento ya da a H contribuciones, coordinación y resultados. El catálogo del primer prototipo QCD representa la progenitura como metadatos y difiere el canal de linaje. Esto es compatible si se entiende como límite del backend de paseo. Aplicarlo como definición exhaustiva del papel de H dejaría fuera la función de coordinación ordinaria. RF identifica y corrige explícitamente esa lectura, sin exigir un canal cuántico para ejercer coordinación clásica.

[§1, distinción entre referencia y ruta, L13 de Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:13>) · [§4, P3 y control equiparado, L137–151 de Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md:137>).

Estado de resolución documental:

- Existe una propuesta posterior sin aprobación formal.

Evidencia de resolución (si existe):

Los siguientes pasajes documentan la reformulación y su alcance propuesto.

"docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md" · 09/11/2026 · ND-04, restitución del rol clásico, L170–185. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:170>).

````text
«
### ND-04. Intersecciones, comunicación e hijas

**Qué cambia.** Se mantiene el multigrafo tipado y la distinción Tier/generación. Se corrige la reducción de la hija a metadatos hasta habilitar un puerto cuántico: su rol clásico de coordinación ya es original [D2, §§6–7].

**Propuesta P.** Representar la intersección admisible y su grupo de progenitoras como una hiperrelación; H conserva identidad, estado regional z_H, participantes activos, versiones, tareas y presupuesto. La actualización clásica z_H⁺=F_H(z_H,{m_A→H},evaluación) no se confunde con una unitaria. Las referencias identifican posibilidades; H organiza quién aporta qué, cuándo, bajo qué contrato y a quién se devuelve el resultado.

| Relación | Semántica conservada o candidata |
|---|---|
| Intersección y nacimiento | Certifican H; no determinan su operación. |
| Progenitura | Historia inmutable, incluso al suspender cooperación. |
| Comunicación activa | Suscripción/política modificable entre ejecuciones. |
| Anfitrión–mundo | Frontera inmediata de responsabilidad entre Tiers. |
| Referencia operacional | Nombre tipado y anclado de una operación participante. |
| Enlace físico cuántico | Recurso adicional; debe demostrarse si se requiere. |

**Alternativas.** H clásica, H con interfaz cuántica y H híbrida se comparan en ND-10/18. Un coordinador plano sin H es un control de coste y necesidad, no una reinterpretación automática compatible con la forma ordinaria de cooperación de D2. Eliminar H de la arquitectura normativa requeriría una revisión explícita apoyada por resultados.
»
````

"publication/qcd/v0.3.0/formalizacion.qmd" · 10/11/2026 (fecha de corte de la edición) · §Hija regional H, servicio inicial, L137–139. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:137>).

````text
«
## Hija regional H

**P — Servicio inicial.** H valida la cooperación autorizada, reúne contexto, acuerda versiones y firmas, conserva memoria acotada y agrega resultados de episodios completos. Recibe solicitudes clásicas antes de la preparación y resultados después de la medición. Su estado no contiene una «rama realizada» de SELECT. Si una operación necesita registros cuánticos propios de H, estos se añaden con firma, entorno y coste explícitos; no se asigna un cúbit a H por su mera existencia.
»
````

Posibilidades documentadas:

Mediación H clásica inicial, H con interfaz cuántica o híbrida en propuestas separadas, y control plano equiparado. Una relación geométrica o de catálogo por sí sola no establece una ruta autorizada, y el control plano no sustituye automáticamente el rol de H del diseño de comportamiento.

Consecuencias para futuras pruebas:

Conformidad de permisos, versiones, agregación y fronteras. Para discriminar utilidad regional, la fuente exige igualar función, memoria e información del plano.

<a id="doc-023"></a>

### DISCREPANCIA DOC-023 — Masa de referencia y logit con el mismo símbolo s

Documento 1: "docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md"

Fecha del documento: 09/11/2026.

Ubicación: §3.1, reparto y normalización, L50–55. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:50>).

Declaración citada:

````text
«
Una región puede contener varias referencias r. Un reparto explícito w_(r|ik)≥0, con suma uno entre las referencias de esa región, evita duplicar relevancia por añadir alias. La elegibilidad e_r∈{0,1}, determinada por permisos, dependencias y contratos —no por recompensa— precede a la normalización:

\[
s_r=m_{ik}w_{r|ik},\qquad
\pi_r=\frac{e_rs_r}{\sum_q e_qs_q}.
\]
»
````

Documento 2: "docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md"

Fecha del documento: 10/11/2026.

Ubicación: §3.2, políticas candidatas, L70–76. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:70>).

Declaración citada:

````text
«
La máscara e_r procede de SID, permisos y ruta válida. E={r:e_r=1} se congela por ejecución. Se consideran:

| Candidato | Distribución sobre E | Alcance y riesgo |
|---|---|---|
| C0, CRC normalizado | p_r=w_r/Σ_(j∈E)w_j, con w_r≥0 | Mantiene interpretación de masa; ceros y caducidad requieren respaldo. |
| C1, softmax contextual | p_r=exp(s_r/τ)/Σ_(j∈E)exp(s_j/τ) | Aprende preferencias relativas; no conserva masa CRC ni predice acierto por definición. |
| C2, prior con corrección | p_r=μ_r exp(s_r/τ)/Σ_(j∈E)μ_j exp(s_j/τ) | μ puede repartir masa CRC entre referencias; un cero de μ excluye ese soporte salvo respaldo explícito. |
»
````

Explicación de la discrepancia:

Cambio de nomenclatura matemática. En RF, s_r es masa no negativa obtenida como producto de masa regional y fracción. En A1, s_r en C1/C2 es un logit adimensional que entra en una exponencial. Sustituir directamente masa por logit cambia la distribución y su dependencia de escala. La edición consolidada asigna w a masa, b a reparto y s a logit. A1 declara expresamente un renombrado y la consolidación lo mantiene. Las fórmulas coinciden en significado bajo ese renombrado.

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md" · 10/11/2026 · §3.1, renombrado explícito, L64. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:64>).

````text
«
R es intensidad o relevancia no negativa; m, una masa de relevancia; s, un logit real adimensional. Se reserva **s para logits** en esta ampliación: la cantidad no negativa llamada s en §3.1 de v0.2 pasa a llamarse **w_r**. La notación cambia, no la semántica anterior. Las puntuaciones pueden ser negativas; no se introducen como relevancias negativas en `RelevanceField`.
»
````

"publication/qcd/v0.3.0/formalizacion.qmd" · 10/11/2026 (fecha de corte de la edición) · §Reparto y políticas, nomenclatura explícita, L195–207. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:195>).

````text
«
## Reparto entre referencias y alias

Si una región ofrece varias referencias, un reparto $b_{a|ik}\ge0$, $\sum_ab_{a|ik}=1$, produce $w_a=m_{ik}b_{a|ik}\$. Se usa $b$ para el reparto y $w$ para la masa de cada referencia; A1 reserva $s$ para logits. Un alias divide la masa original y no la duplica. Esta conservación clásica no basta para conservar un circuito coherente: también deben transportarse fases y lectura (§9.6).

## Políticas C0–C3

Para $E=\{a:e_a=1\}$ no vacío, las políticas candidatas de la @tbl-politicas son alternativas experimentales. No se declara un ganador.

| Perfil | Política base $p_a$, $a\in E$ | Interpretación |
|---|---|---|
| C0 | $w_a/\sum_{j\in E}w_j$ | Normalización de masa elegible. |
| C1 | $\exp(s_a/\tau)/\sum_{j\in E}\exp(s_j/\tau)$ | Preferencia contextual aprendida. |
| C2 | $\mu_a\exp(s_a/\tau)/\sum_{j\in E}\mu_j\exp(s_j/\tau)$ | Prior con corrección aprendida. |
»
````

"publication/qcd/v0.3.0/annexes.qmd" · 10/11/2026 (fecha de corte de la edición) · Anexo C, DC-04, L69. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/annexes.qmd:69>).

````text
«
| DC-04 | Separar $R,m,w,s,\pi,\alpha,p(y)$. | A1 reserva s para logits; RF usaba s como masa. |
»
````

"publication/qcd/v0.3.0/annexes.qmd" · 10/11/2026 (fecha de corte de la edición) · Anexo C, estado de revisión, L77. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/annexes.qmd:77>).

````text
«
: Decisiones de consolidación propuestas, fecha 10-11-2026. La autorización para redactar no sustituye revisión científica de estas decisiones. {#tbl-decisiones}
»
````

Posibilidades documentadas:

La normalización de masa C0, la softmax C1 y el prior corregido C2 siguen coexistiendo con tipos distintos. La sustitución de símbolos en la edición consolidada conserva esa diferencia.

Consecuencias para futuras pruebas:

La comprobación dimensional y una distribución con entradas de signo o escala diferente distinguen las fórmulas. La utilidad relativa de las políticas sigue siendo empírica.

<a id="doc-024"></a>

### DISCREPANCIA DOC-024 — Enmascarar alternativas frente a cambiar la dimensión de Fourier

Documento 1: "docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md"

Fecha del documento: 10/11/2026.

Ubicación: §7, E-A, máscaras y dimensión, L297–301. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:297>).

Declaración citada:

````text
«
### E-A. Conformidad matemática previa

Comprobar preparación, unitariedad, base, relleno, Σprob=1, fórmula G, óptimo espectral, cota de dos referencias y gradientes. Casos β=π/12,π/4,5π/12; distribuciones uniformes, óptimas y aleatorias; fases 0,π/2,π y genéricas; máscara de tres/dos/una/cero referencias. Recalcular la lectura y dimensión efectiva cuando cambia la máscara: no reutilizar sin declarar la cota 1/3 de una configuración Fourier distinta.

Aceptar matrices pequeñas con ||U†U−I||₂≤1e-10, error absoluto de probabilidades≤1e-10 y derivadas con error≤1e-6·max(1,|g|) frente a diferencias centrales estables en varios h. Tests de aliasado, datos vencidos, idempotencia, permisos y fuga de relleno son obligatorios. Un fallo bloquea el ensayo de aprendizaje; conservar resultados y causa. Estas tolerancias son P para simulación exacta pequeña, no especificaciones de hardware.
»
````

Documento 2: "experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md"

Fecha del documento: 10/11/2026.

Ubicación: §4, P1, instancia de tres referencias, L95–99. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md:95>).

Declaración citada:

````text
«
**Tipo:** física computacional cuántica / comprobación de mecanismos. **Etapas:** E-A, E-B (diagnóstico inicial).

**Problema:** dadas operaciones unitarias y un estado de entrada, elegir distribución de participación y fases para maximizar la probabilidad de una salida de control previamente definida.

**Instancia inicial [R/F]:** el ejemplo A1 de tres referencias: `U0=I`, `U1=X`, `U2=Ry(2β)` sobre `|0⟩`, SELECT y recombinación por Fourier inversa de orden 3. El óptimo analítico de la rama `C=0` es `2/3`; para `β=π/4`, `π*=(1/4,1/4,1/2)`. Una inversión de fase de la tercera rama puede anular el éxito de esa rama de medición. Conservar las tres etiquetas, incluidas las de peso cero.
»
````

Explicación de la discrepancia:

Cambio de contrato de lectura en el diagnóstico A1. A1 pide recalcular la lectura cuando cambie su dimensión efectiva y advierte contra trasplantar el valor 1/3 de un Fourier distinto. P1 mantiene las tres etiquetas aunque alguna tenga peso cero. Una máscara en el mismo F3 cambia soporte de preparación. Un cambio a F2 altera la lectura y las cotas espectrales. A1 no obliga a encoger el registro con cada máscara, por lo que la selección de P1 precisa el caso en vez de invalidar la advertencia.

[§6.3, base y relleno, L280–291 de Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:280>) · [§Tres referencias de A1, cota con F3, L169–193 de sections-07-13.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:169>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"experiments/qcd/README.md" · fecha no verificable · §Decisiones, A1 mantiene tres etiquetas y F3, L51–57. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:51>).

````text
«
## Decisiones, límites y aceptación

H es clásica. La geometría no genera puertas ni permisos; los campos no son
amplitudes. A1 mantiene las tres etiquetas y F3, con relleno explícito. Los
oráculos analíticos del barrido son controles sin entrenamiento. La selección
clásica durante entrenamiento se evalúa por su expectativa exacta; los shots se
estudian por separado y no representan hardware.
»
````

Posibilidades documentadas:

Soporte activo menor en un registro fijo de tres etiquetas con F3, o un contrato de dimensión y lectura distintos explícitamente recalculadas. El relleno de la codificación en bits constituye otra distinción y queda fuera del soporte lógico.

Consecuencias para futuras pruebas:

Cálculo de probabilidades y cotas con el mismo soporte preparado pero distinto recombinador. La identidad del observable debe constar antes de comparar.

<a id="doc-025"></a>

### DISCREPANCIA DOC-025 — Valor nulo o cero en el contador de shots exactos

Documento 1: "publication/qcd/v0.3.0/contracts.json"

Fecha del documento: 10/11/2026 (fecha de corte de la edición).

Ubicación: EpisodeOutcome, invariants, L117–121. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/contracts.json:117>).

Declaración citada:

````text
«
    "invariants": [
      "all attempts",
      "shots null for exact evaluation",
      "no fabricated times"
    ],
»
````

Documento 2: "experiments/qcd/traceability.md"

Fecha del documento: fecha no verificable.

Ubicación: §Convención de registros y cambios de orquestación, L21–26. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/traceability.md:21>).

Declaración citada:

````text
«
## Convención de registros y cambios de orquestación

En los resultados exactos de P3/P4, `shots_total=0` registra que no se ejecutaron
shots; P1/P2/P5 usan `null` cuando el contador de shots no aplica. Esta diferencia
de serialización no representa muestreo cuántico ni una diferencia del operador
matemático. Los análisis no utilizan ese campo para estimar precisión o coste.
»
````

Explicación de la discrepancia:

Cambio de convención de intercambio. El contrato candidato de EpisodeOutcome especifica nulo cuando la evaluación es exacta. El protocolo ejecutado describe P3/P4 con shots_total=0 para representar ausencia de disparos y otras familias con null cuando el contador no aplica. Se trata de campos y niveles de registro distintos. Un exportador que los homologue sin declarar semántica puede confundir ausencia de dato, evaluación exacta y contador medido. El esquema exacto A1 exige null en el campo shots.

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"publication/qcd/v0.3.0/episode.schema.json" · 10/11/2026 (fecha de corte de la edición) · EpisodePlan finito, source_kind y shots, L91–96. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/episode.schema.json:91>).

````text
«
    "source_kind": {
      "const": "exact_simulation"
    },
    "shots": {
      "type": "null"
    }
»
````

"experiments/qcd/traceability.md" · fecha no verificable · §Convención de registros, limitación por familia, L23–26. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/traceability.md:23>).

````text
«
En los resultados exactos de P3/P4, `shots_total=0` registra que no se ejecutaron
shots; P1/P2/P5 usan `null` cuando el contador de shots no aplica. Esta diferencia
de serialización no representa muestreo cuántico ni una diferencia del operador
matemático. Los análisis no utilizan ese campo para estimar precisión o coste.
»
````

Posibilidades documentadas:

Nulo para una magnitud que no aplica al intercambio exacto, y cero explícito en los resúmenes P3/P4 según su convención. Los documentos delimitan los formatos. No se encontró una conversión universal entre ellos.

Consecuencias para futuras pruebas:

Conformidad de esquema, tipo y procedencia de medición. Un contador no permite inferir precisión experimental o ejecución física.

<a id="doc-026"></a>

### DISCREPANCIA DOC-026 — Umbrales de aprendizaje A1 frente a aceptación de una campaña exploratoria

Documento 1: "docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md"

Fecha del documento: 10/11/2026.

Ubicación: §7, E-B, métrica y umbrales candidatos, L309–313. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:309>).

Declaración citada:

````text
«
Configuración candidata, antes de medir: diez datasets independientes de β con 32 contextos de entrenamiento, 16 de validación y 128 de prueba, β uniforme en el intervalo; cinco inicializaciones por dataset, máximo 500 actualizaciones por ejecución. Los contextos de prueba se congelan y se evalúan con θ fijo. Guardar números y generador, no solo semillas. El aprendizaje online en prueba, si se estudia después, constituye otro protocolo con presupuesto idéntico para todos.

Métrica primaria de aprendizaje: regret realizable medio 2/3−P_θ(C=0) en prueba, más penalizaciones/costes por separado. Umbral inicial P: regret≤0.005 y mejora de recompensa frente a 1/3≥0.20 con IC por dataset; para afirmar aprendizaje contextual de pesos, exigir además mejora frente al mejor modelo de pesos fijos/fases contextuales de al menos 0.005, con IC emparejado que excluya ese margen. Aceptar conjuntamente solo si no hay fallos de conformidad. Un umbral de regret 0.02 sería insuficiente: permitiría superar el ensayo sin mejorar los mejores pesos constantes. A β=π/4, superar la cota analítica de cualquier par comprueba utilización ventajosa de tres alternativas bajo este contrato, no utilidad arquitectónica. Si el ansatz no expresa la familia óptima, reportar también su mejor aproximación conocida y no atribuir todo el fallo al optimizador.

Exacto primero, muestreo después con presupuesto de shots separado. Informar entropía, KL, soporte, sensibilidad a fase, variación de π con β, gradientes y éxito por **intento**. No optimizar entropía como métrica final de utilidad. Un modelo puede mejorar sin concentrarse más; otro puede concentrarse y empeorar.
»
````

Documento 2: "experiments/qcd/README.md"

Fecha del documento: fecha no verificable.

Ubicación: §Decisiones, límites y aceptación, L66–69. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:66>).

Declaración citada:

````text
«
Conformidad: geometría normalizada 1e-12; unitariedad y probabilidad 1e-10;
gradientes 1e-6*max(1,|g|). La puerta de conformidad bloquea la campaña si falla.
El éxito técnico no exige una ventaja experimental. Regret A1<=.005 y ganancia
contextual>=.005 son objetivos exploratorios, no criterios para excluir corridas.
»
````

Explicación de la discrepancia:

Cambio de criterio experimental. A1 propone alcanzar regret pequeño y superar un control de pesos fijos para poder afirmar aprendizaje contextual. El protocolo ejecutable usa regret ≤.005 y ganancia ≥.005 como objetivos exploratorios. Su puerta técnica exige conformidad y no excluye corridas que pierdan. Alcanzar calidad en una condición, aceptar una corrida y confirmar utilidad son criterios separados.

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"publication/qcd/v0.3.0/sections-07-13.qmd" · 10/11/2026 (fecha de corte de la edición) · §Aprendizaje, objetivos sujetos a prerregistro, L286–290. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:286>).

````text
«
## Aprendizaje

E-B compara C0/C1/C2/C3, pesos/fases fijos o aprendidos, selección, mezcla, control coherente, emulador analítico y circuito plano de igual familia. Se comienza con modelos pequeños de rasgos públicos de $\beta$; una incapacidad del ansatz no se atribuye automáticamente al optimizador.

Como configuración P heredada de A1: diez datasets independientes de 32/16/128 contextos de entrenamiento/validación/prueba, cinco inicializaciones y máximo 500 actualizaciones. Se guardan valores y generador, no solo semillas. La métrica primaria del diagnóstico es regret $2/3-P_\theta(C=0)$, con costes y penalizaciones separados. El objetivo candidato regret≤0,005 y mejora contextual≥0,005 frente al mejor peso fijo debe prerregistrarse; superar solo el control 1/3 no demuestra aprendizaje contextual. Ninguna de estas cifras es un resultado de esta edición.
»
````

"experiments/qcd/README.md" · fecha no verificable · §Evidencia, alcance exploratorio, L78–86. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:78>).

````text
«
`plan.json` enumera cada trabajo; `manifest.json` registra ejecución y límites;
`raw` conserva observaciones; `analysis` contiene tablas, IC, figuras y reporte.
Los IC bootstrap95% usan 10 000 remuestreos de datasets/trayectorias/familias.
Inicializaciones, episodios correlacionados y repeticiones temporales son anidados.
Las comparaciones son exploratorias y no ajustadas por multiplicidad.

Extensiones fuera del alcance acordado: paseo, H cuántica, entrenamiento online,
hardware, construcción geométrica general y síntesis optimizada a puertas.
Los conteos físicos no disponibles se registran como nulos.
»
````

Posibilidades documentadas:

Evaluar contra el óptimo 2/3 y el mejor peso fijo en la tarea de tres referencias. E-B plantea criterio candidato prerregistrado para la hipótesis. El perfil exploratorio preserva cobertura y resultados negativos sin hacer de esos umbrales una aprobación científica.

Consecuencias para futuras pruebas:

Una prueba de conformidad distingue error del circuito de mala calidad. El contraste de aprendizaje necesitará hipótesis y margen adoptados antes de evaluar.

<a id="doc-027"></a>

### DISCREPANCIA DOC-027 — Alcance de las ablaciones espaciales de P6

Documento 1: "experiments/p6/source_protocol_v0.1.0.md"

Fecha del documento: 11/11/2026.

Ubicación: §6.2, T-noG y atribución, L162–170. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/source_protocol_v0.1.0.md:162>).

Declaración citada:

````text
«
### 6.2. Ablaciones para atribución

- **T-noQ:** sustituir QCD por selector contextual clásico, conservando las entradas, optimización y presupuesto.
- **T-noG:** sustituir representación espacial esférica por índice convencional, preservando ubicación, restricciones y validación espacial.
- **T-noH:** sustituir H por mediador plano, preservando contratos, memoria, TTL y permisos.
- **T-noCache** (diagnóstico opcional): misma semántica con caché deshabilitada donde sea posible.
- **C-SPHERE:** control convencional que utiliza una estructura de esferas, pero no relevancia QCD ni H; ayuda a separar la ventaja de indexación del resto.

**Atribución:** `T-FULL − T-noG` estima el efecto de *esa sustitución implementada*, no una propiedad universal de superficies esféricas. Para sostener una afirmación de “las esferas son mejores que otras formas”, incluir un estudio específico con regiones cúbicas, BVH/octree u otras primitivas con prestaciones pareadas.
»
````

Documento 2: "docs/Trinity_Plataforma_Unificada_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §Geometría y topología, compilación y T-noG histórico, L94–103. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:94>).

Declaración citada:

````text
«
En P6 la compilación conserva cobertura en origen/destino y alineación direccional.
Las actualizaciones se compilan después de cada evento público, incluido cambio
de anfitrión. Sus consultas usan tablas; versiones, caducidad, revocaciones y
precondiciones se comprueban en el simulador. La fuente geométrica se conserva en
la evidencia del evaluador. El coste de compilación y de actualizar tablas se incluye
en el supervisor; no se afirma que esas relaciones se obtengan gratuitamente.

Esta ablación mide representación con información equivalente. `T-noG` histórico
usa BVH y sigue siendo geométrico. Poisson mantiene su discretización espacial;
el modo plano regional histórico tampoco constituye geometría ausente.
»
````

Explicación de la discrepancia:

Ampliación compatible del significado de geometría. El nombre T-noG podría sugerir ausencia de geometría, pero su definición original preserva ubicación y predicado espacial y cambia el índice. La variante compilada posterior conserva cobertura y características geométricas, comparando representaciones con información equivalente. No hay una intervención que suprima todas las relaciones espaciales en ninguna de esas dos descripciones.

[§Mecanismos y controles, L13–23 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:13>) · [§9, controles de falsación, L275–280 de source_protocol_v0.1.0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/source_protocol_v0.1.0.md:275>).

Estado de resolución documental:

- No es una contradicción real; corresponde a una ampliación compatible.

Evidencia de resolución (si existe):

"experiments/platform/protocol.md" · 12/11/2026 · §Dominios y combinaciones, topología compilada, L16–21. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/platform/protocol.md:16>).

````text
«
El proveedor compilado soporta SID fijo y P6: conserva rutas, K, cobertura,
alineación, identidad y revisiones. Compila las actualizaciones sólo cuando son
observables y contabiliza su coste. No recibe calendario futuro. En v0.1 los
nacimientos compilados fuera de las capacidades registradas se rechazan;
R1 y crecimiento numérico conservan sus proveedores nativos y límites históricos.
Geometría física, discretización PDE y geometría organizativa son contratos distintos.
»
````

Posibilidades documentadas:

Escaneo esférico, índice convencional BVH/octree según la propuesta e índice/topología compilada con información igualada. Un escenario sin localidad documentado en P6 es control negativo distinto de retirar geometría al adaptador.

Consecuencias para futuras pruebas:

Conformidad de conjuntos exactos, efectos de actualizaciones y coste por representación. Para medir ausencia de información espacial haría falta otro contrato explícito.

<a id="doc-028"></a>

### DISCREPANCIA DOC-028 — Garantía de antigüedad del dispatcher y admisión TU

Documento 1: "docs/Trinity_SID_CRC_v0_2.md"

Fecha del documento: fecha no verificable.

Ubicación: §Políticas, servicio al más antiguo, L40–45. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:40>).

Declaración citada:

````text
«
Las políticas disponibles son `sid`, `fifo`, `adaptive`, `crc` y `graph`.
`adaptive` usa señales sin construir geometría; `graph` implementa el control de
afinidad compilada con las mismas responsabilidades. CRC no recibe el almacén.
`Dispatcher` comparte su cuota entre todas las épocas, revalida lecturas y plazos
al reservar y libera reservas al acabar. Cada octavo despacho atiende al más
antiguo admisible. La garantía supone duraciones finitas y elegibilidad persistente.
»
````

Documento 2: "docs/Trinity_TU_Implementacion_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §Comportamiento por prueba, contrato de eventos, L69–72. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:69>).

Declaración citada:

````text
«
Los intervalos de ejecución son `[inicio, fin)`. En cada instante se completan
trabajos, se aplican eventos, se actualiza validez, se observa y se proponen
admisiones. Los desempates científicos usan identidades. No hay `sleep` para
representar duraciones, ni una admisión privilegiada cada ocho despachos.
»
````

Explicación de la discrepancia:

Diferencia de política y garantías entre perfiles. SID+CRC obliga a atender al más antiguo admisible cada octavo despacho bajo supuestos de duración y elegibilidad. La plataforma conserva esa regla en el dispatcher común, pero TU declara que su entorno de eventos no tiene tal admisión privilegiada. Que CRC esté activo en ambos perfiles no da la misma garantía de progreso ni la misma secuencia de decisiones. La autoridad de validación permanece separada de la política.

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_Plataforma_Unificada_v0_1.md" · fecha no verificable · §Arquitectura y contratos, dispatcher común, L51–55. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:51>).

````text
«
SidEngine admite inyección explícita de responsabilidades, estimador y política.
Las políticas convencionales no construyen el campo CRC. FullWorkProvider ejecuta
el mismo CompiledPlan sin SidStore: verifica fuentes, unidades/tipos al compilar,
dependencias, rutas, reservas, operador y resultado antes de publicar el lote.
El dispatcher común conserva servicio al más antiguo cada octava admisión.
»
````

"docs/Trinity_TU_Implementacion_v0_1.md" · fecha no verificable · §Comportamiento por prueba, excepción de TU, L69–72. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:69>).

````text
«
Los intervalos de ejecución son `[inicio, fin)`. En cada instante se completan
trabajos, se aplican eventos, se actualiza validez, se observa y se proponen
admisiones. Los desempates científicos usan identidades. No hay `sleep` para
representar duraciones, ni una admisión privilegiada cada ocho despachos.
»
````

Posibilidades documentadas:

Servicio periódico al más antiguo en el dispatcher SID+CRC y políticas de despacho TU bajo la regla de eventos y los recursos simulados. Ambas respetan elegibilidad, con garantías de equidad distintas.

Consecuencias para futuras pruebas:

Una traza contractual con carga persistente discrimina las secuencias. La equidad bajo llegadas continuas requiere fijar los supuestos de cada perfil.

<a id="doc-029"></a>

### DISCREPANCIA DOC-029 — Definición de B2 como óptimo dinámico o referencia instantánea

Documento 1: "experiments/tu/protocol.md"

Fecha del documento: 12/11/2026 (fecha de formulación).

Ubicación: §9.6, controles de T07, L608–615. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:608>).

Declaración citada:

````text
«
### 9.6. Controles

- **B0 — Centralizado básico:** cola de tareas listas + permisos + política FIFO/EDF definida.
- **B1 — Centralizado fuerte:** DAG incremental convencional, caché por versiones, planificador de prioridades y enrutamiento Dijkstra; mismas reglas de dominio.
- **B2 — Control de optimización:** MILP/CP-SAT en T07-S cuando el horizonte y las variables permitan certificación; en T07-M/L usar cotas/heurísticas claramente etiquetadas.
- **C1–C6 — Ablaciones Trinity:** ejecutar solo configuraciones válidas en la matriz de capacidades. Comparar B1 con C6 sobre mismas instancias y límites.

**Regla de equidad:** cada control puede usar un preprocesamiento comparable o incluir el suyo en el coste medido. Los valores de utilidad simulada no justifican omitir la latencia real de planificación. Si un algoritmo alcanza mejor utilidad porque emplea mucho más CPU, el hallazgo debe aparecer como intercambio y no como victoria absoluta.
»
````

Documento 2: "docs/Trinity_TU_Implementacion_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §Comportamiento por prueba, B2, L62–67. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:62>).

Declaración citada:

````text
«
| T07 | Entorno nuevo, B0/B1, versiones, rutas, recursos, acciones y C1–C6 admitidos | B2 disponible es enumeración exacta de una admisión instantánea hasta 12 tareas; no es óptimo global dinámico |

El B2 instantáneo se etiqueta como referencia local. **No satisface un oráculo
MILP del horizonte dinámico completo de T07-S**, y no habilita gaps respecto de
ese óptimo. Para T07-S/M con más de 12 tareas queda `UNSUPPORTED` antes de iniciar
workers. Las cotas globales y ese oráculo completo permanecen pendientes.
»
````

Explicación de la discrepancia:

Cambio de alcance del oráculo. El protocolo propone MILP/CP-SAT en T07-S si horizonte y variables permiten certificación. El perfil documenta enumeración exacta de un instante hasta doce tareas y deja pendiente el oráculo del horizonte dinámico. La condición T07-S de cincuenta tareas no es comparable contra el segundo B2 por tamaño. Una diferencia contra una admisión local tampoco es una brecha contra la máxima utilidad de trayectoria.

[§9.4, escalas, L583–589 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:583>) · [§9.2, observación y objetivo, L535–550 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:535>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_TU_Verificacion_v0_1.md" · fecha no verificable · §Límites, soporte y referente, L72–76. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:72>).

````text
«
B2 sólo tiene enumeración exacta de admisión instantánea hasta 12 tareas; el
óptimo global dinámico de T07 no está implementado. Los tamaños superiores quedan
`UNSUPPORTED` para ese control. Los modelos T07 iniciales son heurísticas de
priorización con entrenamiento contextual sintético; no están validados como
predictores de la utilidad integral de T07.
»
````

"docs/Trinity_TU_Programa_Principales_v0_1.md" · fecha no verificable · §Condiciones y puertas, alcance del programa, L35. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:35>).

````text
«
T07-M y superiores requieren contratos verificados de los dominios, T07-S completo, intentos B1 válidos y replay conforme. Un piloto P01 con MILP incompleto puede acreditar su conformidad funcional; no acredita cobertura de su principal. B2 sigue limitado a admisión instantánea pequeña.
»
````

Posibilidades documentadas:

Oráculo exacto global condicionado a certificación, enumerador instantáneo pequeño o cotas y heurísticas etiquetadas para escalas mayores, según protocolo. La referencia instantánea no resuelve la formulación dinámica.

Consecuencias para futuras pruebas:

Comprobación de factibilidad y óptimo local en un estado finito. El óptimo dinámico exige fijar horizonte, información disponible para el oráculo y certificado global antes de diseñar una prueba.

<a id="doc-030"></a>

### DISCREPANCIA DOC-030 — Índices P04 para consultas nuevas, compilación y mantenimiento

Documento 1: "experiments/tu/protocol.md"

Fecha del documento: 12/11/2026 (fecha de formulación).

Ubicación: §6.3, generación, actualizaciones y controles, L375–383. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:375>).

Declaración citada:

````text
«
### 6.3. Generación y ejecución

- Redes con `64`, `256`, `1,024`, `4,096` nodos; jerarquías `2–5` niveles, densidades y solapamientos especificados.
- Consultas de cobertura uniformes, concentradas y próximas a fronteras entre regiones.
- Dos regímenes: muchas consultas por actualización (amortización favorable a compilar) y pocas consultas por actualización (amortización desfavorable).
- Actualizaciones de `1 %`, `5 %`, `20 %` de asignaciones/aristas según subprueba; reconstrucción completa e incremental como variantes medidas.

**Controles P04-A:** búsqueda exhaustiva, índice por región, árbol espacial apropiado (si geometría comparable), mapa/hash de responsabilidades cuando proceda.  
**Controles P04-B:** Dijkstra; A* con heurística **admisible** si existe; búsqueda jerárquica convencional; recomputación del camino tras cambios.
»
````

Documento 2: "docs/Trinity_TU_Implementacion_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §Comportamiento por prueba, P04-A y P04-B, L58–59. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:58>).

Declaración citada:

````text
«
| P04-A | Escaneo/BVH existentes, hash espacial y conjunto compilado; movimiento y cambio de anfitrión | La tabla compilada responde sólo las consultas declaradas; el hash y BVH sí responden consultas nuevas |
| P04-B | Grafo dinámico no negativo, Dijkstra y superposición jerárquica de fronteras con caminos locales | Bellman–Ford independiente y enumeración pequeña; no se incorpora A* |
»
````

Explicación de la discrepancia:

Cambio de alcance en la variante de topología. El diseño propone reconstrucción e incremental como variantes medidas, con consultas próximas a fronteras y cambios de asignación/aristas. El perfil delimita tabla compilada a consultas declaradas, resuelve consultas nuevas con BVH/hash y reconstruye al publicar actualizaciones. La amortización depende del régimen consultas/actualización. Ausencia de A* es compatible con la condición de que exista heurística admisible y se use como control. Los dos subproblemas P04 tienen contratos separados.

[§6.2, definición de cobertura y ruta, L363–373 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:363>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_TU_Verificacion_v0_1.md" · fecha no verificable · §Límites, reconstrucción registrada, L78–81. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:78>).

````text
«
Los índices P04 se reconstruyen al publicar sus actualizaciones; esos costes se
registran. No se acredita mantenimiento incremental de BVH. Los porcentajes
de perturbación se materializan en entidades enteras: la agenda y el número real
de recursos/fuentes afectados deben acompañar el porcentaje solicitado.
»
````

"experiments/tu/protocol.md" · 12/11/2026 (fecha de formulación) · §10.3, costes amortizados, L662–670. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:662>).

````text
«
### 10.3. Complejidad empírica y costos de setup

Ajustar `log T = log a + b log n` para condiciones homogéneas y publicar rango de tamaños, incertidumbre del exponente y residuos. En T07, el tamaño es multidimensional: cambiar una dimensión a la vez o usar modelo explícito de múltiples factores. El coste amortizado de geometría y caché debe incluir inicialización, modificaciones e invalidación según horizonte:

\[
T_{\mathrm{amortizado}}=\frac{T_{\mathrm{build}}+T_{\mathrm{updates}}+T_{\mathrm{queries}}}{N_{\mathrm{consultas}}}.
\]

Reportar por separado build y query para que el lector pueda evaluar otro régimen de uso. En todos los casos, distinguir trabajo del simulador/oráculo de trabajo de la política medida.
»
````

Posibilidades documentadas:

Tabla de consultas conocidas, índice que acepta puntos nuevos y mantenimiento incremental propuesto. En rutas se documentan Dijkstra y superposición jerárquica, con Bellman–Ford como referencia de coste. Costes de construcción, cambios y consulta tienen ámbitos distintos.

Consecuencias para futuras pruebas:

Una prueba de conformidad separa consulta nueva de repetida y snapshot válido de obsoleto. Para comparar mantenimiento incremental se requiere fijar su contrato y qué piezas de índice se mantienen.

<a id="doc-031"></a>

### DISCREPANCIA DOC-031 — Recuperación de nivel de servicio frente a finalización de trabajo afectado

Documento 1: "experiments/tu/protocol.md"

Fecha del documento: 12/11/2026 (fecha de formulación).

Ubicación: §8.2, objetivo y T_recup, L475–481. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:475>).

Declaración citada:

````text
«
**Objetivo compuesto (pesos preregistrados):**

\[
\min J=C_{\max}+\alpha W+\beta T_{\mathrm{recup}}
\]

`W`: trabajo ejecutado que no contribuye a resultados finales válidos; `T_recup`: desde el fallo hasta recuperar un nivel de servicio predefinido. Las tres cantidades deben normalizarse a una escala compatible si se agregan. Reportar también cada eje sin agregación.
»
````

Documento 2: "publication/tu/v0.1.0/manuscript.qmd"

Fecha del documento: 13/11/2026 (fecha de corte de la edición).

Ubicación: §Recuperación, regla del piloto, L190. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/manuscript.qmd:190>).

Declaración citada:

````text
«
La recuperación se mide desde el evento hasta una finalización válida posterior de trabajo afectado que dispone de recursos y dependencias. Ningún caso de este piloto quedó censurado, pero la regla de censura sigue vigente: si no ocurre recuperación dentro del horizonte, su tiempo no se reemplaza por cero. Estudiar perturbaciones intensas y tamaños mayores puede cambiar tanto la posibilidad de recuperación como su coste; esos estratos permanecen sin medir en esta edición.
»
````

Explicación de la discrepancia:

Cambio de criterio operacional de una métrica. El protocolo mide tiempo hasta un nivel de servicio predefinido y ROB-04 exige restaurar capacidad/servicio antes de un plazo. El informe piloto operacionaliza el extremo como una finalización válida posterior de trabajo afectado. La finalización puede ocurrir aunque otros trabajos afectados sigan pendientes o no vuelva la capacidad anterior. La media del perfil se condiciona a recuperación observada y conserva eventos censurados. La evidencia acota el indicador del piloto. El nivel de servicio general equivalente para otros escenarios sigue abierto.

[§2.1, ROB-04, L140 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:140>) · [ROB-04, definición reproducida, L212–217 de metrics.json](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/metrics.json:212>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_TU_Implementacion_v0_1.md" · fecha no verificable · §Comportamiento por prueba, afectación y censura, L79–84. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:79>).

````text
«
En P06, `W` se obtiene del trabajo total ejecutado menos el que contribuye a los
resultados finales válidos; incluye tareas interrumpidas, resultados invalidados
y progreso sin publicar al cierre. La recuperación exige finalizar trabajo
afectado; no se satisface por una finalización cualquiera. Las observaciones
censuradas se conservan. La media publicada es condicional a recuperación
observada; no se presenta como media incondicional de todos los eventos.
»
````

Posibilidades documentadas:

Tiempo hasta una finalización afectada y tiempo hasta un nivel de servicio declarado, junto con tasa antes del plazo y registro de censura. La fuente general no elige un umbral adicional verificable para identificar cuándo ambos coinciden.

Consecuencias para futuras pruebas:

Una traza con varias tareas afectadas puede distinguir ambos extremos si se fija primero el nivel de servicio y el plazo. Sin esa decisión solo se comprueba el marcador operativo.

<a id="doc-032"></a>

### DISCREPANCIA DOC-032 — Regret de P03 y la información admisible del óptimo de referencia

Documento 1: "experiments/tu/metrics.json"

Fecha del documento: fecha no verificable.

Ubicación: CAL-03, definición de la referencia, L122–127. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/metrics.json:122>).

Declaración citada:

````text
«
  "CAL-03": {
    "category": "Calidad",
    "name": "Regret acumulado",
    "unit": "recompensa",
    "definition": "`Σ_t [U_t(a*_t) − U_t(a_t)]` cuando existe acción óptima evaluable bajo la **misma información/estado**; no llamar regret a una mera diferencia entre políticas."
  },
»
````

Documento 2: "publication/tu/v0.1.0/manuscript.qmd"

Fecha del documento: 13/11/2026 (fecha de corte de la edición).

Ubicación: §Selección contextual, regret esperado del episodio, L137–142. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/manuscript.qmd:137>).

Declaración citada:

````text
«
Una vez superada A, P03-B estudia calidad de selección en catálogos de cuatro candidatos y cien episodios por instancia, con la familia aditiva. Las políticas reciben las mismas características, recompensas, costes y máscara de validez. Las probabilidades verdaderas permanecen en el evaluador. Si $a_e$ es la elección del episodio y $A_e$ el conjunto elegible, el regret esperado se interpreta como

$$
\mathcal R_e=\max_{a\in A_e}\bigl(p_a r_a-c_a\bigr)
-\bigl(p_{a_e}r_{a_e}-c_{a_e}\bigr).
$$ {#eq-regret}
»
````

Explicación de la discrepancia:

Tensión semántica de métrica y comparador. CAL-03 exige una acción óptima evaluable bajo la «misma información/estado». El protocolo P03 y el informe piloto maximizan p_a r_a−c_a con probabilidades verdaderas reservadas al evaluador. Pueden estar evaluando las mismas alternativas de un estado, pero el oráculo dispone de información no observable para la política. La barra entre información y estado no fija si compartir el estado basta para la etiqueta CAL-03. La igualdad de observaciones entre políticas se conserva. El vacío es si el techo de información completa satisface el catálogo o requiere distinguirse de un óptimo bajo la observación pública. El promedio de la edición y la suma de CAL-03 difieren además por el número de episodios y se distinguen declarando agregación y denominador.

[§2.1, CAL-02 y CAL-03, L124–125 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:124>) · [§5.2–5.3, probabilidades ocultas y techo, L301–327 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:301>) · [§2.1, convención UNAVAILABLE, L147 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:147>).

Estado de resolución documental:

- Contradicción vigente sin resolución.

Evidencia de resolución (si existe):

No se encontró resolución formal documentada.

Posibilidades documentadas:

Techo explícito con utilidad verdadera para P03 y referencia bajo misma información/estado de la definición general. El protocolo permite declarar UNAVAILABLE cuando no hay oráculo aplicable y mantener una diferencia de utilidad. No se encontró una política aprobada que concilie esos criterios para CAL-03.

Consecuencias para futuras pruebas:

Requiere primero una decisión sobre la información del comparador y el estimando. Una comprobación matemática posterior puede distinguir techo y mejor acción bajo la observación pública, aun para el mismo conjunto elegible.

<a id="doc-033"></a>

### DISCREPANCIA DOC-033 — Evaluaciones por episodio de actualización frente a acumulado de P02

Documento 1: "experiments/tu/protocol.md"

Fecha del documento: 12/11/2026 (fecha de formulación).

Ubicación: §4.4, métricas y resultado primario, L280–289. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:280>).

Declaración citada:

````text
«
| COR-01..04, CAL-04 | Todos los outputs coinciden con oráculo; **cero reutilizaciones de resultados obsoletos**; registrar error absoluto/relativo por operación. |
| REC-03, EST-07 | Medir operaciones evitadas, invalidaciones necesarias, hits válidos, misses y sobreinvalidaciones. Cache hit elevado sin exactitud **no** es avance. |
| REN-01..05, REN-03 | Ahorro real end-to-end por actualización, no solo tiempo de evaluación excluyendo invalidación; speedup vs full recompute y vs caché convencional. |
| REC-01..04, ESC-01..05 | Detectar si el ahorro en CPU tiene coste excesivo en memoria/caché, y el punto donde la recomputación completa se vuelve preferible. |
| EST-04..05, EST-09, EST-06 si aplica | Cuánto despacho adicional genera CRC y cuánta coordinación se realiza para un cambio pequeño. |
| ROB-01..02, ROB-05 | Estabilidad del ahorro al crecer el porcentaje de fuentes modificadas, densidad y profundidad. |
| ABL-01, ABL-03, ABL-04 | Cuánto es beneficio de SID y cuánto queda tras activar CRC; contraste justo con un incremental convencional. |

**Resultado primario:** tiempo real de actualización **válida** y número de evaluaciones por episodio.  
**Resultado secundario:** memoria pico y tasa de reutilización válida.
»
````

Documento 2: "publication/tu/v0.1.0/manuscript.qmd"

Fecha del documento: 13/11/2026 (fecha de corte de la edición).

Ubicación: §Incrementalidad, agregado piloto, L113–117. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/manuscript.qmd:113>).

Declaración citada:

````text
«
# Incrementalidad: menos evaluaciones, mayor coste real {#sec-p02}

P02 utiliza DAG de 1000 nodos, veinte actualizaciones y una fracción de cambio del 5 %. La recomputación completa realiza 21000 evaluaciones medias, contando la evaluación inicial y las posteriores a cada actualización. Dirty-bit, memoización, SID y SID+CRC ejecutan 20457.6; SID sin reutilización vuelve a 21000. La reducción relativa de evaluaciones es, por tanto, aproximadamente 2.583 %. La reutilización existe y coincide con los controles incrementales, pero la propagación de las dependencias deja poco trabajo evitable en esta carga.

La @fig-incrementalidad muestra por qué este resultado funcional no se traduce en ahorro temporal. La recomputación completa tarda 1.5308 s de media por proceso; SID, 34.112 s, y SID+CRC, 36.295 s. El tiempo interno de actualización es 0.13260 s para completa y 32.518 s para SID. Aunque los costes completos incluyen preparación y arranque, la diferencia también está presente dentro del cálculo instrumentado: no puede explicarse únicamente por iniciar un proceso nuevo.
»
````

Explicación de la discrepancia:

Cambio de ventana y agregación de medida. El protocolo toma tiempo de actualización válida y evaluaciones por episodio. La publicación declara que el total de 21 000 evaluaciones de recomputación completa incluye la evaluación inicial y veinte estados posteriores. Ese acumulado describe el coste de toda la secuencia y no es el número por cambio. El texto da además tiempo interno y tiempo por proceso, pero la frase citada no define si el reloj interno registra exactamente la misma población que el contador. Atribuir al total ahorro marginal por actualización requiere conocer qué parte es inicial.

[§4.2, secuencia U y objetivos, L245–263 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:245>) · [§2.1, tiempos por fase, L109–113 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:109>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"publication/tu/v0.1.0/manuscript.qmd" · 13/11/2026 (fecha de corte de la edición) · §Incrementalidad, población del recuento, L115. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/manuscript.qmd:115>).

````text
«
P02 utiliza DAG de 1000 nodos, veinte actualizaciones y una fracción de cambio del 5 %. La recomputación completa realiza 21000 evaluaciones medias, contando la evaluación inicial y las posteriores a cada actualización. Dirty-bit, memoización, SID y SID+CRC ejecutan 20457.6; SID sin reutilización vuelve a 21000. La reducción relativa de evaluaciones es, por tanto, aproximadamente 2.583 %. La reutilización existe y coincide con los controles incrementales, pero la propagación de las dependencias deja poco trabajo evitable en esta carga.
»
````

Posibilidades documentadas:

Informar cada actualización válida de U bajo el objetivo de P02 y declarar un total de secuencia con inicialización y cambios, como en el piloto. El estándar general exige fases separadas y conserva el coste de extremo a extremo.

Consecuencias para futuras pruebas:

Conformidad de episodios, fases y denominadores a partir de una traza que identifique estado inicial y cambios. No se deduce una regla de tiempo a partir del contador publicado.

<a id="doc-034"></a>

### DISCREPANCIA DOC-034 — Revocación de acceso durante una acción comprometida

Documento 1: "experiments/tu/protocol.md"

Fecha del documento: 12/11/2026 (fecha de formulación).

Ubicación: §7.2, política de revocación, L431. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:431>).

Declaración citada:

````text
«
Acordar semántica de revocaciones **antes** de comparar: por defecto, una revocación bloquea nuevas admisiones; las operaciones ya comprometidas siguen una política explícita del dominio (continuar, cancelar o compensar), idéntica para todos.
»
````

Documento 2: "docs/Trinity_TU_Implementacion_v0_1.md"

Fecha del documento: fecha no verificable.

Ubicación: §Comportamiento por prueba, P05, L60. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:60>).

Declaración citada:

````text
«
| P05 | Llegadas, plazos, varios recursos, permisos, incompatibilidades; FIFO, EDF, valor/duración, CRC y MILP | Una revocación conserva la admisión capturada; una cancelación explícita aborta |
»
````

Explicación de la discrepancia:

Cambio de semántica de permisos y momento de commit. El protocolo TU deja abierta la política de una acción ya comprometida y enumera continuar, cancelar o compensar. El perfil P05 conserva la admisión capturada y trata una cancelación explícita como otro evento. P6 revalida después de una propuesta y antes de comprometer un efecto. QCD distingue congelación de la máscara e incidencia durante el episodio. Revocar antes de commit y suspender una admisión ya efectuada son obligaciones temporales diferentes. No aparece una regla universal que transfiera el tratamiento P05 a una ventana coherente o a todo adaptador.

[§Mundo y semántica, frontera de admisión, L43–47 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:43>) · [§Elegibilidad, revocación y fallos, L175–177 de formalizacion.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:175>) · [§10.1, contribución aceptada, L271–277 de Trinity_Sistema_Inteligente_Dependencias_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:271>).

Estado de resolución documental:

- Resuelta únicamente para un prototipo o perfil específico.

Evidencia de resolución (si existe):

"docs/Trinity_TU_Implementacion_v0_1.md" · fecha no verificable · §Comportamiento por prueba, eventos y validez vigente, L69–77. [Fuente](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:69>).

````text
«
Los intervalos de ejecución son `[inicio, fin)`. En cada instante se completan
trabajos, se aplican eventos, se actualiza validez, se observa y se proponen
admisiones. Los desempates científicos usan identidades. No hay `sleep` para
representar duraciones, ni una admisión privilegiada cada ocho despachos.

`route` exige un mensaje contractual, extremos, permiso y snapshot vigentes.
`request`/`release` reservan/liberan el vector de recursos de una solicitud.
`reuse` exige certificado y hash de versiones, procedencia válida y permiso
actual. La reutilización no puede publicar una tarea que aún se esté ejecutando.
»
````

Posibilidades documentadas:

Continuidad, cancelación o compensación para acciones ya comprometidas en el protocolo general. P05 fija continuidad salvo cancelación explícita. P6 exige rechazo de propuesta obsoleta antes del efecto. QCD deja al contrato registrar/aplicar al siguiente plan o invalidar el resultado de una ejecución afectada.

Consecuencias para futuras pruebas:

Una prueba de conformidad puede fijar revocación inmediatamente antes y después de commit y verificar qué efecto se conserva. Para un régimen común se requiere fijar la frontera de autoridad y visibilidad a cada perfil.

## D. Resoluciones formales encontradas

Ningún conflicto del índice tiene acreditada una resolución general aprobada que sustituya todas las formulaciones implicadas. Sí hay resoluciones explícitas con autoridad circunscrita. Las citas que fijan el alcance están en las fichas correspondientes.

| Ámbito | Casos resueltos para un perfil | Fuente de la delimitación |
|---|---|---|
| Geometría | [DOC-001](#doc-001), [DOC-002](#doc-002), [DOC-003](#doc-003), [DOC-005](#doc-005), [DOC-008](#doc-008) | Errata v0.1, validación de márgenes R1 y registro por snapshot de P6/P04-A. [Errata](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md:7>) · [Protocolo R1](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Protocolo_Recursividad_R1_v0_1.md:62>) · [P6](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:43>). |
| SID y CRC | [DOC-012](#doc-012), [DOC-014](#doc-014), [DOC-017](#doc-017), [DOC-019](#doc-019), [DOC-020](#doc-020), [DOC-028](#doc-028) | Perfil de rutas y firmas, prioridades CRC, condición de respaldo QCD y servicio del dispatcher. [Plan SID](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md:35>) · [SID+CRC](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:40>) · [QCD, respaldo](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/formalizacion.qmd:212>) · [TU, orden de eventos](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:69>). |
| QCD exploratorio | [DOC-024](#doc-024), [DOC-025](#doc-025), [DOC-026](#doc-026) | Tres etiquetas/F3, formatos de shots y puerta de conformidad. [Protocolo QCD](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:51>) · [Trazabilidad](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/traceability.md:21>). |
| TU | [DOC-029](#doc-029), [DOC-030](#doc-030), [DOC-031](#doc-031), [DOC-033](#doc-033), [DOC-034](#doc-034) | Límites del oráculo B2, mantenimiento de índices, regla de recuperación, acumulación P02 y continuidad P05. [Implementación TU](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:51>) · [Verificación TU](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Verificacion_v0_1.md:72>) · [Informe de pilotos](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/manuscript.qmd:113>). |

Las reformulaciones de [DOC-004](#doc-004), [DOC-021](#doc-021), [DOC-022](#doc-022) preservan alternativas explícitas sin acreditar adopción general. En particular, el retiro del paseo como modelo recomendado es explícito **en la reformulación ND**, y la formalización mantiene pendiente la aprobación científica. [Análisis de centro óptimo](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:130>) · [Reformulación](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:3>) · [Estado de QCD 0.3.0](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:312>).

## E. Contradicciones todavía vigentes

- [DOC-032](#doc-032). **CAL-03 y el conjunto de información del comparador.** El criterio general de «misma información/estado» sigue junto al techo de P03 calculado con probabilidades únicamente disponibles para el evaluador. La documentación necesita determinar cuál de estas nociones admite el nombre CAL-03. La fórmula de P03 sí está escrita y su denominador puede identificarse. Lo pendiente es su correspondencia con el alcance normativo del catálogo. [Catálogo, L122–127](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/metrics.json:122>) · [Protocolo, L301–327](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:301>) · [Edición piloto, L137–144](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/v0.1.0/manuscript.qmd:137>).

## F. Decisiones abiertas sin contradicción explícita

- **Geometría general.** Las reglas para radios desiguales y grupos mayores requieren centro, selector, certificado de holgura y tratamiento de coincidencias. También quedan abiertas pluralidad de hijas con las mismas progenitoras, semilla interior y catálogo de escalas. Las decisiones explícitas R1 y R2 se limitan a sus dominios. [OPEN-01–12, L1159–1172 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:1159>) · [§11.6–11.7, duplicación y cuotas, L651–657 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:651>) · [§4, recursividad, L123–155 de RESEARCH_ROADMAP.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/RESEARCH_ROADMAP.md:123>).
- **Identidad, movimiento y profundidad.** F2/P04-A declaran cambios entre snapshots. Sigue abierta su correspondencia con la identidad inmutable del núcleo. Tier contextual, generación regional, nivel numérico y profundidad atravesada describen magnitudes distintas. EST-02 pide máximo y distribución recorridos, mientras binary-v1 ofrece una malla de niveles configurados. Las fuentes no fijan una conversión general entre ellos. [§4.2–4.4, Tier y generación, L235–250 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:235>) · [§Mundo y semántica, L43–54 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:43>) · [§Capacidad interior, niveles numéricos, L62–68 de Trinity_Optimizacion_Autonomia_Diseno.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Optimizacion_Autonomia_Diseno.md:62>) · [§2.1, EST-01/02, L127–128 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:127>) · [§Geometría y recursividad, L90–101 de Trinity_TU_Implementacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:90>).
- **Activación, redundancia y composición cuántica.** Las interacciones múltiples necesitan una medida/normalización y regla de activación que no duplique soportes. Continúa abierta la elección entre calendario secuencial, simultaneidad compatible y Hamiltoniano efectivo, incluyendo unidades, errores y realizabilidad. La primera propuesta distingue esas posibilidades. El efecto del orden en 3Q no selecciona una regla general. [A5, folio 7, página física 8, líneas 7–9 de extracción de Trinity_Propuesta_v0_1_1.pdf](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Propuesta_v0_1_1.pdf>) · [§§1–3, cuestiones abiertas, L70–121 de RESEARCH_ROADMAP.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/RESEARCH_ROADMAP.md:70>).
- **Herencia cuántica y escala.** El significado físico de herencia requiere decidir qué información se conserva, qué ancillas hay, qué parte del registro se descarta y si la dinámica sigue accediendo a ancestros. La propuesta QG1 ofrece pulsos específicos y un intercambio parcial como candidato de transferencia, con recursos y referencias acotados. [§6.1, qué verifica el canal, L267–303 de Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:267>) · [§6.2, intercambio parcial y límites, L305–350 de Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:305>) · [§§6–7, recursos y entregas, L373–418 de Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Propuesta_Generaciones_y_Transformacion_Cuantica_v0_1.md:373>) · [§5, transferencia, L157–173 de RESEARCH_ROADMAP.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/RESEARCH_ROADMAP.md:157>).
- **Conectividad, puertos y cierre contractual.** Fuera de los perfiles concretos permanece abierta la conectividad sin hija directa, la política de retención y revocación de puertos, la equivalencia certificada entre planes y el tratamiento de estados generales. Una certificación de salida debe depender de la tarea. La persistencia transaccional requiere otra garantía distinta del commit en memoria. [§10.3–10.5, resultado y responsabilidades, L571–599 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:571>) · [OPEN-04–10, L1159–1170 de Trinity_Comportamiento_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Comportamiento_v0_1.md:1159>) · [§10 y §10.1, durabilidad y retiro, L267–277 de Trinity_Sistema_Inteligente_Dependencias_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:267>) · [§15.2, decisiones abiertas, L409–413 de Trinity_Sistema_Inteligente_Dependencias_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md:409>).
- **CRC, medición y coste de coordinación.** CRC-P01–P06 dejan preguntas sobre dominio útil, correspondencias, agregación multinivel, qué estima la relevancia y cómo calibrar señales. El perfil discreto fija K y una criticidad operacional. La relación con incertidumbre, error a posteriori y beneficio marginal de una tarea concreta permanece por establecer. [§6A–B, CRC-P01–P06, L426–474 de Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:426>) · [§Campo y señales, L54–74 de Trinity_SID_CRC_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:54>) · [§5.2, contabilidad jerárquica, L219–231 de Trinity_Investigacion_Estructura_Optima_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Investigacion_Estructura_Optima_v0_1.md:219>).
- **CRC, adaptación, propagación y comparación.** CRC-P07–P15 abren estabilidad temporal, asignación, crecimiento, intercambio regional, muestreo, campo complejo, garantías y comparabilidad. El gate de dos checkpoints no certifica la estimación de mejora. El protocolo distingue pruebas sintéticas de admisión y resultado PDE. Sigue faltando evidencia de rentabilidad de un estimador para una carga general, incluidos costes de mantener y transferir estado. [§6C–E, CRC-P07–P15, L478–554 de Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_Campo_de_Relevancia_Computacional_Propuesta_y_Definiciones_Pendientes_v0.1.md:478>) · [§Adaptación y alcance, L119–141 de Trinity_SID_CRC_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_SID_CRC_v0_2.md:119>) · [§Adaptación, comparación sintética y PDE, L35–46 de crc_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/crc_v0_2.md:35>).
- **QCD, aprendizaje y memoria.** ND-12–14 y A1 dejan parámetros, rasgos, pérdida, calendarios, significados de memoria y crédito temporal. El ciclo entre episodios no equivale a un experimento online aprobado. El contrato de fase bajo control, registro de historia y limpieza de auxiliares son relevantes al extender a otros servicios y Tiers. [ND-12–ND-14, L228–281 de Trinity_QCD_Agenda_Necesidades_Definitorias.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Agenda_Necesidades_Definitorias.md:228>) · [§12, decisiones abiertas, L439–449 de Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:439>) · [§Memoria, vigencia y composición, L109–139 de sections-07-13.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:109>) · [§Extensiones fuera del alcance, L84–86 de README.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/qcd/README.md:84>).
- **QCD, escala y utilidad externa.** La agenda ND-01–19 reparte instancias y geometría (01–04), representación y lectura (05–09), composición y aporte (10–11), aprendizaje (12–14), reproducibilidad/coste/falsación (15–18) y límite continuo (19). La edición v0.3.0 mantiene las 19 fichas como PROPUESTA. T1, su métrica primaria, el control físico y la utilidad incremental de G/R/T/Q siguen abiertos incluso con oráculos finitos para A1. [Estados y alcance de la agenda, L22–30 de Trinity_QCD_Agenda_Necesidades_Definitorias.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/references/Trinity_QCD_v0.2/Trinity_QCD_Agenda_Necesidades_Definitorias.md:22>) · [Anexo B, dependencias, L37–58 de annexes.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/annexes.qmd:37>) · [§Organización, continuidad y cuestiones abiertas, L296–320 de sections-07-13.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:296>).
- **Equivalencia de refinamiento y masa.** RF advierte que repartir masa entre alias no conserva por sí solo el resultado coherente. v0.3.0 da una condición suficiente con isometría, la identidad U_f J_f=J_f U_c y transporte de lectura. Queda abierta la selección de refinamientos que satisfagan esas condiciones, la familia continua compatible y el beneficio frente a un catálogo fijo. La conservación de masa de CRC no cubre fases. [ND-19, masa y alias, L400–408 de Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md:400>) · [§Refinamiento, condición y contraejemplo, L145–151 de sections-07-13.qmd](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/qcd/v0.3.0/sections-07-13.qmd:145>) · [§3.3–3.4, política y conservación, L94–110 de Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md:94>).
- **P6 y unificación, atribución y protocolos.** El diseño P6 permite factorial reducido condicionado al piloto. El perfil ejecutable prioriza T-FULL frente a C-MOD y no estima interacciones. La plataforma posterior sí declara 16 celdas con otros ejes y alcance descriptivo. TU C1–C4 permite otro contraste con SID fijo. Sigue abierta la atribución general de efectos de H, la ley conjunta de orden CRC/QCD y la separación causal de geometría y recursividad de C5/C6. Las matrices no son intercambiables. [§6.2, interacciones opcionales, L162–172 de source_protocol_v0.1.0.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/source_protocol_v0.1.0.md:162>) · [§Mecanismos, límites de intervención, L19–23 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/p6/protocol.md:19>) · [§Comparaciones, factorial descriptivo, L23–36 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/platform/protocol.md:23>) · [§ScoringService, degeneración de orden, L57–61 de Trinity_Plataforma_Unificada_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_Plataforma_Unificada_v0_1.md:57>) · [§1.3, configuraciones, L68–80 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:68>) · [§Geometría y recursividad, L92–101 de Trinity_TU_Implementacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:92>).
- **TU, ruta, tiempo y recursos.** El factor latencia de enlace baja/alta carece de un contrato de entrega temporal en los pasajes cotejados. C_com está expresado como coste simulado, C_retraso es otra magnitud y P04-B suma pesos no negativos. Estos términos pueden coexistir. Falta decidir si el peso representa demora, coste o ambos, así como unidades, efecto sobre disponibilidad y contención de enlaces antes de inferir consecuencias temporales. [§6.2, pesos de ruta, L367–373 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:367>) · [§9.2, estado y objetivo, L528–550 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:528>) · [§9.4, latencia como factor, L592 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:592>) · [§Comportamiento por prueba, tiempo y acciones, L69–88 de Trinity_TU_Implementacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:69>).
- **TU, recuperación y evaluación independiente.** T_recup y ROB-04 requieren nivel de servicio/plazo y población recuperable fuera del piloto descrito en DOC-031. El protocolo pide entorno, validadores y oráculos independientes. El contrato general todavía necesita definir qué evidencia permite verificar retrospectivamente acciones, certificados, fuentes y rutas frente a sus snapshots y qué parte acredita un replay de campaña. Un replay semántico del worker y una interfaz de intercambio de traza son objetos diferentes. [§0, independencia, L23–29 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:23>) · [§2.1, ROB-04, L140 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:140>) · [§8, recuperación, L475–507 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:475>) · [§11.1, trazabilidad, L699–706 de protocol.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/experiments/tu/protocol.md:699>) · [§Ejecución, alcance del replay, L158–161 de Trinity_TU_Implementacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:158>).
- **TU, fuentes congeladas y cambios de alcance.** La identidad de condiciones entre piloto y principal, los hashes y el análisis por familias se documentan. P02 entero/float64, P03-A/B, nuevas cuotas lógicas, sensibilidades recalibradas y tamaños con puertas sucesivas generan cortes distintos. La conducción posterior del programa debe conservar qué condición y qué modelo quedan autorizados. Los informes de resultados no premian mezclar cortes ni definen por sí solos una política global de escalado. [§Ejecución y presupuestos, puertas, L163–172 de Trinity_TU_Implementacion_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Implementacion_v0_1.md:163>) · [§Modificaciones y conservación, L59–65 de Trinity_TU_Pilotos_20261113_v002.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Pilotos_20261113_v002.md:59>) · [§Condiciones y evidencia, L25–45 de Trinity_TU_Programa_Principales_v0_1.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/docs/Trinity_TU_Programa_Principales_v0_1.md:25>) · [Corte de resultados, L1–6 de README.md](<C:/Users/unesp/OneDrive/Desktop/Proyectos/Proyectos_Source/Trinity/publication/tu/results_20261114_v001/README.md:1>).

## G. Posibilidades para una ronda posterior de pruebas

| Casos o cuestiones | Comprobación posible | Decisión previa necesaria |
|---|---|---|
| DOC-001–DOC-003, DOC-005–DOC-007 | Identidades y coincidencias, cotas de centros/bolas, plano de latitud, margen y predicados de activación. | La errata y el perfil permiten comprobación finita. La intención visual XY/XZ y la adopción de un criterio general de nacimiento exigen evidencia de decisión. |
| DOC-004, DOC-009–DOC-011 | Comparación de construcciones geométricas, dimensiones de registros, estados reducidos, coherencia y canales bajo un calendario dado. | El objetivo geométrico general y el significado físico de herencia se eligen antes de interpretar una comparación como decisión de arquitectura. |
| DOC-008, DOC-012–DOC-017, DOC-034 | Trazas de rutas, revisiones, orden/multiplicidad de operandos, ciclos declarados, revocación y commit. | Para interoperabilidad general hacen falta reglas comunes sobre identidad entre snapshots, autorización y garantías de ciclo o reuso. Los perfiles concretos sí aportan contratos comprobables. |
| DOC-018–DOC-020, DOC-028 | Conservación de masa, afinidad con K igualada, respaldo ante cero/vigencia y orden servido. | Fijar unidades y semántica de señal para estimar utilidad. La comparación de rentabilidad exige estimador, horizonte y control equiparado. |
| DOC-021–DOC-027 | Unitariedad de desplazamiento o SELECT, máscara y base, pérdida de fase, esquema de resultados y equivalencia de controles. | La elección de backend principal y el criterio científico requieren adopción expresa. Las identidades matemáticas y condiciones finitas permiten pruebas separadas. |
| DOC-029–DOC-031, DOC-033 | Factibilidad local, coste del índice por fase, timestamps de actualización y eventos de recuperación declarados. | Para óptimo dinámico se requiere observación y certificado definidos. Para ROB-04 general se requiere servicio, plazo y población recuperable. |
| DOC-032 | Diferenciar por cálculo el máximo informado y el mejor comparador bajo observación pública, con agregación por episodio y por secuencia explícitas. | Resolver qué información admite CAL-03 antes de juzgar conformidad del nombre de la métrica. |
| Latencia de enlace T07, profundidad e intervención conjunta | Simulación o conformidad una vez que el significado de tránsito, niveles recorridos e intervención de cada componente sea observable. | Definir primero unidades de enlace, versión de la organización y factores que se puedan variar independientemente. Véase F. |

Esta tabla identifica clases de evidencia que podrían distinguir las formulaciones. La auditoría es documental. Los resultados matemáticos o experimentales mencionados pertenecen a las fuentes citadas.

### Balance por estado

| Estado de resolución documental | Casos |
|---|---:|
| Resuelta formalmente | **0** |
| Resuelta únicamente para un prototipo o perfil específico | **19** |
| Existe una propuesta posterior sin aprobación formal | **3** |
| Contradicción vigente sin resolución | **1** |
| No es una contradicción real; corresponde a una ampliación compatible | **11** |
| **Total de contrastes indexados** | **34** |

Las 23 diferencias sustantivas comprenden 19 delimitadas a perfiles, 3 con propuesta posterior y 1 cuya resolución sigue abierta. Los 11 casos compatibles documentan diferencias de ámbito que no constituyen contradicciones reales. Las decisiones abiertas de F se presentan aparte y quedan fuera del recuento.
