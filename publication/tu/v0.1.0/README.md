# Resultados piloto TU-0.1 · edición TVS

Esta publicación consume la evidencia inicial de los pilotos, sin ejecutar ni
reanudar campañas. Aplica la norma editorial oficial 3.3 y los recursos
compartidos TVS r4 mediante `trinity.viz.editorial.prepare_resources`.

```powershell
uv run --locked --extra visualization python publication/tu/v0.1.0/build.py --output DESTINO_NUEVO
```

Requiere las fuentes originales instaladas Michelangelus y TeX Gyre, el caché
Courier Prime verificado de `tmp/qcd030-fonts`, Quarto y Graphviz. No instala
fuentes ni altera los motores. Los pesos originales de Michelangelus no se
redistribuyen; Courier Prime conserva su licencia OFL.

El build produce PDF y HTML, catorce figuras PNG/SVG con datos y procedencia,
tablas continuadas, inventarios y un archivo de fuentes para reconstrucción
editorial con `--frozen`. Ese archivo permite volver a dibujar y componer la
publicación; los bundles científicos completos originales se identifican en la
procedencia y se conservan aparte. No se afirma que el ZIP editorial sustituya
su replay experimental.

Las figuras separan resultados empíricos, esquema conceptual, geometría de una
entrada archivada y proyecciones de ingeniería. Las cinco instancias son las
unidades independientes; no se cuentan como tales episodios, scores,
calentamientos ni repeticiones temporales. Los timeouts, ausencias y controles
no admitidos siguen explícitos.

Las únicas extensiones editoriales completan el negro de Quarto y la negrita
original de las etiquetas de figuras/tablas. No cambian las medidas canónicas.
Los manifiestos registran verificación técnica y revisión visual del agente por
separado de la aprobación científica/editorial humana; esta última no se inventa.

`review.py` verifica las salidas de Poppler y los hashes después del render.
La revisión visual debe examinar portada, gráficos, fórmulas, bibliografía,
cabeceras continuadas y HTML en escritorio/móvil antes de entregar una edición.
