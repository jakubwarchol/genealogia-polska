# Dane: co i jak przechowujemy

## Układ projektu

```
drzewo.ged              główne drzewo (GEDCOM 5.5.1, UTF-8)
notatki.md              przekaz rodzinny, zakres, stan ksiąg, decyzje
do-zatwierdzenia.md     kolejka znalezisk
kopie/                  kopia drzewa przed każdym zapisem
zrodla/
  skany/                całe księgi (duże, poza gitem)
  RRRR-MM-DD-temat/     jedno szukanie
    opis.md lub wyniki.md
    osoby.json
    materialy/          skany, wycinki, zdjęcia, PDF, kopie stron
      spis.md
```

- Jest jedna główna kopia drzewa. Jeśli leży w serwisie lub bazie, zapisz to w `notatki.md` i przed importem porównaj numery osób, żeby ich nie zdublować.
- Projekt trzymaj w prywatnym repozytorium git. Do `.gitignore`: `kopie/`, `zrodla/skany/`, całe roczniki gazet.
- Gdy osoba znika z drzewa, źródła zostają.

## Co zbieramy

- **Osoba:** imiona, nazwisko rodowe, nazwisko po ślubie, zapis oryginalny, płeć, urodzenie lub chrzest, śmierć z przyczyną, miejsce zamieszkania, zawód.
- **Rodzina:** małżonkowie, data i miejsce ślubu, dzieci. Każde małżeństwo to osobna rodzina.
- **Akt:** parafia lub urząd, wyznanie, wieś z dawną nazwą i powiatem, język, rodzaj, rok, numer aktu, strona, skan, dom, wiek, rodzice, dziadkowie, chrzestni lub świadkowie, dopiski.
- **Grób:** cmentarz, kwatera, współpochowani, napis, zdjęcie.
- **Dowód:** treść, za czy przeciw, plik lub link, status, data, autor.
- **Tło:** wojsko, emigracja, zawód, dzieje wsi i epidemie, mapy, prasa.

O osobach żyjących zapisuj tylko to, co podała rodzina i co jest potrzebne.

## GEDCOM

Oprócz pól standardowych używamy własnych. Inne programy mogą ich nie pokazywać.

| Pole | Gdzie | Znaczenie |
|---|---|---|
| `_PEWN` | przy `BIRT`, `DEAT`, `MARR`, `_USTAL` | `pewne`, `prawdopodobne`, `do sprawdzenia` |
| `_PEWN niepewna osoba` | poziom 1 osoby | osoba ze znakiem „?”: miejsce w drzewie nie jest pewne |
| `_MARNM` | w `NAME` | nazwisko po ślubie |
| `_USTAL` | poziom 1 osoby | temat ustalenia |
| `_WNIOS` | w `_USTAL` | co ustalono |
| `NOTE` | w `_USTAL` | dlaczego |
| `_AUTOR`, `DATE` | w `_USTAL` | kto i kiedy |
| `_DOWOD` | w `_USTAL` | jeden dowód, z `_STRON za` lub `_STRON przeciw` i `FILE` |

```
0 @I12@ INDI
1 NAME Jan /Przykładowski/
2 GIVN Jan
2 SURN Przykładowski
1 SEX M
1 BIRT
2 DATE 3 FEB 1812
2 PLAC Przykładowo
2 _PEWN pewne
1 _USTAL Rodzice
2 _WNIOS Piotr Przykładowski i Anna z d. Wzorek
2 _PEWN prawdopodobne
2 DATE 15 JAN 2026
2 _AUTOR Claude; do weryfikacji
2 NOTE Jedyny Jan w chrztach 1805-1818, ten sam dom w akcie ślubu.
2 _DOWOD Chrzest 3.02.1812, dom 14
3 _STRON za
3 FILE zrodla/2026-01-15-chrzty-przyklad/materialy/1812_Jan.jpg
2 _DOWOD Wiek przy zgonie wskazuje ok. 1808
3 _STRON przeciw
```

`FILE` to ścieżka względna w `zrodla/` albo adres `https://`. Typowe tematy: „Rodzice”, „Data urodzenia”, „Ślub”, „Śmierć”, „Nazwisko rodowe”, „Pochodzenie wpisu”. Daty niepewne: `ABT 1812`, `BEF 1900`, `BET 1900 AND 1910`.

## `osoby.json`

Format wymiany między szukaniem a drzewem:

