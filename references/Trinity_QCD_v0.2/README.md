# Trinity-QCD · Edición formal e ilustrada 0.2.0

Edición del 24 de octubre de 2026.

- Documento de lectura: [PDF](../../output/pdf/Trinity_QCD_Formalizacion_v0.2.pdf).
- Fuente de contenido: [Markdown](Trinity_QCD_Formalizacion_v0.2.md).
- Fuente de composición: [XeLaTeX](Trinity_QCD_Formalizacion_v0.2.tex).
- Fuente original, conservada: [propuesta 0.1](../Trinity_Propuesta_Red_Neuronal_Cuantica_Concentracion_Direccional_v0.1.md).

La formalización añade marcos locales orientados, particiones inequívocas, un contrato reversible de puertos, observables para estados puros y mixtos, condiciones de conservación, una derivación de interferencia con marcadores de camino y un protocolo experimental verificable. Las decisiones geométricas pendientes siguen identificadas. No se modificó el motor de Trinity.

## Figuras

Cada figura está disponible en PDF vectorial, SVG editable y PNG dentro de `figuras/`.

| Número en el documento | Archivo base | Naturaleza |
|---|---|---|
| 1 | `01_arquitectura` | Esquema de contratos y aprendizaje |
| 2 | `02_referencia_direccional` | Esquema local abstracto |
| 3 | `03_ocupacion_concentracion` | Distribución sintética normalizada |
| 4 | `06_bloch_latitud` | Cálculo analítico de un cúbit |
| 5 | `04_interferometro` | Esquema del ejemplo de dos rutas |
| 6 | `05_interferencia_visibilidad` | Curvas analíticas; 401 fases |
| 7 | `07_programa_experimental` | Secuencia de validación propuesta |

Los valores de `figuras/interferencia_analitica.csv` proceden de las ecuaciones del documento. Ninguna figura presenta entrenamiento, mediciones físicas o una geometría Trinity certificada.

## Reproducción

Requiere Python con NumPy y Matplotlib, XeLaTeX con los paquetes de la fuente y las cuatro variantes originales de Michelangelus. También usa TeX Gyre Heros, Latin Modern Mono y TeX Gyre Termes Math. Las fuentes no se redistribuyen. La ruta de Michelangelus en el preámbulo corresponde a la instalación local del usuario; debe adaptarse al componer en otra máquina.

Desde la raíz del repositorio:

```powershell
python references/Trinity_QCD_v0.2/build_editorial.py
Push-Location references/Trinity_QCD_v0.2
xelatex -interaction=nonstopmode -halt-on-error Trinity_QCD_Formalizacion_v0.2.tex
xelatex -interaction=nonstopmode -halt-on-error Trinity_QCD_Formalizacion_v0.2.tex
Pop-Location
```

El generador reconstruye las fuentes de la edición y sus figuras a partir de la propuesta 0.1; editar sus inserciones si se desea mantener cambios entre regeneraciones. Las aserciones comprueban únicamente el ejemplo analítico y la normalización de la distribución ilustrativa. No equivalen a pruebas del motor cuántico de Trinity.
