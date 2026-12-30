# genealogia-polska

Skill dla Claude do poszukiwań genealogicznych na ziemiach polskich, we wszystkich regionach i dawnych zaborach: gdzie szukać, jak czytać metryki po łacinie, polsku, rosyjsku i niemiecku, jak oceniać dowody i jak zapisywać wyniki w drzewie GEDCOM. Przykłady dotyczą zmyślonych osób.

## Instalacja

Pobierz [genealogia-polska.zip](https://github.com/jakubwarchol/genealogia-galicja/releases/latest/download/genealogia-polska.zip). Konto na GitHubie nie jest potrzebne.

- **Claude Code:** rozpakuj zip do `~/.claude/skills/`, tak aby powstał plik `~/.claude/skills/genealogia-polska/SKILL.md`.
- **Aplikacja Claude lub claude.ai:** wgraj zip w ustawieniach, w części ze skillami.

Potem napisz na przykład: „Pomóż mi znaleźć przodków, mam plik GEDCOM i akt ślubu pradziadków”.

Skrypty wymagają Pythona 3.9 lub nowszego. `wytnij.py` potrzebuje też biblioteki `pillow`.
