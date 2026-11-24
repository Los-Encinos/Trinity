# Publicación del programa TU

El constructor lee una revisión agregada congelada; no ejecuta experimentos. Compone PDF y HTML con el sistema TVS autoral r4, las fuentes originales y el recurso canónico. Courier Prime y su licencia se conservan en `fonts/`; Michelangelus se utiliza desde la instalación local y no se redistribuye.

```powershell
uv run --locked --extra visualization python publication/tu/program_v0.1.0/build.py --analysis REVISION_AGREGADA --output DESTINO_NUEVO
```

Requiere Quarto, Typst incluido en Quarto, Poppler para revisión visual, fuentes originales Michelangelus y TeX Gyre, y el entorno bloqueado del repositorio. Usa Matplotlib para series cuantitativas y PyVista para una instancia espacial archivada, si existe una principal espacial completa. Ningún punto de una condición pendiente se inventa para completar una curva.

Cada salida conserva datos, inventarios, recursos editoriales y un paquete de fuentes de redacción. Este paquete no sustituye los bundles científicos del programa; éstos contienen snapshots, workers, entradas, intentos y replay. La revisión visual del PDF y HTML concreto se registra después de renderizar. No se genera aprobación humana automática.
