"""Write the cases of the tree of a record (tree_cases.py): hail-2/tree/.

    python3 -I tools/make_tree_cases.py        (from the suite folder)

A case holds a record, as a case of the record holds it (record.toml and files/); what the tree at its head holds beside the
files under events (tree.toml: .gitattributes, the checkpoints, each with its bytes, or what stands at a path where it is no
regular file); what is asked (ask.toml: checkpoints or filing); for a filing the commits that would follow the head and the
holder who brings them (filing.toml); and the expected answer (expect.toml), written by hand from the fifth part of
rules-1.toml. No check is asked. The computed values are the ids, hashes and signatures of the hails, which the tools of the
record cases make, and the bytes of a checkpoint, which this tool puts together from the hails that the case names
(define.checkpoints, written here a second time, in the function files_of).
"""
import hashlib
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
SUITE = HERE.parent
RECORD_TOOL = HERE / "make_record_cases.py"
src = RECORD_TOOL.read_text(encoding="utf-8")
ns = {"__file__": str(RECORD_TOOL), "__name__": "make_tree_cases"}
exec(compile(src[:src.index('\nfor part in ("record_cases.py"')], str(RECORD_TOOL), "exec"), ns)      # the tools of the record cases, not their last lines
for part in eval(src[src.index('\nfor part in ("record_cases.py"'):].split("\n")[1].split(" in ", 1)[1].rstrip(":")):
    exec((HERE / part).read_text(encoding="utf-8"), ns) if (HERE / part).exists() else None
OUT = SUITE / "tree"
TREE_CASES = []
BS = chr(92)
ATTR = b"* -text\n"
H = ns["H"]


def q(s):
    """A TOML basic string in ASCII: a code point beyond it is written by its number, four hex digits or eight."""
    out = json.dumps(s, ensure_ascii=False)
    return "".join(ch if ord(ch) < 128 else (BS + "u%04x" % ord(ch) if ord(ch) < 0x10000 else BS + "U%08x" % ord(ch)) for ch in out)


def body(rec, name):
    """The body of a hail as its file holds it: the lines after the line of sources and its sources, before the closing line."""
    lines = rec.hails[name]["frame"].decode("utf-8").split("\n")
    s = next(i for i, l in enumerate(lines) if l.startswith("sources: "))
    return ("\n".join(lines[s + 1 + int(lines[s][len("sources: "):]):len(lines) - 2]) + "\n").encode("utf-8")


def cp(gov, own=None, profiles=None):
    """The checkpoints as a case states them: the governing hail at the head, the own hail of each person, the profile of each subject."""
    return {"gov": gov, "own": dict(own or {}), "profiles": dict(profiles or {})}


def files_of(rec, state):
    """define.checkpoints: path -> bytes, from the hails that the state names."""
    text = body(rec, state["gov"])
    for person in sorted(state["own"], key=lambda n: n.encode("utf-8")):
        text += b"\n" + body(rec, state["own"][person])
    out = {"hail.toml": text}
    for subject, name in state["profiles"].items():
        out[("profiles/people/%s.toml" % subject[7:]) if subject.startswith("person.") else ("profiles/teams/%s.toml" % subject)] = body(rec, name)
    return out


class Held:
    """What a reader holds of one repository: commits, each with its parents and the name of its tree; the ids of objects that are
    no commits; trees, path by path: the text or the bytes of a file, or ("link",), ("submodule",)."""

    def __init__(self, name):
        self.name, self.commits, self.objects, self.trees = name, [], [], {}

    def commit(self, cid, tree=None, parents=()):
        self.commits.append((cid, list(parents), tree))
        return self

    def other(self, oid, kind="tag"):
        self.objects.append((oid, kind))
        return self

    def tree(self, name, files):
        self.trees[name] = dict(files)
        return self


def repos_text(repos):
    out = []
    for r in repos:
        out += ["[[repository]]", "name = %s" % q(r.name)]
        for cid, parents, tree in r.commits:
            out += ["", "[[repository.commit]]", "id = %s" % q(cid), "parents = [%s]" % ", ".join(q(p) for p in parents)] + (["tree = %s" % q(tree)] if tree else [])
        for oid, kind in r.objects:
            out += ["", "[[repository.object]]", "id = %s" % q(oid), "kind = %s" % q(kind)]
        for name, files in r.trees.items():
            out += ["", "[repository.tree.%s]" % name]
            for path, v in files.items():
                if isinstance(v, tuple):
                    out.append("%s = { kind = %s }" % (q(path), q(v[0])))
                elif isinstance(v, bytes):
                    out.append("%s = { kind = \"file\", hex = %s }" % (q(path), q(v.hex())))
                else:
                    out.append("%s = { kind = \"file\", text = %s }" % (q(path), q(v)))
        out.append("")
    return "\n".join(out)


