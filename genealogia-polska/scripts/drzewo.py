#!/usr/bin/env python3
"""Odczyt, kontrola i bezpieczny zapis drzewa w pliku GEDCOM. Bez --zapisz nic nie zmienia (poza "nowe").

drzewo.py nowe plik.ged --imie Jan --nazwisko Nowak --plec M
drzewo.py osoby plik.ged [fragment nazwiska lub imienia]
drzewo.py konce plik.ged @I1@
drzewo.py sprawdz plik.ged
drzewo.py ustalenie plik.ged @I1@ ustalenie.json [--zapisz]
drzewo.py dopisz plik.ged osoby.json [--prawdopodobne] [--bez a,b] [--inna a,b] [--autor "..."] [--zapisz]
"""
import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

LINE = re.compile(r"^\s*(\d+)\s+(?:(@[^@\s]+@)\s+)?(\S+)(?: (.*))?$")


class UserError(Exception):
    """Błąd, który pokazujemy użytkownikowi."""


# ---------- GEDCOM ----------

class Node:
    def __init__(self, tag, val=None, xref=None):
        self.tag, self.val, self.xref, self.ch = tag, val, xref, []

    def all(self, tag):
        return [c for c in self.ch if c.tag == tag]

    def first(self, tag):
        return next((c for c in self.ch if c.tag == tag), None)

    def get(self, tag):
        c = self.first(tag)
        return (c.val or "") if c else ""

    def add(self, tag, val=None):
        c = Node(tag, val)
        self.ch.append(c)
        return c

    def set(self, tag, val):
        """Ustawia wartość; pusta usuwa pole."""
        c = self.first(tag)
        if not val:
            if c:
                self.ch.remove(c)
        elif c:
            c.val = val
        else:
            self.add(tag, val)


def parse(text):
    roots, stack = [], []
    for n, line in enumerate(text.lstrip("\ufeff").splitlines(), 1):
        if not line.strip():
            continue
        m = LINE.match(line)
        if not m:
            raise UserError(f"Nieczytelny wiersz {n} w pliku GEDCOM")
        level = int(m[1])
        if level > len(stack):
            raise UserError(f"Zły poziom w wierszu {n} pliku GEDCOM")
        node = Node(m[3], m[4], m[2])
        del stack[level:]
        (stack[-1].ch if stack else roots).append(node)
        stack.append(node)
    return roots


def dump(roots):
    out = []

    def walk(node, level):
        parts = [str(level)] + ([node.xref] if node.xref else []) + [node.tag]
        out.append(" ".join(parts) + ("" if node.val is None else " " + node.val))
        for c in node.ch:
            walk(c, level + 1)

    for r in roots:
        walk(r, 0)
    return "\ufeff" + "\r\n".join(out) + "\r\n"


def get_text(parent, tag="NOTE"):
    return node_text(parent.first(tag) if parent else None)


def node_text(node):
    if not node or re.fullmatch(r"@[^@\s]+@", node.val or ""):
        return ""
    s = node.val or ""
    for c in node.ch:
        if c.tag in ("CONC", "CONT"):
            s += ("\n" if c.tag == "CONT" else "") + (c.val or "")
    return s.replace("@@", "@")


def set_text(parent, text, tag="NOTE"):
    old = parent.first(tag)
    if old:
        parent.ch.remove(old)
    return add_text(parent, text, tag)


def add_text(parent, text, tag="NOTE"):
    text = clean(text, multiline=True)
    node = None
    if not text:
        return node
    for line in text.replace("@", "@@").split("\n"):
        chunks = [line[i:i + 200] for i in range(0, len(line), 200)] or [""]
        if node is None:
            node = parent.add(tag, chunks[0])
        else:
            node.add("CONT", chunks[0])
        for c in chunks[1:]:
            node.add("CONC", c)
    return node


def clean(s, multiline=False):
    s = str(s or "").replace("\r\n", "\n").replace("\r", "\n")
    # Inne separatory wierszy rozbiłyby rekord GEDCOM przy odczycie.
    s = re.sub(r"[\x00-\x09\x0b-\x1f\x85\u2028\u2029]", " ", s)
    return s.strip() if multiline else re.sub(r"\s+", " ", s).strip()


# ---------- Źródła ----------

