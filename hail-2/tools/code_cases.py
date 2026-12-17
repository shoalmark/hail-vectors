# The cases of what is read off a code repository. Read by make_code_cases.py after the tools and the cases of the record.
# Every expected answer is written by hand from the fourth part of rules-1.toml.
# ruff: noqa
POINTER = ".hail-record.toml"
RPT, DBR = "h-record-pointer", "h-default-branch"
ASK_R = {"check": "repository"}


def record_id(r):
    return hashlib.sha256(r.hails["g0"]["data"]).hexdigest()


def pointer(r, keys=None, rid=None, more=""):
    """The pointer file of a repository that names the record r: its id and its first root keys."""
    keys = [ROOT.pub, SPARE.pub] if keys is None else keys
    return "[governance]\nrecord = \"https://forge.example/example-org/org-record\"\nrecord-id = \"%s\"\nroot-keys = [%s]\n%s" % (
        rid or record_id(r), ", ".join('"%s"' % k for k in keys), more)


def repo(files, **kw):
    """A repository whose default branch holds one commit with these files."""
    x = Repo(**kw); x.commit("h", x.tree("t", files))
    return x


SRC = {"src/lib.rs": "pub fn one() -> u32 { 1 }\n"}

# ---------------------------------------------------------------------------------------------
# The check repository: whether a code repository names the record (the two open groups fail closed)
# ---------------------------------------------------------------------------------------------
r = review()
kase("repository-names-its-record", r, repo(dict(SRC, **{POINTER: pointer(r)})), "check.repository",
     "The head of the default branch holds the pointer file as a regular file. It names the record by its id and holds its first root keys in "
     "their order, and the team rust of the record lists the repository among its places: the repository names the record.", ASK_R)
x = review(); x.complete = False
kase("record-that-halts-refuses-the-repository", x, repo(dict(SRC, **{POINTER: pointer(x)})), "define.record-whole",
     "The record that is given is not whole, and replay halts. Nothing of it is known, and the check refuses.", ASK_R, "refused", "record-whole", RPT)
x = review(); x.gov("g1", put(MG(), ("record", "rules-version"), 2), sup="g0", after=["m1"], by=BOTH)
kase("record-whose-reading-stops-refuses-the-repository", x, repo(dict(SRC, **{POINTER: pointer(x)})), "define.record-whole",
     "A governing hail of the record states rules-version 2: it is not judged, and the reading stops there. The state at the head of the record "
     "is not known. The check does not go by the state before: it refuses.", ASK_R, "refused", "record-whole", RPT)
kase("default-branch-that-cannot-be-told", r, repo(dict(SRC, **{POINTER: pointer(r)}), default=None), "define.default-known",
     "The repository names no default branch. Nobody can say which tree holds the pointer file: refused.", ASK_R, "refused", "default-known", DBR)
kase("default-branch-without-a-head", r, repo(dict(SRC, **{POINTER: pointer(r)}), head=None), "define.default-known",
     "The default branch is named and has no commit at its head: refused.", ASK_R, "refused", "default-known", DBR)
kase("repository-without-a-pointer-file", r, repo(SRC), "define.pointer-file",
     "The tree at the head of the default branch holds no pointer file. A repository that the record lists and that does not name the record is "
     "refused: the commit that first brings the file is made before any guard asks.", ASK_R, "refused", "pointer-file", RPT)
kase("pointer-file-that-is-a-link", r, repo(dict(SRC, **{POINTER: ("link",)})), "define.pointer-file",
     "At the path of the pointer file lies a link, wherever it leads: refused.", ASK_R, "refused", "pointer-file", RPT)
kase("pointer-file-that-is-a-submodule", r, repo(dict(SRC, **{POINTER: ("submodule",)})), "define.pointer-file",
     "At the path of the pointer file lies a submodule: refused.", ASK_R, "refused", "pointer-file", RPT)
kase("pointer-file-that-is-a-folder", r, repo(dict(SRC, **{POINTER + "/inner.toml": pointer(r)})), "define.pointer-file",
     "The path of the pointer file is a folder that holds a file: refused.", ASK_R, "refused", "pointer-file", RPT)
kase("folded-name-in-place-of-the-pointer-file", r, repo(dict(SRC, **{".HAIL-RECORD.TOML": pointer(r)})), "define.pointer-file",
     "A file whose name folds to the name of the pointer file lies in the tree, and no file at that very path: refused.", ASK_R, "refused", "pointer-file", RPT)
kase("second-path-that-folds-to-the-pointer-file", r, repo(dict(SRC, **{POINTER: pointer(r), ".Hail-Record.toml": pointer(r)})), "define.pointer-alone",
     "The pointer file is there, and beside it a second file whose name folds to its name. On a file system that folds names one of the two "
     "would hide the other: refused.", ASK_R, "refused", "pointer-alone", RPT)
kase("pointer-file-that-is-no-toml", r, repo(dict(SRC, **{POINTER: "governance = [\n"})), "define.pointer-form",
     "The pointer file is no TOML: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-with-a-key-too-many", r, repo(dict(SRC, **{POINTER: pointer(r, more="branch = \"main\"\n")})), "define.pointer-form",
     "The table governance holds a fourth key: refused. A reader that skipped it would let the file say more than the three things it may say.",
     ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-with-a-second-table", r, repo(dict(SRC, **{POINTER: pointer(r) + "\n[hooks]\npath = \".githooks\"\n"})), "define.pointer-form",
     "The file holds a second table beside governance: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-without-root-keys", r, repo(dict(SRC, **{POINTER: pointer(r, keys=[])})), "define.pointer-form",
     "The array of root keys is empty: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-of-another-record", r, repo(dict(SRC, **{POINTER: pointer(r, rid="5e" * 32)})), "define.pointer-record",
     "The pointer file is well formed and names the id of another record: refused.", ASK_R, "refused", "pointer-record", RPT)
kase("pointer-file-with-the-root-keys-in-another-order", r, repo(dict(SRC, **{POINTER: pointer(r, keys=[SPARE.pub, ROOT.pub])})), "define.pointer-record",
     "The pointer file names the record and holds its two first root keys, the spare key first. They are the same keys, and the order in which "
     "they are written plays no part, as for the pin of a reader: the repository names the record.", ASK_R)
kase("pointer-file-with-one-root-key-of-two", r, repo(dict(SRC, **{POINTER: pointer(r, keys=[ROOT.pub])})), "define.pointer-record",
     "The pointer file holds one of the two first root keys: refused.", ASK_R, "refused", "pointer-record", RPT)
kase("repository-that-no-team-lists", r, repo(dict(SRC, **{POINTER: pointer(r)}), name="elsewhere"), "define.pointer-place",
     "The pointer file names the record, and no team of the record lists the repository among its places. A file in a repository gives that "
     "repository no place in a record: refused.", ASK_R, "refused", "pointer-place", RPT)

# ---------------------------------------------------------------------------------------------
# The check merge: whether a move of the default branch is the merge that a merge claim of the record allows
# ---------------------------------------------------------------------------------------------
H0, WW, MM, W2 = "0a" * 20, "1a" * 20, "2c" * 20, "2b" * 20
MMC, TRL, TRC, IND, SKF = "h-merge-commit", "h-merge-trailer", "h-tier-critical", "h-verdict-independence", "h-skill-folder"
OWNER_ID, BUILDER_ID, MERGER_ID, REVIEWER_ID = "morgan@forge.example.org", "builder@bots.example.org", "merger@bots.example.org", "reviewer@bots.example.org"
DOC = put(put(put(MG(), ("bots", "rust.builder", "identities"), [BUILDER_ID]), ("bots", "rust.merger", "identities"), [MERGER_ID]),
          ("bots", "org.reviewer", "identities"), [REVIEWER_ID])
NEW = {"src/lib.rs": "pub fn one() -> u32 { 2 }\n"}


def rc(r, name):
    """The commit of the record that brings a hail, as record.toml names it."""
    return "c%d" % (next(i for i, names in enumerate(r.commits) if name in names) + 1)


def moved(r, claim="c1", by=ROOT, committer=OWNER_ID, files=None, head=None, w_by=None, w_author=BUILDER_ID, trailers=None, m_files=None, parents=None, w=WW,
          w_parents=None, w_trailers=(), w_bad=False, base_more=None, drop=(), name="rust", w_committer=None, m_bad=False):
    """A repository whose default branch stands at H, a head W on top of it, and the merge commit M that names the claim; no merge
    commit where no claim is named. base_more: files that H holds already. drop: paths of H that W holds no more."""
    x = Repo(name=name, head=H0)
    base = dict(SRC, **{POINTER: pointer(r)})
    base.update(base_more or {})
    x.commit(H0, x.tree("t-h", base), author=OWNER_ID)
    top = dict(base, **(NEW if files is None else files))
    for path in drop:
        del top[path]
    x.commit(w, x.tree("t-w", top), parents=[H0] if w_parents is None else w_parents, by=w_by, author=w_author, committer=w_committer, trailers=w_trailers, bad=w_bad)
    if claim is None:
        return x
    t = ["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref(claim), "Hail-Head: " + (head or rc(r, claim))] if trailers is None else trailers
    x.commit(MM, "t-w" if m_files is None else x.tree("t-m", dict(base, **m_files)), parents=[H0, w] if parents is None else parents, by=by, author=committer,
             committer=committer, trailers=t, bad=m_bad)
    return x


def ask_m(asked="later", at=None):
    return dict({"check": "merge", "to": MM, "asked": asked}, **({"at": at} if at else {}))


def claimed(doc=None, frm=M, by=(ROOT,)):
    """A submission of the builder, a ready of the reviewer, and a claim: by the owner, where nobody else is named."""
    r = ready(DOC if doc is None else doc); claim(r, "c1", frm, list(by))
    return r


r = claimed()
kase("merge-that-a-standing-claim-allows", r, moved(r), "check.merge",
     "The builder submitted the head W, the reviewer said ready, and the owner claimed the merge. The owner's merge commit has the head of the "
     "default branch and W as its parents, in that order, and the tree of W; the owner's key signed it, and its committer is an identity of the "
     "owner; its three trailers name the record, the claim, and the commit of the record that brought the claim. The change is standard and "
     "the builder's own. Asked later, at the head the merge names: allowed.", ask_m())
kase("guard-asks-at-the-head-that-the-merge-names", r, moved(r), "define.guard",
     "The same merge, asked by a guard before the branch moves. The head of the record is the one the merge names: allowed.", ask_m("guard"))
kase("merge-with-its-parents-the-other-way-round", r, moved(r, parents=[WW, H0]), "define.merge-parents",
     "The first parent of the merge commit is W and the second the head of the branch: refused.", ask_m(), "refused", "merge-parents", MMC)
kase("merge-with-a-third-parent", r, moved(r, parents=[H0, WW, H0]), "define.merge-parents",
     "The merge commit has three parents: refused.", ask_m(), "refused", "merge-parents", MMC)
kase("merge-of-nothing", r, moved(r, parents=[H0, H0]), "define.merge-parents",
     "Both parents are the head of the branch: W is H, and no change is merged. Refused.", ask_m(), "refused", "merge-parents", MMC)
kase("merge-of-a-head-that-does-not-descend-from-the-branch", r, moved(r, w_parents=[]), "define.merge-parents",
     "W has no parent: the head of the branch is no ancestor of it. Refused.", ask_m(), "refused", "merge-parents", MMC)
x = moved(r); x.commit("3d" * 20, "t-h", parents=[H0], author=OWNER_ID); x.head = "3d" * 20
kase("merge-made-on-a-head-that-the-branch-has-left", r, x, "define.merge-parents",
     "The branch has moved on by one commit since the merge was made. The first parent of the merge commit is not the head that the branch "
     "would move from: refused, and the merger makes the merge again.", ask_m(), "refused", "merge-parents", MMC)
kase("merge-whose-tree-is-not-the-tree-of-its-head", r, moved(r, m_files=dict(NEW, **{"src/extra.rs": "pub fn two() -> u32 { 2 }\n"})), "define.merge-tree",
     "The tree of the merge commit holds a file that the tree of W does not hold: what was reviewed is not what lands. Refused.",
     ask_m(), "refused", "merge-tree", MMC)
kase("merge-without-the-trailer-of-the-head", r, moved(r, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref("c1")]), "define.merge-trailers",
     "The merge commit carries two of the three trailers; none names the commit of the record it was made against. Refused.",
     ask_m(), "refused", "merge-trailers", TRL)
kase("merge-that-names-another-record", r, moved(r, trailers=["Hail-Record: " + "5e" * 32, "Hail-Merge: " + r.ref("c1"), "Hail-Head: c5"]), "define.merge-trailers",
     "The trailer Hail-Record is not the record-id of the pointer file: refused.", ask_m(), "refused", "merge-trailers", TRL)
kase("merge-with-a-fourth-trailer-of-the-name", r, moved(r, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref("c1"), "Hail-Head: c5", "Hail-Tier: standard"]),
     "define.merge-trailers", "The merge commit carries a fourth trailer whose name begins with Hail-: refused.", ask_m(), "refused", "merge-trailers", TRL)
kase("merge-that-names-no-commit-of-the-record", r, moved(r, head="c9"), "define.merge-head",
     "The trailer Hail-Head names a commit that the record which is given does not hold: refused.", ask_m(), "refused", "merge-head", TRL)
kase("merge-that-names-a-head-before-its-claim", r, moved(r, head="c4"), "define.merge-claim-named",
     "The trailer Hail-Head names the commit of the record that brought the verdict. The claim landed one commit later: at the head asked no "
     "merge claim is there under the name that Hail-Merge gives. Refused.", ask_m(), "refused", "merge-claim-named", TRL)
kase("merge-that-names-the-verdict-as-its-claim", r, moved(r, claim="v1", head="c5"), "define.merge-claim-named",
     "The trailer Hail-Merge names the verdict. A verdict that says ready is no leave to merge: refused.", ask_m(), "refused", "merge-claim-named", TRL)
kase("merge-of-another-head-than-the-claim-names", r, moved(r, w=W2), "define.merge-claim-named",
     "The claim names the head W of the submission; the merge commit brings another commit. Refused.", ask_m(), "refused", "merge-claim-named", TRL)
kase("merge-that-nobody-signed", r, moved(r, by=None), "define.merge-signed",
     "The merge commit is not signed: refused.", ask_m(), "refused", "merge-signed", MMC)
