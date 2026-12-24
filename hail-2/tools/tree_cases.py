# The cases of the tree of a record: the checkpoints, and what a filing may bring. Run by make_tree_cases.py, which gives the
# tools of the record cases and tk, cp, files_of, body. Every expected answer is written by hand from the fifth part of rules-1.toml.
CK, FI, DCP, DTREE, DPIC, DFIL = "check.checkpoints", "check.filing", "define.checkpoints", "define.tree", "define.picture-file", "define.filing"
DRIFT, HF, HT, MUT, PM, DUP, ASSET, SCOPE = ("h-checkpoint-drift", "h-filing", "h-record-tree", "h-events-mutated", "h-path-mismatch", "h-id-duplicate-path",
                                              "h-profile-asset", "h-filer-scope")
V2CODE, FORM, MERGE, EDITION = "h-rules-version-unknown", "h-unknown-form", "h-record-merge", "h-unknown-form"
PNG = bytes.fromhex("89504e470d0a1a0a") + b"a picture of nobody at all"
JPG = bytes.fromhex("ffd8ffe0") + b"a picture of nobody at all"
G0 = {0: cp("g0")}


def pic(data, ext="png"):
    return "events/assets/%s.%s" % (hashlib.sha256(data).hexdigest(), ext)


def shows(data, ext="png", name="Alex"):
    """The body of a PROFILE that names a picture."""
    return ['display-name = "%s"' % name, 'picture = { path = "%s", sha256 = "%s" }' % (pic(data, ext), hashlib.sha256(data).hexdigest())]


def at(r):
    """How many commits the record has: the commits made after this are of the filing."""
    return len(r.commits)


def refused(fact, code, check=None):
    return dict(verdict="refused", fact=fact, code=code, check=check)


def unjudged(code):
    return dict(verdict="not-judged", code=code)


# ---------------------------------------------------------------------------------------------
# The checkpoints
# ---------------------------------------------------------------------------------------------
r = base()
tk("checkpoint-of-the-first-hail", r, CK, "A record of one hail. hail.toml holds the body of that hail, byte for byte, and the tree holds no profile: allowed.", cp("g0"))


def full():
    r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s0", "morgan", {"keys": {"laptop": kd(MORGAN1)}}, after=["g0"], by=[ROOT, MORGAN1])
    profile(r, "p1", A, [ALEX]); profile(r, "p2", M, [ROOT], subject="rust")
    return r


FULL = cp("g0", {"alex": "s1", "morgan": "s0"}, {"person.alex": "p1", "rust": "p2"})
r = full()
tk("checkpoints-of-own-hails-and-profiles", r, DCP,
   "Two people have an own hail that stands, a person and a team have a profile. hail.toml holds the body of the governing hail, then for "
   "each person in the order of the bytes of the names one line feed and the body of the own hail; under profiles lies the body of each profile: allowed.", FULL)
tk("checkpoint-own-hails-in-another-order", r, CK,
   "The same record. hail.toml holds the own hail of morgan before that of alex: refused, the order is that of the bytes of the names.", FULL,
   drift={4: {"hail.toml": body(r, "g0") + b"\n" + body(r, "s0") + b"\n" + body(r, "s1")}}, **refused("checkpoint-governance", DRIFT))
tk("checkpoint-profile-missing", r, CK, "The same record. The tree holds no file for the profile of the team: refused.",
   cp("g0", {"alex": "s1", "morgan": "s0"}, {"person.alex": "p1"}), **refused("checkpoint-profiles", DRIFT))
tk("checkpoint-profile-of-nobody", r, CK, "The same record. Under profiles lies one file more, for a person who has no profile: refused.", FULL,
   drift={4: {"profiles/people/zoe.toml": b'display-name = "Zoe"\n'}}, **refused("checkpoint-profiles", DRIFT))
tk("checkpoint-profile-that-is-a-link", r, CK, "The same record. At the path of the profile of the person stands a link: refused.", FULL,
   drift={4: {"profiles/people/alex.toml": ("link",)}}, **refused("checkpoint-profiles", DRIFT))
tk("checkpoint-profile-that-is-a-link-with-the-bytes", r, CK, "The same record. At the path of the profile of the person stands a link whose bytes are those of the "
   "checkpoint: refused.", FULL, drift={4: {"profiles/people/alex.toml": ("link", body(r, "p1"))}}, **refused("checkpoint-profiles", DRIFT))
tk("checkpoint-something-else-under-profiles", r, CK, "The same record. Under profiles lies a file that is no checkpoint of a profile: refused, the tree holds nothing else there.",
   FULL, drift={4: {"profiles/README.md": b"Profiles.\n"}}, **refused("checkpoint-profiles", DRIFT))
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
tk("checkpoint-without-the-own-hail", r, CK, "A person's own hail stands, and hail.toml holds the body of the governing hail alone: refused.", cp("g0"),
   **refused("checkpoint-governance", DRIFT))
r = base(); r.gov("g1", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT])
tk("checkpoint-follows-the-head", r, CK, "A second governing hail stands. hail.toml holds its body: allowed.", cp("g1"))
tk("checkpoint-of-the-hail-before-the-head", r, CK, "A second governing hail stands, and hail.toml still holds the body of the first: refused.", cp("g0"),
   **refused("checkpoint-governance", DRIFT))
r = base()
tk("checkpoint-missing", r, CK, "The tree holds no hail.toml: refused.", cp("g0"), drift={0: {"hail.toml": None}}, **refused("checkpoint-governance", DRIFT))
tk("checkpoint-that-is-a-link", r, CK, "At the path hail.toml stands a link: refused.", cp("g0"), drift={0: {"hail.toml": ("link",)}}, **refused("checkpoint-governance", DRIFT))
tk("checkpoint-that-is-a-link-with-the-bytes", r, CK, "At the path hail.toml stands a link, and what git keeps for the link are the very bytes of the checkpoint: refused, "
   "a checkpoint is a regular file.", cp("g0"), drift={0: {"hail.toml": ("link", body(r, "g0"))}}, **refused("checkpoint-governance", DRIFT))
tk("checkpoint-with-one-more-line-feed", r, CK, "hail.toml holds the body of the governing hail and one line feed more: refused, the bytes are the body's.", cp("g0"),
   drift={0: {"hail.toml": body(r, "g0") + b"\n"}}, **refused("checkpoint-governance", DRIFT))
r = base(); r.own("s1", "alex", {"intervals": {}}, after=["g0"], by=[ALEX]); profile(r, "p1", A, [ALEX]); r.gov("g1", NOALEXL, sup="g0", after=["g0"], by=[ROOT])
tk("checkpoints-leave-out-who-left", r, DCP,
   "A person with an own hail and a profile leaves the record. hail.toml holds the body of the governing hail alone, and no profile is left: allowed.", cp("g1"))
tk("checkpoint-keeps-the-own-hail-of-who-left", r, CK, "The same record, and hail.toml still holds the own hail of the person who left: refused.",
   cp("g1", {"alex": "s1"}), **refused("checkpoint-governance", DRIFT))
tk("checkpoint-keeps-the-profile-of-who-left", r, CK, "The same record, and the tree still holds the profile of the person who left: refused.",
   cp("g1", {}, {"person.alex": "p1"}), **refused("checkpoint-profiles", DRIFT))
r = base(); profile(r, "p1", A, [ALEX]); profile(r, "p2", A, [ALEX], sup="p1", after=["p1"])
tk("checkpoint-of-the-profile-in-force", r, CK, "A person's second profile follows the first. The tree holds the body of the second: allowed.", cp("g0", {}, {"person.alex": "p2"}))
tk("checkpoint-of-a-profile-that-was-followed", r, CK, "A person's second profile follows the first, and the tree still holds the body of the first: refused.",
   cp("g0", {}, {"person.alex": "p1"}), **refused("checkpoint-profiles", DRIFT))
redaction(r, "x1", "p2")
tk("checkpoint-after-a-redacted-profile", r, CK, "The second profile is redacted: the first is the profile again, and the tree holds its body: allowed.",
   cp("g0", {}, {"person.alex": "p1"}))
tk("checkpoint-of-a-redacted-profile", r, CK, "The second profile is redacted, and the tree still holds its body: refused.",
   cp("g0", {}, {"person.alex": "p2"}), **refused("checkpoint-profiles", DRIFT))
r = base(); r.gov("g1", named(O(), "Two"), frm=A, sup="g0", after=["g0"], by=[ALEX])
tk("checkpoint-beside-a-void-governing-hail", r, CK, "A member sends a governing hail: void. hail.toml holds the body of the hail that governs: allowed.", cp("g0"))
tk("checkpoint-of-a-void-governing-hail", r, CK, "A member sends a governing hail: void. hail.toml holds its body: refused.", cp("g1"),
   **refused("checkpoint-governance", DRIFT))
r = base(); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT])
tk("checkpoint-after-a-stop-is-not-judged", r, CK,
   "A governing hail of rules-version 2 lands, and hail.toml holds its body, as a tool of that version writes it. This reader does not know the "
   "state at the head: the check is not judged, with the cause of the stop, and gives no fault.", cp("g1"), **unjudged(V2CODE))
tk("checkpoint-after-a-stop-whatever-it-holds", r, CK,
   "The same record, and hail.toml holds the body of the hail before the stop. The check is not judged all the same: it says nothing of a tree whose state it does not know.",
   cp("g0"), **unjudged(V2CODE))
r = base(); say(r, "n1", A, [ALEX]); two_parents(r)
tk("checkpoint-after-a-commit-with-two-parents-is-not-judged", r, CK, "The last commit of the record has two parents: the reading stops before it, and the check is not judged.",
   cp("g0"), **unjudged(MERGE))
r = Rec(); r.hail("n1", "INFORMATION", A, ["The lane is open."], folder="hails", to="org.coordinator")
tk("checkpoint-of-a-record-that-halts-is-not-judged", r, CK, "The first hail of the record is no governing hail: nothing of the record is judged, and neither is the check.",
   {0: None}, drift={0: {"hail.toml": b"x = 1\n"}}, **unjudged("h-genesis"))
r = base(); profile(r, "p1", A, [ALEX], body=shows(PNG))
tk("picture-in-the-tree-is-no-hail", r, DPIC,
   "A profile names a picture, and the commit that brings the profile brings the picture under events/assets. Replay does not read the picture; "
   "the checkpoints are the body of the governing hail and the body of the profile: allowed.", cp("g0", {}, {"person.alex": "p1"}), extra={1: [("adds", pic(PNG), PNG)]})

# ---------------------------------------------------------------------------------------------
# A filing: what it may bring
# ---------------------------------------------------------------------------------------------
r = base(); h = at(r); say(r, "n1", A, [ALEX])
tk("member-files-their-own-hail", r, DFIL, "A member brings one commit with one hail of their own, signed with their key, at its path: allowed.", G0, head=h, by="person.alex")
tk("commit-with-two-parents", r, FI, "The commit of the filing has two parents: refused.", G0, head=h, by="person.alex", parents={1: 2}, **refused("filing-one-parent", HF))
tk("commit-with-no-parent", r, FI, "The commit of the filing has no parent: refused, it follows nothing.", G0, head=h, by="person.alex", parents={1: 0},
   **refused("filing-one-parent", HF))
tk("link-under-events", r, FI, "Beside the hail the commit adds a link under events/hails: refused.", G0, head=h, by="person.alex",
   extra={1: [("adds", "events/hails/2026/12/09/latest.txt", ("link",))]}, **refused("filing-regular", HT))
tk("submodule-under-events", r, FI, "Beside the hail the commit adds a submodule under events: refused.", G0, head=h, by="person.alex",
   extra={1: [("adds", "events/vendor", ("submodule",))]}, **refused("filing-regular", HT))
tk("checkpoint-changed-into-a-link", r, FI, "The commit changes hail.toml into a link: refused.", G0, head=h, by="person.alex",
   extra={1: [("changes", "hail.toml", ("link",))]}, **refused("filing-regular", HT))
tk("file-at-the-top-of-the-tree", r, DTREE, "Beside the hail the commit adds a README at the top of the tree: refused, a filing brings nothing there.", G0, head=h,
   by="person.alex", extra={1: [("adds", "README.md", b"A record.\n")]}, **refused("filing-places", HT))
tk("gitattributes-changed", r, FI, "The commit changes .gitattributes: refused.", G0, head=h, by="person.alex",
   extra={1: [("changes", ".gitattributes", b"* text=auto\n")]}, **refused("filing-places", HT))
tk("gitattributes-taken-away", r, FI, "The commit takes .gitattributes away: refused.", G0, head=h, by="person.alex",
   extra={1: [("removes", ".gitattributes", None)]}, **refused("filing-places", HT))
tk("file-under-profiles-that-is-no-checkpoint", r, FI, "The commit adds a file of notes under profiles: refused, it is at the path of no checkpoint.", G0, head=h,
   by="person.alex", extra={1: [("adds", "profiles/notes.txt", b"Notes.\n")]}, **refused("filing-places", HT))
tk("folder-beside-events", r, FI, "The commit adds a file under a folder docs: refused.", G0, head=h, by="person.alex",
   extra={1: [("adds", "docs/guide.md", b"A guide.\n")]}, **refused("filing-places", HT))

# ---- files that this reader cannot read ----
SEALED = b"hail/2-draft sealed\nid: 20261209T1200Z-person.alex-abcdef\nend hail/2-draft sealed\n"
r = base(); h = at(r); put_file(r, "x", "events/hails/2026/12/09/20261209T1200Z-person.alex-abcdef.txt", SEALED)
tk("sealed-file-in-a-filing-is-not-judged", r, FI,
   "The commit adds a file of the named form sealed under events/hails. This reader does not know the form: the check is not judged, with the "
   "code of that reading, and makes no fault of the layout of it.", G0, head=h, by="person.alex", **unjudged(FORM))
tk("sealed-file-in-a-commit-with-two-parents", r, FI, "The same commit, with two parents: refused. The facts that ask nothing of what a file holds come first.", G0,
   head=h, by="person.alex", parents={1: 2}, **refused("filing-one-parent", HF))
LATER = b"hail/3 sealed\n" + bytes([0, 159, 146, 150, 255]) * 9
r = base(); h = at(r); put_file(r, "x", "events/sealed/2026/12/blob.bin", LATER)
tk("file-in-a-folder-that-this-reader-does-not-know", r, FI,
   "The commit adds a file under events/sealed whose first line names a later edition and whose other bytes are no text. Nothing is asked of "
   "the folder or of the bytes; the file is not judged, and so is the check.", G0, head=h, by="person.alex", **unjudged(EDITION))
r = base(); h = at(r); put_file(r, "x", "events/sealed/2026/12/blob.bin", bytes([0, 159, 146, 150, 255]) * 9)
tk("bytes-that-are-no-text-under-events", r, FI,
   "The commit adds a file of bytes that are no text and whose first line names nothing. Its own reading gives a fault, as it does "
   "everywhere: refused.", G0, head=h, by="person.alex", **refused("filing-reads", HF))
r = base(); h = at(r); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT])
tk("governing-hail-of-a-later-version-in-a-filing", r, FI,
   "The commit brings a governing hail of rules-version 2 and the hail.toml of that version. A guard of this version cannot judge it: not judged.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan", **unjudged(V2CODE))
r = base(); say(r, "n0", A, [ALEX]); h = at(r); put_file(r, "x", "events/sealed/2026/12/blob.bin", LATER)
later(r, "n0", r.hails["n0"]["data"] + b"\n", commit=same(r))
tk("file-not-judged-beside-a-changed-file", r, FI,
   "The commit adds a file that is not judged and changes the bytes of a hail of the record. The check is not judged: what the commit may "
   "change is asked after the reading of what it adds.", G0, head=h, by="person.alex", **unjudged(EDITION))
