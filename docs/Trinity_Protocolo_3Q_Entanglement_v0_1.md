# Trinity: caracterización y verificación del entrelazamiento dependiente del orden

Identificador: **trinity-3q-entanglement-v0.1**. Etapas disponibles: `fixed` y
`symmetric`. Esta especificación describe una familia de estados puros, evolución
unitaria ideal y verificación numérica determinista. El barrido caracteriza la
intensidad del entrelazamiento; no incorpora muestreo de mediciones ni ruido.

## 1. Objetivo, procedencia y alcance

Verificar las predicciones analíticas de dos operaciones de pareja sobre |00+>,
comparar ambos órdenes y caracterizar nueve separaciones simétricas. AB produce
entrelazamiento genuinamente tripartito en el dominio principal; BA conserva la
separabilidad de 3 respecto a 12. El caso anterior con |000> conserva su identidad
y se utiliza como control.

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
interacción fundamental.

## 2. Familia geométrica y operadores

Con unidad común L, r=L y representación numérica r=1:

\[
\mathbf c_1=(-rx,0,0),\quad \mathbf c_2=(0,0,0),\quad \mathbf c_3=(ry,0,0),
\qquad 0<x<2,\quad0<y<2,\quad x+y>2.
\]

Las distancias son rx, ry y r(x+y). Se seleccionan exclusivamente 12 y 23,
admisibles por su intersección superficial circular. La pareja 13 está separada.
La intersección común triple es vacía porque las bolas exteriores son disjuntas.
Las fronteras no pertenecen al dominio del constructor del protocolo; las funciones
geométricas generales conservan sus propios contratos para límites y separación.

\[
g(t)=\frac{(4+t)(2-t)^2}{16},\qquad
V_{12}=\frac{4\pi r^3}{3}g(x),\quad V_{23}=\frac{4\pi r^3}{3}g(y),
\]
\[
\alpha=\lambda_Ag(x),\quad\beta=\lambda_Bg(y),\qquad
\lambda_A=\lambda_B=\frac\pi4.
\]

g y lambda son adimensionales, los ángulos se expresan en radianes y el volumen
en L³. El caso fijo x=y=1.5 tiene g=11/128, V=11*pi*r³/96 y alpha=beta=11*pi/512.
Una fortaleza nula conserva la pareja seleccionada y produce identidad.

Orden tensorial 1 tensor 2 tensor 3; base 000,001,010,011,100,101,110,111:

\[
|\psi_0\rangle=|00+\rangle,\quad
P_A=X\otimes X\otimes I,\quad P_B=I\otimes Z\otimes Z,
\quad U_A=e^{-i\alpha P_A},\quad U_B=e^{-i\beta P_B}.
\]

AB significa A seguido de B: U_B U_A. BA significa B seguido de A: U_A U_B.
La geometría no decide el calendario ni selecciona operaciones automáticamente.

## 3. Derivaciones y referencias independientes

Sean c=cos(alpha), s=sin(alpha) y |b_minus>=exp(-i beta Z)|+>,
|b_plus>=exp(+i beta Z)|+>. Su producto interno es cos(2 beta).
La identidad U_A=cos(alpha)I-i sin(alpha)P_A produce ramas 00 y 11.
U_B aplica rotaciones opuestas al tercer cúbit según el valor del segundo. Por tanto:

\[
|\psi_{AB}\rangle=c|00\rangle|b_-\rangle-is|11\rangle|b_+\rangle,
\qquad
|\psi_{BA}\rangle=(c|00\rangle-is|11\rangle)\otimes|b_-\rangle.
\]

Las densidades analíticas son los productos exteriores de estas expresiones.
Sus referencias se construyen desde parámetros declarados, nunca desde los ángulos
o estados devueltos por la evaluación. El tercer cúbit de BA experimenta una
rotación local aunque permanezca separado del resto.

### Reducciones

En ambos órdenes rho1=rho2=diag(c²,s²). En el tercero:

\[
\rho_3^{AB}=\frac{I+\cos(2\beta)X+\cos(2\alpha)\sin(2\beta)Y}{2},
\qquad \rho_3^{BA}=|b_-\rangle\langle b_-|.
\]

En la base 00,01,10,11, rho12 tiene diagonal (c²,0,0,s²),
elementos (00,11)=ics*k y (11,00)=-ics*k, con k=cos(2 beta) en AB y k=1 en BA;
todos los demás elementos son cero. Las reducciones 13 y 23 de AB son:

