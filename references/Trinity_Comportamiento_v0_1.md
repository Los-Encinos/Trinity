# Trinity

## Especificación de comportamiento y organización computacional recursiva

**Arquitectura modular, coordinación regional, jerarquías interiores y crecimiento adaptativo sobre estructuras esféricas intersectantes**

**Autores:** Germán Uriel Evangelista Martínez y Oved Alvarado Arvizu  
**Versión:** 0.1 — borrador de arquitectura para revisión  
**Fecha:** 17 de octubre de 2026  
**Estado:** Propuesta técnica; no equivale a implementación validada ni a demostración de ventaja computacional  
**Familia documental:** Trinity — hacia una arquitectura geométrico-cuántica de operadores definidos por intersecciones y organización multinivel

> **Tesis de diseño.** Trinity organiza procesamiento en mundos esféricos anidados. Dentro de cada mundo, los módulos cooperan mediante hijas regionales generadas en intersecciones geométricamente admisibles; cada módulo puede contener, a su vez, un subsistema interior. Los resultados se consolidan localmente, pueden participar en la cooperación con módulos del mismo nivel y solo entonces ascienden por la cadena de responsabilidad hasta la envolvente suprema, encargada de presentar la respuesta final.

### Condición documental

Esta especificación recoge y sistematiza las decisiones discutidas durante la sesión de diseño. **No** transforma intuiciones en teoremas ni presenta como resueltas decisiones que requieren formalización. Emplea cuatro marcas:

- **[A] Acordado:** principio arquitectónico expresamente establecido durante la sesión.
- **[P] Propuesto:** definición operativa sugerida aquí para volver implementable el principio.
- **[D] Por decidir:** comportamiento o parámetro que aún necesita una decisión explícita.
- **[V] Por verificar:** afirmación geométrica, matemática o empírica pendiente de prueba o comprobación.

Cuando una regla contiene elementos de distinto estado, se indican por separado. **La geometría y la semántica de mensajes son dominios independientes:** una intersección admisible no impone por sí sola que exista un canal activo; una esfera contenida geométricamente en otra no pasa automáticamente a pertenecer a su mundo interno.

### Resumen ejecutivo

Trinity distingue cinco objetos fundamentales: la **bola geométrica** que ocupa una región de \(\mathbb R^3\); el **módulo** identificado con ella; el **mundo interior** que ese módulo puede contener y administrar; la **hija regional**, generada en una intersección y dedicada potencialmente a la coordinación de sus progenitoras; y la **envolvente suprema**, raíz de la responsabilidad computacional. Un mismo módulo puede ser participante en un mundo y madre envolvente de otro.

La arquitectura no obliga a activar todas las esferas, usar todos los enlaces ni desplegar una recursión completa. Los módulos pueden solicitar recursos interiores conforme a reglas de admisibilidad geométrica y políticas de necesidad computacional. Una tarea puede pasar por procesamiento interno, cooperación regional horizontal, validación y reporte a la madre; los detalles internos no se transmiten automáticamente. La envolvente suprema presenta el resultado global, pero no supervisa todas las operaciones de los niveles profundos.

El documento especifica estructura, semántica propuesta y escenarios observables. Deja explícitamente abiertas la función exacta de aprendizaje, los protocolos definitivos, el algoritmo óptimo de crecimiento, la representación funcional de estados y cualquier implementación cuántica.

---

## Índice

### Parte I — Fundamentos y modelo estructural

