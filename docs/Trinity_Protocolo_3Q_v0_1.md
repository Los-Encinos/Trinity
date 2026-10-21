# Trinity: protocolo de verificación numérica 3Q, versión 0.1

Identificador de ejecución: `trinity-3q-v0.1`.
Fuente: [Trinity v0.1](../references/Trinity_Propuesta_v0_1_1.pdf), ecuaciones (5)-(7)
y sección 7.2. Este protocolo fija un caso de funcionamiento determinista, con
resultados contrastables antes de considerar comparaciones científicas.

## 1. Objetivo, procedencia y alcance

Verificar que dos operaciones de pareja, parametrizadas por solapamientos de
esferas y con generadores no conmutativos, producen estados diferentes al invertir
su orden. El registro tiene tres cúbits; para la preparación elegida, la dinámica
admite una descripción efectiva de dos cúbits. Se comprobará explícitamente la
separabilidad del tercero.

| Elemento | Procedencia |
| --- | --- |
| Superficies y bolas, volumen y fracción de solapamiento | Definiciones existentes, sección 3.1 y ecuaciones (5)-(6) |
| Asociación entre geometría y ángulo | Hipótesis propuesta, ecuación (7) |
| Generadores XX12 y ZZ23 | Definición existente, sección 7.2 |
| Centros, radio, selección, fortalezas, estado inicial y observables | Elecciones de este protocolo |
| Orden tensorial, precisión y tolerancias | Convenciones de implementación |
| Participación del tercer cúbit con otra preparación, triples, recursividad y utilidad comparativa | Problemas pendientes |

La configuración anterior `three_qubit_case`, con separación adyacente igual al
radio y extremos tangentes, conserva su identidad y pruebas. La configuración
nueva se construye mediante `three_qubit_protocol_case`.

## 2. Definición matemática

### Geometría y activación

Usar una unidad común de longitud L, con r=L y a=3r/2. Para el cálculo representar
L=1 y fijar centros c1=(-a,0,0), c2=(0,0,0), c3=(a,0,0).

Las distancias son d12=d23=3r/2 y d13=3r. Las parejas 12 y 23 tienen intersección
superficial circular y volumen compartido positivo; 13 está separada. Como las
bolas 1 y 3 son disjuntas, tampoco hay intersección común de las tres bolas ni de
las tres superficies. Esta conclusión no requiere implementar un detector triple.

La política del protocolo es:

$$
\chi(A;\mathcal G)=
\begin{cases}
1,& A\in\{\{1,2\},\{2,3\}\}\ \text{y}\ 0<d_A<2r,\\
0,&\text{en otro caso}.
\end{cases}
$$

La geometría determina admisibilidad y la selección determina activación. La
implementación materializa la selección mediante los términos A y B y verifica
su admisibilidad circular antes de evaluar. Las demás parejas y el conjunto triple
no generan operaciones. Los controles con acoplamiento cero conservan esa selección:
su operación es identidad, aunque la intersección siga habilitada.

### Acoplamiento

$$
V(d)=\frac{\pi(4r+d)(2r-d)^2}{12},\qquad
g(d)=\frac{V(d)}{4\pi r^3/3},
$$

La expresión de volumen se aplica en 0<=d<=2r. Para separación d>2r, el volumen
y la fracción son cero; en particular, V13=g13=0.

$$
\theta_A=\lambda_A g(d_{12}),\qquad
\theta_B=\lambda_B g(d_{23}),\qquad
\lambda_A=\lambda_B=\frac\pi4.
$$

Para la configuración base:

$$
g_{12}=g_{23}=\frac{11}{128},\qquad
V_{12}=V_{23}=\frac{11\pi r^3}{96},\qquad
\theta_A=\theta_B=\frac{11\pi}{512}.
$$

Aplicar la misma parametrización a ambas parejas es una elección explícita del
protocolo. Las fortalezas y fracciones son adimensionales y los ángulos se expresan
en radianes. Los volúmenes se expresan en L³.

### Registro, operadores y preparación