\[
c^2|0\rangle\langle0|\otimes|b_-\rangle\langle b_-|
+s^2|1\rangle\langle1|\otimes|b_+\rangle\langle b_+|.
\]

En BA ambas son diag(c²,s²) tensor |b_minus><b_minus|. Estas expresiones
demuestran separabilidad de las parejas 13 y 23, incluso cuando AB es tripartito.

### Entrelazamiento de particiones y resolución numérica

Para el estado global puro, Qi=4 det(rhoi), y Si es la entropía reducida en bits.
Un estado puro es genuinamente tripartito si ninguna partición i|jk es separable;
equivalentemente, sus tres reducciones individuales tienen rango dos.
Este criterio no se extiende automáticamente a estados mixtos.

\[
T=\sin^2(2\alpha)\sin^2(2\beta),\qquad
\ell=\frac{T}{2(1+\sqrt{1-T})},
\]
\[
Q_1=Q_2=\sin^2(2\alpha),\quad Q_3^{AB}=T,\quad Q_3^{BA}=0,
\qquad S_1=S_2=H_2(s^2),\quad S_3^{AB}=H_2(\ell),\quad S_3^{BA}=0.
\]

H2 usa base dos y 0 log(0)=0. Los autovalores de rho3_AB son ell y 1-ell;
la forma racionalizada evita restar números casi iguales. Las entropías de parejas
satisfacen S12=S3, S13=S2 y S23=S1, por pureza global.

AB es genuinamente tripartito si y solo si sin(2 alpha)sin(2 beta) no es cero.
En el dominio principal 0<alpha,beta<pi/4, esta condición se cumple en todos los puntos.
BA es biseparable 12|3. Si alpha=0, el estado es completamente separable.

La clasificación analítica se conserva separada del diagnóstico numérico:

- `gme_resolved`: los tres autovalores mínimos individuales superan 1e-12.
- `unresolved_near_biseparability`: no se resuelve esa condición; no afirma separabilidad.

El diagnóstico admite exclusivamente kets finitos de dimensión ocho y comprueba
normalización y pureza global con error estricto menor que 1e-12 antes de clasificar.
Un valor positivo por debajo del umbral no se convierte en un cero matemático.

### Entrelazamiento entre parejas y 3-tangle

\[
\mathcal N(\rho)=\frac{\|\rho^{T_2}\|_1-1}{2}.
\]

Se transpone el segundo factor de una densidad válida de dos cúbits y se suman
los módulos de sus autovalores negativos. No se elimina el ruido de redondeo de
esta métrica ni se repara la densidad. Las referencias son:

\[
\mathcal N_{12}^{AB}=\frac{|\sin(2\alpha)\cos(2\beta)|}{2},\quad
\mathcal N_{12}^{BA}=\frac{|\sin(2\alpha)|}{2},\quad
\mathcal N_{13}=\mathcal N_{23}=0.
\]

Para amplitudes a_ijk, formar M_i=(a_ijk)_jk y escribir
det(M0+z M1)=d0+d1*z+d2*z². Calcular tau=4|d1²-4*d0*d2| directamente desde las
amplitudes. Esto es una implementación de la 3-tangle de CKW por el discriminante
del determinante. Para esta familia, tau_AB=T y tau_BA=0.

Tau=0 no demuestra ausencia de entrelazamiento genuinamente tripartito: el estado
W es un control obligatorio con tau=0 y reducciones individuales de rango dos.
Los controles GHZ, Bell por un cúbit separado y producto calibran las otras clases.

### Observables y comparación

| Cantidad | AB | BA |
| --- | --- | --- |
| XXZ | sin(2 alpha) sin(2 beta) | 0 |
| YXI | -sin(2 alpha) cos(2 beta) | -sin(2 alpha) |
| XXI, YXZ | 0, 0 | 0, 0 |

Definir Delta_XXZ=<XXZ>AB-<XXZ>BA y:

\[
F=|\langle\psi_{AB}|\psi_{BA}\rangle|^2
=(c^2+s^2\cos(2\beta))^2,\qquad
\|\rho_{AB}-\rho_{BA}\|_F^2=2(1-F).
\]

