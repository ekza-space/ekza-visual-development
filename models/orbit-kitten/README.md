# Orbit Kitten

[Blender](Orbit-Kitten.blend) · [EKZA Studio](Orbit-Kitten.ekzanim) · [Animated GLB](Orbit-Kitten.glb) · [Offline 3D viewer](Orbit-Kitten.html) · [Transparent PNG](Source/Pose-Alpha.png)

[![Orbit Kitten in a lavender hoodie, caught at the top of the jump](Orbit-Kitten.png)](Orbit-Kitten.png)

The [kitten from the swap](../../cast/02-kitten.webp) borrows its head, arms and legs from the [Orbit logo rig](../orbit/Orbit-Rig.blend). The hoodie, ears, face and drawstrings have their own geometry. **Hop and Hello** is a four-second loop at 30 fps. All four files above work independently.

## Как открыть

- **Посмотреть в 3D.** Скачай [Orbit-Kitten.html](Orbit-Kitten.html) целиком и открой локально в браузере с WebGL 2. Модель и Three.js встроены в страницу. Вращай котёнка, переключай модель и скелет или перетаскивай границу в режиме сравнения. Пробел ставит клип на паузу, стрелки переключают кадры.
- **Изменить анимацию.** В [EKZA Studio](https://studio.ekza.io/) открой [Orbit-Kitten.ekzanim](Orbit-Kitten.ekzanim) как проект. В нём 26 контроллеров, 53 кривые и 2 085 ключей. Моргание, уши, язык и шнурки анимированы.
- **Изменить модель.** В Blender 5.0 открой [сцену](Orbit-Kitten.blend), выбери `Orbit | animator` и перейди в Pose Mode. Включи In Front для работы сквозь модель. Вращение костей FK управляет лапами, высота прыжка задаётся перемещением hips. Шесть текстур упакованы. Ворс и студийный свет видны при рендере F12.
- **Импортировать в движок.** [GLB](Orbit-Kitten.glb) содержит скелет, материалы, текстуры и клип. Высота в исходной позе 0,938 м, вверх направлена ось Y, вперёд +Z. В модели 54 220 вершин и 104 758 треугольников. Ворс Blender остаётся в исходной сцене.

| Поза | Blender | Studio |
| --- | ---: | ---: |
| Знакомство | 1 | 0 |
| Присед | 42 | 41 |
| Отрыв | 45 | 44 |
| Верхняя точка | 58 | 57 |
| Приземление | 71 | 70 |
| Приветствие | 94 | 93 |
| Замыкание цикла | 121 | 120 |

## Rebuild the scene

Work in a copy of the repository. These commands replace the Blender scene and the GLB in that copy. The base rig is read from the sibling `orbit` directory. Blender 5.0.1 includes the required NumPy runtime.

```sh
cd models/orbit-kitten
blender -b --factory-startup --python-exit-code 1 -P Source/yarn.py
blender -b --factory-startup --python-exit-code 1 -P Source/build.py -- export save
```

[Geometry and controls](Source/build.py) · [Animation keys](Source/motion.py) · [Textures](Source/yarn.py) · [Fibres](Source/fuzz.py) · [Lighting](Source/stage.py) · [Export](Source/gltf.py) · [Transparent render](Source/portrait.py)

The Studio project and offline viewer each embed the released GLB. Update them together if the model changes. Check the result with `python3 tools/catalog.py check` from the repository root after staging. Keep personal VRM exports, rendered video, caches and local paths out of Git.

## Offline viewer source

[Viewer controls](Viewer/app.js) · [Page template](Viewer/index.html) · [Build script](Viewer/build.js)

The standalone page contains the character, the white EKZA wordmark, Three.js and its MIT notice. To rebuild it in the same working copy, set ST to an absolute path to an installed ekza-studio workspace with Three.js 0.186.1 and Rolldown. Run `node Viewer/build.js` from models/orbit-kitten with Node.js 22.7 or later.
