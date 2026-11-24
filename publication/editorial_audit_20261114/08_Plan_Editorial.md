# Plan editorial y verificaciones previas

Este plan prepara la redacción; no inicia manuscritos ni autoriza campañas nuevas. Los dictámenes están en [00](00_Resumen_Ejecutivo.md) y los límites de cada afirmación en [01](01_Matriz_Maestra_Contribuciones.md).

## Orden y puertas de decisión

1. **Estabilizar procedencia y vocabulario común.** Congelar una lista de fuentes por campaña y acordar nombres de perfiles, sin modificar originales. Resolver la decisión de independencia de I con literatura y evidencia existente.
2. **Preparar Paper III.** Formalización A1 e interferencia, paridad y aprendizaje con resultados de ambos signos. Cerrar antes las reservas sobre baseline y novedad.
3. **Preparar Paper II.** Contratos de estado/autoridad y balance entre trabajo y coste, incluyendo controles incrementales y resultados negativos de planificación.
4. **Preparar Paper I solo si supera su puerta.** Debe responder una pregunta propia sobre organización geométrica, con contraste explícito frente a métodos conocidos y sin apropiarse del análisis conjunto IV. Si no, fusionar lo pertinente con IV y conservar el estudio numérico como informe técnico/suplemento.
5. **Preparar Paper IV.** Referenciar mecanismos ya delimitados; desarrollar interacción, degeneración, actividad y costes conjuntos. No repetir como nuevos los resultados de componentes.

Es orden de dependencia científica, no calendario de aceptación ni promesa de revista. El trabajo de selección de destino editorial se hace cuando título, contribución y alcance estén fijados.

## Acciones priorizadas

| Prioridad / ID | Tipo | Trabajo concreto con material existente | Criterio verificable de cierre | Paper |
|---|---|---|---|---|
| P0-PROV | Reproducibilidad | Separar HEAD, cambios locales, snapshots de campaña y revisión de análisis; documentar aceptación bruta/derivada | Cada cifra principal identifica campaña, hash fuente, condición, unidad, métrica y control | Todos |
| P0-NOMB | Editorial | Glosario de mundo, Tier, generación, esfera/bola/módulo; distinguir C2-QCD de C2-TU, P6 histórico de TU-P06 | No existen nombres ambiguos en tablas y referencias cruzadas | Todos |
| P0-GEO | Científico: análisis de novedad | Contrastar regla geométrica/organización con antecedentes próximos; revisar qué queda tras compilar información y emparejar trabajo | Pregunta y resultado exclusivos para I, o decisión escrita de fusión | I/IV |
| P0-QBASE | Científico: análisis existente | Examinar curvas guardadas de entrenamiento/validación, costes y parametrización QCD/lineal/MLP | La conclusión distingue ajuste finito, capacidad y representación; no invoca ventaja expresiva sin control suficiente | III |
| P0-INT | Científico: análisis existente | Contar empates, reordenamientos y decisiones en trazas C1–C4, sin reejecutar políticas | Se explica qué hace CRC cuando QCD vuelve a ordenar; la interacción se atribuye a la regla realmente ejecutada | IV |
| P0-CTR | Científico: atribución | Extraer contrastes existentes contra controles fuertes: SID/dirty, SID+CRC/incremental, H/flat | La mejora frente a full/restart no se presenta como exclusiva si el control equivalente la reproduce | II/III |
| P1-STAT | Metodológico | Revisión independiente de unidades, anidamiento, orientación de ratios/contrastes, familias Holm y criterios de parada | No pseudorreplicación; IC/p con supuestos y carácter exploratorio; ausencias no imputadas | Todos |
| P1-MATH | Científico: formalización | Revisar pruebas disponibles con supuestos explícitos y separar propiedades conocidas de novedad | Contención, conservación, SELECT, A1 y refinamiento condicional tienen alcance exacto; lo no demostrado se etiqueta | I–III |
| P1-COST | Científico: análisis existente | Homologar fases temporales, CPU/RSS y definición de trabajo; mantener sesiones/versiones separadas | Ninguna razón compara solver con end-to-end o ticks con segundos; costes compartidos no se suman doble | I/II/IV |
| P1-ABLA | Científico: análisis existente | Matriz de factores y capacidades realmente ejecutados, degeneraciones y cuatro celdas compatibles | C5/C6 no se usan como efecto geométrico puro; B2 no se interpreta como óptimo global | IV |
| P1-LIT | Bibliográfico | Ampliar búsquedas de 07 y citas hacia delante, especialmente geometría específica, A1 y contratos incrementales | Cada pretensión de novedad tiene antecedente comparable y diferencia defendible | Todos |
| P2-ART | Reproducibilidad/editorial | Preparar inventario mínimo portable, entorno bloqueado, datos necesarios y localización de archivos grandes | Revisor puede reconstruir tablas sin depender de rutas privadas; licencia y permisos de difusión resueltos antes de publicar | Todos |
| P2-TAB | Editorial | Elegir tablas/figuras centrales y asignar propietario según 06 | Cada resultado principal aparece una vez como aportación; reutilizaciones declaradas | Todos |
| P2-REV | Revisión técnica | Revisión matemática, sistemas, estadística y bibliográfica por lectores distintos | Lista de objeciones resuelta o declarada como limitación, sin retirar negativos | Todos |

