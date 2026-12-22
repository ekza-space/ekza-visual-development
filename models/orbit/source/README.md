# Исходники Orbit

Для работы с ригом достаточно открыть `Orbit-Rig.blend`. Управление описано в [Guide.md](../Guide.md). Скрипты нужны для повторной сборки модели по заданным профилям и для проверки экспорта.

## Сборка

Запускайте команды в копии папки проекта с файлом Guide.md и каталогом source. Скрипты сборки перезаписывают одноимённые результаты. Проверено в Blender 5.0.1 с его встроенным Python и NumPy.

```sh
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b --factory-startup --python-exit-code 1 -P source/build.py -- master
"$BLENDER" -b --factory-startup --python-exit-code 1 -P source/build.py -- glb
```

Профили фигур заданы в form.py в координатах референса 1254 × 1254. За скелет, управляющие контуры и веса отвечает puppet.py, за ключи приветствия — motion.py. В studio.py строятся карты освещения, фон, материалы и эффекты композитинга. В deliver.py настраиваются сцены и экспорт.

В Blender используется сохранение объёма при деформации. Для GLB скрипт bake.py вычисляет движение поперечных сечений в каждом кадре и выбирает дополнительные кости там, где они нужны для передачи сгиба. У GLB один клип, 217 экспортных костей, упрощённый материал с цветом вершин и без текстур. Для создания нового движения используйте исходную сцену в Blender.

## Проверка

```sh
"$BLENDER" -b --factory-startup Orbit-Rig.blend --python-exit-code 1 -P source/check.py
"$BLENDER" -b --factory-startup Orbit-Rig.blend --python-exit-code 1 -P source/verify_asset.py
assimp info Orbit.glb
```

check.py проверяет топологию, веса и пересечения базовых сеток, попадание в кадр и совпадение первого и последнего кадров. verify_asset.py проверяет ручки, данные GLB и отклонение деформированных вершин на всех кадрах до применения Subdivision Surface.
