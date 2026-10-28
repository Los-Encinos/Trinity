"""Reproduce the editorial edition and analytical figures; does not run Trinity."""
from pathlib import Path
import re, json, math, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Rectangle, Arc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIG = HERE / 'figuras'
FIG.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial'],
    'font.size':10,'text.color':'black','axes.labelcolor':'black',
    'axes.edgecolor':'black','xtick.color':'black','ytick.color':'black',
    'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none',
    'pdf.fonttype':42,'savefig.facecolor':'white'})

def save(fig, name):
    for ext in ('pdf','svg','png'):
        fig.savefig(FIG / f'{name}.{ext}', dpi=220, bbox_inches='tight', pad_inches=.08)
    plt.close(fig)

def canvas(h):
    fig, ax = plt.subplots(figsize=(6.3,h))
    ax.set_xlim(0,10); ax.set_ylim(0,h*1.5); ax.axis('off')
    return fig,ax

def box(ax,x,y,w,h,title,body=''):
    ax.add_patch(Rectangle((x,y),w,h,fill=False,lw=.9))
    ax.text(x+.17,y+h-.22,title,va='top',weight='bold',fontsize=10)
    if body: ax.text(x+.17,y+.17,body,va='bottom',fontsize=9.5,linespacing=1.35)

def arrow(ax,a,b,style='-',rad=0):
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',lw=1,
        linestyle=style,color='black',connectionstyle=f'arc3,rad={rad}'))

# 1. Architectural contracts, with observation outside the coherent evolution.
fig,ax=canvas(4.7)
box(ax,.1,5.45,4.1,1.35,'1. Geometría fija','Esferas, marcos y Tiers\nEnlaces válidos')
box(ax,5.4,5.45,4.5,1.35,'2. Puertos y operaciones','Regiones → referencias\nPermutación reversible')
arrow(ax,(4.2,6.1),(5.4,6.1))
box(ax,.1,3.15,4.1,1.35,'3. Preparación','Entrada x → estado inicial\nControles explícitos')
box(ax,5.4,3.15,4.5,1.35,'4. Evolución coherente','Mezcla C → desplazamiento S\nRepetir sin medición intermedia')
arrow(ax,(7.65,5.45),(7.65,4.5)); arrow(ax,(4.2,3.85),(5.4,3.85))
box(ax,.1,.85,4.1,1.35,'6. Optimización clásica','Objetivo y gradientes\nActualización de θ')
box(ax,5.4,.85,4.5,1.35,'5. Lectura final','Mediciones repetidas\nEstimación de probabilidades')
arrow(ax,(7.65,3.15),(7.65,2.2)); arrow(ax,(5.4,1.5),(4.2,1.5))
arrow(ax,(2.15,2.2),(2.15,3.15)); ax.text(2.3,2.65,'nueva ejecución',fontsize=9)
ax.text(5.4,.15,'Visor: amplitudes del simulador o estimaciones de medición.',fontsize=9)
save(fig,'01_arquitectura')

# 2. Spherical local directions, schematic only (not a frozen Trinity geometry).
fig,ax=canvas(3.5); ax.set_aspect('equal')
for x,label in [(1.9,'Esfera i'),(8,'Esfera j')]:
    ax.add_patch(Circle((x,2.8),1.45,fill=False,lw=1.1))
    ax.add_patch(Ellipse((x,2.8),2.9,.7,fill=False,lw=.7,ls='--'))
    ax.text(x,4.55,label,ha='center',weight='bold')
    ax.plot(x,2.8,'ko',ms=3)
    ax.text(x,2.05,'centro',ha='center',va='center',fontsize=9)
arrow(ax,(1.9,2.8),(2.94,3.81)); ax.plot(2.94,3.81,'ko',ms=5)
ax.text(2.3,3.1,'u',fontsize=11)
ax.add_patch(Arc((1.9,2.8),2.9,2.9,theta1=24,theta2=64,lw=4))
ax.text(.2,1,'Región k en marco local',fontsize=9)
arrow(ax,(.9,1.3),(2.75,3.85),rad=-.4)
ax.plot(6.79,3.6,'ko',ms=5); arrow(ax,(8,2.8),(6.79,3.6))
ax.text(7.4,3.35,'v',fontsize=11)
arrow(ax,(3.12,3.9),(6.68,3.72),rad=-.1)
ax.text(4.9,4.35,'Referencia y operación',ha='center',fontsize=9.5)
ax.text(5,2.2,'(i, k, c) ↔ (j, k′, c′)',ha='center',fontsize=11)
ax.text(5,.35,'El enlace se admite por contrato; la flecha no presupone un rayo físico.',ha='center',fontsize=9)
save(fig,'02_referencia_direccional')

# 3. Distinguish global mass from conditional concentration.
joint=np.array([[.36,.04],[.15,.15],[.05,.15],[.02,.08]])
occ=joint.sum(axis=1); cond=joint/occ[:,None]
fig,axs=plt.subplots(1,3,figsize=(6.45,2.9))
for ax,data,title in zip(axs,[occ,joint[:,0],cond[:,0]],
        ['Ocupación P(i)','Masa conjunta P(i, 0)','Condicional P(0 | i)']):
    ax.bar(np.arange(4),data,color='white',edgecolor='black',width=.65,
           hatch='//' if 'Condicional' in title else None)
    for j,val in enumerate(data): ax.text(j,val+.025,f'{val:.2f}',ha='center',fontsize=9)
    ax.set_xticks(range(4),['A','B','C','D']); ax.set_ylim(0,1.06)
    ax.set_title(title,fontsize=10,pad=14); ax.set_xlabel('Esfera')
axs[0].set_ylabel('Probabilidad'); fig.tight_layout(w_pad=1.1)
save(fig,'03_ocupacion_concentracion')

# 4. Recombination with two output ports.
fig,ax=canvas(3.5)
nodes={'A':(.7,2.6),'B':(3,4.1),'C':(3,1.1),'R':(6.5,2.6),'D':(9.1,4.1),'E':(9.1,1.1)}
for a,b in [('A','B'),('A','C'),('B','R'),('C','R'),('R','D'),('R','E')]:
    p=np.array(nodes[a]); q=np.array(nodes[b]); v=(q-p)/np.linalg.norm(q-p)
    # Intersect the ray with each actual container, then leave a visible gap.
    def boundary_distance(name, direction):
        if name=='R':
            return min(.5/abs(direction[0]) if direction[0] else np.inf,
                       .45/abs(direction[1]) if direction[1] else np.inf)
        return .34
    gap=.12
    arrow(ax,p+(boundary_distance(a,v)+gap)*v,
          q-(boundary_distance(b,v)+gap)*v)