def source_file(root, rel):
    """Dowód: adres https:// albo istniejący plik w folderze zrodla obok drzewa."""
    if rel.startswith("https://"):
        return rel
    root = Path(root).resolve()
    f = (root / rel).resolve()
    if not f.is_relative_to(root / "zrodla") or not f.is_file():
        raise UserError(f"Nie ma takiego pliku w zrodla: {rel}")
    return f.relative_to(root).as_posix()


# ---------- Daty ----------

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
PL = "sty lut mar kwi maj cze lip sie wrz paź lis gru".split()
PL_PREFIX = {"sty": 1, "lut": 2, "mar": 3, "kwi": 4, "maj": 5, "cze": 6, "lip": 7,
             "sie": 8, "wrz": 9, "paź": 10, "paz": 10, "lis": 11, "gru": 12}


def date_to_pl(d):
    if not d:
        return ""
    if d.startswith("(") and d.endswith(")"):
        return d[1:-1]
    s = re.sub(r"\b(" + "|".join(MONTHS) + r")\b", lambda m: PL[MONTHS.index(m[1])], d)
    m = re.fullmatch(r"BET (.+) AND (.+)", s)
    if m:
        return f"między {m[1]} a {m[2]}"
    for a, b in (("ABT ", "ok. "), ("EST ", "ok. "), ("CAL ", "ok. "), ("BEF ", "przed "), ("AFT ", "po ")):
        if s.startswith(a):
            return b + s[len(a):]
    return s


def _simple_date(s):
    s = s.strip().lower().rstrip(".").strip()
    s = re.sub(r"\s*r$", "", s)
    if re.fullmatch(r"\d{3,4}", s):
        return s
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = int(m[1]), int(m[2]), int(m[3])
    else:
        m = re.fullmatch(r"(?:(\d{1,2})[.\s/]+)?(\d{1,2}|[a-ząćęłńóśźż]+)[.\s/]+(\d{3,4})", s)
        if not m:
            return None
        d, y = int(m[1] or 0), int(m[3])
        mo = int(m[2]) if m[2].isdigit() else PL_PREFIX.get(m[2][:3], 5 if m[2] == "maja" else 0)
    if not 1 <= mo <= 12:
        return None
    if d:
        try:
            datetime(y, mo, d)
        except ValueError:
            raise UserError(f"Nie ma takiej daty: {s}")
    elif m[1] and m.re.groups == 3 and "-" not in s:
        return None
    return (f"{d} " if d else "") + f"{MONTHS[mo - 1]} {y}"


def date_from_pl(s):
    s = clean(s)
    if not s:
        return ""
    low = s.lower()
    m = re.fullmatch(r"(?:między|miedzy) (.+) (?:a|i) (.+)", low)
    if m:
        a, b = _simple_date(m[1]), _simple_date(m[2])
        if a and b:
            return f"BET {a} AND {b}"
    for pat, tag in ((r"(?:ok\.?|około|okolo) *", "ABT "), (r"przed ", "BEF "), (r"po ", "AFT ")):
        m = re.match(pat, low)
        if m:
            d = _simple_date(low[m.end():])
            if d:
                return tag + d
    # Tekst, którego nie rozumiemy, zostaje zapisany dosłownie jako fraza.
    return _simple_date(low) or "(" + s.strip("()") + ")"


# ---------- Drzewo ----------

