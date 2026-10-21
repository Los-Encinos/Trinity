# Formalización matemática: doble conjunto de flores de la vida en 3D

Fecha: 17 de octubre de 2026. Versión: 1.0.

Especificación de la estructura implementada en `flor-vida-simetrica.html`. Todas las longitudes se expresan en unidades de escena. Las ecuaciones permiten recrear la geometría en cualquier motor 3D, independientemente de Three.js.

## 1. Definición general

La estructura contiene dos conjuntos de cuatro discos circulares: un conjunto gira alrededor del eje vertical y el otro alrededor de un eje horizontal. Dentro de cada conjunto, los planos consecutivos están separados 45°. Cada disco contiene la misma flor de la vida plana, con idéntico tamaño y distribución de colores.

Se usa un sistema cartesiano ortonormal de mano derecha:

- Eje X: horizontal.
- Eje Y: vertical.
- Eje Z: profundidad; la cámara inicial se sitúa hacia Z positivo.
- Centro común: O = (0, 0, 0).

Parámetros fundamentales:

\[
r=1.1,\qquad A=3r=3.3,\qquad
\theta_k=\frac{k\pi}{4},\quad k\in\{0,1,2,3\}.
\]

Aquí r es el radio de los círculos pequeños y A el radio exterior de cada flor. El disco base, en coordenadas locales, es

\[
D=\{(u,v,0)\in\mathbb R^3:u^2+v^2\le A^2\}.
\]

El disco sirve como dominio geométrico: la representación dibuja sus curvas y pétalos, sin rellenar todo el disco con una superficie opaca.

## 2. Rotaciones y posición de los discos

Los vectores son columnas y las rotaciones son activas:

\[
R_x(\theta)=
\begin{pmatrix}
1&0&0\\
0&\cos\theta&-\sin\theta\\
0&\sin\theta&\cos\theta
\end{pmatrix},\qquad
R_y(\theta)=
\begin{pmatrix}
\cos\theta&0&\sin\theta\\
0&1&0\\
-\sin\theta&0&\cos\theta
\end{pmatrix}.
\]

### 2.1. Conjunto vertical

Se rota el disco base alrededor de Y:

\[
V_k(u,v)=R_y(\theta_k)(u,v,0)^T
=(u\cos\theta_k,\ v,\ -u\sin\theta_k).
\]

Su plano y su normal unitaria son

\[
\Pi^V_k:\ \sin\theta_k\,x+\cos\theta_k\,z=0,
\qquad n^V_k=(\sin\theta_k,0,\cos\theta_k).
\]

Los cuatro discos contienen el diámetro vertical {(0,t,0): |t| ≤ A}.

### 2.2. Conjunto horizontal

Se rota el disco base alrededor de X:

\[
H_k(u,v)=R_x(\theta_k)(u,v,0)^T
=(u,\ v\cos\theta_k,\ v\sin\theta_k).
\]

Su plano y su normal unitaria son

\[
\Pi^H_k:\ -\sin\theta_k\,y+\cos\theta_k\,z=0,
\qquad n^H_k=(0,-\sin\theta_k,\cos\theta_k).
\]

Los cuatro discos contienen el diámetro horizontal {(t,0,0): |t| ≤ A}.

### 2.3. Planos explícitos y coincidencia

| k | Ángulo | Plano vertical | Plano horizontal |
|---|---|---|---|
| 0 | 0° | z = 0 | z = 0 |
| 1 | 45° | x + z = 0 | z − y = 0 |
| 2 | 90° | x = 0 | y = 0 |
| 3 | 135° | x − z = 0 | y + z = 0 |

Las dos copias de k = 0 coinciden exactamente, incluido su patrón interior. Por tanto, existen ocho pertenencias a conjuntos, pero **siete discos geométricamente distintos**. La implementación dibuja la flor compartida una sola vez para evitar duplicación de brillo y superficies coincidentes.

Todos los planos contienen O y su intersección conjunta es {O}. Dentro de cada conjunto comparten además el diámetro de su eje respectivo.

## 3. Relación con el dibujo de ocho divisiones

Una sección del conjunto vertical por y = 0 produce cuatro diámetros en el plano XZ. Una sección del conjunto horizontal por x = 0 produce cuatro diámetros en el plano YZ. En cada sección aparecen ocho rayos separados π/4, que reproducen el dibujo de referencia.

La simetría de estas ocho divisiones se refiere a cada sección transversal. La unión de ambos conjuntos no se define como una partición de la esfera en sectores de igual área o igual volumen.

La esfera de referencia es

\[
S_A=\{(x,y,z):x^2+y^2+z^2=A^2\}.
\]

El contorno de cada disco es un círculo máximo de S_A. Las flores permanecen planas: sus puntos interiores están dentro de la esfera y sus bordes exteriores están sobre ella. En el HTML no se dibuja una envoltura esférica adicional.

## 4. Flor de la vida en coordenadas locales