Las verificaciones ligeras ya realizadas —617 medias TU, 59 registros crudos, 11 medias QCD y diferencia de diferencias T07— no necesitan repetirse durante cada edición si no cambian sus insumos. Los hashes de [09](09_Indice_De_Evidencias.md) permiten detectar ese caso.

## Qué requeriría evidencia nueva y cuándo

| Afirmación futura | Por qué los datos actuales no bastan | Paso previo obligatorio con evidencia existente | Si persiste el vacío |
|---|---|---|---|
| Ventaja general de organización geométrica | Controles equivalentes reproducen cálculo; pocas familias/consultas | Determinar un mecanismo que cambie trabajo, actualización o memoria y no esté ya en el control | Diseñar después una campaña específica y preregistrada; no aumentar escalas sin hipótesis discriminante |
| Consistencia formal SID/composición TU | Tests cubren casos, no toda ejecución | Enunciar máquina de estados, supuestos y obligaciones de interfaces | Desarrollar demostración/model checking apropiado; no presentar tests como prueba |
| Recuperación durable o distribuida | Solo simulación/local en memoria | Precisar qué fallo/persistencia exige la afirmación | Implementación y evaluación física propias, fuera del manuscrito actual |
| Superioridad expresiva QCD | El entrenamiento desigual impide atribuir las diferencias a expresividad; la paridad scalar impide atribuirlas al ejecutor coherente | Revisar trazas, calibración, función representable y coste, separando modelo y ejecutor | Nueva revisión de comparación con presupuestos explícitos y test independiente; conservar controles originales |
| Quantum speedup | No hardware ni análisis comparable de preparación/lectura/síntesis | Identificar una tarea y una hipótesis de recursos verdaderamente cuántica | Estudio teórico/experimental nuevo; no necesario para el Paper III acotado |
| Generalización de interacción T07 | Una condición, utilidad parcial y política secuencial | Analizar empates y variación entre instancias existentes | Nuevas familias/horizontes con reglas congeladas; no reemplazar el resultado negativo |

No se recomienda una optimización de código como sustituto de una explicación científica. Si en el futuro se modifica una implementación para resolver una debilidad identificada, la nueva versión necesita identidad experimental propia y no debe reinterpretar las observaciones anteriores.

## Estructura de revisión antes del envío

| Revisión | Evidencia que recibe | Pregunta de aceptación interna |
|---|---|---|
| Matemática | Definiciones, derivaciones y contraejemplos; sin depender de tests | ¿La conclusión sigue de los supuestos y está correctamente distinguida de una técnica conocida? |
| Sistemas | Contratos, código congelado, snapshots y trazas seleccionadas | ¿Qué autoridad hace cada efecto y qué garantiza realmente la publicación/reutilización? |
| Experimental | Datos por unidad, controles, protocolos, exclusiones y fallos | ¿La comparación responde la pregunta y mantiene coste/información equivalentes? |
| Estadística | Anidamiento, IC, multiplicidad, censura y parada | ¿Se puede sostener exactamente la inferencia escrita sin cambiar n, población o regla de selección? |
| Editorial | Matriz de contribuciones y solapamientos | ¿Cada artículo aporta una respuesta distinta y declara datos/material compartidos? |
| Artefactos | Código/entorno/datos/licencias y procedimiento de reconstrucción | ¿El lector puede verificar las tablas relevantes y distinguir respaldo local de externo? |

## Preparación de publicación y material suplementario

Antes de compartir públicamente: definir licencia del código y permisos documentales, actualmente pendientes según README; preparar un identificador estable de versión y depósito de los bundles necesarios. No se creó depósito, commit, PR, respaldo externo ni envío editorial en esta auditoría. No es una solicitud de permiso para la tarea actual: son pasos futuros de difusión.

Los suplementos deben conservar configs, semillas, hashes, reglas de ausencia, controles sin soporte, ejecuciones rechazadas, resultados negativos y scripts de análisis. Publicar tablas por unidad y código de agregación tiene prioridad sobre duplicar archivos voluminosos que no ayudan a reconstruir las afirmaciones centrales. La selección de un subconjunto para difusión debe declararse; no puede ocultar campañas desfavorables.

## Criterio de paso a redacción

II, III y IV pueden pasar a una redacción delimitada cuando sus acciones P0 cierren o se traduzcan en restricciones explícitas de las afirmaciones. I requiere además una decisión positiva de independencia. Si una reserva no se resuelve, reducir la afirmación o fusionar material; no llenar el vacío con lenguaje de superioridad. Los informes originales y preregistros permanecen intactos en todos los casos.
