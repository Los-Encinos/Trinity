# Resultados TU al corte del 14 de noviembre de 2026

Edición científica en español bajo el sistema editorial Trinity TVS, perfil
autoral. Conserva once condiciones principales completas y el piloto que estaba
activo al decidir el cierre, identificado por separado. No lanza campañas ni
modifica fuentes científicas congeladas.

## Ejecución

Desde la raíz de Trinity, con el entorno bloqueado y las fuentes originales:

```powershell
.venv/Scripts/python.exe publication/tu/results_20261114_v001/build.py --program results/tu_main_program_20261113_v001 --output output/pdf/NUEVA_EDICION --wait-for-closure
```

La opción de espera no importa bibliotecas de análisis ni renderizado hasta que
el supervisor externo haya cerrado la campaña activa y retirado el coordinador.
El directorio de salida debe ser nuevo. Un cambio de los módulos del editor
después de iniciarlo exige reiniciar ese proceso editorial.

`experiments/tu/close_scope.py` es un mecanismo externo de cierre: identifica
procesos por PID y hora de creación, impide nuevas admisiones suspendiendo sólo
el coordinador y observa la campaña activa hasta su terminación. Conserva la
intervención en `scope-closure/`; no pretende reconstruir telemetría anterior al
traspaso. Nunca debe iniciarse una segunda instancia del supervisor.

## Insumos y entregables

- `extract.py`: auditoría, copias identificadas por hash y agregación de las tres
  repeticiones dentro de cada instancia.
- `figures.py`: figuras Matplotlib, esquema Graphviz y escena PyVista de una
  entrada científica real, con tablas fuente.
- `tables.py`: cobertura, contrastes, recursos, óptimos certificados, fracciones
  realizadas, censura y catálogo de métricas.
- `narrative.py`: exposición de observaciones, interpretación y límites.
- `build.py`: composición TVS, Quarto HTML/PDF, comprobaciones y archivo de redibujo.

La familia Holm original se conserva por experimento sobre contrastes primarios
de condiciones base, incluidos los que carecen de datos. Las sensibilidades son
exploratorias. Los códigos no aplicables no se transforman en cero.

El resultado incluye PDF, HTML, figuras, CSV, insumos congelados, manifiestos y
`sources.zip`. El archivo editorial no sustituye los bundles científicos crudos.
`REBUILD.md` explica cómo redibujar desde `--frozen` sin ejecutar experimentos.
La revisión visual del agente se registra con hashes del PDF y HTML. La
aprobación científica y editorial humana permanece pendiente.

No se infiere escalabilidad a partir de tamaños previstos. T07 distingue
ejecuciones válidas, utilidad parcial y ausencia de resolución global; P03
conserva el control escalar equivalente al modelo QCD coherente.