kase("merge-signed-by-another-than-the-merger", r, moved(r, by=BUILDER), "define.merge-signed",
     "The owner claimed the merge; the builder's key signed the merge commit. Refused.", ask_m(), "refused", "merge-signed", MMC)
kase("merge-whose-committer-is-no-identity-of-the-merger", r, moved(r, committer="someone@elsewhere.example"), "define.merge-signed",
     "The owner's key signed the merge commit, and its committer states an identity that the record does not give the owner: refused.",
     ask_m(), "refused", "merge-signed", MMC)
b = claimed(); verdict_on(b, "v2", AUD, [AUDITK], says="blocked", after=["s1", "c1"])
kase("guard-finds-a-block-that-landed-after-the-claim", b, moved(b), "define.merge-in-force",
     "After the claim the audit principal said blocked. The merge names the commit of the record that brought the claim, where the ready was in "
     "force. A guard asks at the head of the record as it is as well: there the ready is in force no more. Refused.",
     ask_m("guard"), "refused", "merge-in-force", TRL)
kase("later-check-reads-the-head-that-the-merge-names", b, moved(b), "define.merge-in-force",
     "The same record and the same merge, asked later and not by a guard: the facts are asked at the head the merge names, where the ready was in "
     "force. Allowed. Whether the block landed before the branch moved, the record and the repository cannot say between them: a guard holds "
     "that, and the merge keeps what its maker named.", ask_m())
w = claimed(); submit(w, "s2", BU, [BUILDER], head="rust@" + W2, sup="s1", after=["m1", "s1", "c1"])
kase("guard-finds-the-submission-withdrawn", w, moved(w), "define.merge-in-force",
     "After the claim the builder withdrew the submission and submitted another head. A guard asks at the head of the record as it is: the "
     "submission of the claim is withdrawn. A head that its sender took back is not merged: refused.", ask_m("guard"), "refused", "merge-in-force", TRL)
kase("change-with-a-commit-whose-signature-does-not-verify", r, moved(r, w_by=BUILDER, w_bad=True), "define.commit-signed",
     "The commit of the change carries a signature that does not verify: refused.", ask_m(), "refused", "merge-commits-tied", IND)
kase("change-with-a-commit-signed-by-a-key-of-nobody", r, moved(r, w_by=STRANGER), "define.merge-commits-tied",
     "The commit of the change is signed by a key that the record gives no holder: refused.", ask_m(), "refused", "merge-commits-tied", IND)
kase("change-with-an-unsigned-commit-of-an-unknown-name", r, moved(r, w_author="pat@nowhere.example"), "define.merge-commits-tied",
     "The commit of the change is not signed, and states an identity that the record gives nobody. No check can tie it to anybody: the sender of "
     "the submission answers for it. Allowed.", ask_m())
kase("change-signed-by-its-builder", r, moved(r, w_by=BUILDER), "define.commit-tied",
     "The builder's key signed the commit of the change. It is tied to the builder, who submitted it: allowed.", ask_m())
CI = dict(NEW, **{".github/workflows/ci.yml": "on: push\n"})
kase("critical-change-under-a-verdict-for-a-standard-one", r, moved(r, files=CI), "define.merge-tier",
     "The change touches a file under .github: it is critical. The verdict states the tier standard: refused.", ask_m(), "refused", "merge-tier", TRC)
