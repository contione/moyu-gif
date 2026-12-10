import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]


def revision(data):
    return hashlib.sha256(data).hexdigest()[:16]


def version_site(target, records, samples):
    def file_revision(path):
        return revision((target / path).read_bytes())

    for record in records:
        record["versions"] = {key: file_revision(record[key]) for key in
                              ("file", "poster", "chat", "emoji", "preview") if key in record}
        if record["id"] == "naiwa-dig-pit":
            record["sampleVersions"] = {sample.suffix[1:]: file_revision(sample.relative_to(ROOT)) for sample in samples}
    catalog = target / "data/gifs.json"
    catalog.write_bytes(json.dumps(records, ensure_ascii=False, separators=(",", ":")).encode())
    page = target / "index.html"
    html = page.read_text(encoding="utf-8")
    for path in ("favicon.svg", "styles.css", "app.js"):
        html = html.replace(f'"{path}"', f'"{path}?v={file_revision(path)}"')
    manifest = file_revision("data/gifs.json")
    html = html.replace('<html lang="zh-CN"', f'<html data-manifest="{manifest}" lang="zh-CN"')
    release = revision((html + file_revision("ATTRIBUTION.md")).encode())
    html = html.replace('<html data-manifest=', f'<html data-release="{release}" data-manifest=')
    html = html.replace('"assets/moyu-gifs.zip"', f'"assets/moyu-gifs.zip?v={release}"')
    page.write_text(html, encoding="utf-8")
    (target / "version.json").write_text(json.dumps({"release": release}), encoding="utf-8")


def main():
    records = json.loads((ROOT / "data/gifs.json").read_text(encoding="utf-8"))
    if not isinstance(records, list) or not records:
        raise ValueError("Manifest must be a non-empty array")
    seen = set()
    sources = []
    for record in records:
        identifier = record["id"]
        if not re.fullmatch(r"[a-z0-9-]+", identifier) or identifier in seen:
            raise ValueError(f"Invalid or duplicate id: {identifier}")
        seen.add(identifier)
        if not isinstance(record.get("title"), str) or not record["title"].strip():
            raise ValueError(f"Missing title: {identifier}")
        if not isinstance(record.get("category"), str) or not record["category"].strip():
            raise ValueError(f"Missing category: {identifier}")
        if not isinstance(record.get("tags"), list) or any(not isinstance(tag, str) for tag in record["tags"]):
            raise ValueError(f"Invalid tags: {identifier}")
        for field, pattern in (("file", r"assets/gifs/[a-z0-9-]+\.gif"), ("poster", r"assets/posters/[a-z0-9-]+\.(webp|png|jpg)")):
            relative = record[field]
            if not re.fullmatch(pattern, relative):
                raise ValueError(f"Unsafe asset path: {relative}")
            source = ROOT / relative
            if not source.is_file():
                raise FileNotFoundError(source)
            sources.append(source)
        gif = ROOT / record["file"]
        if gif.stat().st_size > 8 * 1024 * 1024:
            raise ValueError(f"GIF over 8 MB: {identifier}")
        with Image.open(gif) as image:
            if image.format != "GIF" or image.n_frames < 2:
                raise ValueError(f"Not animated GIF: {identifier}")
            if max(image.size) > 2048:
                raise ValueError(f"GIF too large: {identifier}")
            hashes = set()
            for frame in range(image.n_frames):
                image.seek(frame)
                hashes.add(hash(image.convert("RGB").tobytes()))
            if len(hashes) < 2:
                raise ValueError(f"All frames identical: {identifier}")
        with Image.open(ROOT / record["poster"]) as image:
            image.verify()
        if "preview" in record:
            relative = record["preview"]
            if relative != f"assets/previews/{identifier}.avif":
                raise ValueError(f"Invalid preview path: {identifier}")
            source = ROOT / relative
            with Image.open(source) as image:
                if image.format != "AVIF" or image.n_frames < 2 or source.stat().st_size >= 256000:
                    raise ValueError(f"Invalid animated AVIF preview: {identifier}")
                image.seek(image.n_frames - 1)
                image.load()
            sources.append(source)
        for field, directory, size, max_bytes in (("chat", "chat", 640, 8 * 1024 * 1024), ("emoji", "emojis", 128, 256_000)):
            if field not in record:
                continue
            relative = record[field]
            if relative != f"assets/{directory}/{identifier}.gif":
                raise ValueError(f"Unsafe {field} path: {relative}")
            source = ROOT / relative
            if not source.is_file() or source.stat().st_size >= max_bytes:
                raise ValueError(f"Missing or oversized {field}: {identifier}")
            with Image.open(source) as image:
                valid_size = image.size == (size, size) if field == "chat" else image.width == image.height and 64 <= image.width <= size
                if image.format != "GIF" or not valid_size or image.n_frames < 2 or image.info.get("loop") != 0:
                    raise ValueError(f"Invalid {field} GIF: {identifier}")
                hashes = set()
                duration = 0
                for frame in range(image.n_frames):
                    image.seek(frame)
                    hashes.add(hash(image.convert("RGB").tobytes()))
                    duration += image.info.get("duration", 0)
                if len(hashes) < 2 or duration <= 0:
                    raise ValueError(f"Missing animation in {field}: {identifier}")
            sources.append(source)
    upload_samples = []
    for ext, expected_format in (("gif", "GIF"), ("jpg", "JPEG")):
        sample = ROOT / f"samples/emoji-upload/naiwa-64.{ext}"
        with Image.open(sample) as image:
            if image.format != expected_format or image.size != (64, 64) or sample.stat().st_size >= 256_000:
                raise ValueError(f"Invalid upload sample: {sample}")
            if ext == "gif" and image.n_frames < 2:
                raise ValueError(f"Not animated: {sample}")
            for frame in range(getattr(image, "n_frames", 1)):
                image.seek(frame)
                image.load()
        upload_samples.append(sample)
    sources.extend(upload_samples)
    archive = ROOT / "assets/moyu-gifs.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for record in records:
            bundle.write(ROOT / record["file"], f"gifs/{record['id']}.gif")
            for field, directory in (("chat", "chat-large"), ("emoji", "emojis"), ("preview", "previews")):
                if field in record:
                    bundle.write(ROOT / record[field], f"{directory}/{Path(record[field]).name}")
        for sample in upload_samples:
            bundle.write(sample, f"emojis/naiwa-dig-pit-64{sample.suffix}")
        bundle.write(ROOT / "ATTRIBUTION.md", "ATTRIBUTION.md")
    target = ROOT / "_site"
    if target.exists():
        if target.resolve() != ROOT.resolve() / "_site" or target.is_symlink():
            raise ValueError("Unsafe build directory")
        shutil.rmtree(target)
    target.mkdir()
    for filename in ("index.html", "styles.css", "app.js", "favicon.svg", ".nojekyll", "ATTRIBUTION.md", "data/gifs.json", "assets/moyu-gifs.zip"):
        sources.append(ROOT / filename)
    for source in sources:
        destination = target / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    version_site(target, records, upload_samples)
    print(f"Validated {len(records)} animated GIFs, created ZIP and static site: {target}")


if __name__ == "__main__":
    main()
