# Źródła ogólnopolskie

Bazy dla jednego regionu lub wyznania są w `regiony.md`.

Stan wiedzy: grudzień 2026. Adresy, zakresy i limity się zmieniają, więc sprawdź je przed dużym szukaniem.

## Metryki

### Geneteka, https://geneteka.genealodzy.pl
- **Daje:** indeks chrztów, ślubów i zgonów z całej Polski oraz Ukrainy, Białorusi i Litwy, według parafii. Najgęstszy dla dawnego Królestwa. W Wielkopolsce i na Pomorzu zacznij od baz regionalnych. Często podaje rodziców, numer aktu, czasem dom i wiek w uwagach. Bywa przycisk SKAN do obrazu aktu.
- **Jak szukać:** województwo, parafia, nazwisko, drugie nazwisko (np. matki lub żony), zakres lat. Najedź na ikony uwag, bo tam są dom, wiek i świadkowie.
- **Pułapki:**
  - Indeks bywa niepełny. Najpierw sprawdź zakres lat i luki dla danej parafii.
  - Licznik może pokazywać więcej wyników, niż widać w tabeli. Zawężaj lata, aż liczby się zgodzą.
  - Gwiazdka na początku nazwiska potrafi dać zero wyników mimo istniejących zapisów. Takiego zera nie licz jako dowodu.
  - Indeksujący myli podobne wpisy z sąsiednich wierszy. Mniej typowe imię sprawdzaj na skanie.
  - Ślub bywa w parafii panny młodej, często w sąsiedniej wsi. Szukaj w całym regionie.
- **Tempo:** robots.txt prosi o 120 s przerwy między zapytaniami automatycznymi. Szukaj ręcznie w przeglądarce.

### Szukaj w Archiwach, https://www.szukajwarchiwach.gov.pl
- **Daje:** zespoły wszystkich archiwów państwowych, zakres lat, sygnatury i wiele bezpłatnych skanów.
- **Jak szukać:** nazwa parafii lub urzędu, potem jednostki i lata. Zapisz pełną sygnaturę: archiwum/zespół/seria/jednostka i numer skanu.
- **Pułapki:** parafia i urząd stanu cywilnego to osobne zespoły. Brak skanu nie znaczy, że księgi nie ma.

### Skanoteka, https://skanoteka.genealodzy.pl (to samo co metryki.genealodzy.pl)
- **Daje:** skany ksiąg i akt stanu cywilnego z wielu regionów, najwięcej z dawnego Królestwa Polskiego i diecezji tarnowskiej.
- **Adresy:** zespół `https://skanoteka.genealodzy.pl/id<ZESPÓŁ>`, jednostka `/id<ZESPÓŁ>-sy<JEDNOSTKA>`, strona `/index.php?op=pg&id=<ZESPÓŁ>&sy=<JEDNOSTKA>&kt=<KATALOG>&plik=<NNN>.jpg`.
- **Numery jednostek** w obejrzanych zespołach z Tarnowa: 35xx chrzty, 45xx śluby, 55xx zgony, 70xx skorowidze. W zespołach odpisów jednostką bywa rok. Zawsze potwierdź to w opisie.
- **Pułapki:**
  - Jedna parafia może mieć kilka zespołów: oryginały, odpisy roczne (UMZ) i osobne księgi wsi. Sprawdź wszystkie, bo wypełniają nawzajem swoje luki.
  - Wieś z parafii bywa osobnym zespołem pod własną nazwą.
  - Jednostka może mieć kilka podkatalogów (`kt=1`, `kt=2`...).
  - Opis lat bywa błędny, a strony sfotografowane dwa razy. Notuj, które skany obejrzano.
  - Skorowidze (70xx) dają datę i stronę księgi, której samej nie ma w sieci. To wystarczy, żeby zamówić akt.
- **Tempo:** zwykłym skryptom odpowiada odmową (403), działa w przeglądarce. Jedna strona naraz, co najmniej 5 s przerwy. W sprawie większych pobrań pytać: skanoteka@genealodzy.pl.

### CAAK (archidiecezja krakowska), https://caak.upjp2.edu.pl
- **Daje:** Cyfrowe Archiwum Archidiecezji Krakowskiej. Skany ksiąg, dla części parafii od XVII wieku. Bezpłatnie, bez konta, obrazy w standardzie IIIF.
- **Adres strony:** `https://caak.upjp2.edu.pl/j/<ID_KSIĘGI>/s/<NR>/f`. Identyfikator księgi najłatwiej wziąć z przycisku SKAN w Genetece.
- **Pobieranie:** `scripts/caak.py`. Najpierw mały rozmiar do odnalezienia wpisu, potem powiększony fragment.
- **Tempo:** 10 s przerwy, po odmowie koniec. Licencję obrazów sprawdź przed publikacją.