for name,(x,y) in nodes.items():
    if name=='R':
        ax.add_patch(Rectangle((x-.5,y-.45),1,.9,fill=False)); label='H'
    else: ax.add_patch(Circle((x,y),.34,fill=False)); label=name
    ax.text(x,y,label,ha='center',va='center',fontsize=11)
ax.text(3.6,4.5,'amplitud 1/√2',fontsize=9)
ax.text(3.6,.6,'amplitud exp(iφ)/√2',fontsize=9)
ax.text(6.5,1.55,'recombinador\nunitario',ha='center',fontsize=9)
ax.text(.2,.05,'D y E son puertos ortogonales; pueden pertenecer al mismo módulo.',fontsize=9)
save(fig,'04_interferometro')

phi=np.linspace(0,2*np.pi,401)
pd=np.cos(phi/2)**2; pe=np.sin(phi/2)**2
fig,axs=plt.subplots(2,1,figsize=(6.45,4.5),sharex=True)
axs[0].plot(phi,pd,'k-',label='P(D)',lw=1.7)
axs[0].plot(phi,pe,'k--',label='P(E)',lw=1.4)
axs[0].legend(frameon=False,ncol=2,loc='upper right',bbox_to_anchor=(1,1.22))
axs[0].set_title('A. Rutas indistinguibles: interferencia completa',loc='left',fontsize=10,pad=17)
for eta,ls in [(1,'-'),(.5,'--'),(0,':')]:
    axs[1].plot(phi,.5*(1+eta*np.cos(phi)),color='black',ls=ls,lw=1.5,label=f'η = {eta:g}')
axs[1].set_title('B. Distinción de caminos',loc='left',fontsize=10,pad=12)
axs[1].legend(frameon=False,ncol=3,loc='upper right',bbox_to_anchor=(1,1.22))
for ax in axs:
    ax.set_ylim(-.03,1.06); ax.set_ylabel('Probabilidad'); ax.set_yticks([0,.5,1]); ax.set_xlim(0,2*np.pi)
axs[1].set_xticks([0,np.pi/2,np.pi,3*np.pi/2,2*np.pi],['0','π/2','π','3π/2','2π'])
axs[1].set_xlabel('Fase relativa φ (radianes)')
fig.tight_layout(h_pad=1.5); save(fig,'05_interferencia_visibilidad')
with (FIG/'interferencia_analitica.csv').open('w',newline='',encoding='utf-8') as f:
    wr=csv.writer(f);wr.writerow(['phi_rad','P_D_eta_1','P_E_eta_1','P_D_eta_0_5','P_D_eta_0'])
    wr.writerows(zip(phi,pd,pe,.5*(1+.5*np.cos(phi)),np.full_like(phi,.5)))

# 6. Complementary views: fixed latitude, then phase around that latitude.
fig,axs=plt.subplots(1,2,figsize=(6.45,3.9))
fig.subplots_adjust(left=.025,right=.975,bottom=.24,top=.88,wspace=.13)
for ax in axs:
    ax.set_aspect('equal',adjustable='box')
    ax.set_xlim(-1.38,1.38); ax.set_ylim(-1.35,1.35); ax.axis('off')
ax=axs[0]
elevation=np.deg2rad(18)
def project_bloch(x,y,z):
    # Orthographic projection preserves the circular silhouette of a sphere.
    return x, z*np.cos(elevation)-y*np.sin(elevation)
t=np.linspace(0,2*np.pi,150)
ax.add_patch(Circle((0,0),1,fill=False,lw=1.0))
# A single equator supplies depth without a grid that hides the highlighted ring.
ax.plot(*project_bloch(np.cos(t),np.sin(t),np.zeros_like(t)),'k--',lw=.6)
arrow(ax,(0,-1.03),(0,1.10))
ax.text(.10,1.04,'z',fontsize=10)
z=.34;r=math.sqrt(1-z*z)
ax.plot(*project_bloch(r*np.cos(t),r*np.sin(t),np.full_like(t,z)),'k-',lw=1.7)
for ph,filled in [(0,True),(np.pi,False)]:
    px,py=project_bloch(r*np.cos(ph),r*np.sin(ph),z)
    ax.plot([0,px],[0,py],color='black',ls='-' if filled else ':',lw=.8)
    ax.plot(px,py,'o',ms=5,mfc='black' if filled else 'white',mec='black',zorder=5)
ax.text(0,1.24,r'$|0\rangle$',ha='center',va='center',fontsize=10)
ax.text(0,-1.22,r'$|1\rangle$',ha='center',va='center',fontsize=10)
ax.text(.12,-.16,'O',fontsize=9)

ax=axs[1]
ax.add_patch(Circle((0,0),1,fill=False,lw=1.6))
ax.plot([-1,1],[0,0],'k:',lw=.6)
ax.plot([0,0],[-1,1],'k:',lw=.6)
ax.plot(0,0,'ko',ms=2)
ax.plot([0,1],[0,0],'k-',lw=.9)
ax.plot(1,0,'o',ms=5,mfc='black',mec='black',zorder=5)
ax.plot(-1,0,'o',ms=5,mfc='white',mec='black',zorder=5)
arc_phase=np.linspace(0,np.pi,90)
ax.plot(.62*np.cos(arc_phase),.62*np.sin(arc_phase),'k-',lw=.9)
arrow(ax,(-.60,.17),(-.62,0))
ax.text(.18,.78,r'$\varphi$',ha='center',fontsize=12)
ax.text(.95,-.21,r'$\varphi=0$',ha='right',fontsize=10)
ax.text(-.95,-.21,r'$\varphi=\pi$',ha='left',fontsize=10)
fig.text(.255,.94,'A. Probabilidad → latitud',ha='center',fontsize=10,weight='bold')
fig.text(.755,.94,'B. Fase → punto del círculo',ha='center',fontsize=10,weight='bold')
fig.text(.255,.19,r'$P(1)=0.33\;\Rightarrow\;z=0.34$',ha='center',fontsize=10)
fig.text(.755,.19,'Vista del círculo desde el eje z',ha='center',fontsize=9.5)
fig.text(.50,.08,r'Misma probabilidad de medir $|1\rangle$; distinta fase relativa.',
         ha='center',fontsize=10)
save(fig,'06_bloch_latitud')

# 7. Evidence ladder; no calendar or achieved performance implied.
fig,ax=canvas(4.4)
steps=[('E0','Contrato geométrico','Identificadores, regiones y enlaces'),
('E1','Validez de la evolución','Unitariedad, norma y reversibilidad'),
('E2','Interferencia','Fase y marcadores de camino'),
('E3','Entrada y control','Dependencia explícita de x'),
('E4','Aprendizaje','Generalización y variación entre semillas'),
('E5','Ablaciones y costes','Controles con recursos comparables'),
('E6','Decisión','Continuar, reformular o conservar el modelo clásico')]
for n,(eid,title,desc) in enumerate(steps):
    y=6.15-n*.88
    ax.text(.3,y,eid,weight='bold',fontsize=11,va='center')
    ax.text(1.5,y+.12,title,weight='bold',fontsize=10)
    ax.text(1.5,y-.22,desc,fontsize=9.5)
    if n<6: arrow(ax,(.52,y-.22),(.52,y-.6))