c = review(DOC); submit(c, "s1", BU, [BUILDER])
say(c, "v1", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1", after=["s1"])
claim(c, "c1", MRG, [MERGK])
kase("critical-change-claimed-by-a-holder-of-the-grant", c, moved(c, by=MERGK, committer=MERGER_ID, files=CI), "define.merge-critical-owner",
     "The change is critical and its verdict says so. A bot with the grant of forge.merge claimed the merge and made it: a critical change is "
     "merged by an owner. Refused.", ask_m(), "refused", "merge-critical-owner", TRC)
g = claimed(frm=MRG, by=(MERGK,))
kase("merge-by-a-holder-of-the-grant", g, moved(g, by=MERGK, committer=MERGER_ID), "check.merge",
     "A bot with the grant of forge.merge claimed the merge of a standard change that it did not write, and made it with its own key: allowed.", ask_m())
kase("merger-that-signed-a-commit-of-the-change", g, moved(g, by=MERGK, committer=MERGER_ID, w_by=MERGK), "define.merge-own-commits",
     "The bot that claimed the merge signed the commit of the change. A merger that is no owner merges nothing of its own: refused.",
     ask_m(), "refused", "merge-own-commits", IND)
kase("owner-merges-a-change-with-a-commit-of-its-own", r, moved(r, w_author=OWNER_ID), "define.merge-own-commits",
     "The owner claimed the merge, and the commit of the change states the owner's identity as its author. An owner may merge a change that "
     "holds a commit of its own; the reviewer was another. Allowed.", ask_m())
kase("reviewer-that-wrote-a-commit-of-the-change", r, moved(r, w_author=REVIEWER_ID), "define.merge-independent",
     "The commit of the change states an identity of the reviewer as its author. In the record the reviewer is neither the submitter nor the "
     "merger; the commits show that it reviewed its own work. Refused.", ask_m(), "refused", "merge-independent", IND)
o = review(DOC); submit(o, "s1", BU, [BUILDER])
say(o, "v1", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1", after=["s1"])
claim(o, "c1", M, [ROOT])
kase("critical-change-reviewed-in-a-session-that-nobody-is-known-to-have-started", o, moved(o, files=CI), "define.session-started-by",
     "The change is critical, the verdict says so, and the owner claims the merge. The reviewer is a bot, and the record holds no START for the "
     "session that sent the verdict: nobody is known to have started it. The check does not guess: refused.",
     ask_m(), "refused", "merge-independent", IND)
SK = put(DOC, ("kinds", "builder", "skills"), [{"repo": "rust", "path": "tools/review-skill"}])
k = claimed(SK)
kase("skill-folder-without-its-skill-file", k, moved(k, files=dict(NEW, **{"tools/review-skill/notes.md": "notes\n"})), "define.merge-skills",
     "The kind builder lists a folder of this repository among its skills. In the tree of W the folder holds a file and no SKILL.md. The change "
     "touches the folder, so it is critical, and the verdict says standard: the tier is asked first. Refused.", ask_m(), "refused", "merge-tier", TRC)
kase("skill-folder-that-is-not-there", k, moved(k), "define.merge-skills",
     "The kind builder lists a folder of this repository among its skills, and the tree of W does not hold it. The change does not touch it and is "
     "standard; every other fact holds. Refused.", ask_m(), "refused", "merge-skills", SKF)

# ---------------------------------------------------------------------------------------------
# The tier of a change
# ---------------------------------------------------------------------------------------------
def ask_t(r, of=WW):
    return {"check": "tier", "of": of, "matter": r.ref("m1")}


kase("tier-of-an-ordinary-change", r, moved(r), "define.tier", "The change touches one file of the sources, has one merge base, carries no trailer, "
     "and its matter is not tagged: standard.", ask_t(r), tier="standard")
kase("tier-of-a-change-to-the-hooks", r, moved(r, files=dict(NEW, **{".githooks/pre-push": "#!/bin/sh\n"})), "define.tier",
     "The change adds a file under .githooks, a critical path that is built in: critical.", ask_t(r), tier="critical")
kase("tier-of-a-change-to-a-path-that-folds-to-a-critical-one", r, moved(r, files=dict(NEW, **{".GitHub/workflows/ci.yml": "on: push\n"})), "define.tier",
     "The change adds a file under .GitHub. Folded, the path lies under .github: critical.", ask_t(r), tier="critical")
kase("tier-of-a-change-to-the-pointer-file", r, moved(r, files=dict(NEW, **{POINTER: pointer(r) + "# a remark\n"})), "define.tier",
     "The change alters the pointer file: critical.", ask_t(r), tier="critical")
kase("tier-of-a-path-with-an-unassigned-code-point", r, moved(r, files=dict(NEW, **{"docs/a" + chr(0x378) + "b.md": "text\n"})), "define.tier",
     "A path of the change holds U+0378, which Unicode 13.0.0 does not assign: critical.", ask_t(r), tier="critical")
kase("tier-of-a-change-with-the-trailer-critical", r, moved(r, w_trailers=["Tier: critical"]), "define.tier",
     "The commit of the change carries the trailer Tier with the value critical: critical.", ask_t(r), tier="critical")
kase("tier-is-lowered-by-no-trailer", r, moved(r, files=CI, w_trailers=["Tier: standard"]), "define.tier",
     "The change touches a file under .github and its commit carries the trailer Tier with the value standard. No trailer lowers a tier: critical.",
     ask_t(r), tier="critical")
kase("tier-of-a-head-without-a-merge-base", r, moved(r, w_parents=[]), "define.tier",
     "W shares no commit with the default branch: the change has no merge base. Critical.", ask_t(r), tier="critical")
x = moved(r); x.commit("4e" * 20, "t-h", parents=[], author=OWNER_ID); x.commit("5f" * 20, "t-h", parents=[H0, "4e" * 20], author=OWNER_ID); x.head = "5f" * 20
x.commit("6a" * 20, "t-w", parents=[H0, "4e" * 20], author=BUILDER_ID)
kase("tier-of-a-head-with-two-merge-bases", r, x, "define.tier",
     "The default branch and the head each merged the same two lines of history. They share two commits of which neither holds the other: two merge "
     "bases. Critical.", ask_t(r, "6a" * 20), tier="critical")
x = Repo(head=H0); base = dict(SRC, **{POINTER: pointer(r)}); x.commit(H0, x.tree("t-h", base), author=OWNER_ID)
x.commit("7b" * 20, x.tree("t-1", dict(base, **{".github/x.yml": "a\n"})), parents=[H0], author=BUILDER_ID)
x.commit(WW, x.tree("t-w", dict(base, **NEW)), parents=["7b" * 20], author=BUILDER_ID)
kase("tier-of-a-change-that-touched-a-critical-path-and-put-it-back", r, x, "define.change",
     "The first commit of the change adds a file under .github and the second takes it away again. Between the merge base and W nothing differs "
     "there, but a commit of the change touched the path: critical.", ask_t(r), tier="critical")

# ---------------------------------------------------------------------------------------------
# The check repository once more: a record that names no root keys
# ---------------------------------------------------------------------------------------------
nk = Rec(); nk.gov("g0", OU())
kase("record-that-names-no-root-keys", nk, repo(dict(SRC, **{POINTER: pointer(nk, keys=[ROOT.pub])})), "define.pointer-record",
     "The record names no root keys, so no reader pins any. The pointer file names the record by its id and holds a key. The file holds the first "
     "root keys of the record, and this record has none: refused. Nothing is reviewed or merged under a record without root keys.",
     ASK_R, "refused", "pointer-record", RPT)

# ---------------------------------------------------------------------------------------------
# The check merge once more: the head asked, hails that fell, keys that ended, identities that were retired, two verdicts
# ---------------------------------------------------------------------------------------------
kase("guard-that-is-given-a-head-before-the-one-the-merge-names", r, moved(r), "define.merge-head",
     "The merge names the commit of the record that brought the claim. A guard is given the record one commit short of it: the commit that the "
     "merge names is none of the record as it is given. Refused: a guard does not take a merger's word for a head it cannot see.",
     ask_m("guard", at="c4"), "refused", "merge-head", TRL)
MERGK2, REVK2 = Key("merger 2"), Key("reviewer 2")


def ends(doc, bot, new, entry, old, cut=()):
    # The governing body in which a bot has a new signing key and its old key is revoked, with a cut.
    return put(put(doc, ("bots", bot, "keys"), {"signing": new.pub}), ("revoked-keys", entry), {"public": old.pub, "holder": bot, "cut": list(cut)})


f = claimed(frm=MRG, by=(MERGK,)); then(f, ends(DOC, "rust.merger", MERGK2, "merger-1", MERGK))
kase("guard-finds-the-claim-fallen-with-its-key", f, moved(f, by=MERGK, committer=MERGER_ID), "define.merge-claim-named",
     "A bot with the grant claimed the merge. Then a governing hail revoked the key that signed the claim, with no cut: the claim has fallen. The "
     "merge names the commit of the record that brought the claim, and a guard asks at the head of the record as it is as well: there no claim "
     "stands under that name. Refused.", ask_m("guard"), "refused", "merge-claim-named", TRL)
kase("merge-that-names-a-head-where-its-claim-has-fallen", f, moved(f, by=MERGK2, committer=MERGER_ID, head=rc(f, "g1")), "define.merge-claim-named",
     "The same record. The merger makes the merge with its new key and names the head of the record, where the claim has fallen: refused.",
     ask_m(), "refused", "merge-claim-named", TRL)
x = claimed(); then(x, ends(DOC, "org.reviewer", REVK2, "reviewer-1", REVK))
kase("guard-finds-the-verdict-fallen-with-its-key", x, moved(x), "define.merge-in-force",
     "After the owner's claim a governing hail revoked the key that signed the verdict, with no cut: the verdict has fallen. The claim stays the "
     "merge claim, and it stands. A guard asks at the head of the record as it is: the verdict that the claim names stands no more. Refused.",
     ask_m("guard"), "refused", "merge-in-force", TRL)
x = claimed(); then(x, ends(DOC, "rust.builder", BUILDER2, "builder-1", BUILDER))
kase("guard-finds-the-submission-fallen-with-its-key", x, moved(x), "define.merge-in-force",
     "After the owner's claim a governing hail revoked the key that signed the submission, with no cut: the submission has fallen. The claim "
     "stays the merge claim. A guard asks at the head of the record as it is: the submission of the claim stands no more. Refused.",
     ask_m("guard"), "refused", "merge-in-force", TRL)
e = ready(DOC); then(e, ends(DOC, "rust.builder", BUILDER2, "builder-1", BUILDER, cut=[e.ref("s1")]), after=["g0", "s1"]); claim(e, "c1", M, [ROOT], after=["v1", "g1"])
kase("change-signed-by-a-key-of-its-builder-that-has-ended", e, moved(e, w_by=BUILDER), "define.commit-tied",
     "The builder's key was revoked after the submission, with a cut that names the submission: the submission stands. The commit of the change is "
     "signed by that key. The record gives the key to the builder as an ended key: the signature ties the commit to the builder, who submitted "
     "it. Allowed.", ask_m())
e = ready(DOC); then(e, ends(DOC, "org.reviewer", REVK2, "reviewer-1", REVK, cut=[e.ref("v1")]), after=["g0", "v1"]); claim(e, "c1", M, [ROOT], after=["v1", "g1"])
kase("reviewer-that-signed-a-commit-with-a-key-that-has-ended", e, moved(e, w_by=REVK), "define.merge-independent",
     "The reviewer's key was revoked after the verdict, with a cut that names the verdict: the verdict stands. The commit of the change is signed by "
     "that key: an ended key ties a commit to its holder as an active one does. The reviewer reviewed its own work: refused.",
     ask_m(), "refused", "merge-independent", IND)
RETIRED = put(put(DOC, ("bots", "org.reviewer", "identities"), ["reviewer-2@bots.example.org"]), ("retired-identities", REVIEWER_ID), {"bot": "org.reviewer"})
e = claimed(RETIRED)
kase("reviewer-that-wrote-a-commit-under-an-identity-since-retired", e, moved(e, w_author=REVIEWER_ID), "define.commit-tied",
     "The commit of the change states as its author an identity that the record lists as retired, and names the reviewer as the one whose it was. "
     "A retired identity ties a commit to its holder as a live one does: refused.", ask_m(), "refused", "merge-independent", IND)
e = ready(DOC); verdict_on(e, "v2", AUD, [AUDITK]); claim(e, "c1", M, [ROOT], ver="v2", after=["v1", "v2"])
kase("merge-under-the-verdict-of-a-reviewer-that-wrote-nothing", e, moved(e, w_author=REVIEWER_ID), "define.merge-independent",
     "Two reviewers said ready: the bot that reviews for the team, and the principal of the audit team. The commit of the change states an "
     "identity of the first as its author. The claim names the verdict of the second, who wrote nothing of the change: that verdict is the one "
     "the merge rests on, and it is independent. Allowed.", ask_m())

# ---------------------------------------------------------------------------------------------
# A critical change: who started the session that reviewed it (define.session-started-by)
# ---------------------------------------------------------------------------------------------
COG = DOC["bots"]["org.coordinator"]["grants"]
WAKER = put(DOC, ("bots", "org.coordinator", "grants"), COG + [{"act": "bot.wake"}])
SUBCO = put(DOC, ("bots", "org.coordinator", "grants"), COG + [{"act": "bot.wake"}, {"act": "forge.push", "in": ["rust"], "branches": ["coord/*"]}])
COORD_ID, CO2 = "coordinator@bots.example.org", "org.coordinator sess-2"       # a START names a session other than its sender's own


def critical(doc=None, sub=(BU, [BUILDER]), starter=None, to="rust.builder"):
    # A submission, a START of the reviewer's session where a starter is named, a ready for the critical tier, and the owner's claim.
    x = review(DOC if doc is None else doc); submit(x, "s1", *sub)
    if starter:
        start(x, "st1", starter[0], "org.reviewer", "sess-1", by=[(k, HAIL) for k in starter[1]])
    say(x, "v1", REV, [REVK], marker="VERDICT", to=to, re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1", after=["s1"])
    claim(x, "c1", M, [ROOT])
    return x


x = critical(starter=(M, [ROOT]))
kase("critical-change-reviewed-in-a-session-that-an-owner-started", x, moved(x, files=CI), "define.session-started-by",
     "The change is critical. The builder submitted it and wrote it. An owner started the session of the reviewer, and the START stands; the "
     "reviewer said ready for the critical tier; an owner claimed the merge and made it. Allowed.", ask_m())
x = critical(WAKER, starter=(CO2, [COORD]))
kase("critical-change-reviewed-in-a-session-that-another-bot-started", x, moved(x, files=CI), "define.session-started-by",
     "The principal of the organisation's team holds a grant of bot.wake and started the session of the reviewer. It neither submitted the change "
     "nor wrote a commit of it: allowed.", ask_m())
kase("critical-change-reviewed-in-a-session-that-a-writer-started", x, moved(x, files=CI, w_author=COORD_ID), "define.session-started-by",
     "The same record. The commit of the change states an identity of the principal of the organisation's team as its author, and that bot started "
     "the session of the reviewer: who wrote the change chose what its reviewer was told. Refused.", ask_m(), "refused", "merge-independent", IND)
x = critical(SUBCO, sub=(CO2, [COORD]), starter=(CO2, [COORD]), to="org.coordinator")
kase("critical-change-reviewed-in-a-session-that-its-submitter-started", x, moved(x, files=CI, w_author="pat@nowhere.example"), "define.session-started-by",
     "The principal of the organisation's team submitted the change and started the session of the reviewer. The commit of the change is tied to "
     "nobody. The session that reviewed was started by a session of the sender of the submission: refused.",
     ask_m(), "refused", "merge-independent", IND)
x = critical(sub=(M, [ROOT]), starter=(M, [ROOT]), to="person.morgan")
kase("critical-change-of-an-owner-whose-reviewer-the-owner-started", x, moved(x, files=CI, w_author=OWNER_ID), "define.session-started-by",
     "An owner wrote the change, submitted it, started the session of the reviewer, claimed the merge and made it. The rule on who started the "
     "reviewer speaks of sessions of bots: a person who starts a reviewer breaks no fact. The reviewer is a bot that wrote nothing of the change, "
     "and its START stands. Allowed.", ask_m())

# ---------------------------------------------------------------------------------------------
# The tier once more: the matter, a kind's definition, the critical paths of the record and of a team, what a change takes away
# ---------------------------------------------------------------------------------------------
sec = Rec(); sec.gov("g0", DOC, by=BOTH); opens(sec, "m1", M, team="rust", by=[ROOT], tags=["security"])
kase("tier-of-a-change-under-a-matter-tagged-security", sec, moved(sec, claim=None), "define.tier",
     "The change touches one file of the sources. Its matter carries the tag security: critical.", ask_t(sec), tier="critical")
x = claimed(); of(x, "x1", M, "m1", tags=["security"], by=[ROOT], after=["m1", "c1"])
kase("guard-finds-the-matter-tagged-security-after-the-verdict", x, moved(x), "define.merge-tier",
     "The verdict said ready for the standard tier and the owner claimed the merge. Then the owner tagged the matter security. The merge names the "
     "commit of the record that brought the claim, where the change was standard. A guard asks at the head of the record as it is as well: "
     "there the matter carries the tag and the change is critical, and the verdict states standard. Refused.",
     ask_m("guard"), "refused", "merge-tier", TRC)
KIND_MD = {"docs/kinds/builder.md": "A builder builds.\n"}
x = review(put(DOC, ("kinds", "builder", "definition"), {"repo": "rust", "path": "docs/kinds/builder.md", "sha256": "cc" * 32}))
kase("tier-of-a-change-to-the-pinned-definition-of-a-kind", x, moved(x, claim=None, files=dict(NEW, **KIND_MD)), "define.tier",
     "The kind builder pins its definition to a file of this repository, and the change adds that file: critical.", ask_t(x), tier="critical")
x = review(put(DOC, ("kinds", "builder", "definition"), {"repo": "org", "path": "docs/kinds/builder.md", "sha256": "cc" * 32}))
kase("tier-of-a-path-that-is-a-definition-in-another-repository", x, moved(x, claim=None, files=dict(NEW, **KIND_MD)), "define.tier",
     "The kind builder pins its definition to a file of another repository of the record. A file at the same path in this repository is an "
     "ordinary file: standard.", ask_t(x), tier="standard")
x = review(put(DOC, ("record", "critical-paths"), ["deploy/**"]))
kase("tier-of-a-change-to-a-critical-path-of-the-record", x, moved(x, claim=None, files=dict(NEW, **{"deploy/prod/app.toml": "replicas = 2\n"})), "define.tier",
     "The record lists deploy/** among its critical paths, for every repository it governs. The change adds a file two folders deep under "
     "deploy: critical.", ask_t(x), tier="critical")
TEAMS = put(put(DOC, ("teams", "rust", "critical-paths"), ["scripts/**"]), ("teams", "org", "critical-paths"), ["notes/**", {"repo": "rust", "path": "ops/*.toml"}])
x = review(TEAMS)
kase("tier-of-a-change-to-a-critical-path-of-the-team", x, moved(x, claim=None, files=dict(NEW, **{"scripts/build.sh": "#!/bin/sh\n"})), "define.tier",
     "The team rust lists this repository among its places and scripts/** among its critical paths: a change under scripts is critical.",
     ask_t(x), tier="critical")
kase("tier-of-a-change-to-a-critical-path-that-a-team-names-for-this-repository", x, moved(x, claim=None, files=dict(NEW, **{"ops/prod.toml": "a = 1\n"})), "define.tier",
     "The organisation's team does not list this repository among its places. One of its critical paths is a table that names this repository "
     "and the pattern ops/*.toml: a change to ops/prod.toml is critical.", ask_t(x), tier="critical")
kase("tier-of-a-path-one-folder-deeper-than-the-pattern", x, moved(x, claim=None, files=dict(NEW, **{"ops/eu/prod.toml": "a = 1\n"})), "define.tier",
     "The pattern ops/*.toml names files of the folder ops. A file one folder deeper fits no pattern: an asterisk takes no slash. Standard.",
     ask_t(x), tier="standard")
kase("tier-of-a-path-that-is-critical-in-the-places-of-another-team", x, moved(x, claim=None, files=dict(NEW, **{"notes/plan.md": "plan\n"})), "define.tier",
     "The organisation's team lists notes/** as a plain pattern. A plain pattern of a team holds in the places of that team, and this repository "
     "is none of them: standard.", ask_t(x), tier="standard")
kase("tier-of-the-same-path-in-a-place-of-that-team", x, moved(x, claim=None, files=dict(NEW, **{"notes/plan.md": "plan\n"}), name="org"), "define.tier",
     "The same change in the repository that the organisation's team lists among its places: critical.", ask_t(x), tier="critical")
CI_YML = {".github/workflows/ci.yml": "on: push\n"}
kase("tier-of-a-change-that-moves-a-file-out-of-a-critical-path", r, moved(r, claim=None, base_more=CI_YML, drop=list(CI_YML), files=dict(NEW, **{"docs/ci.yml": "on: push\n"})),
     "define.tier", "The change moves a file from .github to docs. Under its old name the file lay in a critical path, and the change takes that "
     "name away: critical.", ask_t(r), tier="critical")
kase("tier-of-a-change-that-takes-a-critical-file-away", r, moved(r, claim=None, base_more=CI_YML, drop=list(CI_YML)), "define.tier",
     "The change deletes a file under .github: critical.", ask_t(r), tier="critical")

# ---------------------------------------------------------------------------------------------
# The skill folders of a kind (define.merge-skills)
# ---------------------------------------------------------------------------------------------
SKD = "tools/review-skill/"
WHOLE = {SKD + "SKILL.md": "Review the change.\n", SKD + "checks/list.md": "1. Read it.\n"}
kase("skill-folder-that-is-whole", k, moved(k, base_more=WHOLE), "define.merge-skills",
     "The kind builder lists a folder of this repository among its skills. The tree of W holds it with a regular file SKILL.md and one more "
     "regular file in a folder of its own. The change does not touch it: allowed.", ask_m())
kase("skill-folder-with-a-link-in-it", k, moved(k, base_more=dict(WHOLE, **{SKD + "extra": ("link",)})), "define.merge-skills",
     "The skill folder holds its SKILL.md and, beside it, a link: refused. What a link leads to is not in the tree that was reviewed.",
     ask_m(), "refused", "merge-skills", SKF)
kase("skill-folder-with-a-submodule-in-it", k, moved(k, base_more=dict(WHOLE, **{SKD + "vendor": ("submodule",)})), "define.merge-skills",
     "The skill folder holds its SKILL.md and a submodule: refused.", ask_m(), "refused", "merge-skills", SKF)
kase("skill-folder-whose-skill-file-is-a-link", k, moved(k, base_more={SKD + "SKILL.md": ("link",), SKD + "support.txt": "support\n"}), "define.merge-skills",
     "At the path of SKILL.md lies a link: refused.", ask_m(), "refused", "merge-skills", SKF)
kase("skill-folder-that-is-itself-a-link", k, moved(k, base_more={"tools/review-skill": ("link",)}), "define.merge-skills",
     "At the path of the skill folder lies a link, wherever it leads: refused.", ask_m(), "refused", "merge-skills", SKF)
kase("skill-folder-that-is-itself-a-submodule", k, moved(k, base_more={"tools/review-skill": ("submodule",)}), "define.merge-skills",
     "At the path of the skill folder lies a submodule: refused.", ask_m(), "refused", "merge-skills", SKF)
kase("skill-folder-under-another-spelling", k, moved(k, base_more={"Tools/Review-Skill/SKILL.md": "Review the change.\n"}), "define.merge-skills",
     "The tree holds the folder as Tools/Review-Skill. Paths are compared folded: it is the folder that the kind lists, and it holds a regular "
     "SKILL.md. Allowed.", ask_m())
kase("skill-folder-with-two-paths-that-fold-to-one", k, moved(k, base_more=dict(WHOLE, **{SKD + "Checks/List.md": "1. Skip it.\n"})), "define.merge-skills",
     "The skill folder holds checks/list.md and Checks/List.md. Folded they are one path: on a file system that folds names one would hide the "
     "other, and which of the two a session is given nobody could say. Refused.", ask_m(), "refused", "merge-skills", SKF)
x = claimed(put(DOC, ("kinds", "builder", "skills"), [{"repo": "org", "path": "tools/review-skill"}]))
kase("skill-folder-that-a-kind-lists-for-another-repository", x, moved(x), "define.merge-skills",
     "The kind builder lists a skill folder of another repository of the record. This repository does not hold it and need not: allowed.", ask_m())

# ---------------------------------------------------------------------------------------------
# Who may push: forge.push for a branch (define.holds-push), asked by a guard and by the tool that pushes
# ---------------------------------------------------------------------------------------------
HEADS, PUSH, FITS = "refs/heads/", "define.holds-push", "define.pattern-fits"


def ask_p(who, branch, **kw):
    return dict({"check": "push", "who": who, "branch": branch}, **kw)


def named(r, **kw):
    # A repository that names the record r, with one commit on its default branch.
    return repo(dict(SRC, **{POINTER: pointer(r)}), **kw)


def lanes(*branches, who="rust.builder", teams=("rust",)):
    # The record of these cases, where one bot holds one grant of forge.push that names these branches.
    rest = [g for g in DOC["bots"][who].get("grants", []) if g["act"] != "forge.push"]
    x = Rec(); x.gov("g0", put(DOC, ("bots", who, "grants"), rest + [{"act": "forge.push", "in": list(teams), "branches": list(branches)}]), by=BOTH)
    return x


p = lanes("lane/*")
kase("push-to-a-lane-that-the-grant-names", p, named(p), PUSH,
     "The builder holds a grant of forge.push in the team rust, which lists the repository among its places, for the branches lane/*. It pushes "
     "refs/heads/lane/topic: held.", ask_p("rust.builder", HEADS + "lane/topic"), holds=True)
kase("push-to-a-branch-that-no-pattern-of-the-grant-fits", p, named(p), PUSH,
     "The builder pushes refs/heads/release. No pattern of its grant fits: not held.", ask_p("rust.builder", HEADS + "release"), holds=False)
kase("push-to-a-lane-written-in-other-letters", p, named(p), PUSH,
     "The builder pushes refs/heads/Lane/topic. The names of branches are compared byte for byte, and lane is not Lane: not held.",
     ask_p("rust.builder", HEADS + "Lane/topic"), holds=False)
kase("push-two-segments-deep-under-one-asterisk", p, named(p), FITS,
     "The builder pushes refs/heads/lane/a/b. An asterisk takes a run of characters of one segment and no slash: lane/* does not fit. Not held.",
     ask_p("rust.builder", HEADS + "lane/a/b"), holds=False)
kase("push-by-a-bot-without-the-grant", p, named(p), PUSH,
     "A bot of the team that holds no grant of forge.push pushes a lane: not held.", ask_p("rust.helper", HEADS + "lane/topic"), holds=False)
kase("push-by-a-bot-that-the-record-does-not-list", p, named(p), PUSH,
     "A bot that the governing state does not list pushes a lane: nobody whom the state does not list holds anything.",
     ask_p("rust.ghost", HEADS + "lane/topic"), holds=False)
kase("owner-pushes-a-lane-without-a-grant", p, named(p), PUSH,
     "An owner pushes refs/heads/fix/a. A person holds no grant of forge.push and pushes by rule, as a person submits: held.",
     ask_p("person.morgan", HEADS + "fix/a"), holds=True)
kase("owner-does-not-push-the-default-branch", p, named(p), PUSH,
     "An owner pushes refs/heads/main, the default branch. The default branch moves by the merge commit alone, the owner's too: not held.",
     ask_p("person.morgan", HEADS + "main"), holds=False)
kase("member-pushes-to-a-repository-of-their-team", p, named(p), PUSH,
     "A member of the team rust pushes refs/heads/fix/a to a repository that the team lists among its places: held, as the member may submit there.",
     ask_p("person.alex", HEADS + "fix/a"), holds=True)
kase("member-does-not-push-to-a-repository-of-another-team", p, named(p, name="org"), PUSH,
     "The same member pushes to the repository that the organisation's team lists, which is no place of a team of the member: not held.",
     ask_p("person.alex", HEADS + "fix/a"), holds=False)
kase("grant-in-a-team-that-does-not-list-the-repository", p, named(p, name="org"), PUSH,
     "The builder's grant names the team rust. It pushes a lane to the repository of the organisation's team, which the team rust does not list: "
     "the grant reaches the places of the teams it names and no other. Not held.", ask_p("rust.builder", HEADS + "lane/topic"), holds=False)
x = lanes("brief/*", who="org.coordinator")
kase("bot-of-another-team-pushes-by-a-grant-in-this-team", x, named(x), PUSH,
     "The principal of the organisation's team holds a grant of forge.push that names the team rust, for the branches brief/*. It pushes "
     "refs/heads/brief/x to the repository of the team rust: held. The grant counts by the teams it names, not by the team of its holder.",
     ask_p("org.coordinator", HEADS + "brief/x"), holds=True)
x = lanes("release")
kase("push-to-a-branch-that-the-grant-names-whole", x, named(x), PUSH,
     "The grant names the branch release. The builder pushes refs/heads/release: held.", ask_p("rust.builder", HEADS + "release"), holds=True)
kase("tag-of-the-name-of-a-branch", x, named(x), PUSH,
     "The builder pushes refs/tags/release. forge.push is of branches alone: nobody holds it for a name that does not begin with refs/heads/.",
     ask_p("rust.builder", "refs/tags/release"), holds=False)
kase("name-of-a-branch-without-its-full-name", x, named(x), PUSH,
     "The act is asked with the name release and not refs/heads/release. The full name of a branch is asked: not held.",
     ask_p("rust.builder", "release"), holds=False)
x = lanes("**")
kase("default-branch-is-pushed-under-no-grant", x, named(x), PUSH,
     "The grant names every branch. The builder pushes refs/heads/main, the default branch: not held. The default branch is no lane.",
     ask_p("rust.builder", HEADS + "main"), holds=False)
kase("branch-that-folds-to-the-default-branch", x, named(x), PUSH,
     "The builder pushes refs/heads/Main. Folded, the name is the name of the default branch: not held.", ask_p("rust.builder", HEADS + "Main"), holds=False)
kase("branch-in-capitals-that-folds-to-the-default-branch", x, named(x), PUSH,
     "The builder pushes refs/heads/MAIN: not held.", ask_p("rust.builder", HEADS + "MAIN"), holds=False)
kase("every-other-branch-under-a-grant-of-all", x, named(x), PUSH,
     "The builder pushes refs/heads/any/branch/at/all: the two asterisks take every segment. Held.", ask_p("rust.builder", HEADS + "any/branch/at/all"), holds=True)
kase("branch-that-folds-to-the-default-branch-by-a-letter-of-another-kind", x, named(x, default="trunk"), PUSH,
     "The default branch is trunk. The builder pushes a branch whose name ends in the Kelvin sign U+212A, which folds to the letter k: folded, "
     "the name is trunk. Not held.", ask_p("rust.builder", HEADS + "trun" + chr(0x212A)), holds=False)
kase("main-is-a-lane-where-it-is-not-the-default-branch", x, named(x, default="trunk"), PUSH,
     "The default branch is trunk, and the grant names every branch. The builder pushes refs/heads/main: here main is a branch like any other. Held.",
     ask_p("rust.builder", HEADS + "main"), holds=True)
x = lanes("lane/" + chr(0x1FAE0))
kase("push-to-a-lane-named-with-an-unassigned-code-point", x, named(x), PUSH,
     "The grant names a lane whose name holds U+1FAE0, which Unicode 13.0.0 does not assign, and the builder pushes that branch. Branches are "
     "compared byte for byte, and a branch glob may hold such a code point (define.paths): held.",
     ask_p("rust.builder", HEADS + "lane/" + chr(0x1FAE0)), holds=True)
x = lanes("lane/x*", "work/**", "fix-*-rc")
kase("asterisk-takes-the-empty-run", x, named(x), FITS,
     "The grant names lane/x*. The builder pushes refs/heads/lane/x: the asterisk takes the empty run. Held.", ask_p("rust.builder", HEADS + "lane/x"), holds=True)
kase("two-asterisks-take-no-segment", x, named(x), FITS,
     "The grant names work/**. The builder pushes refs/heads/work: the two asterisks take no segment. Held.", ask_p("rust.builder", HEADS + "work"), holds=True)
kase("two-asterisks-take-many-segments", x, named(x), FITS,
     "The grant names work/**. The builder pushes refs/heads/work/a/b/c: held.", ask_p("rust.builder", HEADS + "work/a/b/c"), holds=True)
kase("asterisk-in-the-middle-of-a-segment", x, named(x), FITS,
     "The grant names fix-*-rc. The builder pushes refs/heads/fix-12-rc: held.", ask_p("rust.builder", HEADS + "fix-12-rc"), holds=True)
kase("segment-that-goes-on-after-the-pattern-ends", x, named(x), FITS,
     "The grant names fix-*-rc. The builder pushes refs/heads/fix-12-rc2: the whole segment is taken or the pattern does not fit. Not held.",
     ask_p("rust.builder", HEADS + "fix-12-rc2"), holds=False)
x = review(DOC); opens(x, "m2", M, team="rust", by=[ROOT])
then(x, put(DOC, ("bots", "rust.builder", "grants"), [dict(PUSH_IN, until=x.ref("m2"))]), after=["g0", "m2"])
of(x, "x1", M, "m2", status="closed", by=[ROOT], after=["m2", "g1"])
kase("push-under-a-grant-whose-matter-is-open", x, named(x), PUSH,
     "The builder's grant of forge.push runs until a matter. Asked at the commit of the record that brought the grant, the matter is open: held.",
     ask_p("rust.builder", HEADS + "lane/topic", at=rc(x, "g1")), holds=True)
kase("push-under-a-grant-that-ended-with-its-matter", x, named(x), PUSH,
     "The same record, asked at its head: the matter is closed, and the grant is in force no more. Not held.",
     ask_p("rust.builder", HEADS + "lane/topic"), holds=False)
kase("push-to-a-repository-that-does-not-name-the-record", p, repo(SRC), PUSH,
     "The repository holds no pointer file. The check repository refuses it, and with it every push: nothing is pushed under this record to a "
     "repository that does not name it.", ask_p("rust.builder", HEADS + "lane/topic"), "refused", "pointer-file", RPT)
kase("push-where-the-default-branch-cannot-be-told", p, named(p, default=None), PUSH,
     "The repository names no default branch. Which branch no grant may name, nobody can say: every push is refused.",
     ask_p("person.morgan", HEADS + "fix/a"), "refused", "default-known", DBR)

# ---------------------------------------------------------------------------------------------
# What the roster cases asked beside: the right to merge when the merge is made, keys that were retired, a squash, a member who merges
# ---------------------------------------------------------------------------------------------
GEN = "h-grant-ended"
x = claimed(frm=MRG, by=(MERGK,)); then(x, cut(DOC, ("bots", "rust.merger", "grants")))
kase("guard-finds-the-right-to-merge-taken-away", x, moved(x, by=MERGK, committer=MERGER_ID), "define.merge-by",
     "A bot with the grant of forge.merge claimed the merge. Then a governing hail took the grant away. The claim stands: it was judged where it "
     "landed. A guard asks at the head of the record as it is as well: there the bot may merge no more. Refused.",
     ask_m("guard"), "refused", "merge-by", MMC)
x = review(DOC); opens(x, "m2", M, team="rust", by=[ROOT])
then(x, put(DOC, ("bots", "rust.merger", "grants"), [dict(MERGE_IN, until=x.ref("m2"))]), after=["g0", "m2"])
submit(x, "s1", BU, [BUILDER], after=["m1", "g1"]); verdict_on(x, "v1", REV, [REVK]); claim(x, "c1", MRG, [MERGK])
of(x, "x1", M, "m2", status="closed", by=[ROOT], after=["m2", "c1"])
kase("guard-finds-the-grant-to-merge-ended-with-its-matter", x, moved(x, by=MERGK, committer=MERGER_ID), "define.merge-by-in-force",
     "The merger's grant of forge.merge runs until a matter. The claim landed while that matter was open, and the matter was closed after it. "
     "A guard asks at the head of the record as it is as well: there the grant is in force no more. Refused.",
     ask_m("guard"), "refused", "merge-by-in-force", GEN)
kase("later-check-of-a-merge-made-while-the-grant-was-in-force", x, moved(x, by=MERGK, committer=MERGER_ID), "define.merge-head",
     "The same record and the same merge, asked later and not by a guard: the facts are asked at the head the merge names, where the grant was in "
     "force. Allowed. Whether the matter was closed before the branch moved, a guard holds.", ask_m())
kase("later-check-of-a-merge-made-before-its-claim-fell", f, moved(f, by=MERGK, committer=MERGER_ID), "define.merge-head",
     "The key that signed the claim and the merge commit was revoked later, and the claim fell. The merge names the commit of the record that "
     "brought the claim. Asked later, the facts are asked at that head: the claim stood there and the key was active there. Allowed: what "
     "stood where a merge was made stays what it was made against.", ask_m())
x = ready(DOC); then(x, put(put(DOC, ("bots", "rust.builder", "keys"), {"signing": BUILDER2.pub}), ("retired-keys", "builder-1"), old(BUILDER, "rust.builder")), after=["g0", "s1"])
claim(x, "c1", M, [ROOT], after=["v1", "g1"])
kase("change-signed-by-a-key-of-its-builder-that-was-retired", x, moved(x, w_by=BUILDER), "define.commit-tied",
     "The builder's key was replaced after the submission and stands in the table of retired keys. The commit of the change is signed by it. The "
     "record gives the key to the builder as an ended key: the commit is tied to the builder, who submitted it. Allowed.", ask_m())
x = ready(DOC); then(x, put(put(DOC, ("bots", "org.reviewer", "keys"), {"signing": REVK2.pub}), ("retired-keys", "reviewer-1"), old(REVK, "org.reviewer")), after=["g0", "v1"])
claim(x, "c1", M, [ROOT], after=["v1", "g1"])
kase("merge-under-a-verdict-whose-key-was-retired-since", x, moved(x), "define.merge-in-force",
     "The reviewer's key was replaced after the verdict and stands in the table of retired keys. A retirement takes nothing from what the key "
     "signed before: the verdict stands and is in force, also at the head of the record as it is. A guard asks: allowed.", ask_m("guard"))
kase("move-by-a-commit-with-one-parent", r, moved(r, parents=[H0]), "define.merge-parents",
     "The commit that would move the default branch has one parent, the head of the branch: a squash of the change. The default branch moves by "
     "the merge commit alone, an owner's change too: refused.", ask_m(), "refused", "merge-parents", MMC)
ALEX_ID = "alex@forge.example.org"
x = ready(DOC); claim(x, "c1", A, [ALEX])
kase("merge-by-a-member-who-holds-the-grant", x, moved(x, by=ALEX, committer=ALEX_ID), "check.merge",
     "A member who holds a grant of forge.merge claimed the merge of a standard change that the builder wrote, and made it with the member's own "
     "key: allowed.", ask_m())
kase("member-that-merges-a-change-with-a-commit-of-their-own", x, moved(x, by=ALEX, committer=ALEX_ID, w_author=ALEX_ID), "define.merge-own-commits",
     "The commit of the change states an identity of the member as its author, and the member claimed the merge and made it. A merger that is no "
     "owner merges nothing of its own: refused.", ask_m(), "refused", "merge-own-commits", IND)
kase("merge-by-a-bot-of-a-change-that-a-member-wrote", g, moved(g, by=MERGK, committer=MERGER_ID, w_author=ALEX_ID), "define.merge-own-commits",
     "The commit of the change states an identity of a member as its author. The builder submitted it, the reviewer said ready, and the bot with "
     "the grant merges it: the merger wrote nothing of it. Allowed.", ask_m())
kase("merge-whose-head-brings-another-pointer-file", r, moved(r, files=dict(NEW, **{POINTER: pointer(r, rid="5e" * 32)})), "define.tier",
     "The head W changes the pointer file so that it names another record. The check reads the pointer file at the head of the default branch and "
     "nothing that the change brings: the trailers of the merge name the record that governs, and that fact holds. The change touches the "
     "pointer file, so it is critical, and the verdict states standard: refused.", ask_m(), "refused", "merge-tier", TRC)
kase("pointer-file-whose-governance-is-no-table", r, repo(dict(SRC, **{POINTER: "governance = \"org-record\"\n"})), "define.pointer-form",
     "The pointer file is TOML and its key governance is a text, not a table: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("skill-folder-that-holds-no-skill-file", k, moved(k, base_more={SKD + "notes.md": "notes\n"}), "define.merge-skills",
     "The skill folder is there and holds one regular file, which is not SKILL.md. The change does not touch it: refused.",
     ask_m(), "refused", "merge-skills", SKF)

kase("tier-of-a-change-under-github", r, moved(r, claim=None, files=CI), "define.tier",
     "The change adds a file under .github, a critical path that is built in: critical.", ask_t(r), tier="critical")
kase("tier-of-a-change-with-a-trailer-of-another-value", r, moved(r, claim=None, w_trailers=["Tier: records"]), "define.tier",
     "The commit of the change carries the trailer Tier with the value records. The one value that the trailer raises a tier by is critical; "
     "no trailer lowers one: standard.", ask_t(r), tier="standard")
kase("tier-of-a-change-in-a-skill-folder-of-a-kind", k, moved(k, claim=None, base_more=WHOLE, files=dict(NEW, **{SKD + "checks/more.md": "2. Run it.\n"})), "define.tier",
     "The kind builder lists a folder of this repository among its skills, and the change adds a file in it: critical.", ask_t(k), tier="critical")
PATHS = put(DOC, ("record", "critical-paths"), ["**/.agent/**", "docs/strasse.md"])
x = review(PATHS)
kase("tier-of-a-nested-path-under-a-pattern-that-begins-with-two-asterisks", x, moved(x, claim=None, files=dict(NEW, **{"docs/.agent/settings.json": "{}\n"})), "define.pattern-fits",
     "The record lists **/.agent/** among its critical paths. The change adds docs/.agent/settings.json: the first two asterisks take the "
     "folder docs, the last take the file. Critical.", ask_t(x), tier="critical")
kase("tier-of-a-top-path-under-a-pattern-that-begins-with-two-asterisks", x, moved(x, claim=None, files=dict(NEW, **{".agent/settings.json": "{}\n"})), "define.pattern-fits",
     "The same record. The change adds .agent/settings.json at the top of the tree: the first two asterisks take no segment. Critical.",
     ask_t(x), tier="critical")
kase("tier-of-a-path-that-folds-to-a-critical-one-by-a-full-folding", x, moved(x, claim=None, files=dict(NEW, **{"docs/stra" + chr(0xDF) + "e.md": "text\n"})), "define.fold",
     "The record lists docs/strasse.md among its critical paths. The change adds a file whose name holds the letter U+00DF in place of ss. "
     "The full case folding turns that letter into ss: folded, the path is the critical one. Critical.", ask_t(x), tier="critical")
SCRIPT = dict(NEW, **{"scripts/build.sh": "#!/bin/sh\n"})
x = review(TEAMS); then(x, cut(TEAMS, ("teams", "rust", "critical-paths")))
kase("tier-of-a-path-that-the-team-lists-no-more", x, moved(x, claim=None, files=SCRIPT), "define.tier",
     "A governing hail took scripts/** from the critical paths of the team. The tier is worked out with the record at the head asked: at the head "
     "of the record a change under scripts is standard.", ask_t(x), tier="standard")
kase("tier-of-that-path-while-the-team-listed-it", x, moved(x, claim=None, files=SCRIPT), "define.tier",
     "The same record, asked at the commit before that governing hail: there the team lists scripts/**, and the change is critical.",
     dict(ask_t(x), at=rc(x, "m1")), tier="critical")

# ---------------------------------------------------------------------------------------------
# The pointer file once more: its form to the letter; a commit tied by its committer, and by an identity that a person retired
# ---------------------------------------------------------------------------------------------
def ptr(r, **kw):
    # A pointer file written key by key: a key that is None is left out; a value that is no text is written as it is given.
    v = dict({"record": '"https://forge.example/example-org/org-record"', "record-id": '"%s"' % record_id(r), "root-keys": '["%s", "%s"]' % (ROOT.pub, SPARE.pub)}, **kw)
    return "[governance]\n" + "".join("%s = %s\n" % (k, x) for k, x in v.items() if x is not None)


kase("pointer-file-with-a-root-key-more-than-the-record-has", r, repo(dict(SRC, **{POINTER: pointer(r, keys=[ROOT.pub, SPARE.pub, STRANGER.pub])})), "define.pointer-record",
     "The pointer file holds the two first root keys of the record and a third key: it holds those keys and no other. Refused.",
     ASK_R, "refused", "pointer-record", RPT)
kase("pointer-file-without-the-key-record", r, repo(dict(SRC, **{POINTER: ptr(r, record=None)})), "define.pointer-form",
     "The table governance holds two of its three keys: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-with-an-empty-record", r, repo(dict(SRC, **{POINTER: ptr(r, record='""')})), "define.pointer-form",
     "The key record holds the empty text: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-whose-record-id-is-no-hash", r, repo(dict(SRC, **{POINTER: ptr(r, **{"record-id": '"%s"' % record_id(r).upper()})})), "define.pointer-form",
     "The key record-id holds the id of the record in capital hex digits. It is written as 64 lower-case hex digits or the file is refused: "
     "two spellings of one id would be two files.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-whose-root-keys-are-no-array", r, repo(dict(SRC, **{POINTER: ptr(r, **{"root-keys": '""'})})), "define.pointer-form",
     "The key root-keys holds a text, and an empty one, where an array of keys is asked: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-with-a-root-key-of-no-form", r, repo(dict(SRC, **{POINTER: ptr(r, **{"root-keys": '["%s", "the spare key"]' % ROOT.pub})})), "define.pointer-form",
     "The second entry of root-keys is no public key: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-in-toml-beyond-the-subset", r, repo(dict(SRC, **{POINTER: ptr(r, record='\"\"\"https://forge.example/example-org/org-record\"\"\"')})), "define.pointer-form",
     "The key record is written as a string between three quotation marks. A library reads it as TOML; it is no TOML of the subset that this "
     "contract reads: refused. Every reader reads the file alike, whatever its library takes.", ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-with-a-barred-character", r, repo(dict(SRC, **{POINTER: ptr(r, record='"https://forge.example/example-org/' + chr(9) + 'org-record"')})), "define.pointer-form",
     "The text of the key record holds a tab, a character that the envelope bars from a line: refused.", ASK_R, "refused", "pointer-form", RPT)
kase("reviewer-that-committed-a-commit-of-another-author", r, moved(r, w_author="pat@nowhere.example", w_committer=REVIEWER_ID), "define.commit-tied",
     "The commit of the change states an identity of nobody as its author and an identity of the reviewer as its committer. A commit is tied by "
     "either: the reviewer reviewed work it committed. Refused.", ask_m(), "refused", "merge-independent", IND)
ALEX_WAS = put(put(DOC, ("people", "alex", "identities"), ["alex-2@forge.example.org"]), ("retired-identities", ALEX_ID), {"person": "person.alex"})
x = ready(ALEX_WAS); claim(x, "c1", A, [ALEX])
kase("member-that-merges-a-commit-under-an-identity-they-retired", x, moved(x, by=ALEX, committer="alex-2@forge.example.org", w_author=ALEX_ID), "define.commit-tied",
     "The commit of the change states as its author an identity that the record lists as retired and as a member's. That member claimed the merge "
     "and made it under the identity the member has now. The retired identity ties the commit to the member: refused.",
     ask_m(), "refused", "merge-own-commits", IND)

# ---------------------------------------------------------------------------------------------
# The merge commit to the letter: its signature, its trailers, a history that is not given whole; a critical change that an owner reviews
# ---------------------------------------------------------------------------------------------
GONE_C = "9f" * 20                                                          # a commit that the check is not given
kase("merge-whose-signature-does-not-verify", r, moved(r, m_bad=True), "define.merge-signed",
     "The merge commit carries a signature that does not verify: it is signed by nobody. Refused.", ask_m(), "refused", "merge-signed", MMC)
x = claimed(frm=MRG, by=(MERGK,)); then(x, put(put(DOC, ("bots", "rust.merger", "keys"), {"signing": MERGK2.pub}), ("retired-keys", "merger-1"), old(MERGK, "rust.merger")))
kase("merge-signed-by-a-key-of-the-merger-that-has-ended", x, moved(x, by=MERGK, committer=MERGER_ID, head=rc(x, "g1")), "define.merge-signed",
     "The merger's key was replaced after the claim and stands in the table of retired keys; the claim stands. The merge names the head of the "
     "record and is signed by the old key. At the head asked that key is no active key of the merger: refused.",
     ask_m(), "refused", "merge-signed", MMC)
kase("merge-whose-claim-trailer-holds-no-hash", r, moved(r, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref("c1").split(" ")[0], "Hail-Head: c5"]),
     "define.merge-trailers", "The trailer Hail-Merge holds the id of the claim and no hash of its file. It is written as a reference is written, or the merge "
     "is refused.", ask_m(), "refused", "merge-trailers", TRL)
kase("merge-whose-head-trailer-holds-two-words", r, moved(r, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref("c1"), "Hail-Head: c5 c4"]),
     "define.merge-trailers", "The trailer Hail-Head holds two words. It holds the id of one commit: refused.", ask_m(), "refused", "merge-trailers", TRL)
kase("merge-of-a-head-whose-history-is-not-given-whole", r, moved(r, w_parents=[H0, GONE_C]), "define.change",
     "W has two parents: the head of the branch, and a commit that the check is not given. What that commit brings nobody can read: the change "
     "cannot be read, and the merge is refused.", ask_m(), "refused", "merge-parents", MMC)
kase("tier-of-a-head-whose-history-is-not-given-whole", r, moved(r, claim=None, w_parents=[H0, GONE_C]), "define.change",
     "The same head, asked for its tier: a change that cannot be read is critical.", ask_t(r), tier="critical")
x = Repo(head=H0); base = dict(SRC, **{POINTER: pointer(r)}); x.commit("b0" * 20, x.tree("t-h", base), author=OWNER_ID)
x.commit(H0, "t-h", parents=["b0" * 20, GONE_C], author=OWNER_ID); x.commit(WW, x.tree("t-w", dict(base, **NEW)), parents=["b0" * 20], author=BUILDER_ID)
kase("tier-of-a-head-where-the-history-of-the-branch-is-not-given-whole", r, x, "define.change",
     "The head of the default branch has two parents, and the check is not given one of them. W is whole and shares one commit with the branch "
     "that the check can see; what else the two share, the missing commit hides. The change cannot be read: critical.", ask_t(r), tier="critical")
TWO = put(DOC, ("people", "alex", "role"), "owner")
x = review(TWO); submit(x, "s1", BU, [BUILDER])
say(x, "v1", A, [ALEX], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1", after=["s1"])
claim(x, "c1", M, [ROOT])
kase("critical-change-reviewed-by-an-owner", x, moved(x, files=CI), "define.merge-independent",
     "The record has two owners. The builder submitted a critical change; one owner said ready for the critical tier, the other claimed the merge "
     "and made it. The sender of the verdict is a person: the rule on who started a session speaks of the session of a bot, and no START is "
     "asked for. Allowed.", ask_m())

# ---------------------------------------------------------------------------------------------
# What no case tried yet: the steps of the fold, patterns, tags, trailers to the letter, STARTs that do not count
# ---------------------------------------------------------------------------------------------
E_ACUTE, A_CIRC_ACUTE, HAN, ALPHA = chr(0xE9), chr(0x1F82), chr(0xD55C), chr(0x3B1)
FOLDS = put(DOC, ("record", "critical-paths"), ["docs/caf" + E_ACUTE + ".md", "docs/" + A_CIRC_ACUTE + ".md", "docs/" + HAN + ".md",
                                                 "docs/" + chr(0x1F80) + ".md"])        # a hail is written in the form NFC (define.canonical)
fo = review(FOLDS)


def folded(name, path, about):
    kase(name, fo, moved(fo, claim=None, files=dict(NEW, **{path: "text\n"})), "define.fold", about, ask_t(fo), tier="critical")


folded("tier-of-a-path-written-with-a-letter-and-its-accent-apart", "docs/cafe" + chr(0x301) + ".md",
       "The record lists a path with the letter U+00E9 among its critical paths. The change adds a path with the letter e and the accent U+0301 "
       "after it. Brought to the form NFD the two are one path: critical.")
folded("tier-of-a-path-whose-letter-comes-apart-in-three-steps", "docs/" + ALPHA + chr(0x313) + chr(0x300) + chr(0x345) + ".md",
       "The record lists a path with the letter U+1F82. That letter comes apart into U+1F02 and U+0345, U+1F02 into U+1F00 and U+0300, and U+1F00 "
       "into U+03B1 and U+0313. The change adds the path written with those four code points: the same path. Critical.")
folded("tier-of-a-path-with-a-syllable-written-as-its-three-parts", "docs/" + chr(0x1112) + chr(0x1161) + chr(0x11AB) + ".md",
       "The record lists a path with the Hangul syllable U+D55C. The change adds the path written with its three parts, U+1112, U+1161 and "
       "U+11AB: the same path. Critical.")
folded("tier-of-a-path-whose-marks-stand-in-another-order", "docs/" + ALPHA + chr(0x345) + chr(0x313) + ".md",
       "The record lists a path with the letter U+1F80, an alpha with the marks U+0313 and U+0345. The change adds the path written with the alpha "
       "and the two marks the other way round. The form NFD puts marks in one order, and it is taken before the case folding turns U+0345 into "
       "a letter: the same path. Critical.")
kase("tier-of-a-change-under-skills", r, moved(r, claim=None, files=dict(NEW, **{"skills/review/SKILL.md": "Review.\n"})), "define.tier",
     "The change adds a file under skills, a critical path that is built in, whether or not a kind lists the folder: critical.", ask_t(r), tier="critical")
kase("tier-of-a-file-at-the-path-of-a-skill-folder", k, moved(k, claim=None, files=dict(NEW, **{"tools/review-skill": "not a folder\n"})), "define.tier",
     "The kind builder lists the folder tools/review-skill. The change adds a file at that very path: critical.", ask_t(k), tier="critical")
x = review(put(DOC, ("kinds", "builder", "skills"), [{"repo": "org", "path": "tools/review-skill"}]))
kase("tier-of-a-path-in-a-skill-folder-of-another-repository", x, moved(x, claim=None, files=dict(NEW, **{"tools/review-skill/notes.md": "notes\n"})), "define.tier",
     "The kind builder lists a skill folder of another repository of the record. A file at that path in this repository is an ordinary file: standard.",
     ask_t(x), tier="standard")
x = review(put(TEAMS, ("teams", "rust", "critical-paths"), ["scripts/**", {"repo": "org", "path": "site/**"}]))
kase("tier-of-a-path-that-a-team-names-for-another-repository", x, moved(x, claim=None, files=dict(NEW, **{"site/index.md": "site\n"})), "define.tier",
     "The team rust lists this repository among its places. One of its critical paths is a table that names another repository and the pattern "
     "site/**: it holds there and not here. Standard.", ask_t(x), tier="standard")
x = Rec(); x.gov("g0", DOC, by=BOTH); opens(x, "m1", M, team="rust", by=[ROOT], tags=["security"]); opens(x, "m2", M, team="rust", by=[ROOT])
kase("tier-of-a-change-under-a-matter-beside-one-tagged-security", x, moved(x, claim=None), "define.tier",
     "The record holds a matter that is tagged security and one that is not. The change is asked under the second: the tag of another matter "
     "raises nothing. Standard.", {"check": "tier", "of": WW, "matter": x.ref("m2")}, tier="standard")
x = Repo(head=H0); base = dict(SRC, **{POINTER: pointer(r)}); x.commit("b0" * 20, x.tree("t-0", dict(base, **CI_YML)), author=OWNER_ID)
x.commit(H0, x.tree("t-h", base), parents=["b0" * 20], author=OWNER_ID); x.commit("c7" * 20, x.tree("t-w", dict(base, **NEW)), parents=[H0], author=BUILDER_ID)
x.commit(WW, "t-w", parents=["c7" * 20, "b0" * 20], author=BUILDER_ID)
kase("tier-of-a-merge-that-differs-from-its-second-parent-in-a-critical-path", r, x, "define.change",
     "The default branch took a file under .github away. The head W is a merge of a commit of the change with an older commit of the branch that "
     "still holds that file; its tree is that of its first parent. Against its second parent W takes the file away: a commit of the change "
     "is read against each of its parents. Critical.", ask_t(r), tier="critical")
x = lanes("**")
kase("tag-under-a-grant-of-every-branch", x, named(x), PUSH,
     "The grant names every branch. The builder pushes refs/tags/v1: a tag is no branch, and nobody holds forge.push for it.",
     ask_p("rust.builder", "refs/tags/v1"), holds=False)
x = lanes("rel-*-rc-*")
kase("two-asterisks-apart-in-one-segment", x, named(x), FITS,
     "The grant names rel-*-rc-*. The builder pushes refs/heads/rel-2-rc-1: each asterisk takes a run of its own. Held.",
     ask_p("rust.builder", HEADS + "rel-2-rc-1"), holds=True)
kase("two-asterisks-apart-and-a-middle-that-is-not-there", x, named(x), FITS,
     "The grant names rel-*-rc-*. The builder pushes refs/heads/rel-2-rx-1: the text between the two asterisks is not in the name. Not held.",
     ask_p("rust.builder", HEADS + "rel-2-rx-1"), holds=False)
x = Rec(); x.gov("g0", put(DOC, ("bots", "rust.builder", "grants"), [dict(PUSH_IN, until=NOMATTER)]), by=BOTH)
kase("push-under-a-grant-whose-matter-is-not-there", x, named(x), PUSH,
     "The builder's grant of forge.push runs until a matter that the record does not hold. Where that matter is not there the grant is not in "
     "force: not held.", ask_p("rust.builder", HEADS + "lane/topic"), holds=False)
x = Repo(head=H0); x.commit("b0" * 20, x.tree("t-h", dict(SRC, **{POINTER: pointer(r)})), author=OWNER_ID); x.commit(H0, "t-h", parents=["b0" * 20], author=OWNER_ID)
x.commit(WW, x.tree("t-w", dict(SRC, **{POINTER: pointer(r)}, **NEW)), parents=[H0], author=BUILDER_ID)
x.commit(MM, "t-w", parents=["b0" * 20, WW], by=ROOT, author=OWNER_ID, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref("c1"), "Hail-Head: c5"])
kase("merge-made-on-a-commit-before-the-head-of-the-branch", r, x, "define.merge-parents",
     "The first parent of the merge commit is the commit before the head of the default branch, and its second parent W descends from the head. "
     "The branch does not move from its head to this commit: refused.", ask_m(), "refused", "merge-parents", MMC)
REF_C1 = r.ref("c1").split(" ")
kase("merge-whose-claim-trailer-holds-no-id", r, moved(r, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: the-claim " + REF_C1[1], "Hail-Head: c5"]),
     "define.merge-trailers", "The trailer Hail-Merge holds a word that is no id of a hail, and a hash: refused.", ask_m(), "refused", "merge-trailers", TRL)
kase("merge-whose-claim-trailer-holds-a-hash-in-capitals", r, moved(r, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + REF_C1[0] + " " + REF_C1[1].upper(), "Hail-Head: c5"]),
     "define.merge-trailers", "The trailer Hail-Merge holds the id of the claim and the hash of its file in capital hex digits. A reference is written with "
     "lower-case digits: refused.", ask_m(), "refused", "merge-trailers", TRL)
kase("merge-whose-head-trailer-is-empty", r, moved(r, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref("c1"), "Hail-Head: "]),
     "define.merge-trailers", "The trailer Hail-Head is there and holds nothing: refused.", ask_m(), "refused", "merge-trailers", TRL)