class Tree:
    def __init__(self, text, root="."):
        self.roots = parse(text)
        self.root = root

    def rec(self, xref, tag):
        r = next((r for r in self.roots if r.tag == tag and r.xref == xref), None)
        if not r:
            raise UserError("Nie ma takiej osoby" if tag == "INDI" else "Nie ma takiej rodziny")
        return r

    def recs(self, tag):
        return [r for r in self.roots if r.tag == tag]

    def new_rec(self, tag):
        nums = [int(n) for r in self.roots if r.xref for n in re.findall(r"\d+", r.xref)]
        node = Node(tag, None, f"@{tag[0]}{max(nums, default=0) + 1}@")
        same = [i for i, r in enumerate(self.roots) if r.tag == tag]
        if same:
            pos = same[-1] + 1
        else:
            pos = next((i for i, r in enumerate(self.roots) if r.tag == "TRLR"), len(self.roots))
        self.roots.insert(pos, node)
        return node

    # odczyt

    @staticmethod
    def event(rec, tag):
        e = rec.first(tag)
        return {
            "date": date_to_pl(e.get("DATE")) if e else "",
            "place": e.get("PLAC").replace("@@", "@") if e else "",
            "status": e.get("_PEWN") if e else "",
            "note": get_text(e),
        }

    @staticmethod
    def resi(p):
        return next((r for r in p.all("RESI") if r.first("PLAC")), None)

    def person(self, p):
        name = p.first("NAME")
        m = re.match(r"^(.*?)/(.*?)/", (name.val or "") if name else "")
        raw = (name.val or "") if name else ""
        death = p.first("DEAT")
        resi = self.resi(p)
        return {
            "id": p.xref,
            "given": (m[1] if m else raw).strip(),
            "surname": m[2].strip() if m else "",
            "married": name.get("_MARNM") if name else "",
            "sex": p.get("SEX"),
            "birth": self.event(p, "BIRT"),
            "dead": bool(death),
            "death": {**self.event(p, "DEAT"), "cause": death.get("CAUS") if death else ""},
            "home": resi.get("PLAC").replace("@@", "@") if resi else "",
            "job": p.get("OCCU").replace("@@", "@"),
            "note": get_text(p),
            "unsure": p.get("_PEWN") == "niepewna osoba",
            "findings": [self.finding(u) for u in p.all("_USTAL")],
            "famc": p.get("FAMC") or None,
            "fams": [f.val for f in p.all("FAMS")],
        }

    @staticmethod
    def finding(u):
        return {
            "topic": node_text(u),
            "text": get_text(u, "_WNIOS"),
            "why": get_text(u),
            "status": u.get("_PEWN"),
            "date": date_to_pl(u.get("DATE")),
            "by": u.get("_AUTOR").replace("@@", "@"),
            "evidence": [{"text": node_text(d), "against": d.get("_STRON") == "przeciw",
                          "file": d.get("FILE").replace("@@", "@")} for d in u.all("_DOWOD")],
        }

    def as_json(self):
        return {
            "people": [self.person(p) for p in self.recs("INDI")],
            "families": [{
                "id": f.xref,
                "husb": f.get("HUSB") or None,
                "wife": f.get("WIFE") or None,
                "children": [c.val for c in f.all("CHIL")],
                "marriage": self.event(f, "MARR"),
            } for f in self.recs("FAM")],
        }

    # zapis

    @staticmethod
    def update_event(rec, tag, new, old):
        """Zmienia tylko pola, które faktycznie się zmieniły."""
        changed = {k: v for k, v in new.items() if k in old and clean(v, k == "note") != old[k]}
        if not changed:
            return
        e = rec.first(tag) or rec.add(tag)
        for k, v in changed.items():
            if k == "note":
                set_text(e, v)
            elif k == "date":
                e.set("DATE", date_from_pl(v))
            else:
                e.set({"place": "PLAC", "status": "_PEWN", "cause": "CAUS"}[k], clean(v).replace("@", "@@"))
        if not e.ch and tag != "DEAT":
            rec.ch.remove(e)

    def update_person(self, pid, new):
        p = self.rec(pid, "INDI")
        old = self.person(p)
        given, surname = (clean(new.get(k, old[k])).replace("/", " ") for k in ("given", "surname"))
        if (given, surname) != (old["given"], old["surname"]) or not p.first("NAME"):
            n = p.first("NAME")
            if not n:
                n = Node("NAME")
                p.ch.insert(0, n)
            n.val = f"{given} /{surname}/"
            n.set("GIVN", given)
            n.set("SURN", surname)
        if "married" in new and clean(new["married"]) != old["married"]:
            p.first("NAME").set("_MARNM", clean(new["married"]))
        if new.get("sex", old["sex"]) != old["sex"]:
            if new["sex"] not in ("M", "F", "U", ""):
                raise UserError("Nieznana płeć")
            p.set("SEX", new["sex"])
        self.update_event(p, "BIRT", new.get("birth", {}), old["birth"])
        dead = bool(new.get("dead", old["dead"]))
        if dead:
            if not p.first("DEAT"):
                p.add("DEAT", "Y")
            self.update_event(p, "DEAT", new.get("death", {}), old["death"])
        elif p.first("DEAT"):
            p.ch.remove(p.first("DEAT"))
        if "home" in new and clean(new["home"]) != old["home"]:
            r, home = self.resi(p), clean(new["home"]).replace("@", "@@")
            if home:
                (r or p.add("RESI")).set("PLAC", home)
            else:
                r.set("PLAC", "")
                if not r.ch:
                    p.ch.remove(r)
        if "job" in new and clean(new["job"]) != old["job"]:
            p.set("OCCU", clean(new["job"]).replace("@", "@@"))
        if "note" in new and clean(new["note"], True) != old["note"]:
            set_text(p, new["note"])
        if "unsure" in new and bool(new["unsure"]) != old["unsure"]:
            p.set("_PEWN", "niepewna osoba" if new["unsure"] else "")

    def add_finding(self, pid, f):
        """Ustalenia tylko dopisujemy. Nowsze na ten sam temat zastępuje starsze, które zostaje w historii."""
        p = self.rec(pid, "INDI")
        topic, text = clean(f.get("topic")), clean(f.get("text"), True)
        if not topic or not text:
            raise UserError("Podaj, czego dotyczy ustalenie i co ustalono")
        u = add_text(p, topic, "_USTAL")
        add_text(u, text, "_WNIOS")
        u.set("_PEWN", clean(f.get("status")).replace("@", "@@"))
        now = datetime.now()
        u.set("DATE", date_from_pl(f.get("date")) or f"{now.day} {MONTHS[now.month - 1]} {now.year}")
        u.set("_AUTOR", clean(f.get("by")).replace("@", "@@"))
        add_text(u, f.get("why"))
        for e in f.get("evidence") or []:
            if not clean(e["text"]):
                continue
            d = add_text(u, e["text"], "_DOWOD")
            d.set("_STRON", "przeciw" if e.get("against") else "za")
            if e.get("file"):
                d.set("FILE", clean(source_file(self.root, e["file"])).replace("@", "@@"))
        # Ustalenie z wcześniejszą datą trafia przed późniejsze, żeby ostatnie było aktualne.
        later = next((x for x in p.all("_USTAL") if x is not u and self.day(x) > self.day(u)), None)
        if later:
            p.ch.remove(u)
            p.ch.insert(p.ch.index(later), u)

    @staticmethod
    def day(u):
        m = re.fullmatch(r"(\d+) ([A-Z]{3}) (\d{4})", u.get("DATE"))
        if not m or m[2] not in MONTHS:
            raise UserError("Podaj pełną datę ustalenia")
        return int(m[3]), MONTHS.index(m[2]), int(m[1])

    def ancestors(self, pid):
        seen, todo = set(), [pid]
        while todo:
            famc = self.rec(todo.pop(), "INDI").get("FAMC")
            if famc:
                f = self.rec(famc, "FAM")
                for x in (f.get("HUSB"), f.get("WIFE")):
                    if x and x not in seen:
                        seen.add(x)
                        todo.append(x)
        return seen

    def add_child(self, fam, p):
        if p.get("FAMC"):
            raise UserError("Ta osoba ma już przypisanych rodziców. Najpierw ją odłącz.")
        for parent in (fam.get("HUSB"), fam.get("WIFE")):
            if parent and (parent == p.xref or p.xref in self.ancestors(parent)):
                raise UserError("Osoba nie może być własnym przodkiem")
        fam.add("CHIL", p.xref)
        p.add("FAMC", fam.xref)

    def add_spouse(self, fam, p):
        order = ["WIFE", "HUSB"] if p.get("SEX") == "F" else ["HUSB", "WIFE"]
        if p.xref in (fam.get("HUSB"), fam.get("WIFE")):
            raise UserError("Ta osoba już jest w tej rodzinie")
        slot = next((s for s in order if not fam.first(s)), None)
        if not slot:
            raise UserError("Ta rodzina ma już dwoje partnerów lub rodziców")
        for c in fam.all("CHIL"):
            if c.val == p.xref or c.val in self.ancestors(p.xref):
                raise UserError("Osoba nie może być własnym przodkiem")
        fam.add(slot, p.xref)
        p.add("FAMS", fam.xref)

    def add_relative(self, rel, of, fam_id=None, existing=None, fields=None):
        base = self.rec(of, "INDI")
        if existing:
            if existing == of:
                raise UserError("Nie można połączyć osoby z nią samą")
            new = self.rec(existing, "INDI")
        else:
            fields = fields or {}
            if not clean(fields.get("given")) and not clean(fields.get("surname")):
                raise UserError("Podaj imię lub nazwisko")
            new = self.new_rec("INDI")
            self.update_person(new.xref, fields)
        if rel in ("parent", "sibling"):
            if base.get("FAMC"):
                fam = self.rec(base.get("FAMC"), "FAM")
            else:
                fam = self.new_rec("FAM")
                self.add_child(fam, base)
            (self.add_spouse if rel == "parent" else self.add_child)(fam, new)
        elif rel == "partner":
            fams = [self.rec(f.val, "FAM") for f in base.all("FAMS")]
            fam = next((f for f in fams if not (f.get("HUSB") and f.get("WIFE"))), None)
            if not fam:
                fam = self.new_rec("FAM")
                self.add_spouse(fam, base)
            self.add_spouse(fam, new)
        elif rel == "child":
            fams = [f.val for f in base.all("FAMS")]
            if fam_id and fam_id not in fams:
                raise UserError("Ta osoba nie należy do wybranej rodziny")
            if not fam_id and len(fams) > 1:
                raise UserError("Wybierz drugiego rodzica")
            if fam_id or fams:
                fam = self.rec(fam_id or fams[0], "FAM")
            else:
                fam = self.new_rec("FAM")
                self.add_spouse(fam, base)
            self.add_child(fam, new)
        else:
            raise UserError("Nieznana relacja")
        return new.xref

    def tidy_family(self, fam):
        members = [c for c in fam.ch if c.tag in ("HUSB", "WIFE", "CHIL")]
        if len(members) <= 1:
            self.drop(fam)

    def drop(self, rec):
        self.roots.remove(rec)
        for r in self.roots:
            r.ch = [c for c in r.ch if c.val != rec.xref]

    def unlink(self, fam_id, pid):
        fam, p = self.rec(fam_id, "FAM"), self.rec(pid, "INDI")
        fam.ch = [c for c in fam.ch if not (c.tag in ("HUSB", "WIFE", "CHIL") and c.val == pid)]
        p.ch = [c for c in p.ch if not (c.tag in ("FAMS", "FAMC") and c.val == fam_id)]
        self.tidy_family(fam)

    def delete_person(self, pid):
        p = self.rec(pid, "INDI")
        fams = [c.val for c in p.ch if c.tag in ("FAMS", "FAMC")]
        self.drop(p)
        for f in [r for r in self.recs("FAM") if r.xref in fams]:
            self.tidy_family(f)

    def update_family(self, fid, marriage):
        f = self.rec(fid, "FAM")
        self.update_event(f, "MARR", marriage, self.event(f, "MARR"))