save(fig,'07_programa_experimental')

print('7 figuras analíticas generadas en PDF, SVG y PNG.')

# The original remains intact. This edition preserves its scope and all stages,
# hypotheses, limitations and decisions; additions close mathematical contracts.
source=ROOT/'references/Trinity_Propuesta_Red_Neuronal_Cuantica_Concentracion_Direccional_v0.1.md'
md=source.read_text(encoding='utf-8-sig')
md=md.replace('# Trinity — Propuesta de una arquitectura neuronal cuántica de concentración direccional',
'''# Trinity-QCD
## Dinámica cuántica de concentración direccional

*Formalización de una arquitectura de aprendizaje sobre geometría esférica recursiva*''',1)
md=md.replace('**Versión:** 0.1.0','**Versión:** 0.2.0 · edición formal e ilustrada',1)
md=md.replace('**Estado:** hipótesis de investigación; formalización inicial, no arquitectura validada',
    '**Estado:** hipótesis de investigación; especificación matemática propuesta, pendiente de validación',1)
md=md.replace('**Ámbito:** Trinity — geometría esférica recursiva, información cuántica y aprendizaje computacional',
    '**Investigador del área:** Paolo Giovanni Ceretti Gómez  \n**Ámbito:** Trinity — geometría esférica recursiva, información cuántica y aprendizaje computacional',1)
md=md.replace('## 0. Resumen ejecutivo','## 0. Síntesis y alcance de la formalización',1)
md=md.replace('u_i(u)=c_i+r_i u.',r'\nu_i(u)=c_i+r_i Q_i u,\qquad Q_i\in SO(3).',1)
md=md.replace('\\(u\\) indica una **dirección local**, mientras',
    '\\(Q_i\\) transforma el marco local en coordenadas globales; \\(u\\) indica una **dirección local**, mientras',1)
md=md.replace('Para cada esfera se define una relación parcial:',
    'Para cada esfera se define una aplicación parcial de referencia; cuando una dirección admite varias salidas, un índice de puerto o control debe resolver la elección (§3.5):',1)
md=md.replace('### Resultado mínimo esperado de v0.1','### Resultado mínimo exigido a la primera prueba de concepto',1)
md=md.replace('H1 y H2 son propiedades matemático-físicas del mecanismo. H3-H5 son preguntas empíricas; **ninguna mejora está asumida**.',
'''H1 exige una construcción compatible con el contrato geométrico elegido; no demuestra que cualquier geometría admita cualquier desplazamiento. H2 es una predicción analítica de la dinámica que debe reproducirse numéricamente y, si procede, físicamente. H3 exige aprendizaje y generalización reproducibles; superar controles constituye una exigencia comparativa adicional. H4 y H5 se evalúan empíricamente con presupuestos comparables. **Ninguna mejora está asumida.**''')
md=md.replace('Evaluar convergencia y generalización en datos no vistos. Rechazar si no supera controles adecuados.',
    'Evaluar convergencia y generalización en datos no vistos. Rechazar la entrenabilidad para la tarea y el presupuesto fijados si no mejora el objetivo ni generaliza reproduciblemente; evaluar superioridad por separado.')
md=md.replace('5. Larocca, M., et al. (2024). *A Review of Barren Plateaus in Variational Quantum Computing*. https://arxiv.org/abs/2405.00781 — limitaciones de entrenabilidad de modelos variacionales.',
    '5. Larocca, M., et al. (2025; preprint inicial de 2024). *Barren Plateaus in Variational Quantum Computing*. **Nature Reviews Physics**, 7, 174–189. https://doi.org/10.1038/s42254-025-00813-9 — limitaciones de entrenabilidad de modelos variacionales. Preprint: https://arxiv.org/abs/2405.00781')
md=md.replace('3. *Quantum walk neural networks with feature dependent coins* (2019). **Applied Network Science**.',
    '3. Dernbach, S., Mohseni-Kabir, A., Pal, S., Gepner, M. & Towsley, D. (2019). *Quantum walk neural networks with feature dependent coins*. **Applied Network Science**, 4, 76.')
md=md.replace('6. Chagas, B. & Portugal, R. (2020). *Discrete-Time Quantum Walks on Oriented Graphs*. https://arxiv.org/abs/2001.04814',
    '6. Chagas, B. & Portugal, R. (2020). *Discrete-Time Quantum Walks on Oriented Graphs*. **EPTCS**, 315, 26–37. https://doi.org/10.4204/EPTCS.315.3 · https://arxiv.org/abs/2001.04814')
md=md.replace('### D1. Geometría recursiva de Trinity',r'''Esta edición añade contratos de partición, marcos locales y reversibilidad; una definición general de observables; proposiciones de conservación e interferencia; y un protocolo de verificación. Son especificaciones propuestas, no afirmaciones sobre código implementado. El nombre Trinity-QCD designa una línea de investigación. «Neuronal» se reserva aquí para la hipótesis de módulos acoplados con parámetros aprendibles; el modelo inicial es un paseo cuántico variacional.

### D1. Geometría recursiva de Trinity''',1)

def figure(name,caption):
    return f'\n\n![{caption}](figuras/{name}.png)\n\n'

md=md.replace('## 1. Problema y motivación',
    '''La secuencia operacional de la Figura 1 distingue la ejecución coherente de la actualización clásica entre ejecuciones. Las concentraciones son salidas observables de la dinámica; el modelo inicial no las lee para decidir cada salto.
'''+figure('01_arquitectura','Figura 1. Arquitectura y contratos de Trinity-QCD. Las flechas de aprendizaje representan nuevas ejecuciones con parámetros actualizados; no una lectura intermedia de amplitudes. Fuente: elaboración conceptual de esta edición.')+'## 1. Problema y motivación',1)
md=md.replace('### D3. Estado de información y parámetros',
    '''La Figura 2 separa dirección, punto de superficie, referencia de destino y operación. Una dirección se define en el marco de la esfera de origen; la referencia de llegada pertenece al marco del destino.
'''+figure('02_referencia_direccional','Figura 2. Referencia entre regiones de dos módulos esféricos. Esquema local abstracto, sin escala y sin fijar la geometría real de Trinity. La bidireccionalidad corresponde al contrato reversible propuesto. Fuente: elaboración de esta edición.')+'### D3. Estado de información y parámetros',1)
md=md.replace('### 3.3. Evolución y propagación',r'''La Figura 3 permite comparar las tres cantidades con un ejemplo numérico normalizado. Para A, una ocupación de 0.40 y una probabilidad condicional de 0.90 producen una masa conjunta de 0.36 en la región 0. El valor 0.90 no significa que el 90 % de la probabilidad total esté en A.
'''+figure('03_ocupacion_concentracion','Figura 3. Ocupación, masa conjunta y concentración condicional. Ejemplo sintético: P(i,0/1) = (0.36/0.04), (0.15/0.15), (0.05/0.15), (0.02/0.08). Son valores ilustrativos, no mediciones ni resultados de entrenamiento. Fuente: cálculo normalizado de esta edición.')+r'''### 3.3. Evolución y propagación''',1)

