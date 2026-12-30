# Dowody i zatwierdzanie

## Statusy

| Status | Kiedy |
|---|---|
| `pewne` | akt obejrzany albo dwa niezależne źródła zgodne, tożsamość potwierdzona, brak poważnej sprzeczności |
| `prawdopodobne` | mocny ciąg poszlak lub sam indeks; jest konkretna wątpliwość albo brak obejrzanego aktu |
| `do sprawdzenia` | cudze drzewo, niepewny odczyt, data z wieku, nierozstrzygnięty kandydat |

W `osoby.json` relacja rodzinna ma `pewne`, `prawdopodobne` albo `trop`. Trop nie trafia do drzewa.

Osobno oceniaj: **odczyt** (czy dobrze przeczytano), **fakt** (czy data jest prawdziwa) i **tożsamość** (czy to nasza osoba). Doskonale czytelny akt może dotyczyć imiennika.

Procent podawaj tylko jako pomoc, np. „ok. 80%”, razem z powodem. W łańcuchu niepewność rośnie: trzy ogniwa po 80% dają około 50% dla całej linii.

## Test tożsamości

1. Czy zgadza się imię i nazwisko, z uwzględnieniem wariantów?
2. Czy zgadza się data lub wiek? O ile się różni?
3. Czy zgadza się co najmniej jedno z: rodzice, małżonek, numer domu, dokładne miejsce i data urodzenia z aktu ślubu?
4. Czy w tej parafii był drugi człowiek o tym imieniu w podobnym wieku? Szukaj go celowo.
5. Czy kandydat nie zmarł jako dziecko i nie ożenił się z kimś innym?
6. Czy późniejsze akty (dopiski, zgon, śluby dzieci) pasują?

Bez punktu 3 wynik to najwyżej „prawdopodobne”. „Jedyny taki chrzest w indeksie” jest argumentem tylko wtedy, gdy indeks nie ma luki w tych latach.

## Niezależność

- Indeks i skan tego samego aktu to jedno źródło.
- Drzewa kopiowane od siebie to jedno źródło.
- Przekaz rodzinny i akt ślubu to dwa źródła.

## Zapis wniosku

Każdy wniosek zawiera: temat, co ustalono, dlaczego, dowody za, dowody przeciw, pliki lub linki, status, datę i autora.

Przykład (osoby zmyślone):

> **Rodzice Jana Przykładowskiego:** Piotr i Anna z d. Wzorek. **PRAWDOPODOBNE**, ok. 85%.
> **ZA:** chrzest 3.02.1812, dom 14, obejrzany skan; ten sam dom w akcie ślubu z 1836; jedyny Jan w chrztach 1805-1818, księga bez luk.
> **PRZECIW:** wiek przy zgonie wskazuje ok. 1808; akt ślubu nie podaje rodziców.
> **Rozstrzygnie:** ślub jego brata lub dopisek w księdze zgonów z 1871.

Ustaleń się nie poprawia, tylko dopisuje nowe pod tym samym tematem. Starsze zostają jako historia. Obaloną hipotezę zapisz razem z powodem, żeby nie wróciła.

## Kolejka `do-zatwierdzenia.md`

```markdown
| Osoba | Co znalezione | Pewność | Źródło |
|---|---|---|---|
| Rodzice Jana Przykładowskiego | Piotr i Anna z d. Wzorek, chrzest 3.02.1812, dom 14; przeciw: wiek przy zgonie | prawdopodobne | zrodla/2026-01-15-chrzty-przyklad/wyniki.md |
```

- Zbieraj znaleziska w kolejce i pokazuj partiami. Nie przerywaj pracy pytaniem o każdy wpis.
- Pierwsza część pliku to rzeczy czekające na decyzję, druga to wpisane, które ktoś ma jeszcze sprawdzić.
- Zapisz decyzję: kto, kiedy, co.
- Gdy użytkownik odrzuci wpis, przenieś go do wyników z powodem.

## Kiedy pytać rodzinę

Pytaj o rzeczy, których nie rozstrzygnie archiwum: kto leży w grobie, zdrobnienia, drugie małżeństwa, zawód, zdjęcia. Zadawaj jedno konkretne pytanie, np. „Czy ciotka Zofia miała męża Karola?”. Nie podsuwaj odpowiedzi jako faktu.
