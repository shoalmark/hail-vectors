# The cases of the fifth area: the tree of a record. So far: where a file lies (define.path-of-a-hail, define.at-its-path).
# Read by make_record_cases.py after merge_cases.py. Every expected result is written by hand from the entries.
# ruff: noqa
PATH, AT, POH = "h-path-mismatch", "define.at-its-path", "define.path-of-a-hail"


def moved(r, name, old, new):
    """The file of a hail lies at another path than the tool gave it. Its bytes do not change."""
    assert old in r.hails[name]["path"], (name, r.hails[name]["path"])
    r.hails[name]["path"] = r.hails[name]["path"].replace(old, new)


r = base(); say(r, "n1", A, [ALEX]); moved(r, "n1", "/2026/12/09/", "/2026/12/10/"); say(r, "n2", A, [ALEX])
c2("hail-under-the-folder-of-another-day", r, AT,
   "A member's hail, rightly signed, lies under the folder of the day after the date of its id. It passes the rules of one hail and lies at "
   "neither of its paths: void. The member's next hail, at its path, stands.", {"g0": ST, "n1": PATH, "n2": SG(A, ALEX)})
r = base(); say(r, "n1", A, [ALEX]); moved(r, "n1", "events/hails/", "events/governance/"); say(r, "n2", A, [ALEX])
c2("hail-under-the-folder-of-another-marker", r, AT,
   "An INFORMATION lies under events/governance, the folder of governing hails. It is void for where it lies. Its own reading is refused, not "
   "left unjudged: it stops no reading, and the hail after it stands.", {"g0": ST, "n1": PATH, "n2": SG(A, ALEX)})
r = base(); say(r, "n1", A, [ALEX]); r.hails["n1"]["path"] = "events/hails/2026/12/09/a-note-from-alex.txt"
c2("hail-in-a-file-that-is-not-named-by-its-id", r, AT,
   "A hail lies in the right folder of the right day in a file of another name than its id: void.", {"g0": ST, "n1": PATH})
r = base(); say(r, "n1", A, [ALEX]); r.hails["n1"]["path"] = r.hails["n1"]["path"][:-len(".txt")]
c2("hail-in-a-file-without-the-ending", r, AT,
   "The file of a hail is named by its id and lacks the ending .txt: void.", {"g0": ST, "n1": PATH})
r = base(); say(r, "n1", A, [ALEX]); moved(r, "n1", "/2026/12/09/", "/2026/12/")
c2("hail-at-the-depth-of-months-in-a-record-of-days", r, POH,
   "The governing state says that dates are written to the day. A hail lies under the folder of its month, with no folder of the day. Replay "
   "takes either depth for a file that has landed: it stands. The depth of the governing state binds the tool that files, not replay.",
   {"g0": ST, "n1": SG(A, ALEX)})
r = Rec(); r.gov("g0", O(**{"date-depth": "month"}), by=BOTH); say(r, "n1", A, [ALEX])
c2("hail-at-the-depth-of-days-in-a-record-of-months", r, POH,
   "The governing state says that dates are written to the month. The first hail and a member's hail lie under folders of the day: each stands.",
   {"g0": ST, "n1": SG(A, ALEX)})
r = base(); then(r, named(O(), "Two")); moved(r, "g1", "events/governance/", "events/hails/")
case("governing-hail-under-the-folder-of-other-hails", r, AT,
     "A governing hail of the root holder, rightly signed, lies under events/hails. It is void for where it lies and does not become the head.",
     head="g0", results={"g0": ST, "g1": PATH})
r = Rec(); r.gov("g0", O(), by=BOTH); moved(r, "g0", "/2026/12/09/", "/2026/12/10/")
case("first-hail-of-a-record-under-the-folder-of-another-day", r, RG,
     "The first hail of a record lies under the folder of another day than its id's. Its own reading in the record is refused: it is no "
     "first hail, and nothing of the record is judged.", halt="h-genesis", fact="genesis-form")
r = base(); say(r, "n1", A, [ALEX]); moved(r, "n1", "/2026/12/09/", "/2026/12/10/")
r.hails["again"] = dict(r.hails["n1"], path=r.hails["n1"]["path"].replace("/2026/12/10/", "/2026/12/09/")); r.commits.append(["again"])
c2("file-at-a-wrong-path-holds-its-id", r, AT,
   "A hail lands at a wrong path and is void. The same bytes are filed again at the right path in the next commit. The first file holds the id, "
   "as every file does whose id can be read: the second is void, and nothing that was void comes back.", {"g0": ST, "n1": PATH, "again": DUPL})
r = base(); say(r, "n1", A, [ALEX])
r.hails["n1"]["data"] = r.hails["n1"]["data"].replace(b"sources: 0\n", b"sources: 1\n[src#1] hail:" + r.ref("g0").encode() + b"\n")
moved(r, "n1", "/2026/12/09/", "/2026/12/10/")
c2("refused-file-at-a-wrong-path-keeps-its-own-fault", r, AT,
   "A file is refused in its own reading, for a source that no line cites, and lies under the folder of another day. It keeps the first fault "
   "of its reading; its path is not asked. One mistake gives one fault.", {"g0": ST, "n1": "h-source-uncited"})
r = base(); say(r, "n1", A, [ALEX])
put_file(r, "x", month(r.hails["n1"]["path"]), b"hail/2-draft sealed\nid: " + r.hails["n1"]["id"].encode() + b"\nend hail/2-draft sealed\n"); say(r, "n2", A, [ALEX])
c2("named-form-sealed-among-hails", r, AT,
   "A file of the named form sealed lies under events/hails, at the second path of a hail that stands, and states the id of that hail. This "
   "reader does not know the form: the file is not judged, and it is named by its path. It is asked nothing of where it lies; it holds no id, "
   "so the hail whose id it states stands; and it stops no reading: the hail after it stands.",
   {"g0": ST, "n1": SG(A, ALEX), "x": ("not-judged", "h-unknown-form"), "n2": SG(A, ALEX)})
# ---------------------------------------------------------------------------------------------
# What should not have landed: a commit with two parents; a file that is changed or taken away later
# ---------------------------------------------------------------------------------------------
MIR, NCH = "define.merge-in-a-record", "define.never-changes"
MERGED = ("not-judged", "h-record-merge")


def two_parents(r):
    """The last commit of the record so far has two parents."""
    r.merges.add(len(r.commits) - 1)


def later(r, of, data=None, commit=None):
    """A later commit changes the bytes at the path of a file, or takes the path away where no bytes are given. In a commit of its own
    where none is named."""
    if commit is None:
        r.commits.append([])
        commit = len(r.commits) - 1
    name = "%s-later-%d" % (of, len(r.changes))
    r.hails[name] = dict(r.hails[of], data=data, change=True)                  # no file that lands: the case names no result for it
    r.changes.append((commit, "changes" if data is not None else "removes", name))
    return "c%d" % (commit + 1)


r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX]); two_parents(r); say(r, "n3", A, [ALEX])
c2("commit-with-two-parents-stops-the-reading", r, MIR,
   "A member's hail stands. The next commit has two parents and brings a hail; a third commit brings another. The reading stops before the "
   "commit with two parents: neither hail is judged, and what replay gives names that commit.",
   {"g0": ST, "n1": SG(A, ALEX), "n2": MERGED, "n3": MERGED}, merge="c3")
r = base(); then(r, named(O(), "Two")); two_parents(r)
case("governing-hail-in-a-commit-with-two-parents", r, MIR,
     "A commit with two parents brings a governing hail of the root holder, rightly signed. It is not judged, and the head is the first hail.",
     head="g0", results={"g0": ST, "g1": MERGED}, merge="c2")
r = base(); r.commits.append([]); two_parents(r); say(r, "n1", A, [ALEX])
c2("commit-with-two-parents-that-brings-no-file", r, MIR,
   "A commit with two parents brings no file under events. The reading stops before it all the same: the hail of the next commit is not judged.",
   {"g0": ST, "n1": MERGED}, merge="c2")