Orden tensorial: 1 tensor 2 tensor 3, de izquierda a derecha. Base computacional:
000,001,010,011,100,101,110,111. Identificadores en código: q1,q2,q3.

$$
P_A=X\otimes X\otimes I,\qquad P_B=I\otimes Z\otimes Z,
$$

$$
U_A=e^{-i\theta_AP_A},\qquad U_B=e^{-i\theta_BP_B},\qquad
|\psi_0\rangle=|000\rangle.
$$

Los calendarios son cronológicos: AB aplica A y después B; BA aplica B y después A.

$$
|\psi_{AB}\rangle=U_BU_A|\psi_0\rangle,\qquad
|\psi_{BA}\rangle=U_AU_B|\psi_0\rangle.
$$

## 3. Predicciones independientes

Con c=cos(theta_A) y s=sin(theta_A):

$$
|\psi_{AB}\rangle=ce^{-i\theta_B}|000\rangle-is e^{i\theta_B}|110\rangle,
$$

$$
|\psi_{BA}\rangle=e^{-i\theta_B}(c|000\rangle-is|110\rangle).
$$

El verificador calcula los ángulos de referencia desde 11*pi/512, independientemente
de la salida del acoplamiento geométrico. No utiliza números decimales redondeados
como entradas de las comprobaciones.

### Observable principal

$$
O_X=XXI,\qquad
\langle O_X\rangle_{AB}=\sin(2\theta_A)\sin(2\theta_B),\qquad
\langle O_X\rangle_{BA}=0,
$$

$$
\Delta_X=\langle O_X\rangle_{AB}-\langle O_X\rangle_{BA}
\simeq0.0181119671022801.
$$

### Cantidades adicionales

| Cantidad | Referencia analítica |
| --- | --- |
| YXZ en AB | -sin(2 theta_A) cos(2 theta_B), aproximadamente -0.133356378737449 |
| YXZ en BA | -sin(2 theta_A), aproximadamente -0.134580708507126 |
| Fidelidad F, módulo al cuadrado del producto interno de los estados | 1 - sin²(2 theta_A) sin²(theta_B), aproximadamente 0.999917614416075 |
| Probabilidades, ambos órdenes | p000=c², p110=s², restantes cero |
| Entropías individuales, ambos órdenes | S1=S2=H2(s²), S3=0 |
| Tercer cúbit | rho3=diag(1,0) |

La entropía binaria H2 usa logaritmos en base dos y 0 log(0)=0. Comprobar también:

$$
\rho_{\mathrm{salida}}=\rho_{12}\otimes|0\rangle\langle0|_3,\qquad
\|\rho_{AB}-\rho_{BA}\|_F^2=2(1-F).
$$

La diferencia de densidades identifica un cambio que excede una fase global. Las
probabilidades y entropías son controles que deben coincidir entre órdenes.
Sobre este estado inicial, Z2Z3 actúa como Z2: no se atribuirá entrelazamiento con
el tercer cúbit al efecto de orden observado.

## 4. Procedimiento y aceptación

1. Verificar distancias, relaciones superficiales, volúmenes, fracciones y selección.
2. Construir generadores mediante productos tensoriales y unitarias con SciPy expm.
3. Contrastar involuciones, anticonmutación y exponenciales:

$$
P_A^2=P_B^2=I,\qquad P_AP_B=-P_BP_A,
$$

$$
U_j=\cos\theta_j I-i\sin\theta_jP_j,\qquad
[U_A,U_B]=-\sin\theta_A\sin\theta_B[P_A,P_B].
$$

4. Evaluar AB y BA, calcular estados, densidades, reducciones, observables y fidelidad.
5. Contrastar con las predicciones analíticas y una construcción independiente en
   QuTiP para estados y trazas parciales individuales y de la pareja 12.
6. Ejecutar los controles especificados, cada uno en ambos órdenes:

| Control | Cambio respecto a la base | Condición |
| --- | --- | --- |
| zero_A | lambda_A=0 | Ambos órdenes coinciden; usar theta_A=0 en las referencias |
| zero_B | lambda_B=0 | Ambos órdenes coinciden; usar theta_B=0 en las referencias |
| commuting | P_A=ZZI y P_B=IZZ | Conmutadores cero, operadores compuestos iguales, estado exp[-i(theta_A+theta_B)] 000 |
| translation | Sumar (2r,-r,3r) a todos los centros | Conservar activación, fracciones, ángulos, volúmenes y dinámica |
| rotation | Rotar pi/3 alrededor de z | Conservar activación, fracciones, ángulos, volúmenes y dinámica |
| scale | Multiplicar centros y radios por dos | Conservar activación, fracciones, ángulos y dinámica; multiplicar volumen por ocho |

Son 14 ejecuciones: dos de base y doce de control. Las tres transformaciones
geométricas parten por separado de la configuración base.

Usar float64/complex128, sin aleatoriedad ni muestreo de mediciones. Criterios:

- Comparaciones algebraicas elemento a elemento: atol=rtol=1e-12.
- Entropías: error absoluto <=1e-10 y tolerancia relativa cero.
- Norma de Frobenius del error de unitariedad y hermiticidad, error absoluto de
  norma del ket y de traza: estrictamente menores que 1e-12.
- Autovalor mínimo de densidades completas y reducidas: >=-1e-12.
- Cada cantidad debe concordar con su referencia; una diferencia entre órdenes
  por sí sola no acredita corrección.
- No renormalizar estados ni reparar densidades para satisfacer criterios.
  Se conserva la convención existente de entropía: ajustar exclusivamente pequeños
  autovalores negativos dentro de tolerancia sin modificar la densidad ni renormalizar.

Una comparación fallida se registra con su nombre, valores y error; una excepción
marca ejecución incompleta y conserva lo calculado antes del fallo. Los criterios
de aceptación son comprobaciones explícitas, no instrucciones assert que se puedan
desactivar mediante optimización de Python.

## 5. Ejecución y registro

Desde la raíz del repositorio:

```powershell
uv run --locked python -m trinity verify-3q --output results/trinity_3q_v0_1_run01
```

El directorio de salida debe ser nuevo; repetir el comando sobre un directorio
existente devuelve error sin sobrescribir datos. Para otra corrida, cambiar su nombre.
La ejecución devuelve 0 al pasar los criterios y disponer de procedencia completa,
1 si falla la verificación o el registro de procedencia y 2 ante errores de uso/E/S.

Archivos de salida:

- `report.json`: identificación, fórmulas, precisión, tolerancias, parámetros completos
  de cada caso, geometría, calendarios, operadores, estados, densidades, reducciones,
  probabilidades, entropías, referencias, controles, resultados y errores individuales.
- `manifest.json`: fechas con zona UTC, comando reproducible y argumentos, directorio,
  informe doctor, versiones, revisión Git, estado de archivos pendientes, diferencias
  del árbol/índice y hashes de fuentes, pruebas, protocolo, PDF y bloqueo. Incluye
  el hash del informe. Un hash identifica un archivo, pero no sustituye conservar
  su contenido: registrar los cambios en Git para una reproducción durable.
- `summary.md`: resultado global, cifras principales y enlaces a los registros.

Los complejos se guardan como listas separadas de parte real e imaginaria, sin
redondeo de presentación. Un valor no finito se etiqueta como texto en un informe
fallido; nunca cuenta como comparación aprobada. `report.passed` describe la
verificación numérica y `manifest.accepted` exige además procedencia completa.

API Python:

```python
from trinity import evaluate, run_protocol_3q, three_qubit_protocol_case

result = evaluate(three_qubit_protocol_case(("A", "B")))
report = run_protocol_3q()  # Las 14 ejecuciones y sus comprobaciones, sin escribir archivos.
print(result.observables, report["passed"])
```

## 6. Interpretación

Si se satisfacen los criterios, el software reproduce la parametrización geométrica
y la dependencia del orden previstas para este caso. Esta conclusión se limita a
las elecciones documentadas y a la precisión verificada.

Otra preparación para estudiar participación del tercer cúbit, interacciones
triples, recursividad y utilidad comparativa requieren protocolos posteriores con
predicciones propias. Véase [RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md).