r = base(); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); h = at(r); say(r, "n1", A, [ALEX], after=["g1"])
tk("filing-after-a-stop-is-not-judged", r, FI, "The record holds a governing hail of rules-version 2. A hail is brought after it: the check is not judged, with the cause of the stop.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="person.alex", **unjudged(V2CODE))
r = base(); say(r, "n0", A, [ALEX]); two_parents(r); h = at(r); say(r, "n1", A, [ALEX])
tk("filing-after-a-commit-with-two-parents-is-not-judged", r, FI, "The record holds a commit with two parents. A hail is brought after it: the check is not judged.",
   G0, head=h, by="person.alex", **unjudged(MERGE))

# ---- what a commit may change ----
r = base(); say(r, "n0", A, [ALEX]); h = at(r); redaction(r, "x1", "n0"); later(r, "n0", tomb_bytes(r, "n0", "x1"), commit=same(r))
tk("redaction-with-its-tombstone", r, FI,
   "The root holder brings a REDACTION of a hail of the record and, in the same commit, changes the file of that hail into its tombstone: allowed.", G0, head=h,
   by="person.morgan")
r = base(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r); later(r, "n0", tomb_bytes(r, "n0", "x1"))
tk("tombstone-after-its-redaction", r, FI, "The REDACTION stands in the record. A later commit changes the file of the hail into its tombstone, and brings nothing else: allowed.",
   G0, head=h, by="person.morgan")
r = base(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); unfiled(r, "x1"); h = at(r); later(r, "n0", tomb_bytes(r, "n0", "x1"))
tk("tombstone-without-its-redaction", r, FI, "A commit changes the file of a hail into a tombstone that names a REDACTION which the record does not hold: refused.",
   G0, head=h, by="person.morgan", **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); h = at(r); redaction(r, "x1", "n0", by=((ALEX, G),), frm=A); later(r, "n0", tomb_bytes(r, "n0", "x1"), commit=same(r))
tk("tombstone-with-a-redaction-that-is-void", r, FI,
   "A member brings a REDACTION, which no root key signs, and changes the file of the hail into its tombstone. The REDACTION does not stand: refused.", G0, head=h,
   by="person.alex", **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); say(r, "n9", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r); later(r, "n9", tomb_bytes(r, "n9", "x1"))
tk("tombstone-of-a-hail-that-the-redaction-does-not-take", r, FI,
   "The REDACTION takes one hail. A commit changes the file of another hail into a tombstone that names that REDACTION: refused.", G0, head=h, by="person.morgan",
   **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r)
later(r, "n0", tomb_bytes(r, "n0", "x1").replace(hashlib.sha256(r.hails["n0"]["data"]).hexdigest().encode(), b"7" * 64))
tk("tombstone-that-states-another-hash", r, FI, "The tombstone states a hash that is not the hash of the file it replaces: refused.", G0, head=h, by="person.morgan",
   **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); h = at(r); later(r, "n0", r.hails["n0"]["data"].replace(b"The lane is open.", b"The lane is shut."))
tk("hail-changed-after-it-landed", r, FI, "A commit changes a word in the file of a hail of the record: refused.", G0, head=h, by="person.alex", **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); h = at(r); later(r, "n0")
tk("hail-taken-away", r, FI, "A commit takes the file of a hail of the record away: refused.", G0, head=h, by="person.alex", **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); h = at(r); say(r, "n1", A, [ALEX])
tk("file-added-where-a-file-lies", r, FI, "Beside a new hail the commit adds, at the path of a hail of the record, the bytes of that hail again: refused.", G0, head=h,
   by="person.alex", extra={2: [("adds", r.hails["n0"]["path"], r.hails["n0"]["data"])]}, **refused("filing-adds", MUT))
PICRED = [("reason", "legal-erasure"), ("redacted-asset", "%s %s" % (pic(PNG), hashlib.sha256(PNG).hexdigest()))]
WITHPIC = cp("g0", {}, {"person.alex": "p1"})
r = base(); profile(r, "p1", A, [ALEX], body=shows(PNG)); h = at(r); r.commits.append([])
tk("picture-taken-away-without-a-redaction", r, FI, "A commit takes the file of a picture away, and no REDACTION names the picture: refused.", {1: WITHPIC}, head=h,
   by="person.alex", extra={1: [("adds", pic(PNG), PNG)], 2: [("removes", pic(PNG), None)]}, **refused("filing-adds", MUT))
tk("change-where-no-file-lay", r, FI, "A commit is said to change a path under events at which the tree holds no file: refused.", {1: WITHPIC}, head=h, by="person.alex",
   extra={1: [("adds", pic(PNG), PNG)], 2: [("changes", "events/hails/2026/12/09/20261209T1200Z-person.alex-abcdef.txt", b"hail/2-draft tombstone\n")]},
   **refused("filing-adds", MUT))
tk("picture-changed", r, FI, "A commit changes the bytes of a picture: refused.", {1: WITHPIC}, head=h, by="person.alex",
   extra={1: [("adds", pic(PNG), PNG)], 2: [("changes", pic(PNG), PNG + b"!")]}, **refused("filing-adds", MUT))
r = base(); profile(r, "p1", A, [ALEX], body=shows(PNG))
say(r, "x1", M, [(ROOT, G)], marker="REDACTION", to="record", keys=PICRED, body=("The picture shows a person who asked for it to go.",), folder="governance")
h = at(r); r.commits.append([])
tk("picture-taken-away-by-its-redaction", r, FI, "A REDACTION that stands names the picture. A commit takes the file of the picture away: allowed.", {1: WITHPIC}, head=h,
   by="person.morgan", extra={1: [("adds", pic(PNG), PNG)], 3: [("removes", pic(PNG), None)]})

# ---- what a commit adds: its own reading, its path, its id ----
r = base(); h = at(r); say(r, "n1", A, [ALEX])
r.hails["n1"]["data"] = r.hails["n1"]["data"].replace(b"sources: 0\n", b"sources: 1\n[src#1] hail:" + r.ref("g0").encode() + b"\n")
tk("hail-that-fails-its-own-reading", r, FI, "The hail of the commit names a source that no line cites: its own reading gives a fault, and it is not filed: refused.",
   G0, head=h, by="person.alex", **refused("filing-reads", HF))
r = base(); h = at(r); say(r, "n1", A, [ALEX, (PLANNER, HAIL, {"frame": b"another frame\n"})])
tk("signature-block-that-does-not-verify", r, FI,
   "The hail carries its sender's signature and a second block that verifies against nothing. Replay would let it stand by the one; a filing "
   "refuses the block that does not verify.", G0, head=h, by="person.alex", **refused("filing-reads", HF))
r = base(); say(r, "n0", A, [ALEX]); unfiled(r, "n0"); redaction(r, "x1", "n0", after=["g0"]); unfiled(r, "x1"); h = at(r); tomb(r, "t1", "n0", "x1")
tk("tombstone-added-as-a-new-file", r, FI, "A commit adds a tombstone at a path where no file lay: refused, a tombstone is never added.", G0, head=h, by="person.morgan",
   **refused("filing-reads", HF))
r = base(); h = at(r); say(r, "n1", A, [ALEX]); r.hails["n1"]["path"] = month(r.hails["n1"]["path"])
tk("hail-at-the-depth-of-months-in-a-record-of-days", r, FI,
   "The governing state gives the depth of days, and the hail is brought to its path with the depth of months. Replay would take it; a filing writes the one depth: refused.",
   G0, head=h, by="person.alex", **refused("filing-paths", PM))
r = base(); h = at(r); say(r, "n1", A, [ALEX]); moved(r, "n1", "/2026/12/09/", "/2026/12/10/")
tk("hail-under-the-folder-of-another-day", r, FI, "The hail is brought under the folder of another day than its id's: refused.", G0, head=h, by="person.alex",
   **refused("filing-paths", PM))
r = base(); h = at(r); profile(r, "p1", A, [ALEX]); moved(r, "p1", "events/profiles/", "events/hails/")
tk("profile-under-the-folder-of-hails", r, FI, "A PROFILE is brought under events/hails: refused.", {0: cp("g0"), 1: cp("g0", {}, {"person.alex": "p1"})}, head=h,
   by="person.alex", **refused("filing-paths", PM))
MONTHLY = put(O(), ("record", "date-depth"), "month")
r = base(); r.gov("g1", MONTHLY, sup="g0", after=["g0"], by=[ROOT]); h = at(r); say(r, "n1", A, [ALEX], after=["g1"]); r.hails["n1"]["path"] = month(r.hails["n1"]["path"])
tk("hail-at-the-depth-that-the-governing-state-gives", r, FI, "The governing state gives the depth of months, and the hail is brought to that path: allowed.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="person.alex")
r = base(); r.gov("g1", MONTHLY, sup="g0", after=["g0"], by=[ROOT]); h = at(r); say(r, "n1", A, [ALEX], after=["g1"])
tk("hail-at-the-depth-of-days-in-a-record-of-months", r, FI, "The governing state gives the depth of months, and the hail is brought to its path with the depth of days: refused.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="person.alex", **refused("filing-paths", PM))
r = base(); h = at(r); r.gov("g1", MONTHLY, sup="g0", after=["g0"], by=[ROOT]); r.gov("g2", named(MONTHLY, "Two"), sup="g1", after=["g1"], by=[ROOT], commit=same(r))
r.hails["g2"]["path"] = month(r.hails["g2"]["path"])
tk("depth-changes-within-a-commit", r, FI,
   "One commit brings a governing hail that changes the depth to months, and a second one that names the first in after. The first lands where "
   "the depth is of days, the second where it is of months: each lies at the path of the state where it lands: allowed.", {0: cp("g0"), 1: cp("g2")}, head=h, by="person.morgan")
r = base(); say(r, "n0", A, [ALEX]); r.gov("g1", MONTHLY, sup="g0", after=["g0"], by=[ROOT]); h = at(r)
r.hails["again"] = dict(r.hails["n0"], path=month(r.hails["n0"]["path"])); r.commits.append(["again"])
tk("second-file-of-an-id", r, FI,
   "A hail lies at its path with the depth of days. The depth changes to months, and a commit brings the same bytes to the path with the depth "
   "of months. The path is the right one now; the id is held by the first file: refused.", {0: cp("g0"), 2: cp("g1")}, head=h, by="person.alex",
   **refused("filing-once", DUP))

# ---- two hails of one commit of which one leans on the other ----
r = base(); h = at(r); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], commit=same(r))
OWN1 = {0: cp("g0"), 1: cp("g0", {"alex": "s1"})}
tk("hail-signed-with-a-key-that-its-commit-gives", r, FI,
   "One commit brings an own hail that gives a person a second key, and a hail signed with that key which does not name the own hail in after. "
   "The bytes of two paths would decide whether it stands: refused.", OWN1, head=h, by="person.alex", **refused("filing-named-in-after", HF))
r = base(); h = at(r); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], commit=same(r), after=["g0", "s1"])
tk("hail-that-names-the-own-hail-it-leans-on", r, FI, "The same two hails, and the second names the own hail in after: allowed.", OWN1, head=h, by="person.alex")
r = base(); h = at(r); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX], commit=same(r))
tk("hail-beside-an-own-hail-that-leaves-its-key-as-it-was", r, FI,
   "One commit brings an own hail that gives a second key, and a hail signed with the first key, which the own hail leaves as it was. Neither "
   "names the other in after: refused. Every other hail of a commit leans on an own hail of that commit, whatever it changes.", OWN1, head=h,
   by="person.alex", **refused("filing-named-in-after", HF))
WITHBO = put(O(), ("people", "bo"), {"role": "member", "first-key": dict(mb.FIRST, id="bo-1", public=BO.pub)})
r = base(); h = at(r); r.gov("g1", WITHBO, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", "person.bo", [BO], commit=same(r))
tk("hail-of-a-sender-that-its-commit-adds", r, FI, "One commit brings a governing hail that adds a person, and a hail of that person that does not name it in after: refused.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="org.coordinator", **refused("filing-named-in-after", HF))
r = base(); h = at(r); opens(r, "m1", M, team="rust", by=[ROOT]); of(r, "n1", M, "m1", by=[ROOT], after=["g0"], commit=same(r))
tk("hail-of-a-matter-that-its-commit-opens", r, FI, "One commit brings a hail that opens a matter, and a hail of that matter that does not name the first in after: refused.",
   G0, head=h, by="person.morgan", **refused("filing-named-in-after", HF))
r = base(); h = at(r); opens(r, "m1", M, team="rust", by=[ROOT]); of(r, "n1", M, "m1", by=[ROOT], commit=same(r))
tk("hail-that-names-the-opening-of-its-matter", r, FI, "The same two hails, and the second names the first in after: allowed.", G0, head=h, by="person.morgan")
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); of(r, "n1", M, "m1", by=[ROOT], title="The first lane"); of(r, "n2", M, "m1", by=[ROOT], title="The second lane", commit=same(r))
tk("two-changes-of-one-matter-in-one-commit", r, FI, "One commit brings two hails that each give one matter a new title, and neither names the other in after: refused.",
   G0, head=h, by="person.morgan", **refused("filing-named-in-after", HF))
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); of(r, "n1", M, "m1", by=[ROOT], title="The first lane")
of(r, "n2", M, "m1", by=[ROOT], title="The second lane", after=["m1", "n1"], commit=same(r))
tk("two-changes-of-one-matter-in-their-order", r, FI,
   "The same two hails, and the second names the first in after. Each leans on the other, and one names the other: allowed.", G0, head=h, by="person.morgan")
r = base(); h = at(r); r.gov("g1", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT]); r.gov("g2", named(O(), "Three"), sup="g1", after=["g0"], by=[ROOT], commit=same(r))
tk("governing-hail-that-follows-one-of-its-commit", r, FI,
   "One commit brings two governing hails. The second names the first in supersedes and not in after: refused.", {0: cp("g0"), 1: cp("g2")}, head=h, by="person.morgan",
   **refused("filing-named-in-after", HF))

# ---- pictures ----
r = base(); h = at(r); profile(r, "p1", A, [ALEX], body=shows(PNG))
ONEPROF = {0: cp("g0"), 1: cp("g0", {}, {"person.alex": "p1"})}
tk("profile-with-its-picture", r, FI, "A person brings a profile that names a picture, the picture, and the checkpoint of the profile: allowed.", ONEPROF, head=h,
   by="person.alex", extra={1: [("adds", pic(PNG), PNG)]})
r = base(); profile(r, "p1", A, [ALEX], body=shows(PNG)); h = at(r); r.commits.append([])
tk("picture-after-its-profile", r, FI, "The record holds a profile that names a picture. A later commit brings the picture and nothing else: allowed.", {1: WITHPIC}, head=h,
   by="person.alex", extra={2: [("adds", pic(PNG), PNG)]})
r = base(); h = at(r); say(r, "n1", A, [ALEX])
tk("picture-that-no-profile-names", r, FI, "Beside a hail the commit adds a picture that no PROFILE names: refused.", G0, head=h, by="person.alex",
   extra={1: [("adds", pic(PNG), PNG)]}, **refused("filing-pictures", ASSET))
tk("file-of-text-under-assets", r, FI, "Beside a hail the commit adds a file of notes under events/assets: refused, it is no picture.", G0, head=h, by="person.alex",
   extra={1: [("adds", "events/assets/notes.txt", b"Notes.\n")]}, **refused("filing-pictures", ASSET))
r = base(); h = at(r); profile(r, "p1", A, [ALEX], body=shows(PNG))
tk("picture-under-the-name-of-another-hash", r, FI, "The picture is brought under the name that the profile gives, and its bytes are others: refused.", ONEPROF, head=h,
   by="person.alex", extra={1: [("adds", pic(PNG), PNG + b"!")]}, **refused("filing-pictures", ASSET))
r = base(); h = at(r); profile(r, "p1", A, [ALEX], body=shows(PNG, "jpg"))
tk("picture-whose-bytes-are-of-another-kind", r, FI, "The picture bears the ending jpg and begins as a PNG does: refused.", ONEPROF, head=h, by="person.alex",
   extra={1: [("adds", pic(PNG, "jpg"), PNG)]}, **refused("filing-pictures", ASSET))
r = base(); h = at(r); profile(r, "p1", A, [ALEX], body=shows(JPG, "jpg"))
tk("picture-that-is-a-jpeg", r, FI, "The picture bears the ending jpg and begins as a JPEG does: allowed.", ONEPROF, head=h, by="person.alex",
   extra={1: [("adds", pic(JPG, "jpg"), JPG)]})
BIG = PNG + b"." * (65536 - len(PNG))
r = base(); h = at(r); profile(r, "p1", A, [ALEX], body=shows(BIG))
tk("picture-at-the-limit", r, FI, "The picture is 65,536 bytes long: allowed.", ONEPROF, head=h, by="person.alex", extra={1: [("adds", pic(BIG), BIG)]})
r = base(); h = at(r); profile(r, "p1", A, [ALEX], body=shows(BIG + b"."))
tk("picture-over-the-limit", r, FI, "The picture is 65,537 bytes long: refused.", ONEPROF, head=h, by="person.alex", extra={1: [("adds", pic(BIG + b"."), BIG + b".")]},
   **refused("filing-pictures", ASSET))

# ---- who brings a commit ----
r = base(); h = at(r); say(r, "n1", M, [ROOT])
tk("member-brings-the-hail-of-another-person", r, FI, "A member brings a hail of the owner, which the owner signed: refused, a person brings their own.", G0, head=h,
   by="person.alex", **refused("filing-by", SCOPE))
tk("filer-of-a-team-brings-the-hail-of-an-owner", r, FI, "The filer of the team rust brings a hail of the owner: refused.", G0, head=h, by="rust.planner",
   **refused("filing-by", SCOPE))
tk("filer-of-the-organisations-team-brings-the-hail-of-an-owner", r, FI, "The filer of the organisation's team brings a hail of the owner: allowed.", G0, head=h,
   by="org.coordinator")
tk("holder-that-the-record-does-not-name", r, FI, "Who brings the commit is no person and no bot of the governing state: refused.", G0, head=h, by="person.zoe",
   **refused("filing-by", SCOPE))
r = base(); h = at(r); say(r, "n1", BU, [BUILDER]); say(r, "n2", PL, [PLANNER], commit=same(r)); say(r, "n3", A, [ALEX], commit=same(r))
tk("filer-brings-the-hails-of-its-team", r, FI,
   "The filer of the team rust brings one commit with a hail of another bot of the team, a hail of its own, and a hail of a member of the team, each signed by its sender: allowed.",
   G0, head=h, by="rust.planner")
tk("bot-that-is-no-filer-brings-hails", r, FI, "A bot of the team that the list of filers does not name brings the same commit: refused.", G0, head=h, by="rust.builder",
   **refused("filing-by", SCOPE))
tk("filer-brings-the-hails-of-another-team", r, FI, "The filer of the organisation's team brings the same commit, whose senders are of the team rust: refused.", G0, head=h,
   by="org.coordinator", **refused("filing-by", SCOPE))
r = base(); h = at(r); say(r, "n1", BU, [BUILDER])
tk("bot-brings-its-own-hail-in-an-organisations-record", r, FI,
   "A bot that is no filer brings a hail of its own, which it signed: refused. In an organisation's record a bot brings hails as a filer alone.", G0, head=h,
   by="rust.builder", **refused("filing-by", SCOPE))