r = base(); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", A, [ALEX]); two_parents(r)
c2("commit-with-two-parents-after-the-reading-has-stopped", r, MIR,
   "A governing hail of rules-version 2 stops the reading. A later commit has two parents. The reading stays stopped where it stopped first, "
   "with that cause: the hail of the later commit is not judged for the rules-version, and replay names no commit with two parents.",
   {"g0": ST, "g1": STOPPED, "n1": STOPPED})
r = base(); say(r, "n1", A, [ALEX]); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); two_parents(r)
c2("commit-with-two-parents-that-brings-a-governing-hail-of-a-later-version", r, MIR,
   "One commit has two parents and brings a governing hail of rules-version 2. The reading stops before the commit, so the file is not read "
   "for what would stop it: it is not judged for the commit that brought it.", {"g0": ST, "n1": SG(A, ALEX), "g1": MERGED}, merge="c3")

r = base(); say(r, "n1", A, [ALEX]); at = later(r, "n1", b"These are other bytes.\n"); say(r, "n2", A, [ALEX], after=["g0", "n1"])
c2("file-that-a-later-commit-changes-is-read-as-it-landed", r, NCH,
   "A member's hail stands. A later commit puts other bytes at its path. Replay reads the hail as it first landed: it stands, a later hail that "
   "names it in after names it by the hash of the bytes that landed, and stands. What replay gives names the path as changed, with the commit.",
   {"g0": ST, "n1": SG(A, ALEX), "n2": SG(A, ALEX)}, mutated=[("n1", at, "changed")])
r = base(); say(r, "n1", A, [ALEX]); at = later(r, "n1"); say(r, "n2", A, [ALEX], after=["g0", "n1"])
c2("file-that-a-later-commit-takes-away-stands", r, NCH,
   "A later commit takes the file of a hail away. The hail stands as it landed, and the hail that names it in after stands. What replay gives "
   "names the path as taken away.", {"g0": ST, "n1": SG(A, ALEX), "n2": SG(A, ALEX)}, mutated=[("n1", at, "taken away")])
r = base(); then(r, named(O(), "Two")); at = later(r, "g1", b"record = 3\n")
case("governing-hail-that-a-later-commit-changes-is-the-head-as-it-landed", r, NCH,
     "A governing hail stands and is the head. A later commit puts other bytes at its path. The head is the hail as it landed.",
     head="g1", results={"g0": ST, "g1": ST}, mutated=[("g1", at, "changed")])
r = base(); say(r, "n1", A, [ALEX]); at1 = later(r, "n1"); at2 = later(r, "n1", r.hails["n1"]["data"])
c2("path-that-is-taken-away-and-filled-again", r, NCH,
   "One commit takes the file of a hail away, and the next puts the same bytes back at its path. The hail landed once, at the first commit "
   "that held it, and stands. Both commits are named: the path was taken away and then changed.",
   {"g0": ST, "n1": SG(A, ALEX)}, mutated=[("n1", at1, "taken away"), ("n1", at2, "changed")])
r = base(); say(r, "n1", A, [ALEX]); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); later(r, "n1", b"These are other bytes.\n")
c2("change-after-the-reading-has-stopped-is-not-named", r, NCH,
   "A governing hail of rules-version 2 stops the reading. A later commit changes the file of a hail that stood. Nothing after the stop is "
   "judged: replay names no path as changed.", {"g0": ST, "n1": SG(A, ALEX), "g1": STOPPED})
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX]); two_parents(r); later(r, "n1", b"These are other bytes.\n", commit=2)
c2("change-in-the-commit-with-two-parents-is-not-named", r, NCH,
   "The commit with two parents also changes the file of a hail that stood. The reading stops before that commit: its change is not named.",
   {"g0": ST, "n1": SG(A, ALEX), "n2": MERGED}, merge="c3")
# ---------------------------------------------------------------------------------------------
# Redaction: who may redact, what, and what it takes; tombstones
# ---------------------------------------------------------------------------------------------
RDX, RDOES, TOMB = "rule.redaction", "define.redaction-does", "define.tombstone"
RED, RINV, ROOTP = "h-redacted", "h-redaction-invalid", "h-root-protected"


def afters(r, name):
    """The after lines of a hail of the record, as it writes them."""
    return [l[len("after: "):] for l in r.hails[name]["frame"].decode("utf-8").split("\n") if l.startswith("after: ")]


def redaction(r, name, target, by=((ROOT, G),), frm=M, original=None, **kw):
    """A REDACTION of a hail of the record: by the root holder, signed with the root key in the namespace of governing, where nothing
    else is said. It names the hail in re and copies its after lines."""
    kw.setdefault("after", [target] if target in r.hails else ["g0"])
    keys = [("reason", "secret-leak")] + [("original-after", v) for v in (afters(r, target) if original is None else original)]
    named = r.hails[target].get("named", target) if target in r.hails else target
    return say(r, name, frm, list(by), marker="REDACTION", to="record", re=(named,), keys=keys, body=("A key was pasted into this hail.",), folder="governance", **kw)


def unfiled(r, name):
    """The hail is made and lands in no commit: its bytes are known and are not in the record."""
    for names in r.commits:
        if name in names:
            names.remove(name)
    r.commits = [names for names in r.commits if names]
    r.hails[name]["change"] = True


def tomb_bytes(r, of, by, extra=()):
    h = r.hails[of]
    lines = [H + " tombstone", "id: " + h["id"], "original-sha256: " + hashlib.sha256(h["data"]).hexdigest()] + ["after: " + v for v in afters(r, of)]
    return ("\n".join(lines + list(extra) + ["redacted-by: " + (r.ref(by) if by in r.hails else by), "end " + H + " tombstone"]) + "\n").encode("utf-8")


def tomb(r, name, of, by, commit=None, **kw):
    """The tombstone of a hail lands as a file of its own, at the path of that hail."""
    data = tomb_bytes(r, of, by, **kw)
    r.hails[name] = {"id": r.hails[of]["id"], "data": data, "path": r.hails[of]["path"], "marker": None, "frame": data, "named": r.ref(of)}
    if commit is None:
        r.commits.append([name])
    else:
        r.commits[commit].append(name)


r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1")
c2("redaction-by-the-root-key-takes-a-hail", r, RDOES,
   "A member's hail stands. The root holder files a REDACTION of it, signed with the root key in the namespace of governing: it names the hail "
   "by id and hash and copies its after line. The REDACTION stands, and the hail is redacted from there on: void, by that REDACTION.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")])
r = Rec(); r.gov("g0", OWN2, by=BOTH); say(r, "n1", PL, [PLANNER]); redaction(r, "x1", "n1", by=[(ALEX, G)], frm=A)
c2("redaction-by-an-owner-with-a-key-that-is-no-root-key", r, RDX,
   "A second owner files a REDACTION and signs it with that owner's first key, which lists the namespace of governing. The rule cover lets it "
   "stand as a signed hail of its sender. It redacts nothing: no key but a root key redacts. Void, and the hail it names stands.",
   {"g0": ST, "n1": PS, "x1": ROOTP}, fact="redaction-root")
r = base(); then(r, named(O(), "Two")); redaction(r, "x1", "g1")
c2("redaction-of-a-governing-hail", r, RDX,
   "A REDACTION names a governing hail. The governing chain is what every reader needs to judge everything else: void, and the hail stays the head.",
   {"g0": ST, "g1": ST, "x1": RINV}, head="g1", fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); redaction(r, "x2", "x1")