1. [Introducción, propósito y alcance](#1-introducción-propósito-y-alcance)
2. [Fundamentos geométricos heredados de Trinity](#2-fundamentos-geométricos-heredados-de-trinity)
3. [Identidad, naturaleza y estados de los módulos](#3-identidad-naturaleza-y-estados-de-los-módulos)
4. [Jerarquía recursiva y sistema de Tiers](#4-jerarquía-recursiva-y-sistema-de-tiers)
5. [Genealogía y relaciones estructurales](#5-genealogía-y-relaciones-estructurales)

### Parte II — Dinámica y comunicación computacional

6. [Estados regionales y coordinación por intersecciones](#6-estados-regionales-y-coordinación-por-intersecciones)
7. [Sistema de comunicación inteligente](#7-sistema-de-comunicación-inteligente)
8. [Autonomía y encapsulamiento de los subsistemas](#8-autonomía-y-encapsulamiento-de-los-subsistemas)
9. [Ciclo de vida de las tareas y cooperación intranivel](#9-ciclo-de-vida-de-las-tareas-y-cooperación-intranivel)
10. [Finalización, validación y propagación de resultados](#10-finalización-validación-y-propagación-de-resultados)

### Parte III — Crecimiento adaptativo y casos especiales

11. [Crecimiento recursivo inteligente](#11-crecimiento-recursivo-inteligente)
12. [Evolución de las relaciones computacionales](#12-evolución-de-las-relaciones-computacionales)
13. [Comportamientos excepcionales y resolución de conflictos](#13-comportamientos-excepcionales-y-resolución-de-conflictos)

### Parte IV — Formalización y verificación

14. [Modelo matemático unificado](#14-modelo-matemático-unificado)
15. [Escenarios operacionales y pruebas de consistencia](#15-escenarios-operacionales-y-pruebas-de-consistencia)
16. [Límites, hipótesis y trabajo futuro](#16-límites-hipótesis-y-trabajo-futuro)

**Anexos:** A. Glosario · B. Catálogo de reglas · C. Matriz de verificación · D. Fuentes y trazabilidad · E. Cuestiones abiertas y control de cambios.

---

# Parte I — Fundamentos y modelo estructural

## 1. Introducción, propósito y alcance

### 1.1. Antecedente

Trinity surge de una construcción de esferas tridimensionales organizada mediante retículas hexagonales, rotaciones de conjuntos e intersecciones recursivas. La etapa geométrica proporciona entidades espaciales y reglas candidatas para generar bolas interiores. La presente etapa se pregunta **cómo se comportaría una arquitectura computacional construida sobre ellas**. No confunde representación geométrica con comportamiento inteligente: especifica condiciones bajo las cuales módulos, estados y mensajes podrían producir una computación.

El ejemplo motivador consiste en descomponer un problema en varias tareas —por ejemplo, dieciséis módulos principales—, permitir que cada módulo resuelva o subdivida su parte, coordinar sus resultados mediante hijas regionales y consolidar una respuesta en la envolvente de ese mundo. El número dieciséis **es ilustrativo**, no una cardinalidad universal ni una consecuencia de la geometría.

### 1.2. Objetivo general

Establecer un contrato arquitectónico coherente para módulos esféricos recursivos: qué entidades existen, qué relaciones poseen, cómo se crean descendientes válidos, cómo cooperan dentro de un Tier, cómo se comunican entre Tiers y qué invariantes deben satisfacer sus transiciones de estado.

### 1.3. Objetivos específicos

1. Mantener separadas geometría, genealogía, pertenencia a mundos y comunicación activa.
2. Formalizar **Tier** (profundidad contextual) y **generación** (historia de descendencia regional) como nociones independientes.
3. Describir la doble condición de un módulo: participante del mundo exterior y envolvente de un mundo interior.
4. Definir a las hijas regionales como entidades geométricas reales, obtenidas por una regla de intersección admisible, con funciones computacionales configurables.
5. Permitir cooperación intranivel antes de reportar resultados ascendentes.
6. Restringir el crecimiento a la creación recursiva hacia el interior; no modificar radios ni posiciones de las esferas existentes.
7. Especificar desvinculación operativa sin romper la genealogía ni las relaciones de otros participantes.
8. Identificar casos normales, límites, fallas, preguntas abiertas y pruebas verificables.

### 1.4. Fuera del alcance de esta versión

Esta versión **no** define una red neuronal entrenada, un algoritmo universal de resolución, un lenguaje completo de operadores ni un hardware determinado. No promete inteligencia emergente, aceleración cuántica, paralelismo cuántico ni una ventaja frente a solucionadores convencionales. Tampoco prescribe movilidad de centros o redimensionamiento de esferas ya creadas. La posible variación de los *radios de nuevas hijas* proviene únicamente de las reglas de generación, no de cambios posteriores a esferas existentes.

### 1.5. Criterio de suficiencia de la especificación

Un implementador debe poder distinguir las relaciones estructurales de las computacionales, simular la creación de un mundo interior, construir una hija regional válida, registrar su progenitura, hacer pasar una tarea por sus estados, desconectar a una progenitora sin destruir la coordinación restante y verificar que la salida final se presenta por la envolvente suprema. Los algoritmos concretos de los módulos pueden continuar siendo intercambiables.

## 2. Fundamentos geométricos heredados de Trinity

### 2.1. Entidades geométricas

Se trabaja en un espacio euclídeo tridimensional. Una **superficie esférica** de centro \(\mathbf c\) y radio \(r>0\) es:

\[
S(\mathbf c,r)=\{\mathbf x\in\mathbb R^3:\|\mathbf x-\mathbf c\|=r\}.
\]

Una **bola cerrada** —en este documento, también «esfera» cuando el contexto computacional lo permite— incluye su interior:

\[
B(\mathbf c,r)=\{\mathbf x\in\mathbb R^3:\|\mathbf x-\mathbf c\|\le r\}.
\]

La generación por contención se define sobre **bolas**, no únicamente sobre superficies. El renderizado mediante paralelos y meridianos es una representación visual; no cambia el objeto sólido usado en las desigualdades de contención.

### 2.2. Geometría base documentada

La especificación visual *Esferas Cartesianas de la Vida en 3D*, v2.0 (17-10-2026), define una retícula hexagonal local de rango tres con 37 centros, proyectada sobre siete conjuntos de orientación. La cifra \(7\times37=259\) describe **instancias generadas por esos conjuntos**, no demuestra por sí sola que existan 259 bolas de centro y radio distintos; coincidencias adicionales requieren deduplicación geométrica si se interpretan como un único objeto.

Esta semilla es una configuración de referencia, no una obligación de instanciar todas las esferas en todo problema o Tier. La arquitectura de comportamiento debe poder trabajar también con subconjuntos admisibles y estructuras interiores parciales.

**Nota de trazabilidad [V].** En el texto visual de referencia se denomina \(A=3r\) a la cota de los centros de la retícula. Esa cota **no** delimita todas las bolas de radio \(r\): una bola cuyo centro está a \(3r\) del origen puede alcanzar \(4r\). La envolvente de cualquier semilla debe verificarse considerando **centro más radio**. Este documento señala la diferencia sin modificar silenciosamente la especificación fuente.

### 2.3. Intersección y contención

Para bolas progenitoras \(B_i=B(\mathbf c_i,r_i)\), su región común se expresa como:

\[
\Omega_P=\bigcap_{i\in P}B_i,\qquad |P|\ge 2.
\]

Una hija \(H=B(\mathbf c_H,r_H)\) está garantizadamente contenida en todas las progenitoras cuando:

\[
\boxed{\|\mathbf c_H-\mathbf c_i\|+r_H\le r_i\quad\text{para todo }i\in P.}
\]

Esta condición es necesaria y suficiente para la inclusión de una bola cerrada en cada bola progenitora. La mera tangencia o una intersección sin interior tridimensional no autoriza crear una hija de radio positivo.

### 2.4. Construcción interior de primera generación

En el ejemplo geométrico de Trinity (sección 8.3 de la propuesta previa), dos progenitoras con \(r_1=r_2=1\) y separación \(d=1\) poseen un centroide simétrico \(\mathbf m_{12}=(\mathbf c_1+\mathbf c_2)/2\). La holgura hasta cada superficie es \(\delta_{\{1,2\}}=1/2\). Aplicando \(\eta=1/2\):

\[
\mathbf c_H=\mathbf m_{12},\qquad r_H=\eta\,\delta_{\{1,2\}}=\frac14.
\]

Por tanto, \(\|\mathbf c_H-\mathbf c_i\|+r_H=3/4\le1\). La hija está contenida en la lente común. **La hija no es la lente completa**: es una bola interior de esta. El ejemplo demuestra contención, no una ganancia informacional o cuántica.

### 2.5. Candidato general de construcción para varias progenitoras [P]

Si \(\Omega_P\) tiene interior no vacío, puede buscarse un centro candidato \(\mathbf m_P\) dentro de él y definir una holgura:

\[
\delta_P(\mathbf m_P)=\min_{i\in P}\bigl(r_i-\|\mathbf m_P-\mathbf c_i\|\bigr).
\]

Si \(\delta_P>0\), la regla candidata \(r_H=\eta\delta_P\), con \(0<\eta<1\), satisface la contención. La elección concreta de \(\mathbf m_P\) para tres o más esferas —centroide volumétrico, centro de una bola interior máxima u otro punto interior— **permanece abierta**; no es legítimo asumir que el punto medio de centros generaliza a cualquier caso.

La opción \(\eta<1\) deja margen estricto; no se toma como un parámetro que permita redimensionar después una hija creada.

### 2.6. Invariabilidad de las esferas existentes [A]

La construcción de una nueva hija **no mueve ni cambia de radio** a sus progenitoras. La geometría individual, una vez registrada, permanece fija en este modelo. La creación de más módulos modifica la colección de objetos, no la identidad geométrica de los anteriores.

### 2.7. Diferencia entre contención e incorporación a un mundo

Una hija H de A y B puede estar simultáneamente contenida en ambas; ello **no** obliga a colocarla dentro del mundo privado de A ni del mundo privado de B. La hija regional se registra en el mundo común donde A y B cooperan. Esta separación de pertenencia lógica y contención física evita clasificar erróneamente a H en un Tier más profundo.

## 3. Identidad, naturaleza y estados de los módulos

### 3.1. Definición de módulo

Un módulo es una entidad identificable vinculada a una bola geométrica y dotada de una interfaz computacional. Se denota \(M_i\). Su geometría es \(\gamma_i=(\mathbf c_i,r_i)\), y su estado lógico puede variar en el tiempo:

\[
M_i(t)=\bigl(\mathrm{id}_i,\gamma_i,\tau_i,g_i,w_i,h_i(t),q_i(t),\rho_i(t)\bigr).
\]

Aquí \(\tau_i\) es Tier, \(g_i\) generación, \(w_i\) mundo de pertenencia, \(h_i\) estado computacional, \(q_i\) estado operativo y \(\rho_i\) metadatos de responsabilidad y recursos. La geometría \(\gamma_i\) **no** depende de \(t\) en la versión actual.

### 3.2. Capacidades y funciones emergentes

**[A]** Una esfera no recibe por definición una función permanente como «sumar» o «verificar». Puede desempeñar operaciones variables según su estado, contexto y mecanismo implementado. **[D]** El sistema concreto de aprendizaje o especialización no está definido. Una implementación inicial puede utilizar operadores deterministas asignados para validar la arquitectura, sin confundir esa decisión experimental con la esencia de Trinity.

### 3.3. Diferenciar identidad, actividad y ocupación

- **Existente:** su identidad y geometría están registradas.
- **Inactiva:** no ejecuta trabajo, aunque puede conservar estado y genealogía.
- **Disponible:** puede aceptar una tarea según las políticas del mundo.
- **Activa:** procesa o coordina operaciones actualmente.
- **Suspendida:** conserva identidad, pero no progresa hasta reanudación o resolución.
- **Finalizada para una tarea:** ha cumplido el contrato de una tarea; puede continuar existiendo.

Estas categorías no constituyen necesariamente una enumeración exclusiva: una entidad puede estar «existente y disponible» y, simultáneamente, haber finalizado una tarea anterior. Un modelo de implementación deberá usar máquinas de estados para cada dimensión relevante.

### 3.4. Estado interno y memoria

El estado \(h_i\) es abstracto: puede contener números, vectores, tensores, estructuras simbólicas, campos o resultados, siempre que la representación posea una semántica definida. No se impone que el vector central determine por sí mismo dirección, confianza y memoria. Esos significados corresponden a variables y operadores diferentes, aunque una implementación pueda combinarlos.

La persistencia más allá de una tarea, el aprendizaje de parámetros y la cesión de información entre mundos son **[D]**. Ninguna esfera puede reclamar automáticamente todos los datos de sus progenitoras por el mero hecho de encontrarse dentro de su volumen.

### 3.5. Identidad propia de una hija regional

Una hija regional H posee identificador, geometría y estado propios. Puede coordinar, transformar, integrar o transmitir información de sus progenitoras. No es únicamente una arista pasiva; tampoco adquiere automáticamente autoridad sobre los mundos interiores de sus progenitoras.

## 4. Jerarquía recursiva y sistema de Tiers

### 4.1. Mundo interior

Una **esfera madre** A es un módulo que puede albergar un mundo interior \(\mathcal W(A)\): una colección de módulos, hijas regionales, tareas y relaciones que opera bajo la envolvente A. A actúa hacia fuera como un módulo de su Tier y hacia dentro como interfaz y coordinadora de su mundo.

Esta doble condición se puede expresar conceptualmente como:

\[
\underbrace{A\in \mathcal W(P)}_{\text{participante exterior}},\qquad
\underbrace{\mathcal W(A)\subseteq B_A}_{\text{estructura interior}}.
\]

La inclusión de un *mundo* en una bola es una abreviatura: son las geometrías de sus miembros las que deben quedar contenidas en la envolvente A. El hecho de que un mundo sea autónomo no significa que sus resultados sean completamente independientes de los datos recibidos del exterior.

### 4.2. Qué mide un Tier

**[A]** Un Tier representa la profundidad del **contexto de mundo**, no el orden de nacimiento de una esfera ni el número de bolas que la contienen físicamente. En esta convención, la envolvente suprema es Tier 0 como raíz de referencia; los módulos principales son Tier 1; el mundo interior de un Tier 1 contiene módulos Tier 2; y así sucesivamente.

\[
\tau(M)=\tau(\mathrm{envolvente\ de\ su\ mundo})+1.
\]

Si A es Tier 1, A puede tener un mundo de Tier 2 y al mismo tiempo cooperar con B, también Tier 1. Una hija regional H generada por A y B pertenece al **mismo mundo de cooperación y Tier** que ambos, aunque sea geométricamente más pequeña y esté contenida en ellos.

### 4.3. Generación genealógica

La variable \(g\) registra generaciones dentro de un contexto por descendencia regional. Para una semilla de módulos puede adoptarse \(g=0\); si H nace de progenitoras con generaciones definidas, una convención posible es:

\[
g(H)=1+\max_{i\in P(H)}g(i).
\]

**[P]** Esta convención no constituye por sí misma una regla geométrica; sirve para construir un orden genealógico sin ciclos. Los módulos que inician un mundo interior reciben una generación local inicial, independiente de la generación externa de su envolvente.

### 4.4. Dos operaciones que no deben confundirse

1. **Descendencia regional intranivel.** Progenitoras A y B del mismo Tier y mundo generan una hija H dentro de su intersección; H permanece en ese contexto de Tier y posee progenitura múltiple.
2. **Despliegue de un mundo interior.** El módulo A activa o construye una colección interna de Tier siguiente, toda ella contenida en A. A no necesita una intersección con una progenitora externa para abrir su propio mundo.

La creación de la semilla interior requiere una regla de incrustación geométrica validada —por ejemplo, una copia escalada que quepa completa—; **no** se presume que todas las hijas regionales, por existir, desplieguen automáticamente sus mundos interiores.

### 4.5. Relatividad contextual de la maternidad

No existe un único significado universal de «madre»:

- **Madre envolvente:** módulo anfitrión que coordina un mundo interior.
- **Progenitora geométrica:** módulo que participa en la intersección creadora de H.

A puede ser madre envolvente de su mundo Tier 2 y progenitora de una hija regional Tier 1 al colaborar con B. Son funciones concurrentes, no contradictorias.

### 4.6. Envolvente suprema

La raíz \(M_\star\) delimita el universo de ejecución y administra la salida final. No es «progenitora por intersección» de todos los módulos: su maternidad respecto al mundo principal es de **envolvente y responsabilidad**, no de intersección constructiva. Puede ofrecer estado global resumido, presupuestos y contratos de tareas sin intervenir en cada conversación local.

### 4.7. Diagramación formal

```mermaid
flowchart TD
    S[Envolvente suprema · Tier 0] -->|contiene mundo| W1[Mundo principal · Tier 1]
    W1 --> A[Módulo A · Tier 1]
    W1 --> B[Módulo B · Tier 1]
    A -->|progenitura geométrica| H[Hija H · Tier 1]
    B -->|progenitura geométrica| H
    A -->|contiene mundo propio| W2[Mundo de A · Tier 2]
    W2 --> A1[Submódulo A1 · Tier 2]
    W2 --> A2[Submódulo A2 · Tier 2]
```

Este diagrama combina relaciones de tipos diferentes únicamente para ilustrar su coexistencia. Una implementación debe almacenarlas como estructuras distintas.

## 5. Genealogía y relaciones estructurales

### 5.1. Relación de progenitura

Para cada hija regional H existe un conjunto de progenitoras \(P(H)\) con al menos dos elementos, cuando H procede de una intersección:

\[
P(H)=\{M_{i_1},\ldots,M_{i_k}\},\qquad k\ge2.
\]

**[A]** La progenitura no equivale a una relación activa de comunicación. Una hija puede tener tres progenitoras aunque solo dos la utilicen actualmente.

### 5.2. Multiparentalidad e intersecciones comunes

Tres o más progenitoras pueden compartir una hija **solo si existe una región común** donde quepa una bola de radio positivo. No basta con que todas las parejas de progenitoras se intersecten. El registro \(P(H)\) es una relación de orden superior; no debe perderse al sustituirla únicamente por aristas binarias.

### 5.3. Genealogía inmutable y comunicación mutable

El nacimiento de H añade una relación histórica estable. Desactivar \(A\leftrightarrow H\) no borra \(A\in P(H)\). De igual manera, una esfera en el volumen de A por contención no se convierte retrospectivamente en hija genética de A si no fue generada mediante esa operación.

### 5.4. Prohibición arquitectónica de progenitura con un ancestro directo

**[A, formulación de diseño]** Una esfera hija regional no debe producir una nueva hija regional tomando como coprogenitora a una de sus propias antecesoras directas, porque esa construcción mezcla una relación de herencia existente con una nueva relación generativa que Trinity quiere distinguir. La prohibición es **arquitectónica**, no un teorema que declare geométricamente imposible toda intersección de una bola con su contenedora.

En la implementación propuesta, la generación regional requiere progenitoras **pares de un mismo mundo y Tier**, sin relación ancestro-descendiente entre sí. Las interacciones computacionales entre madre e hija **sí** están permitidas, pero no crean nuevas progenituras regionales de ese par.

### 5.5. Consistencia de la ascendencia

La relación de nacimiento se orienta desde progenitoras hacia hijas. Se prohíbe crear retroactivamente una arista que haga a un módulo ancestro de sí mismo. Los identificadores y eventos de creación permiten comprobar aciclicidad. La genealogía múltiple forma, por tanto, un grafo dirigido acíclico de generación (y puede representarse mediante hiperaristas dirigidas para conservar grupos de progenitoras).

### 5.6. Distinción de relaciones

| Relación | Condición | Cambia durante el cálculo | Lectura |
|---|---|---|---|
| Intersección | Geometría de las bolas | No | Pueden compartir región espacial |
| Progenitura | Evento de generación | No | Participaron en el nacimiento de H |
| Pertenencia a mundo | Registro organizativo | [D] No en v0.1 | Actúa en un contexto concreto |
| Envolvencia | Responsabilidad de mundo | No en v0.1 | Administra una estructura interior |
| Comunicación activa | Política y autorización | Sí | Intercambio operativo actual |
| Delegación de tarea | Contrato de ejecución | Sí | Responsable de un trabajo particular |

---

# Parte II — Dinámica y comunicación computacional

## 6. Estados regionales y coordinación por intersecciones

### 6.1. Función de una hija regional

Una hija regional H existe geométricamente dentro de la intersección de sus progenitoras. En el plano computacional puede actuar como **coordinadora de una relación local**: recibir resultados parciales, solicitar aclaraciones, combinar estados, ejecutar comprobaciones, mediar desacuerdos o sostener cooperación repetida. El operador concreto no está fijado por la geometría.

### 6.2. El estado regional no es global

Sea \(P(H)=\{A,B,C\}\). La memoria o estado \(z_H\) caracteriza el ámbito que H coordina; no contiene necesariamente todo lo que ocurre dentro de los mundos particulares de A, B y C. Una expresión general es:

\[
z_H(t+1)=F_H\bigl(z_H(t),m_{A\to H},m_{B\to H},m_{C\to H}\bigr).
\]

Los mensajes pueden ser omitidos o estar ausentes si uno de los participantes no desea cooperar. La regla \(F_H\) debe soportar conjuntos cambiantes de participantes; su definición específica es **[D]**.

### 6.3. Una relación regional no es propiedad exclusiva de una progenitora

H es un módulo independiente con identidad propia y genealogía multiparental. Si A deja de usar H, B y C pueden continuar colaborando. El estado regional no se destruye automáticamente por la retirada de un participante; las políticas de limpieza, expiración de datos o reactivación se discutirán por separado.

### 6.4. Comportamientos admitidos

La arquitectura admite como **clases de comportamiento**, no como mecanismos obligatorios, la consulta puntual, transferencia de mensajes, estado compartido, combinación de resultados, coordinación persistente, selección de participantes y ponderación de interacciones. Una misma H puede aplicar protocolos diferentes a distintas tareas siempre que no viole las invariantes de seguridad y pertenencia.

### 6.5. Coordinación entre más de dos progenitoras

Una hija H con progenitoras A, B y C puede efectuar una operación genuinamente ternaria sobre sus contribuciones. No debe asumirse que tres mensajes binarios equivalen a una relación triple: el operador de H puede depender del conjunto de participantes y de la región común \(B_A\cap B_B\cap B_C\).

### 6.6. La comunicación no nace automáticamente con la geometría

Aunque H sea hija de A y B, se requieren **permisos, activación o acuerdo de cooperación** según un protocolo. El nacimiento registra que H es geométricamente admisible y que puede servir de coordinadora; no declara que A y B deban compartir información privada de inmediato.

## 7. Sistema de comunicación inteligente

### 7.1. Principio de doble circulación

En Trinity hay dos recorridos conceptualmente distintos:

- **Circulación intramundo:** módulos del mismo Tier colaboran a través de hijas regionales de su mundo; pueden intercambiar resultados parciales, revisar decisiones o volver a trabajar.
- **Circulación entre mundos:** una esfera madre delega tareas a su subsistema interior y recibe de este un resultado consolidado; el módulo resultante puede usarlo horizontalmente antes de reportar a la envolvente que lo contiene.

**[A]** Un resultado interior de A **no** asciende automáticamente a la madre de A. Primero puede ser compartido con B, por medio de una hija regional H, para satisfacer una tarea conjunta del Tier. La envolvente superior recibe la solución correspondiente cuando se satisface el contrato del mundo.

### 7.2. Regla de paso entre mundos

La interfaz natural entre un mundo y su exterior es la esfera que lo envuelve. Por ello, un módulo de Tier 100 no necesita comunicar cada interacción a Tier 1: resuelve su operación en su mundo, coopera con sus pares por hijas regionales y entrega su resultado a la madre inmediata conforme al contrato vigente. El proceso recursivo continúa según las necesidades de los mundos superiores.

**[P]** La implementación de referencia **prohíbe saltos directos de resultados entre Tiers distantes**, salvo que más adelante se apruebe una excepción explícita. Esta decisión preserva la cadena de responsabilidad sin impedir que un subsistema use comunicaciones internas concurrentes.

### 7.3. Principio de mediación regional

**[A]** La forma ordinaria de cooperación entre pares de un mismo mundo utiliza una hija regional admisible. A no tiene que transmitir directamente a B todos sus estados: puede depositar o enviar una contribución a H; H la coordina con las contribuciones de B y produce resultados según su protocolo.

Si no existe intersección geométrica admisible entre A y B, la versión base no crea una hija regional ficticia. **[D]** Se investigará si la cooperación debe realizarse por una cadena de hijas regionales preexistentes, mediante una solicitud a la madre envolvente o si tal cooperación queda fuera de alcance.

### 7.4. Tipos lógicos de mensaje [P]

| Tipo | Emisor habitual | Destinatario | Significado |
|---|---|---|---|
| `TASK_ASSIGN` | Madre envolvente | Módulo de su mundo | Asigna objetivo, límites y criterio de salida |
| `WORK_REQUEST` | Módulo | Su coordinadora regional o su mundo interior | Solicita colaboración o procesamiento |
| `CONTRIBUTION` | Módulo participante | Hija regional | Entrega un resultado parcial |
| `REGIONAL_RESULT` | Hija regional | Participantes autorizados | Informa combinación, decisión o discrepancia |
| `LOCAL_RESULT` | Mundo interior | Su esfera envolvente | Entrega salida consolidada del subproblema |
| `WORLD_RESULT` | Esfera de un mundo | Su madre envolvente | Comunica resultado tras cooperación requerida |
| `PROGRESS` | Módulo o coordinadora | Responsable inmediato | Señala avance sin exponer todo el detalle |
| `RESOURCE_REQUEST` | Módulo | Gestor de su mundo | Solicita capacidad adicional |
| `UNSUBSCRIBE` | Participante | Hija regional | Suspende relación operativa propia |
| `ERROR` | Módulo o coordinadora | Responsable inmediato | Reporta excepción que no pudo resolver |
| `CANCEL` | Responsable autorizado | Ejecutor | Retira o modifica un trabajo pendiente |

### 7.5. Contrato mínimo de mensaje [P]

```text
Message {
  message_id       : identificador único
  task_id          : identificador de tarea
  world_id         : ámbito autorizado
  sender_id        : emisor
  receiver_id      : destinatario
  kind             : tipo de mensaje
  payload          : datos tipados
  created_at       : orden lógico o marca temporal
  correlation_id   : solicitud o secuencia originaria
  revision         : versión del estado que describe
}
```

La deduplicación se basa en `message_id`; `correlation_id` permite reunir contribuciones que pertenecen a una misma operación. La firma, cifrado, caducidad y permisos completos están fuera del núcleo matemático, pero una implementación distribuida deberá definirlos.

### 7.6. Políticas de comunicación

Las conexiones operativas pueden ser: **puntuales** (petición-respuesta), **persistentes** (cooperación recurrente), **condicionadas** (activas si una condición se cumple) o **suspendidas**. Sus pesos pueden indicar prioridad, capacidad, relevancia o puntuación de selección. No debe emplearse la palabra «confianza» como significado universal de un peso sin definir qué probabilidad o estimador representa.

### 7.7. Orden, concurrencia y consistencia

Se admite paralelismo de procesamiento entre módulos. Para que el resultado sea reproducible es necesario determinar qué mensajes corresponden a qué revisión del estado y cómo se resuelven actualizaciones simultáneas. **[P]** Cada coordinadora regional mantiene un orden lógico de aceptación de contribuciones dentro de una tarea; cada mensaje lleva identificación y versión. No se impone que todos los mundos avancen al mismo ritmo ni se presume sincronía universal.

### 7.8. Ejemplo esencial: A, B y H

1. La madre P asigna a A y B subproblemas relacionados.
2. A resuelve internamente su parte y recibe el resultado de su mundo Tier siguiente.
3. B realiza su propio cálculo interior.
4. A y B envían contribuciones a H, hija regional del mismo Tier.
5. H integra, compara o redistribuye resultados; puede solicitar revisiones adicionales.
6. A y B consolidan su cooperación; solo entonces comunican a P aquello que estipula el contrato de la tarea.
7. P integra el resultado con los restantes módulos de su mundo; si P es la envolvente suprema, presenta la salida final.

El paso 4 **no** obliga a una única ronda; pueden existir múltiples iteraciones o varias hijas regionales coordinando diferentes relaciones.

## 8. Autonomía y encapsulamiento de los subsistemas

### 8.1. Un mundo como unidad autónoma de trabajo

Un mundo \(\mathcal W(A)\) recibe metas y recursos a través de A. Sus miembros pueden distribuir trabajo, colaborar, detectar errores y resolver dificultades localmente. No necesitan exponer a la madre superior cada cálculo, cada actualización vectorial o cada mensaje entre módulos internos.

### 8.2. Contrato de frontera

Cada mundo debe ofrecer una interfaz que acepte una tarea \(P_A\) y produzca un resultado \(R_A\), una indicación de fallo o un estado de progreso:

\[
\mathcal W(A): (P_A,\text{recursos},\text{restricciones})
\longmapsto (R_A,\text{estado de conclusión}).
\]

Esta notación representa una interfaz; no implica que el mundo sea una función pura ni que sus estados internos se reinicien entre invocaciones.

### 8.3. Estado interior y representación exterior

Es útil distinguir \(h_A^{\mathrm{ext}}\), el estado de A como participante en su mundo superior, y \(G_A^{\mathrm{int}}\), el estado agregado del mundo que administra. Una función \(\Phi_A\) puede traducir resultados interiores a una representación exterior:

\[
h_A^{\mathrm{ext},+}=\Phi_A\bigl(h_A^{\mathrm{ext}},G_A^{\mathrm{int}},R_{\mathcal W(A)}\bigr).
\]

**[P]** La conversión puede filtrar detalles y conservar únicamente lo necesario para las tareas activas. No se asume una obligación de replicar todo el estado interior fuera de A.

### 8.4. Responsabilidad y autonomía

La autonomía no elimina las obligaciones. A sigue siendo responsable de cumplir la tarea que recibió o notificar una imposibilidad. Los módulos interiores pueden tomar decisiones locales dentro de los límites que A les asignó; no adquieren acceso directo al ámbito de la envolvente suprema.

### 8.5. Privacidad de estado, coste y límites

El encapsulamiento reduce comunicaciones, pero puede ocultar errores si no existen mecanismos de auditoría o verificación. **[P]** Los resultados deben poder acompañarse de evidencias de corrección o métricas de residuo cuando el problema lo permita. La madre superior puede solicitar una revisión sin requerir necesariamente la traza completa de todas las interacciones.

## 9. Ciclo de vida de las tareas y cooperación intranivel

### 9.1. Una tarea es un contrato, no solo un dato

Sea \(T=(\mathrm{id},P,\mathcal I,\mathcal O,\kappa,\mathcal B)\), donde \(P\) es el problema, \(\mathcal I\) la entrada, \(\mathcal O\) el tipo de salida esperado, \(\kappa\) el criterio de conclusión y \(\mathcal B\) el presupuesto o límites de ejecución. El contrato define **qué resultado se solicita** y **cómo reconocer que puede declararse terminado**, sin prescribir una única estrategia de cálculo.

Una esfera madre puede asignar subtareas a su mundo interior. Los módulos de este mundo pueden crear o utilizar coordinadoras regionales, buscar resultados, resolver conflictos y solicitar nuevas generaciones. La tarea de la madre solo se considera satisfecha cuando se cumple su criterio, no cuando algún descendiente anuncia unilateralmente éxito.

### 9.2. Secuencia normal del trabajo

```mermaid
sequenceDiagram
    participant P as Envolvente del mundo
    participant A as Módulo A
    participant WA as Mundo interior de A
    participant H as Hija regional H
    participant B as Módulo B
    participant WB as Mundo interior de B
    P->>A: TASK_ASSIGN / parte A
    P->>B: TASK_ASSIGN / parte B
    A->>WA: Delegación a Tier interior
    B->>WB: Delegación a Tier interior
    par Cálculo independiente
        WA-->>A: LOCAL_RESULT A
    and Cálculo independiente
        WB-->>B: LOCAL_RESULT B
    end
    A->>H: CONTRIBUTION A
    B->>H: CONTRIBUTION B
    H-->>A: REGIONAL_RESULT
    H-->>B: REGIONAL_RESULT
    Note over A,B: Revisiones opcionales o cooperación reiterada
    A-->>P: WORLD_RESULT / resultado consolidado
    B-->>P: WORLD_RESULT / resultado consolidado
    Note over P: Evalúa criterio global del mundo
```

El diagrama es un **camino válido**, no una secuencia obligatoria con dos reportes finales separados. Según el contrato, P puede requerir un resultado conjunto producido por H, por A o por un conjunto de participantes. En todos los casos, P no necesita recibir por defecto las operaciones internas de WA y WB.

### 9.3. Estados propuestos de la tarea [P]

| Estado | Interpretación | Transiciones normales |
|---|---|---|
| `CREATED` | Contrato registrado | `ASSIGNED`, `CANCELLED` |
| `ASSIGNED` | Responsable designado | `RUNNING`, `CANCELLED` |
| `RUNNING` | Cálculo o cooperación activa | `WAITING`, `VALIDATING`, `FAILED` |
| `WAITING` | Espera datos o recursos identificables | `RUNNING`, `FAILED`, `CANCELLED` |
| `VALIDATING` | Se revisa el criterio de conclusión | `COMPLETED`, `RUNNING`, `FAILED` |
| `COMPLETED` | Contrato satisfecho | Estado terminal de esta tarea |
| `FAILED` | No logró satisfacerse bajo límites actuales | Reintento nuevo o escalamiento |
| `CANCELLED` | Responsabilidad retirada válidamente | Estado terminal de esta tarea |

El módulo puede tener varias tareas simultáneas, cada una con estado independiente. La condición de `COMPLETED` no elimina su esfera ni lo desconecta automáticamente de sus hijas regionales.

### 9.4. Cooperación después de un cálculo interior terminado

**[A]** Que \(\mathcal W(A)\) produzca \(R_A\) no implica que la tarea de A en el mundo superior haya terminado. A puede necesitar \(R_B\) o una transformación coordinada por H. A no «reporta de inmediato a mamá» salvo que su contrato no requiera más cooperación.

Es útil diferenciar:

\[
R_A^{\mathrm{interior}} \neq R_A^{\mathrm{mundo\ superior}}\quad\text{en general}.
\]

El primero proviene del subsistema de A; el segundo constituye la contribución que A puede declarar después de colaborar en su mundo actual. Pueden coincidir, pero no son idénticos por definición.

### 9.5. Delegación profunda

Si un módulo de Tier 4 abre trabajo hasta Tier 100, los mundos intermedios no desaparecen. Cada esfera madre conserva el contrato de su mundo y es responsable de consolidar o escalar resultados; no existe una obligación de informar operaciones elementales a Tier 1. Esto no promete coste de comunicación \(O(1)\): la longitud de la cadena de responsabilidad y la cantidad de mensajes reales deben medirse.

### 9.6. Ejemplo mínimo: 1 + 1

Dos módulos A y B tienen, para una tarea ilustrativa, estados \(h_A=1\) y \(h_B=1\). Una hija regional H recibe ambos valores, aplica el operador de prueba \(F_H(a,b)=a+b\) y devuelve 2. **Este ejemplo valida mensajería y agregación**, no demuestra que H haya aprendido a sumar ni justifica crear tres módulos para esa operación. Su valor es ofrecer un caso trazable y verificable del circuito de cooperación.

## 10. Finalización, validación y propagación de resultados

### 10.1. El criterio pertenece a la tarea

No existe una regla universal de «esperar siempre a todas las esferas». Una madre puede necesitar las dieciséis contribuciones, un subconjunto suficiente, una verificación matemática o una respuesta aceptable bajo límites explícitos. El criterio \(\kappa_T\) determina cuándo la tarea puede pasar a `COMPLETED`:

\[
\operatorname{complete}_T(\mathbf R,\mathcal E,\mathcal B)=
\begin{cases}
1 & \text{si se satisfacen los requisitos del contrato},\\
0 & \text{en otro caso}.
\end{cases}
\]

\(\mathbf R\) representa resultados requeridos, \(\mathcal E\) evidencias o residuos y \(\mathcal B\) condiciones de ejecución. El operador es **[D]** en su forma general y debe definirse para cada clase de tarea.

### 10.2. Tres clases de salida

1. **Contribución local:** propuesta o cálculo producido por una unidad interna.
2. **Resultado regional:** información coordinada por una hija H entre participantes de su mundo.
3. **Resultado consolidado del mundo:** conclusión que la envolvente del mundo puede entregar a su propia madre.

Estos niveles no deben interpretarse como tamaños de datos necesariamente crecientes: un resultado consolidado puede ser mucho más pequeño que las evidencias parciales que lo sustentan.

### 10.3. Contrato de salida [P]

```text
Result {
  task_id          : identificador de tarea
  producer_id      : entidad responsable
  value            : respuesta / resultado
  status           : complete | partial | failed | cancelled
  validation       : criterio usado y evidencia disponible
  dependencies     : referencias a resultados previos requeridos
  revision         : versión reproducible del resultado
}
```

El informe puede contener un residuo verificable, una prueba formal o un certificado compacto cuando sea posible. Una puntuación heurística de confianza, si existe, no sustituye a una validación objetiva.

### 10.4. Consolidador del mundo

Definimos un operador de consolidación dependiente del problema:

\[
R_{\mathcal W(A)}=\mathcal A_A\bigl(\{R_i\},\{R_H\},T_A\bigr).
\]

El operador puede componer soluciones, resolver dependencias, validar consistencia o seleccionar una respuesta suficientemente buena. No se fija como suma, promedio o voto universal. Si no cumple \(\kappa_{T_A}\), el mundo permanece en trabajo, solicita revisión o comunica fallo.

### 10.5. Rol de la envolvente suprema

**[A]** La envolvente suprema es la entidad responsable de presentar la salida final del problema. No necesita ejecutar cada operación ni guardar todos los mensajes internos. Su salida depende del cumplimiento del contrato global, no de que el último mensaje de un descendiente contenga por sí mismo «toda la solución».

### 10.6. Evidencias y trazabilidad

**[P]** Cada resultado debe conservar referencias a sus dependencias relevantes y un identificador de versión, de modo que pueda verificarse sin publicar automáticamente toda la traza interior. Una eventual política de auditoría puede permitir solicitar detalles bajo autorización del responsable del mundo.

---

# Parte III — Crecimiento adaptativo y casos especiales

## 11. Crecimiento recursivo inteligente

### 11.1. Crecer no significa activar toda la geometría

**[A]** Los módulos pueden solicitar capacidad adicional, pero Trinity no instancia o activa obligatoriamente todas las esferas concebibles. Se diferencian:

- **Configuración geométrica admisible:** objetos que *podrían* construirse a partir de reglas dadas.
- **Estructura instanciada:** objetos efectivamente creados con identidad y geometría registradas.
- **Conjunto activo:** objetos que realizan trabajo computacional en un momento determinado.

La cantidad de módulos activos puede ser muy inferior a la de módulos existentes; el conjunto instanciado, a su vez, puede ser mucho menor que el conjunto potencialmente construible.

### 11.2. Dos acciones de expansión, con distinta semántica

**Generar una hija regional.** Partiendo de dos o más progenitoras compatibles del mismo mundo y Tier, se calcula una bola interior de su intersección. Se registra progenitura múltiple y pertenencia al contexto de cooperación.

**Desplegar un mundo interior.** Una esfera madre instancia o activa una colección de módulos de Tier siguiente, toda ella geométricamente contenida en la madre. Este proceso puede usar una semilla recursiva semejante a la configuración original, pero **[D]** su regla de selección, colocación y escala debe definirse y verificarse separadamente.

No se interpreta como crecimiento permitido el desplazamiento de esferas existentes, el cambio de sus radios o la expansión fuera de la región que autoriza el nacimiento.

### 11.3. Política de decisión [P]

Una petición de crecimiento incluye un motivo operativo (falta de capacidad, subproblema no resuelto, necesidad de coordinación), un contexto de mundo, candidatos de progenitoras y un presupuesto disponible. El gestor del mundo comprueba:

\[
\operatorname{crear}(H)=
\operatorname{solicitado}(H)
\land\operatorname{admisibleGeo}(H)
\land\operatorname{compatibleContexto}(H)
\land\operatorname{presupuestoDisponible}(H).
\]

Puede elegirse primero reutilizar una esfera existente; la prioridad entre reutilización y nacimiento es una política **[D]**. Ningún parámetro de coste inventado debe presentarse como aprendizaje demostrado.

### 11.4. Crecimiento profundamente recursivo

Sea \(b_d\) el número de módulos instanciados en una rama a profundidad \(d\). El coste potencial se multiplica si todos los módulos generan el mismo número de descendientes. Por ello, cada mundo debe admitir decisiones locales de no crecer, suspender trabajo o reutilizar capacidad. La recursión matemática puede estudiarse sin cota teórica, mientras que toda ejecución física tendrá memoria, tiempo y profundidad finitos.

### 11.5. Invariante de interioridad

Una nueva hija regional H debe satisfacer \(B_H\subseteq\bigcap_{i\in P(H)}B_i\). Si H forma parte de un mundo interior \(\mathcal W(A)\), además debe permanecer dentro de su envolvente A. Estas inclusiones pueden verificarse mediante desigualdades de distancia y radio; no son decisiones que deba aprender libremente un módulo.

### 11.6. Gestión de solicitudes concurrentes

Si A y B solicitan crear una hija regional a partir de las mismas progenitoras, podrían estar solicitando la misma entidad lógica. **[P]** El gestor utiliza una clave de intención `(world_id, conjunto_ordenado_de_progenitoras, finalidad, generación)` para detectar duplicados antes de crear nuevos módulos. **[D]** No se fija todavía si una misma intersección puede alojar varias hijas diferenciadas para distintas tareas; geométricamente es posible en algunos casos, pero requiere políticas adicionales.

### 11.7. Límites de crecimiento [P]

Los presupuestos pueden incluir número máximo de módulos activos, profundidad recursiva de implementación, límite de memoria, tiempo, mensajes pendientes y consumo de energía. Esos valores deben registrarse por mundo y propagarse con las tareas. La arquitectura admite que una tarea falle o escale si los recursos son insuficientes; no promete crecimiento ilimitado físicamente.

## 12. Evolución de las relaciones computacionales

### 12.1. Relaciones independientes de la genealogía

Sea \(P(H)=\{A,B,C\}\). Aunque A deje de participar, la hija H conserva su geometría y el registro genealógico completo. La red activa puede contener \((B,H)\) y \((C,H)\) sin contener \((A,H)\). No hay «orfandad» estructural: únicamente se suspende una relación operativa.

### 12.2. Estados propuestos de una relación [P]

- `AVAILABLE`: canal posible y autorizado, sin sesión activa.
- `ACTIVE`: contribuciones o solicitudes permitidas.
- `SUSPENDED`: intercambio temporalmente detenido.
- `CLOSED`: sesión finalizada; podría abrirse una nueva en el futuro.

Este estado pertenece a la **relación/tarea**, no al módulo completo. Un mismo H puede mantener un vínculo activo con B y suspendido con A.

### 12.3. Desvinculación selectiva

Al recibir `UNSUBSCRIBE(A,H,task_id)`, la coordinadora valida la solicitud y desactiva solo la participación A–H en el ámbito solicitado. No elimina H, no cambia \(P(H)\) y no desconecta a B y C. **[D]** Las contribuciones pendientes de A requieren una política de cancelación, expiración o finalización; no se descartan silenciosamente si eso comprometiera a otros participantes.

### 12.4. Persistencia del estado y reutilización

H puede conservar un estado regional útil tras una sesión, pero **no se presume una memoria persistente aprendida**. Deben separarse: caché de tarea, conocimiento generalizable, datos cedidos por una progenitora y referencias a resultados. Su ciclo de vida, permisos y reutilización son temas abiertos.

### 12.5. Comunicación persistente

Una cooperación estable puede permanecer activa entre tareas si existe contrato para ello. Ello no obliga a mantener ocupados continuamente a los módulos; un canal activo puede ser un vínculo disponible para eventos, sin ejecución permanente.

## 13. Comportamientos excepcionales y resolución de conflictos

La validez geométrica, la consistencia operacional y la corrección de la respuesta son criterios distintos. Un sistema puede tener todas sus esferas correctamente contenidas y, sin embargo, bloquearse o producir un resultado incorrecto.

### 13.1. Casos geométricos

| Caso | Riesgo | Comportamiento mínimo esperado |
|---|---|---|
| Intersección tangencial | No cabe hija de radio positivo | Rechazar nueva hija regional volumétrica |
| Intersección de tres progenitoras | La intersección de parejas no garantiza triple intersección | Verificar región común real de las tres |
| Progenitoras coincidentes | Duplicidad de geometría no implica misma identidad | Aplicar política de identidad y deduplicación explícita |
| Hija que sale de una progenitora | Violación de herencia interior | Rechazar nacimiento |
| Hija que excede el mundo envolvente | Ruptura de jerarquía | Rechazar nacimiento o reconsiderar candidato |
| Coprogenitora que es ancestro de la candidata | Ambigüedad de herencia/generación | Prohibir como nacimiento regional nuevo |
| Intersección útil entre mundos distintos | Contención espacial sin pertenencia común | No habilitar comunicación cruzada automáticamente |
| Intersección insuficiente para el radio candidato | Contención falsa | Reducir solo el radio **propuesto** de la nueva hija según regla; nunca alterar radios existentes |

### 13.2. Casos de comunicación y coordinación

| Caso | Riesgo | Regla de tratamiento propuesta |
|---|---|---|
| Dos mensajes contradictorios | Estado regional incoherente | Conservar versión y procedimiento de resolución; no sobrescribir a ciegas |
| A deja H, B y C continúan | Interrumpir trabajo ajeno | Suspender solo el vínculo A–H |
| Un mensaje se entrega dos veces | Aplicar dos veces una operación | Usar identificador único y deduplicación |
| Un participante nunca responde | Bloqueo indefinido | Tiempo límite o criterio de fallo definido por tarea |
| H recibe contribuciones de tareas diferentes | Mezcla de estados | Aislar por `task_id` y `correlation_id` |
| A termina su mundo interior, pero necesita a B | Reporte prematuro | Permitir cooperación intranivel antes del cierre |
| La madre pide toda la traza | Exposición y tráfico excesivos | Entregar primero resultado y evidencia; auditoría por excepción |
| La respuesta parcial basta | Espera innecesaria | Autorizar conclusión solo si el contrato admite suficiencia parcial |
| Un participante presenta resultado obsoleto | Contaminación de una revisión actual | Validar versión antes de integrar |

### 13.3. Dependencias circulares y bloqueo

Una genealogía acíclica **no** impide ciclos en la red de comunicación. A puede estar esperando a H, H a B y B a A. **[P]** Las tareas tienen identificadores de dependencia; los coordinadores detectan ciclos de espera o aplican límites de espera con recuperación. El algoritmo concreto queda **[D]**, pero no puede omitirse en una implementación concurrente.

### 13.4. Fallos locales y escalamiento

Un mundo que no pueda satisfacer una tarea bajo su presupuesto intenta medidas locales autorizadas: reutilizar un módulo, solicitar otra hija admisible, reiniciar una operación fallida o concluir con `FAILED`. Si necesita ayuda externa, remite un resumen del fallo a su madre inmediata. No difunde automáticamente la incidencia a la envolvente suprema.

### 13.5. Paradojas aparentes y su resolución

**«H está dentro de A, luego debe ser Tier 2».** Falso: H puede ser hija regional Tier 1 de A y B, perteneciente al mundo común que ambos comparten. La pertenencia contextual no equivale a inclusión de bolas.

**«A es progenitora de H, luego siempre puede controlarla».** Falso: progenitura geométrica no confiere control computacional exclusivo.

**«A terminó su submundo, luego su madre ya tiene la respuesta».** Falso: A podría necesitar cooperación con B en su Tier antes de entregar una conclusión.

**«Una esfera madre es también una progenitora geométrica de todos sus módulos».** Falso: la envolvente contiene un mundo sin haber generado cada miembro por una intersección con otra bola.

**«Más módulos implican más inteligencia».** No se sigue: el rendimiento requiere métricas, políticas efectivas y comparación con sistemas de referencia.

### 13.6. Prioridad de invariantes

Ante conflictos entre rendimiento y validez, la implementación debe priorizar: (i) contención geométrica y genealogía correcta; (ii) separación de mundos y autorización; (iii) integridad de estados y contratos; (iv) rendimiento. Una optimización nunca debe crear retroactivamente una progenitura falsa o entregar como validado un resultado sin cumplir su criterio.

---

# Parte IV — Formalización y verificación

## 14. Modelo matemático unificado

### 14.1. Universo estructural

Una formalización candidata de Trinity es:

\[
\boxed{\mathfrak T=(V,\Gamma,\mathsf P,\mathsf W,\mathsf E_t,\mathsf Q_t,\mathsf O,\mathsf K)}.
\]

Donde:

- \(V\): conjunto de módulos instanciados, incluyendo la envolvente suprema.
- \(\Gamma:V\to\mathbb R^3\times\mathbb R_{>0}\): geometría fija de cada módulo.
- \(\mathsf P\): relación de progenitura, preferiblemente representada por hiperaristas dirigidas \(P(H)\to H\).
- \(\mathsf W\): organización de mundos, sus envolventes y membresías.
- \(\mathsf E_t\): relaciones de comunicación disponibles o activas en el instante lógico \(t\).
- \(\mathsf Q_t\): estados computacionales, tareas y recursos de los módulos y sus relaciones.
- \(\mathsf O\): familia de operadores de procesamiento, coordinación, agregación y actualización.
- \(\mathsf K\): reglas de admisibilidad, contratos, presupuestos e invariantes de la arquitectura.

No se supone que \(V\) sea finito como construcción matemática potencial; toda **ejecución real** usa un subconjunto finito instanciado. No se presupone que \(\mathsf O\) contenga operadores cuánticos.

### 14.2. Mundo y función de anfitrión

Sea \(\mathscr W\) el conjunto de mundos; cada mundo \(W\in\mathscr W\) tiene una envolvente \(e(W)\in V\) y un conjunto de miembros \(V(W)\subseteq V\). Proponemos que cada módulo distinto de la raíz pertenezca de manera primaria a **un mundo anfitrión**:

\[
\mathrm{host}:V\setminus\{M_\star\}\rightarrow\mathscr W.
\]

Una hija regional compartida por A y B del mismo mundo pertenece a ese mundo; no se duplica como miembro primario de ambos mundos interiores. Su contención geométrica en A y B se registra mediante \(\mathsf P\), de manera independiente.

Los mundos mismos forman una estructura arborescente de responsabilidad: \(W(M)\) es mundo interior opcional de M, y su mundo superior es \(\mathrm{host}(M)\). **[P]** Se impide que un mundo sea su propio ancestro. La envolvente suprema tiene el mundo raíz.

### 14.3. Tier y generación

\[
\tau(M_\star)=0,\qquad \tau(M)=\tau(e(\mathrm{host}(M)))+1.
\]

Si A y B comparten mundo anfitrión, entonces \(\tau(A)=\tau(B)\). La hija regional H generada por ellos hereda **ese Tier contextual**, mientras que su generación \(g(H)\) aumenta conforme a la convención local. El Tier y la generación no deben confundirse con el radio geométrico.

### 14.4. Relaciones geométricas

Definimos el predicado de contención \(\operatorname{inside}(H,B_i)\) por:

\[
\operatorname{inside}(H,B_i)\iff
\|\mathbf c_H-\mathbf c_i\|+r_H\le r_i.
\]

Para una hija regional se requiere \(\bigwedge_{i\in P(H)}\operatorname{inside}(H,B_i)\). Para los módulos dentro de un mundo W se requiere \(\operatorname{inside}(M,e(W))\), salvo la envolvente misma. Los casos de superficie tangente se tratan como degenerados para el nacimiento de una hija de radio positivo.

### 14.5. Genealogía, jerarquía y comunicación como objetos distintos

El registro \(\mathsf P\) es inmutable tras el nacimiento. \(\mathsf W\) es la jerarquía organizativa. \(\mathsf E_t\) cambia con las tareas. En un modelo simple de comunicación:

\[
\mathsf E_t\subseteq\{(i,H,T):i\in P(H),\;\tau(i)=\tau(H),\;T\text{ tarea autorizada}\}.
\]

Esta relación modela el uso de una hija regional por una progenitora; la delegación entre la envolvente y sus módulos interiores se registra mediante una relación contractual distinta \(\mathsf D_t\), que puede considerarse parte de \(\mathsf Q_t\).

### 14.6. Estados y transiciones

Una ejecución es una secuencia de estados globales \(X_0,X_1,\ldots\) sobre la estructura instanciada, con transiciones:

\[
X_{t+1}=\mathcal T_{a_t}(X_t),
\]

siendo \(a_t\) una acción válida entre `assign`, `send`, `receive`, `integrate`, `validate`, `report`, `activate`, `instantiate`, `suspend` y `cancel`. Las precondiciones de cada operador deben verificarse antes de alterar el estado.

Las operaciones geométricas que **crean** una nueva bola extienden \(V\) y \(\Gamma\); no modifican \(\Gamma\) para los módulos existentes. Las operaciones de mensajes alteran \(\mathsf Q_t\) y \(\mathsf E_t\), no la genealogía.

### 14.7. Invariantes del núcleo

Denotamos por \(I_1,\ldots,I_{12}\) los requisitos mínimos propuestos:

1. **\(I_1\), identidad única.** Ningún par de módulos distintos comparte el mismo identificador.
2. **\(I_2\), geometría inmutable.** Centro y radio de una esfera existente no cambian durante la ejecución.
3. **\(I_3\), herencia interior.** Cada hija regional de progenitoras \(P\) está contenida en todas ellas.
4. **\(I_4\), contexto de nacimiento.** Progenitoras regionales comparten mundo y Tier; H se registra en ese mundo y Tier.
5. **\(I_5\), distinción de generaciones.** El nacimiento regional aumenta su generación local sin aumentar Tier por esa sola causa.
6. **\(I_6\), pertenencia primaria.** Todo módulo no raíz posee exactamente un mundo anfitrión.
7. **\(I_7\), interioridad de mundos.** Cada miembro de un mundo está geométricamente contenido en su envolvente.
8. **\(I_8\), ausencia de ciclos genealógicos.** Un módulo no puede ser su propio descendiente por progenitura.
9. **\(I_9\), separación de relaciones.** Desactivar comunicación no borra progenitura, identidad ni geometría.
10. **\(I_{10}\), aislamiento de desvinculación.** Desvincular a A de H no suspende por defecto los vínculos B–H o C–H.
11. **\(I_{11}\), responsabilidad de reporte.** El resultado entre mundos se entrega por la interfaz de la envolvente inmediata, salvo excepción futura formalizada.
12. **\(I_{12}\), finalización contractual.** Una tarea solo se declara concluida cuando su criterio aplicable ha sido satisfecho.

### 14.8. Propiedades deseadas, pero no garantizadas

Separadas de los invariantes, deseamos escalabilidad, ausencia de bloqueo, estabilidad de mensajes, reutilización útil de módulos, aprendizaje emergente y corrección de respuestas. **Son propiedades a demostrar o medir**, no axiomas que por sí mismos las produzcan.

### 14.9. Esbozo de algoritmo de creación [P]

```text
CREAR_HIJA_REGIONAL(mundo W, progenitoras P, solicitud S):
    exigir |P| >= 2
    exigir todo i en P pertenece a W
    exigir todas las progenitoras tienen el Tier de W
    exigir ninguna progenitora es ancestro de otra
    exigir permiso de creación y presupuesto disponible
    calcular intersección común Omega(P)
    si Omega(P) no tiene interior: rechazar
    seleccionar centro candidato c en el interior de Omega(P)
    delta := min_i (radio(i) - distancia(c, centro(i)))
    si delta <= 0: rechazar
    r := eta * delta  con 0 < eta < 1
    exigir bola(c,r) contenida en todas las progenitoras
    exigir bola(c,r) contenida en envolvente(W)
    detectar nacimiento duplicado conforme a política vigente
    crear nuevo módulo H con Tier de W y generación posterior
    registrar host(H) = W y P(H) = P
    dejar relaciones operativas inicialmente inactivas
    devolver H
```

Este algoritmo no define cómo elegir óptimamente \(\mathbf c\); un resultado concreto requiere ese subprocedimiento. Tampoco implementa la generación de la **semilla interior completa**, que tiene distintas precondiciones.

### 14.10. Operador abstracto de integración regional [P]

Sea \(S_H(t)\subseteq P(H)\) el conjunto de progenitoras activas en una tarea. Entonces:

\[
z_H(t+1)=F_H\left(z_H(t),\bigl\{m_{i\to H}(t):i\in S_H(t)\bigr\}\right).
\]

Para producir un resultado hacia un participante, H aplica un operador de salida \(Y_{H\to i}\) sujeto a sus permisos. No todos los módulos tienen que aportar simultáneamente; si el protocolo exige un quórum o un conjunto completo, debe indicarlo el contrato particular.

## 15. Escenarios operacionales y pruebas de consistencia

Estos escenarios no demuestran superioridad sobre otras arquitecturas. Son **pruebas de comportamiento** para comprobar si una implementación respeta el contrato de Trinity.

### 15.1. Escenario E01 — Suma cooperativa mínima

**Preparación.** Dos módulos A y B comparten un mundo y una hija regional válida H. A posee 1, B posee 1; H implementa provisionalmente una suma determinista.

**Secuencia.** A y B envían `CONTRIBUTION`; H calcula \(1+1=2\); H devuelve resultado; los participantes o la envolvente validan según el contrato.

**Esperado.** Resultado 2, sin creación adicional obligatoria y sin activar submundos innecesarios. **No** constituye prueba de aprendizaje.

### 15.2. Escenario E02 — Dieciséis módulos principales

**Preparación.** La envolvente suprema P contiene dieciséis módulos principales de Tier 1. Una tarea \(T\) se divide en dieciséis subproblemas relacionados. Las intersecciones regionales disponibles se registran de antemano.

**Secuencia.** Cada módulo trabaja localmente; algunos usan su mundo Tier 2, otros no; las cooperaciones necesarias se hacen por hijas regionales. Los resultados de los mundos interiores alimentan el procesamiento de sus módulos Tier 1. Una vez validadas las condiciones de \(T\), P presenta la solución.

**Esperado.** Trabajo selectivo y coordinación horizontal; P no recopila todos los mensajes internos. El número dieciséis no es rígido para otros problemas.

### 15.3. Escenario E03 — A termina antes que B

**Preparación.** A y B son Tier 1; existe H regional para ambos. A finaliza su submundo; B continúa calculando.

**Secuencia.** A conserva \(R_A^{\mathrm{interior}}\) y espera o colabora mediante H. Al llegar \(R_B^{\mathrm{interior}}\), H integra y responde. A y B actualizan resultados y solo entonces cumplen su contrato superior.

**Esperado.** No existe obligación de que A reporte prematuramente a P; la espera y cooperación no cambian geometría ni genealogía.

### 15.4. Escenario E04 — Tres progenitoras y retirada selectiva

**Preparación.** A, B, C comparten una región que admite H y \(P(H)=\{A,B,C\}\). Las tres mantienen comunicación activa con H.

**Secuencia.** A emite `UNSUBSCRIBE`; H aplica la suspensión A–H. B y C continúan su tarea y obtienen un resultado regional.

**Esperado.** La genealogía \(P(H)\) sigue completa; H y su geometría permanecen; los canales B–H y C–H no se destruyen.

### 15.5. Escenario E05 — Recursión hasta Tier profundo

**Preparación.** Una tarea de Tier 1 requiere delegar sucesivamente; una rama alcanzará de forma ilustrativa Tier 100.

**Secuencia.** La tarea baja mediante interfaces de mundo. En Tier 100 ocurre cooperación local y se obtiene un resultado; cada submundo consolida el contrato que le correspondía y entrega su salida al nivel inmediato superior. Los módulos de Tier 1 pueden cooperar regionalmente antes del reporte final.

**Esperado.** Ningún mensaje elemental de Tier 100 llega por defecto a la envolvente suprema. El coste de ejecutar cien niveles sigue siendo medible y puede ser alto.

### 15.6. Escenario E06 — Solicitud geométricamente imposible

**Preparación.** Dos bolas solo son tangentes o tienen intersección sin volumen interior.

**Secuencia.** Se solicita una hija regional de radio positivo.

**Esperado.** Rechazo explícito y sin alteración de progenitoras. El sistema puede informar la falta de una ruta geométrica autorizada; no crea una esfera ficticia para completar la tarea.

### 15.7. Escenario E07 — Genealogía no implica privilegio

**Preparación.** A es progenitora de H y H coordina también a B.

**Secuencia.** A solicita datos privados de B a H sin una autorización establecida.

**Esperado.** Rechazo o filtrado según el contrato. La relación genealógica no confiere propiedad exclusiva del estado regional.

### 15.8. Escenario E08 — Resultado parcial y criterio de cierre

**Preparación.** Una madre tiene dieciséis subtareas; su contrato admite terminar cuando se obtiene una solución certificada, aun si algunos cálculos auxiliares siguen abiertos.

**Secuencia.** Doce módulos generan resultados suficientes y se verifica \(\kappa_T=1\). Los otros cuatro reciben cancelación o quedan sin uso conforme a la política de tarea.

**Esperado.** La madre puede cerrar su contrato **solo porque el criterio lo autoriza**; no porque doce de dieciséis representen un umbral universal de éxito.

### 15.9. Escenario E09 — Fallo regional recuperable

**Preparación.** H recibe contribuciones incompatibles de A y B. Existe una política de revisión local.

**Secuencia.** H identifica la incompatibilidad, solicita correcciones y reevalúa. Si no consigue una salida válida, informa a su responsable de mundo.

**Esperado.** No produce una respuesta arbitraria ni escapa de su ámbito difundiendo todo el historial a la raíz.

### 15.10. Escenario E10 — Recuperación tras mensaje duplicado

**Preparación.** H ya procesó `message_id=77`; la infraestructura reenvía el mismo mensaje.

**Secuencia.** H detecta duplicidad.

**Esperado.** La operación no se aplica una segunda vez cuando tenga efectos no idempotentes; el estado y los resultados se mantienen consistentes.

### 15.11. Métricas mínimas de laboratorio

| Clase | Métrica | Interpretación |
|---|---|---|
| Correctitud | Proporción de contratos satisfechos | Calidad de solución bajo criterios definidos |
| Numérica | Error o residuo verificable | Desviación respecto a condiciones matemáticas |
| Eficiencia | Tiempo, trabajo total, mensajes | Coste de coordinación y procesamiento |
| Recursos | Máximo de módulos activos y memoria | Efecto del crecimiento selectivo |
| Estructura | Violaciones de contención o genealogía | Incumplimiento de invariantes |
| Resiliencia | Recuperaciones y bloqueos | Robustez de ejecución |
| Escalabilidad | Coste al aumentar módulos/Tiers | Viabilidad en problemas mayores |

**Comparación obligatoria en investigación empírica.** Una implementación de Trinity debe confrontarse con arquitecturas equivalentes en recursos: grafo convencional, descomposición de dominios estándar y/o arquitectura jerárquica clásica pertinente. La ventaja geométrica es una hipótesis, no una conclusión.

## 16. Límites, hipótesis y trabajo futuro

### 16.1. Hipótesis de trabajo

**H1.** Una política de activación selectiva puede reducir el trabajo frente a instanciar todos los módulos potenciales para cada tarea.

**H2.** La coordinación regional mediante intersecciones puede ofrecer representaciones útiles de cooperación entre varios módulos, comparables con formulaciones de hipergrafos y relaciones de orden superior.

**H3.** La separación entre mundos, cooperación intranivel y consolidación superior puede facilitar encapsulamiento y escalabilidad en algunos tipos de problemas.

**H4.** La organización recursiva puede permitir estrategias de resolución multiescala; su eficacia dependerá de los operadores, el problema y el coste de comunicación.

Estas hipótesis **no están verificadas**. Para evaluarlas se requieren implementaciones, controles comparables y métricas reproducibles.

### 16.2. Líneas de investigación propuestas

**Matemática geométrica.** Probar existencia y viabilidad de hijas comunes para varias progenitoras; comparar elecciones de centro interior, holgura y estrategias de contención; caracterizar configuraciones repetidas y coincidencias geométricas.

**Topología combinatoria.** Estudiar el complejo de intersecciones, las relaciones entre pares y las intersecciones de orden superior, así como su evolución al instanciar nuevos módulos.

**Operadores y mensajería.** Definir una familia tipada de operaciones regionales; establecer propiedades de composición, idempotencia, determinismo y tolerancia a fallos donde corresponda.

**Resolución numérica.** Explorar métodos de descomposición de dominios, Schwarz y particiones de la unidad como primeros problemas cuantificables; una ecuación de Poisson con solución de referencia puede servir de control.

**Aprendizaje.** Investigar especialización emergente, selección aprendida de coordinadoras y políticas adaptativas de activación. No debe presumirse que la sola geometría produzca aprendizaje.

**Estados funcionales.** Evaluar representación de campos o armónicos esféricos por módulo; definir matemáticamente los operadores que transfieren información sobre regiones compartidas.

### 16.3. Formulación cuántica: límite explícito

El paralelismo independiente de múltiples módulos es un mecanismo **clásico** de concurrencia o ejecución distribuida. No es, por sí solo, paralelismo cuántico. Una línea cuántica futura necesitaría especificar espacios de Hilbert, estados físicos, canales cuánticos admisibles, operaciones unitarias o mapas completamente positivos y preservadores de traza cuando corresponda, además de las limitaciones de medición y no clonación. La arquitectura actual no demuestra aceleración cuántica ni que sus esferas sean qubits.

### 16.4. Condiciones para hablar de contribución científica

Una contribución requiere al menos alguna de estas evidencias: (a) teorema nuevo o caracterización matemática no trivial de la familia geométrica; (b) operador bien definido con propiedades verificadas; (c) algoritmo reproducible cuya ventaja se sostenga frente a alternativas comparables; o (d) un resultado negativo claramente explicado que delimite la utilidad de la arquitectura.

### 16.5. Siguiente etapa recomendada

**Primero:** cerrar la ontología estructural y ejecutar las pruebas E01–E10 con operadores sencillos. **Segundo:** implementar una topología pequeña con una hija regional de tres progenitoras y al menos dos Tiers. **Tercero:** elegir un problema matemático verificable y comparar costes. **Después:** explorar aprendizaje, campos y restricciones cuánticas sin alterar retroactivamente las reglas geométricas acordadas.

---

# Anexos

## Anexo A. Glosario técnico

| Término | Definición utilizada en este documento |
|---|---|
| **Bola** | Región sólida de \(\mathbb R^3\) delimitada por una superficie esférica. |
| **Esfera / módulo** | Entidad computacional con identidad y geometría vinculada a una bola. La palabra «esfera» es contextual. |
| **Superficie esférica** | Frontera bidimensional de una bola, útil para representar campos o mallas. |
| **Mundo** | Contexto computacional organizado dentro de una envolvente, con miembros, estados, tareas y reglas locales. |
| **Madre envolvente** | Módulo que delimita un mundo interior y funciona como interfaz de responsabilidad de ese mundo. |
| **Envolvente suprema** | Raíz del sistema; recibe la responsabilidad del problema global y presenta su resultado. |
| **Progenitora geométrica** | Bola que participa, junto con otras, en la intersección que permite crear una hija regional. |
| **Hija regional** | Bola/módulo generado dentro de una intersección común; puede coordinar información entre progenitoras. |
| **Tier** | Profundidad contextual del mundo al que pertenece un módulo, no su posición cronológica. |
| **Generación** | Índice genealógico local que crece con sucesivos nacimientos regionales. |
| **Progenitura múltiple** | Una hija creada por la intersección de dos o más progenitoras. |
| **Relación horizontal** | Cooperación entre módulos pertenecientes al mismo mundo y Tier, normalmente mediada por hijas regionales. |
| **Relación vertical** | Delegación desde una madre hacia su mundo y retorno de resultados consolidados mediante esa interfaz. |
| **Contención geométrica** | Inclusión de una bola en otra; no implica pertenencia al mundo interior de la contenedora. |
| **Pertenencia contextual** | Registro del mundo anfitrión en el que opera un módulo. |
| **Estado regional** | Información coordinada por una hija regional para sus participantes autorizados. |
| **Estado global de mundo** | Resumen o representación agregada del trabajo del subsistema administrado por una envolvente. |
| **Resultado interior** | Salida del mundo que administra un módulo. Puede requerir cooperación horizontal antes de ser reportable. |
| **Resultado consolidado** | Salida que cumple el contrato del mundo o tarea al que debe responder. |
| **Contrato de tarea** | Especificación de objetivo, entradas, resultado esperado, recursos y criterio de conclusión. |
| **Comunicación activa** | Relación operativa habilitada para una tarea; puede suspenderse independientemente de la genealogía. |
| **Desvinculación** | Suspensión de la relación operativa entre un participante y una hija regional sin destruir la entidad. |
| **Admisibilidad geométrica** | Satisfacción demostrable de condiciones de intersección y contención antes de crear una hija. |
| **Crecimiento interior** | Incorporación de nuevos módulos contenidos en la región geométrica autorizada, sin transformar los ya existentes. |

## Anexo B. Catálogo normativo de reglas

Para mantener referencias estables, se utilizarán identificadores por dominio. Las marcas **[A]** y **[P]** distinguen un acuerdo de sesión de la manera propuesta de hacerlo comprobable. Los números son identificadores permanentes de esta versión; no requieren conservar la numeración informal de conversaciones anteriores.

| ID | Regla resumida | Estado | Sección principal |
|---|---|---|---|
| `GEO-01` | Cada módulo tiene centro y radio positivos determinados al crearse | [A] | 2 |
| `GEO-02` | No se alteran centro ni radio de esferas existentes | [A] | 2, 11 |
| `GEO-03` | Toda hija regional está contenida en todas sus progenitoras | [A] | 2 |
| `GEO-04` | La intersección debe admitir una bola de radio positivo | [A] | 2, 13 |
| `GEO-05` | Construcción candidata para múltiples progenitoras mediante centro interior y holgura | [P] | 2 |
| `MOD-01` | Un módulo tiene identidad y estado propios | [A] | 3 |
| `MOD-02` | La función computacional no está fijada universalmente por el tipo de esfera | [A] | 3 |
| `TIER-01` | Tier expresa profundidad de mundo, distinta de generación | [A] | 4 |
| `TIER-02` | La hija regional permanece en el Tier de las progenitoras del mismo mundo | [A] | 4 |
| `TIER-03` | Un módulo puede ser miembro exterior y madre envolvente interior a la vez | [A] | 4 |
| `TIER-04` | La envolvente suprema presenta el resultado global | [A] | 4, 10 |
| `GEN-01` | La progenitura geométrica se conserva tras el nacimiento | [A] | 5 |
| `GEN-02` | Una hija regional puede tener múltiples progenitoras | [A] | 5 |
| `GEN-03` | Se prohíbe crear nueva hija regional con una progenitora y su ancestro directo | [A] | 5 |
| `GEN-04` | El índice de generación local aumenta con la descendencia regional | [P] | 4, 5 |
| `REG-01` | La hija regional puede coordinar cooperación entre sus progenitoras | [A] | 6 |
| `REG-02` | La hija regional no pertenece en exclusiva a una progenitora | [A] | 6 |
| `REG-03` | La geometría no activa automáticamente comunicación ni entrega propiedad de datos | [A] | 6 |
| `COM-01` | La cooperación horizontal ordinaria utiliza hijas regionales | [A] | 7 |
| `COM-02` | Cada mundo informa resultados por medio de su propia envolvente | [A] | 7–10 |
| `COM-03` | Un módulo puede cooperar horizontalmente antes de reportar a su madre | [A] | 7, 9 |
| `COM-04` | Se transmiten resultados relevantes, no todas las operaciones internas | [A] | 7, 8 |
| `COM-05` | Los mensajes llevan identidad, tarea, contexto y versión | [P] | 7 |
| `OPS-01` | El cierre de una tarea depende de su criterio de conclusión | [A] | 9, 10 |
| `OPS-02` | Una madre puede delegar y coordinar sin ejecutar todo el cálculo | [A] | 8–10 |
| `GROW-01` | No es obligatorio activar ni instanciar todas las esferas posibles | [A] | 11 |
| `GROW-02` | Toda generación solicitada pasa validación geométrica y de recursos | [P] | 11 |
| `GROW-03` | El mundo interior se despliega dentro de la esfera que lo envuelve | [A] | 4, 11 |
| `LIFE-01` | Una progenitora puede suspender su colaboración con una hija regional | [A] | 12 |
| `LIFE-02` | Esa suspensión no afecta automáticamente a otras progenitoras | [A] | 12 |
| `LIFE-03` | La suspensión no borra el registro de progenitura | [A] | 12 |
| `SAFE-01` | No se reporta un resultado como validado si no satisface el criterio definido | [P] | 10, 13 |
| `SAFE-02` | La ejecución preserva pertenencia de mundos y ausencia de ciclos genealógicos | [P] | 13, 14 |
| `SAFE-03` | Las tareas concurrentes se separan por identidad y versión | [P] | 7, 13 |

**Advertencia interpretativa.** Una marca [A] declara que el principio conceptual fue acordado en la sesión; no significa que su formulación deba entenderse como teorema matemático demostrado. Las propiedades que requieren demostración se señalan además con [V] cuando corresponda.

## Anexo C. Matriz de verificación y criterios de aceptación

### C.1. Cobertura de los invariantes

| Invariante | Pruebas recomendadas | Condición mínima observable |
|---|---|---|
| \(I_1\) identidad única | E02, E04 | No se duplican identificadores |
| \(I_2\) geometría inmutable | E04, E06 | Progenitoras con geometría original intacta |
| \(I_3\) herencia interior | E04, E06 | Toda hija cumple la desigualdad de contención |
| \(I_4\) contexto de nacimiento | E02, E04 | H aparece en el mundo de sus progenitoras |
| \(I_5\) generación independiente | E04 | H conserva Tier, aumenta generación local |
| \(I_6\) pertenencia primaria | E02, E05 | Cada módulo no raíz tiene un anfitrión único |
| \(I_7\) mundos contenidos | E02, E05 | Todas las bolas de cada mundo caben en envolvente |
| \(I_8\) genealogía acíclica | E04 y prueba negativa | No se aceptan relaciones ancestrales circulares |
| \(I_9\) separación de relaciones | E04 | Suspensión no borra identidad ni progenitura |
| \(I_{10}\) desvinculación aislada | E04 | B y C continúan tras salida de A |
| \(I_{11}\) cadena de reporte | E03, E05 | Ningún nivel profundo reporta a la raíz por defecto |
| \(I_{12}\) cierre contractual | E01, E08, E09 | Solo se cierra una tarea validada |

### C.2. Pruebas negativas obligatorias

La implementación debe rechazar, sin mutaciones parciales, los intentos de crear hijas con radio no positivo, fuera de una progenitora, a partir de progenitoras de mundos incompatibles o mezclando una esfera con su ancestro directo para un nuevo nacimiento regional. Asimismo, no debe tratar un mero solapamiento geométrico como autorización automática para leer estados privados.

### C.3. Propiedades de interés no normativas

Escalabilidad, concurrencia útil, latencia aceptable, ahorro de recursos y posible especialización emergente se registrarán mediante experimentos comparativos. No deben convertirse en pruebas unitarias de «existencia» del comportamiento sin un algoritmo concreto que permita medirlas.

### C.4. Pseudocódigo mínimo de una tarea por mundo

```text
EJECUTAR_TAREA_MUNDO(A, tarea):
    validar contrato y límites del mundo de A
    elegir módulos activos y descomposición inicial permitida
    mientras no se satisfaga criterio(tarea):
        procesar subproblemas locales en módulos disponibles
        si se necesita capacidad: solicitar recursos interiores admisibles
        si se necesita cooperación: usar hijas regionales autorizadas
        recolectar resultados regionales o interiores relevantes
        resolver inconsistencias según política de tarea
        si no existe progreso viable: reportar fallo al responsable inmediato
    consolidar resultado del mundo A
    entregar LOCAL_RESULT a A
    A puede cooperar con pares de su Tier antes de reportar hacia arriba
```

Este pseudocódigo expresa el **flujo permitido**; un planificador real necesitará definir eventos asíncronos, criterios de progreso, detección de bloqueo y manejo de cancelaciones.

## Anexo D. Fuentes, antecedentes y trazabilidad

### D.1. Material empleado como base directa

1. **«Especificación y Formalización Matemática: Estructura de Esferas Cartesianas de la Vida en 3D»**, versión 2.0, 17 de octubre de 2026. Se utilizaron sus definiciones de retícula local, instancias de esferas, radios, rotaciones y condiciones de la configuración visual como referencia geométrica. El presente documento no lo sustituye.
2. **Trinity, propuesta geométrica previa, sección 8.3, «Ejemplo geométrico de primera generación interior»**, proporcionada mediante captura durante la sesión. Fundamenta el ejemplo \(r_1=r_2=1\), \(d=1\), \(\eta=1/2\), \(r_H=1/4\) y la interpretación de la hija como bola contenida en la lente compartida. No se dispone aquí de la demostración completa de la Proposición 8.1 citada en la figura; no se le atribuyen resultados adicionales.
3. **Sesión conceptual de Trinity Neural Geometry del 17 de octubre de 2026.** Fuente de los acuerdos de arquitectura sobre Tiers, mundos, progenitura múltiple, coordinación por hijas regionales, desvinculación, delegación, crecimiento interior y entrega jerárquica de resultados.

### D.2. Antecedentes disciplinares, no validación de Trinity

Las analogías con métodos de Schwarz y descomposición de dominios, particiones de la unidad, sistemas de actores, computación distribuida, hipergrafos y redes neuronales geométricas orientan líneas futuras. Su sola existencia **no** valida la eficiencia de Trinity ni demuestra novedad de un mecanismo. Una revisión formal del estado del arte deberá identificar artículos exactos, condiciones, resultados y baselines antes de formular afirmaciones de prioridad científica.

### D.3. Jerarquía de evidencias

Se conservará el siguiente orden: **acuerdo de diseño → definición formal → prueba matemática o verificación de invariantes → experimento reproducible → afirmación de utilidad**. La ausencia de una etapa debe quedar declarada; el documento no debe colapsarlas en una sola conclusión.

## Anexo E. Cuestiones abiertas y control de cambios

### E.1. Decisiones pendientes para la versión 0.2

| Código | Pregunta | Por qué importa |
|---|---|---|
| `OPEN-01` | ¿Cómo se elige el centro de una hija para tres o más progenitoras? | Admisibilidad y rendimiento geométrico |
| `OPEN-02` | ¿Qué semilla interior y factores de escala se admiten para desplegar un mundo? | Implementar Tiers sin violar la contención |
| `OPEN-03` | ¿Puede haber varias hijas regionales con las mismas progenitoras? | Identidad, capacidad y coste |
| `OPEN-04` | ¿Qué ruta se permite entre módulos sin una intersección regional directa? | Conectividad y completitud de tareas |
| `OPEN-05` | ¿Qué estado persiste tras terminar una tarea o desvincularse una progenitora? | Memoria y permisos |
| `OPEN-06` | ¿Cómo se estiman necesidad de crecimiento y beneficio de nuevos módulos? | Evitar expansión improductiva |
| `OPEN-07` | ¿Cuál es el protocolo de concurrencia y consistencia de mensajes? | Evitar pérdidas, bloqueos y resultados obsoletos |
| `OPEN-08` | ¿Qué tipos de estado y operadores matemáticos deben admitirse en el núcleo? | Formalización computacional tipada |
| `OPEN-09` | ¿Cómo se certifica el resultado de una tarea arbitraria? | Criterio de finalización seguro |
| `OPEN-10` | ¿Qué capacidades del subsistema pueden aprenderse en lugar de programarse? | Especialización emergente y evaluación |
| `OPEN-11` | ¿Cuáles son las cotas geométricas y duplicidades reales de la semilla de 259 instancias? | Compatibilidad entre visualización y estructura matemática |
| `OPEN-12` | ¿Qué propiedades cuánticas, si alguna, son relevantes para un operador definido sobre Trinity? | Evitar extrapolaciones no justificadas |

### E.2. Control de cambios

| Versión | Fecha | Contenido |
|---|---|---|
| **0.1** | 17-10-2026 | Primera organización integral de comportamientos: mundos interiores, jerarquía Tier/generación, hijas regionales, mensajería, crecimiento, desvinculación e invariantes. |

### E.3. Criterio de revisión de futuras versiones

Una nueva versión deberá identificar: la regla que cambia, su justificación, ejemplos afectados, invariantes que permanecen, nuevos casos especiales, y compatibilidad con la geometría original. Un cambio experimental de implementación no constituye por sí mismo una modificación del núcleo de Trinity.

---

## Cierre

Trinity, en esta especificación, no se reduce a una agrupación visual de esferas ni a una red de nodos con conexiones binarias. Es una **propuesta de arquitectura computacional modular y recursiva** en la que geometría, genealogía, pertenencia a mundos y actividad de comunicación se modelan por separado. Los módulos resuelven problemas en subsistemas interiores, pueden cooperar con sus pares a través de hijas regionales y reportan soluciones consolidadas por una cadena de responsabilidad cuyo punto superior es la envolvente suprema.

La condición fundamental para avanzar ya no es agregar complejidad geométrica indiscriminada. Es demostrar que estas reglas pueden implementarse sin contradicciones, que sus operadores son precisos y que sus decisiones de comunicación y crecimiento producen beneficios medibles para clases concretas de problemas.

**Fin de la especificación de comportamiento y organización computacional recursiva, v0.1.**