ENDS = lambda r: put(O(), ("bots", "rust.planner", "grants"), [{"act": "hail.file", "teams": ["rust"], "until": r.ref("m1")}, {"act": "hail.message", "to": ["rust.*"]}])
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); r.gov("g1", ENDS(r), sup="g0", after=["g0", "m1"], by=[ROOT]); h = at(r); say(r, "n1", PL, [PLANNER], after=["g1"])
tk("filer-whose-grant-is-in-force", r, FI, "The filer holds hail.file until a matter is closed, and the matter is open: it brings its hail: allowed.",
   {0: cp("g0"), 2: cp("g1")}, head=h, by="rust.planner")
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); r.gov("g1", ENDS(r), sup="g0", after=["g0", "m1"], by=[ROOT])
of(r, "x1", M, "m1", status="closed", after=["g1", "m1"], by=[ROOT]); h = at(r); say(r, "n1", PL, [PLANNER], after=["g1"])
tk("filer-whose-grant-has-ended", r, FI, "The matter is closed: the grant is in force no more, and the bot brings nothing: refused.", {0: cp("g0"), 2: cp("g1")}, head=h,
   by="rust.planner", **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", OPT(), by=BOTH); h = at(r); say(r, "n1", AH, to="person.alex")
tk("person-brings-the-hail-of-their-bot", r, FI, "A person brings a hail of the bot that answers to them: allowed.", G0, head=h, by="person.alex")
tk("person-brings-the-hail-of-anothers-bot", r, FI, "The owner brings a hail of a bot that answers to a member: refused.", G0, head=h, by="person.morgan",
   **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", C(), frm=AN); h = at(r); say(r, "n1", PL, to="person.bob")
tk("bot-of-a-channel-brings-its-own-hail", r, FI, "In a channel a bot brings a hail that it sends: allowed.", G0, head=h, by="rust.planner")
tk("person-of-a-channel-brings-the-hail-of-their-bot", r, FI, "In a channel the person a bot answers to brings its hail: allowed.", G0, head=h, by="person.bob")
tk("bot-that-a-channel-does-not-name", r, FI, "A bot that the governing state does not name brings the hail: refused.", G0, head=h, by="docs.writer",
   **refused("filing-by", SCOPE))
tk("host-of-a-channel-brings-the-hail-of-anothers-bot", r, FI, "In a channel the host brings the hail of a bot that answers to a member: refused.", G0, head=h,
   by="person.ana", **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", C(), frm=AN); h = at(r); say(r, "n1", BOB, to="person.ana")
tk("bot-of-a-channel-brings-the-hail-of-its-person", r, FI, "In a channel a bot brings a hail of the person it answers to: refused, a bot brings what it sends.", G0, head=h,
   by="rust.planner", **refused("filing-by", SCOPE))

# ---- a hail that the rules of sender and signature make void ----
r = base(); h = at(r); say(r, "n1", A)
tk("unsigned-hail-where-signing-is-enforced", r, FI, "A member brings a hail of their own that no key signs, where signing is enforced. It would be void where it lands: refused.",
   G0, head=h, by="person.alex", **refused("filing-covered", HF))
r = base(); h = at(r); say(r, "n1", A, [PLANNER])
tk("hail-signed-with-the-key-of-another", r, FI, "A member brings a hail of their own that the key of a bot signs: refused.", G0, head=h, by="person.alex",
   **refused("filing-covered", HF))
r = base(); h = at(r); r.gov("g1", named(O(), "Two"), frm=A, sup="g0", after=["g0"], by=[ALEX])
tk("governing-hail-of-a-member", r, FI, "A member brings a governing hail of their own. It would be void by the rule governance: refused.", G0, head=h, by="person.alex",
   **refused("filing-covered", HF))
r = base(); say(r, "n0", A, [ALEX]); h = at(r); redaction(r, "x1", "n0", by=((ALEX, G),), frm=A)
tk("redaction-that-no-root-key-signs", r, FI, "A member brings a REDACTION signed with their own key. It would be void by the rule redaction: refused.", G0, head=h,
   by="person.alex", **refused("filing-covered", HF))
r = base(); h = at(r); profile(r, "p1", A, [ALEX], subject="rust")
tk("profile-of-a-team-by-a-member", r, FI, "A member brings a profile for a team. It would be void, for the profile of a team is an owner's to send: refused.", G0, head=h,
   by="person.alex", **refused("filing-covered", HF))
r = base(); profile(r, "p1", A, [ALEX]); h = at(r); profile(r, "p2", A, [ALEX])
tk("hail-that-is-void-by-a-rule-of-asks-may-land", r, FI,
   "A person who has a profile brings a second one that names no profile in supersedes. It is void by the chain of profiles, which is no rule of "
   "sender or signature: it may land, and the checkpoint stays that of the first: allowed.", {1: cp("g0", {}, {"person.alex": "p1"})}, head=h, by="person.alex")
r = base(); h = at(r); of(r, "n1", A, "g0", by=[ALEX], after=["g0"])
tk("hail-that-is-void-by-a-rule-of-matters-may-land", r, FI,
   "A member brings a hail whose matter names the first hail of the record, which opened no matter. It is void by the rule matter, and may "
   "land: allowed. The reference names a file of the record; what that file is worth to the hail is replay's to say.", G0, head=h, by="person.alex")

# ---- the checkpoints of a filing ----
r = base(); h = at(r); r.gov("g1", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT])
tk("governing-hail-with-its-checkpoint", r, FI, "The owner brings a governing hail and changes hail.toml to its body: allowed.", {0: cp("g0"), 1: cp("g1")}, head=h,
   by="person.morgan")
tk("governing-hail-without-its-checkpoint", r, FI, "The owner brings a governing hail and leaves hail.toml as it was: refused.", G0, head=h, by="person.morgan",
   **refused("filing-checkpoints", DRIFT))
r = base(); h = at(r); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
tk("own-hail-with-its-checkpoint", r, FI, "A person brings an own hail and changes hail.toml so that it holds its body: allowed.", OWN1, head=h, by="person.alex")
r = base(); h = at(r); profile(r, "p1", A, [ALEX])
tk("profile-without-its-checkpoint", r, FI, "A person brings a profile and no file under profiles: refused.", G0, head=h, by="person.alex",
   **refused("filing-checkpoints", DRIFT))
r = base(); h = at(r); say(r, "n1", A, [ALEX])
tk("checkpoint-changed-by-a-commit-that-brings-no-governing-hail", r, FI, "A member brings a hail and changes hail.toml: refused.", G0, head=h, by="person.alex",
   drift={1: {"hail.toml": body(r, "g0").replace(b"Example org", b"Another org")}}, **refused("filing-checkpoints", DRIFT))
r = base(); profile(r, "p1", A, [ALEX]); h = at(r); r.gov("g1", NOALEXL, sup="g0", after=["g0"], by=[ROOT])
tk("person-leaves-and-the-profile-goes", r, FI, "The owner brings a governing hail by which a person leaves, changes hail.toml and takes the file of that person's profile away: allowed.",
   {1: cp("g0", {}, {"person.alex": "p1"}), 2: cp("g1")}, head=h, by="person.morgan")
tk("person-leaves-and-the-profile-stays", r, FI, "The same commit, and the file of the profile stays: refused.",
   {1: cp("g0", {}, {"person.alex": "p1"}), 2: cp("g1", {}, {"person.alex": "p1"})}, head=h, by="person.morgan", **refused("filing-checkpoints", DRIFT))

# ---- a filing of two commits ----
r = base(); h = at(r); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["g0"])
tk("two-commits-each-against-the-record-before-it", r, FI,
   "A filing of two commits: the first brings an own hail that gives a second key, the second a hail signed with that key. Each is asked "
   "against the record as it stands with the commits before it: allowed.", OWN1, head=h, by="person.alex")
r = base(); h = at(r); say(r, "n1", A, [ALEX]); say(r, "n2", A)
tk("second-commit-of-a-filing-breaks-a-fact", r, FI, "A filing of two commits: the first is as it should be, the second brings a hail that no key signs: the whole filing is refused.",
   G0, head=h, by="person.alex", **refused("filing-covered", HF))
# ---------------------------------------------------------------------------------------------
# The Owner's golden case (part B1 of 10 Dec 2026, 4), asked of the checkpoints
# ---------------------------------------------------------------------------------------------
r = sealed_upgrade()
tk("sealed-upgrade-halts-cleanly", r, CK,
   "The record of the case of the same name in record/: a record of rules-version 1 that a GOVERNANCE hail of rules-version 2 upgrades. "
   "hail.toml holds the body of that hail, as a tool of the later version writes it. A reader of rules-version 1 does not know the state at "
   "the head: the check of the checkpoints is not judged, with the cause of the stop, and says nothing of a drift.", cp("g1"), **unjudged(V2CODE))
h = at(r); say(r, "n2", A, [ALEX], after=["g1"])
tk("filing-after-the-upgrade-is-not-judged", r, FI,
   "The same record. A member brings one more hail. A guard of rules-version 1 cannot judge the filing: not judged, with the cause of the stop.",
   {6: cp("g1")}, head=h, by="person.alex", **unjudged(V2CODE))
# ---------------------------------------------------------------------------------------------
# The sources of a hail
# ---------------------------------------------------------------------------------------------
SO = "check.sources"
REPO, KIND, ANC, SPATH, CPATH, SHASH, STEXT, REND, SLABEL, GONE = ("h-repository", "h-source-kind", "h-source-ancestry", "h-source-path", "h-source-change-path",
                                                                    "h-source-hash", "h-source-text", "h-source-range-end", "h-source-label-text", "h-source-unavailable")
C1, C2, C3, C4, C5, TAG, LOST, LOSTP = "1" * 40, "2" * 40, "3" * 40, "4" * 40, "5" * 40, "9" * 40, "f" * 40, "e" * 40
LIB1, LIB2, PLAN = "fn main() {\n    run();\n}\n", "fn main() {\n    walk();\n}\n", "# Plan\nfirst step\nlast step"
T1 = {"src/lib.rs": LIB1, "src/gen.rs": "// made\n", "notes/plan.md": PLAN, "bin/tool": ("link",), "vendor/dep": ("submodule",), "data/blob.bin": bytes([255, 254, 10, 65]),
      "data/nul.txt": b"a\x00b\n", "empty.txt": ""}
T2 = {"src/lib.rs": LIB2, "src/gen.rs": ("link",), "docs/new.md": "New.\n", "bin/tool": ("link",)}
WITHMEDIA = put(O(), ("attachments",), {"media": mb.MEDIA})
HEX = lambda v: hashlib.sha256(v.encode("utf-8") if isinstance(v, str) else v).hexdigest()


def rust():
    """What a reader holds of the repository rust: three commits one after the other, one whose parent it does not hold, a root of
    its own, and a tag."""
    return Held("rust").tree("t1", T1).tree("t2", T2).commit(C1, "t1").commit(C2, "t2", [C1]).commit(C3, "t1", [LOSTP]).commit(C4, "t1").commit(C5, "t2", [C2]).other(TAG)


def cites(r, name, *values, **kw):
    """A hail of a member that names the sources and cites each of them."""
    kw.setdefault("by", [ALEX])
    return say(r, name, A, kw.pop("by"), src=list(values), body=["See " + ", ".join("[src#%d]" % i for i in range(1, len(values) + 1)) + "."], **kw)


def media():
    r = Rec(); r.gov("g0", WITHMEDIA, by=BOTH)
    return r


def so(name, about, *values, repos=None, entry=SO, pre=None, **kw):
    """One hail with these sources, in a record that lists the repositories org and rust and the store media; the reader holds rust."""
    r = media()
    (pre or (lambda r: None))(r)
    cites(r, "n1", *values)
    tk(name, r, entry, about, {0: cp("g0")}, sources="n1", repos=[rust()] if repos is None else repos, **kw)


def no(fact, code, source=1):
    return dict(verdict="refused", fact=fact, code=code, source=source)


r = media(); say(r, "n0", A, [ALEX])
cites(r, "n1", "rust@" + C1, "rust@%s..%s" % (C1, C2), "rust:src/lib.rs@%s..%s" % (C1, C2), "rust:src/lib.rs@%s sha256 %s" % (C1, HEX(LIB1)), "rust:src/lib.rs@%s:1-3" % C1,
      "rust:src/lib.rs@%s:2-2 run();" % C1, "hail:" + r.ref("n0"), "asset:media:charts/q3.png sha256 " + "5" * 64, after=["g0", "n0"])
tk("sources-of-every-form", r, SO,
   "One hail names eight sources, one of each form: a commit, a change, the change of a file, a whole file, lines, lines with a word, a hail "
   "of the record, a file of a store. The reader holds the repository, and each is what it says: allowed.", {0: cp("g0")}, sources="n1", repos=[rust()])
so("source-of-a-repository-that-is-not-listed", "The source names a repository that the governing state does not list: refused.", "docs@" + C1, **no("source-listed", REPO))
so("source-of-a-store-that-is-not-listed", "The source names a store of attachments that the governing state does not list: refused.",
   "asset:voice:calls/one.m4a sha256 " + "5" * 64, **no("source-listed", REPO))
so("source-that-names-a-repository-as-a-store", "The source is of the form asset and names a repository of the record: refused, a repository is no store.",
   "asset:rust:src/lib.rs sha256 " + HEX(LIB1), **no("source-listed", REPO))
so("source-that-names-a-store-as-a-repository", "The source names a commit of the store: refused, a store is no repository.", "media@" + C1, **no("source-listed", REPO))
so("source-of-a-store-is-not-looked-at", "The source names a file of a listed store, with a path of dots and an ending of its own. The reader holds nothing of the "
   "store, and nothing of it is asked: no path, no ending and no byte: allowed.", "asset:media:2026/12/.drafts/call..1.m4a.enc sha256 " + "5" * 64, repos=[])
so("source-of-a-store-whose-bytes-differ", "The reader happens to hold files under the name of the store, and the file at that path has other bytes than the hash "
   "says. The bytes of a store are not read: allowed.", "asset:media:charts/q3.png sha256 " + "5" * 64,
   repos=[Held("media").tree("t1", {"charts/q3.png": "other bytes"}).commit(C1, "t1")])
so("second-source-breaks-a-fact", "The first source holds, the second names a repository that is not listed: refused, and the answer names the second.",
   "rust@" + C1, "docs@" + C1, **no("source-listed", REPO, 2))

# ---- a hail of the record ----
r = media(); cites(r, "n1", "hail:%s %s" % (r.hails["g0"]["id"], "7" * 64))
tk("source-of-a-hail-by-another-hash", r, SO, "The source names a hail of the record by a hash that is not the hash of its file: refused.", {0: cp("g0")}, sources="n1",
   repos=[rust()], **no("source-hail", SHASH))
so("source-of-a-hail-that-the-record-does-not-hold", "The source names an id that no file of the record holds: refused.",
   "hail:20261209T0900Z-person.alex-000000 " + "7" * 64, **no("source-hail", SHASH))
r = media(); say(r, "n2", A, [ALEX]); unfiled(r, "n2"); cites(r, "n1", "hail:" + r.ref("n2")); r.commits.append(["n2"]); r.hails["n2"].pop("change")
tk("source-of-a-hail-that-lands-later", r, SO, "The source names a hail that lands one commit after this one: refused, a source names what is there.", {0: cp("g0")},
   sources="n1", repos=[rust()], **no("source-hail", SHASH))
r = media(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); unfiled(r, "n0"); tomb(r, "t1", "n0", "x1"); r.commits = [r.commits[0], r.commits[2], r.commits[1]]
cites(r, "n1", "hail:" + r.hails["t1"]["named"], after=["g0"])
tk("source-of-a-hail-that-was-erased", r, SO,
   "The file of a hail was removed from the history, and its tombstone lies in its place. A source names the hail by the hash that the tombstone states: allowed.",
   {0: cp("g0")}, sources="n1", repos=[rust()])

# ---- a commit ----
so("source-of-a-tag", "The source names as a commit the id of a tag: refused, no tag is followed.", "rust@" + TAG, **no("source-commit", KIND))
so("source-of-a-commit-that-the-reader-does-not-hold", "The source names a commit which is no object that the reader holds: not judged.", "rust@" + LOST,
   verdict="not-judged", code=GONE)
so("source-of-a-repository-that-the-reader-does-not-hold", "The source names a listed repository of which the reader holds nothing: not judged.", "org@" + C1,
   verdict="not-judged", code=GONE)
so("source-that-cannot-be-asked-beside-one-that-breaks-a-fact", "The first source names a commit that the reader does not hold; the second names a path that is a "
   "link. The fault that can be shown is shown: refused, by the second.", "rust@" + LOST, "rust:bin/tool@%s sha256 %s" % (C1, "5" * 64), **no("source-path", SPATH, 2))
so("source-that-cannot-be-asked-beside-ones-that-hold", "The first and the third source hold; the second names a commit that the reader does not hold. What could "
   "not be asked is never allowed: not judged.", "rust@" + C1, "rust@" + LOST, "rust@" + C2, verdict="not-judged", code=GONE)
L1, L2 = "a" * 64, "b" * 64
so("source-of-a-commit-with-a-longer-id", "The repository names its commits by ids of 64 digits, and the source names a change between two of them: allowed.",
   "rust@%s..%s" % (L1, L2), repos=[Held("rust").tree("t1", T1).commit(L1, "t1").commit(L2, "t1", [L1])])

# ---- a change between two commits ----
so("change-against-the-order-of-the-commits", "The source names a change from a commit to its parent: refused, the first is no ancestor of the second.",
   "rust@%s..%s" % (C2, C1), **no("source-ancestry", ANC))
so("change-between-commits-that-share-nothing", "The source names a change between two commits of which neither descends from the other: refused.",
   "rust@%s..%s" % (C4, C2), **no("source-ancestry", ANC))
so("change-from-a-commit-to-itself", "The source names a change from a commit to the same commit: allowed, the first is the second.", "rust@%s..%s" % (C1, C1))
so("change-whose-ancestry-cannot-be-said", "The second commit has a parent which is no object that the reader holds, and the first is not found on the way: not "
   "judged. It may descend from it, and may not.", "rust@%s..%s" % (C1, C3), verdict="not-judged", code=GONE)
so("change-of-a-file-that-comes", "The source names the change of a file that the first commit does not hold and the second does: allowed.",
   "rust:docs/new.md@%s..%s" % (C1, C2))
so("change-of-a-file-that-goes", "The source names the change of a file that the first commit holds and the second does not: allowed.",
   "rust:notes/plan.md@%s..%s" % (C1, C2))
so("change-of-a-path-that-neither-commit-holds", "The source names the change of a path that neither tree holds: refused.", "rust:nowhere.md@%s..%s" % (C1, C2),
   **no("source-change-path", CPATH))
so("change-of-a-file-that-becomes-a-link", "The path is a regular file at the first commit and a link at the second: refused.", "rust:src/gen.rs@%s..%s" % (C1, C2),
   **no("source-change-path", CPATH))
so("change-of-a-path-that-is-a-link-at-both", "The path is a link at both commits: refused.", "rust:bin/tool@%s..%s" % (C1, C2), **no("source-change-path", CPATH))

# ---- a file at a commit ----
so("file-that-is-a-link", "The source names a whole file at a path where the tree holds a link: refused.", "rust:bin/tool@%s sha256 %s" % (C1, "5" * 64),
   **no("source-path", SPATH))
so("file-that-is-a-submodule", "The source names a whole file at a path where the tree holds a submodule: refused.", "rust:vendor/dep@%s sha256 %s" % (C1, "5" * 64),
   **no("source-path", SPATH))
so("file-that-is-a-folder", "The source names a whole file at a path that is a folder of the tree: refused.", "rust:src@%s sha256 %s" % (C1, "5" * 64),
   **no("source-path", SPATH))
so("file-that-the-commit-does-not-hold", "The source names a file that the tree of the commit does not hold, though the tree of the next commit does: refused.",
   "rust:docs/new.md@%s sha256 %s" % (C1, HEX("New.\n")), **no("source-path", SPATH))
so("file-by-another-hash", "The source names a whole file by the hash of the bytes it has at the next commit: refused.",
   "rust:src/lib.rs@%s sha256 %s" % (C1, HEX(LIB2)), **no("source-hash", SHASH))
so("file-of-bytes-by-its-hash", "The source names a whole file whose bytes are no text, by the hash of those bytes: allowed. Only lines ask for text.",
   "rust:data/blob.bin@%s sha256 %s" % (C1, HEX(bytes([255, 254, 10, 65]))))

# ---- lines of a file ----
so("lines-of-a-file-that-is-no-text", "The source names lines of a file whose bytes are no UTF-8: refused.", "rust:data/blob.bin@%s:1-1" % C1, **no("source-text", STEXT))
so("lines-of-a-file-with-a-zero-byte", "The source names lines of a file that holds a byte of the value zero: refused.", "rust:data/nul.txt@%s:1-1" % C1,
   **no("source-text", STEXT))
so("lines-to-the-last-line-without-a-line-feed", "The file holds two lines that end with a line feed and a third that does not. The source names lines 1 to 3: allowed.",
   "rust:notes/plan.md@%s:1-3" % C1)
so("lines-past-the-end", "The same file, lines 1 to 4: refused.", "rust:notes/plan.md@%s:1-4" % C1, **no("source-range", REND))
so("lines-past-the-last-line-feed", "The file holds three lines and ends with a line feed. The source names lines 3 to 4: refused, nothing follows the last line feed.",
   "rust:src/lib.rs@%s:3-4" % C1, **no("source-range", REND))
so("lines-of-an-empty-file", "The file holds no byte. The source names its line 1: refused.", "rust:empty.txt@%s:1-1" % C1, **no("source-range", REND))
so("word-on-the-first-line", "The source names lines 1 to 2 with a word that stands in line 1: allowed.", "rust:notes/plan.md@%s:1-2 Plan" % C1)
so("word-on-a-later-line", "The source names lines 1 to 2 with a word that stands in line 2 and not in line 1: refused.", "rust:notes/plan.md@%s:1-2 first" % C1,
   **no("source-label", SLABEL))
so("word-that-the-file-does-not-hold", "The source names a line with a word that stands nowhere in the file: refused.", "rust:src/lib.rs@%s:2-2 walk();" % C1,
   **no("source-label", SLABEL))
so("word-with-lines-past-the-end", "The source names lines past the end, with a word: refused for the lines, which are asked first.", "rust:src/lib.rs@%s:2-9 run();" % C1,
   **no("source-range", REND))

# ---- where the record cannot be read ----
r = media(); cites(r, "n1", "docs@" + C1); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT])
tk("sources-after-a-stop-are-not-judged", r, SO, "A governing hail of rules-version 2 stops the reading of the record. The sources of a hail are not judged, with the cause of the stop.",
   {0: cp("g0")}, sources="n1", repos=[rust()], verdict="not-judged", code=V2CODE)

