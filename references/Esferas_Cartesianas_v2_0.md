# Especificación y Formalización Matemática: Estructura de Esferas Cartesianas de la Vida en 3D

**Fecha:** 17 de octubre de 2026  
**Versión:** 2.0  
**Documento Relacionado:** `esferas-vida-3d.html`

Este documento proporciona la especificación matemática completa para replicar la estructura tridimensional de las **Esferas Cartesianas de la Vida**. La geometría sustituye los círculos planos coplanares de la Flor de la Vida tradicional por esferas tridimensionales definidas mediante mallas wireframe cartesianas (paralelos y meridianos), respetando las simetrías, planos de rotación y conjuntos espaciales de la formulación original.

---

## 1. Sistema de Referencia y Parámetros Fundamentales

Se adopta un sistema de coordenadas cartesianas ortonormal dextrógiro en $\mathbb{R}^3$:
- **Eje $X$**: Horizontal ($x$).
- **Eje $Y$**: Vertical ($y$).
- **Eje $Z$**: Profundidad ($z$).
- **Origen común**: $\mathbf{O} = (0, 0, 0)$.

### Parámetros geométricos base:
*   **Radio de las esferas ($r$)**: $r = 1.1$
*   **Radio del contorno exterior ($A$)**: $A = 3r = 3.3$
*   **Ángulos de rotación discreta ($\theta_k$)**:
    $$\theta_k = \frac{k\pi}{4}, \quad k \in \{0, 1, 2, 3\}$$

---

## 2. Retícula Hexagonal Base (Centros Locales)

En cada uno de los discos planos base en coordenadas locales 2D $(u,v)$, la retícula de centros de las esferas viene dada por las coordenadas hexagonales truncadas de rango $N = 3$:

$$I_3 = \left\{(q, s) \in \mathbb{Z}^2 : \max(|q|, |s|, |q + s|) \le 3\right\}$$

Cada par $(q,s)$ determina la ubicación del centro 2D local $\mathbf{c}_{q,s} = (u_{q,s}, v_{q,s})$:

$$\mathbf{c}_{q,s} = \left(r\left(q + \frac{s}{2}\right), \frac{\sqrt{3}}{2} r s\right)$$

*   **Total de centros por disco**: $|I_3| = 1 + 6 + 12 + 18 = 37$ centros.
*   **Distancia entre centros vecinos inmediatos**: $\|\mathbf{c}_{i} - \mathbf{c}_{j}\| = r$.
*   **Distancia radial al origen**: $d_{q,s} = \|\mathbf{c}_{q,s}\| = \sqrt{u_{q,s}^2 + v_{q,s}^2}$. Todos los centros satisfacen $d_{q,s} \le A = 3r$.

---

## 3. Parametrización Cartesiana de las Esferas (Latitud / Longitud)

A diferencia de los discos planos, en cada centro local $\mathbf{c}_{q,s} = (u_{q,s}, v_{q,s}, 0)$ se construye una **esfera tridimensional cartesiana** de radio $r$.

### 3.1. Ecuación Paramétrica de la Esfera $S_{q,s}$

La superficie parametrizada de una esfera centrada en $\mathbf{c}_{q,s}$ viene dada por:

$$\mathbf{S}_{q,s}(\phi, \theta) = \mathbf{c}_{q,s} + r \begin{pmatrix} \sin\phi \cos\theta \\ \cos\phi \\ \sin\phi \sin\theta \end{pmatrix}, \quad \phi \in [0, \pi], \; \theta \in [0, 2\pi)$$

donde:
- $\phi$ es el ángulo colatitudinal (o colatitud, $\phi = 0$ en el polo norte local).
- $\theta$ es el ángulo azimutal (longitud).

### 3.2. Curvas Wireframe Cartesianas

La transparencia y la estética cartesiana se generan representando la esfera mediante dos familias ortogonales de curvas 1D:

1.  **Paralelos (Líneas de Latitud)**: Para un valor fijo de colatitud $\phi_i = \frac{i \pi}{M_y}$ (con $i = 1, 2, \dots, M_y - 1$):
    $$\mathbf{P}_i(\theta) = \begin{pmatrix} u_{q,s} + r \sin\phi_i \cos\theta \\ v_{q,s} + r \cos\phi_i \\ r \sin\phi_i \sin\theta \end{pmatrix}, \quad \theta \in [0, 2\pi)$$
    Cada paralelo es una circunferencia en 3D de radio $r_i = r \sin\phi_i$ paralela al plano de la flor local.

