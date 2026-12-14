# KiCAD-Mole-Library

[![PCM-Repository](https://github.com/the78mole/KiCAD-Mole-Library/actions/workflows/pcm-repository.yml/badge.svg?branch=main)](https://github.com/the78mole/KiCAD-Mole-Library/actions/workflows/pcm-repository.yml)
[![GitHub Pages](https://img.shields.io/github/deployments/the78mole/KiCAD-Mole-Library/github-pages?label=pages)](https://the78mole.github.io/KiCAD-Mole-Library/)
[![KiCad PCM](https://img.shields.io/badge/KiCad%20PCM-repository.json-314CB0)](https://the78mole.github.io/KiCAD-Mole-Library/repository.json)
[![KopperDigger](https://img.shields.io/github/v/release/the78mole/KopperDigger?label=KopperDigger)](https://github.com/the78mole/KopperDigger/releases/latest)
[![DiggerRouter](https://img.shields.io/github/v/release/the78mole/DiggerRouter?label=DiggerRouter)](https://github.com/the78mole/DiggerRouter/releases/latest)
[![DenTiler](https://img.shields.io/github/v/release/the78mole/DenTiler?label=DenTiler)](https://github.com/the78mole/DenTiler/releases/latest)
[![KiCad](https://img.shields.io/badge/KiCad-9%20%7C%2010-314CB0)](https://www.kicad.org/)

Alle eigenen KiCad-Bibliotheken von the78mole an einem Ort: Symbole, Footprints, 3D-Modelle und Design Blocks, dazu ein gemeinsames Repository für den Plugin-Manager (PCM) mit den Plugins KopperDigger, DiggerRouter und DenTiler.

| Ordner        | Inhalt                                                        | Herkunft                                                                 |
|---------------|---------------------------------------------------------------|--------------------------------------------------------------------------|
| `symbols/`    | Symbolbibliotheken `the78mole.kicad_sym`, `CM4IO.kicad_sym`   | [kicad-userlibs-symbols](https://github.com/the78mole/kicad-userlibs-symbols)       |
| `footprints/` | Footprint-Bibliotheken `the78mole.pretty`, `CM4IO.pretty`     | [kicad-userlibs-footprints](https://github.com/the78mole/kicad-userlibs-footprints) |
| `3dmodels/`   | 3D-Modelle (STEP/STP, M3D, …)                                 | [kicad-userlibs-3dmodels](https://github.com/the78mole/kicad-userlibs-3dmodels)     |
| `blocks/`     | Design Blocks (noch leer)                                     | [kicad-userlibs-blocks](https://github.com/the78mole/kicad-userlibs-blocks)         |

Die Historie der Quell-Repositories ist per `git subtree` erhalten.

## Einrichtung in KiCad

1. Repository klonen, z. B. nach `~/kicad/KiCAD-Mole-Library`.
2. In KiCad unter *Einstellungen → Pfade konfigurieren* die Variable
   `THE78MOLE_LIBS` auf das Wurzelverzeichnis dieses Repositories setzen.
3. Bibliotheken eintragen: Die Dateien [`sym-lib-table`](sym-lib-table) und
   [`fp-lib-table`](fp-lib-table) enthalten fertige Einträge. Entweder die
   `(lib …)`-Zeilen in die globalen Tabellen übernehmen oder (ab KiCad 9) die
   Datei als verschachtelte Tabelle vom Typ *Table* einbinden.

Alle eigenen 3D-Modelle werden in den Footprints über
`${THE78MOLE_LIBS}/3dmodels/…` referenziert. Modelle aus der KiCad-Standardbibliothek
nutzen weiterhin die KiCad-Variablen (`${KICADx_3DMODEL_DIR}`).

## Plugins über den Plugin-Manager (PCM)

Die Plugins [KopperDigger](https://github.com/the78mole/KopperDigger),
[DiggerRouter](https://github.com/the78mole/DiggerRouter) und
[DenTiler](https://github.com/the78mole/DenTiler) bleiben in ihren
eigenen Repositories, sind aber über ein gemeinsames PCM-Repository
installierbar. In KiCad unter *Plugin- und Inhaltsverwaltung → Repositories
verwalten* diese Adresse hinzufügen:

```
https://the78mole.github.io/KiCAD-Mole-Library/repository.json
```

Details und Einrichtung: [`pcm/README.md`](pcm/README.md).