# ---------- Plik ----------

def load(path):
    path = Path(path)
    return Tree(path.read_bytes().decode("utf-8-sig"), path.resolve().parent)


def save(path, tree):
    """Kontrola, kopia w kopie/, potem podmiana całego pliku."""
    path = Path(path).resolve()
    text = dump(tree.roots)
    errors = check(Tree(text))[0]
    if errors:
        raise UserError("Nie zapisano, drzewo byłoby niespójne:\n" + "\n".join(errors))
    folder = path.parent / "kopie"
    folder.mkdir(exist_ok=True)
    copy = folder / f"{path.stem}-{datetime.now():%Y%m%d-%H%M%S-%f}.ged"
    copy.write_bytes(path.read_bytes())
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(text.encode("utf-8"))
    tmp.replace(path)
    print("Zapisano. Kopia:", copy)


# ---------- Kontrola ----------

def year(date):
    m = re.search(r"\d{4}", date or "")
    return int(m[0]) if m else None


def label(tree, x):
    q = tree.person(tree.rec(x, "INDI"))
    return f"{x} {q['given']} {q['surname']} ({q['birth']['date'] or '?'} - {q['death']['date'] or '?'})"


def check(tree):
    """Zwraca (błędy powiązań, ostrzeżenia o nieprawdopodobnych datach)."""
    errors, warnings = [], []
    people = {p.xref: p for p in tree.recs("INDI")}
    fams = {f.xref: f for f in tree.recs("FAM")}
    if len(people) != len(tree.recs("INDI")) or len(fams) != len(tree.recs("FAM")):
        errors.append("Powtórzony numer osoby lub rodziny")
    for x, p in people.items():
        for tag, back in (("FAMC", ("CHIL",)), ("FAMS", ("HUSB", "WIFE"))):
            for c in p.all(tag):
                f = fams.get(c.val)
                if not f or not any(y.tag in back and y.val == x for y in f.ch):
                    errors.append(f"{x}: {tag} {c.val} bez powiązania zwrotnego")
    born = {x: year(p.first("BIRT").get("DATE")) if p.first("BIRT") else None for x, p in people.items()}
    died = {x: year(p.first("DEAT").get("DATE")) if p.first("DEAT") else None for x, p in people.items()}
    for x in people:
        if born[x] and died[x] and not 0 <= died[x] - born[x] <= 105:
            warnings.append(f"{label(tree, x)}: nieprawdopodobna długość życia")
    for f in fams.values():
        for tag, back in (("HUSB", "FAMS"), ("WIFE", "FAMS"), ("CHIL", "FAMC")):
            for c in f.all(tag):
                if c.val not in people or f.xref not in [y.val for y in people[c.val].all(back)]:
                    errors.append(f"{f.xref}: {tag} {c.val} bez powiązania zwrotnego")
        for tag, oldest in (("HUSB", 75), ("WIFE", 50)):
            parent = f.get(tag)
            for c in f.all("CHIL"):
                a, b = born.get(parent), born.get(c.val)
                if a and b and not 15 <= b - a <= oldest:
                    warnings.append(f"{label(tree, c.val)}: rodzic {label(tree, parent)} miałby {b - a} lat")
                if b and died.get(parent) and b > died[parent] + (tag == "HUSB"):
                    warnings.append(f"{label(tree, c.val)}: urodzenie po śmierci rodzica {label(tree, parent)}")
    return errors, warnings


