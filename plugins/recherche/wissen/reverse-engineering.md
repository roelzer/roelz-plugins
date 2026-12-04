# Reverse Engineering – Werkzeuge und Grenzen (01.12.2026)

Keine Rechtsberatung. Bei kommerziellem Einsatz Anwalt fragen.

## Werkzeug der Wahl
**GhidraMCP** (LaurieWired, Apache-2.0): verbindet Ghidra (kostenlos, NSA) mit Claude. Für .NET-Programme zusätzlich **ILSpy** (`ilspycmd`, MIT). Laufende Programme beobachten: Frida (nur eigene oder lizenzierte Programme).

## Grenzen (Deutschland)
- **§ 69d Abs. 3 UrhG:** Beobachten, Untersuchen und Testen eines rechtmäßig genutzten Programms ist erlaubt.
- **§ 69e UrhG:** Dekompilieren nur zur Herstellung von Interoperabilität, nur wenn die Informationen nicht anders zu bekommen sind, nur die nötigen Teile, und das Ergebnis darf nicht für ein im Wesentlichen ähnliches Programm verwendet werden.
- Lizenzbedingungen des Programms lesen; sie können zusätzlich einschränken, aber § 69e nicht aushebeln.

## Einbau in den Clean-Room-Ablauf (Skill `clean-room-nachbau` auf claude.ai)
Vorschlag für Simon zum Ergänzen im Skill (liegt nicht in diesem Repo):
1. RE-Werkzeuge nutzt **nur die Analysten-Rolle**, nur für **Dateiformate und Schnittstellen** (Import/Export), nie für die Programmlogik.
2. Ergebnis ist eine **Formatbeschreibung in eigenen Worten** (Felder, Typen, Reihenfolge, Beispielwerte), kein Code und keine Pseudocode-Abschrift.
3. Die **Entwickler-Rolle sieht nie** Ausgaben von Ghidra/ILSpy, nur die Formatbeschreibung und Referenzfälle aus Beobachtung.
4. Jeder RE-Einsatz kommt mit Grund (welche Interoperabilität, warum nicht anders zu bekommen) ins Protokoll.
