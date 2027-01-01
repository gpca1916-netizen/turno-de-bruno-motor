# Motor 3D de Bruno (bruno3d v2)

Scripts de Blender que construyen al muñeco 3D de Bruno, su rig con animación y su ropa por conjuntos.

## Scripts

| Script | Qué hace |
| --- | --- |
| `p0_build.py` | Cuerpo: construye a Bruno en bloques low-poly con bisel, armature simple y renderiza 6 vistas. |
| `p1_anim.py` | Rig y animación: arma el armature con pesos, crea la animación y renderiza cuadros de prueba (modo `full` para los 192 cuadros). |
| `p2_ropa.py` | Ropa por conjuntos: cuerpo base en piel, prendas en colecciones `ROPA_*` y la función `VESTIR('base' | 'trabajo')` para vestir sin cambiar cuerpo ni rig. |

## Orden y ejecución

Se corren en orden, con Blender 5.3 en modo sin interfaz (`--background --python`). Cada uno recibe la carpeta de salida al final:

```
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python p0_build.py -- out
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python p1_anim.py -- out_anim
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python p2_ropa.py -- out3
```

Opcional: `p1_anim.py -- out_anim full` renderiza la animación completa (192 cuadros).

Los `.blend`, renders y logs que generan estos scripts no se suben al repo (están en `.gitignore`).
