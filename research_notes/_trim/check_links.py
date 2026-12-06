#!/usr/bin/env python3
"""Link check over the corpus (research_notes/ except _trim/, and reports/).

Usage: python3 research_notes/_trim/check_links.py [-v] [--unresolved-only]
Classes checked (one row per reference):
  sect    `<file> § <number|heading>` (also short keys 05, 06, R1…, marks [R §n], [G §n], brief §n)
  own     bare `§ n`, "section n", "раздел n" read against the file it stands in
  title   a quoted sub-heading title after a file reference («…» or "…")
  line    `<corpus file>:<line>` / `<corpus file> lines a–b` / `git show 6800482:"<path>"` lines a–b
  hist    `git show 6800482:"<path>"` (path must exist at the commit)
  path    absolute paths /home/user/... and relative *.md paths
  id      R1-…/R2-… (Р1-…/Р2-…) findings; G/T/S/C/O/K numbers; E-facts; Q-A…Q-J; В1–В6
  leak    `_trim` mentions and ids defined only under _trim/ (UQ-, DU-, DD-, DR-, DS-, DQ-, RU-, US-, OV-)
Exit status 1 when anything is unresolved or leaked in a live file.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RN = ROOT / "research_notes"
D = RN / "Kadmos spec design"
N = RN / "Спецификация и онтология в Kadmos"
P = ROOT / "reports" / "Спецификация и онтология в Kadmos.md"
BASE = "6800482"
VERBOSE = "-v" in sys.argv
SUPERSEDED = {"02_planner_A_identity_first.md", "02_planner_B_prose_first.md",
              "02_planner_C_meaning_first.md", "02_planner_D_agents_first.md",
              "03_consolidated_candidates.md"}

files = sorted(p for p in RN.rglob("*.md") if "_trim" not in p.parts) + [P]
live = [p for p in files if p.name not in SUPERSEDED]
text = {p: p.read_text(encoding="utf-8").split("\n") for p in files}

# ---------- index of what exists ----------
H = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
LABEL = re.compile(r"\*\*([^*]+?)\*\*")


def norm(s):
    return re.sub(r"[`*_«»\"“”.,:;()—–-]+", " ", s).lower().split()


class Index:
    def __init__(self, path):
        self.path = path
        self.lines = text[path]
        self.heads, self.labels = [], []
        fence = False
        for i, l in enumerate(self.lines, 1):
            if l.lstrip().startswith("```"):
                fence = not fence
                continue
            if fence:
                continue
            m = H.match(l)
            if m:
                self.heads.append((i, m.group(2)))
            for b in LABEL.findall(l):
                self.labels.append((i, b))
        self.body = "\n".join(self.lines)

    def number(self, num):
        """A heading or a bold label that opens with the section number / id."""
        pat = re.compile(r"^(?:§\s*)?" + re.escape(num) + r"(?![\w.]*\d)(?:[.\s:—–-]|$)", re.I)
        pat_ru = re.compile(r"^(?:Вариант|Раздел)\s+" + re.escape(num) + r"\b", re.I)
        for src in (self.heads, self.labels):
            for i, t in src:
                t2 = t.strip("`* ")
                if pat.match(t2) or pat_ru.match(t2):
                    return i
        return None

    def title(self, words):
        w = norm(words)
        if not w:
            return None
        for src in (self.heads, self.labels):
            for i, t in src:
                tn = norm(t)
                for k in range(len(tn) - len(w) + 1):
                    if tn[k:k + len(w)] == w:
                        return i
        return None


IDX = {p: Index(p) for p in files}
BYNAME = {p.name: p for p in files if p != P and p.name != "README.md"}
KADMOS = Path("/home/user/kadmos")
SHORT = {  # short keys used inside the corpus
    "00": D / "00_owner_brief.md", "brief": D / "00_owner_brief.md",
    "01": D / "01_goals.md", "G": D / "01_goals.md",
    "05": D / "05_revised_candidates.md", "06": D / "06_acceptance.md",
    "R1": D / "04_review_1_distinctions_and_facts.md",
    "R2": D / "04_review_2_strategy_and_quality.md",
    "review 1": D / "04_review_1_distinctions_and_facts.md",
    "review 2": D / "04_review_2_strategy_and_quality.md",
    "R": P,  # mark [R §n …]: the research report (legend in 01_goals.md header)
}
RNOTE = {  # marks `[R <note> §n]` used in moved planner blocks
    "glossary": N / "glossary_ontology_evolution.md", "fpf": N / "fpf_patterns.md",
    "identifier_schemes": N / "identifier_schemes.md", "ids": N / "identifier_schemes.md",
    "roles": N / "product_vs_spec_writer_roles.md", "agents": N / "current_agents_and_artifacts.md",
    "kadmos": N / "kadmos_entity_model.md", "req42": N / "req42_and_requirements_templates.md",
    "linked": N / "requirements_as_linked_notes.md",
}

rows = []  # (class, status, file, line, ref, note)


def add(cls, ok, p, i, ref, note=""):
    rows.append((cls, "ok" if ok else "UNRESOLVED", p, i, ref, note))


def rel(p):
    return str(p.relative_to(ROOT))


def git_has(path):
    r = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{BASE}:{path}"],
                       capture_output=True)
    return r.returncode == 0


_len = {}


def git_len(path):
    if path not in _len:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:{path}"], capture_output=True)
        _len[path] = r.stdout.count(b"\n") if r.returncode == 0 else -1
    return _len[path]


# ---------- section references ----------
FILETOK = re.compile(
    r"(?P<path>(?:(?:\.\./)+|[ND]/|/home/user/devbox-setup/)[^`|\"]*?\.md|[\w.\-/]*[\w\-]+\.md)"
    r"|\b(?P<short>00|01|05|06|R1|R2)(?=\s*§)"
    r"|\[(?P<rmark>R|G)(?:\s+(?P<rnote>[a-z_0-9]+))?(?=\s*§)"
    r"|\b(?P<brief>[Bb]rief)(?=\s*§)"
    r"|(?P<review>[Rr]eview [12])(?=\s*§)")
TARGET = re.compile(
    r"§+\s*(?P<num>(?:[AB]\d+|Q\d+|R[12]-[A-Z]+-?\d+|\d+(?:\.\d+)*[a-z]?)"
    r"(?:\s*[–-]\s*(?:§\s*)?[AB]?\d+(?:\.\d+)*)?)(?![\w])"
    r"|§+\s*(?P<words>[A-Za-zА-Яа-яё«\"“][^`|;,)\]]*)")
EXTERNAL = re.compile(r"\[[^\]`]*$|(?:Reference|Specification|SNOMED|RFC \d+|ISO[ /\w]*\d+|SKOS|arc42|req42)[^`§]{0,25}$|\[(?:V|K|F|P|C|U|M|S|П)\b[^\]]*$|(?:standards|decisions|requests|deliberations)/[^`]*$"
                      r"|SKILL\.md[^§]*$|(?:FPF|A\.\d|C\.\d|F\.\d|NSTD|PSDA|GOALS|STR)[\w.]*[^§`]{0,12}$|D-\d{3}[^§`]{0,20}$")


def resolve_path(tok, here):
    tok = tok.strip()
    if tok.startswith("/home/user/devbox-setup/"):
        q = Path(tok)
        return q if q.exists() else None
    if tok.startswith("N/"):
        q = N / tok[2:]
    elif tok.startswith("D/"):
        q = D / tok[2:]
    elif "/" in tok:
        q = (here.parent / tok).resolve()
    else:
        q = BYNAME.get(tok, here.parent / tok) if here.parent != RN else here.parent / tok
        if not q.exists() and tok in BYNAME:
            q = BYNAME[tok]
    if not q.exists() and (KADMOS / tok).exists():
        q = KADMOS / tok
    return q if q.exists() else None


def check_section(target_file, num, words, p, i, shown):
    if target_file not in IDX:
        body = target_file.read_text(encoding="utf-8", errors="replace")
        w = (words or num or "").strip(" .\"“”«»")
        heads = [norm(h) for h in re.findall(r"^#+\s+(.*)$", body, re.M)]
        wn = norm(re.sub(r"[,;].*$", "", w))
        ok = any(h[:len(wn[:2])] == wn[:2] or " ".join(wn[:2]) in " ".join(h) for h in heads) if wn else True
        add("ext", ok, p, i, shown, f"{target_file} heading" + ("" if ok else " not found"))
        return
    ix = IDX[target_file]
    if num:
        parts = re.split(r"\s*[–-]\s*(?:§\s*)?", num) if not re.match(r"R[12]-", num) else [num]
        for part in parts:
            hit = ix.number(part)
            if hit is None and re.match(r"\d+(\.\d+)*[a-z]$", part):
                hit = ix.number(part[:-1])
            if hit is None and re.fullmatch(r"\d+\.\d+", part):  # point b of section a
                a, b = part.split(".")
                start = ix.number(a)
                if start:
                    nxt = min([h for h, _ in ix.heads if h > start] or [len(ix.lines) + 1])
                    for k in range(start, nxt - 1):
                        if re.match(rf"\s*{b}\.\s", ix.lines[k]):
                            hit = k + 1
                            break
            if hit is None and re.match(r"R[12]-", part):
                hit = ix.title(part)
            add("sect", hit is not None, p, i, shown,
                f"{target_file.name}:{hit}" if hit else f"no heading or label '{part}' in {target_file.name}")
    elif words.strip().startswith(("n ", "n]", "heading", "<")):
        return  # a legend placeholder, not a reference
    else:
        w = re.sub(r"\s+(and|in|of|at|for|with|is|are|has|holds|keeps|gives|—).*$", "", words.strip(" .\"“”«»"))
        hit = ix.title(w) or ix.title(" ".join(w.split()[:3])) or ix.title(" ".join(w.split()[:2]))
        add("sect", hit is not None, p, i, shown,
            f"{target_file.name}:{hit}" if hit else f"no heading '{w}' in {target_file.name}")


def scan_sections(p):
    fence = False
    carry = None
    for i, line in enumerate(text[p], 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence or "§" not in line:
            continue
        toks = [(m.start(), m.end(), m) for m in FILETOK.finditer(line)]
        if not (line.lstrip().startswith("§") and carry is not None):
            current, cur_end = None, -1
        else:
            current, cur_end = carry, len(line) - len(line.lstrip())
        for m in TARGET.finditer(line):
            s = m.start()
            before = [t for t in toks if t[1] <= s]
            gap = line[before[-1][1]:s] if before else None
            chained = cur_end >= 0 and re.fullmatch(
                r"[`\s,;]*(?:and|и|or)?[`\s]*(?:\([^)]{0,60}\))?[`\s,]*", line[cur_end:s]) is not None
            tf, kind = None, None
            if before and gap is not None and re.fullmatch(r"[`\s]*(?:\([^)]{0,40}\))?[`\s(]*", gap):
                t = before[-1][2]
                if t.group("path"):
                    tf = resolve_path(t.group("path"), p)
                    kind = "path"
                    if tf is not None and tf not in IDX and "(" in gap:
                        tf = p  # "(§ X" after a path of another repository is the citing note's own section
                    if tf is None:
                        if re.search(r"SKILL\.md|vault-spec|kadmos-links|landed-note|CAD-FR|D-\d{3}|…", t.group("path")):
                            current, cur_end = "EXT", m.end()
                            continue
                        tokp = t.group("path")
                        corpusish = re.search(r"Kadmos|reports/|research_notes|^\d\d_|^[ND]/", tokp) or tokp in BYNAME
                        if corpusish:
                            add("sect", False, p, i, line[t.start():m.end()].strip("`"), "file not found")
                        else:
                            rows.append(("ext-unchecked", "ok", p, i, line[t.start():m.end()].strip("`"),
                                         "file of another repository or an agent artefact; not checked"))
                        current, cur_end = "EXT", m.end()
                        continue
                elif t.group("short"):
                    tf = SHORT[t.group("short")]
                elif t.group("rmark"):
                    tf = RNOTE.get(t.group("rnote")) if t.group("rnote") else SHORT[t.group("rmark")]
                    if tf is None:
                        current, cur_end = "EXT", m.end()
                        continue
                elif t.group("brief"):
                    tf = SHORT["brief"]
                elif t.group("review"):
                    tf = SHORT[t.group("review").lower()]
                current = tf
            elif chained and current is not None:
                tf = current
            else:
                current = None
                tf = None
            cur_end = m.end()
            if tf == "EXT":
                continue
            shown = line[max(0, s - 45):m.end()].strip()
            if tf is None:
                if EXTERNAL.search(line[:s]):
                    continue
                # bare § : read against the file it stands in
                if m.group("num"):
                    ix = IDX[p]
                    parts = re.split(r"\s*[–-]\s*(?:§\s*)?", m.group("num"))
                    for part in parts:
                        hit = ix.number(part) or (ix.number(part[:-1]) if re.search(r"[a-z]$", part) else None)
                        rows.append(("own", "ok" if hit else "UNRESOLVED", p, i, shown,
                                     f"own file:{hit}" if hit else f"no '{part}' in own file"))
                continue
            check_section(tf, m.group("num"), m.group("words"), p, i, shown)
            carry = tf if re.fullmatch(r"[`\s,]*", line[m.end():]) else None
            # quoted sub-heading title right after the reference
            tail = line[m.end():m.end() + 160]
            q = re.match(r"`?\s*(?:,\s*)?[«\"“]([^»\"”]{4,90})[»\"”]", tail)
            if q and tf in IDX:
                hit = IDX[tf].title(q.group(1))
                if hit is None and q.group(1) in IDX[tf].body:
                    hit = "text"
                ru = tail.lstrip("` ,").startswith("«")
                if hit or ru:
                    rows.append(("title", "ok" if hit else "UNRESOLVED", p, i, f"{tf.name} «{q.group(1)}»",
                                 f"{tf.name}:{hit}" if hit else "no heading or bold label with this title"))
                else:
                    rows.append(("quote-after-ref", "ok", p, i, f"{tf.name} \"{q.group(1)}\"",
                                 "quoted words that are not a heading, label or text of the target: read as a quoted claim, checked by eye"))


# ---------- "section n" / «раздел n» read against the file it stands in ----------
SRC = {"A": "02_planner_A_identity_first.md", "B": "02_planner_B_prose_first.md",
       "C": "02_planner_C_meaning_first.md", "D": "02_planner_D_agents_first.md",
       "S": "03_consolidated_candidates.md"}


def scan_sources(p):
    """`Source: B 146–216; D 42–85` in the two files built from the superseded ones."""
    if p.name not in ("02_planner_detail.md", "03_design_space.md"):
        return
    for i, line in enumerate(text[p], 1):
        if not line.startswith("Source:"):
            continue
        head = re.split(r"[.:](?:\s|$)|\(", line[len("Source:"):])[0]
        for m in re.finditer(r"\b([ABCDS])\s+((?:\d+(?:–\d+)?(?:,\s*)?)+)", head):
            path = "research_notes/Kadmos spec design/" + SRC[m.group(1)]
            top = max(int(x) for x in re.findall(r"\d+", m.group(2)))
            add("line", git_has(path) and top <= git_len(path), p, i, "Source: " + m.group(0).strip(),
                f"{SRC[m.group(1)]}: {git_len(path)} lines at the commit")


def scan_own_words(p):
    if p.parent != D:
        return  # research notes cite sections of outside documents in words; README and the report are Russian prose about other files
    ix = IDX[p]
    fence = False
    for i, line in enumerate(text[p], 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        for m in re.finditer(r"(?<![\w`])([Ss]ections?|раздел(?:ы|е|а|у|ом|ах|ов)?|Раздел(?:ы)?)\s+"
                             r"(\d+(?:\.\d+)*(?:(?:\s*[–-]\s*|,\s*|\s+(?:and|и|or)\s+)\d+(?:\.\d+)*)*)", line):
            pre = line[max(0, m.start() - 70):m.start()]
            # "its section 1", "review 2's section 4", "<file>`, section n", "brief, section 3": another file
            other = re.search(r"(\.md`?[,\s(]+|[Bb]rief[,\s]+(?:§\s*\d+\s*)?|[Rr]eview [12](?:'s)?[,\s]+|\bits\s+|"
                              r"report[,\s]+|отчёт\w*[,\s]+|файла?\s+|его\s+|D-\d{3}[^.;]{0,30}|FPF[^.;]{0,30})$", pre)
            if other:
                continue
            for part in re.split(r"\s*[–-]\s*|,\s*|\s+(?:and|и|or)\s+", m.group(2)):
                hit = ix.number(part)
                rows.append(("own", "ok" if hit else "UNRESOLVED", p, i, line[max(0, m.start() - 30):m.end()].strip(),
                             f"own file:{hit}" if hit else f"no section '{part}' in own file"))


# ---------- titles of 06 quoted elsewhere ----------
T06 = ["Три написания составного идентификатора", "S9 — общая процедура", "S9 по шагам",
       "Вариант 1", "Вариант 2", "Вариант 3", "Общая база", "Расстановка по умолчанию"]


def scan_titles(p):
    if p.name == "06_acceptance.md":
        return
    for i, line in enumerate(text[p], 1):
        for q in re.findall(r"«([^»]{3,90})»", line):
            if re.search(r"[A-Za-z]", q) and not re.search(r"[А-Яа-я]", q):
                continue
            if p == P or p.name == "README.md":
                continue  # Russian prose; its own quotations are not titles
            hit = IDX[D / "06_acceptance.md"].title(q) or IDX[P].title(q)
            if hit is None and q in "\n".join(text[D / "06_acceptance.md"]):
                hit = "text"
            rows.append(("title", "ok" if hit else "UNRESOLVED", p, i, f"«{q}»",
                         f"06 or report:{hit}" if hit else "not a heading, label or text of 06 / the report"))
        for v in re.findall(r"Вариант\s+([0-9])", line):
            hit = IDX[D / "06_acceptance.md"].number(v)
            rows.append(("title", "ok" if hit else "UNRESOLVED", p, i, f"Вариант {v}", f"06:{hit}"))


# ---------- lines, history, paths ----------
def scan_lines_paths(p):
    for i, line in enumerate(text[p], 1):
        for m in re.finditer(r'git show (\w+):"([^"]+)"(?:[`\s,;(]*(?:§\s*[\d.]+[`\s,;]*)?(?:lines?|строк[аи]?)\s+(\d+)(?:\s*[–-]\s*(\d+))?)?', line):
            commit, path, a, b = m.groups()
            if "<" in path:
                rows.append(("hist", "ok", p, i, m.group(0)[:90], "pattern with a placeholder, not a path"))
                continue
            ok = commit == BASE and git_has(path)
            add("hist", ok, p, i, m.group(0)[:110], "" if ok else "path not at the commit")
            if ok and a:
                top = int(b or a)
                add("line", top <= git_len(path), p, i, m.group(0)[:110], f"{git_len(path)} lines at the commit")
        for m in re.finditer(r"(/home/user/(?:devbox-setup|kadmos)[^\s`\"'|,;)\]]*)", line):
            tok = m.group(1).rstrip(".:")
            if "…" in tok or "..." in tok or "<" in tok or "{" in tok or "*" in tok:
                continue
            tok2 = re.sub(r":\d+(-\d+)?$", "", tok)
            q = Path(tok2)
            ok = q.exists() or (Path(tok2 + " и онтология в Kadmos.md").exists() and "reports/Спецификация" in tok2)
            if not ok:  # paths with spaces: extend to the closing backtick
                rest = line[m.start():]
                full = rest.split("`")[0].rstrip(" .,:;")
                ok = Path(full).exists() or Path(re.sub(r"\s*§.*$", "", full)).exists()
                tok = full if ok else tok
            add("path", ok, p, i, tok[:110], "" if ok else "no such path")
            if "_trim" in tok:
                rows.append(("leak", "LEAK", p, i, tok, "absolute path into _trim/"))
        for m in re.finditer(r"(?<![\w/\"])((?:\.\./)+[^`\"|,;)\]]*?\.md|(?:[ND]/)[\w.\- ]+?\.md|(?<![\w\-])\d\d_[\w\-]+\.md|(?<![\w\-])[a-z][a-z0-9]*_[a-z0-9_]+\.md)", line):
            tok = m.group(1)
            if line[max(0, m.start() - 60):m.start()].rfind('git show') >= 0 and '"' in line[max(0, m.start() - 60):m.start()]:
                continue
            if "<" in tok or "…" in tok:
                continue
            q = resolve_path(tok, p)
            if q is None and not re.search(r"^\d\d_|^[ND]/|Kadmos|reports/", tok):
                continue  # a file of another repository
            if q is not None and KADMOS in q.parents:
                continue
            add("path", q is not None, p, i, tok, "" if q else "no such corpus file")
            if q is not None and q.name in SUPERSEDED and p.name not in SUPERSEDED:
                rows.append(("superseded-ref", "ok", p, i, tok, "names a superseded file kept in the tree"))
        # corpus file : line
        for m in re.finditer(r"\b(0\d_[\w\-]+\.md|[a-z0-9_]+\.md|0[0-6]|R[12])(?::| lines? )(\d+)(?:\s*[–-]\s*(\d+))?", line):
            name, a, b = m.groups()
            if 'git show' in line[max(0, m.start() - 120):m.start()]:
                continue
            tf = BYNAME.get(name) or SHORT.get(name)
            if tf is None:
                continue
            top = int(b or a)
            n = len(text[tf])
            note = f"{tf.name} has {n} lines"
            if tf.name not in SUPERSEDED and tf.name != "06_acceptance.md":
                note += "; edited since the baseline — line numbers are those of 6800482 unless stated"
            add("line", top <= n, p, i, m.group(0), note)
        if "_trim" in line and p.name not in SUPERSEDED:
            rows.append(("leak", "LEAK", p, i, line.strip()[:110], "mentions _trim"))


# ---------- ids ----------
def defined_ids():
    d = {}
    g = "\n".join(text[D / "01_goals.md"])
    for fam, n in (("G", 10), ("T", 13), ("S", 8), ("C", 13), ("O", 12), ("K", 16)):
        for k in range(1, n + 1):
            pat = re.compile(rf"(^#+\s+{fam}{k}\b|^\|\s*\**{fam}{k}\**\s*\||\*\*{fam}{k}\b[^*]*\*\*)", re.M)
            d[f"{fam}{k}"] = bool(pat.search(g))
    d["S9"] = "S9" in "\n".join(text[D / "00_owner_brief.md"])
    r1 = "\n".join(text[D / "04_review_1_distinctions_and_facts.md"])
    for k in range(1, 19):
        d[f"E{k}"] = bool(re.search(rf"(^#+\s+E{k}\b|^\|\s*\**E{k}\**\s*\||\*\*E{k}\b)", r1, re.M))
    c5 = "\n".join(text[D / "05_revised_candidates.md"])
    for ch in "ABCDEFGHIJ":
        d[f"Q-{ch}"] = bool(re.search(rf"^\|\s*\*\*Q-{ch}\*\*\s*\|", c5, re.M))
    a6 = "\n".join(text[D / "06_acceptance.md"])
    for k in range(1, 7):
        d[f"В{k}"] = bool(re.search(rf"^\|\s*\*\*В{k}\*\*\s*\|", a6, re.M))
    return d, c5


def scan_ids(p, d, c5):
    design = p.parent == D or p.name == "README.md" or p == P
    ledger = c5[c5.find("## 11. Disposition"):]
    for i, line in enumerate(text[p], 1):
        for m in re.finditer(r"(?<![\w-])([RР])([12])-((?:F|KN-|NE-|IS-|DF-|CP-)\d+)\b", line):
            fid = f"R{m.group(2)}-{m.group(3)}"
            ok = re.search(rf"(?<![\w-]){re.escape(fid)}(?!\d)", ledger) is not None
            if not ok:  # ranges such as R1-F2 … F9 or 'F4, F5' rows in the ledger
                fam = re.match(r"(R[12])-([A-Z]+-?)(\d+)", fid)
                ok = re.search(rf"{fam.group(1)}-[^|\n]*\b{re.escape(fam.group(2))}{fam.group(3)}\b", ledger) is not None
            add("id", ok, p, i, m.group(0), "05 § 11" if ok else "not in the ledger of 05 § 11")
        if design and p.name not in SUPERSEDED:
            for m in re.finditer(r"(?<![\w.\-/])(Q-[A-J]|В[1-9]|E\d{1,2}|[GTSCO]\d{1,2}|K[1-9]\d?)(?![\w.\-′]|\s*=)", line):
                tok = m.group(1)
                if tok not in d:
                    if re.match(r"[GTSCOK]\d|E\d", tok) and not re.match(r"(G1[1-9]|T1[4-9]|C1[4-9]|O1[3-9]|E19|E[2-9]\d|S1\d|K1[7-9]|K[2-9]\d)", tok):
                        continue
                    add("id", False, p, i, tok, "id outside the defined range")
                    continue
                add("id", d[tok], p, i, tok, "" if d[tok] else "no definition at the home")
        if p.name not in SUPERSEDED:
            for m in re.finditer(r"\b(UQ|DU|DD|DR|DS|DQ|RU|US|OV)-\d+", line):
                rows.append(("leak", "LEAK", p, i, m.group(0), "id defined only under _trim/"))


for p in files:
    scan_sections(p)
    scan_titles(p)
    scan_own_words(p)
    scan_sources(p)
    scan_lines_paths(p)
d, c5 = defined_ids()
for p in files:
    scan_ids(p, d, c5)

# ---------- report ----------
def is_live(p):
    return p.name not in SUPERSEDED


out = []
tot = {}
for cls, st, p, i, ref, note in rows:
    key = (cls, "live" if is_live(p) else "superseded", st)
    tot[key] = tot.get(key, 0) + 1
    if VERBOSE or st != "ok":
        out.append(f"{st}\t{cls}\t{rel(p)}:{i}\t{ref}\t{note}")
only = "--unresolved-only" in sys.argv
for l in out:
    if only and l.startswith("ok"):
        continue
    if "--live" in sys.argv and any(s in l.split("\t")[2] for s in SUPERSEDED):
        continue
    print(l)
print("\nclass\tscope\tstatus\tcount")
for k in sorted(tot):
    print("\t".join(k) + f"\t{tot[k]}")
bad = sum(v for k, v in tot.items() if k[1] == "live" and k[2] != "ok")
print(f"\nlive files: {sum(v for k, v in tot.items() if k[1] == 'live')} checked, {bad} unresolved or leaked")
sys.exit(1 if bad else 0)
