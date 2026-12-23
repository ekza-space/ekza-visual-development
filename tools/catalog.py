#!/usr/bin/env python3
"""Build the two GitHub indexes and the offline viewer data. No network calls."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STILL = {".webp", ".png", ".jpg", ".jpeg"}
GROUPS = {"bloom": "One Drop", "swap": "Whose face is this?", "keys": "Art direction",
          "cast": "Expressions", "model": "Orbit", "brand": "Identity"}
ALLOWED = STILL | {".blend", ".glb", ".css", ".html", ".js", ".py", ".md", ".json", ".txt", ".tsv"}


def require(value, message):
    if not value:
        raise SystemExit(message)


def asset(name):
    p = ROOT / name
    require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT)
            and not Path(name).is_absolute() and ".." not in p.parts, f"Missing or unsafe link: {name}")
    return p


def thumb(file):
    return "web/thumbs/" + Path(file).with_suffix("").as_posix().replace("/", "-") + ".webp"


def stamp(frame, fps):
    return f"{frame//fps:02d}:{frame%fps:02d}"


def check_logo(path, content):
    """Keep the extra artwork formats local to the logo kit."""
    if path.suffix == ".svg":
        require(path.parent in {Path("brand/logo"), Path("brand/logo/Sign"), Path("brand/logo/Wordmark")}, path)
        ns = "{http://www.w3.org/2000/svg}"
        tags = {ns + tag for tag in ("svg", "title", "g", "path", "defs", "linearGradient", "radialGradient", "stop")}
        require(b"<!DOCTYPE" not in content and b"<?xml-stylesheet" not in content, path)
        root = ET.fromstring(content)
        require(root.tag == ns + "svg" and root.find(".//" + ns + "path") is not None, path)
        for node in root.iter():
            require(node.tag in tags, path)
            for key, value in node.attrib.items():
                require(not key.lower().startswith("on") and key not in ("style", "href", "{http://www.w3.org/1999/xlink}href"), path)
                if "url(" in value.lower():
                    require(re.fullmatch(r"url\(#[a-zA-Z0-9_-]+\)", value), path)
    else:
        signatures = {".pdf": b"%PDF-", ".eps": b"%!PS-Adobe-3.0 EPSF-"}
        require(path.parent == Path("brand/logo/Print") and path.suffix in signatures
                and content.startswith(signatures[path.suffix]), path)


def studio_project(path):
    """Only accept native Studio documents that embed the adjacent public GLB."""
    require(path.relative_to(ROOT).parts[0] == "models", path)
    glb = asset(path.relative_to(ROOT).with_suffix(".glb")).read_bytes()
    digest = hashlib.sha256(glb).hexdigest()
    model = f"assets/{digest}.glb"
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        require(len(entries) == 3 and set(archive.namelist()) == {
            "manifest.json", "project.json", model
        }, path)
        require(all(i.file_size <= (len(glb) if i.filename == model else 8_000_000)
                    for i in entries), path)
        manifest = archive.read("manifest.json")
        project = archive.read("project.json")
        meta = json.loads(manifest)
        require(meta["format"] == "ekza-animator-project" and
                json.loads(project)["format"] == "ekza-animator-doc", path)
        require(len(meta["assets"]) == 1 and meta["assets"][0]["path"] == model and
                meta["assets"][0]["sha256"] == digest and archive.read(model) == glb, path)
    return b"\n".join([manifest, project, glb])


def tracked():
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    names = set(raw.decode().strip("\0").split("\0"))
    for name in sorted(names):
        p = asset(name)
        require(not set(Path(name).parts).intersection({"private-local", ".work", "private", "local"}), name)
        vector = p.suffix in {".svg", ".eps", ".pdf"}
        studio = p.suffix == ".ekzanim"
        require(name in (".gitignore", ".gitattributes") or p.suffix.lower() in ALLOWED or vector or studio, name)
        if studio:
            require(str(Path(name).with_suffix(".glb")) in names, name)
        head = studio_project(p) if studio else p.read_bytes()
        if vector:
            check_logo(Path(name), head)
        require(head[4:8] != b"ftyp" and not head.startswith((b"PK\x03\x04", b"\x1aE\xdf\xa3", b"GIF8"))
                and head[8:12] not in (b"AVI ", b"WAVE"), "Media or archive: " + name)
        if p.suffix == ".webp":
            require(head[:4] == b"RIFF" and head[8:12] == b"WEBP" and
                    not (head[12:16] == b"VP8X" and head[20] & 2), "Expected a still: " + name)
        if p.suffix == ".png":
            require(head.startswith(b"\x89PNG") and b"acTL" not in head[:head.find(b"IDAT")], name)
        if p.suffix == ".glb":
            require(head[:4] == b"glTF", name)
        if p.suffix == ".blend" and head.startswith(b"\x28\xb5\x2f\xfd"):
            require(shutil.which("zstd"), "Install the zstd CLI to inspect packed Blender paths")
            head = subprocess.check_output(["zstd", "-dcq", p])
        if p.suffix in STILL:
            require(b"hf-job-id" not in head, "Job metadata: " + name)
        if name != "tools/catalog.py":
            require(not re.search(rb"(?i)/users/|/var/folders/|/home/|https?://\S+\?[^ ]*signature=|github_pat_|ghp_[a-z0-9]{30}|hf-job-id|bearer [a-z0-9._-]{16}", head), "Review metadata: " + name)
        if p.suffix == ".md":
            for link in re.findall(r"\]\(([^)\n]+)\)", head.decode()):
                if link.startswith(("#", "https://")):
                    continue
                target = (p.parent / link.split("#")[0]).resolve().relative_to(ROOT)
                require(str(target) in names or any(s.startswith(str(target)+"/") for s in names),
                        f"Missing in Git: {name} → {target}")
    return names


def compile_catalog(update=False, previews=False):
    data = json.loads(asset("catalog.json").read_text(encoding="utf-8"))
    images, prompts = data["images"], data["prompts"]
    files, ids = {i["file"] for i in images}, {p["id"] for p in prompts}
    for p in prompts:
        require(re.fullmatch(r"[0-9a-z-]+", p["id"]), "Expected a lowercase prompt ID")
        if p["state"] == "used":
            require(p["text_file"] == "prompts/used/" + p["id"] + ".txt", p["id"])
            require(p.get("result") or any(i.get("prompt")==p["id"] for i in images), "No visual for " + p["id"])
        else:
            require(any(o["id"]==p.get("variant_of") and o["state"]=="used" for o in prompts), p["id"])
    require(len(files) == len(images) and len(ids) == len(prompts), "Duplicate catalog entry")
    needed = {"index.html", "web/style.css", "web/viewer.js", "catalog.json"}
    needed.update(v for v in data["models"].values() if isinstance(v, str))
    frames = ["# EKZA Space · Frame library", "",
              "Select a still to open the full image. Time is second:frame at 24 fps, counting from zero in each edit. The key art and the edited frames are listed separately.", ""]
    for group, title in GROUPS.items():
        frames.extend([f"## {title}", "", "| Preview | Direction | Prompt |", "| --- | --- | --- |"])
        for image in (i for i in images if i["group"] == group):
            path = image["file"]
            require(Path(path).suffix in STILL and image.get("source", path) in files, path)
            source = asset(path)
            preview = thumb(path)
            if previews:
                target = ROOT / preview
                target.parent.mkdir(parents=True, exist_ok=True)
                width = "396" if group in ("bloom","swap","keys") else "336"
                subprocess.run(["cwebp", "-quiet", "-q", "86", "-resize", width, "0", source, "-o", target], check=True)
            needed.update((path, preview))
            image["thumb"] = preview
            moment = ""
            if "frame" in image:
                moment = f" · {stamp(image['frame'],data['fps'])} · f{image['frame']}"
            label = image["title"]
            text = "—"
            if "prompt" in image:
                key = image["prompt"]
                require(key in ids, key)
                text = f"[{key}](../prompts/used/{key}.txt)"
            note = image["note"]
            if downloads := image.get("downloads"):
                needed.update(downloads.values())
                note += "<br>" + " · ".join(f"[{label}](../{file})" for label, file in downloads.items())
            frames.append(f'| [<img width="132" alt="{label}" src="../{preview}">](../{path}) | **{label}**{moment}<br>{note} | {text} |')
        frames.append("")
    require(all(i["group"] in GROUPS for i in images), "Unknown image group")
    lines = ["# EKZA Space · Prompt library", "",
             "The original text files retain their wording. For each prompt, use the images in numbered order. The recorded model is shown for the original takes. Model names on draft prompts are suggestions.", "",
             "The blue portrait marked *stand-in* comes from the finished design. The private reference used for the first fitting is excluded. For continuity, start from the [finished pair](../keys/swap/01-faces.webp).", ""]
    for state, ratio, title in (("used",None,"Original prompts"), ("draft","9:16","Portrait studies"), ("draft","16:9","Landscape studies")):
        lines.extend([f"## {title}", "", "| Prompt | Settings | References in order | Image |", "| --- | --- | --- | --- |"])
        for r in prompts:
            opt = r["parameters"]
            if r["state"] != state or (ratio and opt["aspect_ratio"] != ratio):
                continue
            refs = []
            for n, ref in enumerate(r["references"], 1):
                path = ref["file"]
                require(path in files, path)
                suffix = " · *stand-in*" if ref.get("substitute") else ""
                refs.append(f"{n}. [{ref['role']} · {Path(path).stem}](../{path}){suffix}")
            result = "Motion"
            if "result" in r:
                require(r["result"] in files, r["result"])
                result = "[Open](../" + r["result"] + ")"
            elif state == "draft":
                result = "Draft"
            prompt = r["text_file"]
            needed.add(prompt)
            require(r.get("variant_of",r["id"]) in ids, prompt)
            r["text"] = asset(prompt).read_text(encoding="utf-8")
            args = [r["model"],opt["aspect_ratio"],opt["resolution"]]
            if "duration" in opt:
                args.append(str(opt["duration"])+"s")
            lines.append(f'| [{r["title"]}]({prompt.removeprefix("prompts/")}) | {" · ".join(args)} | {"<br>".join(refs)} | {result} |')
        lines.append("")
    require(all(r.get("text") for r in prompts), "Invalid prompt or state")
    artifacts = {"web/data.js":"window.EKZA = "+json.dumps(data,ensure_ascii=False,indent=2)+"\n",
                 "prompts/README.md":"\n".join(lines), "frames/README.md":"\n".join(frames)}
    for path, text in artifacts.items():
        if update:
            (ROOT/path).write_text(text,encoding="utf-8")
        else:
            require(asset(path).read_text(encoding="utf-8") == text, "Out of date. Run build for " + path)
    for path in needed:
        asset(path)
    if not update:
        missing = (needed | set(artifacts)) - tracked()
        require(not missing, "Missing in Git: " + str(missing))
    models = [f for f in needed if Path(f).suffix in {".glb", ".blend"}]
    print(f"OK · {len(files)} images · {len(ids)} prompts · {len(models)} models")


def study(slug):
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,56}",slug), "Use a short lowercase slug")
    base = ROOT / "studies" / slug
    require(not base.exists(), "Choose a new study name")
    base.mkdir(parents=True)
    for original, name in (("study.md","README.md"),("performance.txt","PROMPT.txt")):
        text = asset("templates/"+original).read_text(encoding="utf-8")
        if original == "study.md":
            text = text.replace("(../frames/", "(../../frames/").replace("(performance.txt)", "(PROMPT.txt)")
        (base/name).write_text(text.replace("{slug}",slug),encoding="utf-8")
    print(str(base.relative_to(ROOT)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command",required=True)
    sub.add_parser("check")
    sub.add_parser("build").add_argument("--previews", action="store_true")
    sub.add_parser("new").add_argument("slug")
    opt = cli.parse_args()
    if opt.command == "new":
        study(opt.slug)
    else:
        compile_catalog(opt.command == "build", getattr(opt, "previews", False))
