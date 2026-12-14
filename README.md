# KiCAD-Mole-Library

Alle eigenen KiCad-Bibliotheken von the78mole an einem Ort: Symbole, Footprints, 3D-Modelle und Design Blocks (Plugins folgen).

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

Die Plugins [KopperDigger](https://github.com/the78mole/KopperDigger) und
[DiggerRouter](https://github.com/the78mole/DiggerRouter) bleiben in ihren
eigenen Repositories, sind aber über ein gemeinsames PCM-Repository
installierbar. In KiCad unter *Plugin- und Inhaltsverwaltung → Repositories
verwalten* diese Adresse hinzufügen:

```
https://the78mole.github.io/KiCAD-Mole-Library/repository.json
```

Details und Einrichtung: [`pcm/README.md`](pcm/README.md).