### 4.1. Retícula de centros

Se utiliza la retícula triangular de paso r, limitada por coordenadas hexagonales:

\[
I_3=\{(q,s)\in\mathbb Z^2:
\max(|q|,|s|,|q+s|)\le3\}.
\]

Cada par define un centro local

\[
c_{q,s}=\left(r\left(q+\frac{s}{2}\right),
\frac{\sqrt3}{2}rs\right).
\]

Hay 1 + 6 + 12 + 18 = 37 centros. Los vecinos más próximos están separados exactamente r. La misma orientación local de la retícula se conserva al rotar cada disco.

### 4.2. Círculos y recorte exterior

Para cada centro c = (a,b), se dibuja la circunferencia

\[
\gamma_c(t)=(a+r\cos t,\ b+r\sin t,\ 0),\quad 0\le t<2\pi,
\]

reteniendo únicamente los puntos que cumplen

\[
(a+r\cos t)^2+(b+r\sin t)^2\le A^2.
\]

Se añade el contorno exterior

\[
\Gamma(t)=(A\cos t,A\sin t,0).
\]

Para construir los arcos recortados de forma directa, sea d = √(a²+b²). Si d + r ≤ A, la circunferencia se conserva completa. En los demás centros de esta retícula, se define

\[
\psi=\operatorname{atan2}(-b,-a),\qquad
\beta=\arccos\left(\frac{d^2+r^2-A^2}{2dr}\right),
\]

y se conserva t ∈ [ψ − β, ψ + β]. Para el cálculo numérico, limitar el argumento de arccos al intervalo [−1,1]. El caso d = 0 siempre pertenece a la rama del círculo completo.

### 4.3. Pétalos coloreados

El relleno usa los 19 centros interiores:

\[
C_{\mathrm{int}}=\{c_{q,s}:(q,s)\in I_3,\ \|c_{q,s}\|\le2r\}.
\]

Para cada par no ordenado de centros a,b de este conjunto que cumple ||b − a|| = r, el pétalo es la lente

\[
L_{a,b}=\{p\in\mathbb R^2:\|p-a\|\le r
\ \text{y}\ \|p-b\|\le r\}.
\]

Todos estos pétalos quedan dentro del círculo exterior. El patrón exterior restante se representa mediante sus arcos, sin añadir rellenos.

Con φ = atan2(bᵧ − aᵧ, bₓ − aₓ), el borde de la lente se recorre mediante estos dos arcos, en este orden:

\[
\ell_1(t)=a+r(\cos t,\sin t),
\quad t\in[\varphi-\pi/3,\varphi+\pi/3],
\]

\[
\ell_2(t)=b+r(\cos t,\sin t),
\quad t\in[\varphi+2\pi/3,\varphi+4\pi/3].
\]

Cada arco comienza donde termina el anterior; juntos forman una curva cerrada. El HTML usa 24 intervalos por arco y triangula el polígono resultante.

## 5. Ensamblaje matemático completo

Sea F la flor local formada por Γ, las 37 curvas recortadas y los pétalos L. La estructura decorada es

\[
\mathcal F=
\bigcup_{k=0}^{3} R_y(k\pi/4)F
\ \cup\
\bigcup_{k=0}^{3} R_x(k\pi/4)F.
\]

Cada transformación se aplica a todos los puntos de la flor, incluidos sus círculos, bordes y pétalos. No se desplazan los centros de las flores ni se rotan sus círculos individualmente.

El giro interactivo del HTML añade una rotación global alrededor de X:

\[
\mathcal F_{\alpha}=R_x(\alpha)\mathcal F,
\qquad 0\le\alpha\le\pi/2.
\]

El valor inicial es α = 0. La rotación global se aplica después de las rotaciones locales de cada flor.

## 6. Colores y apariencia

### 6.1. Color radial de cada pétalo

El color de un pétalo es constante sobre su superficie y depende de la distancia de su punto medio al centro local:

\[
\rho=\left\|\frac{a+b}{2}\right\|,\quad
t=\min(0.9999,\max(0,\rho/(2.3r))),\quad
w=6t,\quad i=\lfloor w\rfloor,\quad f=w-i.
\]

Con los colores K₀,…,K₆ de la tabla, se usa la interpolación RGB

\[
K(\rho)=(1-f)K_i+fK_{i+1}.
\]

| Índice | Color hexadecimal |
|---|---|
| 0 | #e33d2b |
| 1 | #ff8b2b |
| 2 | #f2ca3e |
| 3 | #56b68d |
| 4 | #38a9d1 |
| 5 | #5362d3 |
| 6 | #383a9a |

Para reproducir el HTML, interpolar los canales RGB numéricos como `THREE.Color.lerp` en Three.js 0.128.0, sin introducir una conversión de espacio de color adicional.

### 6.2. Parámetros visuales de referencia

