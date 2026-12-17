"""Write the cases of what is read off a code repository (code_cases.py): hail-2/code/.

    python3 -I tools/make_code_cases.py        (from the suite folder)

A case holds a record, as a case of the record holds it (record.toml and files/); a code repository (code.toml: the name by
which the record lists it, its default branch and the commit at its head, its commits and its trees); what is asked (ask.toml);
and the expected answer (expect.toml), written by hand from the fourth part of rules-1.toml. No check is asked: the only computed
values are the ids, hashes and signatures of the hails, which the tools of the record cases make. What is asked is one of four:
the check repository, the check merge, the tier of a head (define.tier), or who holds forge.push for a branch (define.holds-push).
"""
import hashlib
import json
import pathlib
import shutil
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
SUITE = HERE.parent
RECORD_TOOL = HERE / "make_record_cases.py"
src = RECORD_TOOL.read_text(encoding="utf-8")
ns = {"__file__": str(RECORD_TOOL), "__name__": "make_code_cases"}
exec(compile(src[:src.index('\nfor part in ("record_cases.py"')], str(RECORD_TOOL), "exec"), ns)      # the tools of the record cases, not their last lines
for part in eval(src[src.index('\nfor part in ("record_cases.py"'):].split("\n")[1].split(" in ", 1)[1].rstrip(":")):
    exec((HERE / part).read_text(encoding="utf-8"), ns) if (HERE / part).exists() else None
OUT = SUITE / "code"
CODE_CASES = []
BS = chr(92)


def q(s):
    """A TOML basic string in ASCII: a code point beyond it is written by its number, four hex digits or eight."""
    out = json.dumps(s, ensure_ascii=False)
    return "".join(ch if ord(ch) < 128 else (BS + "u%04x" % ord(ch) if ord(ch) < 0x10000 else BS + "U%08x" % ord(ch)) for ch in out)


class Repo:
    """A code repository as a check is given it: commits by an id, trees by a name. A file of a tree is its text; ("link",),
    ("submodule",) stand for what is no regular file."""

    def __init__(self, name="rust", default="main", head="h"):
        self.name, self.default, self.head, self.commits, self.trees = name, default, head, [], {}

    def tree(self, name, files):
        self.trees[name] = dict(files)
        return name

    def commit(self, cid, tree, parents=(), by=None, author="Sam Builder <sam@builders.example>", committer=None, trailers=(), bad=False):
        self.commits.append({"id": cid, "parents": list(parents), "tree": tree, "author": author, "committer": committer or author,
                             "signed-by": by.pub if by is not None else None, "bad": bad, "trailers": list(trailers)})
        return cid

    def text(self):
        out = ["name = %s" % q(self.name)] + (["default-branch = %s" % q(self.default)] if self.default else []) + (["head = %s" % q(self.head)] if self.head else [])
        for c in self.commits:
            out += ["", "[[commit]]", "id = %s" % q(c["id"]), "parents = [%s]" % ", ".join(q(p) for p in c["parents"]), "tree = %s" % q(c["tree"]),
                    "author = %s" % q(c["author"]), "committer = %s" % q(c["committer"])]
            out += ["signed-by = %s" % q(c["signed-by"])] if c["signed-by"] else []
            out += ['signature = "bad"'] if c["bad"] else []
            out += ["trailers = [%s]" % ", ".join(q(t) for t in c["trailers"])] if c["trailers"] else []
        for name, files in self.trees.items():
            out += ["", "[tree.%s]" % q(name)]
            for path, v in files.items():
                out.append("%s = %s" % (q(path), "{ kind = \"file\", text = %s }" % q(v) if isinstance(v, str) else "{ kind = %s }" % q(v[0])))
        return "\n".join(out) + "\n"