formal=r'''
### 3.5. Contrato finito de una instancia ejecutable

**Definición 1. Instancia Trinity-QCD.** Una instancia finita queda especificada por la geometría y sus marcos, una partición direccional, un catálogo de puertos, un espacio de Hilbert, una preparación, una familia de operadores y una medición de salida:

\[
\mathcal Q=(\mathcal S,\{Q_i\},\mathcal P,\mathcal A,
\mathcal H,E,\{U_t(\boldsymbol\theta,x)\}_{t=0}^{T-1},\{\Pi_y\}).
\]

La geometría se importa de una versión identificada de Trinity. El catálogo \(\mathcal A\) debe conservar el tipo de enlace —vecindad, intersección o jerarquía— y la justificación de cada transición. Para evitar la sobrecarga de la letra \(G\), en este contrato la conectividad se conserva dentro de \(\mathcal A\); \(G_{ij,u}\) sigue designando una operación, mientras el subíndice de \(S_G\) alude a la conectividad.

**Partición.** Para cada esfera, las regiones discretas deben cubrir la superficie sin asignaciones ambiguas:

\[
\bigcup_{k=1}^{K_i}\Omega_{i,k}=S^2,\qquad
\Omega_{i,k}\cap\Omega_{i,l}=\varnothing\quad(k\ne l).
\]

Las fronteras compartidas se asignan mediante una regla determinista. La continuidad geométrica no implica convergencia automática del modelo discreto: aumentar \(K_i\) requiere definir una familia de operadores compatible y estudiar su límite.

**Puertos.** Sea \(\mathcal V=\{(i,k,c)\}\) el conjunto de configuraciones válidas, con control de dimensión fija \(q\). La referencia operacional discreta debe determinar una aplicación total y biyectiva

\[
s:\mathcal V\longrightarrow\mathcal V,\qquad
S_G=\sum_{v\in\mathcal V}|s(v)\rangle\langle v|\otimes I_D.
\]

La referencia geométrica puede ser parcial; el desplazamiento unitario debe estar definido en toda la base utilizada. Los puertos sin salida requieren una operación de espera, reflexión o ampliación de espacio explícitamente admitida. No se completan con enlaces geométricos inventados. Si el contrato impide completar la biyección, debe reformularse el modelo o usarse una dinámica abierta declarada.

Dos configuraciones distintas no pueden enviarse al mismo estado completo de salida. Pueden llegar a la misma esfera si conservan regiones o puertos ortogonales; la recombinación posterior debe mezclar esos grados de libertad mediante una unitaria. La Figura 4 desarrolla precisamente esta distinción.

**Moneda local.** Una familia válida y comprobable es

\[
C_t=\sum_{i,k}|i,k\rangle\langle i,k|\otimes C_{ik,t},
\qquad C_{ik,t}^{\dagger}C_{ik,t}=I_{C\otimes D}.
\]

En este caso la moneda actúa sobre control y datos sin cambiar el índice de región; el desplazamiento cambia después la configuración. Si se desea mezclar regiones dentro de una esfera, se define un bloque unitario mayor con ese soporte. Esta elección operacional es una restricción del prototipo, no una consecuencia de la forma esférica.

**Proposición 1. Conservación y reversibilidad.** Si \(s\) es biyectiva y cada bloque \(C_{ik,t}\) es unitario, entonces \(U_t=S_GC_t\) es unitario y preserva la norma y los productos internos.

**Demostración.** La biyección permuta una base ortonormal, por lo que \(S_G^{\dagger}S_G=I\). Los bloques de \(C_t\) actúan en subespacios ortogonales y satisfacen \(C_t^{\dagger}C_t=I\). Por tanto,

\[
U_t^{\dagger}U_t=C_t^{\dagger}S_G^{\dagger}S_GC_t=I.
\]

El resultado establece una condición suficiente; no certifica que los enlaces de una instancia concreta de Trinity satisfagan el contrato. Esa certificación corresponde a E0–E1.

### 3.6. Observables, estados mixtos y tamaño de representación

Para un estado puro o mixto, la concentración conjunta se expresa con un proyector:

\[
M_{ik}=|i,k\rangle\langle i,k|\otimes I_C\otimes I_D,
\qquad P_t(i,k)=\operatorname{Tr}(\rho_tM_{ik}).
\]

En el caso puro, \(\rho_t=|\Psi_t\rangle\langle\Psi_t|\), se recupera la suma de módulos cuadrados del §3.2. Como \(M_{ik}\) son positivos y suman la identidad, las probabilidades son no negativas y normalizadas. La distribución condicional \(P_t(k\mid i)\) solo se define cuando \(P_t(i)>0\). Un módulo desocupado no recibe una concentración local ficticia de cero o uniforme.

Si \(d_D=\dim\mathcal H_D\), la dimensión lógica del modelo discreto es

\[
D_{\mathrm{log}}=q\,d_D\sum_i K_i,\qquad
n_{\mathrm{rep}}=\lceil\log_2 D_{\mathrm{log}}\rceil.
\]

Estos cúbits expresan capacidad de representación, no el coste de compilar operaciones. Si \(D_{\mathrm{log}}\) no es potencia de dos, la extensión a los estados de relleno debe ser unitaria y no introducir población desde el subespacio válido. Los costes de datos, auxiliares, conectividad y síntesis de puertas se registran aparte. Para E1, \(N=4\), \(K_i=2\), \(q=2\) y \(d_D=1\) dan 16 amplitudes y cuatro cúbits de representación.

'''
md=md.replace('## 4. Correspondencia con la esfera de Bloch y el punto «0.33»',formal+'## 4. Correspondencia con la esfera de Bloch y el punto «0.33»',1)
md=md.replace('## 5. Ejemplo mínimo: dos caminos que llegan al mismo destino',
    '''La Figura 6 descompone esta relación en dos vistas. El panel A destaca la latitud fijada por la probabilidad. El panel B muestra ese mismo círculo visto desde el eje z: recorrerlo cambia la fase relativa. Los dos puntos señalados representan fases 0 y π; ambos conservan P(1) = 0.33, aunque corresponden a estados distintos.
'''+figure('06_bloch_latitud','Figura 6. Probabilidad y fase en la esfera de Bloch de un solo cúbit. A: P(1) = 0.33 fija la latitud z = 0.34 y θ ≈ 1.224 rad; O marca el origen. B: vista superior del mismo círculo, ampliado para leer la fase. El punto lleno corresponde a φ = 0 y el hueco a φ = π en ambas vistas. Sus estados difieren en el signo relativo entre las amplitudes y mantienen P(1) = 0.33. Esta figura representa un cúbit, no el estado de toda la red Trinity. Fuente: parametrización analítica de un cúbit.')+'## 5. Ejemplo mínimo: dos caminos que llegan al mismo destino',1)
md=md.replace('Supongamos dos rutas geométricamente admitidas:',
    '''La Figura 4 expone el mecanismo de recombinación. Los símbolos B y C representan modos ortogonales de entrada al recombinador; D y E representan modos ortogonales de salida. La geometría que los realice queda pendiente de E0. En particular, E es un puerto complementario y no exige añadir una quinta esfera al prototipo de cuatro esferas.
'''+figure('04_interferometro','Figura 4. Dos rutas coherentes y dos puertos de salida. H es un recombinador de Hadamard entre modos, no una fusión irreversible de B y C. Las conexiones son un esquema de mecanismo, condicionado al contrato geométrico. Fuente: ejemplo analítico del §5.')+'''Supongamos dos rutas geométricamente admitidas:''',1)