| Elemento | Parámetro |
|---|---|
| Fondo | #070b13 |
| Círculos interiores | #f0f5ff, opacidad 0.94 |
| Emisión de círculos | #222d3a |
| Rugosidad / metalicidad de círculos | 0.32 / 0.10 |
| Contorno exterior | #ffffff, opacidad 1 |
| Emisión del contorno | #2c3640 |
| Rugosidad / metalicidad del contorno | 0.27 / 0.12 |
| Pétalos | Opacidad 0.085, visibles por ambas caras |
| Profundidad de los pétalos | Prueba de profundidad activa; escritura de profundidad desactivada |
| Radio del tubo de círculos completos | 0.010 |
| Radio del tubo de arcos recortados | 0.012 |
| Radio del tubo exterior | 0.020 |
| Marcador central | Esfera de radio 0.045, color #f0f5ff |

Los radios de los tubos expresan el semigrosor del trazo en unidades 3D. La geometría ideal corresponde a sus líneas centrales; el espesor visible sobresale ligeramente de esa geometría.

La iluminación de referencia usa una luz ambiental blanca de intensidad 0.95 y dos direccionales: #dceaff, intensidad 1.2, posición (5,8,9); y #9ec5ff, intensidad 0.7, posición (−6,−4,−6). Los pétalos usan material sin iluminación y mezcla alfa normal.

## 7. Muestreo y cámara para reproducir el HTML

Los círculos completos usan un toro con 192 segmentos longitudinales y 5 segmentos alrededor del tubo. El borde exterior usa 256 y 6, respectivamente. Los arcos recortados se muestrean en 129 puntos y se interpolan con una curva Catmull–Rom, con un tubo de 128 segmentos longitudinales y 5 transversales. El marcador central usa 20 y 12 segmentos.

La cámara inicial es perspectiva, con campo de visión vertical de 43°, plano cercano 0.1 y lejano 100. Para un lienzo de ancho W y alto H, se define

\[
a=W/H,\qquad
d=\frac{1.24A}{\tan(43\pi/360)\min(1,a)},
\]

\[
P_{\mathrm{cam}}=
d\frac{(0.28,0.19,1)}{\sqrt{0.28^2+0.19^2+1}}.
\]

La cámara mira a O, con dirección vertical de referencia (0,1,0). El zoom orbital está limitado a distancias entre 4 y 45. Cambiar la cámara modifica la proyección, sin modificar la estructura.

## 8. Algoritmo de recreación

```text
r ← 1.1
A ← 3r
F ← flor local en XY:
    generar los 37 centros hexagonales
    dibujar círculos de radio r recortados al disco de radio A
    añadir el círculo exterior de radio A
    rellenar lentes entre vecinos de los 19 centros interiores
    asignar color radial y opacidad a cada lente

florCompartida ← instancia de F sin rotación
vertical ← [florCompartida]
horizontal ← [florCompartida]

para k = 1, 2, 3:
    añadir instancia Ry(kπ/4)F a vertical
    añadir instancia Rx(kπ/4)F a horizontal

dibujar la unión de instancias, sin duplicar florCompartida
añadir marcador central
aplicar Rx(α) al conjunto completo
configurar cámara, luces y fondo
```

Si se oculta un conjunto, suprimir únicamente sus tres flores exclusivas. La flor compartida permanece visible mientras al menos uno de los dos conjuntos esté activo. El control de color oculta los pétalos, conservando los trazos.

## 9. Condiciones de verificación

Una recreación cumple esta especificación cuando:

1. Ambos conjuntos tienen cuatro planos con ángulos 0°, 45°, 90° y 135° alrededor de su eje correspondiente.
2. Hay siete planos distintos y todos pasan por O.
3. Cada conjunto comparte el diámetro de su eje; ambos ejes son perpendiculares y se cruzan en O.
4. Cada flor tiene 37 centros y radio exterior A = 3r.
5. Los círculos pequeños son coplanares dentro de cada flor y todos tienen radio r.
6. Las líneas centrales de los contornos exteriores cumplen x² + y² + z² = A².
7. Los centros de las siete flores permanecen en O después de cualquier giro global.
8. La flor coincidente se representa una sola vez y los dos controles de visibilidad funcionan por separado.

Para números de coma flotante, usar una tolerancia proporcional a la escala, por ejemplo ε = 10⁻⁶r. El HTML usa 10⁻⁸ en las pruebas de inclusión y 10⁻⁴ en la prueba de vecindad para su escala fija.

## 10. Cambios de escala y ubicación

Para construir una copia de radio exterior deseado B, multiplicar todas las longitudes —incluidos grosores y marcador— por λ = B/A. Para situarla en un centro C y una orientación global Q ∈ SO(3), transformar cada punto mediante

\[
p_{\mathrm{final}}=C+\lambda Qp.
\]

Esta transformación conserva las proporciones, los ángulos y la coincidencia de centros. Las distancias de cámara y sus planos de recorte deben adaptarse a la nueva escala.
