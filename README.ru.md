# EKZA Space · Визуальная разработка

[English](README.md) · [Логотипы EKZA](brand/logo/) · [Кадры](frames/README.md) · [Промпты](prompts/README.md) · [Риг Orbit](models/orbit/README.md) · [Котёнок](models/orbit-kitten/) · [Следующий выпуск](studies/README.md)

**Как далеко можно зайти в превращениях, чтобы зритель всё ещё узнавал героя?** В первой истории меняется материал. Во второй двое друзей примеряют лица друг друга. Следить за ними помогают три простые формы, ромашка и старая оранжевая куртка.

| Капля | Ромашка | Хлопок | Орбита |
| :---: | :---: | :---: | :---: |
| [![Герой на циклораме](web/thumbs/frames-bloom-01-studio.webp)](frames/bloom/01-studio.webp) | [![Мох и цветок](web/thumbs/frames-bloom-04-daisy.webp)](frames/bloom/04-daisy.webp) | [![Взрыв цвета](web/thumbs/frames-bloom-08-colour.webp)](frames/bloom/08-colour.webp) | [![Радужное кольцо](web/thumbs/frames-bloom-10-orbit.webp)](frames/bloom/10-orbit.webp) |

## 01 · Одна капля

Чёрный герой стоит на белой циклораме. Капля касается его головы. На крошечном острове проклёвывается росток. Герой ловит каплю, зеленеет и решает поделиться находкой. От хлопка загораются мосты между мирами. Радуга замыкает круг и возвращает зрителя к [знаку EKZA](brand/ekza.webp).

[Циклорама](keys/bloom/04-studio.webp) → [Росток](keys/bloom/02-sprout.webp) → [Трава](keys/bloom/01-grass.webp) → [Острова](keys/bloom/03-festival.webp) → [Завершение](keys/bloom/orbit-entry.png)

## 02 · Чья это мордочка?

При первом обмене котёнок получает ромашку, синяя улыбка оказывается в капюшоне. Куртки остаются на тех же героях. Друзья переглядываются, крутятся и взлетают уже в новых костюмах.

| Примерка | Обмен | Реакция | Прыжок |
| :---: | :---: | :---: | :---: |
| [![Синий герой и котик](web/thumbs/frames-swap-01-try.webp)](frames/swap/01-try.webp) | [![Искра меняет лица](web/thumbs/frames-swap-02-cross.webp)](frames/swap/02-cross.webp) | [![Оба смеются](web/thumbs/frames-swap-03-laugh.webp)](frames/swap/03-laugh.webp) | [![Яичница и аксолотль](web/thumbs/frames-swap-04-lift.webp)](frames/swap/04-lift.webp) |

Сравни [заданную позу](keys/swap/02-swap.webp), [реакцию в кадре](frames/swap/03-laugh.webp) и [режиссуру движения](prompts/used/02-04-action.txt). Обрати внимание, сколько времени оставлено на то, чтобы друзья рассмотрели друг друга.

## 03 · Порталы

[![Синий проводник над площадью с порталами](web/thumbs/keys-portals-world-portal.webp)](keys/portals/world-portal.jpg)

[Оригинальный фон главной EKZA](keys/portals/world-portal.jpg) задаёт начало истории об OMOBA. Синий проводник переводит взгляд на светящееся кольцо. Камера спускается по мосту к авторам персонажа, а затем следует за героем через портал в игру. В исходном JPEG 1920 × 1071 нет текста и карточек сайта.

## Orbit Kitten · EKZA Studio

[![Котёнок в лавандовом худи в прыжке](web/thumbs/models-orbit-kitten-Orbit-Kitten.webp)](models/orbit-kitten/)

[Котёнок из сцены обмена](cast/02-kitten.webp) получил голову и две дуги от Orbit. У него [свой риг и четырёхсекундное приветствие](models/orbit-kitten/). Скачай [интерактивное превью](models/orbit-kitten/Orbit-Kitten.html) для просмотра без сети или открой [сцену Blender](models/orbit-kitten/Orbit-Kitten.blend), [проект Studio](models/orbit-kitten/Orbit-Kitten.ekzanim) или [GLB с анимацией](models/orbit-kitten/Orbit-Kitten.glb).

## Как смотреть и продолжать

- Скачай репозиторий и открой **[index.html](index.html)** в браузере. Поиск работает без интернета. Нажми на кадр, чтобы увидеть промпт, порядок входных изображений и близкие варианты.
- На GitHub открой [атлас из 42 изображений](frames/README.md) и [каталог 25 промптов](prompts/README.md). В первом выпуске исходные опорные кадры квадратные. Основной формат показа — 9:16. Для 16:9 есть своя траектория камеры.
- В [комплекте логотипов](brand/logo/) есть [объёмный](brand/logo/EKZA.svg), [чёрный](brand/logo/EKZA-Black.svg) и [белый](brand/logo/EKZA-White.svg) SVG, отдельные знак и надпись, иконки, прозрачные PNG и файлы для печати.
- Для работы с силуэтом есть [Blender](models/orbit/Orbit-Rig.blend), [GLB](models/orbit/Orbit.glb) и [инструкция по управлению](models/orbit/Guide.md). Мимика и костюмы представлены изображениями.
- Для новой идеи прочти [правила стиля](docs/style.md), [разбор камеры и стыков](docs/camera.md) и [инструкцию для следующего автора](AGENTS.md). Черновик создаётся командой `python3 tools/catalog.py new 04-echo`.

В Git храним кадры, модели, запросы и решения авторов. Видео, аудио, служебные идентификаторы и личные референсы остаются в рабочем проекте.