def line_ends(tree, start):
    """Przodkowie, którym brakuje co najmniej jednego rodzica."""
    out, level, seen, gen = [], [start], set(), 0
    while level:
        up = []
        for x in level:
            if x in seen:
                continue
            seen.add(x)
            famc = tree.rec(x, "INDI").get("FAMC")
            fam = tree.rec(famc, "FAM") if famc else None
            parents = [p for p in ((fam.get("HUSB"), fam.get("WIFE")) if fam else ()) if p]
            if len(parents) < 2:
                out.append((gen, x))
            up += parents
        level, gen = up, gen + 1
    return out


# ---------- Dopisywanie z osoby.json ----------

DATE_STATUS = {"skan": "pewne", "indeks": "prawdopodobne", "cudze": "do sprawdzenia"}
ORIGIN = {"skan": "Osoba odczytana z aktu, skan obejrzany.", "indeks": "Osoba z indeksu, aktu nie oglądano.",
          "cudze": "Osoba z cudzego drzewa, aktu nie oglądano."}


def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("ł", "l"))
    return re.sub(r"[^a-z ]", "", s.encode("ascii", "ignore").decode())


def stem(s):
    s = norm(s)
    return (s[:-1] if re.search(r"(sk|ck|dzk)[ia]$", s) else s)[:6]


