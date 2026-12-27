"""Write the cases of a record: the governing chain and the keys (record_cases.py), signing and vouching (signing_cases.py),
optional signing, cover that is kept and a hail that lands once (gradual_cases.py), and matters (matter_cases.py).

    python3 -I tools/make_record_cases.py        (from the suite folder) writes record/ and the two ledgers of these areas

Every expected result is written by hand from the third part of rules-1.toml. No reader is asked. The only computed values
are the ids, the hashes of the files, and the signatures, which are made here from seeds that are no secret:
the keys of these cases guard nothing.
"""
import copy
import hashlib
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
SUITE = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SUITE.parent.parent / "hail" / "tools"))
from hailspec import sig  # noqa: E402
import make_body_cases as mb  # noqa: E402

OUT = SUITE / "record"
H = "hail/2-draft"
G, HAIL, DEC = "hail-governance", "hail", "hail-decision"
ALL3 = [HAIL, DEC, G]
SK = "sk-ssh-ed25519@openssh.com"
CASES = []


class Key:
    def __init__(self, name, typ="ssh-ed25519", app=b"ssh:"):
        self.name, self.typ, self.app = name, typ, app
        self.seed = hashlib.sha256(("hail-tests record key: " + name).encode()).digest()
        self.pub = sig.key_text(typ, sig.public(self.seed), app)

    def block(self, frame, namespace=G, **kw):
        kw.setdefault("app", self.app)
        return sig.sign(self.seed, namespace.encode(), frame, typ=self.typ, **kw)


ROOT, SPARE, ROOT2, SPARE2 = Key("root"), Key("spare", SK), Key("root 2"), Key("spare 2", SK)
ALEX, ALEX2, ALEX3, ALEXN, MORGAN1, BO, BO2 = (Key(n) for n in ("alex", "alex 2", "alex 3", "alex new", "morgan 1", "bo", "bo 2"))
COORD, PLANNER, BUILDER, BUILDER2, HELPER, STRANGER = (Key(n) for n in ("coordinator", "planner", "builder", "builder 2", "helper", "stranger"))
PLANNER2, LEAD = Key("planner 2"), Key("docs lead")
LETTERS = "0123456789abcdefghjkmnpqrstvwxyz"