c2("redaction-of-a-redaction", r, RDX, "A REDACTION names a REDACTION that stands: void. What the first took stays taken.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT), "x2": RINV}, fact="redaction-names", redactions=[("x1", "n1")])
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); redaction(r, "x1", "s1")
c2("redaction-of-a-hail-of-a-person-s-own-keys", r, RDX, "A REDACTION names a SELF-GOVERNANCE hail: void, and the hail stands.",
   {"g0": ST, "s1": ST, "x1": RINV}, fact="redaction-names", own={"alex": "s1"})
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", r.hails["n1"]["id"] + " " + "ab" * 32, original=["none"], after=["n1"])
c2("redaction-that-names-the-id-of-a-hail-and-another-hash", r, RDX,
   "A REDACTION names the id of a hail that stands and a hash that is not the hash of its file. A reference names a file by both: it names no "
   "file. Void, and the hail stands.", {"g0": ST, "n1": SG(A, ALEX), "x1": RINV}, fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1", after=["g0"], commit=1)
c2("redaction-that-lands-before-the-hail-it-names", r, RDX,
   "One commit brings a hail and a REDACTION of it that does not name it in after. The REDACTION lies under events/governance and lands first, "
   "by its path: the file it names has not landed before it. Void, and the hail stands.",
   {"g0": ST, "x1": RINV, "n1": SG(A, ALEX)}, fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1", commit=1)
c2("redaction-in-the-commit-of-the-hail-it-names", r, RDOES,
   "One commit brings a hail and a REDACTION that names it in after: the hail lands first and stands where it lands, and the REDACTION takes "
   "it from there on.", {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1", original=["none"])
c2("redaction-that-does-not-copy-the-after-lines", r, RDX,
   "The hail names the first hail in after. The REDACTION says that its after was none: void. What a tombstone will say of the order of "
   "landing is checked while the bytes are still there.", {"g0": ST, "n1": SG(A, ALEX), "x1": RINV}, fact="redaction-after")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); redaction(r, "x2", "n1", after=["n1", "x1"])
c2("second-redaction-of-one-hail", r, RDX, "A hail is redacted. A second REDACTION names it again: void. The first is the one that took it.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT), "x2": RINV}, fact="redaction-once", redactions=[("x1", "n1")])
r = base(); say(r, "n1", A); redaction(r, "x1", "n1")
c2("redaction-of-a-hail-that-was-void-where-it-landed", r, RDOES,
   "A member's hail carries no signature where signing is enforced: void where it landed. It may hold what must go: the REDACTION of it stands. "
   "The hail keeps the result it had.", {"g0": ST, "n1": SIGN, "x1": SG(M, ROOT)}, redactions=[("x1", "n1")])
r = base(); say(r, "n1", A, [ALEX])
r.hails["n1"]["data"] = r.hails["n1"]["data"].replace(b"sources: 0\n", b"sources: 1\n[src#1] hail:" + r.ref("g0").encode() + b"\n")
redaction(r, "x1", "n1")
c2("redaction-of-a-file-that-was-refused-in-its-own-reading", r, RDOES,
   "A file is refused in its own reading, for a source that no line cites; its id can be read, and its marker line says INFORMATION. A REDACTION "
   "names it by that id and the hash of its bytes: it stands. The file keeps the fault of its reading.",
   {"g0": ST, "n1": "h-source-uncited", "x1": SG(M, ROOT)}, redactions=[("x1", "n1")])
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX], after=["g0", "n1"]); redaction(r, "x1", "n1"); say(r, "n3", A, [ALEX], after=["g0", "n1", "x1"])
c2("what-named-a-hail-before-its-redaction-stands-and-what-names-it-after", r, RDOES,
   "A hail names another in after and stands. The other is redacted. The first is not made void for it. A hail that lands after the REDACTION "
   "and names the redacted hail in after stands too: a redacted hail keeps its id and its place in the order of landing.",
   {"g0": ST, "n1": (RED, "x1"), "n2": SG(A, ALEX), "x1": SG(M, ROOT), "n3": SG(A, ALEX)}, redactions=[("x1", "n1")])
REVB1 = put(NEWB, ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": []})
r = base(); say(r, "n1", BU, [BUILDER]); r.gov("g1", REVB1, sup="g0", after=["g0"], by=[ROOT]); redaction(r, "x1", "n1", after=["n1", "g1"])
c2("redaction-of-a-hail-that-had-fallen", r, RDOES,
   "The key that signed a hail is revoked with no cut: the hail has fallen. A REDACTION of it lands after that and stands. The hail keeps the "
   "cause it fell by: it had stopped counting before the REDACTION landed.",
   {"g0": ST, "n1": (KR, "g1"), "g1": ST, "x1": SG(M, ROOT)}, head="g1", redactions=[("x1", "n1")])
r = base(); say(r, "n1", BU, [BUILDER]); redaction(r, "x1", "n1"); r.gov("g1", REVB1, sup="g0", after=["g0"], by=[ROOT])
c2("revocation-after-a-redaction-names-the-redaction", r, RDOES,
   "A hail is redacted. Later the key that signed it is revoked with no cut. The hail stopped counting where the REDACTION landed, and that is "
   "what its result says.", {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT), "g1": ST}, head="g1", redactions=[("x1", "n1")])
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); say(r, "n1", PL, [PLANNER], matter="m1", after=["g0", "m1"]); redaction(r, "x1", "m1")
say(r, "n2", PL, [PLANNER], matter="m1", after=["g0", "m1", "x1"])
c2("redacted-opener-leaves-its-matter-not-there", r, RDOES,
   "The hail that opened a matter is redacted. A hail of that matter that landed before stands as it stood. From the REDACTION on the matter is "
   "not there: a later hail that names it is void, as after the fall of an opener, and the record has no matter.",
   {"g0": ST, "m1": (RED, "x1"), "n1": PS, "x1": SG(M, ROOT), "n2": "h-matter-unknown"}, redactions=[("x1", "m1")], matters=[])

r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); later(r, "n1", tomb_bytes(r, "n1", "x1"))
c2("tombstone-in-place-of-a-redacted-hail", r, TOMB,
   "A hail is redacted. A later commit puts its tombstone at its path: the id, the hash of the hail, its after line, and the REDACTION. Replay "
   "has read the hail as it landed. The path is not named among the paths that were changed: the REDACTION allows it.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); unfiled(r, "n1"); tomb(r, "t1", "n1", "x1"); r.commits = [r.commits[0], r.commits[2], r.commits[1]]
say(r, "n2", A, [ALEX], after=["g0", "n1"])
c2("tombstone-alone-on-the-chain", r, TOMB,
   "After an erasure the chain holds the tombstone where the hail first landed, and the REDACTION after it. The bytes of the hail are in no "
   "commit. The tombstone holds the id and is named by the hash it states: the REDACTION names it so, it counts, and it is void as a redacted "
   "hail. A later hail that names the redacted hail in after, by its id and its old hash, stands.",
   {"g0": ST, "t1": (RED, "x1"), "x1": SG(M, ROOT), "n2": SG(A, ALEX)}, redactions=[("x1", "t1")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); unfiled(r, "n1"); unfiled(r, "x1"); tomb(r, "t1", "n1", "x1")
r.hails["again"] = dict(r.hails["n1"], change=False, path=month(r.hails["n1"]["path"])); r.commits.append(["again"])
c2("tombstone-that-no-redaction-allows", r, TOMB,
   "A tombstone lies at the path of a hail and names a REDACTION that the record does not hold. It is refused, and it holds the id it states: "
   "the hail itself, filed after it at its other path, is void. Who files a tombstone without its REDACTION takes the id for nothing.",
   {"g0": ST, "t1": RINV, "again": DUPL})
r = base(); say(r, "n1", A, [ALEX]); say(r, "n9", A, [ALEX]); redaction(r, "x1", "n1"); redaction(r, "x9", "n9"); at = later(r, "n1", tomb_bytes(r, "n1", "x9"))
c2("tombstone-that-names-another-redaction-than-its-own", r, TOMB,
   "Two hails are redacted, each by a REDACTION of its own. A later commit puts at the path of the first a tombstone that names the REDACTION of "
   "the second. That REDACTION does not name this hail: the tombstone is not allowed, and the path is named as changed.",
   {"g0": ST, "n1": (RED, "x1"), "n9": (RED, "x9"), "x1": SG(M, ROOT), "x9": SG(M, ROOT)}, redactions=[("x1", "n1"), ("x9", "n9")], mutated=[("n1", at, "changed")])
r = base(); say(r, "n1", A, [ALEX]); r.commits.append([]); redaction(r, "x1", "n1"); at = later(r, "n1", tomb_bytes(r, "n1", "x1"), commit=2)
c2("tombstone-put-in-place-before-its-redaction-lands", r, TOMB,
   "A commit turns the file of a hail into a tombstone, and the REDACTION that the tombstone names lands one commit later. Where the file was "
   "changed no REDACTION stood: the path is named as changed. The REDACTION stands and takes the hail from where it lands.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")], mutated=[("n1", at, "changed")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); unfiled(r, "n1")
put_file(r, "t1", r.hails["n1"]["path"], tomb_bytes(r, "n1", "x1", extra=["note: taken out on request"])); r.commits = [r.commits[0], r.commits[2], r.commits[1]]
c2("tombstone-with-a-line-too-many", r, RDX,
   "A file of the form tombstone holds a line that the form does not have. It is no tombstone: refused, and it states no id that a reader "
   "takes. The REDACTION after it names a hail that the record does not hold: void.",
   {"g0": ST, "t1": RINV, "x1": RINV}, fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); unfiled(r, "n1"); tomb(r, "t1", "n1", "x1"); r.commits = [r.commits[0], r.commits[2], r.commits[1]]
r.hails["t1"]["path"] = r.hails["t1"]["path"].replace("events/hails/", "events/governance/")
c2("tombstone-under-the-folder-of-governing-hails", r, TOMB,
   "A tombstone lies under events/governance. No hail of that folder is ever redacted, so no tombstone counts there: it is refused as a "
   "tombstone that no redaction allows, and no fault of the layout is made of it. It holds the id it states and is named by the hash it "
   "states, so the REDACTION names it and stands; it is no tombstone that counts.",
   {"g0": ST, "t1": RINV, "x1": SG(M, ROOT)}, redactions=[("x1", "t1")])
PIC = "events/assets/%s.png %s" % ("5d" * 32, "5d" * 32)
r = base(); say(r, "x1", M, [(ROOT, G)], marker="REDACTION", to="record", keys=[("reason", "legal-erasure"), ("redacted-asset", PIC)],
                body=("The picture shows a person who asked for it to go.",), folder="governance")
r.hails["pic"] = {"id": "", "data": b"", "path": PIC.split(" ")[0], "marker": None, "frame": b"", "change": True}; r.commits.append([]); r.changes.append((2, "removes", "pic"))
c2("redaction-of-a-picture", r, RDX,
   "A REDACTION names a picture by its path and its hash: it stands. A later commit takes the file of the picture away: the path is not named "
   "among the paths that were changed.", {"g0": ST, "x1": SG(M, ROOT)}, redactions=[("x1", PIC)])
r = base(); r.hails["pic"] = {"id": "", "data": b"", "path": PIC.split(" ")[0], "marker": None, "frame": b"", "change": True}; r.commits.append([]); r.changes.append((1, "removes", "pic"))
say(r, "x1", M, [(ROOT, G)], marker="REDACTION", to="record", keys=[("reason", "legal-erasure"), ("redacted-asset", PIC)],
    body=("The picture shows a person who asked for it to go.",), folder="governance")
c2("picture-taken-away-before-its-redaction-lands", r, TOMB,
   "A commit takes the file of a picture away, and the REDACTION that names the picture lands one commit later. Where the file went no "
   "REDACTION stood: the path is named as taken away.", {"g0": ST, "x1": SG(M, ROOT)}, redactions=[("x1", PIC)], mutated=[("pic", "c2", "taken away")])
# ---------------------------------------------------------------------------------------------
# Profiles: who may send one for whom, and one chain for each subject
# ---------------------------------------------------------------------------------------------
RPF, PDOES, HPF = "rule.profile", "define.profile-does", "h-profile"


def profile(r, name, frm, by, subject=None, body=None, **kw):
    """A PROFILE: of its sender where no subject is named, with a display name where no body is given."""
    kw.setdefault("after", ["g0"])
    return r.hail(name, "PROFILE", frm, list(body or ['display-name = "%s"' % name]), keys=[("profile-for", subject or frm)], folder="profiles", to="record",
                  by=[(k, HAIL) for k in by], **kw)


r = base(); profile(r, "p1", A, [ALEX]); profile(r, "p2", A, [ALEX], sup="p1", after=["p1"])
c2("profile-of-a-person-and-the-one-that-follows-it", r, PDOES,
   "A member sends a profile of themselves, and then another that names the first in supersedes. Both stand, and the second is the profile of "
   "that person.", {"g0": ST, "p1": SG(A, ALEX), "p2": SG(A, ALEX)}, profiles={"person.alex": "p2"})
r = base(); profile(r, "p1", A, [ALEX], subject="person.morgan")
c2("profile-of-another-person", r, RPF, "A member sends a profile for the owner: void. Nobody writes another's profile.",
   {"g0": ST, "p1": HPF}, fact="profile-by", profiles={})
r = base(); profile(r, "p1", M, [ROOT], subject="rust"); profile(r, "p2", A, [ALEX], subject="rust", sup="p1", after=["p1"])
c2("profile-of-a-team-by-an-owner-and-by-a-member", r, RPF,
   "An owner sends the profile of a team: it stands. A member of that team sends one that follows it: void. The profile of a team is an owner's to send.",
   {"g0": ST, "p1": SG(M, ROOT), "p2": HPF}, fact="profile-by", profiles={"rust": "p1"})
r = base(); profile(r, "p1", M, [ROOT], subject="docs")
c2("profile-of-a-team-that-the-record-does-not-have", r, RPF, "An owner sends a profile for a team that the governing state does not list: void.",
   {"g0": ST, "p1": HPF}, fact="profile-by", profiles={})
r = Rec(); r.gov("g0", C(), frm=AN); profile(r, "p1", AN, [], subject="channel")
c2("profile-of-a-team-in-a-channel", r, RPF, "A channel has no team. Its host sends a profile for one: void.",
   {"g0": ST, "p1": HPF}, fact="profile-by", profiles={})
BOTS = lambda *names: ['display-name = "Alex"'] + [line for b in names for line in ('[bots."%s"]' % b, 'display-name = "Helper"')]
r = Rec(); r.gov("g0", OPT(), by=BOTH); profile(r, "p1", A, [ALEX], body=BOTS("alex.helper")); profile(r, "p2", A, [ALEX], body=BOTS("rust.builder"), sup="p1", after=["p1"])
c2("profile-that-speaks-of-a-bot", r, RPF,
   "A member's profile speaks of the bot that answers to that member: it stands. A second one speaks of a bot of a team: void. A person speaks "
   "of the bots that answer to that person, and of no other.", {"g0": ST, "p1": SG(A, ALEX), "p2": HPF}, fact="profile-by", profiles={"person.alex": "p1"})
r = base(); profile(r, "p1", A, [ALEX]); profile(r, "p2", A, [ALEX])
c2("second-profile-that-does-not-name-the-first", r, RPF,
   "A member has a profile and sends another that carries no supersedes: void. One chain for each subject: the first stays the profile.",
   {"g0": ST, "p1": SG(A, ALEX), "p2": HPF}, fact="profile-chain", profiles={"person.alex": "p1"})
r = base(); profile(r, "p1", A, [ALEX]); profile(r, "p2", A, [ALEX], sup="p1", after=["p1"]); profile(r, "p3", A, [ALEX], sup="p1", after=["p1", "p2"])
c2("profile-that-names-a-profile-that-is-the-profile-no-more", r, RPF,
   "A third profile names the first in supersedes, where the second is the profile of that person: void.",
   {"g0": ST, "p1": SG(A, ALEX), "p2": SG(A, ALEX), "p3": HPF}, fact="profile-chain", profiles={"person.alex": "p2"})
r = base(); profile(r, "p0", M, [ROOT]); profile(r, "p1", A, [ALEX], sup="p0", after=["p0"])
c2("first-profile-that-names-the-profile-of-another", r, RPF,
   "A member who has no profile sends one that names the owner's profile in supersedes: void. A subject without a profile names none.",
   {"g0": ST, "p0": SG(M, ROOT), "p1": HPF}, fact="profile-chain", profiles={"person.morgan": "p0"})
r = base(); profile(r, "p1", A, [ALEX]); profile(r, "p2", A, [ALEX], sup="p1", after=["p1"]); profile(r, "p3", A, [ALEX], sup="p1", after=["p1"], commit=2)
c2("two-profiles-of-one-turn-for-one-subject", r, RPF,
   "One commit brings two profiles of one person, each naming the profile before in supersedes and neither naming the other in after: a tie, "
   "and neither stands. The first stays the profile.",
   {"g0": ST, "p1": SG(A, ALEX), "p2": ("h-close-tie", "p3"), "p3": ("h-close-tie", "p2")}, fact="profile-no-tie", profiles={"person.alex": "p1"})
r = base(); profile(r, "p1", A, [ALEX]); profile(r, "p2", A, [ALEX], sup="p1", after=["p1"]); redaction(r, "x1", "p2")
c2("redacted-profile-gives-the-one-before-it-back", r, PDOES,
   "The second profile of a member is redacted. The first counts again and is the profile of that person: nothing else speaks for them.",
   {"g0": ST, "p1": SG(A, ALEX), "p2": (RED, "x1"), "x1": SG(M, ROOT)}, profiles={"person.alex": "p1"}, redactions=[("x1", "p2")])
r = base(); profile(r, "p1", A, [ALEX]); redaction(r, "x1", "p1"); profile(r, "p2", A, [ALEX], after=["g0", "x1"])
c2("profile-after-the-only-one-was-redacted", r, PDOES,
   "The one profile of a member is redacted: that person has none. The next profile carries no supersedes and stands.",
   {"g0": ST, "p1": (RED, "x1"), "x1": SG(M, ROOT), "p2": SG(A, ALEX)}, profiles={"person.alex": "p2"}, redactions=[("x1", "p1")])
r = base(); profile(r, "p1", A, [ALEX]); profile(r, "p0", M, [ROOT]); r.gov("g1", NOALEXL, sup="g0", after=["g0"], by=[ROOT])
c2("person-who-left-the-record-has-no-profile", r, PDOES,
   "A member has a profile and then leaves the record. What replay gives names the profiles of those who are of the record at the head: the "
   "owner's, and not the one of the person who left.", {"g0": ST, "p1": SG(A, ALEX), "p0": SG(M, ROOT), "g1": ST}, head="g1", profiles={"person.morgan": "p0"})
# ---------------------------------------------------------------------------------------------
# A picture is no hail
# ---------------------------------------------------------------------------------------------
PNR = "define.picture-not-read"
PNG1 = bytes.fromhex("89504e470d0a1a0a") + b"a picture of nobody at all"


def picture(r, name, data, path=None, commit=None):
    """A file under events/assets that a commit of the record brings: no hail, and the case names no result for it."""
    r.hails[name] = {"id": "", "data": data, "path": path or "events/assets/%s.png" % hashlib.sha256(data).hexdigest(), "marker": None, "frame": b"", "change": True}
    if commit is None:
        r.commits.append([name])
    else:
        r.commits[commit].append(name)


def with_picture(data):
    return ['display-name = "Alex"', 'picture = { path = "events/assets/%s.png", sha256 = "%s" }' % ((hashlib.sha256(data).hexdigest(),) * 2)]


r = base(); profile(r, "p1", A, [ALEX], body=with_picture(PNG1)); picture(r, "pic", PNG1, commit=same(r)); say(r, "n1", A, [ALEX])
c2("picture-is-no-hail", r, PNR,
   "A commit brings a profile that names a picture, and the picture. Replay gives a result for the profile and none for the picture; the hail "
   "after them stands.", {"g0": ST, "p1": SG(A, ALEX), "n1": SG(A, ALEX)}, profiles={"person.alex": "p1"})
r = base(); say(r, "n1", A, [ALEX]); picture(r, "x", r.hails["n1"]["data"], path="events/assets/copy.txt"); say(r, "n2", A, [ALEX])
c2("hail-under-assets-is-not-read", r, PNR,
   "The bytes of a hail that stands are filed a second time, under events/assets. Replay does not read that file: it holds no id, so the "
   "first file is not held to have a second, and no result is given for it.", {"g0": ST, "n1": SG(A, ALEX), "n2": SG(A, ALEX)})
r = base(); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); picture(r, "pic", PNG1); say(r, "n1", A, [ALEX], after=["g1"])
c2("picture-after-a-stop-has-no-result", r, PNR,
   "A governing hail of rules-version 2 stops the reading. A picture lands after it, and a hail. The hail is not judged, with the cause of the "
   "stop; for the picture no result is given, as before the stop.", {"g0": ST, "g1": STOPPED, "n1": STOPPED})

