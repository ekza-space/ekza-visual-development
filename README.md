# EKZA Space · Visual Development

[Русская версия](README.ru.md) · [EKZA logos](brand/logo/) · [Frame library](frames/README.md) · [Prompt library](prompts/README.md) · [Orbit rig](models/orbit/README.md) · [Orbit Kitten](models/orbit-kitten/) · [New study](studies/README.md)

**How much can a character change and still look like itself?** A floating head, an arc for arms and two stubby legs carry every scene. The first story changes their material. The second gives two friends the wrong faces.

| A drop | A garden | A high five | An orbit |
| :---: | :---: | :---: | :---: |
| [![The black figure looks up](web/thumbs/frames-bloom-01-studio.webp)](frames/bloom/01-studio.webp) | [![The grass figure balances a drop](web/thumbs/frames-bloom-04-daisy.webp)](frames/bloom/04-daisy.webp) | [![A rainbow bursts above two hands](web/thumbs/frames-bloom-08-colour.webp)](frames/bloom/08-colour.webp) | [![A rainbow wraps around the hero](web/thumbs/frames-bloom-10-orbit.webp)](frames/bloom/10-orbit.webp) |

## 01 · One Drop

A single bead of water lands on a black figure. Grass grows over the whole body. A daisy pops up just a beat late. When the figure shares the drop, a rainbow travels from island to island and folds back into the [original EKZA mark](brand/ekza.webp).

[Studio](keys/bloom/04-studio.webp) → [Sprout](keys/bloom/02-sprout.webp) → [Grass](keys/bloom/01-grass.webp) → [Archipelago](keys/bloom/03-festival.webp) → [Orbit entry](keys/bloom/orbit-entry.png)

The [world prompt](prompts/used/01-06-world.txt) describes the camera move. Compare the [frame before contact](frames/bloom/06-anticipation.webp) with [the very next frame](frames/bloom/07-contact.webp). The pause before the colour breaks makes the gesture readable.

## 02 · Whose Face Is This?

Watch the daisy and the orange jacket. The faces cross. The clothes stay put until both friends spin.

| First fitting | The swap | The double take | Lift-off |
| :---: | :---: | :---: | :---: |
| [![Blue and kitten](web/thumbs/frames-swap-01-try.webp)](frames/swap/01-try.webp) | [![Heads cross](web/thumbs/frames-swap-02-cross.webp)](frames/swap/02-cross.webp) | [![Both laugh](web/thumbs/frames-swap-03-laugh.webp)](frames/swap/03-laugh.webp) | [![Egg and axolotl jump](web/thumbs/frames-swap-04-lift.webp)](frames/swap/04-lift.webp) |

The [performance prompt](prompts/used/02-04-action.txt) takes five images in order. Compare the [planned pose](keys/swap/02-swap.webp) with the [reaction in the edit](frames/swap/03-laugh.webp).

[Ready](keys/swap/00-ready.webp) → [Discovery](keys/swap/01-discovery.webp) → [Crossed](keys/swap/02-swap.webp) → [New costumes](keys/swap/03-costumes.webp) → [Jump](keys/swap/04-jump.webp)

## 03 · World Portal

[![A floating blue guide above the ring and its radial bridges](web/thumbs/keys-portals-world-portal.webp)](keys/portals/world-portal.jpg)

The [original EKZA homepage background](keys/portals/world-portal.jpg) is the starting point for the OMOBA story. The blue guide looks down at a glowing ring. Follow one bridge to the people making a hero, then follow the hero through the gate. The source JPEG is 1920 × 1071 and contains no website copy or panels.

## Orbit Kitten · EKZA Studio

[![Orbit Kitten in a lavender hoodie jumping above the studio floor](web/thumbs/models-orbit-kitten-Orbit-Kitten.webp)](models/orbit-kitten/)

The [kitten from the swap](cast/02-kitten.webp) inherits its head, paws and legs from Orbit. The [editable character](models/orbit-kitten/) includes a 26-bone rig and a four-second greeting. Download the [offline viewer](models/orbit-kitten/Orbit-Kitten.html) to inspect its motion and skeleton, or open the [Blender scene](models/orbit-kitten/Orbit-Kitten.blend), [Studio project](models/orbit-kitten/Orbit-Kitten.ekzanim) or [animated GLB](models/orbit-kitten/Orbit-Kitten.glb).

## Inside the collection

| Material | What to look for |
| --- | --- |
| [EKZA logo kit](brand/logo/) | Editable [shaded](brand/logo/EKZA.svg), [black](brand/logo/EKZA-Black.svg) and [white](brand/logo/EKZA-White.svg) SVGs, separate symbols and lettering, small icons, transparent PNGs and print files. |
| [42 stills](frames/README.md) | 16 edited frames, 14 reference images, 6 expressions, 4 rig renders and 2 brand marks. Full-size files open from each thumbnail. |
| [25 prompts](prompts/README.md) | 11 production prompts and 14 untested adaptations for 9:16 and 16:9. Text, settings and reference order are linked. |
| [Blender](models/orbit/Orbit-Rig.blend) · [GLB](models/orbit/Orbit.glb) | The Orbit silhouette, a pose rig and a baked greeting. Facial expressions and clothing belong to the visual studies. |
| [Direction](docs/style.md) · [Camera](docs/camera.md) | Colour, scale, comic timing, the transition back to the mark and separate camera paths for the two formats. |
| [Catalog](catalog.json) · [Working guide](AGENTS.md) | Relative paths, prompts, reference roles and frame numbers. No account or original conversation needed. |

Download the repository and open **[index.html](index.html)** locally for the interactive gallery in Russian. Search the English prompt text, filter by aspect ratio, then open a still to see its references. The gallery works offline.

## Continue the series

```sh
python3 tools/catalog.py new 04-echo
```

The command creates a brief and a performance prompt in a new study folder. Keep each experiment in its own directory. [How to add a study](studies/README.md) explains the review process and catalog checks. Store only stills, models and text here. Video and audio masters stay outside Git.

The references are safe-to-share copies prepared from the EKZA project. The original personal avatar reference is represented by a portrait from the finished artwork. The [production notes](docs/camera.md) identify the substitution and distinguish generated keys from edited frames.