class Rec:
    """One record under construction: hails by a short name, commits in order."""

    def __init__(self, depth="day"):
        self.hails, self.commits, self.n, self.depth, self.pin, self.complete = {}, [], 0, depth, None, True
        self.firsts = set()                                                     # the files that are to land first in their commit (settled)
        self.merges, self.changes = set(), []                                   # the commits with two parents; (commit, changes or removes, the name of a file)

    def ref(self, name):
        h = self.hails[name]
        return "%s %s" % (h["id"], hashlib.sha256(h["data"]).hexdigest())

    def hail(self, name, marker, frm, body, after=None, sup=None, re=("none",), keys=(), by=(), folder="governance", commit=None, to="record",
             blocks=None, ask=None, extra=(), at=None, matter=None, src=()):
        """by: the keys that sign, each a Key or (Key, namespace) or (Key, namespace, options of sig.sign).
        after: names of hails, or none. sup: the name of the hail superseded, or a full reference as text.
        at: the minute the id states, where it shall not follow the order in which the hails are made."""
        self.n += 1
        n = self.n if at is None else at
        an_id = "20261209T%02d%02dZ-%s-%s" % (10 + n // 60, n % 60, frm.split(" ")[0], "".join(LETTERS[(n * 7 + i * 11) % 32] for i in range(6)))
        lines = [H, "id: " + an_id, "from: " + frm, "to: " + to] + ["re: " + (self.ref(x) if x in self.hails else x) for x in re]
        lines += ["marker: " + marker, "written-at: 2026-12-09T%02d:%02d:00Z" % (10 + n // 60, n % 60)]
        lines += ["after: " + self.ref(x) for x in after] if after else ["after: none"]
        if matter:                                                              # the name of the hail that opened it, or the reference as text
            lines.append("matter: " + (self.ref(matter) if matter in self.hails else matter))
        if sup:
            lines.append("supersedes: " + (self.ref(sup) if sup in self.hails else sup))
        lines += ["%s: %s" % kv for kv in keys] + ["sources: %d" % len(src)] + ["[src#%d] %s" % (i, v) for i, v in enumerate(src, 1)]
        lines += list(body) + (["ask: " + ask] if ask else []) + ["end " + H]
        frame = ("\n".join(lines) + "\n").encode("utf-8")
        tail = []
        for b in by:
            if isinstance(b, Key):
                k, ns, opt = b, G, {}
            else:
                k, ns, opt = b[0], (b[1] if len(b) > 1 else G), (dict(b[2]) if len(b) > 2 else {})
            tail += k.block(opt.pop("frame", frame), ns, **opt)
        tail += list(extra)
        data = frame + ("\n".join(tail) + "\n").encode() if tail else frame
        date = "2026/12/09" if self.depth == "day" else "2026/12"
        self.hails[name] = {"id": an_id, "data": data, "path": "events/%s/%s/%s.txt" % (folder, date, an_id), "marker": marker, "frame": frame}
        if commit is None or commit >= len(self.commits):
            self.commits.append([])
            commit = len(self.commits) - 1
        self.commits[commit].append(name)
        return name

    def gov(self, name, doc, frm="person.morgan", **kw):
        return self.hail(name, "GOVERNANCE", frm, mb.emit(doc), **kw)

    def own(self, name, who, doc, **kw):
        return self.hail(name, "SELF-GOVERNANCE", "person." + who, mb.emit({"self": {who: doc}}), **kw)

    def note(self, name, frm="org.coordinator sess-1", **kw):
        """An ordinary hail, here only as an ancestor: this area does not judge it."""
        return self.hail(name, "INFORMATION", frm, ["The lane is open."], folder="hails", to="rust.planner", **kw)


def month(path):
    """The other path of the same hail: with the depth of months. It comes after the path with the day in the order of the bytes."""
    assert "/2026/12/09/" in path, path
    return path.replace("/2026/12/09/", "/2026/12/")


def settled(rec):
    """A copy of the record in which every file that is to land first in its commit does so by a path that is its own: the other
    files of that commit lie at the depth of months, which comes after the depth of days. No bytes of any hail change."""
    r = copy.deepcopy(rec)
    for names in r.commits:
        if any(n in r.firsts for n in names):
            for n in names:
                if n not in r.firsts:
                    r.hails[n]["path"] = month(r.hails[n]["path"])
    paths = [r.hails[n]["path"] for names in r.commits for n in names]
    assert len(paths) == len(set(paths)), "two files of a record at one path"
    return r


def case(name, rec, rule, about, head=None, results=None, halt=None, fact=None, own=None, keys=None, carries=(), changed=None, every=False, matters=None, asks=None, stops=None, away=None, owed=None, holds=None,
         sessions=None, checkpoints=None, submissions=None, merge=None, mutated=None, redactions=None, profiles=None, held=None):
    """results: for every GOVERNANCE and SELF-GOVERNANCE hail by its short name, "stands", the code that voids it,
    (code, the short name of the hail that made it void), or ("not-judged", code). own: the standing SELF-GOVERNANCE
    hail of each person. keys: holder -> [(Key, namespaces)].
    every: the case names every hail of its record; a hail that is no governing hail and stands is then written as
    ("signed", who, [keys]), ("vouched", who, [keys]) or "unsigned"."""
    assert name not in [c["name"] for c in CASES], name
    assert all(ch in "abcdefghijklmnopqrstuvwxyz0123456789-" for ch in name), name
    governing = [n for n, h in rec.hails.items() if not h.get("change") and (every or h["marker"] in ("GOVERNANCE", "SELF-GOVERNANCE") or h.get("stops"))]
    assert halt or sorted(results) == sorted(governing), (name, sorted(set(governing) ^ set(results or {})))
    for n, v in (results or {}).items():
        plain = rec.hails[n]["marker"] not in ("GOVERNANCE", "SELF-GOVERNANCE")
        covered = v == "unsigned" or (isinstance(v, tuple) and v[0] in ("signed", "vouched"))
        assert not (plain and v == "stands") and not (covered and not plain), (name, n, "a hail that is no governing hail stands with its cover, and no other")
    good = lambda v: v in ("stands", "unsigned") or (isinstance(v, tuple) and v[0] in ("signed", "vouched"))
    assert not rule.startswith("rule.") or bool(fact) == bool(halt or any(not good(v) for v in (results or {}).values())), \
        (name, "a case of a rule names the fact where it expects a code, and only there")
    CASES.append(dict(name=name, rec=settled(rec), rule=rule, about=about, head=head, results=results or {}, halt=halt, fact=fact,
                      own=own, keys=keys, carries=list(carries), changed=changed, matters=matters, asks=asks, stops=stops, away=away, owed=owed, holds=holds,
                      sessions=sessions, checkpoints=checkpoints, submissions=submissions, merge=merge, mutated=mutated, redactions=redactions, profiles=profiles, held=held))


def q(s):
    import json
    return json.dumps(s, ensure_ascii=False)


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    for c in CASES:
        rec, d = c["rec"], OUT / c["name"]
        (d / "files").mkdir(parents=True)
        lines = ["complete = %s" % ("true" if rec.complete else "false")]
        if rec.pin is not None:
            lines += ["", "[pin]", "record-id = %s" % q(rec.pin[0])] + (["root-keys = [%s]" % ", ".join(q(k.pub) for k in rec.pin[1])] if rec.pin[1] is not None else [])
            lines += ["last-head = %s" % q(rec.pin[2])] if len(rec.pin) > 2 else []     # the commit at which the reader last read the record
        for i, names in enumerate(rec.commits, 1):
            lines += ["", "[[commit]]", "id = %s" % q("c%d" % i)] + (["parents = 2"] if i - 1 in rec.merges else [])
            for n in names:
                (d / "files" / (n + ".hail")).write_bytes(rec.hails[n]["data"])
                lines += ["", "[[commit.adds]]", "path = %s" % q(rec.hails[n]["path"]), "file = %s" % q("files/%s.hail" % n)]
            for at, kind, n in rec.changes:                                     # a later commit changes a file under events, or takes it away
                if at == i - 1 and kind == "changes":
                    (d / "files" / (n + ".hail")).write_bytes(rec.hails[n]["data"])
                    lines += ["", "[[commit.changes]]", "path = %s" % q(rec.hails[n]["path"]), "file = %s" % q("files/%s.hail" % n)]
                elif at == i - 1:
                    lines += ["", "[[commit.removes]]", "path = %s" % q(rec.hails[n]["path"])]
        (d / "record.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        t = ["rule = %s" % q(c["rule"])] + (["fact = %s" % q(c["fact"])] if c["fact"] else []) + ['checks = ["record"]', "about = %s" % q(c["about"])]
        t += ["carries = [%s]" % ", ".join(q(x) for x in c["carries"])] if c["carries"] else []
        t += ["changed = %s" % q(c["changed"])] if c["changed"] else []
        t += ["rules-held = %d" % c["held"]] if c["held"] else []          # the newest rules file the reader of the case holds
        (d / "case.toml").write_text("\n".join(t) + "\n", encoding="utf-8")
        first = rec.hails[rec.commits[0][0]] if rec.commits and rec.commits[0] else None
        seen = hashlib.sha256((d / "record.toml").read_bytes())
        for names in rec.commits:
            for n in names:
                seen.update(rec.hails[n]["data"])
        for at, kind, n in sorted(rec.changes, key=lambda row: row[0]):        # then the files of the changes, commit by commit
            if kind == "changes":
                seen.update(rec.hails[n]["data"])
        e = ['format = "record-1"', "inputs-sha256 = %s" % q(seen.hexdigest()), "verdict = %s" % q("halt" if c["halt"] else "read")]
        if c["halt"]:
            e.append("halt = %s" % q(c["halt"]))
        else:
            e += ["record-id = %s" % q(hashlib.sha256(first["data"]).hexdigest()), "head = %s" % q(rec.hails[c["head"]]["id"])]
            e += ["merge = %s" % q(c["merge"])] if c["merge"] else []
            e += ["changed = %d" % len(c["mutated"])] if c["mutated"] else []
            e += ["redactions = %d" % len(c["redactions"])] if c["redactions"] else []
            for n, v in c["results"].items():
                named = "path = %s" % q(rec.hails[n]["path"]) if rec.hails[n].get("nameless") else "id = %s" % q(rec.hails[n]["id"])
                e += ["", "[[hail]]", named, "sha256 = %s" % q(hashlib.sha256(rec.hails[n]["data"]).hexdigest())]
                if v == "stands":
                    e += ['result = "stands"']
                elif v == "unsigned":
                    e += ['result = "stands"', 'cover = "unsigned"']
                elif isinstance(v, tuple) and v[0] in ("signed", "vouched"):
                    e += ['result = "stands"', "cover = %s" % q(v[0]), "signer = %s" % q(v[1]), "keys = [%s]" % ", ".join(q(t) for t in sorted(k.pub for k in v[2]))]
                elif isinstance(v, tuple) and v[0] == "not-judged":
                    e += ['result = "not-judged"', "code = %s" % q(v[1])]
                elif isinstance(v, tuple):
                    e += ['result = "void"', "code = %s" % q(v[0]), "by = %s" % q(rec.hails[v[1]]["id"])]
                else:
                    e += ['result = "void"', "code = %s" % q(v)]
            if c["profiles"] is not None:                                        # the profile of each subject, by the short name of its hail
                e += ["", "[profiles]"] + ["%s = %s" % (q(subject), q(rec.ref(n))) for subject, n in sorted(c["profiles"].items())]
            if c["own"] is not None:
                e += ["", "[own]"] + ["%s = %s" % (p, q(rec.hails[n]["id"])) for p, n in sorted(c["own"].items())]
            if c["keys"] is not None:
                rows = sorted((holder, k.pub, [x for x in ALL3 if x in ns]) for holder, ks in c["keys"].items() for k, ns in ks)
                for holder, pub, ns in rows:
                    e += ["", "[[key]]", "holder = %s" % q(holder), "public = %s" % q(pub), "namespaces = [%s]" % ", ".join(q(x) for x in ns)]
            if c["matters"] is not None:                                        # each matter by the short name of the hail that opened it
                e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "matters = %d" % len(c["matters"]))
                for m in c["matters"]:
                    by = rec.hails[m["by"]]
                    e += ["", "[[matter]]", "id = %s" % q(by["id"]), "sha256 = %s" % q(hashlib.sha256(by["data"]).hexdigest()), "name = %s" % q(m["name"]),
                          "title = %s" % q(m["title"]), "status = %s" % q(m.get("status", "open"))]
                    e += ["team = %s" % q(m["team"])] if m.get("team") else []
                    e += ["parent = %s" % q(rec.ref(m["parent"]))] if m.get("parent") else []
                    e += ["serves = [%s]" % ", ".join(q(rec.ref(x)) for x in m["serves"])] if m.get("serves") else []
                    e += ["tags = [%s]" % ", ".join(q(x) for x in m["tags"])] if m.get("tags") else []
        for who, act, to, yes, *more in (c.get("holds") or []):                 # who holds an act toward an address, at the end; more: marker, re
            extra = more[0] if more else {}
            e += ["", "[[holds]]", "who = %s" % q(who), "act = %s" % q(act), "to = %s" % q(to)]
            e += ["marker = %s" % q(extra["marker"])] if "marker" in extra else []
            e += ["re = %s" % q(rec.ref(extra["re"]))] if "re" in extra else []
            e += ["holds = %s" % ("true" if yes else "false")]
        if c.get("owed") is not None and not c["halt"]:                     # what is owed: (the short name of the hail, who owes, what)
            e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "owed = %d" % len(c["owed"]))
            for name, who, what in c["owed"]:
                e += ["", "[[due]]", "id = %s" % q(rec.hails[name]["id"]), "sha256 = %s" % q(hashlib.sha256(rec.hails[name]["data"]).hexdigest()),
                      "by = %s" % q(who), "what = %s" % q(what)]
        if c.get("away") is not None and not c["halt"]:
            e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "away = %s" % ("true" if c["away"] else "false"))
        if c.get("stops") is not None and not c["halt"]:                    # each stop in force by the short name of its hail
            e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "stops = %d" % len(c["stops"]))
            for name in c["stops"]:
                e += ["", "[[stop]]", "id = %s" % q(rec.hails[name]["id"]), "sha256 = %s" % q(hashlib.sha256(rec.hails[name]["data"]).hexdigest())]
        if c.get("asks") is not None and not c["halt"]:                     # each ask by the short name of its hail: (name, how it stands, the decision in force)
            e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "asks = %d" % len(c["asks"]))
            for name, state, dec, *more in c["asks"]:                         # more: the member who has it, the WILCO that claimed the decision, or the word lapsed
                by = rec.hails[name]
                e += ["", "[[ask]]", "id = %s" % q(by["id"]), "sha256 = %s" % q(hashlib.sha256(by["data"]).hexdigest()), "state = %s" % q(state)]
                e += ["decision = %s" % q(rec.ref(dec))] if dec else []
                for word in more:
                    e += ["taker = %s" % q(word)] if word.startswith("person.") else ["lapsed = true"] if word == "lapsed" else ["claim = %s" % q(rec.ref(word))]
        sha = lambda name: hashlib.sha256(rec.hails[name]["data"]).hexdigest()
        if c.get("sessions") is not None and not c["halt"]:                 # each running session: (bot, session, its START, the matters it holds)
            e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "sessions = %d" % len(c["sessions"]))
            for bot, sid, start, holds in c["sessions"]:
                e += ["", "[[session]]", "bot = %s" % q(bot), "session = %s" % q(sid), "id = %s" % q(rec.hails[start]["id"]), "sha256 = %s" % q(sha(start)),
                      "holds = [%s]" % ", ".join(q(rec.ref(m) if m in rec.hails else m) for m in holds)]
        if c.get("checkpoints") is not None and not c["halt"]:              # each checkpoint that counts: (its hail, bot, session, by, mode, matter, re, time, adds, marks)
            e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "checkpoints = %d" % len(c["checkpoints"]))
            for name, bot, sid, by, mode, matter, res, at, adds, marks in c["checkpoints"]:
                e += ["", "[[checkpoint]]", "id = %s" % q(rec.hails[name]["id"]), "sha256 = %s" % q(sha(name)), "bot = %s" % q(bot), "session = %s" % q(sid),
                      "by = %s" % q(by), "mode = %s" % q(mode)] + (["matter = %s" % q(rec.ref(matter) if matter in rec.hails else matter)] if matter else [])
                e += ["re = [%s]" % ", ".join(q(rec.ref(x) if x in rec.hails else x) for x in res), "at = %s" % q(at),
                      "adds = { %s }" % ", ".join("%s = { %s }" % (q(model), ", ".join("%s = %d" % kv for kv in sorted(row.items()))) for model, row in sorted(adds.items())),
                      "marks = [%s]" % ", ".join(q(x) for x in marks)]
        if c.get("submissions") is not None and not c["halt"]:              # each submission: (its hail, the head, the hail of its matter, withdrawn, the ready verdicts in force, the claim)
            e.insert(e.index("head = %s" % q(rec.hails[c["head"]]["id"])) + 1, "submissions = %d" % len(c["submissions"]))
            for name, pinned, matter, withdrawn, ready, claim in c["submissions"]:
                e += ["", "[[submission]]", "id = %s" % q(rec.hails[name]["id"]), "sha256 = %s" % q(sha(name)), "head = %s" % q(pinned), "matter = %s" % q(rec.ref(matter))]
                e += ["withdrawn = true"] if withdrawn else []
                e += ["ready = [%s]" % ", ".join(q(rec.ref(v)) for v in ready)] if ready else []
                e += ["claim = %s" % q(rec.ref(claim))] if claim else []
        for n, what in (c["redactions"] or []) if not c["halt"] else []:           # each redaction that stands: (its hail, the hail it takes or the picture as written)
            e += ["", "[[redaction]]", "id = %s" % q(rec.hails[n]["id"]), "sha256 = %s" % q(hashlib.sha256(rec.hails[n]["data"]).hexdigest()),
                  "takes = %s" % q(rec.hails[what].get("named") or rec.ref(what) if what in rec.hails else what)]
        for n, commit, what in (c["mutated"] or []) if not c["halt"] else []:     # each path that was changed: (the name of the file, the commit, how)
            e += ["", "[[mutated]]", "path = %s" % q(rec.hails[n]["path"]), "commit = %s" % q(commit), "what = %s" % q(what)]
        (d / "expect.toml").write_text("\n".join(e) + "\n", encoding="utf-8")
    print("cases written: %d (read %d, halt %d)" % (len(CASES), sum(not c["halt"] for c in CASES), sum(bool(c["halt"]) for c in CASES)))