# ---------------------------------------------------------------------------------------------
# The Owner's golden case (part B1 of 10 Dec 2026, 4): a record of rules-version 1 is upgraded
# ---------------------------------------------------------------------------------------------
PQ = ["-----BEGIN ML DSA 65 SIGNATURE-----", "dGhpcyBzdGFuZHMgZm9yIGEgc2lnbmF0dXJlIG9mIGFub3RoZXIga2luZCwgYXMgYSBsYXRl", "ciBlZGl0aW9uIG1heSBjYXJyeSBpdA==",
      "-----END ML DSA 65 SIGNATURE-----"]                                         # a block of a label that rules-version 1 does not take; the envelope takes any label


def sealed_upgrade():
    """A record of rules-version 1 that a GOVERNANCE hail of rules-version 2 upgrades, and what follows it. The hails of the later
    version are made as this tool can make them: what they hold is a stand-in, and no reader of rules-version 1 looks at it."""
    r = base(); say(r, "n0", A, [ALEX])
    doc = put(put(V2, ("encryption",), {"mode": "pq-hybrid", "recipients": "to-copy-sender-owners-auditor"}), ("escrow",), {"threshold": 2})
    shares = ['[escrow.shares.s%04d]' % i + "\n" + 'holder = "person.morgan"' + "\n" + 'share = "%s"' % hashlib.sha256(b"share %d" % i).hexdigest() for i in range(2600)]
    r.hail("g1", "GOVERNANCE", M, mb.emit(doc) + [line for s in shares for line in s.split("\n")], sup="g0", after=["g0"], keys=[("encryption-policy", "pq-hybrid")],
           by=[ROOT], extra=PQ)
    assert len(r.hails["g1"]["data"]) > 262144, len(r.hails["g1"]["data"])
    r.own("s1", "alex", {"keys": {"vault": {"public": ALEX2.pub, "kind": "encryption", "namespaces": [HAIL], "label": "vault", "added": "2026-12-09"}}}, after=["g1"], by=[ALEX])
    sealed_id = "20261209T1200Z-person.alex-sea1ed"
    put_file(r, "x1", "events/hails/2026/12/09/%s.txt" % sealed_id, ("hail/2-draft sealed\nid: %s\nrecipients: 3\nend hail/2-draft sealed\n" % sealed_id).encode("utf-8"))
    put_file(r, "x2", "events/sealed/2026/12/20261209T1201Z-person.alex-b1b1b1.bin", b"hail/3 sealed\n" + bytes(range(256)) * 3)
    say(r, "n1", A, [ALEX], after=["g1"], extra=PQ)
    return r