coherence=r'''
### 5.1. Proposición de interferencia y control de caminos

**Proposición 2. Redistribución por fase.** Para el estado y el recombinador del §5, la norma de salida es uno y la variación de \(\varphi\) redistribuye probabilidad entre D y E sin modificar los módulos de entrada.

**Demostración.** El recombinador tiene columnas ortonormales. Al tomar el módulo cuadrado de \((1\pm e^{i\varphi})/2\), se obtiene \((1\pm\cos\varphi)/2\). De ahí resultan \(P(D)+P(E)=1\) y las expresiones de la Figura 5A. La diferencia procede del término cruzado, no de un incremento de la probabilidad total.

Para modelar información de camino, se introducen marcadores normalizados \(|h_B\rangle\) y \(|h_C\rangle\):

\[
|\Psi\rangle=\frac{|B\rangle|h_B\rangle+
e^{i\varphi}|C\rangle|h_C\rangle}{\sqrt2},
\qquad \eta=\langle h_B|h_C\rangle.
\]

Después de recombinar y sin resolver el marcador, las probabilidades marginales son

\[
P(D)=\frac{1+\operatorname{Re}(e^{i\varphi}\eta)}2,
\qquad P(E)=1-P(D).
\]

Si los marcadores son idénticos, \(\eta=1\) y reaparecen las franjas completas. Si son ortogonales, \(\eta=0\), ambas probabilidades valen \(1/2\) para cualquier fase. La pérdida de interferencia marginal ocurre aunque nadie lea el marcador: basta con que la información permanezca en un subsistema distinguible. Una lectura condicionada o un borrado cuántico constituye un protocolo diferente.

En el caso balanceado, la visibilidad de las franjas es \(V=|\eta|\). La Figura 5B fija \(\eta\) real y no negativo para mostrar tres grados de distinción de camino. Con \(\eta\) complejo se desplaza además la fase de la franja. Este cálculo ilustra el mecanismo general; no determina por sí mismo el ruido de un dispositivo Trinity.

'''
md=md.replace('## 6. Arquitectura propuesta',coherence+figure('05_interferencia_visibilidad','Figura 5. Predicciones analíticas de la interferencia. A: salidas complementarias cos²(φ/2) y sin²(φ/2). B: P(D) = [1 + η cos(φ)]/2 para η = 1, 0.5 y 0. Curvas calculadas en 401 fases entre 0 y 2π; no son datos experimentales. Fuente: ecuaciones del §5.1.')+'## 6. Arquitectura propuesta',1)
md=md.replace('### 6.6. Capa de observación y visualización',r'''Para una puerta \(R(\theta)=e^{-i\theta P/2}\) con \(P^2=I\), un parámetro que aparece en esa puerta y un observable fijo, la regla de desplazamiento admite

\[
\partial_\theta f(\theta)=\frac{f(\theta+\pi/2)-f(\theta-\pi/2)}2.
\]

Se aplica primero a probabilidades o valores esperados y después se usa la regla de la cadena para la pérdida [4]. Si un parámetro se comparte entre varias puertas, se suman sus contribuciones. La identidad no se traslada automáticamente a cualquier parametrización ni a una pérdida logarítmica completa. El término \(\varepsilon>0\) estabiliza el logaritmo; su valor y su efecto se documentan.

### 6.6. Capa de observación y visualización''',1)
md=md.replace('## 8. Programa experimental por etapas',r'''La familia de operadores propuesta se relaciona con los paseos cuánticos de [1, 2, 6]; el aprendizaje de monedas dependientes de características tiene precedentes en [3]. La revisión [5] motiva evaluar gradientes y entrenabilidad. Estas conexiones delimitan el antecedente técnico y no establecen originalidad de Trinity.

## 8. Programa experimental por etapas''',1)
md=md.replace('### E0 — Inventario y contratos de la geometría',
    '''El orden de la Figura 7 expresa dependencias de evidencia. Ninguna etapa se considera completada por su inclusión en este documento. Si falla un contrato físico o geométrico, se revisa antes de interpretar un resultado de aprendizaje.
'''+figure('07_programa_experimental','Figura 7. Secuencia de validación E0–E6. Es un programa de trabajo, sin fechas ni resultados atribuidos. La decisión final depende de consistencia, generalización, controles y coste completo. Fuente: programa experimental de la propuesta.')+'### E0 — Inventario y contratos de la geometría',1)

