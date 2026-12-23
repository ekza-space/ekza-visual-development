# EKZA Space · Visual development

Start with [the storyboards](README.md) or [the Russian edition](README.ru.md). Read the [style guide](docs/style.md) and [camera notes](docs/camera.md). Open `index.html` locally for the reference browser.

1. Find the nearest shot in [the stills index](frames/README.md). In [catalog.json](catalog.json), match its `prompt` to a recipe ID and load the UTF-8 file at `text_file`. Paths start at the repository root. Preserve the order and role of every reference. Entries marked `substitute` use a public stand-in. Entries marked `draft` have not been tested.
2. Keep the free-floating head, arched arms, separate legs and narrow air gaps. Frame for 9:16 first. Check both faces and the hand contact again in 16:9. The approved lettering lives in [brand/ekza.webp](brand/ekza.webp).
3. Start a new experiment with `python3 tools/catalog.py new 03-echo` using a unique name. Record what changed and why. Keep original prompts and prior stills intact. Follow [the studio workflow](studies/README.md) when integrating selected work.
4. Store only shareable stills, models and source text. Keep video, sound, private references, credentials, service identifiers, private conversations and render caches outside Git. Check packed resources and file paths in new Blender files.
5. Refresh the indexes after catalog edits. Review the staged files, run `python3 tools/catalog.py check`, then check the staged diff and attribution before publication.

The [base Orbit rig](models/orbit/) controls the sign. [Orbit Kitten](models/orbit-kitten/) adds its own pose rig, face, ears and hoodie. Keep its Studio project paired with the matching GLB. The offline viewer embeds a copy of the GLB. Keep author-only VRM exports local.
