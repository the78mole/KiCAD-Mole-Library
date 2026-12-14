# KiCad-PCM-Repository für die Plugins

Die Plugins von the78mole bleiben in ihren eigenen Repositories und werden
dort gebaut und released. Dieses Verzeichnis fasst sie zu **einem**
Repository für die *Plugin- und Inhaltsverwaltung* (PCM) von KiCad zusammen.

**Adresse für KiCad:** `https://the78mole.github.io/KiCAD-Mole-Library/repository.json`

In KiCad: *Plugin- und Inhaltsverwaltung → Repositories verwalten → +*, die
Adresse eintragen, dann oben das Repository „the78mole KiCad Plugins“ wählen.

| Plugin | Quell-Repository | Paket kommt aus |
|---|---|---|
| KopperDigger | [the78mole/KopperDigger](https://github.com/the78mole/KopperDigger) | Release-Assets `kidig-mcp-pcm-vX.Y.Z.zip` + `.pcm-version.json` |
| DiggerRouter | [the78mole/DiggerRouter](https://github.com/the78mole/DiggerRouter) | Release-Assets `DiggerRouter-X.Y.Z-pcm.zip` + `pcm-version.json` |
| DenTiler | [the78mole/DenTiler](https://github.com/the78mole/DenTiler) | Release-Assets `DenTiler-X.Y.Z-pcm.zip` + `pcm-version.json` |

## Wie es funktioniert

1. Jedes Plugin-Repository hängt an jedes Release sein PCM-Paket und einen
   Versionseintrag (`version`, `download_url`, `download_sha256`,
   `download_size`, `install_size`, ...).
2. [`build_repository.py`](build_repository.py) liest die Releases aller in
   [`plugins.json`](plugins.json) genannten Repositories über die GitHub-API,
   prüft je Release, dass `download_url` auf das Paket dieses Releases zeigt
   und Größe (und, wo GitHub ihn liefert, SHA-256) passen, und nimmt je
   Plugin die neuesten `max_versions` Versionen auf. Gibt es eine Version
   doppelt (Vorab-Release und stabiles Release), gewinnt `stable`.
3. Beschreibung (`metadata.json`) und Icon kommen aus dem Tag des neuesten
   aufgenommenen Releases.
4. Der Workflow [`pcm-repository.yml`](../.github/workflows/pcm-repository.yml)
   prüft das Ergebnis gegen die PCM-Schemas v1 und v2 von KiCad und
   veröffentlicht `repository.json`, `packages.json`, `resources.zip` und
   `index.html` auf GitHub Pages.

Die zip-Pakete werden nicht kopiert, KiCad lädt sie direkt aus den Releases
der Plugin-Repositories.

## Wann wird aktualisiert?

- nach jeder Änderung an `pcm/` auf dem Standardzweig,
- alle 6 Stunden (neue Releases erscheinen also spätestens nach 6 Stunden),
- sofort, wenn ein Plugin-Repository nach seinem Release ein
  `repository_dispatch` vom Typ `pcm-update` schickt (siehe unten),
- von Hand: *Actions → PCM-Repository → Run workflow*.

## Einmalige Einrichtung

1. Hier: *Settings → Pages → Build and deployment → Source: GitHub Actions*.
2. Optional, für sofortige Aktualisierung nach einem Release: einen
   Fine-grained Token anlegen (*GitHub → Settings → Developer settings →
   Fine-grained tokens*), nur für das Repository `KiCAD-Mole-Library`,
   Berechtigung *Contents: Read and write* (nötig für `repository_dispatch`).
   In KopperDigger, DiggerRouter und DenTiler als Actions-Secret
   `PCM_REPOSITORY_DISPATCH_TOKEN` hinterlegen. Ohne Secret überspringen die
   Plugin-Workflows den Schritt, dann greift der 6-Stunden-Lauf.

## Ein weiteres Plugin aufnehmen

In `plugins.json` einen Eintrag ergänzen:

```json
{
  "repo": "the78mole/NeuesPlugin",
  "metadata": "pfad/zu/metadata.json",
  "icon": "pfad/zu/icon.png",
  "version_asset": "pcm-version\\.json$",
  "max_versions": 20
}
```

`metadata.json` ist die PCM-Beschreibung des Pakets (wie im Paket selbst,
`versions` wird ersetzt). Das Plugin muss je Release einen Versionseintrag
als Asset anhängen, dessen `download_url` auf das zip im selben Release zeigt.

Lokal testen:

```sh
GH_TOKEN=$(gh auth token) python pcm/build_repository.py \
  --base-url https://the78mole.github.io/KiCAD-Mole-Library --out /tmp/site
```