protocol=r'''
### 8.1. Protocolo mínimo de verificación y trazabilidad

Antes de ejecutar E1 se congelan la versión de geometría, la tabla de puertos, la base ordenada, la codificación de entrada, los operadores y la medición. Cada artefacto debe incluir una huella o identificador de versión. La construcción algebraica del §3.5 se verifica además numéricamente; una comprobación de norma sobre un único estado no reemplaza la comprobación de unitariedad del operador completo.

Se proponen las siguientes condiciones iniciales para matrices pequeñas en doble precisión. Son umbrales de ingeniería revisables y no tolerancias de hardware ni garantías de escalamiento:

| Control | Magnitud | Criterio inicial propuesto |
|---|---|---|
| Unitariedad | Norma espectral de U†U − I | ≤ 10⁻¹⁰ por operador pequeño |
| Norma del estado | Diferencia absoluta respecto a 1 | ≤ 10⁻¹⁰ por paso registrado |
| Probabilidad total | Diferencia absoluta respecto a 1 | ≤ 10⁻¹⁰; valores negativos solo por redondeo documentado |
| Reversibilidad | Imagen de la tabla de puertos | Biyectiva; ningún destino duplicado |
| Interferencia ideal | Error absoluto frente a la fórmula | ≤ 10⁻¹⁰ en el simulador exacto pequeño |
| Resultado con shots | Conteos sobre ejecuciones independientes | Intervalos de incertidumbre y número de shots explícitos |

Para el ejemplo de interferencia se evalúan al menos las fases \(0,\pi/2,\pi\), el caso sin marcador y el caso de marcadores ortogonales. En simulación, debe compararse la marginal después de trazar el registro de camino, no eliminarlo informalmente del vector de estado. Los gráficos de la presente edición reproducen las fórmulas, sin sustituir la futura verificación del motor.

En E4 se fijan de antemano tarea, partición de datos, presupuesto de optimización y semillas. Como punto de partida se propone usar al menos cinco semillas, publicar resultados por semilla e informar incertidumbre entre repeticiones; un conjunto de cinco no garantiza potencia estadística suficiente. La selección de hiperparámetros usa validación; la prueba se reserva para la evaluación final. Deben publicarse también ejecuciones que no converjan.

En E5 se conserva el mismo problema, información de entrada y criterio de salida. La comparación distingue calidad predictiva, coste de preparación, ejecuciones del circuito, entrenamiento, medición y memoria. Se controlan parámetros, profundidad y recursos, o se explicitan las diferencias y se presentan curvas de calidad frente a coste. Una mejora a presupuesto desigual no demuestra una ventaja de la geometría ni una ventaja cuántica.

El registro mínimo de resultados debe contener: configuración versionada, semillas y datos; precisión y pérdida por partición; métricas por semilla; norma y errores de unitariedad; puertas, profundidad y auxiliares si hay compilación; shots y ruido si hay muestreo; y tiempos y memoria con plataforma identificada. No se prescribe un rendimiento esperado antes de medirlo.

'''
md=md.replace('## 9. Validaciones obligatorias',protocol+'## 9. Validaciones obligatorias',1)

appendix=r'''

## Apéndice A. Guía de lectura de conceptos

| Concepto | Qué representa | Cómo se verifica o utiliza |
|---|---|---|
| Esfera Trinity | Módulo y marco geométrico | Contrato de geometría y enlaces |
| Dirección u | Coordenada unitaria en el marco local | Marco Qᵢ, partición y referencia |
| Punto νᵢ(u) | Posición en el espacio geométrico | cᵢ + rᵢQᵢu |
| Región k | Conjunto de direcciones discretizado | Cobertura y fronteras deterministas |
| Amplitud a | Coeficiente complejo del estado | Evolución lineal y normalización |
| Ocupación P(i) | Masa total de una esfera | Suma sobre regiones y registros |
| Concentración P(k\|i) | Distribución local condicionada | Cociente válido solo si P(i) > 0 |
| Fase relativa | Relación entre amplitudes | Cambia términos de interferencia |
| Puerto | Grado de libertad de transición | Catálogo e inversión de la referencia |
| Aprendizaje | Ajuste de parámetros de puertas | Objetivo y generalización medidos |

Un camino es una contribución en la expansión de la evolución. Una concentración es una probabilidad derivada del estado. Esta distinción evita interpretar el dibujo de una ruta como una secuencia de decisiones ya observadas.

## Apéndice B. Procedencia y reproducción de esta edición

**Documento base.** Trinity — Propuesta de una arquitectura neuronal cuántica de concentración direccional, versión 0.1.0, 24 de octubre de 2026. Se conserva como fuente independiente. La versión 0.2.0 mantiene sus hipótesis H1–H5, etapas E0–E6, diez decisiones pendientes y límites L1–L8; añade contratos matemáticos y apoyos visuales. Las recomendaciones numéricas del §8.1 son nuevas y se identifican como propuestas.

**Naturaleza de las figuras.** Figuras 1, 2, 4 y 7: esquemas conceptuales. Figura 3: distribución sintética normalizada. Figuras 5 y 6: cálculo analítico a partir de las ecuaciones. No contienen resultados de entrenamiento, medidas de hardware ni una geometría Trinity certificada.

**Archivos reproducibles.** El directorio de esta edición incluye la fuente Markdown, la fuente XeLaTeX y el generador build_editorial.py. Las siete figuras se entregan en SVG, PDF y PNG. El archivo interferencia_analitica.csv conserva las 401 fases y sus probabilidades. El script verifica identidades del ejemplo analítico; no implementa ni valida el motor cuántico de Trinity. Requiere Python con NumPy y Matplotlib; para componer el PDF requiere XeLaTeX y las fuentes originales instaladas.

**Revisión bibliográfica.** Se verificaron las fichas primarias de [3]–[6] el 24 de octubre de 2026. Se completaron autores y metadatos de [3] y [6], y se actualizó [5] a la publicación de 2025 conservando su preprint de 2024. [1] y [2] se mantienen como referencias heredadas del documento base; esta edición no representa una revisión exhaustiva de literatura.
'''
md+=appendix
md=re.sub(r'\n\*\*Clasificación del documento:\*\*[^\n]*\n\*\*No constituye:\*\*[^\n]*\n','\n',md)
# Figure order follows argument, not the order in which drawings were generated.
# Bloch is before the interferometer in prose, so renumber in reading order.
md=re.sub(r'Figura ([456])',lambda m:'Figura '+{'4':'5','5':'6','6':'4'}[m[1]],md)
# Lowercase references in captions do not need separate numbering; appendix uses plural.
md=md.replace('Figuras 1, 2, 4 y 7','Figuras 1, 2, 5 y 7').replace('Figuras 5 y 6: cálculo','Figuras 4 y 6: cálculo')
outmd=HERE/'Trinity_QCD_Formalizacion_v0.2.md'
outmd.write_text(md,encoding='utf-8')

# Analytical checks are scoped to the illustrations, not the repository model.
H=np.array([[1,1],[1,-1]],dtype=complex)/np.sqrt(2)
assert np.linalg.norm(H.conj().T@H-np.eye(2),2)<1e-12
for p in phi:
    state=H@np.array([1,np.exp(1j*p)])/np.sqrt(2)
    assert np.allclose(np.abs(state)**2,[np.cos(p/2)**2,np.sin(p/2)**2],atol=1e-12)
assert abs(joint.sum()-1)<1e-12
assert np.allclose(joint.sum(axis=1)*cond[:,0],joint[:,0])
assert np.allclose(pd+pe,1)
assert abs(math.sin(math.acos(.34)/2)**2-.33)<1e-12
print('Identidades analíticas, normalización ilustrativa y latitud verificadas.')

