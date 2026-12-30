#!/usr/bin/env python3
"""Pojedyncze strony ksiąg z Cyfrowego Archiwum Archidiecezji Krakowskiej (caak.upjp2.edu.pl).

caak.py opis ID                      tytuł, sygnatura, liczba stron
caak.py strona ID NR folder          strona w 25% rozmiaru, do odnalezienia wpisu
caak.py fragment ID NR folder x,y,szer,wys   fragment w pełnym rozmiarze, w procentach strony

ID i NR są w adresie: https://caak.upjp2.edu.pl/j/<ID>/s/<NR>/f
Między zapytaniami jest 10 s przerwy. Po odmowie serwisu skrypt kończy pracę.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://caak.upjp2.edu.pl"


def get(url):
    time.sleep(10)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "genealogy-lookup/1.0"})
        return urllib.request.urlopen(req, timeout=180).read()
    except urllib.error.HTTPError as e:
        sys.exit(f"Serwis odpowiedział {e.code}. Przerwij i wróć później, nie obchodź blokady.")


def record(book, folder=None):
    cache = Path(folder) / f"{book}.json" if folder else None
    if cache and cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    page = get(f"{BASE}/j/{book}/s/0/f").decode()
    m = re.search(r"__NEXT_DATA__[^>]*>(.*?)</script>", page, re.S)
    if not m:
        sys.exit("Zmienił się układ strony, otwórz księgę w przeglądarce.")
    rec = json.loads(m[1])["props"]["pageProps"]["record"]
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    return rec


def main(a):
    if len(a) == 2 and a[0] == "opis":
        r = record(a[1])
        return print(r.get("sygnatura"), "|", r.get("tytulAlternatywny"), "| stron:", r.get("pagesCount"))
    if not (len(a) == 4 and a[0] == "strona" or len(a) == 5 and a[0] == "fragment"):
        sys.exit(__doc__)
    book, nr, folder = a[1], int(a[2]), a[3]
    r = record(book, folder)
    region, size, suffix = "full", "pct:25", ""
    if a[0] == "fragment":
        region, size, suffix = "pct:" + a[4], "max", "_" + a[4].replace(",", "-")
    name = re.sub(r"\W+", "_", r.get("sygnatura") or book)
    out = Path(folder) / f"{name}_{nr:03d}{suffix}.jpg"
    if not out.exists():
        out.write_bytes(get(f"{BASE}/iiif/3/{r['pages'][nr]['path']}/{region}/{size}/0/default.jpg"))
    print(out, "|", f"{BASE}/j/{book}/s/{nr}/f")


main(sys.argv[1:])