STOPPED2 = ("not-judged", "h-rules-version-unknown")
r = sealed_upgrade()
c2("sealed-upgrade-halts-cleanly", r, "define.later-version",
   "A record of rules-version 1 holds a hail that stands. Then a GOVERNANCE hail of rules-version 2 lands: longer than 262,144 bytes, with "
   "tables for encryption and escrow, a header key that this edition does not know, and a signature block of another kind beside the root key's. "
   "After it land an own hail with a key of the kind encryption, a file of the named form sealed under events/hails, a file of a later edition "
   "under events/sealed whose bytes are no text, and a hail with a signature block of another kind. A reader of rules-version 1 reads the "
   "record: the head is the hail before the upgrade, what stood before it stands, and every file from the upgrade on is not judged, with the "
   "cause of the stop. Nothing is void. The checkpoints of this record are asked in tree/, in the case of the same name.",
   {"g0": ST, "n0": SG(A, ALEX), "g1": STOPPED2, "s1": STOPPED2, "x1": STOPPED2, "x2": STOPPED2, "n1": STOPPED2})
# ---------------------------------------------------------------------------------------------
# The head that a reader read last, and a branch that was rewritten
# ---------------------------------------------------------------------------------------------
PH, REWR = "define.pin-head", "h-history-rewrite"
RID = lambda r: hashlib.sha256(r.hails["g0"]["data"]).hexdigest()
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX]); r.pin = (RID(r), None, "c2")
c2("pin-with-the-head-read-last", r, PH,
   "The pin holds the commit at which its reader last read the record, and the branch still holds that commit: the record is read.",
   {"g0": ST, "n1": SG(A, ALEX), "n2": SG(A, ALEX)})
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX]); r.pin = (RID(r), None, "m7")
case("pin-whose-head-is-gone", r, PH,
     "A commit with two parents had landed, and an owner set the branch back and added the hails again, byte for byte, in commits of one parent. "
     "The pin of a reader still holds a commit of the branch as it was: nothing of the record is judged, until a person pins it again.", halt=REWR)
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX]); r.pin = (RID(r), [ROOT, SPARE], "c3")
c2("pin-made-again-after-a-rewrite", r, PH,
   "The same branch, and the pin was made again: it holds a commit of the branch as it is. The hails stand as they stood: no id, no hash and "
   "no signature changed with the rewrite.", {"g0": ST, "n1": SG(A, ALEX), "n2": SG(A, ALEX)})