AREAS = {
    "chain": ("gov-chain", "genesis-record-id", "root-keys", "root-loss", "key-retirement", "monotone-tables", "chain-incomplete", "checkpoint-exact"),
    "signing": ("signature-verify", "signing-required", "vouch", "filer-scope", "q-who-lands"),
    "matters": ("until-matter", "until-same-record"),
    "asks": ("decisions", "hail-acts", "hail-owner-rule", "brief-issuers", "send-recheck", "act-check"),
    "sessions": ("wake",),
    "merges": ("verdict-in-force", "merge", "member-merge"),
}
ABOUT = {"chain": "the governing chain and the keys", "signing": "signing and vouching", "matters": "grants that end with a matter",
         "asks": "asks, decisions and who holds an act of hailing", "sessions": "who may start a session of which bot",
         "merges": "submissions, verdicts and merge claims"}
LATER = {
    "sessions/025-start-carries-brief": "The roster let a START carry a brief that counted for nothing. In hail/2 the key brief stands on no session hail (use.brief): the rules of one hail refuse it, and nothing is left for replay.",
    "deciders/028-owner-mark": "The roster let the Owner mark one deciding person for a matter. hail/2 has no such mark: a member takes an ask up, and an owner always decides. Nothing of the mark is left to carry.",
    "deciders/058-removed-disclosure-signer": "A disclosure and who signed it are read by the tool that shares, at the time it shares (revision 4, 6.9); replay asks nothing of a disclosure.",
    "deciders/201-rev66-owner-merged-answer": "Whether a decision that came in by a merge counts is a rule of review and merge, the fourth area.",
    "carrying-permission/111-rev66-c6-11": "A hail is judged where it lands; nothing is carried in by a merge. The rules of review and merge, the fourth area, say what a merge brings.",
    "deciders/076-rev66-c7-06": "A brief that a merge would carry in: a brief is not carried, its hail is judged where it lands; what a merge brings is the fourth area's.",
    "deciders/077-rev66-c7-07": "A brief that a merge would carry in: a brief is not carried, its hail is judged where it lands; what a merge brings is the fourth area's.",
    "carrying-filings/104-rev66-c1-04": "That the head moved between the check and the push is met by the tool that files: it checks again on the head it lands on. Stage 4.",
    "filings/002-head-moved-descendant": "That the head moved between the check and the push is met by the tool that files: it checks again on the head it lands on. Stage 4.",
    "reading-chain/030-h4-head-moved-descendant": "That the head moved between the check and the push is met by the tool that files: it checks again on the head it lands on. Stage 4.",
    "carrying-permission/201-brief-withdrawn-at-landing": "The check of a brief at sending is the act check of the sending tool (revision 4, 8a). Stage 4.",
    "filings/022-two-grants": "Whether a filer may add a file for a sender is asked by the tool that files; replay asks nobody's right to file (define.committer).",
    "carrying-permission/107-rev66-c6-07": "That hail.toml is what replay gives is a rule of the layout of a record.",
    "merges/046-builder-key-replaced": "Whether a merge may land after the builder's key was replaced is asked where merges are judged; that the key's earlier signatures stand is held here.",
    "merges/047-reviewer-key-replaced": "Whether a verdict counts after the reviewer's key was replaced is asked where merges are judged.",
    "carried-signatures/107-rev66-c2-07": "hail/2 carries no commit in; that a submission signed before a retirement stays in force is asked where merges are judged.",
    "carried-signatures/108-rev66-c2-08": "As the case before it: asked where merges are judged.",
    "carried-signatures/109-rev66-c2-09": "As the case before it: asked where merges are judged.",
    "carried-signatures/204-historical-retirement": "As the case before it: asked where merges are judged.",
    "carrying-filings/106-rev66-c1-06": "Whether a filing may land under a grant that has ended is asked by the tool that files; replay asks nobody's right to file (define.committer). That the grant has ended is held here (define.grant-in-force).",
    "deciders/073-rev66-c7-03": "As the case before it: asked by the tool that files.",
    "filings/016-until-ended-earlier": "As the case before it: asked by the tool that files.",
    "grants/006-filer-ended": "Whether a filer whose grant has ended still files for its team is asked with who may hail whom, the next part of this area, and by the tool that files.",
    "merges/018-until-ended": "Whether a merge may land under a grant that has ended is asked where merges are judged; that the grant has ended is held here.",
    "deciders/035-unreadable-takeups-m1": "Who decides an ask, and what a take-up changes, is a rule of asks, the next part of this area.",
    "deciders/036-unreadable-takeups-o1": "As the case before it: a rule of asks.",
    "merges/034-security-tracker-elsewhere": "What the tag security of a matter does to the tier of a change is asked where merges are judged. Who may set the tag is held here.",
    "merges/035-security-tracker-elsewhere-unreadable": "As the case before it: asked where merges are judged.",
    "merges/038-brief-tier-elsewhere": "As the case before it: asked where merges are judged.",
}