# Limited Markdown -> XeLaTeX conversion for this edition. Mathematics remains
# actual TeX, tables can span pages, and figures are vector PDFs.
def unbox(s):
    s=s.replace(r'\boldsymbol',r'\symbf')
    while r'\boxed{' in s:
        start=s.index(r'\boxed{'); pos=start+7; depth=1
        while depth:
            depth += (s[pos]=='{')-(s[pos]=='}'); pos+=1
        s=s[:start]+s[start+7:pos-1]+s[pos:]
    return s

def inline(s):
    protected=[]
    def hold(v):
        protected.append(v);return f'ZZTOKEN{len(protected)-1}ZZ'
    s=re.sub(r'\\\(.*?\\\)',lambda m:hold(m[0].replace(r'\boldsymbol',r'\symbf')),s)
    s=re.sub(r'`([^`]+)`',lambda m:hold(r'\texttt{'+m[1].replace('_',r'\_')+'}'),s)
    s=re.sub(r'https?://[^\s]+',lambda m:hold(r'\url{'+m[0].rstrip('.,;')+'}'+m[0][len(m[0].rstrip('.,;')):]),s)
    s=s.replace('&',r'\&').replace('%',r'\%').replace('#',r'\#').replace('_',r'\_')
    s=s.replace('→',r'\(\to\)').replace('↔',r'\(\leftrightarrow\)').replace('≤',r'\(\le\)')
    s=s.replace('−',r'\(-\)').replace('†',r'\(\dagger\)').replace('⁻¹⁰',r'\(^{-10}\)')
    # Unicode math tokens in text tables need the mathematical font.
    s=s.replace('Qᵢ',r'\(Q_i\)').replace('cᵢ',r'\(c_i\)').replace('rᵢ',r'\(r_i\)').replace('νᵢ',r'\(\nu_i\)')
    s=s.replace('₀',r'\(_0\)').replace('θ',r'\(\theta\)')
    for char,cmd in [('φ','varphi'),('η','eta'),('π','pi')]:
        s=s.replace(char,'\\('+ '\\'+cmd+'\\)')
    s=s.replace(r'\|','|')
    s=re.sub(r'\*\*(.+?)\*\*',r'\\textbf{\1}',s)
    s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'\\emph{\1}',s)
    for i,v in enumerate(protected):s=s.replace(f'ZZTOKEN{i}ZZ',v)
    return s

preamble=r'''\documentclass[11pt,letterpaper,onecolumn]{article}
\usepackage[letterpaper,top=2.3cm,bottom=2.4cm,left=2.6cm,right=2.6cm,headheight=14pt,headsep=12pt,footskip=18pt]{geometry}
\usepackage{fontspec}
\usepackage[spanish,es-nodecimaldot]{babel}
\usepackage{amssymb}
\usepackage{unicode-math}
\usepackage{microtype}
\usepackage{titlesec,needspace}
\usepackage{booktabs,longtable,array}
\usepackage{enumitem,fancyhdr,graphicx,caption}
\usepackage{placeins}
\usepackage{float}
\usepackage[hidelinks,unicode]{hyperref}
\usepackage{xurl}
\usepackage{bookmark}
\setmainfont{Michelangelus-Regular.ttf}[Path=C:/Users/unesp/AppData/Local/Microsoft/Windows/Fonts/,BoldFont=Michelangelus-Bold.ttf,ItalicFont=Michelangelus-Italic.ttf,BoldItalicFont=Michelangelus-BoldItalic.ttf,Scale=1.0]
\setsansfont{TeX Gyre Heros}
\setmonofont{Latin Modern Mono}
\setmathfont{TeX Gyre Termes Math}
\hypersetup{pdftitle={Trinity-QCD: dinámica cuántica de concentración direccional},pdfsubject={Formalización de investigación, versión 0.2.0},pdfkeywords={Trinity, concentración direccional, paseo cuántico, propuesta}}
\makeatletter
\renewcommand\normalsize{\@setfontsize\normalsize{11}{14}\abovedisplayskip=9pt\belowdisplayskip=9pt\abovedisplayshortskip=9pt\belowdisplayshortskip=9pt}
\makeatother
\AtBeginDocument{\normalsize}
\setlength{\parindent}{0.5cm}
\setlength{\parskip}{0pt}
\setlength{\emergencystretch}{1.5em}
\raggedbottom
\clubpenalty=10000\widowpenalty=10000\displaywidowpenalty=10000
\titleformat{\section}{\fontsize{17}{21}\selectfont\bfseries}{}{0pt}{}
\titleformat{\subsection}{\fontsize{13}{17}\selectfont\bfseries}{}{0pt}{}
\titleformat{\subsubsection}{\fontsize{11}{14}\selectfont\bfseries\itshape}{}{0pt}{}
\titlespacing*{\section}{0pt}{24pt}{9pt}
\titlespacing*{\subsection}{0pt}{18pt}{6pt}
\titlespacing*{\subsubsection}{0pt}{12pt}{3pt}
\setlist{topsep=9pt,itemsep=3pt,parsep=0pt,partopsep=0pt,leftmargin=0.6cm}
\setlength{\textfloatsep}{12pt}\setlength{\intextsep}{12pt}\setlength{\floatsep}{12pt}
\setlength{\tabcolsep}{6pt}\setlength{\heavyrulewidth}{0.6pt}\setlength{\lightrulewidth}{0.4pt}
\setlength{\LTpre}{12pt}\setlength{\LTpost}{12pt}
\DeclareCaptionFont{editorial}{\fontsize{9.5}{12}\selectfont}
\captionsetup{font=editorial,labelfont=bf,skip=6pt,justification=justified,singlelinecheck=false}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\sffamily\fontsize{8.5}{11}\selectfont Trinity-QCD}
\fancyhead[R]{\sffamily\fontsize{8.5}{11}\selectfont Propuesta de investigación · v0.2.0}
\fancyfoot[R]{\sffamily\fontsize{8.5}{11}\selectfont\thepage}
\renewcommand{\headrulewidth}{0.4pt}\renewcommand{\footrulewidth}{0pt}
\urlstyle{same}
\addto\captionsspanish{\renewcommand{\tablename}{Tabla}}
\begin{document}
\begin{titlepage}\thispagestyle{empty}\raggedright
{\sffamily\fontsize{9.5}{12}\selectfont PROPUESTA DE INVESTIGACIÓN}\par
\vspace{12pt}\hrule height .5pt\vspace{48pt}
{\fontsize{38}{42}\selectfont\bfseries Trinity-QCD\par}
\vspace{12pt}
{\fontsize{32}{36}\selectfont\bfseries Dinámica cuántica\linebreak de concentración\linebreak direccional\par}
\vspace{12pt}
{\fontsize{15}{19}\selectfont\itshape Formalización de una arquitectura de aprendizaje sobre geometría esférica recursiva\par}
\vspace{30pt}
{\sffamily\fontsize{9.5}{12}\selectfont Investigador del área\par}
\vspace{3pt}
{\sffamily\fontsize{10.5}{14}\selectfont Paolo Giovanni Ceretti Gómez\par}
\vfill
\vspace{24pt}
{\sffamily\fontsize{9}{12}\selectfont 24 de octubre de 2026\par}
\vspace{3pt}
{\sffamily\fontsize{9}{12}\selectfont Hipótesis y especificación propuesta · En investigación\par}
\end{titlepage}
\pagenumbering{roman}\thispagestyle{empty}
\tableofcontents
\clearpage\pagenumbering{arabic}
'''