def kase(name, rec, repo, entry, about, ask, verdict="allowed", fact=None, code=None, tier=None, holds=None):
    """entry: the check or the define the case is about. ask: what ask.toml holds. A refusal names its check's fact and code. Where a
    tier or who holds forge.push is asked and the repository is not refused, the answer is told: the tier, or whether it is held."""
    assert name not in [c["name"] for c in CODE_CASES] and all(ch in "abcdefghijklmnopqrstuvwxyz0123456789-" for ch in name), name
    assert (verdict == "refused") == (fact is not None) == (code is not None), name
    assert ask["check"] in ("repository", "merge", "tier", "push") and (tier is None or holds is None), name
    assert verdict == "refused" or (ask["check"] == "tier") == (tier is not None) and (ask["check"] == "push") == (holds is not None), name
    verdict = "told" if tier is not None or holds is not None else verdict
    CODE_CASES.append(dict(name=name, rec=ns["copy"].deepcopy(rec), repo=ns["copy"].deepcopy(repo), entry=entry, about=about, ask=dict(ask), verdict=verdict, fact=fact, code=code,
                           tier=tier, holds=holds))


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    for c in CODE_CASES:
        rec, d = c["rec"], OUT / c["name"]
        (d / "files").mkdir(parents=True)
        lines = ["complete = %s" % ("true" if rec.complete else "false")]
        for i, names in enumerate(rec.commits, 1):
            lines += ["", "[[commit]]", "id = %s" % q("c%d" % i)]
            for n in names:
                (d / "files" / (n + ".hail")).write_bytes(rec.hails[n]["data"])
                lines += ["", "[[commit.adds]]", "path = %s" % q(rec.hails[n]["path"]), "file = %s" % q("files/%s.hail" % n)]
        (d / "record.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (d / "code.toml").write_text(c["repo"].text(), encoding="utf-8")
        (d / "ask.toml").write_text("\n".join("%s = %s" % (k, q(v)) for k, v in c["ask"].items()) + "\n", encoding="utf-8")
        t = ["entry = %s" % q(c["entry"])] + (["fact = %s" % q(c["fact"])] if c["fact"] else []) + ['checks = ["code"]', "about = %s" % q(c["about"])]
        (d / "case.toml").write_text("\n".join(t) + "\n", encoding="utf-8")
        seen = hashlib.sha256()
        for n in ("record.toml", "code.toml", "ask.toml"):
            seen.update((d / n).read_bytes())
        for names in rec.commits:
            for n in names:
                seen.update(rec.hails[n]["data"])
        e = ['format = "code-1"', "inputs-sha256 = %s" % q(seen.hexdigest()), "verdict = %s" % q(c["verdict"])]
        e += ["check = %s" % q(c["ask"]["check"] if c["fact"] not in REPOSITORY_FACTS else "repository"), "fact = %s" % q(c["fact"]), "code = %s" % q(c["code"])] if c["fact"] else []
        e += ["tier = %s" % q(c["tier"])] if c["tier"] else []
        e += ["holds = %s" % ("true" if c["holds"] else "false")] if c["holds"] is not None else []
        (d / "expect.toml").write_text("\n".join(e) + "\n", encoding="utf-8")
    print("cases written: %d (allowed %d, refused %d, told %d)" % (len(CODE_CASES), sum(c["verdict"] == "allowed" for c in CODE_CASES),
                                                                    sum(c["verdict"] == "refused" for c in CODE_CASES), sum(c["verdict"] == "told" for c in CODE_CASES)))


HOMES = ("forge-push", "tier", "independence", "check-source", "skills-integrity", "q-definition-mismatch", "q-pointer-file", "q-default-branch")
POINTS_HERE = ("where the merge commit is checked", "where merges are judged", "the fourth area")
LEDGER = SUITE / "ledger" / "sealanes-1-stage-3-code-cases.toml"


def ledger():
    """The roster cases that this part owes a row: those of its homes, and those that a ledger of an earlier part left for where merges
    are checked. Each is carried by cases that are there, or has its reason."""
    load = lambda p: tomllib.loads(p.read_text(encoding="utf-8"))
    owed = [c["case"] for c in load(SUITE / "ledger" / "sealanes-1-cases.toml")["case"] if c["home"] in HOMES]
    for f in sorted((SUITE / "ledger").glob("sealanes-1-stage-3-*-cases.toml")):
        if f != LEDGER:
            owed += [k for k, v in load(f)["case"].items() if v["status"] == "later" and any(p in v["why"] for p in POINTS_HERE)]
    carried, later, names = ns["CARRIED"], ns["LATER_CODE"], {c["name"] for c in CODE_CASES}
    assert len(owed) == len(set(owed)) and set(owed) == set(carried) | set(later) and not set(carried) & set(later), (
        sorted(set(owed) - set(carried) - set(later)), sorted((set(carried) | set(later)) - set(owed)), sorted(set(carried) & set(later)))
    out = ["# The roster cases on what is read off a code repository, and where each went. Written by make_code_cases.py.", ""]
    for old in sorted(owed):
        out.append("[case.%s]" % q(old))
        if old in carried:
            to, changed = carried[old]
            assert to and all(t in names or (t.startswith("record/") and (SUITE / t).is_dir()) for t in to), (old, to)
            out += ['status = "carried"', "to = [%s]" % ", ".join(q(t if "/" in t else "code/" + t) for t in to)]
            out += ["changed = %s" % q(changed)] if changed else []
        else:
            out += ['status = "later"', "why = %s" % q(later[old])]
        out.append("")
    LEDGER.write_text("\n".join(out), encoding="utf-8")
    print("roster cases on what is read off a code repository: %d; carried %d; later %d" % (len(owed), len(carried), len(later)))


REPOSITORY_FACTS = ("record-whole", "default-known", "pointer-file", "pointer-alone", "pointer-form", "pointer-record", "pointer-place")
ns.update(Repo=Repo, kase=kase, q=q)
exec((HERE / "code_cases.py").read_text(encoding="utf-8"), ns)
if __name__ == "__main__":
    write()
    ledger()