def ledger(area):
    import tomllib
    led = tomllib.loads((SUITE / "ledger" / "sealanes-1-cases.toml").read_text(encoding="utf-8"))
    rows, out = [c["case"] for c in led["case"] if c["home"] in AREAS[area]], []
    out += ["# The roster cases on %s, and where each went. Written by make_record_cases.py." % ABOUT[area], ""]
    carried, everywhere = {}, [c["case"] for c in led["case"] if any(c["home"] in homes for homes in AREAS.values())]
    for c in CASES:
        assert not set(c["carries"]) - set(everywhere), (c["name"], sorted(set(c["carries"]) - set(everywhere)))
        for old in c["carries"]:
            if old not in rows:
                continue
            carried.setdefault(old, {"to": [], "changed": None})
            carried[old]["to"].append("record/" + c["name"])
            carried[old]["changed"] = c["changed"] or carried[old]["changed"]
    for old in rows:
        out.append("[case.%s]" % q(old))
        if old in carried:
            out += ['status = "carried"', "to = [%s]" % ", ".join(q(x) for x in carried[old]["to"])]
            out += ["changed = %s" % q(carried[old]["changed"])] if carried[old]["changed"] else []
        else:
            out += ['status = "later"', "why = %s" % q(LATER[old])]
        out.append("")
    (SUITE / "ledger" / ("sealanes-1-stage-3-%s-cases.toml" % area)).write_text("\n".join(out), encoding="utf-8")
    print("roster cases on %s: %d; carried %d; later %d" % (ABOUT[area], len(rows), len(carried), len(rows) - len(carried)))


for part in ("record_cases.py", "signing_cases.py", "gradual_cases.py", "matter_cases.py", "ask_cases.py", "session_cases.py", "area_cases.py", "filers_cases.py", "merge_cases.py", "layout_cases.py"):
    exec((HERE / part).read_text(encoding="utf-8")) if (HERE / part).exists() else None
if __name__ == "__main__":
    write()
    for area in AREAS:
        ledger(area)