def event(e, source):
    """'03.02.1812 (chrzest)' -> data i uwaga; status wynika z rodzaju źródła."""
    e = e or {}
    date, _, note = (e.get("date") or "").partition("(")
    date, note = date.strip(), note.rstrip(") ").strip()
    out = {k: v for k, v in (("date", date), ("place", e.get("place"))) if v}
    if out:
        exact = date and not date.lower().startswith(("ok", "przed", "po "))
        out["status"] = DATE_STATUS[source] if exact else "do sprawdzenia"
    if note:
        out["note"] = "Data chrztu." if note == "chrzest" else note
    return out


def evidence(url, source, root, against=""):
    url = url or ""
    prefix = {"skan": "Skan aktu: ", "indeks": "Indeks: ", "cudze": "Cudze drzewo: "}[source]
    m = re.search(r"https://[^\s;,]+|zrodla/[^;,]+", url)
    e = {"text": prefix + (url or "brak odsyłacza")}
    if m:
        e["file"] = source_file(root, m[0].strip())
    return [e] + ([{"text": against, "against": True}] if against else [])


def validate(data):
    people, bad = {}, []
    for p in data["people"]:
        if p["key"] in people:
            bad.append(f"powtórzony klucz {p['key']}")
        people[p["key"]] = p
        if p.get("source") not in ORIGIN:
            bad.append(f"{p['key']}: source musi być skan, indeks albo cudze")
    for i, f in enumerate(data["families"], 1):
        if f.get("source") not in ORIGIN or f.get("certainty") not in ("pewne", "prawdopodobne", "trop"):
            bad.append(f"rodzina {i}: zły source lub certainty")
        if f.get("certainty") == "pewne" and f.get("source") == "cudze":
            bad.append(f"rodzina {i}: cudze drzewo nie daje pewności")
        bad += [f"rodzina {i}: nieznany klucz {k}" for k in (f.get("husb"), f.get("wife"), *f["children"])
                if k and k not in people]
    if bad:
        raise UserError("Błędy w pliku:\n" + "\n".join(bad))
    return people