### FamilySearch, https://www.familysearch.org
- **Daje:** indeks „Poland, Church Books” i wspólne drzewo. Konto jest bezpłatne, loguje się użytkownik.
- **Jak szukać:** po imieniu ojca i nazwisku matki, imiona w języku aktu (łacina, niemiecki, polski), miejsce dokładne. Zapisz numer ark rekordu.
- **Pułapki:**
  - Indeks obejmuje często odpisy, a nie główne księgi. Dzięki temu bywa wypełnieniem luk.
  - Miejscowości o tej samej nazwie bywają przypisane do złego powiatu.
  - Wiele obrazów można obejrzeć tylko w Centrum FamilySearch albo wcale. Wtedy szukaj aktu w archiwum lub innym serwisie.
  - Wspólne drzewo to cudze dane. Zdarza się, że łączy dwie osoby o tym samym imieniu w jedną.
- **Tempo:** jedno konto, jeden agent naraz.

### Inne metryki
- **PolandGenWeb:** transkrypcje pojedynczych parafii. Traktuj jak indeks.
- **Akta nowsze** (urodzenia do 100 lat, śluby i zgony do 80 lat): USC, zwykle tylko dla uprawnionych. Starsze: archiwum państwowe, diecezjalne lub parafia. Wniosek składa użytkownik.
- **Kancelaria parafialna:** ma księgi nieobecne w sieci. Przygotuj użytkownikowi dokładne pytanie: osoba, data, wieś, księga, strona.

## Groby

- **Grobonet**, `https://<miasto>.grobonet.com`: daty, kwatera, współpochowani, czasem zdjęcie. Kilkadziesiąt szybkich zapytań wywołuje kontrolę CAPTCHA, więc przeglądaj ręcznie i powoli.
- **Spisy kwater parafii** na stronach parafialnych, zwykle PDF.
- Wspólny grób nie dowodzi pokrewieństwa. Nagrobek może mieć błędne daty, a część nazwisk bywa zasłonięta.
- Wiek na płycie („żył lat 73”) wyznacza przedział roku urodzenia.
- Zdjęcie nagrobka od rodziny jest lepsze niż wpis w wyszukiwarce.

## Wojny i represje

- **Straty**, https://www.straty.pl: ofiary i represjonowani 1939-1945. Szukaj po nazwisku i roku, także panieńskim i po mężu.
- **Inwentarz IPN**, https://inwentarz.ipn.gov.pl: sygnatury akt. Co najmniej 5 s przerwy.
- **Listy strat Austro-Węgier**, https://des.genealogy.net/ou1wk: ranni, polegli, jeńcy 1914-1918. `scripts/listy_strat.py`. Szukaj niemieckich i zniekształconych form nazwiska i wsi.
- **Listy strat Cesarstwa Niemieckiego**, https://des.genealogy.net/eingabe-verlustlisten/search: dla zaboru pruskiego, Śląska i Prus. Ten sam skrypt z `--niemcy`.
- **Armia rosyjska:** kartoteki strat I wojny na https://gwar.mil.ru i https://ria1914.info (po rosyjsku, dostęp z Polski bywa zablokowany). Szukaj nazwiska cyrylicą.
- **ANNO**, https://anno.onb.ac.at: gazety austriackie i „Nachrichten über Verwundete und Verletzte” ze szpitalami. Tylko w przeglądarce, ponad 10 s na stronę.
- **Żołnierze Niepodległości**, https://zolnierze-niepodleglosci.pl: legiony i Wojsko Polskie.
- **Represje sowieckie:** https://indeksrepresjonowanych.pl. Centrum Informacji o Ofiarach II wojny: https://ofiary.ipn.gov.pl.
- **Arolsen Archives**, https://collections.arolsen-archives.org: obozy i praca przymusowa. Serwis bywa niedostępny.
- **Muzeum Auschwitz**, https://www.auschwitz.org: informacje o więźniach.
- Lokalne słowniki ruchu oporu i strony gmin: dobre tropy, sprawdzać w innym źródle.
- Brak na liście strat nie oznacza, że ktoś nie służył.

## Prasa, książki, emigracja

