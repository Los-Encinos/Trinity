# Trinity P6 — protocolo ejecutable 0.2.1

Implementación del plan acordado para el protocolo propuesto 0.1.0, fechado
2026-11-11. Simulación clásica; no evalúa hardware ni ventaja cuántica.

La revisión 0.2.1 difiere las importaciones estadísticas al supervisor; los
workers aislados no cargan análisis que no ejecutan. Las corridas parciales
anteriores se conservan y no se mezclan con esta revisión. Sin cambios en
generadores, modelos, reglas de decisión ni estimandos.

## Mecanismos y controles

T-FULL usa inferencia coherente QCD de tres ramas, escaneo de esferas y H actual.
C-MOD usa el mejor selector clásico por validación, BVH AABB y mediación plana.
T-noQ, T-noG y T-noH sustituyen únicamente el componente correspondiente.
Todos comparten acciones, búsqueda por coste unitario, observaciones autorizadas,
predicados exactos, permisos, memoria, TTL=2 y reglas de invalidación.

El escaneo esférico es la representación implementada; no se presupone una
aceleración espacial. H y plano comparten decisiones, memoria y rutas: su
ablación es un control funcional degenerado, no una intervención causal distinta.
No se estiman interacciones factoriales. Las intersecciones de campos direccionales
no están implementadas. La proyección direccional usada como entrada no las sustituye.

El QCD predictor reutiliza `ModelSpec(family='xor', executor='coherent')` como
modelo general de dos entradas; el nombre histórico no convierte los escenarios
en tareas XOR. Las entradas son compatibilidad contextual binaria y alineación
de proveedor a destino. Sus matrices internas no representan operaciones físicas.
El control MLP recibe las mismas entradas. Ambos se entrenan con Brier, Adam .03,
500 actualizaciones, tres inicializaciones, selección únicamente por validación.
Se conserva también el selector convencional determinista. Su elección final
usa éxito válido de validación y después tiempo, nunca el piloto ni el test.

## Mundo y semántica

Acciones primitivas: localizar, autorizar, preparar, recoger, transportar,
depositar y esperar. Las alternativas de recogida pueden requerir preparación.
Una recogida incompatible con el contexto también exige preparación. El contexto
altera así las precondiciones operativas, además de las entradas del predictor.
El estado es finito y los efectos son explícitos. Se conserva cada primitiva
completada legalmente cuando una composición resulta interrumpida.

Antes de cada decisión se aplican eventos observables; después de la propuesta
se aplican eventos de frontera y se revalidan snapshot, proveedor, permiso,
caducidad exclusiva, versión, ruta, precondiciones y alcance. Un snapshot
obsoleto se rechaza completo. Un movimiento reconstruye un registro válido;
las regiones de responsabilidad permanecen contenedoras de sus miembros.

F0 estática; F1 cambio contextual; F2 movimiento/anfitrión; F3 revocación,
caducidad/versión; F4 fallo y alternativa preparada; F5 combina eventos.
Estructuras: compacta/anidada, dispersa y adversarial de alto solapamiento.
La jerarquía estructural tiene raíz, anfitrión y módulo: no prueba crecimiento
recursivo profundo. Entrenamiento, validación, piloto, confirmación, estrés y
diagnósticos usan direcciones de semilla y plantillas reservadas disjuntas.

El oráculo BFS temporal evalúa todos los estados finitos alcanzables con el
calendario exógeno completo. Ese calendario y las soluciones no entran en la
observación de los brazos. Las trayectorias certificadas se reproducen contra
el simulador; instancias inconclusas son `unknown`, nunca imposibles por timeout.

## Matriz y recursos

Piloto: 12 mundos independientes por F0-F5, cada uno con 16/64 módulos por
tres estructuras: 432 escenarios, 4320 trabajos aislados de brazo/modo.
Horizontes 64 y 256 respectivamente. Estrés: 256 módulos, horizonte 256,
dos mundos por familia y tres estructuras. Los diagnósticos imposibles y sin
localidad se verifican aparte y no alteran el estimando confirmatorio.

Modo igualado: 10000 expansiones totales por episodio. Modo observado: completar
hasta horizonte o 300 s. Un calentamiento y tres repeticiones con reinicio completo.
Las repeticiones y subestratos no constituyen mundos independientes.

Un proceso por brazo/trabajo, un trabajo medido simultáneo, un hilo numérico;
RSS del proceso y descendientes cada 25 ms, incluido el calentamiento.
Preparación, inferencia, consultas, contratos y mantenimiento cuentan como coste.
Arranque/importación se conservan en la medición del supervisor.

Presupuesto máximo 86400 s, 16 GiB. Reservas en segundos: conformidad 3600,
entrenamiento 7200, piloto 14400, confirmación 50400, estrés 3600 y auditoría 7200.
El tiempo no usado se transfiere hacia adelante; la reserva final se conserva.
El desarrollo queda separado. El perfil smoke solo verifica desarrollo.

## Puertas y estadística

Conformidad/regresión completas bloquean el avance. El piloto debe evitar
suelo/techo y permitir estimar discordancia. Confirmación: al menos 30 mundos
por familia; potencia >=80% bajo alternativa de diez puntos frente al margen
de cinco, estimada mediante simulación centrada de clústeres. La muestra se
elige antes del test entre 30,36,...,600, condicionada al presupuesto restante.
Las nuevas semillas y modelos se congelan antes de ejecutar la confirmación.
Si la puerta no pasa, se cierra como exploratorio, conservando el motivo.

Primario: T-FULL-C-MOD en éxito válido solucionable F1-F5, peso .2 por familia
y 1/6 por escala/estructura. Bootstrap de 10000 clústeres estratificados;
IC bilateral95 y límite inferior unilateral95 separados. Sensibilidad con
t de Welch sobre medias de mundo; en degeneración se informa cota conservadora
para diferencias acotadas y no se declara ventaja práctica.

Ventaja práctica exige límite inferior unilateral >.05 y sensibilidad >.05,
cero incidentes, cobertura completa y p95 de latencia/RSS pico <=1.25 veces
C-MOD en todas las familias F1-F5 por escala. Las tres ablaciones usan Holm.
Las tasas de violación incluyen cotas unilaterales por mundo independiente;
no se aplica 3/n a operaciones correlacionadas. No se declara equivalencia
estadística por ausencia de significación.

## Evidencia, fallos y cierre

Se congelan las fuentes reales (incluidas no rastreadas), commit, diff, lock,
configuraciones y protocolo antes de conformidad. Los hijos ejecutan ese snapshot.
El catálogo/oráculo se fija antes de los brazos. Cada intento ocupa una carpeta
nueva; reanudar conserva los fallos y no reintenta trabajos fallidos.

Timeouts, errores operativos y presupuestos agotados cuentan como fracasos;
trabajos no admitidos figuran en cobertura e impiden una afirmación completa.
Una discrepancia de efectos, no determinismo, corrupción o límite de memoria
bloquea la campaña. Los cambios metodológicos requieren nueva versión/corrida.

El cierre reconstruye tablas, figura con CSV fuente, informe, hashes y el mundo
piloto 0 preseleccionado de cada familia en todos sus subestratos/brazos/modos.
Los tiempos quedan fuera del hash lógico. El código no exige que Trinity gane.