2.  **Meridianos (Líneas de Longitud)**: Para un valor fijo de azimut $\theta_j = \frac{2\pi j}{M_x}$ (con $j = 0, 1, \dots, M_x - 1$):
    $$\mathbf{M}_j(\phi) = \begin{pmatrix} u_{q,s} + r \sin\phi \cos\theta_j \\ v_{q,s} + r \cos\phi \\ r \sin\phi \sin\theta_j \end{pmatrix}, \quad \phi \in [0, \pi]$$
    Cada meridiano es una semicircunferencia de radio $r$ que conecta el polo norte $(u_{q,s}, v_{q,s} + r, 0)$ con el polo sur $(u_{q,s}, v_{q,s} - r, 0)$.

---

## 4. Ensamblaje Tridimensional y Rotaciones de los Conjuntos

Los centros locales 3D $\mathbf{c}_{q,s} = (u_{q,s}, v_{q,s}, 0)^T$ y sus curvas de esferas asociadas se transforman mediante las matrices de rotación activa alrededor de los ejes $Y$ y $X$.

### Matrices de Rotación:
$$R_x(\theta) = \begin{pmatrix} 1 & 0 & 0 \\ 0 & \cos\theta & -\sin\theta \\ 0 & \sin\theta & \cos\theta \end{pmatrix}, \qquad R_y(\theta) = \begin{pmatrix} \cos\theta & 0 & \sin\theta \\ 0 & 1 & 0 \\ -\sin\theta & 0 & \cos\theta \end{pmatrix}$$

### 4.1. Conjunto Vertical ($\mathcal{V}$)
Rotación del conjunto de 37 esferas alrededor del eje $Y$:
$$\mathcal{V}_k = \left\{ R_y(\theta_k) \, \mathbf{S}_{q,s}(\phi, \theta) : (q,s) \in I_3 \right\}, \quad k \in \{0, 1, 2, 3\}$$

### 4.2. Conjunto Horizontal ($\mathcal{H}$)
Rotación del conjunto de 37 esferas alrededor del eje $X$:
$$\mathcal{H}_k = \left\{ R_x(\theta_k) \, \mathbf{S}_{q,s}(\phi, \theta) : (q,s) \in I_3 \right\}, \quad k \in \{0, 1, 2, 3\}$$

### 4.3. Propiedad de Coincidencia Explicita ($k = 0$)
Para $k = 0$, $R_y(0) = R_x(0) = \mathbf{I}$ (Matriz identidad). Por consiguiente:
$$\mathcal{V}_0 = \mathcal{H}_0$$

Para evitar la renderización duplicada y el sobrelapado de mallas, la estructura completa $\mathcal{E}$ comprende la unión de **7 conjuntos de esferas geométricamente únicos**:

$$\mathcal{E} = \mathcal{V}_0 \cup \left( \bigcup_{k=1}^{3} \mathcal{V}_k \right) \cup \left( \bigcup_{k=1}^{3} \mathcal{H}_k \right)$$

*   **Total de esferas en la escena 3D**: $7 \text{ planos} \times 37 \text{ esferas/plano} = 259 \text{ esferas}$.

---

## 5. Rotación Global Interactiva y Transformaciones Libres

Para dar soporte al control orbital y giro dinámico alrededor del eje cartesiano principal:

$$\mathcal{E}_{\alpha} = R_x(\alpha) \cdot \mathcal{E}, \quad \alpha \in \left[0, \frac{\pi}{2}\right]$$

Si se aplica un cambio de escala $\lambda = \frac{B}{A}$ para adaptar el modelo a un contenedor de radio límite $B$, una traslación $\mathbf{C} \in \mathbb{R}^3$ y una orientación $Q \in \mathrm{SO}(3)$, cualquier punto $\mathbf{p} \in \mathcal{E}$ se transforma mediante:

$$\mathbf{p}_{\mathrm{final}} = \mathbf{C} + \lambda \, Q \, \mathbf{p}$$

---

## 6. Mapeo Funcional de Color Radial (Espectro Holográfico)

El color de cada esfera $S_{q,s}$ depende exclusivamente de la distancia euclídea radial $d = \|\mathbf{c}_{q,s}\|$ de su centro al origen local:

$$d_{q,s} = \sqrt{u_{q,s}^2 + v_{q,s}^2}$$

### Interpolación RGB Radial:
Se define el parámetro adimensional $t$:
$$t = \min\left(0.9999, \max\left(0, \frac{d_{q,s}}{2.3 r}\right)\right)$$
$$w = 6t, \quad i = \lfloor w \rfloor, \quad f = w - i$$

Utilizando una paleta de 7 colores clave $K_0, K_1, \dots, K_6$:

| Índice ($i$) | Color Hex | Color RBB en flotante (R, G, B) |
| :--- | :--- | :--- |
| **0** | `#EF4444` | $(0.937, 0.267, 0.267)$ |
| **1** | `#F97316` | $(0.976, 0.451, 0.086)$ |
| **2** | `#EAB308` | $(0.918, 0.702, 0.031)$ |
| **3** | `#10B981` | $(0.063, 0.725, 0.506)$ |
| **4** | `#06B6D4` | $(0.024, 0.714, 0.831)$ |
| **5** | `#3B82F6` | $(0.231, 0.510, 0.965)$ |
| **6** | `#6366F1` | $(0.388, 0.400, 0.945)$ |