kase("merge-into-another-repository-than-the-claim-names", r, moved(r, name="org"), "define.merge-claim-named",
     "The claim names the head W in the repository rust. The merge commit is asked of the repository org, which names the same record and holds "
     "the same commits: the first source of the claim names another repository. Refused.", ask_m(), "refused", "merge-claim-named", TRL)
kase("reviewer-that-wrote-a-commit-which-another-committed", r, moved(r, w_author=REVIEWER_ID, w_committer="pat@nowhere.example"), "define.commit-tied",
     "The commit of the change states an identity of the reviewer as its author and an identity of nobody as its committer. A commit is tied by "
     "either: refused.", ask_m(), "refused", "merge-independent", IND)


def critical_of(doc, starter, bot="org.reviewer", sid="sess-1"):
    # As critical(), with a START that names any bot and any session.
    x = review(doc); submit(x, "s1", BU, [BUILDER])
    start(x, "st1", starter[0], bot, sid, by=[(key, HAIL) for key in starter[1]])
    say(x, "v1", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1", after=["s1"])
    claim(x, "c1", M, [ROOT])
    return x


x = critical_of(DOC, (CO2, [COORD]))
kase("critical-change-reviewed-in-a-session-whose-start-is-void", x, moved(x, files=CI), "define.session-started-by",
     "The principal of the organisation's team holds no grant of bot.wake and sends a START of the reviewer's session: the START is void. No "
     "START that stands names the session that sent the verdict: nobody is known to have started it. Refused.",
     ask_m(), "refused", "merge-independent", IND)
x = critical_of(DOC, (M, [ROOT]), bot="rust.builder")
kase("critical-change-where-a-start-of-another-bot-bears-the-value-of-the-session", x, moved(x, files=CI), "define.session-started-by",
     "An owner started a session of the builder with the value sess-1. The verdict comes from the session sess-1 of the reviewer: the sessions "
     "of two bots may bear one value, and a START of the one starts nothing of the other. Nobody is known to have started the reviewer: refused.",
     ask_m(), "refused", "merge-independent", IND)
x = critical_of(DOC, (M, [ROOT]), sid="sess-9")
kase("critical-change-where-another-session-of-the-reviewer-was-started", x, moved(x, files=CI), "define.session-started-by",
     "An owner started the session sess-9 of the reviewer. The verdict comes from its session sess-1, of which the record holds no START: refused.",
     ask_m(), "refused", "merge-independent", IND)

# ---------------------------------------------------------------------------------------------
# After the first run of the planted faults: what it showed that no case tried
# ---------------------------------------------------------------------------------------------
kase("pointer-file-whose-governance-is-an-array-of-the-three-names", r, repo(dict(SRC, **{POINTER: 'governance = ["record", "record-id", "root-keys"]\n'})), "define.pointer-form",
     "The key governance holds an array of three texts, the names of the three keys. It is no table: refused.", ASK_R, "refused", "pointer-form", RPT)
x = lanes("fix-*-rc")
kase("segment-that-begins-otherwise-than-the-pattern", x, named(x), FITS,
     "The grant names fix-*-rc. The builder pushes refs/heads/hotfix-12-rc: the segment ends as the pattern ends and does not begin as it begins. Not held.",
     ask_p("rust.builder", HEADS + "hotfix-12-rc"), holds=False)
x = Repo(head=H0); base = dict(SRC, **{POINTER: pointer(r)}); x.commit(H0, x.tree("t-h", base), author=OWNER_ID)
x.commit("7b" * 20, x.tree("t-1", dict(base, **CI_YML)), parents=[H0], author=BUILDER_ID)
x.commit(WW, x.tree("t-w", dict(base, **CI_YML, **NEW)), parents=["7b" * 20], author=BUILDER_ID)
kase("tier-of-a-change-whose-first-commit-adds-a-critical-file", r, x, "define.change",
     "The first commit of the change adds a file under .github; the second changes a file of the sources and leaves that file as it is. The change "
     "is every commit that W holds and the branch does not, not its last commit alone: critical.", ask_t(r), tier="critical")
x = Repo(head=H0); x.commit(H0, x.tree("t-h", base), author=OWNER_ID)
x.commit("7b" * 20, x.tree("t-1", dict(base, **NEW)), parents=[H0], author=REVIEWER_ID)
x.commit(WW, x.tree("t-w", dict(base, **NEW, **{"src/more.rs": "pub fn two() -> u32 { 2 }\n"})), parents=["7b" * 20], author=BUILDER_ID)
x.commit(MM, "t-w", parents=[H0, WW], by=ROOT, author=OWNER_ID, trailers=["Hail-Record: " + record_id(r), "Hail-Merge: " + r.ref("c1"), "Hail-Head: c5"])
kase("reviewer-that-wrote-the-first-of-two-commits", r, x, "define.change",
     "The change is two commits. The first states an identity of the reviewer as its author; the second, the head W, is the builder's. Every "
     "commit of the change is read, not its head alone: the reviewer reviewed its own work. Refused.", ask_m(), "refused", "merge-independent", IND)
x = Repo(head=H0); x.commit(H0, x.tree("t-h", base), author=OWNER_ID); x.commit(WW, x.tree("t-w", {"src/other.rs": "pub fn other() {}\n"}), parents=[], author=BUILDER_ID)
kase("tier-of-a-head-of-another-history-that-holds-no-critical-path", r, x, "define.tier",
     "W is the one commit of another history. It holds one file of sources and nothing that fits a critical path, not even the pointer file. It "
     "shares no commit with the default branch: a change without a merge base is critical, whatever it holds.", ask_t(r), tier="critical")
kase("skill-folder-beside-a-link-whose-name-folds-to-its-name", k, moved(k, base_more=dict(WHOLE, **{"Tools/Review-Skill": ("link",)})), "define.merge-skills",
     "The tree holds the skill folder whole and, beside it, a link named Tools/Review-Skill. Folded, the link stands at the path of the folder "
     "itself: on a file system that folds names the one would hide the other. Refused.", ask_m(), "refused", "merge-skills", SKF)


# ---------------------------------------------------------------------------------------------
# Round 2: what the first review found (F1 to F5), and what it would have a second reader told (M1, M3, M4, M5)
# ---------------------------------------------------------------------------------------------
DEPLOY = put(DOC, ("record", "critical-paths"), ["deploy/**"])
DFILES = dict(NEW, **{"deploy/app.toml": "replicas = 2\n"})


def crit_by(doc, frm, by, starter=None, tags=()):
    """A submission of the builder, a ready for the critical tier by the reviewer bot, with the START of its session where a starter is
    named, and a claim by frm."""
    x = Rec(); x.gov("g0", doc, by=BOTH); opens(x, "m1", M, team="rust", tags=tags, by=[ROOT]); submit(x, "s1", BU, [BUILDER])
    if starter:
        start(x, "st1", starter[0], "org.reviewer", "sess-1", by=[(k, HAIL) for k in starter[1]])
    say(x, "v1", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1", after=["s1"])
    claim(x, "c1", frm, list(by))
    return x


# ---- F1: what a fact reads of the record is worked out for each head by itself ----
x = crit_by(DEPLOY, MRG, (MERGK,), starter=(M, [ROOT])); then(x, DOC)
kase("guard-asks-the-tier-at-the-head-that-the-merge-names", x, moved(x, by=MERGK, committer=MERGER_ID, files=DFILES), "define.merge-head",
     "The record lists deploy/** among its critical paths, and the change adds a file there. A bot that may merge claimed the merge. After the "
     "claim a governing hail takes the critical path away. The merge names the commit of the claim, where the change is critical and the "
     "claim's sender is no owner. A guard asks at both heads: at the head it is given the change is standard, at the head named it is critical. "
     "Each head is asked by its own tier: refused.", ask_m("guard"), "refused", "merge-critical-owner", TRC)
kase("later-check-asks-the-tier-at-the-head-that-the-merge-names", x, moved(x, by=MERGK, committer=MERGER_ID, files=DFILES), "define.merge-head",
     "The same record and the same merge, asked later: at the head named the change is critical and the claim's sender is no owner: refused.",
     ask_m(), "refused", "merge-critical-owner", TRC)
x = crit_by(DEPLOY, M, (ROOT,)); then(x, DOC)
kase("guard-asks-who-started-the-reviewer-at-the-head-that-the-merge-names", x, moved(x, files=DFILES), "define.merge-head",
     "The change is critical at the head that the merge names and standard at the head the guard is given. An owner claimed the merge; the "
     "reviewer is a bot whose session no START began. At the head named a critical change needs that START: refused.",
     ask_m("guard"), "refused", "merge-independent", IND)
PROMOTED = put(put(DOC, ("people", "alex", "role"), "owner"), ("record", "critical-paths"), ["src/**"])
x = crit_by(DOC, A, (ALEX,), starter=(M, [ROOT])); then(x, PROMOTED)
kase("guard-finds-the-change-critical-and-the-merger-an-owner-at-its-head-alone", x, moved(x, by=ALEX, committer=ALEX_ID), "define.merge-head",
     "At the head that the merge names the change is standard, and a member who holds forge.merge claimed it. After the claim a governing hail "
     "makes that member an owner and lists src/** among the critical paths. At the head the guard is given the change is critical and the "
     "claim's sender is an owner. Every fact holds at each head by the state of that head: allowed.", ask_m("guard"))

# ---- F2: a bot is a bot, whether or not the governing state still lists it ----
NOREV = put(put(cut(DOC, ("bots", "org.reviewer")), ("retired-keys", "reviewer-1"), old(REVK, "org.reviewer")), ("retired-identities", REVIEWER_ID), {"bot": "org.reviewer"})
x = crit_by(DOC, M, (ROOT,), tags=("security",)); then(x, NOREV)
kase("critical-change-whose-reviewer-bot-has-left-the-record", x, moved(x, head=rc(x, "g1")), "define.merge-independent",
     "The matter bears the tag security, so the change is critical. The reviewer bot said ready in a session that no START began. Then a "
     "governing hail takes the bot out of the record and retires its key; the verdict stays in force. The merge names the head after that. The "
     "sender of the verdict is a bot, listed or not: nobody is known to have started its session: refused.", ask_m(), "refused", "merge-independent", IND)

# ---- F3: the keys that a person's own hail gives or retired are keys of the record ----
OWNED = {"keys": {"laptop": kd(ALEX2, (HAIL, G))}}
RETIRED_OWN = {"retired-keys": {"laptop": {"public": ALEX2.pub}}}


def with_own(doc, retire=False, leaves=None, by_v=(REV, [REVK])):
    x = Rec(); x.gov("g0", doc, by=BOTH); opens(x, "m1", M, team="rust", by=[ROOT]); x.own("sg1", "alex", OWNED, after=["g0"], by=[ALEX, ALEX2])
    if retire:
        x.own("sg2", "alex", RETIRED_OWN, sup="sg1", after=["sg1"], by=[ALEX])
    if leaves:
        then(x, leaves)
    submit(x, "s1", BU, [BUILDER]); verdict_on(x, "v1", *by_v); claim(x, "c1", M, [ROOT])
    return x


x = with_own(DOC, retire=True)
kase("change-signed-with-a-key-that-its-holder-retired-in-an-own-hail", x, moved(x, w_by=ALEX2, w_author=ALEX_ID), "define.commit-tied",
     "A member gave themself a second key in an own hail and retired it in the next. A commit of the change is signed with that key. It is an "
     "ended key that the record gives that member: the commit is tied to the member, who neither reviewed nor merged: allowed.", ask_m())
TWO_OWNERS = put(DOC, ("people", "alex", "role"), "owner")
x = with_own(TWO_OWNERS, retire=True, by_v=(A, [ALEX]))
kase("reviewer-who-signed-a-commit-with-a-key-retired-in-an-own-hail", x, moved(x, w_by=ALEX2, w_author="pat@nowhere.example"), "define.commit-tied",
     "An owner gave themself a second key and retired it in an own hail, signed a commit of the change with it, and said ready for the change. "
     "The key is an ended key of that owner: the commit is tied to the sender of the verdict: refused.", ask_m(), "refused", "merge-independent", IND)
GONE_ALEX = put(put(put(cut(DOC, ("people", "alex")), ("retired-people", "alex"), {"since": "2026-12-09"}), ("retired-keys", "alex-1"), old(ALEX, "person.alex")),
                ("retired-identities", ALEX_ID), {"person": "person.alex"})
x = with_own(DOC, leaves=GONE_ALEX)
kase("change-signed-with-an-own-key-of-a-person-who-left", x, moved(x, w_by=ALEX2, w_author="pat@nowhere.example"), "define.commit-tied",
     "A member gave themself a second key in an own hail, and then left the record. A commit of the change is signed with that key. The own "
     "hail stands, and its key is a key that the record gave that person: the commit is tied to them, and no fact is broken: allowed.", ask_m())

# ---- F4: the merge commit is signed by the key as the record writes it; a commit is tied by the kind and the bytes of a key ----
OTHER_APP = Key("spare", SPARE.typ, b"ssh:other")                               # SK is the kind with a skill folder in this file
x = claimed()
kase("merge-signed-by-the-owners-security-key", x, moved(x, by=SPARE), "define.merge-signed",
     "The owner signs the merge commit with the second root key, a key of a security key, under the application that the record writes for it: allowed.", ask_m())
kase("merge-signed-by-a-security-key-under-another-application", x, moved(x, by=OTHER_APP), "define.merge-signed",
     "The same key of a security key signs the merge commit under another application than the record writes for it. It is not the key as the "
     "record writes it: refused.", ask_m(), "refused", "merge-signed", MMC)
ALEXSK = Key("alex sk", SPARE.typ)
SKDOC = put(TWO_OWNERS, ("people", "alex", "first-key"), dict(mb.FIRST, public=ALEXSK.pub))
x = review(SKDOC); submit(x, "s1", BU, [BUILDER]); verdict_on(x, "v1", A, [ALEXSK]); claim(x, "c1", M, [ROOT])
kase("reviewer-who-signed-a-commit-with-their-security-key-under-another-application", x,
     moved(x, w_by=Key("alex sk", SPARE.typ, b"ssh:other"), w_author="pat@nowhere.example"), "define.commit-tied",
     "An owner whose key is a key of a security key signed a commit of the change with it under another application, and said ready for the "
     "change. A commit is tied by the kind and the bytes of a key, whatever application it was used under: the commit is tied to the sender of "
     "the verdict: refused. Nobody unties a commit by signing it under another application.", ask_m(), "refused", "merge-independent", IND)

# ---- F5: the head that a merge names is a commit at which the record reads ----
x = claimed(); x.commits.insert(0, [])
kase("merge-that-names-a-commit-before-the-first-hail", x, moved(x, head="c1"), "define.merge-head",
     "The first commit of the record brings no file; the first hail lands in the second. The merge names the first commit as the head it was "
     "made against. There the record holds nothing to ask: refused.", ask_m(), "refused", "merge-head", TRL)
kase("merge-on-a-record-whose-first-commit-is-empty", x, moved(x), "define.merge-head",
     "The same record, and the merge names the commit of the claim: allowed. An empty first commit harms nothing.", ask_m())

# ---- what a second reader is told: the long form of a matter, the name of the skill file, a START after the verdict, a key twice ----
x = Rec(); x.gov("g0", DOC, by=BOTH); opens(x, "m1", M, team="rust", tags=("security",), by=[ROOT])
kase("tier-asked-with-the-matter-in-its-long-form", x, moved(x, claim=None), "define.tier",
     "The matter bears the tag security. The tier is asked with the matter named in its long form, the id of this record before its reference: "
     "it is the same matter: critical.", {"check": "tier", "of": WW, "matter": record_id(x) + "/" + x.ref("m1")}, tier="critical")
k = claimed(SK)
kase("skill-file-under-another-spelling", k, moved(k, base_more={SKD + "skill.md": "Review the change.\n", SKD + "checks/list.md": "1. Read it.\n"}), "define.merge-skills",
     "The skill folder holds a file skill.md, in small letters, and no file of the very name SKILL.md. Every path is compared folded, the name "
     "of the skill file too: it is the SKILL.md of the folder: allowed.", ask_m())
x = Rec(); x.gov("g0", DOC, by=BOTH); opens(x, "m1", M, team="rust", by=[ROOT]); submit(x, "s1", BU, [BUILDER])
say(x, "v1", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1", after=["s1"])
start(x, "st1", M, "org.reviewer", "sess-1", by=[(ROOT, HAIL)], after=["m1", "v1"]); claim(x, "c1", M, [ROOT], after=["v1", "st1"])
kase("critical-change-whose-reviewer-was-started-after-the-verdict", x, moved(x, files=CI), "define.session-started-by",
     "The change is critical. The reviewer bot said ready, and a START for a session of that value landed after the verdict. The START that "
     "began the session which sent a verdict landed before that verdict; a later one began another: nobody is known to have started the "
     "session that reviewed: refused.", ask_m(), "refused", "merge-independent", IND)
r = review()
kase("pointer-file-with-a-root-key-twice", r, repo(dict(SRC, **{POINTER: pointer(r, keys=[ROOT.pub, SPARE.pub, ROOT.pub])})), "define.pointer-form",
     "The pointer file holds the two first root keys of the record and one of them a second time: refused. The file names no key twice.",
     ASK_R, "refused", "pointer-form", RPT)

# ---- owed from the second review of this part: a START of the verdict's own commit; the root keys of the pointer file by their application ----
x = Rec(); x.gov("g0", DOC, by=BOTH); opens(x, "m1", M, team="rust", by=[ROOT]); submit(x, "s1", BU, [BUILDER])
start(x, "st1", M, "org.reviewer", "sess-1", by=[(ROOT, HAIL)], after=["m1"])
say(x, "v1", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1",
    after=["s1", "st1"], commit=len(x.commits) - 1)
claim(x, "c1", M, [ROOT], after=["v1"])
kase("critical-change-whose-reviewer-was-started-in-the-commit-of-the-verdict-a-turn-before", x, moved(x, files=CI), "define.session-started-by",
     "The change is critical. The START for the reviewer's session and the verdict of that session land in one commit, and the verdict names the "
     "START in after: the START is of the turn before the verdict's. It landed before the verdict and began the session; an owner sent it: allowed.",
     ask_m())
x = Rec(); x.gov("g0", DOC, by=BOTH); opens(x, "m1", M, team="rust", by=[ROOT]); submit(x, "s1", BU, [BUILDER])
start(x, "st1", M, "org.reviewer", "sess-1", by=[(ROOT, HAIL)], after=["m1"])
say(x, "v1", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), keys=[("verdict", "ready"), ("tier", "critical")], body=CITE, src=[W1], matter="m1",
    after=["s1"], commit=len(x.commits) - 1)
claim(x, "c1", M, [ROOT], after=["v1", "st1"])
kase("critical-change-whose-reviewer-was-started-in-the-turn-of-the-verdict", x, moved(x, files=CI), "define.session-started-by",
     "The same two hails in one commit, and the verdict does not name the START in after: both are of the first turn of their commit. The file of "
     "the START lies before the file of the verdict by the bytes of its path, and that decides nothing: a START of the verdict's own turn did not "
     "begin the session that sent it. Nobody is known to have started the reviewer of a critical change: refused.",
     ask_m(), "refused", "merge-independent", IND)
r = review()
kase("pointer-file-with-a-root-key-twice-under-two-applications", r, repo(dict(SRC, **{POINTER: pointer(r, keys=[ROOT.pub, SPARE.pub, OTHER_APP.pub])})),
     "define.pointer-form",
     "The pointer file holds the two first root keys of the record and, a third time, the key of the security key under another application. By its "
     "kind and its bytes that is the second root key again: the file names a key twice: refused, for its form.",
     ASK_R, "refused", "pointer-form", RPT)
kase("pointer-file-with-a-root-key-under-another-application", r, repo(dict(SRC, **{POINTER: pointer(r, keys=[ROOT.pub, OTHER_APP.pub])})),
     "define.pointer-record",
     "The pointer file holds two keys, none twice: the first root key, and the second under another application than the record writes for it. The "
     "first root keys are compared each as it is written, with its application: these are not the keys of the record: refused.",
     ASK_R, "refused", "pointer-record", RPT)

# ---------------------------------------------------------------------------------------------
# Where each roster case went: CARRIED old case -> the cases that carry it, and what changed; LATER_CODE old case -> why it has none here
# ---------------------------------------------------------------------------------------------
ROSTER_FILE = ("The roster kept its governing file in the repository it governed. In hail/2 the governance lies in the record, and the one "
               "file of a code repository that names it is the pointer file.")
TAG = ("The roster read the tag security off a tracker that a trailer of a commit named. In hail/2 the tag is of the matter of the "
       "submission, a matter of the organisation's own record.")
NO_CARRY = ("The roster carried commits of a lane in and judged their signatures where they landed. hail/2 carries nothing in: ")
CARRIED = {
    "discovery/023-empty-places-principal-push": (["bot-of-another-team-pushes-by-a-grant-in-this-team"], None),
    "discovery/024-empty-places-own-team-in": (["grant-in-a-team-that-does-not-list-the-repository"], None),
    "grants/007-branch-case": (["push-to-a-lane-written-in-other-letters"], None),
    "grants/008-branch-unassigned": (["push-to-a-lane-named-with-an-unassigned-code-point"], None),
    "grants/019-default-main": (["default-branch-is-pushed-under-no-grant"], None),
    "grants/020-default-Main": (["branch-that-folds-to-the-default-branch"], None),
    "grants/021-default-MAIN": (["branch-in-capitals-that-folds-to-the-default-branch"], None),
    "grants/022-same-short-name-heads": (["push-to-a-branch-that-the-grant-names-whole"], None),
    "grants/023-same-short-name-tags": (["tag-of-the-name-of-a-branch"], None),
    "merges/009-github-path": (["critical-change-claimed-by-a-holder-of-the-grant"], None),
    "merges/010-security-trailer": (["tier-of-a-change-under-a-matter-tagged-security"], TAG),
    "merges/036-security-elsewhere-tier-critical": (["tier-of-a-change-with-the-trailer-critical"], None),
    "merges/037-tier-records-trailer": (["tier-of-a-change-with-a-trailer-of-another-value"], None),
    "skills/019-filing-named-folder": (["tier-of-a-change-in-a-skill-folder-of-a-kind"], None),
    "tiers/001-protected": (["tier-of-a-change-to-the-pointer-file"], ROSTER_FILE),
    "tiers/002-trusted": (["tier-of-a-change-to-the-pinned-definition-of-a-kind"], None),
    "tiers/003-roster-file-comment": (["tier-of-a-change-to-the-pointer-file"], ROSTER_FILE),
    "tiers/004-github": (["tier-of-a-change-under-github"], None),
    "tiers/005-other-team-tag": (["tier-of-a-change-under-a-matter-tagged-security"], TAG),
    "tiers/006-view-only-source": (["tier-of-a-change-to-a-critical-path-of-the-record"],
                                   "The roster made the source of its own tool critical by rule. hail/2 names no tool: a deployment lists such paths among the "
                                   "critical paths of the record."),
    "tiers/007-source-case-alias": (["tier-of-a-change-to-a-path-that-folds-to-a-critical-one"], None),
    "tiers/008-full-case-fold": (["tier-of-a-path-that-folds-to-a-critical-one-by-a-full-folding"], None),
    "tiers/009-squash-revert-contract": (["tier-of-a-change-that-touched-a-critical-path-and-put-it-back"], None),
    "tiers/010-rename-out": (["tier-of-a-change-that-moves-a-file-out-of-a-critical-path"], None),
    "tiers/011-team-glob": (["tier-of-a-change-to-a-critical-path-of-the-team"], None),
    "tiers/012-team-repo-path": (["tier-of-a-change-to-a-critical-path-that-a-team-names-for-this-repository"], None),
    "tiers/014-tagged-trailer": (["tier-of-a-change-under-a-matter-tagged-security"], TAG),
    "tiers/016-brief-raises": (["tier-of-a-change-with-the-trailer-critical"], None),
    "tiers/017-brief-cannot-lower": (["tier-is-lowered-by-no-trailer"], None),
    "tiers/020-adjacent-module": (["tier-of-an-ordinary-change"], None),
    "tiers/021-own-build-script": (["tier-of-a-change-to-a-critical-path-of-the-team"], None),
    "tiers/022-own-entry-removed": (["tier-of-a-path-that-the-team-lists-no-more", "tier-of-that-path-while-the-team-listed-it"], None),
    "tiers/023-touch-and-revert": (["tier-of-a-change-that-touched-a-critical-path-and-put-it-back"], None),
    "tiers/024-merge-bases-0": (["tier-of-a-head-without-a-merge-base"], None),
    "tiers/025-merge-bases-2": (["tier-of-a-head-with-two-merge-bases"], None),
    "tiers/031-nested-settings": (["tier-of-a-nested-path-under-a-pattern-that-begins-with-two-asterisks"],
                                  "The roster made the settings folders of the harnesses it knew critical by rule. hail/2 names no harness: a deployment lists "
                                  "such patterns among the critical paths of the record."),
    "tiers/032-unicode-unassigned": (["tier-of-a-path-with-an-unassigned-code-point"], None),
    "tiers/033-empty-places-critical-paths": (["tier-of-a-path-that-is-critical-in-the-places-of-another-team", "tier-of-the-same-path-in-a-place-of-that-team"],
                                              "In the roster the repository of the governing file was a place for the critical paths of every team. In hail/2 "
                                              "the record governs code repositories from outside: a plain pattern of a team holds in the places of that team, "
                                              "and a team names another repository in a table."),
    "deciders/066-approval-not-review": (["critical-change-under-a-verdict-for-a-standard-one"],
                                         "The roster let a deciding person approve a change, which met no review. hail/2 knows a VERDICT alone: nothing but a "
                                         "verdict that says ready for the tier of the change lets it be merged."),
    "merges/013-commit-by-holder": (["merger-that-signed-a-commit-of-the-change"], None),
    "merges/014-tag-by-holder": (["record/merge-claim-by-the-reviewer"],
                                 "The roster read a READY off a tag and refused a merge whose holder had signed it. In hail/2 the claim of a merger who gave "
                                 "the verdict is void where it lands, in the record."),
    "merges/029-builder-own-tag": (["record/verdict-by-the-submitter"],
                                   "The roster read a READY off a tag. In hail/2 a verdict by the sender of the submission is void where it lands, in the record."),
    "merges/030-commit-unattributed": (["merge-that-a-standing-claim-allows", "change-with-an-unsigned-commit-of-an-unknown-name"],
                                       "The roster refused a merge that held a commit which no signature tied to a bot. hail/2 lets the commits of bots "
                                       "without a key in: the sender of the submission answers for every commit of the head (define.pins-a-head), an "
                                       "unsigned commit is tied by the identity it states, and one that states an identity of nobody breaks no fact "
                                       "(the Owner's word of 12 Dec 2026)."),
    "merges/043-two-builders-one-signs": (["reviewer-that-wrote-a-commit-of-the-change"], None),
    "tiers/026-review-same-bot": (["reviewer-that-wrote-a-commit-of-the-change", "record/verdict-by-the-submitter"], None),
    "tiers/027-review-different-bot": (["merge-that-a-standing-claim-allows"], None),
    "tiers/028-review-lead-started": (["critical-change-reviewed-in-a-session-that-a-writer-started", "critical-change-reviewed-in-a-session-that-its-submitter-started"], None),
    "tiers/029-review-owner-started": (["critical-change-reviewed-in-a-session-that-an-owner-started"], None),
    "tiers/030-review-lead-own-session": (["reviewer-that-wrote-a-commit-of-the-change"], None),
    "carrying-filings/109-rev66-c1-09": (["merge-whose-head-brings-another-pointer-file"],
                                         "The roster asked which tool's check had passed. hail/2 asks one check, of the pointer file at the head of the "
                                         "default branch and the record; that a guard runs it as set up before the change is the guard's duty (define.guard)."),
    "merges/008-own-tool-check": (["merge-whose-head-brings-another-pointer-file"],
                                  "The roster asked which tool's check had passed. hail/2 asks one check, of the pointer file at the head of the default "
                                  "branch and the record; that a guard runs it as set up before the change is the guard's duty (define.guard)."),
    "reading-chain/006-lane-roster-ignored": (["merge-whose-head-brings-another-pointer-file"], ROSTER_FILE),
    "tiers/018-check-computed-base": (["tier-of-a-change-to-the-pointer-file", "merge-whose-head-brings-another-pointer-file"], ROSTER_FILE),
    "skills/001-absent-local": (["skill-folder-that-is-not-there"], None),
    "skills/003-missing-skill-md-local": (["skill-folder-that-holds-no-skill-file", "skill-folder-without-its-skill-file"], None),
    "skills/007-symlink-local": (["skill-folder-that-is-itself-a-link"], None),
    "skills/009-submodule-local": (["skill-folder-that-is-itself-a-submodule"], None),
    "skills/013-linked-skill-md-local": (["skill-folder-whose-skill-file-is-a-link"], None),
    "skills/015-linked-support-local": (["skill-folder-with-a-link-in-it"], None),
    "skills/017-target-only-local": (["skill-folder-whose-skill-file-is-a-link"], None),
    "skills/028-folded-regular-folder": (["skill-folder-under-another-spelling"], None),
    "trusted-files/024-unused-kind-document": (["tier-of-a-change-to-the-pinned-definition-of-a-kind"],
                                               "The roster asked whether a bot used the kind. hail/2 makes the file of every kind's pinned definition a "
                                               "critical path, whoever uses the kind."),
    "discovery/003-folded-beside": (["second-path-that-folds-to-the-pointer-file"], ROSTER_FILE),
    "discovery/004-folded-instead": (["folded-name-in-place-of-the-pointer-file"], ROSTER_FILE),
    "discovery/007-no-place": (["repository-that-no-team-lists"], ROSTER_FILE),
    "discovery/015-not-toml-no-roster": (["pointer-file-that-is-no-toml"], ROSTER_FILE),
    "discovery/016-roster-not-table": (["pointer-file-whose-governance-is-no-table"], ROSTER_FILE),
    "discovery/018-roster-file-link": (["pointer-file-that-is-a-link"], ROSTER_FILE),
    "discovery/019-roster-file-submodule": (["pointer-file-that-is-a-submodule"], ROSTER_FILE),
    "discovery/008-unknown-default": (["default-branch-that-cannot-be-told", "push-where-the-default-branch-cannot-be-told"], None),
    "merges/002-parents-reversed": (["merge-with-its-parents-the-other-way-round"], None),
    "merges/003-third-parent": (["merge-with-a-third-parent"], None),
    "merges/004-head-not-ancestor": (["merge-of-a-head-that-does-not-descend-from-the-branch"], None),
    "merges/005-no-change": (["merge-of-nothing"], None),
    "merges/006-tree-differs": (["merge-whose-tree-is-not-the-tree-of-its-head"], None),
    "merges/007-head-moved": (["merge-made-on-a-head-that-the-branch-has-left"], None),
    "merges/012-tag-lower-tier": (["critical-change-under-a-verdict-for-a-standard-one"], None),
    "merges/015-merge-unsigned": (["merge-that-nobody-signed"], None),
    "merges/016-merge-signed-by-other": (["merge-signed-by-another-than-the-merger"], None),
    "merges/023-critical-merge-on-chain": (["critical-change-claimed-by-a-holder-of-the-grant"],
                                           "The roster let a merge that was on the chain already count. hail/2 asks the check of every merge whenever it is "
                                           "asked: a critical change that a holder of the grant merged is refused, before the branch moves and after."),
    "reading-chain/032-h5-owner-squash": (["move-by-a-commit-with-one-parent"],
                                          "The roster let the Owner land a change by a squash. In hail/2 the default branch moves by the merge commit "
                                          "alone, an owner's change too (the Owner's word: one merge claim before every merge)."),
    "reading-chain/033-h5-owner-rebase": (["move-by-a-commit-with-one-parent"],
                                          "The roster let the Owner land a change by a rebase. In hail/2 the default branch moves by the merge commit "
                                          "alone, an owner's change too (the Owner's word: one merge claim before every merge)."),
    "deciders/203-decider-merge-own-commit": (["member-that-merges-a-change-with-a-commit-of-their-own"], None),
    "deciders/205-decider-commit-merged": (["merge-by-a-bot-of-a-change-that-a-member-wrote"], None),
    "carried-signatures/107-rev66-c2-07": (["reviewer-that-wrote-a-commit-under-an-identity-since-retired"],
                                           NO_CARRY + "a commit of a change that states a retired identity is tied to the holder whose it was, and the merge "
                                           "is refused where that breaks a fact."),
    "carried-signatures/108-rev66-c2-08": (["change-signed-by-a-key-of-its-builder-that-was-retired"],
                                           NO_CARRY + "a commit of a change that an ended key signed is tied to the holder of that key, and breaks no fact "
                                           "by itself."),
    "carried-signatures/109-rev66-c2-09": (["later-check-of-a-merge-made-before-its-claim-fell"],
                                           NO_CARRY + "a merge is held to the head of the record that it names, and what stood there stays what it was "
                                           "made against."),
    "carried-signatures/204-historical-retirement": (["later-check-of-a-merge-made-before-its-claim-fell"],
                                                     NO_CARRY + "a merge is held to the head of the record that it names, and what stood there stays what "
                                                     "it was made against."),
    "merges/046-builder-key-replaced": (["change-signed-by-a-key-of-its-builder-that-was-retired"],
                                        "The roster judged the commits of a change with the keys in force where the merge landed, and refused a commit "
                                        "whose key had been replaced. In hail/2 an ended key still ties a commit to its holder, and the sender of the "
                                        "submission answers for every commit: the merge is allowed."),
    "merges/047-reviewer-key-replaced": (["merge-under-a-verdict-whose-key-was-retired-since"],
                                         "The roster read a READY off a tag and judged its signer where the merge landed. In hail/2 a verdict is a hail, "
                                         "judged where it lands: a key that is retired later takes nothing from it, and the merge is allowed."),
    "merges/018-until-ended": (["guard-finds-the-grant-to-merge-ended-with-its-matter"], None),
}
RECORDS = "The tier records is of a change to the files of a record and is said with the layout of a record, the fifth area."
PINNED = ("Revision 4 pins the definition of a kind by a hash and says of no check that it holds the file to that hash. This part makes the file a "
          "critical path and adds no rule; who holds the file to its hash is open and is named in the note of this part.")
ELSEWHERE = ("The roster read trackers of other repositories for a tag or a tier. In hail/2 the matter of a submission is a matter of the "
             "organisation's own record (define.submission-matter) and its tag is read there: no other record is read for the tier, and nothing "
             "is left to carry.")
BY_A_MERGE = ("hail/2 brings no hail into a record by a merge: the commits of a record have one parent each (define.record), a hail is judged "
              "where it lands, and a merge commit of a code repository brings code alone. Nothing is left to carry.")
LATER_CODE = {
    "grants/034-unlisted-forge": "The roster refused a request for an act it did not list. In hail/2 nobody can hold such an act: a governing hail that grants "
                                 "one is not judged (the rules of a body), and this part asks for forge.push and the merge alone. Nothing is left to carry.",
    "merges/024-record-folder-here": RECORDS,
    "merges/044-records-builder-tag": RECORDS,
    "tiers/019-tracker-only": RECORDS,
    "tiers/015-removes-security-tag": "The roster kept the tag security in a tracker file that a change could edit. In hail/2 the tag is set by a hail of the "
                                      "record and stays (the rules of matters): no change of code takes it away. Nothing is left to carry.",
    "sessions/022-start-before-critical-work": "Who may start a session is asked where its START lands (rule.start); what a session changes later is asked "
                                               "where its change is merged. Nothing ties the two, and nothing is left to carry.",
    "skills/005-outside-local": "The roster held skill folders to a fixed place. hail/2 lets a kind name a skill folder anywhere in a repository of the "
                                "record (define.skills), and it is a critical path wherever it lies. Nothing is left to carry.",
    "skills/011-duplicate-local": "The roster refused a kind that listed one folder twice. hail/2 holds every entry of the list to the same facts; a folder "
                                  "listed twice is asked twice and answers alike. Nothing is left to carry.",
    "trusted-files/002-folded-collision": PINNED,
    "trusted-files/004-kind-mismatch": PINNED,
    "trusted-files/005-absent": PINNED,
    "trusted-files/006-symlink": PINNED,
    "trusted-files/007-submodule": PINNED,
    "merges/034-security-tracker-elsewhere": ELSEWHERE,
    "merges/035-security-tracker-elsewhere-unreadable": ELSEWHERE,
    "merges/038-brief-tier-elsewhere": ELSEWHERE,
    "carrying-permission/111-rev66-c6-11": BY_A_MERGE,
    "deciders/076-rev66-c7-06": BY_A_MERGE,
    "deciders/077-rev66-c7-07": BY_A_MERGE,
    "deciders/201-rev66-owner-merged-answer": BY_A_MERGE,
}