En ambos órdenes p000=p001=c²/2, p110=p111=s²/2 y las restantes probabilidades
son nulas. XXZ distingue los órdenes en esta familia; no se considera por sí solo
un testigo universal de entrelazamiento tripartito.

| Referencia del caso fijo | Valor aproximado de presentación |
| --- | ---: |
| Delta_XXZ | 0.0181119671022801 |
| Fidelidad | 0.999917239670229 |
| S1=S2 | 0.041937688439264 bits |
| S3_AB | 0.001231603923444 bits |
| tau_AB | 0.000328043352314075 |

Los cálculos de referencia utilizan parámetros completos, no estos decimales.

## 4. Procedimiento, controles y etapas

Construir las unitarias con scipy.linalg.expm. Contrastar generadores, involuciones,
anticonmutación, exponenciales cerradas y [UA,UB]=-sin(alpha)sin(beta)[PA,PB].
Construir independientemente los operadores y estados en QuTiP, y comparar las seis
reducciones, sus espectros y negatividades. Comprobar todas las referencias anteriores.

La etapa `fixed` incluye el caso principal y estos controles, todos en ambos órdenes:

| Control | Predicción |
| --- | --- |
| Preparación 000 | Reproduce trinity-3q-v0.1; tercero separado en el estado 0 |
| lambda_A=0 | Estado completamente separable; órdenes iguales |
| lambda_B=0 | Posible entrelazamiento 12; tercero en el estado +; órdenes iguales |
| Ambas fortalezas nulas | Estado inicial; órdenes iguales |
| PA=ZZI, PB=IZZ | Conmutación; producto del estado 00 y b_minus, con fase exp(-i alpha) |
| Ángulos iguales sin geometría | Operador compuesto y estado idénticos al caso geométrico |
| Traslación por (2r,-r,3r) | Activación, fracciones, volúmenes y dinámica invariantes |
| Rotación pi/3 sobre z | Las mismas invariancias |
| Escala uniforme por dos | Ángulos y dinámica invariantes; volúmenes multiplicados por ocho |

El control de ángulos iguales se comprueba en cada evaluación. Las transformaciones
parten por separado de la geometría de referencia. `fixed` ejecuta 18 evaluaciones.
La preparación |000> utiliza sus propias referencias, incluidas fidelidad y observables;
no se aplican a ese control las fórmulas de |00+>.

Si `fixed` aprueba, `symmetric` ejecuta x=y=k/10, k=11,...,19. Son nueve puntos,
18 estados principales y transformaciones en cada punto. El punto 1.5 y sus
transformaciones reutilizan las evaluaciones fijas, sin recalcularlas. El protocolo
completo tiene 82 evaluaciones. Las curvas densas de las figuras son analíticas;
solo los nueve puntos se evalúan como configuraciones del barrido.

El punto asimétrico (0.8,1.6) se usa exclusivamente en pytest para contrastar las
fórmulas con ángulos distintos. No se ejecuta un barrido asimétrico. Para una entrega
posterior queda definido x=k/10, y=l/10, k,l=1,...,19, k+l>=21: 171 configuraciones.

## 5. Criterios de aceptación y comportamiento ante fallos

- Precisión float64/complex128; sin aleatoriedad.
- Álgebra, espectros, negatividades y tau: atol=rtol=1e-12.
- Entropías: atol=1e-10, rtol=0.
- Errores de unitariedad, normalización, hermiticidad, traza y pureza global:
  estrictamente menores que 1e-12. Los errores matriciales usan norma de Frobenius.
- Autovalores de las densidades completas y reducidas: >=-1e-12.
- Ningún estado se renormaliza ni se repara una densidad. Se conserva la convención
  de entropía: ajustar solo autovalores negativos dentro de tolerancia, sin modificar
  la densidad ni normalizar el espectro.

Las comprobaciones explícitas conservan valores, referencias, tolerancias y errores;
no dependen de instrucciones assert desactivables con optimización de Python.
Una excepción conserva la configuración y resultados ya obtenidos. Si falla `fixed`,
el barrido queda bloqueado. Si falla un punto del barrido, se intentan los restantes;
la corrida completa no se acepta. Las figuras se omiten en informes numéricos fallidos.
Los errores de generación de artefactos también impiden aceptar una corrida.

Las pruebas introducen deliberadamente errores de signo, calendario y geometría,
además de fallos en un punto y en la exportación. La suite anterior, los notebooks
desde kernel limpio, Ruff y la comprobación de formato deben seguir aprobando.