r = base(); say(r, "n1", A, [ALEX]); r.pin = ("7" * 64, None, "m7")
case("pin-of-another-record-whose-head-is-gone", r, "define.pin",
     "The pin holds the id of another record, and a commit that this branch does not hold. It is the id that is said: this is not the pinned record.",
     halt="h-record-pin")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); unfiled(r, "n1")
tomb(r, "t1", "n1", "x1"); r.commits = [r.commits[0], r.commits[2], r.commits[1]]; r.pin = (RID(r), None, "c3")
c2("erased-hail-in-a-rewritten-history", r, PH,
   "After a REDACTION the file of the hail was removed from the history: the tombstone lies at its path from its first commit on, before the "
   "REDACTION that it names. The pin was made again. The record is read: the tombstone counts, and the REDACTION stands.",
   {"g0": ST, "t1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "t1")])
# ---------------------------------------------------------------------------------------------
# Three more: a change outside events, the profile of a team that speaks of bots, an ask that is redacted
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n1", A, [ALEX]); r.hails["cp"] = {"id": "", "data": b"x = 1\n", "path": "hail.toml", "marker": None, "frame": b"", "change": True}
r.commits.append([]); r.changes.append((len(r.commits) - 1, "changes", "cp"))
c2("change-outside-events-is-not-named", r, NCH,
   "A later commit changes hail.toml, which is no file under events. Replay reads no such file and names no such path: the record is read as it was.",
   {"g0": ST, "n1": SG(A, ALEX)})
r = base(); profile(r, "p1", M, [ROOT], subject="rust", body=['display-name = "Rust"', '[bots."rust.planner"]', 'display-name = "Planner"'])
profile(r, "p2", M, [ROOT], subject="rust", body=['display-name = "Rust"', '[bots."org.coordinator"]', 'display-name = "Coordinator"'], sup="p1", after=["p1"])
c2("profile-of-a-team-that-speaks-of-bots", r, RPF,
   "An owner sends the profile of a team, and it speaks of a bot that answers to that team: it stands. A second one speaks of a bot of "
   "another team: void.", {"g0": ST, "p1": SG(M, ROOT), "p2": HPF}, fact="profile-by", profiles={"rust": "p1"})
r = base(); ask(r, "q1", PL, by=[PLANNER]); redaction(r, "x1", "q1")
c2("ask-that-is-redacted-is-asked-no-more", r, RDOES,
   "A bot asks the owner for a decision, and the ask is redacted. From where the REDACTION lands the ask is as a hail that has fallen: the "
   "record holds no ask, and nothing is owed for it.", {"g0": ST, "q1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "q1")], asks=[], owed=[])
# ---------------------------------------------------------------------------------------------
# After the first run of the planted faults of the record: a case for each clause that none held apart from the clause beside it
# ---------------------------------------------------------------------------------------------
LO, RONCE = "define.lands-once", "define.redaction-once"
PIC2 = "events/assets/%s.png" % ("6e" * 32)
sha_of = lambda r, name: hashlib.sha256(r.hails[name]["data"]).hexdigest()


def picture_redaction(r, name, value=PIC, **kw):
    """A REDACTION of a picture, by the root holder: the key redacted-asset holds what is given."""
    return say(r, name, M, [(ROOT, G)], marker="REDACTION", to="record", keys=[("reason", "legal-erasure"), ("redacted-asset", value)],
               body=("The picture shows a person who asked for it to go.",), folder="governance", **kw)


def picture_change(r, name, path, data=None):
    """A commit of its own takes the file of a picture away, or puts other bytes at its path where bytes are given."""
    r.hails[name] = {"id": "", "data": b"" if data is None else data, "path": path, "marker": None, "frame": b"", "change": True}
    r.commits.append([]); r.changes.append((len(r.commits) - 1, "removes" if data is None else "changes", name))
    return "c%d" % len(r.commits)


def erased(r, of, data):
    """The bytes of a hail are in no commit, and a file with the bytes given lies at its path where it first landed, before the REDACTION."""
    unfiled(r, of); put_file(r, "t1", r.hails[of]["path"], data); r.commits = [r.commits[0], r.commits[2], r.commits[1]]


r = base(); say(r, "n1", A, [ALEX]); moved(r, "n1", "/2026/12/09/", "/2026/12/08/")
r.hails["again"] = dict(r.hails["n1"], path=r.hails["n1"]["path"].replace("/2026/12/08/", "/2026/12/09/")); r.commits[-1].append("again")
c2("of-two-files-of-one-commit-the-first-path-holds-the-id-wrong-as-it-is", r, LO,
   "One commit brings the same bytes twice: under the folder of the day before the date of the id, and at the right path. The wrong path "
   "comes first in the order of the bytes, so that file holds the id, and it is void for where it lies. The file at the right path is a "
   "second file of the id: void. Who holds an id is read off the commits and the paths, before any reading.",
   {"g0": ST, "n1": PATH, "again": DUPL})
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX]); two_parents(r); say(r, "n3", A, [ALEX]); two_parents(r)
c2("two-commits-with-two-parents", r, MIR,
   "Two commits of the chain have two parents, and each brings a hail. The reading stops before the first of them, and what replay gives "
   "names that one.", {"g0": ST, "n1": SG(A, ALEX), "n2": MERGED, "n3": MERGED}, merge="c3")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1")
at = later(r, "n1", tomb_bytes(r, "n1", "x1").replace(sha_of(r, "n1").encode(), b"ab" * 32))
c2("tombstone-in-place-that-states-another-hash", r, TOMB,
   "A hail is redacted. A later commit puts at its path a tombstone that states its id and another hash than the hash of its bytes. That is "
   "no tombstone of this hail: the path is named as changed.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")], mutated=[("n1", at, "changed")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); later(r, "n1", tomb_bytes(r, "n1", "x1"), commit=2)
c2("tombstone-put-in-place-by-the-commit-of-its-redaction", r, TOMB,
   "One commit brings the REDACTION of a hail and turns the file of that hail into its tombstone. The REDACTION stands by that commit: the "
   "path is not named among the paths that were changed. Replay has read the hail as it landed.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")])
r = base(); picture_redaction(r, "x1"); at = picture_change(r, "pic2", PIC2)
c2("another-picture-taken-away-than-the-redaction-names", r, NCH,
   "A REDACTION names one picture and stands. A later commit takes another picture away: that path is named as taken away. A REDACTION "
   "lets the one file go that it names.", {"g0": ST, "x1": SG(M, ROOT)}, redactions=[("x1", PIC)], mutated=[("pic2", at, "taken away")])
r = base(); picture_redaction(r, "x1"); at = picture_change(r, "pic", PIC.split(" ")[0], PNG1)
c2("picture-changed-after-its-redaction", r, NCH,
   "A REDACTION names a picture and stands. A later commit puts other bytes at the path of that picture: the path is named as changed. A "
   "REDACTION lets a picture go; it does not let it become another.",
   {"g0": ST, "x1": SG(M, ROOT)}, redactions=[("x1", PIC)], mutated=[("pic", at, "changed")])