def merge(tree, data, probable=False, skip=(), different=(), author="Claude; do weryfikacji"):
    people = validate(data)
    ids = {k: p["ours"] for k, p in people.items() if p.get("ours")}
    for x in ids.values():
        tree.rec(x, "INDI")
    allowed = ("pewne", "prawdopodobne") if probable else ("pewne",)
    fams = []
    for f in data["families"]:
        if f["certainty"] in allowed:
            f = {**f, "children": [c for c in f["children"] if c not in skip]}
            f.update({s: None if f.get(s) in skip else f.get(s) for s in ("husb", "wife")})
            fams.append(f)
    members = lambda f: {k for k in (f["husb"], f["wife"], *f["children"]) if k}

    def reach(group):
        on, go = set(ids), True
        while go:
            go = False
            for f in group:
                if members(f) & on and not members(f) <= on:
                    on |= members(f)
                    go = True
        return on

    on, sure = reach(fams), reach([f for f in fams if f["certainty"] == "pewne"])
    new = [k for k in people if k in on and k not in ids]

    # Podobna osoba w drzewie: zatrzymaj się, zamiast tworzyć dublet.
    alike = []
    for r in tree.recs("INDI"):
        q = tree.person(r)
        if r.xref in ids.values():
            continue
        for k in new:
            p = people[k]
            a, b = year(q["birth"]["date"]), year((p.get("birth") or {}).get("date"))
            if (k not in different and norm(q["given"]).split()[:1] == norm(p["given"]).split()[:1] != []
                    and stem(q["surname"]) == stem(p["surname"]) and a and b and abs(a - b) <= 2):
                alike.append(f"{k} ~ {label(tree, r.xref)}")
    if alike:
        raise UserError("Podobne osoby są już w drzewie. Ustaw ours albo podaj --inna klucz:\n" + "\n".join(alike))

    log = []
    for k in new:
        p, src = people[k], people[k]["source"]
        node = tree.new_rec("INDI")
        ids[k] = node.xref
        # Bez daty śmierci osoba nie jest oznaczana jako zmarła; ustaw "dead": true, gdy to wiadomo.
        death = event(p.get("death"), src)
        tree.update_person(node.xref, {
            "given": p["given"] or "?", "surname": p["surname"] or "", "sex": p.get("sex") or "U",
            "birth": event(p.get("birth"), src), "dead": bool(death or p.get("dead")), "death": death,
            "unsure": k not in sure})
        text = ORIGIN[src] + (f" Zapis: {p['original']}." if p.get("original") else "")
        tree.add_finding(node.xref, {"topic": "Pochodzenie wpisu", "text": text, "status": DATE_STATUS[src],
                                     "by": author, "evidence": evidence(p.get("url"), src, tree.root)})
        log.append("nowa osoba: " + label(tree, node.xref) + (" ?" if k not in sure else ""))

    for f in fams:
        if not members(f) <= on or len(members(f)) < 2:
            continue
        h, w = ids.get(f["husb"]), ids.get(f["wife"])
        kids = [ids[c] for c in f["children"]]
        rec = None
        for r in tree.recs("FAM"):
            same = (not h or r.get("HUSB") == h) and (not w or r.get("WIFE") == w)
            shared = any(c.val in kids for c in r.all("CHIL"))
            if same and ((h and w) or shared):
                rec = r
                break
        if rec is None:
            free = [k for k in kids if not tree.rec(k, "INDI").get("FAMC")]
            if kids and not free and not (h and w):
                log.append(f"KONFLIKT, dzieci mają już rodziców: {kids}")
                continue
            rec = tree.new_rec("FAM")
            for x in (h, w):
                if x:
                    tree.add_spouse(rec, tree.rec(x, "INDI"))
        m = event(f.get("marriage"), f["source"])
        if m and not rec.first("MARR"):
            tree.update_family(rec.xref, m)
        for x in kids:
            child = tree.rec(x, "INDI")
            if child.get("FAMC") == rec.xref:
                continue
            if child.get("FAMC"):
                log.append("KONFLIKT, ma już rodziców: " + label(tree, x))
                continue
            tree.add_child(rec, child)
            names = " i ".join(label(tree, p) for p in (h, w) if p) or "nieznani, wspólni z rodzeństwem"
            tree.add_finding(x, {"topic": "Rodzice", "text": names, "why": f.get("why"), "status": f["certainty"],
                                 "by": author,
                                 "evidence": evidence(f.get("url"), f["source"], tree.root, f.get("against"))})
            log.append(f"rodzice: {label(tree, x)} <- {names}")
    lost = [k for k in people if k not in on and k not in skip]
    if lost:
        log.append("pominięte, brak dopuszczonego połączenia z drzewem: " + ", ".join(lost))
    return log


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    cmds = {n: sub.add_parser(n) for n in ("nowe", "osoby", "konce", "sprawdz", "ustalenie", "dopisz")}
    for c in cmds.values():
        c.add_argument("plik")
    cmds["nowe"].add_argument("--imie", required=True)
    cmds["nowe"].add_argument("--nazwisko", required=True)
    cmds["nowe"].add_argument("--plec", choices=["M", "F", "U"], default="U")
    cmds["osoby"].add_argument("szukaj", nargs="?", default="")
    cmds["konce"].add_argument("osoba")
    cmds["ustalenie"].add_argument("osoba")
    cmds["ustalenie"].add_argument("json")
    cmds["dopisz"].add_argument("json")
    cmds["dopisz"].add_argument("--prawdopodobne", action="store_true")
    split = lambda s: [x for x in s.split(",") if x]
    cmds["dopisz"].add_argument("--bez", type=split, default=[])
    cmds["dopisz"].add_argument("--inna", type=split, default=[])
    cmds["dopisz"].add_argument("--autor", default="Claude; do weryfikacji")
    for n in ("ustalenie", "dopisz"):
        cmds[n].add_argument("--zapisz", action="store_true")
    a = ap.parse_args()
    if a.cmd == "nowe":
        if Path(a.plik).exists():
            raise UserError("Plik już istnieje")
        t = Tree("0 HEAD\n1 GEDC\n2 VERS 5.5.1\n2 FORM LINEAGE-LINKED\n1 CHAR UTF-8\n0 TRLR")
        p = t.new_rec("INDI")
        t.update_person(p.xref, {"given": a.imie, "surname": a.nazwisko, "sex": a.plec})
        Path(a.plik).write_bytes(dump(t.roots).encode("utf-8"))
        return print("Utworzono:", label(t, p.xref))
    t = load(a.plik)
    if a.cmd == "osoby":
        for p in t.recs("INDI"):
            q = t.person(p)
            if norm(a.szukaj) in norm(q["given"] + " " + q["surname"]):
                print(label(t, p.xref) + (" ?" if q["unsure"] else ""))
    elif a.cmd == "konce":
        for gen, x in line_ends(t, a.osoba):
            print(f"pokolenie {gen}: {label(t, x)}")
    elif a.cmd == "sprawdz":
        errors, warnings = check(t)
        print(f"Osoby: {len(t.recs('INDI'))}, rodziny: {len(t.recs('FAM'))}, "
              f"błędy: {len(errors)}, ostrzeżenia: {len(warnings)}")
        print("\n".join(["BŁĄD " + e for e in errors] + ["UWAGA " + w for w in warnings]))
        return sys.exit(1 if errors else 0)
    else:
        data = json.loads(Path(a.json).read_text(encoding="utf-8"))
        if a.cmd == "ustalenie":
            t.add_finding(a.osoba, data)
            print("ustalenie:", label(t, a.osoba), "|", data["topic"], "|", data["text"])
        else:
            log = merge(t, data, a.prawdopodobne, a.bez, a.inna, a.autor)
            print("\n".join(log))
            if a.zapisz and any(x.startswith("KONFLIKT") for x in log):
                raise UserError("Nie zapisano. Rozstrzygnij konflikt rodziców albo pomiń osoby przez --bez.")
        if a.zapisz:
            save(a.plik, t)
        else:
            print("Podgląd, nic nie zapisano. Dodaj --zapisz.")


if __name__ == "__main__":
    try:
        main()
    except UserError as e:
        sys.exit(f"Błąd: {e}")