## 6. Interfaces, reproducción y artefactos

API pública, exportada desde `trinity`:

```python
from trinity import (
    three_qubit_entanglement_case,
    evaluate,
    diagnose_three_qubit_state,
    pair_negativity,
    three_tangle,
    run_entanglement_protocol,
)

case = three_qubit_entanglement_case(("A", "B"), x=1.5, y=1.5)
result = evaluate(case)
diagnostics = diagnose_three_qubit_state(result.final_state)
negativity = pair_negativity(diagnostics.pair_densities["q1q2"])
tau = three_tangle(result.final_state)
report = run_entanglement_protocol(stage="symmetric")
```

`ThreeQubitDiagnostics` conserva reducciones, espectros, entropías, Qi,
negatividades, tau, errores, umbral y estado de resolución numérica. Los diagnósticos
no dependen de la geometría. El constructor rechaza coordenadas normalizadas fuera
del dominio, parámetros no finitos y calendarios distintos de AB/BA.

Desde la raíz del repositorio:

```powershell
uv run --locked python -m trinity verify-3q-entanglement --stage symmetric --output results/trinity_3q_entanglement_v0_1_run01
```

Omitir `--stage` selecciona `fixed`. Cada salida exige un directorio nuevo.
Código de salida 0: aceptada; 1: fallo numérico, de procedencia o artefactos;
2: argumentos inválidos o error de E/S del registro. No se sobrescriben corridas.

- `report.json`: identificación, fórmulas, parámetros y configuraciones, resultados,
  referencias, diagnósticos, comparaciones, etapas y errores. Los complejos se
  serializan como partes real e imaginaria, sin redondear.
- `manifest.json`: fecha UTC, comando, versiones e intérprete, revisión y cambios
  Git, hashes SHA-256 de fuentes, pruebas, bloqueo, PDF, protocolo y artefactos.
- `sources.zip`: copia de los archivos identificados por esos hashes, para conservar
  también las fuentes nuevas sin commit. Se detectan cambios de contenido durante
  la corrida. La revisión y los diffs Git permanecen en el manifiesto.
- `summary.md`: resultados, clasificación analítica frente a resolución numérica,
  limitaciones y enlaces a evidencias. Una corrida fallida no presenta conclusiones
  numéricas de aceptación.
- `sweep.csv`: fila por punto y orden, incluidos fallos, con parámetros, unidades,
  métricas, errores y estado. En `fixed` contiene las dos filas del caso principal.
- `partitions`, `pairs`, `order_comparison`, en PNG y SVG: curvas analíticas y puntos
  calculados. La escala symlog de S3 y tau declara su región lineal; las negatividades
  13 y 23 se muestran a escala de tolerancia. 1-F utiliza escala logarítmica.

Los hashes identifican exactamente el contenido. Para reconstruir una corrida,
recuperar la revisión Git indicada y superponer las fuentes conservadas, reconstruir
el entorno con uv sync --locked y ejecutar el comando con otro directorio de salida.
No se promete igualdad bit a bit entre plataformas; rigen las tolerancias declaradas.
No se requieren nuevas dependencias, Qiskit, PyVista ni un nuevo notebook.

## 7. Interpretación y referencias

La concordancia demuestra que el software reproduce la parametrización y el
entrelazamiento previstos para esta familia ideal. Un circuito convencional con los
mismos ángulos produce la misma evolución; el control algebraico verifica esa
equivalencia. El protocolo no identifica un mecanismo físico geométrico ni demuestra
ventaja computacional. El [roadmap](RESEARCH_ROADMAP.md) conserva las extensiones.

- [Propuesta Trinity](../references/Trinity_Propuesta_v0_1_1.pdf), ecuaciones (5)-(7) y sección 7.2.
- [Protocolo anterior](Trinity_Protocolo_3Q_v0_1.md), control con |000>.
- W. Dür, G. Vidal y J. I. Cirac, [Three qubits can be entangled in two inequivalent ways](https://arxiv.org/abs/quant-ph/0005115), Phys. Rev. A 62, 062314 (2000).
- V. Coffman, J. Kundu y W. K. Wootters, [Distributed Entanglement](https://arxiv.org/abs/quant-ph/9907047), Phys. Rev. A 61, 052306 (2000).
