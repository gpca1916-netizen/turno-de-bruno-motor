# Turno de Bruno — Motor

Repositorio del motor de producción de Turno de Bruno (canal de YouTube y TikTok de Christian Gómez, @elturno_de_bruno).

Aquí viven las reglas, la mecánica, los documentos de producción y el código del muñeco y escena 3D, para tenerlo seguro en internet. El proyecto local está en la PC (DESKTOP-DVN6HMS):

- `C:\Users\GOMEZ\Documents\Buffy\turno-de-bruno\` (proyecto, guiones, voz, videos, renders)
- `C:\Users\GOMEZ\Documents\Buffy\bruno3d\v2\` (muñeco 3D y animación)
- `C:\Users\GOMEZ\Documents\Buffy\herramientas\` (ver_video.py, canal.py, videos analizados)
- `C:\Users\GOMEZ\Documents\Buffy\ops\` (buffy.ps1, read.ps1, logs)

## Mapa del repo

| Ruta | Qué es |
| --- | --- |
| `docs/REGLAS_PRODUCCION.md` | Orden fijo de producción, reglas de guion/escena y límites de lo que sí y lo que no. |
| `docs/FORMULA_VIDEOS.md` | Estudio de los videos que Christian señaló como referencia. Solo inspiración de estructura. |
| `docs/MECANICA_CORPORAL.md` | Reglas de movimiento con peso, fases del levantamiento y checks automáticos. |
| `docs/HERRAMIENTAS.md` | Catálogo vivo de herramientas y equipos. |
| `docs/CALENDARIO_VIDEOS.md` | Lista detallada de videos: largos de 7+ min y Shorts de 30 s. |
| `motor/bruno3d/` | Constructor del muñeco, animación y partes, versión 3D low-poly. |
| `herramientas/` | Lector de video, catálogo de canal y limpieza de PC. |
| `skills/portero.md` | Skill portero de herramientas. |

## Orden fijo de cada video

1. Búsqueda de guion.
2. Mejora de guion.
3. Voz (Chatterbox en la PC, voz clonada `voz_entonada.wav`).
4. Animación para el guion (Blender 5.3, EEVEE, PC + RTX 2060).

Ningún video se salta pasos. Cada toma se diseña desde el guion para que se entienda aun sin voz ni subtítulos.

## Versión

- Motor: 0.01 Beta Preview (2027-01-01).