El color final de la esfera de alambre es la interpolación lineal:
$$\mathbf{K}(d_{q,s}) = (1 - f) \mathbf{K}_i + f \mathbf{K}_{i+1}$$

---

## 7. Pseudocódigo de Recreación Algorítmica

```text
PROCESO GenerarEsferasDeLaVidaCartesianas:
    r <- 1.1
    A <- 3 * r
    M_x <- 16  // Resolución de meridianos
    M_y <- 8   // Resolución de paralelos

    // 1. Calcular los 37 centros en el plano XY local
    centrosLocales <- ListaVacia()
    PARA q DESDE -3 HASTA 3 HACIENDO:
        PARA s DESDE -3 HASTA 3 HACIENDO:
            SI MAX(|q|, |s|, |q + s|) <= 3 ENTONCES:
                u <- r * (q + s / 2.0)
                v <- (sqrt(3) / 2.0) * r * s
                Añadir (u, v, 0) a centrosLocales

    // 2. Definir función para construir una esfera cartesiana wireframe
    FUNCION CrearEsferaCartesiana(centro, r, M_x, M_y):
        mallaEsfera <- GrupoNodos()
        color <- CalcularColorRadial(||centro||)
        
        // Crear líneas de paralelos (latitudes)
        PARA i DESDE 1 HASTA M_y - 1 HACIENDO:
            phi <- (PI * i) / M_y
            rad <- r * sin(phi)
            y_loc <- r * cos(phi)
            anillo <- GenerarCirculo3D(centro.u, centro.v + y_loc, centro.z, rad, color)
            Añadir anillo a mallaEsfera

        // Crear líneas de meridianos (longitudes)
        PARA j DESDE 0 HASTA M_x - 1 HACIENDO:
            theta <- (2 * PI * j) / M_x
            semicirculo <- GenerarSemicirculoVertical(centro, r, theta, color)
            Añadir semicirculo a mallaEsfera

        RETORNAR mallaEsfera

    // 3. Crear el plano base compartido F_0 (k = 0)
    F_0 <- GrupoNodos()
    PARA CADA c EN centrosLocales HACIENDO:
        Añadir CrearEsferaCartesiana(c, r, M_x, M_y) a F_0

    // 4. Construir y rotar los 7 conjuntos distintos
    escena3D <- GrupoNodos()
    Añadir F_0 a escena3D // Plano coincidente k=0

    PARA k DESDE 1 HASTA 3 HACIENDO:
        theta_k <- k * PI / 4.0
        
        // Conjunto Vertical (Rotación alrededor del eje Y)
        F_v <- Clonar(F_0)
        AplicarRotacionY(F_v, theta_k)
        Añadir F_v a escena3D

        // Conjunto Horizontal (Rotación alrededor del eje X)
        F_h <- Clonar(F_0)
        AplicarRotacionX(F_h, theta_k)
        Añadir F_h a escena3D

    // 5. Renderizado final
    AplicarRotacionGlobalX(escena3D, alpha)
    RenderizarEscena(escena3D)
FIN PROCESO
```

---

## 8. Criterios de Verificación y Validación Matemática

Una implementación se considera matemáticamente exacta si verifica las siguientes 8 condiciones:

1. **Cantidad total de esferas**: Existen exactamente 259 esferas tridimensionales distribuidas en 7 planos de rotación ($7 \times 37$).
2. **Intersección en el origen**: Todos los planos contienen el punto $\mathbf{O} = (0,0,0)$ y el centro de la esfera central ($q=0, s=0$) se sitúa en $\mathbf{O}$.
3. **Radio constante**: Todas las esferas individuales tienen radio idéntico $r = 1.1$.
4. **Envolvente esférica exterior**: El conjunto de centros de las esferas más externas de cada plano está estrictamente acotado por la esfera de radio $2r = 2.2$, y los bordes exteriores de los anillos envolventes yacen en la esfera $S_A$ de radio $A = 3.3$.
5. **Transparencia Wireframe**: Ninguna esfera oculta a las esferas posteriores en el búfer de profundidad; la representación se realiza mediante curvas transparentes parametrizadas de latitud y longitud.
6. **Simetría ortogonal de ejes**: El conjunto vertical comparte el diámetro vertical $\{(0, t, 0) : |t| \le A\}$ y el horizontal el diámetro horizontal $\{(t, 0, 0) : |t| \le A\}$.
7. **No duplicación**: El plano coincidente en $k=0$ ($z=0$) se instancia una única vez.
8. **Tolerancia numérica**: Las pruebas de inclusión de centros e intersección deben evaluarse con una tolerancia de punto flotante $\varepsilon \le 10^{-6}r$.