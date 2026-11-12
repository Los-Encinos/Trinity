# Consolidación editorial TVS 1.1, r4

Entrega del 10 de noviembre de 2026. Conserva la norma editorial oficial vigente,
las fuentes científicas y las atribuciones individuales.

## Implementación

- Núcleo de recursos en `src/trinity/viz/resources/editorial/`, accesible desde
  el wheel con `importlib.resources`. `editorial.json` concentra medidas y familias;
  CSS, Typst y configuración Quarto las consumen. Las copias de `publication/tvs/`
  se regeneran con `samples/sync_resources.py` y CI comprueba su correspondencia.
- Portada y componentes compartidos por TVS/QCD. `publication.json` define
  contenido, apertura integrada, título largo, índice y numeración; QCD conserva
  `researchers.json` como fuente de las contribuciones. El perfil base no requiere
  fuentes autorales; el autoral comprueba archivos y estilos originales.
- `lint --publication RUTA` ensambla includes y analiza el AST de Pandoc. Código
  y matemáticas quedan fuera de los controles narrativos. Comprueba referencias,
  identificadores, atributos de componentes y alternativas de imágenes.
- Los renders comprueban también anclas, texto alternativo, viewport y contenido
  principal del HTML. Los avisos de Quarto/Typst, incluida sustitución de fuentes,
  se consideran fallos. HTML ofrece navegación, foco visible y desbordamiento
  localizado para tablas y fórmulas; su paginación es independiente del PDF.
- Manifiestos con revisión, hashes de recursos e informe editorial. La revisión
  humana reconoce explícitamente las advertencias y se vincula al HTML/PDF exactos.
  Las construcciones históricas mantienen su contrato; una edición nueva de perfil
  base puede revisarse técnicamente, pero no acredita aceptación autoral.
- El inventario QCD original no se regenera. `edition_overrides.json` registra
  únicamente migraciones editoriales autorizadas y verifica las copias previas
  de `editorial-history/r3/`. Las fuentes científicas siguen fijadas por sus hashes.
  La auditoría comprueba las fuentes archivadas sin depender del estado del checkout.

## Verificación

- **34 pruebas TVS aprobadas**, incluidos recursos fuera del repositorio, reglas
  inválidas, includes cíclicos, errores de referencias/alternativas, estilos
  originales ausentes, recursos alterados, avisos no reconocidos, actas con hashes
  incorrectos y compatibilidad de manifiestos históricos.
- Ruff y formato pasan en `src/trinity/viz`, pruebas, muestras y QCD.
- QCD completa **818 comprobaciones finitas** y su auditoría técnica: PDF de
  38 páginas, fuentes esperadas, integridad y ausencia de TeX sin renderizar.
- La muestra integral se renderiza en perfil base y autoral. Las mediciones del
  PDF completo confirman cuerpo a 15 pt entre líneas, margen izquierdo de
  73,70079 pt, sangría de 14,173226 pt y separación bibliográfica entre entradas
  de 16,5 pt. El logo autoral mide 79,370079 pt (2,8 cm) y mantiene posición.
- Se inspeccionaron las páginas renderizadas de la muestra, atlas y QCD. Se
  corrigieron la ruta de bibliografía, las fuentes del perfil base y la composición
  del diagrama del atlas para alcanzar rótulos de al menos 9 pt.
- El wheel incluye configuración, filtros, plantillas, estilos, CSL y logo;
  se comprueba su preparación de recursos desde una extracción independiente.
- TVS y QCD conservan archivos de fuentes sin entradas duplicadas y se reconstruyen
  en raíces aisladas, usando el mismo entorno bloqueado y las fuentes autorizadas.

Ediciones de comprobación en `output/tvs/consolidation-*` y
`output/qcd/v0.3.0/consolidation*`. Los archivos permanecen ignorados por Git.
La construcción no sobrescribe ediciones anteriores ni altera resultados científicos.

## Límites de la verificación

El navegador de revisión rechazó el protocolo `file:` para el HTML local.
Se completaron los controles estructurales, pero la revisión visual en navegador,
en móvil y con teclado permanece pendiente. No se atribuye esa revisión a las
pruebas automáticas ni a la inspección del PDF.

El CI público quedó configurado para ejecutar la suite, construir la muestra base
y conservar PDF, HTML, informes y páginas PNG. No se ejecutó remotamente desde
esta sesión. El perfil autoral se comprobó localmente con fuentes originales;
Michelangelus no se redistribuye. Su apariencia en HTML requiere la fuente instalada
en el equipo lector; QCD incorpora Courier Prime con su licencia verificada.

La aprobación científica y editorial humana sigue **PENDIENTE**. Los renders,
mediciones y revisión asistida no constituyen una firma de aprobación.
