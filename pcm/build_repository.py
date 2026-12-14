#!/usr/bin/env python3
"""Baut ein gemeinsames KiCad-PCM-Repository für alle Plugins von the78mole.

Die Plugins bleiben in ihren eigenen Repositories und veröffentlichen dort
je Release ein PCM-Paket (zip) und dessen Versionseintrag
(``*pcm-version.json``: version, download_url, download_sha256, ...). Dieses
Skript sammelt diese Einträge aus den GitHub-Releases aller in
``pcm/plugins.json`` genannten Repositories und schreibt daraus:

  repository.json   die Adresse, die man in KiCad einträgt
                    (Plugin- und Inhaltsverwaltung > Repositories verwalten)
  packages.json     alle Pakete mit ihren Versionen
  resources.zip     <identifier>/icon.png je Paket
  index.html        kurze Seite mit der Adresse für Menschen

Die Pakete selbst werden nicht kopiert: download_url zeigt weiter auf das
Release im Repository des Plugins. Die Beschreibung des Pakets (metadata.json)
und das Icon stammen aus dem Tag des neuesten aufgenommenen Releases, damit
sie zur angebotenen Version passen und nicht zu unveröffentlichtem Stand.

Aufruf:
  python pcm/build_repository.py --base-url URL [--out site]
         [--config pcm/plugins.json] [--schema pcm.v1.schema.json]

Ein Token in GH_TOKEN oder GITHUB_TOKEN hebt das Limit der GitHub-API an.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"
ZIP_DATE = (2020, 1, 1, 0, 0, 0)
REQUIRED = ("version", "download_url", "download_sha256", "download_size", "install_size")
STATUS_RANK = {"stable": 3, "testing": 2, "development": 1, "deprecated": 0}


# --- HTTP ----------------------------------------------------------------------

def fetch(url: str, *, api: bool = False) -> bytes:
    headers = {"User-Agent": "kicad-pcm-repository-builder"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if api:
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    if token and api:
        headers["Authorization"] = f"Bearer {token}"
    last: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers),
                                        timeout=60) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise
            last = exc
        except urllib.error.URLError as exc:
            last = exc
        time.sleep(2 ** attempt)
    raise SystemExit(f"{url}: {last}")


def releases(repo: str) -> list[dict]:
    """Alle Releases außer Entwürfen, neueste zuerst."""
    result: list[dict] = []
    page = 1
    while True:
        batch = json.loads(fetch(f"{API}/repos/{repo}/releases?per_page=100&page={page}",
                                 api=True))
        result.extend(r for r in batch if not r.get("draft"))
        if len(batch) < 100:
            return result
        page += 1


# --- Versionen -----------------------------------------------------------------

def version_key(entry: dict) -> tuple[int, ...]:
    nums = [int(n) for n in re.findall(r"\d+", entry["version"])[:3]]
    nums += [0] * (3 - len(nums))
    return (entry.get("version_epoch", 0), *nums)


def collect_versions(spec: dict) -> tuple[list[dict], str | None]:
    """Versionseinträge eines Plugins und der Tag des neuesten davon."""
    repo = spec["repo"]
    pattern = re.compile(spec.get("version_asset", r"pcm-version\.json$"))
    include_pre = spec.get("prereleases", True)
    found: dict[str, tuple[dict, str]] = {}

    for rel in releases(repo):
        if rel.get("prerelease") and not include_pre:
            continue
        tag = rel["tag_name"]
        assets = {a["name"]: a for a in rel.get("assets", [])}
        names = [n for n in assets if pattern.search(n)]
        if not names:
            continue  # Release ohne PCM-Paket (älter oder von Hand angelegt)
        if len(names) > 1:
            sys.exit(f"{repo} {tag}: mehrere Versionseinträge {names}")
        entry = json.loads(fetch(assets[names[0]]["browser_download_url"]))
        where = f"{repo} {tag}"
        for field in REQUIRED:
            if field not in entry:
                sys.exit(f"{where}: {names[0]} ohne {field}")

        # Das Paket muss zu genau diesem Release gehören und gleich groß sein.
        prefix = f"https://github.com/{repo}/releases/download/{tag}/"
        url = entry["download_url"]
        if not url.startswith(prefix):
            sys.exit(f"{where}: download_url {url} zeigt nicht auf dieses Release")
        archive = assets.get(url[len(prefix):])
        if archive is None:
            sys.exit(f"{where}: Paket {url[len(prefix):]} fehlt im Release")
        if archive["size"] != entry["download_size"]:
            sys.exit(f"{where}: download_size {entry['download_size']} passt nicht "
                     f"zur Datei ({archive['size']} Bytes)")
        digest = (archive.get("digest") or "").removeprefix("sha256:")
        if digest and digest != entry["download_sha256"]:
            sys.exit(f"{where}: download_sha256 passt nicht zur Datei")

        # KiCad sucht Versionen über ihren Text, jede darf nur einmal vorkommen.
        # Ein Vorab-Release (0.14.0 testing) weicht dem stabilen 0.14.0.
        prev = found.get(entry["version"])
        if prev is not None:
            old = STATUS_RANK.get(prev[0].get("status", "stable"), 0)
            new = STATUS_RANK.get(entry.get("status", "stable"), 0)
            if new <= old:
                continue
        found[entry["version"]] = (entry, tag)

    ordered = sorted(found.values(), key=lambda et: version_key(et[0]), reverse=True)
    limit = spec.get("max_versions")
    if limit:
        ordered = ordered[:limit]
    newest_tag = ordered[0][1] if ordered else None
    return [e for e, _ in ordered], newest_tag


def repo_file(repo: str, ref: str | None, path: str) -> bytes:
    """Datei am Tag ``ref``; fehlt sie dort, vom Standardzweig."""
    for r in ([ref] if ref else []) + ["HEAD"]:
        try:
            return fetch(f"{RAW}/{repo}/{r}/{path}")
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                raise
    sys.exit(f"{repo}: {path} nicht gefunden")


# --- Ausgabe -------------------------------------------------------------------

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, data: object) -> bytes:
    raw = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(raw)
    return raw


def validate(schema_path: Path, packages: dict, repository: dict) -> None:
    import jsonschema

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    for definition, doc in (("PackageArray", packages), ("Repository", repository)):
        sub = dict(schema)
        sub["$ref"] = f"#/definitions/{definition}"
        errors = sorted(jsonschema.Draft7Validator(sub).iter_errors(doc),
                        key=lambda e: list(e.path))
        for err in errors:
            print(f"{schema_path.name} {definition} "
                  f"{'/'.join(map(str, err.path))}: {err.message}", file=sys.stderr)
        if errors:
            sys.exit(1)
        print(f"{definition}: gültig nach {schema_path.name}")


def index_html(name: str, repo_url: str, packages: list[dict]) -> str:
    rows = "\n".join(
        f'      <tr><td><a href="{html.escape(p["resources"].get("homepage", ""))}">'
        f'{html.escape(p["name"])}</a></td>'
        f'<td>{html.escape(p["versions"][0]["version"])} '
        f'({html.escape(p["versions"][0].get("status", "stable"))})</td>'
        f'<td>{html.escape(p["description"])}</td></tr>'
        for p in packages
    )
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(name)}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 52rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }}
    code {{ background: #f2f2f2; padding: .15rem .35rem; border-radius: 4px; word-break: break-all; }}
    table {{ border-collapse: collapse; width: 100%; }}
    td, th {{ border-bottom: 1px solid #ddd; padding: .4rem .5rem; text-align: left; vertical-align: top; }}
  </style>
</head>
<body>
  <h1>{html.escape(name)}</h1>
  <p>In KiCad unter <em>Plugin- und Inhaltsverwaltung → Repositories verwalten</em>
     diese Adresse hinzufügen:</p>
  <p><code>{html.escape(repo_url)}</code></p>
  <table>
    <thead><tr><th>Plugin</th><th>Neueste Version</th><th>Beschreibung</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", type=Path, default=HERE / "plugins.json")
    ap.add_argument("--base-url", required=True,
                    help="öffentliche Adresse, unter der --out ausgeliefert wird")
    ap.add_argument("--out", type=Path, default=Path("site"))
    ap.add_argument("--schema", type=Path, action="append", default=[],
                    help="KiCad-PCM-Schema zum Prüfen (mehrfach möglich)")
    args = ap.parse_args()

    config = json.loads(args.config.read_text(encoding="utf-8"))
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    packages: list[dict] = []
    icons: dict[str, bytes] = {}
    for spec in config["packages"]:
        versions, tag = collect_versions(spec)
        if not versions:
            print(f"::warning::{spec['repo']}: kein Release mit PCM-Paket, ausgelassen")
            continue
        meta = json.loads(repo_file(spec["repo"], tag, spec["metadata"]))
        meta.pop("$schema", None)
        meta["versions"] = versions
        ident = meta["identifier"]
        if any(p["identifier"] == ident for p in packages):
            sys.exit(f"{spec['repo']}: identifier {ident} doppelt")
        packages.append(meta)
        if spec.get("icon"):
            icons[ident] = repo_file(spec["repo"], tag, spec["icon"])
        print(f"{spec['repo']}: {meta['name']} {versions[0]['version']} "
              f"({len(versions)} Version(en), Beschreibung von {tag})")
    if not packages:
        sys.exit("kein Paket gefunden")

    packages_doc = {"packages": packages}
    packages_raw = write_json(out / "packages.json", packages_doc)

    resources_path = out / "resources.zip"
    with zipfile.ZipFile(resources_path, "w") as z:
        for ident, data in sorted(icons.items()):
            info = zipfile.ZipInfo(f"{ident}/icon.png", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    resources_raw = resources_path.read_bytes()

    base = args.base_url.rstrip("/")
    now = int(time.time())
    utc = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(now))

    def resource(name: str, data: bytes) -> dict:
        return {"url": f"{base}/{name}", "sha256": sha256(data),
                "update_timestamp": now, "update_time_utc": utc}

    repo_cfg = config["repository"]
    repository = {
        "$schema": "https://go.kicad.org/pcm/schemas/v1#/definitions/Repository",
        "name": repo_cfg["name"],
        "maintainer": repo_cfg["maintainer"],
        "packages": resource("packages.json", packages_raw),
        "resources": resource("resources.zip", resources_raw),
    }
    write_json(out / "repository.json", repository)
    (out / "index.html").write_text(
        index_html(repo_cfg["name"], f"{base}/repository.json", packages),
        encoding="utf-8")
    (out / ".nojekyll").write_bytes(b"")

    for schema in args.schema:
        validate(schema, packages_doc, repository)
    print(f"{out}/repository.json mit {len(packages)} Paket(en)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
