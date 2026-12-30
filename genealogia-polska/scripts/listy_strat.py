#!/usr/bin/env python3
"""Listy strat z I wojny w bazie des.genealogy.net: austro-węgierskie, a z --niemcy Cesarstwa Niemieckiego.

listy_strat.py "wzorzec" lastname=Nowak [lastname=Nowak,place=Krakau ...]
listy_strat.py --niemcy "wzorzec" lastname=Nowak,place=Posen

Wzorzec (regex) filtruje wyniki, "." pokazuje wszystkie. Pola: lastname, firstname, place;
w listach austro-węgierskich także month i year. Pobiera najwyżej 20 stron wyników.
Szukaj wariantów pisowni nazwiska i miejsca. Trafienie nie dowodzi pokrewieństwa.
"""
import html
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

GERMAN = "--niemcy" in sys.argv
ARGS = [a for a in sys.argv[1:] if a != "--niemcy"]
URL = f"https://des.genealogy.net/{'eingabe-verlustlisten' if GERMAN else 'ou1wk'}/search/index?"


def fetch(**fields):
    rows, page = [], 0
    while True:
        params = {"lastname": "", "firstname": "", "place": "", "month": "", "year": "", **fields, "page": page}
        if GERMAN:
            params = {"lastname": params["lastname"], "firstname": params["firstname"], "value01": params["place"],
                      "search": "Search", "page": page}
        query = urllib.parse.urlencode(params)
        time.sleep(3)
        try:
            req = urllib.request.Request(URL + query, headers={"User-Agent": "genealogy-lookup/1.0"})
            text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            sys.exit(f"Serwis odpowiedział {e.code}. Przerwij i wróć później.")
        m = re.search(r"wurden\s+([\d.]+)\s+Eintr", re.sub(r"<[^>]+>", "", text))
        total = int(m[1].replace(".", "")) if m else 0
        new = []
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", text, re.S):
            i = re.search(r"search/show/(\d+)", tr)
            if i:
                cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
                         for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
                row = (i[1], " | ".join(cells[1:]))
                if row not in rows:
                    new.append(row)
        rows += new
        page += 1
        if not new or len(rows) >= total or page >= 20:
            return total, rows


if len(ARGS) < 2:
    sys.exit(__doc__)
wanted = re.compile(ARGS[0], re.I)
for q in ARGS[1:]:
    total, rows = fetch(**dict(x.split("=", 1) for x in q.split(",")))
    hits = [r for r in rows if wanted.search(r[1])]
    print(f"## {q}: razem {total}, pobrane {len(rows)}, pasujące {len(hits)}")
    for i, text in hits:
        print(f"https://des.genealogy.net/search/show/{i} | {text}")