def tk(name, rec, entry, about, cps, head=None, by=None, extra=None, drift=None, parents=None, verdict="allowed", fact=None, code=None, check=None, sources=None,
       repos=(), source=None, held=None):
    """rec: the commits of the record and, after them, those of the filing: the first `head` commits are the record (all of them where
    the checkpoints are asked). cps: {the index of a commit: the checkpoints as the tree holds them from that commit on}, or one such
    state for the last commit. extra: {the index of a commit: [(adds | changes | removes, path, bytes | ("link",) | ("submodule",) |
    None)]}: what the commit brings beside its hails and its checkpoints. drift: {the index of a commit: {path: bytes | ("link",) |
    None}}: what the tree holds at the path of a checkpoint from that commit on, where it is not what the state gives. parents: {the
    index of a commit of the filing: how many parents it has}, where not one. sources: the short name of the hail whose sources are
    asked, with repos: what the reader holds of the repositories; source: the number of the source that an expected refusal names."""
    n = len(rec.commits)
    head = n if head is None else head
    assert name not in [c["name"] for c in TREE_CASES] and all(ch in "abcdefghijklmnopqrstuvwxyz0123456789-" for ch in name), name
    assert (head < n) == (by is not None), (name, "a filing has commits and a holder who brings them")
    assert verdict in ("allowed", "refused", "not-judged") and (verdict == "refused") == (fact is not None) and (verdict != "allowed") == (code is not None), name
    cps = {head - 1: cps} if "gov" in cps else dict(cps)
    asked = "sources" if sources is not None else "filing" if by is not None else "checkpoints"
    assert (source is not None) == (verdict == "refused" and (check or asked) == "sources"), (name, "a refusal of the check sources names the source")
    TREE_CASES.append(dict(name=name, rec=ns["copy"].deepcopy(rec), entry=entry, about=about, cps=cps, head=head, by=by, extra=dict(extra or {}), drift=dict(drift or {}),
                           parents=dict(parents or {}), verdict=verdict, fact=fact, code=code, check=check or asked, asked=asked, sources=sources, repos=list(repos),
                           source=source, held=held))


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    for c in TREE_CASES:
        rec, d, head = c["rec"], OUT / c["name"], c["head"]
        (d / "files").mkdir(parents=True)

        def rows(key, items):
            out = []
            for path, data, label in items:
                out += ["", "[[%s]]" % key, "path = %s" % q(path)]
                if isinstance(data, bytes):
                    f = "files/%s.hail" % label if label else "files/b-%s" % hashlib.sha256(data).hexdigest()[:16]
                    (d / f).write_bytes(data)
                    out.append("file = %s" % q(f))
                elif data is not None:                                           # ("link",), ("submodule",), or ("link", the bytes that git keeps for it)
                    out.append("kind = %s" % q(data[0]))
                    if len(data) > 1:
                        (d / ("files/b-%s" % hashlib.sha256(data[1]).hexdigest()[:16])).write_bytes(data[1])
                        out.append("file = %s" % q("files/b-%s" % hashlib.sha256(data[1]).hexdigest()[:16]))
            return out
        state, over, prev, per, trees = None, {}, {}, [], []
        for i, names in enumerate(rec.commits):
            state = c["cps"].get(i, state)
            over.update(c["drift"].get(i, {}))
            files = dict(files_of(rec, state)) if state else {}
            for p, v in over.items():
                files.pop(p, None) if v is None else files.__setitem__(p, v)
            adds = [(rec.hails[x]["path"], rec.hails[x]["data"], x) for x in names]
            changes = [(rec.hails[x]["path"], rec.hails[x]["data"], x) for at, kind, x in rec.changes if at == i and kind == "changes"]
            removes = [(rec.hails[x]["path"], None, None) for at, kind, x in rec.changes if at == i and kind != "changes"]
            for kind, path, data in c["extra"].get(i, []):
                assert i >= head or path.startswith("events/"), (c["name"], "a commit of the record brings files under events")
                {"adds": adds, "changes": changes, "removes": removes}[kind].append((path, data, None))
            if i >= head:                                                        # the checkpoints as this commit leaves them, against the commit before
                adds += [(p, v, None) for p, v in sorted(files.items()) if p not in prev]
                changes += [(p, v, None) for p, v in sorted(files.items()) if p in prev and prev[p] != v]
                removes += [(p, None, None) for p in sorted(prev) if p not in files]
            per.append((adds, changes, removes))
            trees.append(files)
            prev = files
        lines = ["complete = true"]
        for i in range(head):
            lines += ["", "[[commit]]", "id = %s" % q("c%d" % (i + 1))] + (["parents = 2"] if i in rec.merges else [])
            lines += rows("commit.adds", per[i][0]) + rows("commit.changes", per[i][1]) + rows("commit.removes", per[i][2])
        (d / "record.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        at_head = trees[head - 1] if head else {}
        (d / "tree.toml").write_text("\n".join(rows("file", [(".gitattributes", ATTR, None)] + [(p, v, None) for p, v in sorted(at_head.items())])[1:]) + "\n", encoding="utf-8")
        (d / "ask.toml").write_text("check = %s\n" % q(c["asked"]) + ("hail = %s\n" % q(rec.hails[c["sources"]]["id"]) if c["sources"] else ""), encoding="utf-8")
        if c["sources"]:
            (d / "repos.toml").write_text(repos_text(c["repos"]), encoding="utf-8")
        if c["by"] is not None:
            lines = ["by = %s" % q(c["by"])]
            for i in range(head, len(rec.commits)):
                count = c["parents"].get(i, 2 if i in rec.merges else 1)                 # how many parents; or the id of its one parent, where it is not the commit before
                lines += ["", "[[commit]]", "id = %s" % q("f%d" % (i - head + 1))] + (["parent = %s" % q(count)] if isinstance(count, str) else ["parents = %d" % count] if count != 1 else [])
                lines += rows("commit.adds", per[i][0]) + rows("commit.changes", per[i][1]) + rows("commit.removes", per[i][2])
            (d / "filing.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        t = ["entry = %s" % q(c["entry"])] + (["fact = %s" % q(c["fact"])] if c["fact"] else []) + ['checks = ["tree"]', "about = %s" % q(c["about"])]
        t += ["rules-held = %d" % c["held"]] if c["held"] else []          # the newest rules file the reader of the case holds
        (d / "case.toml").write_text("\n".join(t) + "\n", encoding="utf-8")
        seen = hashlib.sha256()
        for f in sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and p.name not in ("expect.toml", "case.toml")):
            seen.update(f.encode("utf-8") + b"\0" + (d / f).read_bytes())
        e = ['format = "tree-1"', "inputs-sha256 = %s" % q(seen.hexdigest()), "verdict = %s" % q(c["verdict"])]
        e += ["check = %s" % q(c["check"]), "fact = %s" % q(c["fact"])] if c["fact"] else []
        e += ["code = %s" % q(c["code"])] if c["code"] else []
        e += ["source = %d" % c["source"]] if c["source"] is not None else []
        (d / "expect.toml").write_text("\n".join(e) + "\n", encoding="utf-8")
    print("cases written: %d (allowed %d, refused %d, not judged %d)" % (len(TREE_CASES), sum(c["verdict"] == "allowed" for c in TREE_CASES),
                                                                           sum(c["verdict"] == "refused" for c in TREE_CASES), sum(c["verdict"] == "not-judged" for c in TREE_CASES)))


LEDGER = SUITE / "ledger" / "sealanes-1-stage-3-layout-cases.toml"
HOMES = ("landing", "events-tree", "events-path", "events-add-only", "rewrites", "filing-adds-hails-only", "start-skills")
POINTS_HERE = ("is a rule of the layout of a record", "the layout of a record, the fifth area", "is asked by the tool that files")


def ledger():
    """The roster cases that this part owes a row: those of its homes, and those that a ledger of an earlier part left for the layout
    of a record. Each is carried by cases that are there, in tree/ or in record/, or has its reason."""
    import tomllib
    load = lambda p: tomllib.loads(p.read_text(encoding="utf-8"))
    owed = [c["case"] for c in load(SUITE / "ledger" / "sealanes-1-cases.toml")["case"] if c["home"] in HOMES]
    for f in sorted((SUITE / "ledger").glob("sealanes-1-stage-3-*-cases.toml")):
        if f != LEDGER:
            owed += [k for k, v in load(f)["case"].items() if v["status"] == "later" and any(p in v["why"] for p in POINTS_HERE)]
    carried, later = ns["CARRIED_TREE"], ns["LATER_TREE"]
    assert len(owed) == len(set(owed)) and set(owed) == set(carried) | set(later) and not set(carried) & set(later), (
        sorted(set(owed) - set(carried) - set(later)), sorted((set(carried) | set(later)) - set(owed)), sorted(set(carried) & set(later)))
    out = ["# The roster cases on the tree of a record, and where each went. Written by make_tree_cases.py.", ""]
    for old in sorted(owed):
        out.append("[case.%s]" % q(old))
        if old in carried:
            to, changed = carried[old]
            assert to and all((SUITE / t).is_dir() and t.split("/")[0] in ("tree", "record") for t in to), (old, to)
            out += ['status = "carried"', "to = [%s]" % ", ".join(q(t) for t in to)] + (["changed = %s" % q(changed)] if changed else [])
        else:
            out += ['status = "later"', "why = %s" % q(later[old])]
        out.append("")
    LEDGER.write_text("\n".join(out), encoding="utf-8")
    print("roster cases on the tree of a record: %d; carried %d; later %d; with what changed %d" % (len(owed), len(carried), len(later), sum(1 for v in carried.values() if v[1])))


ns.update(tk=tk, cp=cp, files_of=files_of, body=body, hashlib=hashlib, Held=Held)
exec(compile((HERE / "tree_cases.py").read_text(encoding="utf-8"), str(HERE / "tree_cases.py"), "exec"), ns)
if __name__ == "__main__":
    write()
    ledger()