r = base(); picture_redaction(r, "x1", "events/assets/%s.png %s" % ("5d" * 32, "6e" * 32))
c2("redaction-of-a-picture-with-another-hash-than-its-path-holds", r, RDX,
   "A REDACTION names the path of a picture and beside it another hash than the one in that path: void.",
   {"g0": ST, "x1": RINV}, fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); picture_redaction(r, "x1", "%s %s" % (r.hails["n1"]["path"], sha_of(r, "n1")), after=["n1"]); at = later(r, "n1")
c2("redaction-that-names-the-path-of-a-hail-as-a-picture", r, RDX,
   "A REDACTION names, with the key of a picture, the path of a hail and the hash of its bytes: void, that is no path of a picture. A later "
   "commit takes the file of the hail away: the path is named as taken away, and the hail stands as it stood.",
   {"g0": ST, "n1": SG(A, ALEX), "x1": RINV}, fact="redaction-names", mutated=[("n1", at, "taken away")])
r = base(); then(r, named(O(), "Two"))
r.hails["g1"]["data"] = r.hails["g1"]["data"].replace(b"sources: 0\n", b"sources: 1\n[src#1] hail:" + r.ref("g0").encode() + b"\n"); redaction(r, "x1", "g1")
c2("redaction-of-a-refused-file-whose-marker-line-says-governance", r, RDX,
   "A file under events/governance is refused in its own reading, for a source that no line cites; its marker line says GOVERNANCE. A "
   "REDACTION names it by its id and the hash of its bytes: void. The marker of a refused file is read from its marker line, and no REDACTION "
   "reaches a governing hail, refused or not.", {"g0": ST, "g1": "h-source-uncited", "x1": RINV}, fact="redaction-names")
r = Rec(); r.gov("g0", OWN2, by=BOTH); say(r, "n1", PL, [PLANNER]); redaction(r, "x1", "n1", by=[(ALEX, G)], frm=A); redaction(r, "x2", "n1", after=["n1", "x1"])
c2("redaction-after-a-void-redaction-of-the-same-hail", r, RONCE,
   "A REDACTION that no root key signs is void and takes nothing. A second REDACTION of the same hail, by the root holder, stands and takes "
   "it: only a REDACTION that stands has taken a hail.", {"g0": ST, "n1": (RED, "x2"), "x1": ROOTP, "x2": SG(M, ROOT)}, redactions=[("x2", "n1")])