# ---- the one source fact of a filing ----
r = media(); h = at(r); cites(r, "n1", "docs@" + C1)
tk("filing-with-a-source-of-a-repository-that-is-not-listed", r, FI, "A member brings a hail whose source names a repository that the governing state does not list: refused.",
   G0, head=h, by="person.alex", **refused("filing-sources", REPO))
r = media(); h = at(r); cites(r, "n1", "asset:voice:calls/one.m4a sha256 " + "5" * 64)
tk("filing-with-a-source-of-a-store-that-is-not-listed", r, FI, "A member brings a hail whose source names a store that the governing state does not list: refused.",
   G0, head=h, by="person.alex", **refused("filing-sources", REPO))
r = media(); h = at(r); cites(r, "n1", "rust@" + LOST, "asset:media:charts/q3.png.enc sha256 " + "5" * 64, "rust:bin/tool@%s sha256 %s" % (C1, "5" * 64))
tk("filing-asks-of-a-source-that-it-is-listed-and-no-more", r, FI,
   "A member brings a hail with three sources: a commit that nobody may hold, a file of a listed store, and a path that is a link. Each names a "
   "listed repository or store, and a filing asks no more: allowed. The check of sources is for the tool that sends.", G0, head=h, by="person.alex")
# ---------------------------------------------------------------------------------------------
# More of a filing: clauses that no case held before the faults were planted
# ---------------------------------------------------------------------------------------------
r = base(); h = at(r); put_file(r, "x", "events/hails/2026/12/09/20261209T1200Z-person.alex-abcdef.txt", SEALED); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT], commit=same(r))
tk("two-files-not-judged-in-one-commit", r, FI,
   "One commit adds a file of the named form sealed and a governing hail of rules-version 2. The check is not judged, with the code of the "
   "first of them in the order of the bytes of their paths: the governing hail's.", {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan", **unjudged(V2CODE))
r = base(); say(r, "n0", A, [ALEX]); say(r, "n9", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r); later(r, "n9", tomb_bytes(r, "n0", "x1"))
tk("tombstone-put-at-the-path-of-another-hail", r, FI,
   "The REDACTION takes one hail. A commit puts the tombstone of that hail at the path of another hail: refused, the hash it states is not the hash of the file it replaces.",
   G0, head=h, by="person.morgan", **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); say(r, "n9", A, [ALEX]); redaction(r, "x1", "n0"); redaction(r, "x9", "n9"); h = at(r); later(r, "n0", tomb_bytes(r, "n0", "x9"))
tk("tombstone-that-names-the-redaction-of-another-hail", r, FI,
   "Two hails are redacted, each by a REDACTION of its own. A commit changes the file of the first into a tombstone that names the REDACTION of the second: refused.",
   G0, head=h, by="person.morgan", **refused("filing-adds", MUT))
r = base(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r); later(r, "n0")
tk("redacted-hail-taken-away", r, FI,
   "A REDACTION takes a hail, and a commit takes its file away where it should become its tombstone: refused. The file of a hail never leaves its path.",
   G0, head=h, by="person.morgan", **refused("filing-adds", MUT))
r = base(); h = at(r); say(r, "n1", A, [ALEX, (PLANNER, HAIL, {"frame": b"another frame\n"})]); moved(r, "n1", "/2026/12/09/", "/2026/12/10/")
tk("block-that-does-not-verify-on-a-hail-at-a-wrong-path", r, FI,
   "The hail lies under the folder of another day and carries a block that verifies against nothing. Its reading is asked before its path: refused for the block.",
   G0, head=h, by="person.alex", **refused("filing-reads", HF))
r = base(); h = at(r); opens(r, "m1", M, team="rust", by=[ROOT]); of(r, "n1", A, "m1", by=[ALEX], after=["g0"], commit=same(r), at=1)
tk("hail-of-a-matter-that-lands-before-its-opening", r, FI,
   "One commit brings a hail that opens a matter and a hail of that matter whose path comes first in the order of the bytes, so that it lands "
   "before the opening. Neither names the other in after: refused, whichever of two hails leans on the other.", G0, head=h, by="person.alex",
   **refused("filing-named-in-after", HF))
r = base(); h = at(r); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n0", A, [ALEX], after=["g0", "s1"], commit=same(r))
say(r, "n1", A, [ALEX2], after=["n0"], commit=same(r))
tk("hail-that-names-what-it-leans-on-through-another", r, FI,
   "One commit brings an own hail that gives a key, a hail that names the own hail in after, and a hail signed with the new key that names the "
   "second and not the own hail. It descends from the own hail through the second: allowed.", {0: cp("g0"), 1: cp("g0", {"alex": "s1"})}, head=h, by="person.alex")
SWAP = put(put(O(), ("people", "alex", "first-key"), dict(mb.FIRST, id="alex-2", public=ALEXN.pub)), ("revoked-keys", "alex-1"), {"public": ALEX.pub, "holder": "person.alex", "cut": []})
r = base(); h = at(r); r.gov("g1", SWAP, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", A, [ALEXN], commit=same(r))
tk("hail-signed-with-a-key-that-a-governing-hail-of-its-commit-gives", r, FI,
   "One commit brings a governing hail that gives a person a new first key and revokes the old one, and a hail signed with the new key that does not name it in after: refused.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="org.coordinator", **refused("filing-named-in-after", HF))
r = base(); h = at(r); r.gov("g1", SWAP, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", A, [ALEX], commit=same(r))
tk("hail-signed-with-a-key-that-its-commit-revokes", r, FI,
   "The same governing hail, and a hail signed with the key that it revokes, which does not name it in after: refused.", {0: cp("g0"), 1: cp("g1")}, head=h,
   by="org.coordinator", **refused("filing-named-in-after", HF))
r = base(); h = at(r); r.gov("g1", NOALEXL, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", A, [ALEX], commit=same(r))
tk("hail-of-a-sender-that-its-commit-takes-out", r, FI, "One commit brings a governing hail by which a person leaves, and a hail of that person that does not name it in after: refused.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="org.coordinator", **refused("filing-named-in-after", HF))
r = base(); r.gov("g1", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT]); h = at(r); profile(r, "p1", M, [ROOT], sup="g1", after=["g1"])
tk("profile-that-names-a-governing-hail-in-supersedes", r, FI,
   "A governing hail has landed. A later commit brings a profile that names it in supersedes. The profile is void by the chain of profiles, "
   "which is a rule of asks, and such a hail may land: allowed.", {0: cp("g1"), 1: cp("g1")}, head=h, by="person.morgan")
r = base(); h = at(r); r.gov("g1", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT]); profile(r, "p1", M, [ROOT], sup="g1", commit=same(r))
tk("profile-beside-a-governing-hail-that-it-names-in-supersedes-alone", r, FI,
   "One commit brings a governing hail and a profile that names it in supersedes and not in after. Every other hail of a commit leans on a "
   "governing hail of that commit, and supersedes is no after: refused.", {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan",
   **refused("filing-named-in-after", HF))
r = base(); h = at(r); say(r, "n0", A, [ALEX]); of(r, "n1", A, "n0", by=[ALEX], after=["g0"], commit=same(r))
tk("hail-that-names-as-its-matter-a-hail-that-opens-none", r, FI,
   "One commit brings a plain hail and a second that names the first as its matter and not in after. The first opens no matter: the second "
   "leans on nothing, is void by the rule matter, and may land: allowed.", G0, head=h, by="person.alex")
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); of(r, "n1", M, "m1", by=[ROOT]); of(r, "n2", M, "m1", by=[ROOT], commit=same(r))
tk("two-hails-of-one-matter-that-change-nothing", r, FI, "One commit brings two hails of one matter, neither of which changes it or names the other: allowed.",
   G0, head=h, by="person.morgan")

# ---- pictures ----
r = Rec(); r.gov("g0", OPT(), by=BOTH); h = at(r)
profile(r, "p1", A, [ALEX], body=['display-name = "Alex"', '[bots."alex.helper"]', 'display-name = "Helper"',
                                  'picture = { path = "%s", sha256 = "%s" }' % (pic(PNG), hashlib.sha256(PNG).hexdigest())])
tk("picture-of-a-bot-in-the-profile-of-its-person", r, FI, "A person's profile names a picture for the bot that answers to them. The commit brings the picture: allowed.",
   {0: cp("g0"), 1: cp("g0", {}, {"person.alex": "p1"})}, head=h, by="person.alex", extra={1: [("adds", pic(PNG), PNG)]})
r = base(); profile(r, "p1", A, [ALEX], body=shows(PNG))
say(r, "x1", M, [(ROOT, G)], marker="REDACTION", to="record", keys=PICRED, body=("The picture shows a person who asked for it to go.",), folder="governance")
r.commits.append([]); h = at(r); r.commits.append([])
tk("picture-brought-again-after-its-redaction", r, FI,
   "A REDACTION took a picture, and a commit of the record took its file away. A later commit brings the same picture again, which the "
   "profile still names: refused. What was taken is not brought again.", {1: WITHPIC}, head=h, by="person.alex",
   extra={1: [("adds", pic(PNG), PNG)], 3: [("removes", pic(PNG), None)], 4: [("adds", pic(PNG), PNG)]}, **refused("filing-pictures", ASSET))

# ---- who brings, and who signs ----
r = base(); h = at(r); say(r, "n1", "person.zoe")
tk("person-that-the-record-does-not-name-brings-their-own-hail", r, FI,
   "Somebody whom the governing state does not name brings a hail of their own: refused, for who brings a commit is a holder of the record.", G0, head=h,
   by="person.zoe", **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", C(), frm=AN); h = at(r); say(r, "n1", "docs.writer sess-1", to="person.ana")
tk("bot-that-a-channel-does-not-name-brings-its-own-hail", r, FI, "A bot that the governing state does not name brings a hail of its own: refused.", G0, head=h,
   by="docs.writer", **refused("filing-by", SCOPE))
r = base(); h = at(r); say(r, "n1", A, [ALEX])
tk("filer-of-the-organisations-team-brings-the-hail-of-a-member", r, FI,
   "The filer of the organisation's team brings a hail of a member who is of another team: refused. It brings the hails of owners, and of the members of its own team.",
   G0, head=h, by="org.coordinator", **refused("filing-by", SCOPE))
r = base(); h = at(r); r.own("s1", "alex", S1, after=["g0"], by=[PLANNER, ALEX2])
tk("own-hail-signed-with-the-key-of-another", r, FI, "A person brings an own hail that a bot's key signs in the place of their own. It would be void by the rule self: refused.",
   G0, head=h, by="person.alex", **refused("filing-covered", HF))

# ---- the sources of a filing and of a hail, by the governing state where the hail lands ----
WITHDOCS = put(WITHMEDIA, ("repositories", "docs"), "https://forge.example.org/example/docs")
r = media(); h = at(r); say(r, "n1", M, [ROOT], src=["docs@" + C1], body=["See [src#1]."]); r.gov("g1", WITHDOCS, sup="g0", after=["g0", "n1"], by=[ROOT], commit=same(r))
tk("source-of-a-repository-that-is-listed-after-the-hail-lands", r, FI,
   "One commit brings a hail whose source names a repository, and a governing hail that lists that repository and names the hail in after. "
   "The hail lands before the governing hail, where the repository is not listed: refused.", {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan",
   **refused("filing-sources", REPO))
r = media(); h = at(r); r.gov("g1", WITHDOCS, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", M, [ROOT], src=["docs@" + C1], body=["See [src#1]."], after=["g1"], commit=same(r))
tk("source-of-a-repository-that-its-commit-lists", r, FI,
   "The same two hails, and the hail names the governing hail in after: it lands where the repository is listed: allowed.", {0: cp("g0"), 1: cp("g1")}, head=h,
   by="person.morgan")
DOCS = lambda: Held("docs").tree("t1", {"a.md": "A.\n"}).commit(C1, "t1")
r = Rec(); r.gov("g0", WITHDOCS, by=BOTH); cites(r, "n1", "docs@" + C1); r.gov("g1", WITHMEDIA, sup="g0", after=["g0"], by=[ROOT])
tk("source-of-a-repository-that-was-listed-where-the-hail-landed", r, SO,
   "The source names a repository that the governing state listed where the hail landed, and lists no more. A source is held to the state where its hail lands: allowed.",
   {0: cp("g0")}, sources="n1", repos=[DOCS()])
r = media(); cites(r, "n1", "docs@" + C1); r.gov("g1", WITHDOCS, sup="g0", after=["g0"], by=[ROOT])
tk("source-of-a-repository-that-was-listed-later", r, SO,
   "The source names a repository that the governing state did not list where the hail landed, and lists now: refused.", {0: cp("g0")}, sources="n1", repos=[DOCS()],
   **no("source-listed", REPO))
# ---------------------------------------------------------------------------------------------
# Cases that the roster cases showed missing
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n0", A, [ALEX]); h = at(r); say(r, "n1", A, [ALEX])
tk("filing-that-does-not-follow-the-head", r, FI, "The commit of the filing has one parent, and it is the commit before the head of the record: refused, a filing follows the head.",
   G0, head=h, by="person.alex", parents={2: "c1"}, **refused("filing-one-parent", HF))
r = base(); h = at(r); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX])
tk("second-commit-that-does-not-follow-the-first", r, FI, "A filing of two commits, and the second has the head of the record for its parent, not the first: refused.",
   G0, head=h, by="person.alex", parents={2: "c1"}, **refused("filing-one-parent", HF))
r = base(); say(r, "n0", A, [ALEX]); h = at(r)
later(r, "n0", r.hails["n0"]["data"].replace(b"The lane is open.", b"The lane is shut.")); later(r, "n0", r.hails["n0"]["data"])
tk("file-changed-and-put-back", r, FI,
   "A filing of two commits: the first changes a word in the file of a hail of the record, the second puts the bytes back. The first commit "
   "breaks the fact, and the whole filing is refused, whatever the second restores.", G0, head=h, by="person.alex", **refused("filing-adds", MUT))
r = base(); profile(r, "p1", A, [ALEX]); h = at(r); r.commits.append([])
tk("link-under-profiles-taken-away", r, FI,
   "The tree at the head holds a link under profiles, which no guard let in. An owner brings a commit that takes it away and brings nothing "
   "else: allowed. With the link the checkpoints were not what replay gives; without it they are.", {1: cp("g0", {}, {"person.alex": "p1"})}, head=h,
   by="person.morgan", drift={1: {"profiles/people/zoe.toml": ("link",)}, 2: {"profiles/people/zoe.toml": None}})
tk("link-under-profiles-taken-away-by-a-member", r, FI,
   "The same commit, brought by a member: refused. A commit that brings no hail and no picture is brought by an owner or by a filer of the "
   "organisation's team.", {1: cp("g0", {}, {"person.alex": "p1"})}, head=h, by="person.alex",
   drift={1: {"profiles/people/zoe.toml": ("link",)}, 2: {"profiles/people/zoe.toml": None}}, **refused("filing-by", SCOPE))

# ---------------------------------------------------------------------------------------------
# The roster cases of this part, and where each went
# ---------------------------------------------------------------------------------------------
NOFOLDERS = ("The roster let a filing add files inside the folders of a grant and refused one that touched a listed file or a tracker with a "
             "security tag. The tree of a record of hail/2 holds hails, pictures and checkpoints and nothing else: a filing that adds, changes or "
             "takes away anything else is refused, wherever it lies. Critical paths are of code repositories (define.tier).")
NOEDIT = ("TURNED ROUND. The roster let the filer of a record %s a hail file that had landed, and kept for the file the authority it had "
          "where it landed. hail/2 refuses the filing, and where such a commit has landed all the same, replay reads the file as it first landed and names the path.")
PUTBACK = ("The roster named protected and trusted files. In a record of hail/2 every file under events is one that never changes: a filing "
           "whose first commit changes one is refused, whatever a later commit puts back.")
NOTIER = ("The roster knew a tier records for a change to the files of a record and asked a verdict for it. hail/2 knows no such tier: the "
          "branch of a record moves by filings alone, and a filing asks no verdict and no merge claim (define.filing).")
PLACES = ["tree/file-at-the-top-of-the-tree", "tree/folder-beside-events", "tree/file-under-profiles-that-is-no-checkpoint"]
PURGED = (["record/pin-whose-head-is-gone", "record/pin-made-again-after-a-rewrite"],
          "The roster let a reader go on after the Owner had pushed by force or purged the history, and said that it cannot tell what the old "
          "chain held. hail/2 halts every reader whose pin holds a commit of the branch as it was, until a person pins the record again (define.pin-head).")
FOLLOWS = (["tree/member-files-their-own-hail"], "The roster asked that a filing stay inside the folders of a grant. hail/2 has no such folders: a "
           "filing brings hails at their paths, and who brings them is asked (define.filing-by).")
CARRIED_TREE = {
    "carried-sequences/201-two-independent-hail-additions": (["tree/two-commits-each-against-the-record-before-it", "tree/member-files-their-own-hail"],
        "The roster carried each hail in by an update of its own. hail/2 carries nothing in: hails are filed in commits of one parent, each asked "
        "against the record as it stands with the commits before it."),
    "filings/001-single-parent-fast-forward": FOLLOWS, "reading-chain/023-h1-single-parent-fast-forward": FOLLOWS,
    "filings/008-merge-commit": (["tree/commit-with-two-parents"], None), "reading-chain/028-h3-merge-commit": (["tree/commit-with-two-parents"], None),
    "filings/009-not-fast-forward": (["tree/filing-that-does-not-follow-the-head"], None),
    "reading-chain/029-h3-not-fast-forward": (["tree/filing-that-does-not-follow-the-head"], None),
    "reading-chain/012-merge-first-parent": (["record/commit-with-two-parents-stops-the-reading"],
        "TURNED ROUND. The roster read a signed merge of the Owner against its first parent and let it count. hail/2 reads no commit with two "
        "parents on the branch of a record, whoever made it: the reading stops before it (define.merge-in-a-record)."),
    "reading-chain/045-forge-button-merge": (["record/commit-with-two-parents-stops-the-reading", "tree/filing-after-a-commit-with-two-parents-is-not-judged"],
        "The roster gave the merge to no identity, kept the state and refused the filing on it. hail/2 stops the reading before the merge and "
        "keeps the state before it; a filing after it is not judged, for the guard cannot read the record past the merge. The way out is the rewrite (define.pin-head)."),
    "carried-trees/109-rev66-c3-09": (["tree/checkpoint-changed-into-a-link", "tree/link-under-events"], "The roster carried the change in. hail/2 asks the commit of a filing."),
    "carried-trees/110-rev66-c3-10": (["tree/submodule-under-events"], "The roster carried the change in. hail/2 asks the commit of a filing."),
    "carried-trees/120-rev66-c3-20": (["tree/checkpoint-profile-that-is-a-link", "tree/link-under-profiles-taken-away"],
        "TURNED ROUND. The roster refused the filing that deletes a link which the tree held. hail/2 refuses the tree that holds it, for the "
        "checkpoints are then not what replay gives, and lets a filing take it away."),
    "filings/014-symbolic-link": (["tree/link-under-events"], None),
    "carried-trees/117-rev66-c3-17": (["tree/hail-under-the-folder-of-another-day", "tree/folder-beside-events"],
        "The roster refused a path with a part of two dots. hail/2 asks more: every file under events lies at the one path of its hail, and "
        "nothing is added elsewhere. A path with such a part is neither."),
    "filings/015-dotdot-path": (["tree/hail-under-the-folder-of-another-day", "tree/folder-beside-events"],
        "The roster refused a path with a part of two dots. hail/2 asks more: every file under events lies at the one path of its hail, and "
        "nothing is added elsewhere. A path with such a part is neither."),
    "carrying-permission/202-authority-fixed-then-deleted": (["tree/hail-taken-away", "record/file-that-a-later-commit-takes-away-stands"], NOEDIT % "delete"),
    "carrying-permission/203-no-event-then-edited": (["tree/hail-changed-after-it-landed", "record/file-that-a-later-commit-changes-is-read-as-it-landed"], NOEDIT % "edit"),
    "carrying-permission/204-decider-answer-rewritten": (["tree/hail-changed-after-it-landed", "record/file-that-a-later-commit-changes-is-read-as-it-landed"], NOEDIT % "write again"),
    "filings/004-touch-revert-protected": (["tree/file-changed-and-put-back"], PUTBACK), "filings/005-touch-revert-trusted": (["tree/file-changed-and-put-back"], PUTBACK),
    "reading-chain/024-h2-touch-revert-protected": (["tree/file-changed-and-put-back"], PUTBACK),
    "reading-chain/025-h2-touch-revert-trusted": (["tree/file-changed-and-put-back"], PUTBACK),
    "reading-chain/007-remove-unverified": (["record/file-that-a-later-commit-takes-away-stands", "record/governing-hail-that-a-later-commit-changes-is-the-head-as-it-landed"],
        "The roster read the removal of its roster file by its table of rows. hail/2 has no file that governs beside the hails: a governing hail "
        "that a later commit changes or takes away governs as it landed."),
    "reading-chain/039-h9-force-push": PURGED, "reading-chain/040-h9-history-purge": PURGED,
    "carrying-permission/105-rev66-c6-05": (["tree/folder-beside-events", "tree/gitattributes-taken-away"],
        NOFOLDERS + " What a commit takes away is held to the same places as what it adds."),
    "filings/013-rename-into-folder": (["tree/folder-beside-events", "tree/gitattributes-taken-away"], NOFOLDERS + " What a commit takes away is held to the same places as what it adds."),
    "grants/001-folder-not-declared": (["tree/filer-brings-the-hails-of-another-team", "tree/filer-brings-the-hails-of-its-team"],
        "The roster gave a filer folders. hail/2 gives a filer a team: it brings the hails of the senders of that team, wherever under events their paths lie (define.filing-by)."),
    "grants/025-filing-outside": (["tree/filer-brings-the-hails-of-another-team", "tree/filer-brings-the-hails-of-its-team"],
        "The roster gave a filer folders. hail/2 gives a filer a team: it brings the hails of the senders of that team, wherever under events their paths lie (define.filing-by)."),
    "carrying-permission/107-rev66-c6-07": (["tree/checkpoint-changed-by-a-commit-that-brings-no-governing-hail"],
        "The roster refused a filing that wrote its roster file. hail/2 has no file that governs beside the hails: hail.toml is a copy, and a commit "
        "that changes it without the governing hail that would make it so is refused, for the checkpoint is then not what replay gives."),
    "merges/024-record-folder-here": (["tree/member-files-their-own-hail"], NOTIER), "merges/044-records-builder-tag": (["tree/member-files-their-own-hail"], NOTIER),
    "tiers/019-tracker-only": (["tree/member-files-their-own-hail"], NOTIER),
    "filings/022-two-grants": (["tree/filer-brings-the-hails-of-its-team", "tree/filer-brings-the-hails-of-another-team"],
        "The roster let one bot hold several grants of folders and asked each commit against one of them. In hail/2 a filer files for the one "
        "team that is its home (define.filer): every commit that it brings is asked by that grant, and one with hails of another team is refused."),
    "carrying-filings/106-rev66-c1-06": (["tree/filer-whose-grant-has-ended", "tree/filer-whose-grant-is-in-force"],
        "The roster carried the filing in under a grant that had ended by its tracker. hail/2 asks the grant of the filer where the commit is "
        "brought: ended, the bot brings nothing (define.filing-by)."),
}
for old in ("carried-trees/114-rev66-c3-14", "carried-trees/115-rev66-c3-15", "carried-trees/116-rev66-c3-16", "filings/006-touch-revert-listed", "filings/007-touch-revert-tagged",
            "filings/010-folded-listed-case", "filings/011-folded-listed-unicode", "filings/012-nested-claude-skills", "filings/017-tag-then-edit", "filings/021-adds-security-tag",
            "reading-chain/026-h2-touch-revert-listed", "reading-chain/027-h2-touch-revert-tagged"):
    CARRIED_TREE[old] = (PLACES, NOFOLDERS)
STARTER = ("What the tool that starts a session reads before it starts one, and what the hook of a harness lets a session load, are duties of "
           "tools: stage 4. Replay and the checks beside it start no session and load no skill.")
LATER_TREE = {
    "filings/018-tagged-trailer-only": "hail/2 reads no message of a commit of a record, and a record holds no tracker: nothing of this case is left to ask.",
    "skills/026-organisation-unreadable": STARTER, "skills/027-load-unlisted": STARTER,
}
# ---------------------------------------------------------------------------------------------
# After the first run of the planted faults: a case for each clause that none held apart from the clause beside it
# ---------------------------------------------------------------------------------------------
WITHZOE = put(OPT(), ("people", "zoe"), {"role": "member"})
r = Rec(); r.gov("g0", OPT(), by=BOTH); h = at(r); r.gov("g1", WITHZOE, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", "person.zoe", commit=same(r))
tk("hail-of-a-sender-without-a-key-that-its-commit-adds", r, FI,
   "Where signing is optional, one commit brings a governing hail that adds a person who has no key, and a hail of that person that no key "
   "signs and that does not name the governing hail in after: refused. It leans on the hail that adds its sender, key or no key.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="org.coordinator", **refused("filing-named-in-after", HF))
NOBO = put(cut(OPT(), ("people", "bo")), ("retired-people", "bo"), {"since": "2026-12-09"})
r = Rec(); r.gov("g0", OPT(), by=BOTH); h = at(r); r.gov("g1", NOBO, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", "person.bo", commit=same(r))
tk("hail-of-a-sender-without-a-key-that-its-commit-takes-out", r, FI,
   "One commit brings a governing hail by which a person who has no key leaves, and a hail of that person that does not name it in after: refused.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="org.coordinator", **refused("filing-named-in-after", HF))
r = base(); h = at(r); say(r, "n1", BU, [BUILDER])
tk("filer-brings-the-hail-of-a-bot-of-another-team", r, FI, "The filer of the organisation's team brings a hail of a bot whose home is the team rust: refused.",
   G0, head=h, by="org.coordinator", **refused("filing-by", SCOPE))
r = base(); h = at(r); r.gov("g1", OWN2K, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", A, [ALEX], after=["g1"], commit=same(r))
tk("who-brings-is-asked-by-the-state-before-the-commit", r, FI,
   "One commit brings a governing hail that makes a member an owner, and a hail of that person. The filer of the organisation's team brings "
   "it. By the state before the commit that person is a member of another team, whose hails this filer does not bring: refused. By the state "
   "that the commit makes it would bring them.", {0: cp("g0"), 1: cp("g1")}, head=h, by="org.coordinator", **refused("filing-by", SCOPE))
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); profile(r, "p1", A, [ALEX])
tk("both-checkpoints-are-not-what-replay-gives", r, CK,
   "hail.toml lacks the own hail of a person, and the tree holds no file for that person's profile. The governing checkpoint is asked first: "
   "the answer names its fact.", cp("g0"), **refused("checkpoint-governance", DRIFT))
so("change-from-a-tag", "The source names a change from the id of a tag to a commit: refused, the first is no commit.", "rust@%s..%s" % (TAG, C2), **no("source-commit", KIND))
so("change-from-a-commit-that-the-reader-does-not-hold", "The source names a change from a commit which is no object that the reader holds: not judged.",
   "rust@%s..%s" % (LOST, C2), verdict="not-judged", code=GONE)
so("change-over-two-steps", "The source names a change from a commit to the child of its child: allowed, the first is an ancestor of the second.",
   "rust@%s..%s" % (C1, C5))
so("change-of-a-file-against-the-order-of-the-commits", "The source names the change of one file from a commit to its parent: refused, as for the change of a whole tree.",
   "rust:src/lib.rs@%s..%s" % (C2, C1), **no("source-ancestry", ANC))
# ---------------------------------------------------------------------------------------------
# What a hail of a filing names (define.filing-names): revision 4's lines 159 and 252, held at the door
# ---------------------------------------------------------------------------------------------
FN = "define.filing-names"
r = base(); h = at(r); say(r, "n1", A, [ALEX], after=[])
tk("hail-of-a-filing-that-names-none-in-after", r, FI,
   "A member brings a hail of their own whose after is the word none: refused. That word stands in the after of the first hail of a record "
   "alone. Replay would let the hail stand.", G0, head=h, by="person.alex", **refused("filing-names", HF))
r = base(); say(r, "n0", M, [ROOT]); unfiled(r, "n0"); h = at(r); say(r, "n1", A, [ALEX], after=["g0", "n0"])
tk("hail-of-a-filing-whose-after-names-no-file", r, FI,
   "A member brings a hail whose after names the first hail and a hail that the record does not hold: refused.", G0, head=h, by="person.alex",
   **refused("filing-names", HF))
r = base(); say(r, "n0", M, [ROOT]); unfiled(r, "n0"); h = at(r); say(r, "n1", A, [ALEX], marker="WILCO", re=("n0",))
tk("hail-of-a-filing-whose-re-names-no-file", r, FI,
   "A member brings a WILCO that names in re a hail which the record does not hold: refused. In replay such a receipt stands and claims "
   "nothing; a filing does not bring it.", G0, head=h, by="person.alex", **refused("filing-names", HF))
r = base(); h = at(r); say(r, "n1", A, [ALEX], marker="WILCO", re=("%s %s" % (r.hails["g0"]["id"], "ab" * 32),))
tk("hail-of-a-filing-whose-re-names-a-file-by-another-hash", r, FI,
   "A member brings a WILCO that names in re the id of the first hail and another hash than that of its file: refused. A reference names a "
   "file by both.", G0, head=h, by="person.alex", **refused("filing-names", HF))
r = base(); profile(r, "p0", A, [ALEX]); unfiled(r, "p0"); h = at(r); profile(r, "p1", A, [ALEX], sup="p0")
tk("profile-of-a-filing-that-supersedes-no-file", r, FI,
   "A member brings a PROFILE that names in supersedes a hail which the record does not hold: refused.", G0, head=h, by="person.alex",
   **refused("filing-names", HF))
r = base(); opens(r, "m0", M, team="rust", by=[ROOT]); unfiled(r, "m0"); h = at(r); say(r, "n1", A, [ALEX], matter="m0")
tk("hail-of-a-filing-whose-matter-is-no-file", r, FI,
   "A member brings a hail that names as its matter a hail which the record does not hold: refused. In replay it would be void for a matter "
   "that is not there, and may land; a hail whose matter names no file at all does not.", G0, head=h, by="person.alex", **refused("filing-names", HF))
r = base(); opens(r, "m0", M, team="rust", by=[ROOT]); unfiled(r, "m0"); h = at(r); say(r, "n1", A, [ALEX], matter="%s/%s" % (RID(r), r.ref("m0")))
tk("hail-of-a-filing-whose-matter-in-the-long-form-is-no-file", r, FI,
   "The same, with the matter written with the id of this record before its reference: it is read as a matter of this record, and no file "
   "of the record is named: refused.", G0, head=h, by="person.alex", **refused("filing-names", HF))
r = base(); say(r, "n1", A, [ALEX]); redaction(r, "x1", "n1"); unfiled(r, "n1"); tomb(r, "t1", "n1", "x1"); r.commits = [r.commits[0], r.commits[2], r.commits[1]]
h = at(r); say(r, "n2", A, [ALEX], after=["g0", "n1"])
tk("hail-of-a-filing-that-names-a-tombstone-by-the-hash-it-states", r, FN,
   "After an erasure the record holds the tombstone of a hail and its REDACTION. A member brings a hail whose after names the redacted hail by "
   "its id and its old hash, which the tombstone states: allowed.", G0, head=h, by="person.alex")
r = base(); h = at(r); say(r, "n1", A, [ALEX], matter="%s/%s" % ("ab" * 32, r.ref("g0")))
tk("hail-of-a-filing-with-a-matter-of-another-record", r, FN,
   "A member brings a hail whose matter is written with the id of another record before its reference: allowed. Of a matter of another "
   "record nothing is asked.", G0, head=h, by="person.alex")
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); say(r, "n1", A, [ALEX], matter="%s/%s" % (RID(r), r.ref("m1")), after=["g0", "m1"])
tk("hail-of-a-filing-with-its-matter-in-the-long-form", r, FN,
   "A member brings a hail whose matter is a matter of this record, written with the id of this record before its reference: allowed, the "
   "reference names the hail that opened the matter.", G0, head=h, by="person.alex")
# ---------------------------------------------------------------------------------------------
# Round 2: what the first review of this area found at the door (F1, F2, F4, F5; M1, M2)
# ---------------------------------------------------------------------------------------------
# ---- F1: a matter named in its long form, and the parent and the served matter of a matter ----
r = base(); h = at(r); opens(r, "m1", M, team="rust", by=[ROOT]); of(r, "n1", M, RID(r) + "/" + r.ref("m1"), by=[ROOT], after=["g0"], commit=same(r))
tk("hail-of-a-matter-in-its-long-form-that-its-commit-opens", r, FI,
   "One commit brings a hail that opens a matter, and a hail of that matter which names it in its long form, the id of this record before the "
   "reference, and does not name the opening in after. It is the same matter by either form: refused.", G0, head=h, by="person.morgan",
   **refused("filing-named-in-after", HF))
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); of(r, "n1", M, "m1", by=[ROOT], title="The first lane")
of(r, "n2", M, RID(r) + "/" + r.ref("m1"), by=[ROOT], title="The second lane", after=["m1"], commit=same(r))
tk("two-changes-of-one-matter-one-of-them-in-its-long-form", r, FI,
   "One commit brings two hails that each give one matter a new title; one names the matter by its reference and the other in its long form, "
   "and neither names the other in after. Both change one matter: refused.", G0, head=h, by="person.morgan", **refused("filing-named-in-after", HF))
r = base(); h = at(r); opens(r, "m1", M, team="rust", by=[ROOT]); opens(r, "m2", M, title="A lane under it", parent="m1", team="rust", by=[ROOT], after=["g0"], commit=same(r))
tk("matter-whose-parent-its-commit-opens", r, FI,
   "One commit brings a hail that opens a matter, and a hail that opens a second matter with the first as its parent and does not name the "
   "first in after. Whether the parent is known where the second lands would hang on the bytes of two paths: refused.", G0, head=h, by="person.morgan",
   **refused("filing-named-in-after", HF))
r = base(); h = at(r); opens(r, "m1", M, team="rust", by=[ROOT]); opens(r, "m2", M, title="A lane beside it", serves=["m1"], team="rust", by=[ROOT], after=["g0"], commit=same(r))
tk("matter-that-serves-a-matter-its-commit-opens", r, FI,
   "The same, and the second matter serves the first instead of lying under it: refused.", G0, head=h, by="person.morgan", **refused("filing-named-in-after", HF))
r = base(); h = at(r); opens(r, "m1", M, team="rust", by=[ROOT]); opens(r, "m2", M, title="A lane under it", parent="m1", team="rust", by=[ROOT], commit=same(r))
tk("matter-that-names-the-opening-of-its-parent", r, FI, "The same two hails, and the second names the first in after: allowed.", G0, head=h, by="person.morgan")
r = base(); h = at(r); opens(r, "m1", M, mname="lane", team="rust", by=[ROOT]); opens(r, "m2", M, title="Another lane", mname="lane", team="rust", by=[ROOT], after=["g0"], commit=same(r))
tk("two-hails-that-open-a-matter-of-one-name", r, FI,
   "One commit brings two hails that each open a matter of the same name, and neither names the other in after. The one that lands second is "
   "void, and which that is would hang on the bytes of two paths: refused. My second model of the order of two paths found this kind.", G0, head=h,
   by="person.morgan", **refused("filing-named-in-after", HF))
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); redaction(r, "x1", "m1"); of(r, "n1", M, "m1", by=[ROOT], after=["m1"], commit=same(r))
tk("hail-of-a-matter-beside-a-redaction-of-its-opening", r, FI,
   "One commit brings a REDACTION that takes the hail which opened a matter, and a hail of that matter which does not name the REDACTION in "
   "after. With the REDACTION the matter is gone where the hail lands, and the after lines of the hail do not say so: refused. Every other "
   "hail of a commit leans on a REDACTION of that commit. My second model of the order of two paths found this kind.", G0, head=h, by="person.morgan",
   **refused("filing-named-in-after", HF))
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); redaction(r, "x1", "m1"); of(r, "n1", M, "m1", by=[ROOT], after=["m1", "x1"], commit=same(r))
tk("hail-that-names-the-redaction-of-its-commit", r, FI,
   "The same two hails, and the second names the REDACTION in after. It is void by a rule of matters, for its matter is gone, and such a "
   "hail may land: allowed.", G0, head=h, by="person.morgan")
# ---- M1: a reference names a file that landed before the hail ----
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r)
say(r, "n1", M, [ROOT], keys=[("matter-name", "m9"), ("matter-title", "A lane under nothing"), ("matter-team", "rust"), ("matter-parent", "20261209T1159Z-person.alex-zzzzzz " + "ab" * 32)], after=["g0"])
tk("matter-whose-parent-is-no-file", r, FN,
   "A hail opens a matter and names as its parent a reference that no file of the record holds: refused. A filing brings no hail with a "
   "reference to nothing, in the line of a parent as in the line of a matter.", G0, head=h, by="person.morgan", **refused("filing-names", HF))
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r)
say(r, "n1", M, [ROOT], keys=[("matter-name", "m9"), ("matter-title", "A lane beside nothing"), ("matter-team", "rust"), ("matter-serves", "20261209T1159Z-person.zoe-zzzzzz " + "ab" * 32)], after=["g0"])
tk("matter-that-serves-what-is-no-file", r, FN, "The same, in the line of a matter that it serves: refused.", G0, head=h, by="person.morgan", **refused("filing-names", HF))
r = base(); h = at(r); say(r, "n2", A, [ALEX], at=30)
say(r, "n1", A, [ALEX], re=("n2",), after=["g0"], commit=same(r), at=20)
tk("hail-that-answers-a-hail-landing-after-it-in-its-commit", r, FN,
   "One commit brings two hails. The first by the order of the paths answers the second: its line re names a file that has not landed where it "
   "lands. Every reference of a hail names a file that landed before the hail: refused.", G0, head=h, by="person.alex", **refused("filing-names", HF))
# ---- F5: every other hail of a commit leans on a governing hail of that commit; the namespaces of a key ----
r = base(); h = at(r); r.gov("g1", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", M, [ROOT], after=["g0"], commit=same(r))
tk("hail-beside-a-governing-hail-of-its-commit", r, FI,
   "One commit brings a governing hail that gives the record another name and changes nothing else, and a hail of the same owner that does not "
   "name it in after. What every hail finds is read off the governing state, and which state this hail finds would hang on the bytes of two "
   "paths: refused, whatever the governing hail changes.", {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan", **refused("filing-named-in-after", HF))
r = base(); h = at(r); r.gov("g1", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", M, [ROOT], after=["g0", "g1"], commit=same(r))
tk("hail-that-names-the-governing-hail-of-its-commit", r, FI, "The same two hails, and the second names the governing hail in after: allowed.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan")
r = base(); h = at(r); r.gov("g1", WITHDOCS, sup="g0", after=["g0"], by=[ROOT]); cites(r, "n1", "docs@" + C1, after=["g0"], commit=same(r))
tk("hail-that-cites-a-repository-which-its-commit-lists", r, FI,
   "One commit brings a governing hail that lists a repository, and a member's hail that cites a commit of that repository and does not name "
   "the governing hail in after: refused.", {0: cp("g0"), 1: cp("g1")}, head=h, by="org.coordinator", **refused("filing-named-in-after", HF))
NARROW = {"keys": {"laptop": kd(ALEX2, (G,))}}
r = base(); r.own("s1", "alex", NARROW, after=["g0"], by=[ALEX, ALEX2]); h = at(r)
r.own("s2", "alex", S1, sup="s1", after=["s1"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["g0"], commit=same(r))
tk("hail-signed-in-a-namespace-that-an-own-hail-of-its-commit-gives-the-key", r, FI,
   "A person's second key signs governing hails alone. One commit brings an own hail that lets that key sign every hail, and a hail signed "
   "with it that does not name the own hail in after. The key is the same key before and after; what it may sign is not: refused.",
   {0: cp("g0", {"alex": "s1"}), 1: cp("g0", {"alex": "s2"})}, head=h, by="person.alex", **refused("filing-named-in-after", HF))
# ---- F2: the tombstone that a filing puts in place states the after lines of its hail ----
r = base(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r); later(r, "n0", tomb_stating(r, "n0", "x1", ["none"]))
tk("tombstone-that-states-other-after-lines-than-its-hail", r, FI,
   "The REDACTION stands in the record. A commit changes the file of the hail into a file of the form tombstone with the id, the hash and the "
   "REDACTION right and the word none in after, where the hail names the first hail. It is not the tombstone of that hail: refused. Kept "
   "through an erasure it would make its own REDACTION void.", G0, head=h, by="person.morgan", **refused("filing-adds", MUT))
# ---- F4: a team's filer and an owner's hail; who brings a commit that brings no hail ----
OWNERTEAM = put(O(), ("people", "morgan", "teams"), ["rust"])
r = Rec(); r.gov("g0", OWNERTEAM, by=BOTH); h = at(r); say(r, "n1", M, [ROOT])
tk("filer-of-a-team-brings-the-hail-of-an-owner-who-lists-that-team", r, FI,
   "The owner lists the team rust among their teams. The filer of that team brings a hail of the owner: refused. A team's filer brings the "
   "hails of the members of its team; an owner's hails are brought by the owner or by a filer of the organisation's team.", G0, head=h,
   by="rust.planner", **refused("filing-by", SCOPE))
tk("filer-of-the-organisations-team-brings-the-hail-of-an-owner-who-lists-a-team", r, FI, "The filer of the organisation's team brings the same commit: allowed.",
   G0, head=h, by="org.coordinator")
r = base(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r); later(r, "n0", tomb_bytes(r, "n0", "x1"))
tk("tombstone-brought-by-a-bot-that-is-no-filer", r, FI,
   "The REDACTION stands. A bot that holds no right to file brings a commit that changes the file of the hail into its tombstone and brings "
   "no hail: refused. A commit that brings no hail is brought by an owner or by a filer of the organisation's team.", G0, head=h, by="rust.builder",
   **refused("filing-by", SCOPE))
tk("tombstone-brought-by-the-filer-of-a-team", r, FI, "The filer of the team of the hail's sender brings the same commit: refused, it is no filer of the organisation's team.",
   G0, head=h, by="rust.planner", **refused("filing-by", SCOPE))
tk("tombstone-brought-by-a-member", r, FI, "The member whose hail was redacted brings the same commit: refused, a member is no owner.", G0, head=h, by="person.alex",
   **refused("filing-by", SCOPE))
tk("tombstone-brought-by-the-filer-of-the-organisations-team", r, FI, "The filer of the organisation's team brings the same commit: allowed.", G0, head=h,
   by="org.coordinator")
r = base(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); h = at(r); say(r, "n1", A, [ALEX]); later(r, "n0", tomb_bytes(r, "n0", "x1"), commit=same(r))
tk("member-brings-a-hail-of-their-own-and-a-tombstone", r, FI,
   "A member brings one commit with a hail of their own, which they may bring, and the change of their redacted hail into its tombstone: "
   "refused. A commit that changes a path under events is brought by an owner or by a filer of the organisation's team, whatever else it brings.",
   G0, head=h, by="person.alex", **refused("filing-by", SCOPE))
r = base(); profile(r, "p1", A, [ALEX], body=shows(PNG)); h = at(r); r.commits.append([])
tk("picture-brought-by-a-bot-that-is-no-filer", r, FI,
   "The record holds a member's profile that names a picture. A bot that holds no right to file brings the picture and nothing else: "
   "refused. A picture is brought by a holder who may bring the hails of the sender of the profile that names it.", {1: WITHPIC}, head=h, by="rust.builder",
   extra={2: [("adds", pic(PNG), PNG)]}, **refused("filing-by", SCOPE))
tk("picture-brought-by-the-filer-of-its-senders-team", r, FI, "The filer of the member's team brings the same commit: allowed, it brings that member's hails.",
   {1: WITHPIC}, head=h, by="rust.planner", extra={2: [("adds", pic(PNG), PNG)]})
tk("picture-brought-by-the-filer-of-another-team", r, FI,
   "The filer of the organisation's team brings the same commit: refused, it does not bring the hails of a member of the team rust.", {1: WITHPIC}, head=h,
   by="org.coordinator", extra={2: [("adds", pic(PNG), PNG)]}, **refused("filing-by", SCOPE))
# ---- M2: the profile that names a picture stands ----
r = base(); profile(r, "p1", A, [ALEX], subject="rust", body=shows(PNG)); h = at(r); r.commits.append([])
tk("picture-that-a-void-profile-names", r, FI,
   "The record holds a profile of a team that a member sent: it is void, for an owner writes the profile of a team. It names a picture. A "
   "later commit brings that picture: refused. A profile that does not stand names no picture that a filing may bring.", G0, head=h, by="person.alex",
   extra={2: [("adds", pic(PNG), PNG)]}, **refused("filing-pictures", ASSET))
# ---- round 2: what the first review named as untested, where the entries say the answer ----
so("change-from-a-commit-that-the-reader-does-not-hold-to-a-tag",
   "The source names a change from a commit which is no object that the reader holds to the id of a tag. Of the first nothing can be asked; "
   "the second is no commit, and that can be shown: refused. A source that breaks a fact refuses, whatever of it could not be asked.",
   "rust@%s..%s" % (LOST, TAG), **no("source-commit", KIND))
r = media(); say(r, "n0", A, [ALEX]); cites(r, "n1", "hail:" + r.ref("n0"), after=["g0", "n0"], commit=same(r))
tk("source-that-is-a-hail-of-its-own-commit-landing-before-it", r, SO,
   "One commit brings two hails, and the second names the first as a source and in after. The first landed before it: allowed.", {0: cp("g0")}, sources="n1",
   repos=[rust()])
r = media(); say(r, "n0", A, [ALEX], at=30); cites(r, "n1", "hail:" + r.ref("n0"), after=["g0"], commit=same(r), at=20)
tk("source-that-is-a-hail-of-its-own-commit-landing-after-it", r, SO,
   "One commit brings two hails, and the one whose path comes first names the other as a source. A source of the form hail names a file that "
   "landed before the hail: refused.", {0: cp("g0")}, sources="n1", repos=[rust()], **no("source-hail", SHASH))
# ---- round 2: the personal record and the channel (who brings a commit; the checkpoints; the sources) ----
r = Rec(); r.gov("g0", P()); h = at(r); say(r, "n1", M, to="morgan.helper")
tk("owner-of-a-personal-record-brings-their-own-hail", r, FI, "In a personal record the owner brings a hail that the owner sends: allowed.", G0, head=h,
   by="person.morgan")
tk("bot-of-a-personal-record-brings-the-hail-of-its-owner", r, FI,
   "In a personal record the owner's bot brings a hail of the owner: refused, a bot brings what it sends.", G0, head=h, by="morgan.helper",
   **refused("filing-by", SCOPE))
tk("person-that-a-personal-record-does-not-name-brings-the-hail-of-its-owner", r, FI,
   "A person whom the governing state of a personal record does not name brings a hail of the owner: refused.", G0, head=h, by="person.alex",
   **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", P()); h = at(r); say(r, "n1", MH, to="person.morgan")
tk("bot-of-a-personal-record-brings-its-own-hail", r, FI, "In a personal record a bot brings a hail that it sends: allowed.", G0, head=h, by="morgan.helper")
tk("owner-of-a-personal-record-brings-the-hail-of-their-bot", r, FI, "In a personal record the owner brings a hail of the bot that answers to them: allowed.",
   G0, head=h, by="person.morgan")
r = Rec(); r.gov("g0", PON(), by=BOTH); say(r, "n0", MH, [HELPER], to="person.morgan"); redaction(r, "x1", "n0"); h = at(r); later(r, "n0", tomb_bytes(r, "n0", "x1"))
tk("tombstone-in-a-personal-record-brought-by-its-owner", r, FI,
   "A personal record names root keys, and its root holder has redacted a hail of the owner's bot. The owner brings a commit that changes the "
   "file of that hail into its tombstone and brings no hail: allowed.", G0, head=h, by="person.morgan")
tk("tombstone-in-a-personal-record-brought-by-the-bot-whose-hail-it-was", r, FI,
   "The bot whose hail was redacted brings the same commit: refused. A bot brings the hails that it sends; a commit that changes a path under "
   "events is brought by an owner.", G0, head=h, by="morgan.helper", **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", C(), frm=AN); say(r, "n1", PL, to="person.bob"); h = at(r); r.commits.append([])
LINK = {1: {"profiles/people/zoe.toml": ("link",)}, 2: {"profiles/people/zoe.toml": None}}
tk("link-under-profiles-of-a-channel-taken-away-by-its-host", r, FI,
   "The tree of a channel holds a link under profiles, which no guard let in. The host brings a commit that takes it away and brings nothing "
   "else: allowed. A channel has no owner; its host brings a commit that brings no hail and no picture.", {1: cp("g0")}, head=h, by="person.ana", drift=LINK)
tk("link-under-profiles-of-a-channel-taken-away-by-a-member", r, FI, "A member of the channel brings the same commit: refused, a member is no host.",
   {1: cp("g0")}, head=h, by="person.bob", drift=LINK, **refused("filing-by", SCOPE))
tk("link-under-profiles-of-a-channel-taken-away-by-a-bot", r, FI,
   "The bot of that member brings the same commit: refused. In a channel a bot brings the hails that it sends and nothing else.", {1: cp("g0")}, head=h,
   by="rust.planner", drift=LINK, **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", P()); say(r, "n1", M, to="morgan.helper"); profile(r, "p1", M, [])
tk("checkpoints-of-a-personal-record", r, CK,
   "A personal record: its governing hail, a hail of the owner and the owner's profile. hail.toml holds the body of the governing hail, byte for "
   "byte, and under profiles lies the body of the profile: allowed.", cp("g0", {}, {"person.morgan": "p1"}))
tk("checkpoint-of-a-personal-record-with-a-line-more", r, CK, "The same record. hail.toml holds one line more than the body of the governing hail: refused.",
   cp("g0", {}, {"person.morgan": "p1"}), drift={2: {"hail.toml": body(r, "g0") + b"# kept by hand\n"}}, **refused("checkpoint-governance", DRIFT))
tk("checkpoint-of-a-personal-record-without-its-profile", r, CK, "The same record. The tree holds no file for the profile of the owner: refused.", cp("g0"),
   **refused("checkpoint-profiles", DRIFT))
r = Rec(); r.gov("g0", C(), frm=AN); say(r, "n1", PL, to="person.bob"); profile(r, "p1", AN, [])
tk("checkpoints-of-a-channel", r, CK,
   "A channel: its governing hail, a hail of a member's bot and the profile of the host. hail.toml holds the body of the governing hail, byte "
   "for byte, and under profiles lies the body of the profile: allowed.", cp("g0", {}, {"person.ana": "p1"}))
tk("checkpoint-of-a-channel-without-the-profile-of-its-host", r, CK, "The same channel. The tree holds no file for the profile of the host: refused.", cp("g0"),
   **refused("checkpoint-profiles", DRIFT))
PRUST = put(P(), ("repositories",), {"rust": mb.ORG["repositories"]["rust"]})
r = Rec(); r.gov("g0", PRUST); say(r, "n1", M, to="morgan.helper", src=["rust@" + C1, "rust:src/lib.rs@%s sha256 %s" % (C1, HEX(LIB1))], body=["See [src#1], [src#2]."])
tk("sources-in-a-personal-record", r, SO,
   "A personal record lists a repository. A hail of its owner names a commit of it and a file at that commit by its hash, and the reader holds "
   "both: allowed.", {0: cp("g0")}, sources="n1", repos=[rust()])
r = Rec(); r.gov("g0", P()); say(r, "n1", M, to="morgan.helper", src=["rust@" + C1], body=["See [src#1]."])
tk("source-in-a-personal-record-that-lists-no-repository", r, SO, "A personal record lists no repository, and a hail of its owner names a commit of one: refused.",
   {0: cp("g0")}, sources="n1", repos=[rust()], **no("source-listed", REPO))
# ---- round 2: three things that the first review named as untried; the entries decide each ----
so("change-of-a-file-between-a-commit-and-itself", "The source names the change of one file from a commit to the same commit. The first is the second, and "
   "the path is a regular file in its tree: allowed.", "rust:src/lib.rs@%s..%s" % (C1, C1))
so("change-of-a-link-between-a-commit-and-itself", "The same, and the path is a link in the tree of that commit: refused.", "rust:bin/tool@%s..%s" % (C1, C1),
   **no("source-change-path", CPATH))
WIN, CR = "fn main() {\r\n    run();\r\n}\r\n", "one\rtwo\nthree\n"
CRS = lambda: [Held("rust").tree("t1", {"src/win.rs": WIN, "notes/cr.txt": CR}).commit(C1, "t1")]
so("word-on-a-line-that-ends-with-a-carriage-return-and-a-line-feed",
   "Every line of the file ends with a carriage return and a line feed. The source names line 2 with a word that stands in it. A line ends with a "
   "line feed, and the carriage return before it is a byte of the line like any other: allowed.", "rust:src/win.rs@%s:2-2 run();" % C1, repos=CRS())
so("carriage-return-alone-ends-no-line",
   "The file holds a carriage return without a line feed between two words, and two line feeds. It has two lines. The source names line 2 with "
   "a word of the text after the first line feed: allowed.", "rust:notes/cr.txt@%s:2-2 three" % C1, repos=CRS())
so("word-after-a-carriage-return-in-the-first-line", "The same file. The source names line 1 with the word that follows the carriage return: allowed, it "
   "stands in line 1.", "rust:notes/cr.txt@%s:1-1 two" % C1, repos=CRS())
so("line-past-the-end-of-a-file-with-a-carriage-return-alone", "The same file. The source names line 3: refused, the file has two lines.",
   "rust:notes/cr.txt@%s:3-3" % C1, repos=CRS(), **no("source-range", REND))
MSHOWS = shows(PNG, name="Morgan")
r = base(); h = at(r)
say(r, "x1", M, [(ROOT, G)], marker="REDACTION", to="record", keys=PICRED, body=("The picture shows a person who asked for it to go.",), folder="governance")
profile(r, "p1", M, [ROOT], body=MSHOWS, commit=same(r))
tk("profile-its-picture-and-the-redaction-of-that-picture-in-one-commit", r, FI,
   "An owner brings one commit with a REDACTION that takes a picture, a profile of the owner that names that picture, and the picture. The "
   "profile lands after the REDACTION and does not name it in after: refused. Every other hail of a commit leans on its REDACTION.", G0, head=h,
   by="person.morgan", extra={1: [("adds", pic(PNG), PNG)]}, **refused("filing-named-in-after", HF))
r = base(); h = at(r)
say(r, "x1", M, [(ROOT, G)], marker="REDACTION", to="record", keys=PICRED, body=("The picture shows a person who asked for it to go.",), folder="governance")
profile(r, "p1", M, [ROOT], body=MSHOWS, after=["g0", "x1"], commit=same(r))
tk("profile-that-names-the-redaction-of-its-picture-in-one-commit-with-both", r, FI,
   "The same commit, and the profile names the REDACTION in after. The REDACTION stands in the record with this commit and takes the picture: "
   "refused, what is taken is not brought.", G0, head=h, by="person.morgan", extra={1: [("adds", pic(PNG), PNG)]}, **refused("filing-pictures", ASSET))
# ---- round 3: leaning without a list ----
r = base(); h = at(r); opens(r, "m1", M, mname="lane-alpha", team="rust", by=[ROOT], at=40)
opens(r, "m2", M, title="Another lane", mname="lane-beta", team="rust", by=[ROOT], after=["g0"], commit=same(r), at=72)
assert r.hails["m1"]["id"][-6:] == r.hails["m2"]["id"][-6:] and r.hails["m1"]["id"] != r.hails["m2"]["id"], "two ids that end alike"
tk("two-hails-that-open-matters-of-one-short-name", r, FI,
   "One commit brings two hails that open matters of different names, and the ids of the two hails end in the same six characters: the two "
   "matters would bear one short name, and the one that lands second is void. Neither names the other in after: refused.", G0, head=h,
   by="person.morgan", **refused("filing-named-in-after", HF))
r = base(); h = at(r); opens(r, "m1", M, mname="lane-alpha", team="rust", by=[ROOT], at=40)
opens(r, "m2", M, title="Another lane", mname="lane-beta", team="rust", by=[ROOT], after=["g0", "m1"], commit=same(r), at=72)
tk("matter-of-a-short-name-that-its-commit-gives-named-in-after", r, FI,
   "The same two hails, and the second names the first in after: allowed. It lands; replay makes it void, for the short name is taken.", G0, head=h,
   by="person.morgan")
UNTIL = lambda r: put(O(), ("people", "alex", "grants"), [{"act": "matter.open", "in": ["rust"], "until": r.ref("m1")}, {"act": "matter.close", "in": ["rust"]}])
def gate():
    r = base(); opens(r, "m1", M, mname="gate", team="rust", by=[ROOT]); r.gov("g1", UNTIL(r), sup="g0", after=["g0", "m1"], by=[ROOT])
    return r, at(r)
GATED = {0: cp("g0"), 2: cp("g1")}
r, h = gate(); of(r, "x1", A, "m1", status="closed", after=["g1", "m1"], by=[ALEX]); opens(r, "m2", A, title="A new lane", team="rust", by=[ALEX], after=["g1"], commit=same(r))
tk("matter-opened-by-a-grant-beside-the-hail-that-ends-the-grant", r, FI,
   "A member holds a grant to open matters until one matter is closed, and a grant to close matters. One commit brings the member's hail that "
   "closes that matter and the member's hail that opens a new one, and neither names the other in after. Whether the grant is in force where "
   "the second lands would hang on the bytes of two paths: refused.", GATED, head=h, by="person.alex", **refused("filing-named-in-after", HF))
r, h = gate(); of(r, "x1", A, "m1", status="closed", after=["g1", "m1"], by=[ALEX]); opens(r, "m2", A, title="A new lane", team="rust", by=[ALEX], after=["g1", "x1"], commit=same(r))
tk("matter-opened-by-a-grant-after-the-hail-that-ends-it-named-in-after", r, FI,
   "The same two hails, and the one that opens names the one that closes in after: allowed. It lands; replay makes it void, for the grant "
   "has ended.", GATED, head=h, by="person.alex")
r, h = gate(); opens(r, "m2", A, title="A new lane", team="rust", by=[ALEX], after=["g1"]); of(r, "x1", A, "m1", status="closed", after=["g1", "m1", "m2"], by=[ALEX], commit=same(r))
tk("matter-opened-by-a-grant-before-the-hail-that-ends-it-named-in-after", r, FI,
   "The hail that opens lands first, and the one that closes names it in after: allowed, and both stand.", GATED, head=h, by="person.alex")
def ring():
    r = base(); opens(r, "m3", M, title="Lane three", team="rust", by=[ROOT]); opens(r, "m2", M, title="Lane two", parent="m3", team="rust", by=[ROOT])
    opens(r, "m1", M, title="Lane one", team="rust", by=[ROOT]); opens(r, "m4", M, title="Lane four", parent="m1", team="rust", by=[ROOT])
    return r, at(r)
r, h = ring(); of(r, "x1", M, "m1", parent="m2", by=[ROOT]); of(r, "x2", M, "m3", parent="m4", by=[ROOT], commit=same(r))
tk("two-changes-of-parents-that-close-a-ring-together", r, FI,
   "Four matters: the second lies under the third, the fourth under the first. One commit brings a hail that puts the first under the second "
   "and a hail that puts the third under the fourth. Either alone is good; together they close a ring, and the one that lands second is void. "
   "Neither names a matter that the other changes, and neither names the other in after: refused. A hail leans on every hail of its commit "
   "that changes a matter.", G0, head=h, by="person.morgan", **refused("filing-named-in-after", HF))
r, h = ring(); of(r, "x1", M, "m1", parent="m2", by=[ROOT]); of(r, "x2", M, "m3", parent="m4", by=[ROOT], after=["m3", "x1"], commit=same(r))
tk("change-of-a-parent-that-closes-a-ring-named-in-after", r, FI,
   "The same two hails, and the second names the first in after: allowed. It lands; replay makes it void, for the ring.", G0, head=h, by="person.morgan")
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); of(r, "x1", M, "m1", status="closed", by=[ROOT]); say(r, "n1", M, [ROOT], commit=same(r))
tk("hail-beside-a-hail-that-changes-a-matter", r, FI,
   "One commit brings the owner's hail that closes a matter and a hail of the owner that names no matter, and neither names the other in "
   "after: refused. Every other hail of a commit leans on a hail that opens or changes a matter, whatever it reads.", G0, head=h, by="person.morgan",
   **refused("filing-named-in-after", HF))
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); of(r, "x1", M, "m1", status="closed", by=[ROOT]); say(r, "n1", M, [ROOT], commit=same(r), after=["g0", "x1"])
tk("hail-that-names-the-change-of-a-matter-in-its-commit", r, FI, "The same two hails, and the second names the first in after: allowed.", G0, head=h,
   by="person.morgan")
r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); h = at(r); say(r, "n1", M, [ROOT]); say(r, "n2", M, [ROOT], matter="m1", commit=same(r), after=["m1"])
tk("two-hails-of-one-commit-that-change-nothing", r, FI,
   "One commit brings two hails of the owner: one names no matter, one is of a matter and changes nothing of it. Neither is a governing hail, "
   "an own hail, a REDACTION or a hail that opens or changes a matter: neither leans on the other, and neither names the other: allowed.", G0, head=h,
   by="person.morgan")
def beside(change):
    r = base(); opens(r, "m1", M, team="rust", by=[ROOT]); opens(r, "m0", M, title="A lane beside it", team="rust", by=[ROOT]); h = at(r)
    change(r); say(r, "n1", M, [ROOT], commit=same(r))
    return r, h
for word, what, change in (
        ("another-title", "gives a matter another title", lambda r: of(r, "x1", M, "m1", title="The lane, again", by=[ROOT])),
        ("another-name", "gives a matter another name", lambda r: of(r, "x1", M, "m1", mname="lane-two", by=[ROOT])),
        ("a-parent", "puts a matter under another", lambda r: of(r, "x1", M, "m1", parent="m0", after=["m1", "m0"], by=[ROOT])),
        ("a-matter-it-serves", "says that a matter serves another", lambda r: of(r, "x1", M, "m1", serves=["m0"], after=["m1", "m0"], by=[ROOT])),
        ("a-tag", "gives a matter a tag", lambda r: of(r, "x1", M, "m1", tags=["urgent"], by=[ROOT]))):
    r, h = beside(change)
    tk("hail-beside-a-hail-that-gives-a-matter-" + word, r, FI,
       "One commit brings a hail of the owner that %s and changes nothing else, and a hail of the owner that names no matter. Neither names the "
       "other in after: refused. A hail that carries one key of a matter changes that matter." % what, G0, head=h, by="person.morgan",
       **refused("filing-named-in-after", HF))
r, h = beside(lambda r: of(r, "x1", M, "m1", team="org", by=[ROOT]))
tk("hail-beside-a-hail-that-carries-the-team-of-a-matter-alone", r, FI,
   "One commit brings a hail of the owner that names a matter and carries matter-team and no other key of a matter, and a hail of the owner "
   "that names no matter. A matter keeps the team it was opened for, and replay makes the first hail void for its shape. Neither names the other "
   "in after: refused all the same. The check of a filing asks which keys a hail carries, not what replay makes of the hail.", G0, head=h,
   by="person.morgan", **refused("filing-named-in-after", HF))
# ---- round 3: classes of input that no case held (the second review's step 9) ----
CM = "6" * 40
MERGED = lambda: [Held("rust").tree("t1", T1).tree("t2", T2).commit(C1, "t1").commit(C2, "t2", [C1]).commit(C4, "t1").commit(CM, "t2", [C4, C2]).commit(C5, "t2", [C2])]
so("change-from-a-commit-reached-by-the-second-parent", "The second commit has two parents, and the first commit is an ancestor of it by the "
   "second of them alone: allowed. An ancestor is one by the parents that the commits themselves name, each of them.", "rust@%s..%s" % (C1, CM), repos=MERGED())
so("change-from-a-commit-reached-by-the-first-parent", "The same commit of two parents, and the first commit is its first parent: allowed.",
   "rust@%s..%s" % (C4, CM), repos=MERGED())
so("change-from-a-commit-that-neither-parent-reaches", "The same commit of two parents. The first commit is a child of one of its ancestors and is "
   "reached by neither parent: refused.", "rust@%s..%s" % (C5, CM), repos=MERGED(), **no("source-ancestry", ANC))
so("hash-of-a-file-that-holds-no-byte", "The source names a file that holds no byte, by the SHA-256 of no bytes: allowed.",
   "rust:empty.txt@%s sha256 %s" % (C1, HEX("")))
so("another-hash-for-a-file-that-holds-no-byte", "The source names a file that holds no byte, by the hash of one line feed: refused.",
   "rust:empty.txt@%s sha256 %s" % (C1, HEX("\n")), **no("source-hash", SHASH))
APFEL = chr(196) + "pfel"
UMLAUT = lambda: [Held("rust").tree("t1", {"notes/obst.txt": "Gr" + chr(252) + chr(223) + "e\n" + APFEL + " und Birnen\n"}).commit(C1, "t1")]
so("word-of-more-than-one-byte-a-letter-on-its-line", "The file holds letters of two bytes each. The source names line 2 with a word that begins with "
   "such a letter and stands in that line: allowed. Lines and words are bytes; a letter of two bytes is two of them.",
   "rust:notes/obst.txt@%s:2-2 %s" % (C1, APFEL), repos=UMLAUT())
so("word-of-more-than-one-byte-a-letter-on-another-line", "The same file. The source names line 1 with that word, which stands in line 2: refused.",
   "rust:notes/obst.txt@%s:1-1 %s" % (C1, APFEL), repos=UMLAUT(), **no("source-label", SLABEL))
r = media(); say(r, "n0", A, [ALEX]); redaction(r, "x1", "n0"); cites(r, "n1", "hail:" + r.ref("n0"), after=["g0", "x1"])
tk("source-that-is-a-redacted-hail-whose-file-lies-there", r, SO,
   "A hail was redacted, and its file still holds its bytes: no commit has put the tombstone in its place. A later hail names it as a "
   "source, by the hash of those bytes: allowed. A source of the form hail names a file of the record; what that file is worth is not asked.",
   {0: cp("g0")}, sources="n1", repos=[rust()])
r = media(); say(r, "n0", A, []); cites(r, "n1", "hail:" + r.ref("n0"), after=["g0", "n0"])
tk("source-that-is-a-void-hail", r, SO,
   "A member's hail carries no signature where signing is enforced: it is void. A later hail names it as a source: allowed, it is a file of "
   "the record that landed before.", {0: cp("g0")}, sources="n1", repos=[rust()])
r = Rec(); r.gov("g0", C(), frm=AN); say(r, "n1", AN, to="person.bob", src=["rust@" + C1], body=["See [src#1]."])
tk("source-in-a-channel-that-lists-no-repository", r, SO, "A channel lists no repository, and a hail of its host names a commit of one: refused.",
   {0: cp("g0")}, sources="n1", repos=[rust()], **no("source-listed", REPO))
r = Rec(); r.gov("g0", C(), frm=AN); say(r, "n0", AN, to="person.bob"); say(r, "n1", AN, to="person.bob", src=["hail:" + r.ref("n0")], body=["See [src#1]."], after=["g0", "n0"])
tk("source-in-a-channel-that-is-a-hail-of-the-channel", r, SO, "In a channel a hail of the host names an earlier hail of the channel as a source: allowed.",
   {0: cp("g0")}, sources="n1", repos=[])
r = Rec(); r.gov("g0", P()); profile(r, "p1", M, [], body=shows(PNG, name="Morgan")); h = at(r); r.commits.append([])
PPIC = {1: cp("g0", {}, {"person.morgan": "p1"})}
tk("picture-in-a-personal-record-brought-by-its-owner", r, FI,
   "In a personal record the owner's profile names a picture, and the owner brings the picture: allowed.", PPIC, head=h, by="person.morgan",
   extra={2: [("adds", pic(PNG), PNG)]})
tk("picture-in-a-personal-record-brought-by-the-owners-bot", r, FI,
   "The owner's bot brings the same commit: refused. A picture is brought by a holder who may bring the hails of the sender of the profile "
   "that names it, and a bot brings what it sends.", PPIC, head=h, by="morgan.helper", extra={2: [("adds", pic(PNG), PNG)]}, **refused("filing-by", SCOPE))
r = Rec(); r.gov("g0", P()); h = at(r); r.gov("g1", named(P(), "Morgan's own"), sup="g0", after=["g0"]); say(r, "n1", M, to="morgan.helper", commit=same(r))
tk("hail-beside-a-governing-hail-in-a-personal-record", r, FI,
   "In a personal record one commit brings the owner's governing hail and a hail of the owner that does not name it in after: refused.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan", **refused("filing-named-in-after", HF))
r = Rec(); r.gov("g0", P()); h = at(r); r.gov("g1", named(P(), "Morgan's own"), sup="g0", after=["g0"]); say(r, "n1", M, to="morgan.helper", commit=same(r), after=["g0", "g1"])
tk("hail-that-names-the-governing-hail-of-its-commit-in-a-personal-record", r, FI, "The same two hails, and the second names the governing hail in after: allowed.",
   {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan")
r = Rec(); r.gov("g0", C(), frm=AN); h = at(r); opens(r, "m1", AN, to="person.bob"); say(r, "n1", AN, to="person.bob", commit=same(r))
tk("hail-beside-the-opening-of-a-matter-in-a-channel", r, FI,
   "In a channel one commit brings the host's hail that opens a matter and a hail of the host that does not name it in after: refused.", G0, head=h,
   by="person.ana", **refused("filing-named-in-after", HF))
r = Rec(); r.gov("g0", C(), frm=AN); h = at(r); opens(r, "m1", AN, to="person.bob"); say(r, "n1", AN, to="person.bob", commit=same(r), after=["g0", "m1"])
tk("hail-that-names-the-opening-of-a-matter-of-its-commit-in-a-channel", r, FI, "The same two hails, and the second names the first in after: allowed.", G0,
   head=h, by="person.ana")
r = base(); h = at(r); say(r, "n1", A, [ALEX]); profile(r, "p1", A, [ALEX], body=shows(PNG), after=["g0", "n1"]); r.commits.append([])
tk("filing-of-three-commits-a-hail-a-profile-and-its-picture", r, FI,
   "A filing of three commits by a member: a hail, then a profile that names a picture, then the picture. Each commit is held to the record "
   "with the commits before it: the profile of the second stands where the third brings the picture: allowed.",
   {0: cp("g0"), 2: cp("g0", {}, {"person.alex": "p1"})}, head=h, by="person.alex", extra={3: [("adds", pic(PNG), PNG)]})
def deeper(month_path):
    r = base(); h = at(r); say(r, "n0", M, [ROOT]); r.gov("g1", MONTHLY, sup="g0", after=["g0", "n0"], by=[ROOT]); say(r, "n1", M, [ROOT], after=["g1"])
    if month_path:
        r.hails["n1"]["path"] = month(r.hails["n1"]["path"])
    return r, h
r, h = deeper(True)
tk("filing-of-three-commits-whose-second-changes-the-depth-of-dates", r, FI,
   "A filing of three commits by the owner: a hail, then a governing hail that sets the depth of dates to the month, then a hail that lies at "
   "the path of the month. The third is held to the governing state as the second leaves it: allowed.", {0: cp("g0"), 2: cp("g1")}, head=h,
   by="person.morgan")
r, h = deeper(False)
tk("filing-of-three-commits-whose-third-lies-at-the-depth-before", r, FI,
   "The same filing, and the hail of the third commit lies at the path of the day, the depth that the record had before the second commit: "
   "refused.", {0: cp("g0"), 2: cp("g1")}, head=h, by="person.morgan", **refused("filing-paths", PM))
r = base(); profile(r, "p1", A, [ALEX]); h = at(r); say(r, "n1", A, [ALEX])
tk("member-brings-a-hail-of-their-own-and-takes-a-link-under-profiles-away", r, FI,
   "The tree at the head holds a link under profiles, which no guard let in. A member brings one commit with a hail of their own and takes "
   "the link away: allowed. The commit brings a hail, and it changes and takes away no path under events: who may bring its hails brings it.",
   {1: cp("g0", {}, {"person.alex": "p1"})}, head=h, by="person.alex", drift={1: {"profiles/people/zoe.toml": ("link",)}, 2: {"profiles/people/zoe.toml": None}})
# ---- owed before the lock: a word in another normal form; a REDACTION and a tombstone in a channel; two tombstones in a personal
# ---- record; a STOP by a grant beside the hail that ends the grant ----
APFEL_TWO = "A" + chr(776) + "pfel"
FORMS = lambda: [Held("rust").tree("t1", {"notes/obst.txt": "Birnen\n" + APFEL_TWO + " am Baum\n" + APFEL + " im Korb\n"}).commit(C1, "t1")]
assert APFEL != APFEL_TWO and len(APFEL.encode("utf-8")) == 6 and len(APFEL_TWO.encode("utf-8")) == 7
so("word-in-another-normal-form-than-its-line", "Line 2 of the file writes the first letter of a word as a letter and a mark that joins it, two code "
   "points. The source names line 2 with that word as a hail writes it, the letter as one code point: refused. The bytes of the word stand "
   "in the line, and a letter in another normal form is other bytes. Nothing is brought to one form before the two are compared.",
   "rust:notes/obst.txt@%s:2-2 %s" % (C1, APFEL), repos=FORMS(), **no("source-label", SLABEL))
so("word-in-the-normal-form-of-its-line", "The same file. Line 3 writes that letter as one code point, as the hail does, and the source names line 3 "
   "with the word: allowed.", "rust:notes/obst.txt@%s:3-3 %s" % (C1, APFEL), repos=FORMS())
CKEY = put(put(C(), ("record", "root-keys"), [ROOT.pub]), ("record", "root-holder"), "person.ana")
r = Rec(); r.gov("g0", C(), frm=AN); say(r, "n0", PL, to="person.bob"); h = at(r); redaction(r, "x1", "n0", by=(), frm=AN)
tk("redaction-in-a-channel-that-names-no-root-keys", r, FI,
   "A channel names no root keys. Its host brings a REDACTION of a hail of a member's bot. It would be void by the rule redaction, for no "
   "root key signs it: refused.", G0, head=h, by="person.ana", **refused("filing-covered", HF))
r = Rec(); r.gov("g0", C(), frm=AN); say(r, "n0", PL, to="person.bob"); redaction(r, "x1", "n0", by=(), frm=AN); h = at(r); later(r, "n0", tomb_bytes(r, "n0", "x1"))
tk("tombstone-in-a-channel-that-names-no-root-keys", r, FI,
   "The same channel holds that REDACTION, which no guard let in; it is void. The host brings a commit that changes the file of the hail "
   "into a tombstone that names it: refused. A tombstone is put in place by a REDACTION that stands.", G0, head=h, by="person.ana",
   **refused("filing-adds", MUT))
r = Rec(); r.gov("g0", CKEY, frm=AN, by=[ROOT]); say(r, "n0", PL, to="person.bob"); h = at(r); redaction(r, "x1", "n0", frm=AN)
later(r, "n0", tomb_bytes(r, "n0", "x1"), commit=same(r))
tk("redaction-with-its-tombstone-in-a-channel-brought-by-its-host", r, FI,
   "A channel names one root key, and its host holds it. The host brings a REDACTION of a hail of a member's bot, signed with the root key, "
   "and in the same commit changes the file of that hail into its tombstone: allowed. In a channel the host brings a commit that changes a "
   "path under events.", G0, head=h, by="person.ana")
r = Rec(); r.gov("g0", CKEY, frm=AN, by=[ROOT]); say(r, "n0", PL, to="person.bob"); redaction(r, "x1", "n0", frm=AN); h = at(r); later(r, "n0", tomb_bytes(r, "n0", "x1"))
tk("tombstone-in-a-channel-brought-by-its-host", r, FI,
   "The REDACTION stands in the channel. The host brings a commit that changes the file of the hail into its tombstone and brings no hail: "
   "allowed.", G0, head=h, by="person.ana")
tk("tombstone-in-a-channel-brought-by-a-member", r, FI,
   "The member whose bot sent the hail brings the same commit: refused. A member is no host.", G0, head=h, by="person.bob", **refused("filing-by", SCOPE))
tk("tombstone-in-a-channel-brought-by-the-bot-whose-hail-it-was", r, FI,
   "The bot whose hail was redacted brings the same commit: refused. In a channel a bot brings the hails that it sends and nothing else.", G0,
   head=h, by="rust.planner", **refused("filing-by", SCOPE))
def two_gone():
    r = Rec(); r.gov("g0", PON(), by=BOTH); say(r, "n0", MH, [HELPER], to="person.morgan"); say(r, "n9", MH, [HELPER], to="person.morgan")
    redaction(r, "x1", "n0"); redaction(r, "x9", "n9")
    return r, at(r)
r, h = two_gone(); later(r, "n0", tomb_bytes(r, "n0", "x1")); later(r, "n9", tomb_bytes(r, "n9", "x9"), commit=same(r))
tk("two-tombstones-in-one-commit-of-a-personal-record", r, FI,
   "A personal record names root keys, and its root holder has redacted two hails of the owner's bot, each by a REDACTION of its own. The "
   "owner brings one commit that changes the file of each into its tombstone and brings no hail: allowed.", G0, head=h, by="person.morgan")
r, h = two_gone(); later(r, "n0", tomb_bytes(r, "n0", "x1")); later(r, "n9", tomb_bytes(r, "n9", "x9"))
tk("two-tombstones-in-two-commits-of-a-personal-record", r, FI,
   "The same two tombstones, brought by the owner in two commits, one after the other: allowed. The second commit is held to the record with "
   "the first, which holds a tombstone already.", G0, head=h, by="person.morgan")
r, h = two_gone(); later(r, "n0", tomb_bytes(r, "n0", "x9")); later(r, "n9", tomb_bytes(r, "n9", "x1"), commit=same(r))
tk("two-tombstones-in-a-personal-record-that-name-each-other-s-redaction", r, FI,
   "The owner brings one commit that changes the file of each hail into a tombstone that names the REDACTION of the other: refused. Each "
   "REDACTION stands, and neither names the hail whose tombstone names it.", G0, head=h, by="person.morgan", **refused("filing-adds", MUT))
STOPS_UNTIL = lambda r: put(O(), ("people", "alex", "grants"), [{"act": "hail.stop", "to": ["rust.*"], "until": r.ref("m1")}, {"act": "matter.close", "in": ["rust"]}])
def lane_gate():
    r = base(); opens(r, "m1", M, mname="gate", team="rust", by=[ROOT]); r.gov("g1", STOPS_UNTIL(r), sup="g0", after=["g0", "m1"], by=[ROOT])
    return r, at(r)
r, h = lane_gate(); of(r, "x1", A, "m1", status="closed", after=["g1", "m1"], by=[ALEX]); stop(r, "t1", A, "rust.builder", by=[ALEX], after=["g1"], commit=same(r))
tk("stop-by-a-grant-beside-the-hail-that-ends-the-grant", r, FI,
   "A member holds a grant to stop the bots of a team until one matter is closed, and a grant to close matters. One commit brings the "
   "member's hail that closes that matter and the member's STOP, and neither names the other in after. The STOP is of no matter and carries "
   "no key of one; whether its grant is in force where it lands would hang on the bytes of two paths: refused. Every other hail of a commit "
   "leans on a hail that changes a matter.", GATED, head=h, by="person.alex", **refused("filing-named-in-after", HF))
r, h = lane_gate(); of(r, "x1", A, "m1", status="closed", after=["g1", "m1"], by=[ALEX]); stop(r, "t1", A, "rust.builder", by=[ALEX], after=["g1", "x1"], commit=same(r))
tk("stop-by-a-grant-after-the-hail-that-ends-it-named-in-after", r, FI,
   "The same two hails, and the STOP names the hail that closes in after: allowed. It lands; replay makes it void, for the grant has ended.",
   GATED, head=h, by="person.alex")
r, h = lane_gate(); stop(r, "t1", A, "rust.builder", by=[ALEX], after=["g1"]); of(r, "x1", A, "m1", status="closed", after=["g1", "m1", "t1"], by=[ALEX], commit=same(r))
tk("stop-by-a-grant-before-the-hail-that-ends-it-named-in-after", r, FI,
   "The STOP lands first, and the hail that closes names it in after: allowed, and both stand.", GATED, head=h, by="person.alex")

# ---------------------------------------------------------------------------------------------
# Rules 2: a hail to the owner in a filing, and the move from rules-version 1 to 2 (rules-held = 2)
# ---------------------------------------------------------------------------------------------
def doc2():
    d = put(O(), ("record", "rules-version"), 2)
    d["bots"]["rust.builder"]["grants"] = d["bots"]["rust.builder"]["grants"] + [GR("hail.owner")]
    return d


def base2(doc):
    r = Rec(); r.gov("g0", doc, by=BOTH)
    return r


r = base2(doc2()); h = at(r); say(r, "n1", BU, [BUILDER], to="owner")
tk("rules-2-filing-of-a-hail-to-the-owner-from-a-bot-that-holds-the-grant", r, FI,
   "The filer of the team brings a signed hail to the owner from a builder that holds a grant of hail.owner: allowed.", G0, head=h,
   by="rust.planner", held=2)
r = base2(doc2()); h = at(r); say(r, "n1", PL, [PLANNER], to="owner")
tk("rules-2-filing-of-a-hail-to-the-owner-from-a-bot-without-the-grant", r, FI,
   "The filer brings its own signed hail to the owner; it is a lead whose organisation's principal is there, so it does not hold hail.owner. "
   "A filing does not ask who held the act of sending a hail: allowed.", G0, head=h, by="rust.planner", held=2)
r = base2(doc2()); h = at(r); r.gov("g1", O(), sup="g0", after=["g0"], by=[ROOT])
tk("rules-2-filing-that-goes-back-to-rules-version-1", r, FI,
   "The record is at rules-version 2 and the commit brings a governing hail that states 1, with the hail.toml of it. It would be void by the "
   "rule governance: refused.", {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan", held=2, **refused("filing-covered", HF))
r = base(); h = at(r); r.gov("g1", doc2(), sup="g0", after=["g0"], by=[ROOT])
tk("rules-2-filing-that-moves-a-record-to-rules-version-2", r, FI,
   "The record is at rules-version 1 and the commit brings a governing hail that states 2 and gives a builder hail.owner, with the hail.toml "
   "of it. A guard that holds rules 2 judges it: allowed.", {0: cp("g0"), 1: cp("g1")}, head=h, by="person.morgan", held=2)
