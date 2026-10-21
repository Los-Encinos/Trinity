# Trinity · Edición Michelangelus autoral

Versión técnica: 0.1, 17 de octubre de 2026.
Autores: Germán Uriel Evangelista Martínez y Oved Alvarado Arvizu.

## Contenido

- Trinity_Arquitectura_Recursiva_v0.1.pdf: edición de lectura.
- Trinity_Arquitectura_Recursiva_v0.1.tex: fuente completa y editable.
- fonts/: los cuatro estilos originales de Michelangelus disponibles en el equipo del usuario.
- compilar.ps1: compilación local desde PowerShell.
- fuentes/: los dos documentos originales empleados para la composición.

Los siete dibujos están definidos en TikZ dentro del TeX. No necesitan archivos de imagen externos, Mermaid, acceso a la red ni un servicio de generación de imágenes para recompilar.

## Recompilar

Se requiere una distribución TeX actual con LuaLaTeX y los paquetes declarados en el preámbulo. Se emplean TeX Gyre Heros, Latin Modern Mono y TeX Gyre Termes Math como fuentes auxiliares. Michelangelus se carga desde fonts/; mantener esta carpeta junto al TeX. Respetar los derechos aplicables de las fuentes al redistribuir el paquete.

Desde esta carpeta:

    lualatex -interaction=nonstopmode -halt-on-error Trinity_Arquitectura_Recursiva_v0.1.tex
    lualatex -interaction=nonstopmode -halt-on-error Trinity_Arquitectura_Recursiva_v0.1.tex

Repetir si LaTeX solicita actualizar referencias. También puede ejecutarse compilar.ps1.

## Criterios de edición

Papel carta, una columna; márgenes de 2.3 cm arriba, 2.4 cm abajo y 2.6 cm a cada lado. Cuerpo Michelangelus 11/14 pt, negro sobre blanco; negrita y cursiva originales. Matemáticas en TeX Gyre Termes Math. Portada independiente, índice enlazado, encabezados, folios y tablas con cabeceras repetidas. El glosario denso usa 9/11.5 pt, excepción prevista por la guía editorial. Las partes se integran en la continuidad de un informe técnico; cada anexo principal comienza página.

Se conservan las marcas [A], [P], [D] y [V], la condición de borrador y las decisiones abiertas. Las figuras son explicativas; no convierten hipótesis en resultados verificados. Las referencias históricas del anexo D se transcriben del documento fuente, sin afirmar que sus antecedentes se hayan comprobado con material adicional.

## Verificación de la entrega

Compilación con LuaLaTeX; fuentes incrustadas; revisión visual de las páginas renderizadas. Se comprobó la conservación de las 16 secciones, los cinco anexos, los bloques de fórmulas independientes y los cuatro bloques de código. El documento contiene siete figuras y once tablas. La compilación final no presenta referencias indefinidas, caracteres ausentes ni cajas desbordadas.