lines=md.splitlines(); chunks=[]; i=0; tablecount=0; bibliography=False
# Skip cover metadata: the principle rector starts the reading text.
while i<len(lines) and not lines[i].startswith('> **Principio rector.'):i+=1
while i<len(lines):
    line=lines[i].strip()
    if not line or line=='---':i+=1;continue
    if line==r'\[':
        end=i+1
        while end<len(lines) and lines[end].strip()!=r'\]':end+=1
        eq=unbox('\n'.join(lines[i+1:end]))
        chunks.append('\\[\n'+eq+'\n\\]\n'); i=end+1;continue
    if line.startswith('!['):
        m=re.match(r'!\[(.*?)\]\((.*?)\)',line)
        cap,path=m.groups(); path=path.removesuffix('.png')+'.pdf'
        cap=re.sub(r'^Figura \d+\.\s*','',cap)
        # Let LaTeX count in reading order.
        placement='[H]' if '06_bloch_latitud' in path else '[!htbp]'
        chunks.append(r'\begin{figure}'+placement+r'\centering'+'\n'+
            r'\includegraphics[width=\linewidth]{'+path+'}\n'+r'\caption{'+inline(cap)+'}\n'+r'\end{figure}'+'\n')
        i+=1;continue
    if line.startswith('#'):
        level=len(line)-len(line.lstrip('#')); title=line[level:].strip()
        cmd={2:'section',3:'subsection',4:'subsubsection'}.get(level,'section')
        bibliography=title.startswith('14. Bibliografía')
        if level==2:chunks.append(r'\FloatBarrier'+'\n')
        if title.startswith('Apéndice '):chunks.append(r'\clearpage'+'\n')
        reserve='14' if title.startswith('11. Decisiones') else ('7' if level==2 else '5')
        chunks.append(r'\Needspace{'+reserve+r'\baselineskip}'+'\n'+
            '\\'+cmd+'*{'+inline(title)+'}\n')
        if level==2:chunks.append(r'\addcontentsline{toc}{section}{'+inline(title)+'}\n')
        i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            raw=lines[i].strip().replace(r'\|','PIPEESC')
            cells=[x.strip().replace('PIPEESC','|') for x in raw.strip('|').split('|')]
            if not all(re.fullmatch(r'[:\- ]+',x) for x in cells):rows.append(cells)
            i+=1
        n=len(rows[0]); tablecount+=1
        widths=([.14,.36,.50] if n==3 else [1/n]*n)
        col=''.join(r'>{\raggedright\arraybackslash}p{'+f'{w:.3f}\\dimexpr\\linewidth-{2*n*6}pt\\relax'+'}' for w in widths)
        head=' & '.join(r'\textbf{'+inline(c)+'}' for c in rows[0])+r' \\ \midrule'
        title={1:'Hipótesis separables y condiciones de contraste.',
               2:'Verificaciones mínimas del prototipo; umbrales propuestos.',
               3:'Decisiones de diseño pendientes.',4:'Conceptos y criterios de interpretación.'}.get(tablecount,'')
        chunks.append(r'\begingroup\fontsize{10}{12.5}\selectfont'+'\n'+
            r'\renewcommand{\arraystretch}{1}\setlength{\extrarowheight}{6pt}'+'\n'+r'\begin{longtable}{'+col+'}\n'+
            r'\caption{'+inline(title)+r'}\\'+'\n'+r'\toprule '+head+'\n'+r'\endfirsthead'+'\n'+
            r'\caption[]{'+inline(title)+r' (continuación).}\\'+'\n'+r'\toprule '+head+'\n'+r'\endhead'+'\n'+
            r'\bottomrule\endfoot'+'\n')
        for row in rows[1:]:chunks.append(' & '.join(inline(c) for c in row)+r' \\'+'\n')
        chunks.append(r'\end{longtable}\endgroup'+'\n');continue
    if re.match(r'^(- |\d+\. )',line):
        numbered=bool(re.match(r'^\d+\. ',line)); env='enumerate' if numbered else 'itemize'
        if bibliography:chunks.append(r'\begingroup\fontsize{10.5}{13.5}\selectfont'+'\n')
        chunks.append('\\begin{'+env+'}\n')
        while i<len(lines) and re.match(r'^(- |\d+\. )',lines[i].strip()):
            item=re.sub(r'^(- |\d+\. )','',lines[i].strip())
            item=item.replace('[ ] ',r'\(\square\) ')
            chunks.append(r'\item '+inline(item)+'\n'); i+=1
        chunks.append('\\end{'+env+'}\n')
        if bibliography: chunks.append(r'\endgroup'+'\n')
        continue
    if line.startswith('>'):
        paragraph=line.lstrip('> ').strip()
        # These blocks contain authorial definitions, not external quotations.
        chunks.append(r'\par\addvspace{12pt}\noindent '+inline(paragraph)+r'\par\addvspace{12pt}'+'\n')
        i+=1;continue
    paragraph=[line];i+=1
    while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','!','>','- ',r'\[')) and not re.match(r'^\d+\. ',lines[i]) and lines[i].strip()!='---':
        paragraph.append(lines[i].strip()); i+=1
    s=' '.join(paragraph)
    next_nonempty=next((l.strip() for l in lines[i:] if l.strip()),'')
    if next_nonempty==r'\[':chunks.append(r'\Needspace{5\baselineskip}'+'\n')
    if s.startswith('**Definición ') or s.startswith('**Proposición '):
        chunks.append(r'\par\addvspace{12pt}\noindent '+inline(s)+r'\par\addvspace{12pt}'+'\n')
    else: chunks.append(inline(s)+'\n\n')

tex=HERE/'Trinity_QCD_Formalizacion_v0.2.tex'
tex.write_text(preamble+'\n'.join(chunks)+r'\end{document}',encoding='utf-8')
print('Fuentes Markdown y XeLaTeX generadas.')
