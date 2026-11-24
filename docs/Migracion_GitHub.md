# Migración del historial de Trinity a GitHub

El repositorio científico conserva los doce commits de la rama principal original. Los identificadores cambiaron donde las dos evidencias ZIP se retiraron del historial Git para distribuirlas desde GitHub Releases. La autoría, las fechas, los mensajes y las relaciones entre commits se verificaron durante la migración.

El corte histórico previo a incorporar los avances locales correspondía a 6a37ad15990efbdc40d40ea8dc40c9b2a42a5ee1. Su revisión migrada es ac71810e6878d895f47c750f2cd8a2d62a0468ea.

Cuando una evidencia mencione una revisión previa, consultar el [mapa de revisiones](migracion_github.csv). Las referencias históricas en los archivos de procedencia conservan el identificador registrado durante la corrida.

## Evidencias conservadas

| Ruta | Bytes | SHA-256 |
| --- | ---: | --- |
| artifacts/poisson_v0_4_regional_validation/evidence.zip | 554216286 | 7e9019bb98b59b3c67764a71b2adb90b854e0371f9b6f95a9435d5034c14a0d2 |
| artifacts/trinity_optimization_run01_evidence.zip | 1141241291 | 757c6b0083b1af2f1b8de3bf5b206daedb6dc8038515d6b0d58b8bbe05cded00 |

Descargar los dos ZIP de la [Release de evidencias](https://github.com/germann-ux/Trinity/releases/tag/evidencias-migracion-20261124). Colocar cada archivo en la ruta indicada en la tabla y comprobar su SHA-256.

| Archivo adjunto | Ruta en el clon |
| --- | --- |
| trinity_optimization_run01_evidence.zip | artifacts/trinity_optimization_run01_evidence.zip |
| poisson_v0_4_regional_validation_evidence.zip | artifacts/poisson_v0_4_regional_validation/evidence.zip |


El informe summary.md de la línea base arquitectónica conserva los finales de línea registrados en su manifiesto. La regla específica de Git protege el SHA-256 de referencia en nuevos clones.