r = base(); profile(r, "p1", A, [ALEX]); redaction(r, "x1", "p1"); unfiled(r, "p1"); tomb(r, "t1", "p1", "x1"); r.commits = [r.commits[0], r.commits[2], r.commits[1]]
c2("tombstone-of-a-profile", r, TOMB,
   "After an erasure the chain holds the tombstone of a PROFILE at the path of that hail, under events/profiles, and the REDACTION after it. "
   "The tombstone counts there: void as a redacted hail. The person has no profile.",
   {"g0": ST, "t1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "t1")], profiles={})
r = base(); usage(r, "u1", SELF1, BLD, B1, ONE); redaction(r, "x1", "u1"); unfiled(r, "u1"); tomb(r, "t1", "u1", "x1"); r.commits = [r.commits[0], r.commits[2], r.commits[1]]
c2("tombstone-of-a-checkpoint-of-usage", r, TOMB,
   "After an erasure the chain holds the tombstone of a USAGE hail at the path of that hail, under events/usage, and the REDACTION after it. "
   "The tombstone counts there: void as a redacted hail.", {"g0": ST, "t1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "t1")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1")
erased(r, "n1", tomb_bytes(r, "n1", "x1").replace(("end " + H + " tombstone\n").encode(), ("end " + H + "\n").encode()))
c2("tombstone-whose-last-line-lacks-the-word", r, RDX,
   "A file begins as a tombstone begins, and its last line is the closing line of a hail, without the word tombstone. It is no tombstone: "
   "refused, and it states no id that a reader takes. The REDACTION after it names a hail that the record does not hold: void.",
   {"g0": ST, "t1": RINV, "x1": RINV}, fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1")
erased(r, "n1", tomb_bytes(r, "n1", "x1").replace(("after: " + afters(r, "n1")[0] + "\n").encode(), ("after: " + afters(r, "n1")[0] + "\n").encode() * 2))
c2("tombstone-that-names-one-hail-twice-in-after", r, RDX,
   "A file of the form tombstone holds one after line twice. It is no tombstone: refused, and it states no id that a reader takes. The "
   "REDACTION after it names a hail that the record does not hold: void.", {"g0": ST, "t1": RINV, "x1": RINV}, fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); erased(r, "n1", tomb_bytes(r, "n1", r.hails["x1"]["id"]))
c2("tombstone-that-names-its-redaction-by-an-id-alone", r, RDX,
   "A file of the form tombstone names in redacted-by an id and no hash. A reference is an id and a hash: it is no tombstone, it is refused, "
   "and it states no id that a reader takes. The REDACTION after it names a hail that the record does not hold: void.",
   {"g0": ST, "t1": RINV, "x1": RINV}, fact="redaction-names")
r = base(); say(r, "n1", A, [ALEX]); say(r, "n9", A, [ALEX]); redaction(r, "x1", "n1"); redaction(r, "x9", "n9"); unfiled(r, "n1"); tomb(r, "t1", "n1", "x9")
r.commits = [r.commits[0], r.commits[4], r.commits[1], r.commits[2], r.commits[3]]
c2("tombstone-on-the-chain-that-names-another-redaction-than-its-own", r, TOMB,
   "After an erasure the chain holds the tombstone of a hail where that hail first landed. Two REDACTIONs stand: one names this hail, the "
   "other names another hail, and the tombstone names the other in redacted-by. The REDACTION that takes its hail is not the one it names, "
   "and the one it names takes another: it does not count. Refused, with the code of a tombstone that no redaction allows.",
   {"g0": ST, "t1": RINV, "n9": (RED, "x9"), "x1": SG(M, ROOT), "x9": SG(M, ROOT)}, redactions=[("x1", "t1"), ("x9", "n9")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); tomb(r, "t1", "n1", "x1"); r.hails["t1"]["path"] = month(r.hails["n1"]["path"])
c2("tombstone-that-is-the-second-file-of-its-id", r, LO,
   "A hail is redacted, and its file stays. A later commit brings the tombstone of that hail at the other path of the hail. The hail holds "
   "the id: the tombstone is a second file of that id and void as one, whatever it holds. Its own reading is not asked.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT), "t1": DUPL}, redactions=[("x1", "n1")])
# ---------------------------------------------------------------------------------------------
# Round 2: what the first review of this area found in replay (F2, F3)
# ---------------------------------------------------------------------------------------------
r = Rec(); r.gov("g0", O(), by=BOTH); two_parents(r)
case("first-commit-with-two-parents", r, MIR,
     "The first commit of the record has two parents and brings the first hail, rightly signed. There is no state before that commit: nothing of "
     "the record is judged.", halt="h-record-merge", fact="merge-in-a-record")
r = Rec(); r.gov("g0", O(), by=BOTH); two_parents(r); say(r, "n1", A, [ALEX])
case("first-commit-with-two-parents-and-a-commit-after-it", r, MIR,
     "The same first commit, and a second commit of one parent that brings a member's hail. Replay does not read on from a state that it "
     "never had: nothing of the record is judged.", halt="h-record-merge", fact="merge-in-a-record")


def tomb_stating(r, of, by, after):
    """A file of the form tombstone for a hail of the record, with the after lines that are given and not those of the hail."""
    h = r.hails[of]
    lines = [H + " tombstone", "id: " + h["id"], "original-sha256: " + hashlib.sha256(h["data"]).hexdigest()] + ["after: " + v for v in after]
    return ("\n".join(lines + ["redacted-by: " + r.ref(by), "end " + H + " tombstone"]) + "\n").encode("utf-8")


r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); at = later(r, "n1", tomb_stating(r, "n1", "x1", ["none"]))
c2("tombstone-in-place-that-states-other-after-lines", r, TOMB,
   "A hail that names the first hail in after is redacted. A later commit puts a file of the form tombstone at its path, with the id, the hash "
   "and the REDACTION right, and the word none in after. That is not the tombstone of this hail, which states the after lines as the hail has "
   "them: the path is named among the paths that were changed. Kept through an erasure, such a file would make its own REDACTION void.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")], mutated=[("n1", at, "changed")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); later(r, "n1", tomb_bytes(r, "n1", "x1")); at = later(r, "n1", tomb_stating(r, "n1", "x1", ["none"]))
c2("tombstone-in-place-that-is-changed-again", r, TOMB,
   "A hail is redacted, and a later commit turns its file into its tombstone: that path is not named. A commit after that changes the "
   "tombstone into a file of the same form with other after lines. The tombstone of a hail is one sequence of bytes: the second change is "
   "named among the paths that were changed.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")], mutated=[("n1", at, "changed")])
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1")
many = [r.ref("g0")] + ["20261209T11%02dZ-person.alex-%s %064x" % (i, "abcdefgh"[i % 8] * 6, i + 1) for i in range(64)]
data = tomb_stating(r, "n1", "x1", many)
put_file(r, "t1", month(r.hails["n1"]["path"]), data)
c2("file-of-the-form-tombstone-with-more-after-lines-than-a-hail-may-have", r, TOMB,
   "A hail is redacted, and its file stays. A later commit brings, at the other path of that hail, a file that is a tombstone in every line "
   "but one: it holds sixty-five lines of after, one more than a hail may have. It is no tombstone: it is refused with the code of the "
   "tombstone and holds no id, so it is no second file of the hail's id.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(M, ROOT), "t1": RINV}, redactions=[("x1", "n1")])
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX]); r.pin = (RID(r), [ROOT, ALEX], "m7")
case("pin-whose-head-is-gone-and-whose-root-keys-are-others", r, PH,
     "The pin holds the id of the record, a commit that the branch holds no more, and other root keys than the record's first. Both the head "
     "and the keys would halt the reading. The head is asked first: nothing of the record is judged, for the rewrite.", halt=REWR)
# ---- owed before the lock: a REDACTION in a channel, two tombstones in a personal record, a STOP by a grant beside the hail that ends it ----
CKEY = put(put(C(), ("record", "root-keys"), [ROOT.pub]), ("record", "root-holder"), "person.ana")
r = Rec(); r.gov("g0", C(), frm=AN); say(r, "n1", PL, to="person.bob"); redaction(r, "x1", "n1", by=(), frm=AN)
c2("redaction-in-a-channel-that-names-no-root-keys", r, RDX,
   "A channel names no root keys. Its host files a REDACTION of a hail of a member's bot. The rule cover lets it stand as every hail of the "
   "channel stands, unsigned. It redacts nothing: a REDACTION is signed with a root key, and the channel names none. Void, and the hail it names stands.",
   {"g0": ST, "n1": UN, "x1": ROOTP}, fact="redaction-root")
r = Rec(); r.gov("g0", CKEY, frm=AN, by=[ROOT]); say(r, "n1", PL, to="person.bob"); redaction(r, "x1", "n1", frm=AN)
c2("redaction-in-a-channel-by-the-root-key-of-its-host", r, RDOES,
   "A channel names one root key, and its host holds it. The host files a REDACTION of a hail of a member's bot, signed with the root key in "
   "the namespace of governing. The REDACTION stands, and the hail is redacted from there on: void, by that REDACTION.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(AN, ROOT)}, redactions=[("x1", "n1")])
r = Rec(); r.gov("g0", CKEY, frm=AN, by=[ROOT]); say(r, "n1", PL, to="person.bob"); redaction(r, "x1", "n1", frm=AN); later(r, "n1", tomb_bytes(r, "n1", "x1"))
c2("tombstone-in-a-channel", r, TOMB,
   "A channel whose host holds the root key. A hail of a member's bot is redacted, and a later commit puts its tombstone at its path. Replay "
   "has read the hail as it landed, and the path is not named among the paths that were changed: the REDACTION allows it.",
   {"g0": ST, "n1": (RED, "x1"), "x1": SG(AN, ROOT)}, redactions=[("x1", "n1")])
def two_gone():
    r = Rec(); r.gov("g0", PON(), by=BOTH); say(r, "n1", MH, [HELPER], to="person.morgan"); say(r, "n2", MH, [HELPER], to="person.morgan")
    redaction(r, "x1", "n1"); redaction(r, "x2", "n2")
    return r
r = two_gone(); later(r, "n1", tomb_bytes(r, "n1", "x1")); later(r, "n2", tomb_bytes(r, "n2", "x2"), commit=same(r))
c2("two-tombstones-in-a-personal-record", r, TOMB,
   "A personal record names root keys. Two hails of the owner's bot are redacted, each by a REDACTION of its own, and one later commit puts "
   "the tombstone of each at its path. Each tombstone names its own REDACTION: both count, and neither path is named as changed.",
   {"g0": ST, "n1": (RED, "x1"), "n2": (RED, "x2"), "x1": SG(M, ROOT), "x2": SG(M, ROOT)}, redactions=[("x1", "n1"), ("x2", "n2")])
r = two_gone(); at1 = later(r, "n1", tomb_bytes(r, "n1", "x2")); at2 = later(r, "n2", tomb_bytes(r, "n2", "x1"), commit=same(r))
c2("two-tombstones-in-a-personal-record-that-name-each-other-s-redaction", r, TOMB,
   "The same record. One later commit puts at the path of each hail a tombstone that names the REDACTION of the other. Neither REDACTION "
   "names the hail whose tombstone names it: neither tombstone is allowed, and both paths are named as changed. Both hails stay redacted, each "
   "by its own REDACTION.",
   {"g0": ST, "n1": (RED, "x1"), "n2": (RED, "x2"), "x1": SG(M, ROOT), "x2": SG(M, ROOT)}, redactions=[("x1", "n1"), ("x2", "n2")],
   mutated=[("n1", at1, "changed"), ("n2", at2, "changed")])
STOPS_UNTIL = lambda r: MO(alex=[GR("hail.stop", to=["rust.*"], until=r.ref("m1")), GR("matter.close", **{"in": ["rust"]})])
r = orgm(); opens(r, "m1", M, team="rust"); r.gov("g1", STOPS_UNTIL(r), sup="g0", after=["g0", "m1"])
of(r, "n1", A, "m1", status="closed", after=["g1"]); stop(r, "t1", A, "rust.helper", after=["n1"], commit=same(r))
cx("stop-by-a-grant-in-the-commit-of-the-hail-that-ends-it-landing-after-it", r, "rule.stop",
   "A member holds hail.stop until a matter is closed, and may close matters of that team. One commit brings the member's hail that closes "
   "the matter and the member's STOP, which names that hail in after and lands after it. Where the STOP lands the matter is closed: the grant "
   "is not in force, and the STOP is void. A hail of one commit is judged where it lands, as a hail of a later commit is.",
   {"g0": ST, "m1": UN, "g1": ST, "n1": UN, "t1": ENDED}, head="g1", stops=[], fact="stop-act-in-force")
r = orgm(); opens(r, "m1", M, team="rust"); r.gov("g1", STOPS_UNTIL(r), sup="g0", after=["g0", "m1"])
stop(r, "t1", A, "rust.helper", after=["g1"]); of(r, "n1", A, "m1", status="closed", after=["g1", "t1"], commit=same(r))
cx("stop-by-a-grant-in-the-commit-of-the-hail-that-ends-it-landing-before-it", r, "define.stop-act-in-force",
   "The same two hails in one commit, and the STOP lands first; the hail that closes the matter names it in after. Where the STOP lands the "
   "matter is open and the grant in force: the STOP stands, and stays in force after the matter is closed.",
   {"g0": ST, "m1": UN, "g1": ST, "t1": UN, "n1": UN}, head="g1", stops=["t1"])