```json
{
  "people": [
    {"key": "jan", "ours": "@I12@", "given": "Jan", "surname": "Przykładowski", "original": "Joannes", "sex": "M",
     "birth": {"date": "03.02.1812", "place": "Przykładowo"}, "death": {"date": "", "place": ""},
     "source": "skan", "url": "Chrzty 1812, akt 7, zrodla/2026-01-15-chrzty-przyklad/materialy/1812_Jan.jpg"},
    {"key": "piotr", "ours": null, "given": "Piotr", "surname": "Przykładowski", "original": "Petrus", "sex": "M",
     "birth": {"date": "ok. 1780", "place": ""}, "death": {"date": "", "place": ""},
     "source": "indeks", "url": "https://example.org/akt/7"}
  ],
  "families": [
    {"husb": "piotr", "wife": null, "marriage": {"date": "", "place": ""}, "children": ["jan"],
     "certainty": "prawdopodobne", "source": "skan", "why": "Ten sam dom 14 w chrzcie i ślubie.",
     "against": "Wiek przy zgonie wskazuje ok. 1808.", "url": "https://example.org/akt/7"}
  ],
  "notes": ["Sprzeczności i osoby świadomie pominięte."]
}
```

- `key`: krótki, niepowtarzalny klucz w pliku.
- `ours`: numer osoby już obecnej w drzewie albo `null`. To ono łączy nowe osoby z drzewem.
- `source`: `skan` (akt obejrzany), `indeks` albo `cudze` (cudze drzewo).
- `certainty`: `pewne`, `prawdopodobne` albo `trop`.
- `"dead": true`: dodaj, gdy wiadomo, że osoba nie żyje, ale nie ma daty śmierci.
- Daty juliańskie: do `date` wpisz datę gregoriańską, a zapis z aktu podaj w `original` lub `why`.
- Daty: `DD.MM.RRRR`, `RRRR`, `ok. RRRR`, `przed RRRR`, `po RRRR`. Gdy znasz tylko chrzest: `03.02.1812 (chrzest)`.

## `scripts/drzewo.py`

```bash
python3 scripts/drzewo.py nowe drzewo.ged --imie Jan --nazwisko Przykładowski --plec M
python3 scripts/drzewo.py osoby drzewo.ged przykład
python3 scripts/drzewo.py konce drzewo.ged @I1@
python3 scripts/drzewo.py sprawdz drzewo.ged
python3 scripts/drzewo.py dopisz drzewo.ged osoby.json
python3 scripts/drzewo.py dopisz drzewo.ged osoby.json --zapisz
python3 scripts/drzewo.py ustalenie drzewo.ged @I1@ ustalenie.json --zapisz
```

- `konce` pokazuje przodków bez rodziców, czyli listę następnych zadań.
- `dopisz` bez `--zapisz` tylko pokazuje, co by zrobił. Zawsze zacznij od tego.
- Domyślnie wpisuje tylko rodziny `pewne`. `--prawdopodobne` dodaje także prawdopodobne, nowe osoby dostają wtedy znak „?”. Używaj dopiero po decyzji użytkownika.
- Nie nadpisuje danych istniejących osób. Przy konflikcie rodziców nie zapisuje niczego, a osoby podobne do już obecnych zgłasza jako możliwe dublety. Podobną osobę połącz przez `ours` albo, jeśli to ktoś inny, podaj `--inna klucz`.
- Przed zapisem robi kopię w `kopie/` i sprawdza spójność powiązań.

`ustalenie.json`:

```json
{"topic": "Rodzice", "text": "Piotr i Anna z d. Wzorek", "why": "Ten sam dom.", "status": "prawdopodobne",
 "by": "Claude; do weryfikacji",
 "evidence": [{"text": "Chrzest 3.02.1812", "file": "https://example.org/akt/7"},
              {"text": "Wiek przy zgonie", "against": true}]}
```

## `wyniki.md`

1. Stan na dzień, zakres, legenda (SKAN / INDEKS).
2. Rozstrzygnięcia: wniosek, dowody za i przeciw.
3. Nowi przodkowie.
4. Sprzeczności z drzewem.
5. Tropy.
6. Sprawdzone bez wyniku: księga, lata, numery skanów, nazwiska.
7. Czego nie sprawdzono i dlaczego (blokada, luka, brak czasu).
8. Następne kroki, od najważniejszego.

## `materialy/spis.md`

```markdown
| Plik | Treść | Sygnatura, strona | Link | Dostęp | Licencja lub właściciel |
|---|---|---|---|---|---|
| 1812_Jan.jpg | Chrzest Jana, 3.02.1812, dom 14 | zespół, jednostka, skan 023, akt 7 | https://... | 15.01.2026 | parafia; do użytku prywatnego |
```

Nazwy wycinków: `chrzest_1812_nr07_Jan_Przykladowski_skan023.jpg`. Kopia strony internetowej jest ważna, bo wpisy i serwisy znikają. Przy nagrobkach zapisz stronę wpisu i zdjęcia.