- **Biblioteki cyfrowe:** Polona (https://polona.pl), Jagiellońska (https://jbc.bj.uj.edu.pl), FBC (https://fbc.pionier.net.pl, przeszukuje wiele naraz) i biblioteka danego regionu, np. Wielkopolska, Pomorska, Śląska, Mazowiecka, Podlaska, Małopolska. Szukaj „nazwisko + miejscowość”, a po pobraniu numeru przeszukaj warstwę tekstową.
- OCR myli litery i dzieli wyrazy. Usuń łączniki na końcach wierszy i sprawdź trafienie na obrazie.
- **archive.org:** pełne teksty herbarzy. Szlachectwa nie zakładaj po nazwisku.
- **Księgi adresowe i branżowe:** https://genealogyindexer.org.
- **Biuletyny gmin, kroniki i monografie:** często podają zawody, domy i wspomnienia. Dopisek „tylko nazwisko”, gdy brak dowodu pokrewieństwa.
- **Podpisy z 1926 r.**, https://polska1926.pl: blisko 1,3 mln podpisów, dużo szkół i urzędów. Potwierdzają miejsce pobytu.
- **Emigracja do Niemiec i Francji:** akta USC w Zagłębiu Ruhry, dokumenty górników, archiwa departamentów.
- **Emigracja do USA:** petycje o naturalizację, listy pasażerów, karty poborowe, nekrologi. Porównaj datę i miejsce urodzenia, rodziców i żonę.

## Przed metrykami i obok nich

- **Galicja, fasje i spisy poddanych z 1773 r.:** Centralne Państwowe Archiwum Historyczne Ukrainy we Lwowie, fond 146, opis 16. Część odczytów i zdjęć: https://spisypoddanych.blogspot.com. Podają gospodarzy, bez wieku i pokrewieństwa, więc dają tylko tropy.
- **Zabór pruski, kataster fryderycjański (1772-1773)** i późniejsze tabele podatkowe: gospodarze w Prusach Zachodnich i nad Notecią.
- **Królestwo Polskie:** księgi ludności stałej, tabele likwidacyjne po uwłaszczeniu z 1864, akta notarialne i hipoteczne.
- **Galicja, metryka józefińska (1785-1789) i franciszkańska (1819-1820):** fondy 19 i 20 tego archiwum. Część jest w Skanotece: https://skanoteka.genealodzy.pl/id4682 i /id4683. Gospodarze z numerami domów dają się połączyć z metrykami.
- **Księgi sądowe wiejskie:** B. Ulanowski, „Księgi sądowe wiejskie”, 1921, skany w https://crispa.uw.edu.pl. Rody od XV do XVIII wieku, czasem z rodzicami i dziećmi.
- **Akta miejskie:** kontrakty, testamenty, hipoteka, podatki, wybory władz. Kontrakt spadkowy potrafi wymienić całą rodzinę.
- **Księgi cechowe:** cechy, muzea, archiwa. Zawód i ojciec majstra.
- **Archiwa dworskie, lustracje dóbr biskupich i królewskich, inwentarze kluczy:** listy chłopów według wsi.
- **Rejestry poborowe, popisy wojskowe, wizytacje parafii.**
- **Księgi grodzkie i ziemskie, herbarze, Heroldia Królestwa Polskiego:** dla rodzin szlacheckich. Genealogie elit: https://www.sejm-wielki.pl (część płatna).
- **Słownik historyczno-geograficzny ziem polskich w średniowieczu**, http://www.slownik.ihpan.edu.pl: dzieje wsi, właściciele, dawna parafia.

## Cudze drzewa: Geneanet, MyHeritage, Geni, WikiTree, FamilySearch

- Używaj ich do wskazania parafii, roku i nazwiska panieńskiego. Potem szukaj aktu.
- Sprawdź, czy autor podaje źródła. Kilka drzew z tą samą datą to często kopie jednego błędu, a nie niezależne potwierdzenia.
- Policz wiek rodziców przy narodzinach i porównaj z wiekiem przy zgonie. To szybko obala błędne ogniwa.
- Bez abonamentu część danych jest zasłonięta. Osoby żyjące są ukryte, więc brak wyniku nic nie znaczy.
- Limit odsłon, logowanie lub CAPTCHA kończy pracę na tym serwisie.

## Mapy i ilustracje

Wikimedia Commons i biblioteki cyfrowe: mapy, kościoły, wsie. Zapisz autora, licencję i link przy każdym pliku.
