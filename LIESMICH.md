# Liste der Objektgrößen

Das Tool gibt eine Übersicht der Box-Größen der Objekte im Projekt

[English README version](README.md)

Ganz kurz ein paar Begriffe, da die deutschen Übersetzungen unhandlicher als die englischen Originalnamen sind
| Englisch | Deutsch | Erklärung |
| -------- | ------- | --------- |
| Script | Dienstprogramm | Das Programm wird genu einmal ausgeführt wenn es aufgerufen wird |
| Addin | Zusatzmodul | Ein Modul welches zusätzliche Funktionen in der Oberfläche von Fusion einbettet |

Dieses Addin ist in Python geschrieben und kann so auch angepasst werden.

## Wie wird es installiert

Im ersten Schritt muss das Addin, bzw dessen Sourcecode herunter geladen werden.

![Download Source Code](media/download.png)

Entpacke den Ordner wohin du möchtest. 
Fusion legt selbst erstellte Addins im Ordner C:\Users\{username}\AppData\Roaming\Autodesk\Autodesk Fusion 360\API\Addins ab. Es macht also Sinn, das Addin auch dort abzulegen.

Starte den Script Manager.
Diesen findest du unter "Dienstprogramme" -> "Scripte und Zusatzmodule"

![Utilities Tab](media/utilities_addin_de.png)

Mit dem kleinen "+"-Menu können neue Scripte oder Addins erstellt oder verlinkt werden.\
Ein bestehendes Script oder Addin wird mit dem "Skripte oder Zusatzmodul von Gerät" verlinkt.

![Script Manager](media/script_manager_de.png)

Wenn man "erstellen" auswählt, kann man den Standardpfad für die Addins und Scripte ermitteln.

![Create New Script](media/create_new_de.png)

## Das Zusatzmodul ausführen 
Wenn das Zusatzmodul instliert und verlinkt wurde, kann es über den Scriptmanager gestartet werden.

![Run the script](media/run_script_de.png)

Hier kann man auch auswählen ob das Modul mit jeden Start von Fusion automatisch gestartet wird (siehe Stern).

Das Zusatzmodul fügt unter "Volumenkörper" -> "Prüfen" sowie unter "Dienstprogramme" -> "Prüfen" ein Button ein, welcher das eigentliche Tool aufruft.

![Solid Inspect](media/inspect_solid_de.png)
![Tools Inspect](media/inspect_tools_de.png)


![Boxed Sizes View](media/sizes_view.png)

######################################