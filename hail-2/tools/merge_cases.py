# The cases of review and merge in the record: the submission, the verdict on it and the merge claim (rule.submission, rule.verdict,
# rule.merge-claim). Read by make_record_cases.py after filers_cases.py. Every expected result is written by hand from the rule text.
# ruff: noqa
AUDITK, REVK, MERGK = Key("auditor"), Key("reviewer"), Key("merger")
AUD, REV, MRG = "audit.auditor sess-1", "org.reviewer sess-1", "rust.merger sess-1"
W1, W2, WX = "rust@" + "1a" * 20, "rust@" + "2b" * 20, "elsewhere@" + "3c" * 20
WFILE = "rust:src/lib.rs@" + "1a" * 20 + " sha256 " + "4d" * 32
RSU, RVE, RMC = "rule.submission", "rule.verdict", "rule.merge-claim"
HSUB, HVER, HMC, HSPENT, ENDED = "h-submission", "h-verdict", "h-merge-claim", "h-merge-claim-spent", "h-grant-ended"
CITE = ("The change is at [src#1].",)
PUSH_IN = {"act": "forge.push", "in": ["rust"], "branches": ["lane/*"]}
REVIEW_IN = {"act": "forge.review", "in": ["rust"]}
MERGE_IN = {"act": "forge.merge", "in": ["rust"], "after": "ready"}


def MG(**record):
    """An organisation's record with enforced signing, as O(): the team rust, whose place is the repository rust; a builder that may push
    there; and beside them an audit team with its principal, a bot that may review for rust, and a bot that may merge into it."""
    d = O(**record)
    d["teams"]["audit"] = {"audit": True, "principal": "audit.auditor"}
    d["bots"]["audit.auditor"] = {"answered-by": "audit", "role": "principal", "kind": "planner", "signing-required": True, "keys": {"signing": AUDITK.pub}}
    d["bots"]["org.reviewer"] = {"answered-by": "org", "kind": "builder", "keys": {"signing": REVK.pub}, "grants": [dict(REVIEW_IN)]}
    d["bots"]["rust.merger"] = {"answered-by": "rust", "kind": "builder", "keys": {"signing": MERGK.pub}, "grants": [dict(MERGE_IN)]}
    return d


def review(doc=None):
    """A record of that kind and a matter that the owner opened."""
    r = Rec(); r.gov("g0", doc if doc is not None else MG(), by=BOTH); opens(r, "m1", M, team="rust", by=[ROOT])
    return r


def submit(r, name, frm, by, head=W1, matter="m1", to="org.reviewer", **kw):
    """A REQUEST whose first source is the head."""
    kw.setdefault("after", [matter] if matter in r.hails else ["g0"])
    kw.setdefault("ask", "Review the change at [src#1] and say whether it is ready.")
    return say(r, name, frm, by, marker="REQUEST", to=to, src=[head], matter=matter, **kw)


def verdict_on(r, name, frm, by, sub="s1", says="ready", head=W1, matter="m1", to="rust.builder", **kw):
    """A VERDICT that names the submission, with its matter and its first source."""
    kw.setdefault("after", [sub])
    return say(r, name, frm, by, marker="VERDICT", to=to, re=(sub,), keys=[("verdict", says)] + ([("tier", "standard")] if says == "ready" else []),
               body=CITE, src=[head], matter=matter, **kw)


def claim(r, name, frm, by, ver="v1", head=W1, matter="m1", to="org.reviewer", **kw):
    """A WILCO that names the verdict, with its matter and its first source."""
    kw.setdefault("after", [ver])
    return say(r, name, frm, by, marker="WILCO", to=to, re=(ver,), body=CITE, src=[head], matter=matter, **kw)


def cg(name, r, rule, about, results, subs, head="g0", **kw):
    case(name, r, rule, about, head=head, results=results, every=True, submissions=subs, **kw)


def sb(name="s1", head=W1, ready=(), by=None, withdrawn=False, matter="m1"):
    return (name, head, matter, withdrawn, list(ready), by)


CHM = ("The roster judged a merge commit, with the right to merge and the READY read where the commit landed. hail/2 splits it: the claim is a "
       "hail of the record and is judged here, where it lands; the merge commit is held to the claim where merges are checked.")
CHV = ("The roster read a READY off a signed tag on the reviewed head. In hail/2 a ready is a VERDICT of the record on a submission that pins "
       "the head, with the same first source.")
CHN = ("The roster refused the merge for want of a READY. In hail/2 a WILCO that names no verdict on a submission claims no merge, so that no "
       "merge can lean on it; that a merge without a standing claim is refused is asked where merges are checked.")
PART2 = "Asked where the merge commit is checked, the second part of this area: "
LATER.update({
    "deciders/203-decider-merge-own-commit": PART2 + "that the merger wrote no commit of the change is read off the commits.",
    "deciders/205-decider-commit-merged": PART2 + "whose commits a change holds is read off the commits.",
    "merges/002-parents-reversed": PART2 + "the parents of the merge commit.",
    "merges/003-third-parent": PART2 + "the parents of the merge commit.",
    "merges/004-head-not-ancestor": PART2 + "that the base is an ancestor of the reviewed head.",
    "merges/005-no-change": PART2 + "that the reviewed head is not the base.",
    "merges/006-tree-differs": PART2 + "that the tree of the merge commit is the tree of the reviewed head.",
    "merges/007-head-moved": PART2 + "that the branch moves from the base that was checked.",
    "merges/012-tag-lower-tier": PART2 + "the tier of a change is worked out from its paths and commits; that a verdict states a tier is a rule of one hail.",
    "merges/015-merge-unsigned": PART2 + "the signature of the merge commit. That the claim is signed by its own sender is held here.",
    "merges/016-merge-signed-by-other": PART2 + "the signature of the merge commit. That the claim is signed by its own sender is held here.",
    "merges/023-critical-merge-on-chain": PART2 + "the tier of a change, and who merges a critical one.",
    "merges/027-tracker-ready-only": "hail/2 reads no tracker. A ready is a VERDICT of the record that the rule verdict lets stand, and nothing else (define.verdict-in-force); nothing of a tracker is left to carry.",
    "reading-chain/032-h5-owner-squash": PART2 + "a merge commit has the base and the reviewed head as its parents; a squash is none.",
    "reading-chain/033-h5-owner-rebase": PART2 + "a merge commit has the base and the reviewed head as its parents; a rebase is none.",
})
OWN, BLT, RVW, ADT, MGR = SG(M, ROOT), SG("rust.builder", BUILDER), SG("org.reviewer", REVK), SG("audit.auditor", AUDITK), SG("rust.merger", MERGK)

# ---------------------------------------------------------------------------------------------
# The submission
# ---------------------------------------------------------------------------------------------
r = review(); submit(r, "s1", BU, [BUILDER])
cg("submission-by-a-bot-that-may-push", r, RSU,
   "A bot that holds a grant of forge.push for the team of the repository asks a change in: a REQUEST whose first source is the head, under a matter "
   "of the record, signed with the bot's own key. It is a submission.", {"g0": ST, "m1": OWN, "s1": BLT}, [sb()])
r = review(); submit(r, "s1", M, [ROOT])
cg("submission-by-an-owner", r, RSU, "An owner submits a head. An owner needs no grant.", {"g0": ST, "m1": OWN, "s1": OWN}, [sb()])
r = review(); submit(r, "s1", A, [ALEX])
cg("submission-by-a-member-of-the-team", r, RSU,
   "A member submits a head to the repository that one of the member's teams names among its places.", {"g0": ST, "m1": OWN, "s1": SG(A, ALEX)}, [sb()])
r = review(); submit(r, "s1", PL, [PLANNER])
cg("submission-by-a-bot-without-the-grant", r, RSU,
   "The lead of the team has a key and no grant of forge.push. Its REQUEST pins a head of the team's repository: it is held to the rule of a "
   "submission and is void, where it lands.", {"g0": ST, "m1": OWN, "s1": HSUB}, [], fact="submission-by")
DOCS = put(put(put(MG(), ("teams", "docs"), {"lead": "docs.lead"}),
               ("bots", "docs.lead"), {"answered-by": "docs", "role": "lead", "kind": "planner", "signing-required": True, "keys": {"signing": LEAD.pub}}),
           ("people", "bo"), {"role": "member", "first-key": dict(mb.FIRST, id="bo-1", public=BO.pub), "teams": ["docs"]})
r = review(DOCS); submit(r, "s1", "person.bo", [BO])
cg("submission-by-a-member-of-another-team", r, RSU,
   "A member whose one team does not name the repository among its places submits a head to it: void.",
   {"g0": ST, "m1": OWN, "s1": HSUB}, [], fact="submission-by")
r = review(put(DOCS, ("bots", "rust.builder", "grants"), [dict(PUSH_IN, **{"in": ["docs"]})])); submit(r, "s1", BU, [BUILDER])
cg("submission-under-a-grant-for-another-team", r, RSU,
   "The builder's grant of forge.push names a team that does not name the repository among its places: it gives no right to submit there.",
   {"g0": ST, "m1": OWN, "s1": HSUB}, [], fact="submission-by")
r = review(); submit(r, "s1", BU, [BUILDER], matter=None)
cg("submission-that-names-no-matter", r, RSU, "A REQUEST that pins a head names no matter: void.",
   {"g0": ST, "m1": OWN, "s1": HSUB}, [], fact="submission-matter")
r = review(); submit(r, "s1", BU, [BUILDER], matter=ELSE)
cg("submission-under-a-matter-of-another-record", r, RSU,
   "A REQUEST that pins a head names a matter of another record. The rule matter lets it stand, for it does nothing to a matter here; the rule "
   "of a submission asks for a matter that this record can read.", {"g0": ST, "m1": OWN, "s1": HSUB}, [], fact="submission-matter")
r = review(); opens(r, "m2", M, team="rust", by=[ROOT])
then(r, put(MG(), ("bots", "rust.builder", "grants"), [dict(PUSH_IN, until=r.ref("m2"))]), after=["g0", "m2"])
of(r, "x1", M, "m2", status="closed", by=[ROOT], after=["m2", "g1"]); submit(r, "s1", BU, [BUILDER], after=["m1", "x1"])
cg("submission-under-a-grant-that-has-ended", r, RSU,
   "The builder's grant of forge.push runs until a matter, and that matter is closed before the REQUEST lands: the grant is in force no more.",
   {"g0": ST, "m1": OWN, "m2": OWN, "g1": ST, "x1": OWN, "s1": ENDED}, [], head="g1", fact="submission-by-in-force")
r = review(); submit(r, "s1", PL, [PLANNER], head=WFILE)
cg("request-whose-first-source-is-a-file-pins-no-head", r, "define.pins-a-head",
   "The lead, which may not submit, sends a REQUEST whose first source is a file at a commit of the team's repository. It pins no head: it is "
   "an ordinary request and stands.", {"g0": ST, "m1": OWN, "s1": SG("rust.planner", PLANNER)}, [])
r = review(); submit(r, "s1", PL, [PLANNER], head=WX)
cg("request-that-cites-a-head-of-no-team-s-place-pins-no-head", r, "define.pins-a-head",
   "A REQUEST whose first source is a commit of a repository that no team names among its places. It pins no head and stands.",
   {"g0": ST, "m1": OWN, "s1": SG("rust.planner", PLANNER)}, [])
r = review(); say(r, "s1", PL, [PLANNER], marker="REQUEST", to="org.reviewer", src=[WFILE, W1], matter="m1", after=["m1"], ask="Read [src#1] at [src#2].")
cg("request-that-cites-the-head-second-pins-no-head", r, "define.pins-a-head",
   "The head of the team's repository is the second source of the REQUEST, a file the first. Only the first source pins a head: it stands.",
   {"g0": ST, "m1": OWN, "s1": SG("rust.planner", PLANNER)}, [])
r = Rec(); r.gov("g0", mb.without_keys(MG())); opens(r, "m1", M, team="rust"); submit(r, "s1", PL, ())
cg("request-in-a-record-without-root-keys-pins-no-head", r, "define.pins-a-head",
   "The record names no root keys. A REQUEST of the lead, which may not submit, cites a head of the team's repository first: in such a record "
   "nothing is a submission, and it stands as any request.", {"g0": ST, "m1": UN, "s1": UN}, [])
r = review(); submit(r, "s1", HE, [PLANNER])
cg("submission-vouched-for", r, RC,
   "A bot without a key sends a REQUEST that pins a head, and the filer of its team signs it. A submission is signed by its own sender: who "
   "submits answers for every commit of the change. Void, by the rule cover.", {"g0": ST, "m1": OWN, "s1": INDEP}, [], fact="signed-directly")
LOOSE = put(cut(MG(signing="optional"), ("teams", "rust", "filers")), ("bots", "rust.planner", "grants"), [{"act": "hail.message", "to": ["rust.*"]}])
r = review(LOOSE); say(r, "n1", HE, to="rust.planner", after=["m1"]); submit(r, "s1", HE, (), after=["m1"])
cg("submission-unsigned-where-signing-is-optional", r, RC,
   "Signing is optional, and a bot without a key, in a team that names no filer, is heard unsigned: its plain hail stands. Its REQUEST that pins "
   "a head needs a signature, whatever the signing of the record: void.",
   {"g0": ST, "m1": OWN, "n1": UN, "s1": SIGN}, [], fact="covered")
NOPLACE = cut(LOOSE, ("teams", "rust", "places"))
r = Rec(); r.gov("g0", NOPLACE, by=BOTH); opens(r, "m1", M, team="rust", by=[ROOT])
say(r, "q0", M, [ROOT], after=["m1"], at=3); say(r, "q1", M, [ROOT], after=["q0"], at=4, commit=2)
submit(r, "s1", HE, (), after=["m1", "q1"], at=5, commit=2); say(r, "p0", M, [ROOT], after=["m1"], at=6, commit=2)
r.gov("g1", LOOSE, sup="g0", after=["g0", "p0"], by=[ROOT], at=7, commit=2)
cg("submission-that-stood-unsigned-where-it-landed", r, RSU,
   "One commit brings a governing hail that makes the repository a place of the team, and a REQUEST of a bot without a key whose first source is "
   "a head of that repository. The governing hail waits for a file of a later path, so the REQUEST lands before it: by the order of landing it "
   "pins no head, needs no signature and stands unsigned. By the turns the governing hail is of the turn before it, and there it pins a head. "
   "The rule of a submission asks what the rule cover found: it stood unsigned, and is void.",
   {"g0": ST, "m1": OWN, "q0": OWN, "q1": OWN, "s1": HSUB, "p0": OWN, "g1": ST}, [], head="g1", fact="submission-signed")
NOPLACE2 = cut(MG(signing="optional"), ("teams", "rust", "places"))
r = Rec(); r.gov("g0", NOPLACE2, by=BOTH); opens(r, "m1", M, team="rust", by=[ROOT])
say(r, "q0", M, [ROOT], after=["m1"], at=3); say(r, "q1", M, [ROOT], after=["q0"], at=4, commit=2)
submit(r, "s1", HE, [PLANNER], after=["m1", "q1"], at=5, commit=2); say(r, "p0", M, [ROOT], after=["m1"], at=6, commit=2)
r.gov("g1", MG(signing="optional"), sup="g0", after=["g0", "p0"], by=[ROOT], at=7, commit=2)
cg("submission-that-stood-vouched-for-where-it-landed", r, RSU,
   "The same commit, in a record whose team names its filer: the REQUEST of the bot without a key is signed by the filer. By the order of landing "
   "it pins no head, and stands vouched for as any hail of the bot. By the turns it pins a head. The rule of a submission asks whether its own "
   "sender signed it where it landed: a filer did, and it is void.",
   {"g0": ST, "m1": OWN, "q0": OWN, "q1": OWN, "s1": HSUB, "p0": OWN, "g1": ST}, [], head="g1", fact="submission-signed")

# ---------------------------------------------------------------------------------------------
# The verdict on a submission
# ---------------------------------------------------------------------------------------------
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK])
cg("verdict-by-a-bot-that-may-review", r, RVE,
   "A bot that holds a grant of forge.review for the team of the repository says ready to a submission, with its matter and its first source.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW}, [sb(ready=["v1"])], carries=["grants/030-ready-true"], changed=CHV)
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", AUD, [AUDITK])
cg("verdict-by-the-principal-of-the-audit-team", r, RVE, "The principal of the audit team reviews by rule, with no grant.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": ADT}, [sb(ready=["v1"])])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", M, [ROOT])
cg("verdict-by-an-owner", r, RVE, "An owner reviews by rule.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": OWN}, [sb(ready=["v1"])])
r = review(); submit(r, "s1", M, [ROOT]); verdict_on(r, "v1", M, [ROOT], to="person.morgan")
cg("verdict-by-the-submitter", r, RVE, "The owner submits a head and says ready to it. Nobody reviews their own change: the VERDICT is void.",
   {"g0": ST, "m1": OWN, "s1": OWN, "v1": INDEP}, [sb()], fact="verdict-independent")
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", PL, [PLANNER])
cg("verdict-by-a-bot-without-the-grant", r, RVE, "The lead of the team has no grant of forge.review and is no principal of the audit team: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": HVER}, [sb()], fact="verdict-by")
r = review(put(DOCS, ("bots", "org.reviewer", "grants"), [dict(REVIEW_IN, **{"in": ["docs"]})])); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK])
cg("verdict-under-a-grant-for-another-team", r, RVE,
   "The reviewer's grant of forge.review names a team that does not name the repository among its places: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": HVER}, [sb()], fact="verdict-by")
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK], head=W2)
cg("verdict-of-another-head", r, RVE, "The VERDICT names the submission, and its first source is another commit: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": HVER}, [sb()], fact="verdict-fits", carries=["merges/011-tag-other-commit"], changed=CHV)
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK], head="org@" + "1a" * 20)
cg("verdict-of-another-repository", r, RVE, "The VERDICT names the submission, and its first source is the same commit id in another repository: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": HVER}, [sb()], fact="verdict-fits", carries=["merges/028-tag-other-repository"], changed=CHV)
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", A, [ALEX])
cg("verdict-by-a-member", r, RVE, "A member who is no owner says ready to a submission. An owner reviews by rule; a member does not: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": HVER}, [sb()], fact="verdict-by", carries=["merges/045-decider-tag"],
   changed="The roster let no decider sign a verdict tag. In hail/2 an owner reviews by rule and a member does not.")
r = review(); opens(r, "m2", M, team="rust", by=[ROOT]); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK], matter="m2", after=["s1", "m2"])
cg("verdict-of-another-matter", r, RVE, "The VERDICT names the submission and another matter of the record: void.",
   {"g0": ST, "m1": OWN, "m2": OWN, "s1": BLT, "v1": HVER}, [sb()], fact="verdict-fits")
r = review(); opens(r, "m2", M, team="rust", by=[ROOT])
then(r, put(MG(), ("bots", "org.reviewer", "grants"), [dict(REVIEW_IN, until=r.ref("m2"))]), after=["g0", "m2"])
submit(r, "s1", BU, [BUILDER], after=["m1", "g1"]); of(r, "x1", M, "m2", status="closed", by=[ROOT], after=["m2", "g1"])
verdict_on(r, "v1", REV, [REVK], after=["s1", "x1"])
cg("verdict-under-a-grant-that-has-ended", r, RVE,
   "The reviewer's grant of forge.review runs until a matter that is closed before the VERDICT lands: void.",
   {"g0": ST, "m1": OWN, "m2": OWN, "g1": ST, "s1": BLT, "x1": OWN, "v1": ENDED}, [sb()], head="g1", fact="verdict-by-in-force")
r = review(); submit(r, "s1", BU, [BUILDER]); submit(r, "s2", BU, [BUILDER], head=W2, sup="s1", after=["m1", "s1"]); verdict_on(r, "v1", REV, [REVK])
cg("verdict-on-a-withdrawn-submission-is-on-none", r, "define.verdict-on",
   "The builder submits another head and withdraws the first submission with the same hail. A VERDICT that then names the first is a verdict on "
   "no submission: no rule of review asks anything of it, it stands, and it gives nothing to a merge.",
   {"g0": ST, "m1": OWN, "s1": BLT, "s2": BLT, "v1": RVW}, [sb(withdrawn=True), sb("s2", W2)])

def late_keys(chain):
    """A record whose first governing hail names no root keys, and a matter. Then one commit: a governing hail that names the root keys and
    gives every key, which waits for a file of a late path and so lands late; and a chain of plain hails of early paths, each naming the one
    before it, so that a hail which names the last of them is of a later turn than the governing hail and still lands before it."""
    r = Rec(); r.gov("g0", mb.without_keys(MG())); opens(r, "m1", M, team="rust")
    say(r, "p0", M, after=["m1"], at=20); r.gov("g1", MG(signing="optional"), sup="g0", after=["g0", "p0"], by=BOTH, at=21, commit=2)
    for i in range(chain):
        say(r, "q%d" % i, M, after=["q%d" % (i - 1) if i else "m1"], at=3 + i, commit=2)
    return r


r = late_keys(3); submit(r, "s1", BU, [BUILDER], after=["m1", "g1"], at=22, commit=2)
verdict_on(r, "v1", REV, [REVK], after=["q2"], at=6, commit=2)
cg("verdict-that-stood-unsigned-where-it-landed", r, RVE,
   "One commit brings the governing hail that names the root keys, a submission that names that governing hail in after, and a VERDICT on the "
   "submission that names neither in after. The governing hail waits for a file of a later path; the VERDICT, of an early path, lands before "
   "it: by the order of landing the record names no root keys there, the VERDICT needs no signature, and its block counts for nothing. By the "
   "turns it comes after the submission, and is a verdict on it. The rule verdict asks what the rule cover found: it stood unsigned, and is void.",
   {"g0": ST, "m1": UN, "q0": UN, "q1": UN, "q2": UN, "v1": HVER, "p0": UN, "g1": ST, "s1": BLT}, [sb()], head="g1", fact="verdict-signed")

# ---------------------------------------------------------------------------------------------
# Which verdict is in force
# ---------------------------------------------------------------------------------------------
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK]); verdict_on(r, "v2", AUD, [AUDITK], says="blocked", after=["s1", "v1"])
cg("ready-and-a-later-block", r, "define.verdict-in-force", "A reviewer says ready; later the audit principal says blocked. Both stand, and the ready "
   "is in force no more.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "v2": ADT}, [sb()])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", AUD, [AUDITK], says="blocked"); verdict_on(r, "v2", REV, [REVK], after=["s1", "v1"])
cg("block-and-a-later-ready", r, "define.verdict-in-force", "The audit principal says blocked; later a reviewer says ready. The ready is in force: a "
   "later ready stands over an earlier block, whoever gave it.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": ADT, "v2": RVW}, [sb(ready=["v2"])])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK]); verdict_on(r, "v2", AUD, [AUDITK], says="changes-requested", commit=3)
cg("ready-and-changes-requested-of-one-turn", r, "define.verdict-in-force",
   "One commit brings two verdicts on one submission, neither naming the other: ready, and changes-requested. Verdicts are in no tie and both "
   "stand. Nothing says which came first, so the ready is not in force.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "v2": ADT}, [sb()])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK]); verdict_on(r, "v2", AUD, [AUDITK], after=["s1", "v1"])
cg("two-reviewers-say-ready", r, "define.verdict-in-force", "Two reviewers say ready, one after the other: both verdicts are in force.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "v2": ADT}, [sb(ready=["v1", "v2"])])

# ---------------------------------------------------------------------------------------------
# The merge claim
# ---------------------------------------------------------------------------------------------
def ready(doc=None, by_s=(BU, [BUILDER]), by_v=(REV, [REVK])):
    """A submission by the builder and a ready on it by the reviewer."""
    r = review(doc); submit(r, "s1", *by_s); verdict_on(r, "v1", *by_v)
    return r


r = ready(); claim(r, "c1", M, [ROOT])
cg("merge-claim-by-an-owner", r, RMC, "An owner claims the merge of a head that a reviewer called ready: a WILCO that names the verdict, with its "
   "matter and its first source.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": OWN}, [sb(ready=["v1"], by="c1")],
   carries=["reading-chain/031-h5-owner-merge"], changed=CHM)
r = ready(); claim(r, "c1", MRG, [MERGK])
cg("merge-claim-by-a-bot-that-may-merge", r, RMC, "A bot that holds a grant of forge.merge for the team of the repository claims the merge.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": MGR}, [sb(ready=["v1"], by="c1")], carries=["merges/001-holder-merge"], changed=CHM)
r = ready(); claim(r, "c1", A, [ALEX])
cg("merge-claim-by-a-member-who-may-merge", r, RMC, "A member who holds a grant of forge.merge for the team claims the merge.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": SG(A, ALEX)}, [sb(ready=["v1"], by="c1")], carries=["deciders/202-decider-merge"], changed=CHM)
r = ready(); claim(r, "c1", PL, [PLANNER])
cg("merge-claim-by-one-without-the-grant", r, RMC, "The lead of the team holds no grant of forge.merge: its claim is void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": HMC}, [sb(ready=["v1"])], fact="merge-claim-by")
r = ready(put(DOCS, ("bots", "rust.merger", "grants"), [dict(MERGE_IN, **{"in": ["docs"]})])); claim(r, "c1", MRG, [MERGK])
cg("merge-claim-under-a-grant-for-another-team", r, RMC,
   "The merger's grant of forge.merge names a team that does not name the repository among its places: it gives no right to merge there.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": HMC}, [sb(ready=["v1"])], fact="merge-claim-by",
   carries=["deciders/204-decider-merge-outside-scope", "merges/017-in-team-no-place"], changed=CHM)
r = ready(by_v=(M, [ROOT])); claim(r, "c1", M, [ROOT])
cg("merge-claim-by-the-reviewer", r, RMC, "The owner says ready and then claims the merge. Who reviewed does not merge: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": OWN, "c1": INDEP}, [sb(ready=["v1"])], fact="merge-claim-independent")
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK], says="changes-requested"); claim(r, "c1", M, [ROOT])
cg("merge-claim-on-a-verdict-that-does-not-say-ready", r, RMC, "The verdict says changes-requested: no merge can be claimed on it.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": HSPENT}, [sb()], fact="merge-claim-open")
r = ready(); verdict_on(r, "v2", AUD, [AUDITK], says="blocked", after=["s1", "v1"]); claim(r, "c1", M, [ROOT], after=["v1", "v2"])
cg("merge-claim-after-a-block", r, RMC, "A ready, then a block by another reviewer, then a claim on the ready: the ready is in force no more.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "v2": ADT, "c1": HSPENT}, [sb()], fact="merge-claim-open")
r = ready(); of(r, "x1", M, "m1", status="closed", by=[ROOT], after=["m1", "v1"]); claim(r, "c1", M, [ROOT], after=["v1", "x1"])
cg("merge-claim-where-the-matter-is-closed", r, RMC, "The matter of the submission is closed before the claim lands: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "x1": OWN, "c1": HSPENT}, [sb(ready=["v1"])], fact="merge-claim-open")
r = ready(); claim(r, "c1", M, [ROOT]); claim(r, "c2", MRG, [MERGK], after=["v1", "c1"])
cg("second-merge-claim", r, RMC, "The first claim stands. A second claim on the same verdict is void: the first claim wins.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": OWN, "c2": HSPENT}, [sb(ready=["v1"], by="c1")], fact="merge-claim-open")
r = ready(); verdict_on(r, "v2", AUD, [AUDITK], after=["s1", "v1"]); claim(r, "c1", M, [ROOT], after=["v1", "v2"])
claim(r, "c2", MRG, [MERGK], ver="v2", to="audit.auditor", after=["v2", "c1"])
cg("second-merge-claim-on-another-verdict-of-the-submission", r, RMC,
   "Two reviewers said ready. A claim on the first verdict stands; a claim on the second is void. Claims are counted by the submission: a head is "
   "merged once.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "v2": ADT, "c1": OWN, "c2": HSPENT}, [sb(ready=["v1", "v2"], by="c1")],
   fact="merge-claim-open")
r = ready(); claim(r, "c1", M, [ROOT]); claim(r, "c2", MRG, [MERGK], commit=4)
cg("two-merge-claims-of-one-turn", r, RMC, "One commit brings two claims on one verdict, neither naming the other. Nothing says which came first: "
   "both are void, and the merge is unclaimed.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": (DTIE, "c2"), "c2": (DTIE, "c1")},
   [sb(ready=["v1"])], fact="merge-claim-no-tie")
r = ready(); claim(r, "c1", M, [ROOT], head=W2)
cg("merge-claim-of-another-head", r, RMC, "The claim names the verdict, and its first source is another commit: void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": HMC}, [sb(ready=["v1"])], fact="merge-claim-fits")
r = review(); opens(r, "m2", M, team="rust", by=[ROOT])
then(r, put(MG(), ("bots", "rust.merger", "grants"), [dict(MERGE_IN, until=r.ref("m2"))]), after=["g0", "m2"])
submit(r, "s1", BU, [BUILDER], after=["m1", "g1"]); verdict_on(r, "v1", REV, [REVK])
of(r, "x1", M, "m2", status="closed", by=[ROOT], after=["m2", "g1"]); claim(r, "c1", MRG, [MERGK], after=["v1", "x1"])
cg("merge-claim-under-a-grant-that-has-ended", r, RMC,
   "The merger's grant of forge.merge runs until a matter that is closed before the claim lands: the right works no more.",
   {"g0": ST, "m1": OWN, "m2": OWN, "g1": ST, "s1": BLT, "v1": RVW, "x1": OWN, "c1": ENDED}, [sb(ready=["v1"])], head="g1",
   fact="merge-claim-by-in-force")
r = ready(); submit(r, "s2", BU, [BUILDER], head=W2, sup="s1", after=["m1", "s1"]); claim(r, "c1", M, [ROOT], after=["v1", "s2"])
cg("merge-claim-on-a-withdrawn-submission", r, RMC,
   "A reviewer said ready. The builder then submits another head and withdraws the first submission. A claim on the verdict is void: nothing of "
   "a withdrawn submission is merged.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "s2": BLT, "c1": HSPENT},
   [sb(ready=["v1"], withdrawn=True), sb("s2", W2)], fact="merge-claim-open")
r = ready(); claim(r, "c1", HE, [PLANNER])
cg("merge-claim-vouched-for", r, RC,
   "A bot without a key sends a WILCO that names a VERDICT, and the filer of its team signs it. The record gives no bot without a key the right "
   "to merge; the rule cover asks before that: a WILCO that names a VERDICT is signed by its own sender. Void.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": INDEP}, [sb(ready=["v1"])], fact="signed-directly")
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK], at=9); claim(r, "c1", HE, [PLANNER], after=["s1"], at=5, commit=3)
cg("wilco-that-names-a-verdict-of-a-later-path-is-vouched-for", r, "define.covered",
   "One commit brings a VERDICT and a WILCO of a bot without a key that names it in re, vouched for by the filer of its team; the WILCO lies at "
   "the earlier path and lands first. A WILCO must be signed by its own sender where it names a VERDICT that landed before it; this one names a "
   "file that has not landed. It is covered as any hail of the bot, and stands. It is of the verdict's turn, finds no verdict, and claims nothing.",
   {"g0": ST, "m1": OWN, "s1": BLT, "c1": VO("rust.planner", PLANNER), "v1": RVW}, [sb(ready=["v1"])])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK]); claim(r, "c1", M, [ROOT], after=["s1"], commit=3)
cg("claim-on-a-verdict-of-its-own-turn-claims-nothing", r, "define.merge-claim",
   "One commit brings a verdict and a WILCO that names it in re and not in after. The WILCO is of the verdict's turn and finds no verdict: it "
   "claims no merge and stands as any receipt.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": OWN}, [sb(ready=["v1"])])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, ()); claim(r, "c1", M, [ROOT])
cg("claim-on-an-unsigned-verdict-claims-nothing", r, "define.names-void",
   "The VERDICT carries no block and is void by the rule cover. A WILCO that names it names no verdict on a submission: it claims no merge, "
   "and stands as any receipt. No hail is marked for naming a void one.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": SIGN, "c1": OWN}, [sb()],
   carries=["grants/031-ready-false", "merges/025-tag-unsigned"], changed=CHN)
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [BUILDER]); claim(r, "c1", M, [ROOT])
cg("claim-on-a-verdict-signed-with-another-s-key-claims-nothing", r, "define.names-void",
   "The VERDICT of the reviewer carries a block of the builder's key and none of its own: void by the rule cover. A WILCO that names it claims "
   "no merge.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": SIGN, "c1": OWN}, [sb()], carries=["merges/026-tag-other-key"], changed=CHN)
r = ready(); claim(r, "c1", M, [ROOT]); submit(r, "s2", BU, [BUILDER], head=W2, sup="s1", after=["m1", "s1"], commit=4)
cg("merge-claim-and-withdrawal-of-one-turn", r, RMC,
   "One commit brings a claim on the verdict and a hail of the builder that withdraws the submission. Both would change the submission, and "
   "nothing says which came first: both are void.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": (DTIE, "s2"), "s2": (DTIE, "c1")},
   [sb(ready=["v1"])], fact="merge-claim-no-tie")
r = review(); submit(r, "s1", BU, [BUILDER], keys=DUE); verdict_on(r, "v1", AUD, [AUDITK]); claim(r, "c1", M, [ROOT], to="audit.auditor")
say(r, "x1", BU, [BUILDER], marker="EXPIRE", to="org.reviewer", re=("s1",), after=["s1"], commit=4)
cg("merge-claim-and-expire-of-the-submission-of-one-turn", r, RMC,
   "The submission gives a time by which the reviewer is to answer, and the time has passed. The principal of the audit team called the head "
   "ready; the reviewer that the submission is to still owes its answer. One commit brings the owner's claim on the verdict and the "
   "builder's EXPIRE of the submission. Both would change the submission, and nothing says which came first: both are void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": ADT, "c1": (DTIE, "x1"), "x1": (DTIE, "c1")}, [sb(ready=["v1"])], fact="merge-claim-no-tie")
r = review(); submit(r, "s1", BU, [BUILDER], keys=DUE); say(r, "x1", BU, [BUILDER], marker="EXPIRE", to="org.reviewer", re=("s1",), after=["s1"])
verdict_on(r, "v1", REV, [REVK], after=["s1", "x1"]); claim(r, "c1", M, [ROOT])
cg("expire-of-a-submission-withdraws-nothing", r, "define.submission-does",
   "The submission gives a time by which the reviewer is to answer. The time passes, and the builder files an EXPIRE of it: nothing is owed "
   "for it any more. An EXPIRE withdraws nothing. The submission is one still: the reviewer's verdict that comes after is a verdict on it, "
   "and the owner claims its merge.", {"g0": ST, "m1": OWN, "s1": BLT, "x1": BLT, "v1": RVW, "c1": OWN}, [sb(ready=["v1"], by="c1")])

r = late_keys(4); submit(r, "s1", BU, [BUILDER], after=["m1", "g1"], at=22, commit=2); verdict_on(r, "v1", REV, [REVK], at=23, commit=2)
claim(r, "c1", M, [ROOT], after=["q3"], at=7, commit=2)
cg("merge-claim-that-stood-unsigned-where-it-landed", r, RMC,
   "The same commit, with a ready on the submission, and a WILCO of the owner that names the verdict in re and not in after. The WILCO, of an "
   "early path, lands before the governing hail that names the root keys: it needs no signature there and stands unsigned, whatever block it "
   "carries. By the turns it comes after the verdict and claims the merge. The rule merge-claim asks what the rule cover found: void.",
   {"g0": ST, "m1": UN, "q0": UN, "q1": UN, "q2": UN, "q3": UN, "c1": HMC, "p0": UN, "g1": ST, "s1": BLT, "v1": RVW}, [sb(ready=["v1"])],
   head="g1", fact="merge-claim-signed")

# ---------------------------------------------------------------------------------------------
# What falls later
# ---------------------------------------------------------------------------------------------
REVK2 = Key("reviewer 2")
LOSTB = put(put(MG(), ("bots", "rust.builder", "keys"), {"signing": BUILDER2.pub}), ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": []})
LOSTR = put(put(MG(), ("bots", "org.reviewer", "keys"), {"signing": REVK2.pub}), ("revoked-keys", "reviewer-1"), {"public": REVK.pub, "holder": "org.reviewer", "cut": []})
r = ready(); then(r, LOSTB); claim(r, "c1", M, [ROOT], after=["v1", "g1"])
cg("merge-claim-after-the-submission-has-fallen", r, "define.names-void",
   "A submission and a ready on it stand. Then the builder's key is revoked, and the submission falls. The verdict stood where it landed and is "
   "not made void. A claim on it that lands after the fall is void: the submission is there no more.",
   {"g0": ST, "m1": OWN, "s1": (KR, "g1"), "v1": RVW, "g1": ST, "c1": HSPENT}, [], head="g1", fact="merge-claim-open")
r = ready(); claim(r, "c1", M, [ROOT]); then(r, LOSTR, after=["g0", "c1"])
cg("verdict-falls-after-the-merge-claim", r, "define.merge-claim",
   "A submission, a ready and a claim stand. Then the reviewer's key is revoked, and the verdict falls. The claim stood where it landed: it stays "
   "the merge claim on the submission, which now has no verdict in force. What must still be so when a merge is made is asked where the merge "
   "is checked.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": (KR, "g1"), "c1": OWN, "g1": ST}, [sb(by="c1")], head="g1")
r = ready(); then(r, LOSTR); claim(r, "c1", M, [ROOT], after=["v1", "g1"])
cg("wilco-on-a-fallen-verdict-claims-nothing", r, "define.names-void",
   "The reviewer's key is revoked and the verdict falls. A WILCO that then names it names no verdict that is there: it claims no merge, and "
   "stands as any receipt.", {"g0": ST, "m1": OWN, "s1": BLT, "v1": (KR, "g1"), "g1": ST, "c1": OWN}, [sb()], head="g1")

# ---------------------------------------------------------------------------------------------
# From the first review of this part (org.oracle-20261212T1801Z-a4p1r1): its finding, and what it named that no case tried
# ---------------------------------------------------------------------------------------------
r = review(); submit(r, "s1", BU, [BUILDER])
say(r, "vx", REV, [REVK], marker="VERDICT", to="rust.builder", re=("s1",), body=CITE, src=[W1], matter="m1", after=["s1"])
claim(r, "c1", HE, [PLANNER], ver="vx")
cg("wilco-that-names-a-verdict-refused-at-its-own-reading-is-vouched-for", r, "define.covered",
   "A file with the marker VERDICT carries no key verdict: it is void by its own reading. A WILCO of a bot without a key names it in re, and the "
   "filer of its team signs the WILCO. A WILCO must be signed by its own sender where it names a VERDICT whose own reading passed; a file "
   "whose own reading did not pass is no VERDICT. The WILCO is covered as any hail of the bot, stands vouched for, and claims nothing.",
   {"g0": ST, "m1": OWN, "s1": BLT, "vx": "h-key-missing", "c1": VO("rust.planner", PLANNER)}, [sb()])
r = review(); HERE_M = hashlib.sha256(r.hails["g0"]["data"]).hexdigest() + "/" + r.ref("m1")
submit(r, "s1", BU, [BUILDER], matter=HERE_M, after=["m1"]); verdict_on(r, "v1", REV, [REVK]); claim(r, "c1", M, [ROOT], matter=HERE_M)
cg("matter-named-with-the-id-of-its-own-record", r, "define.merge-claim-fits",
   "The submission and the claim name the matter with the id of this record before it; the verdict names it bare. It is one matter of this "
   "record however it is written: the verdict and the claim fit, and replay gives the matter of the submission as its bare reference.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": OWN}, [sb(ready=["v1"], by="c1")])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK]); verdict_on(r, "v2", AUD, [AUDITK], after=["s1", "v1"])
claim(r, "c1", M, [ROOT], ver="v1", after=["v2"]); claim(r, "c2", MRG, [MERGK], ver="v2", to="audit.auditor", commit=same(r))
cg("two-merge-claims-of-one-turn-on-two-verdicts", r, RMC,
   "Two reviewers said ready. One commit brings two claims on the submission, each naming another of the two verdicts. A merge claim changes "
   "its submission, whichever verdict it names: the two are in a tie, and both are void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "v2": ADT, "c1": (DTIE, "c2"), "c2": (DTIE, "c1")}, [sb(ready=["v1", "v2"])], fact="merge-claim-no-tie")
r = ready(); claim(r, "c1", M, [ROOT]); verdict_on(r, "v2", AUD, [AUDITK], says="blocked", after=["s1", "v1"], commit=same(r))
cg("merge-claim-and-a-block-of-one-turn", r, "define.merge-claim-open",
   "One commit brings a claim on the ready and a verdict of the audit principal that says blocked; neither names the other. A claim finds what "
   "the turns before it left: the ready is in force there, and the claim stands. A verdict is in no tie, and the block stands too: the ready "
   "is in force no more, and the claim stays the merge claim on the submission.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": OWN, "v2": ADT}, [sb(by="c1")])
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", AUD, [AUDITK]); verdict_on(r, "v2", REV, [REVK], says="blocked", after=["s1", "v1"])
then(r, LOSTR); claim(r, "c1", M, [ROOT], after=["v1", "g1"], to="audit.auditor")
cg("block-that-fell-leaves-the-earlier-ready-in-force", r, "define.verdict-in-force",
   "The audit principal says ready; then the reviewer says blocked. The reviewer's key is revoked and the block falls: no verdict that is "
   "there says blocked any more, and the ready is in force again. A claim on it that lands after the fall stands.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": ADT, "v2": (KR, "g1"), "g1": ST, "c1": OWN}, [sb(ready=["v1"], by="c1")], head="g1")
r = review(); submit(r, "s1", BU, [BUILDER]); verdict_on(r, "v1", REV, [REVK]); verdict_on(r, "v2", AUD, [AUDITK], after=["s1", "v1"])
claim(r, "c1", M, [ROOT], ver="v1", after=["v2"]); then(r, LOSTR, after=["g0", "c1"])
claim(r, "c2", MRG, [MERGK], ver="v2", after=["v2", "g1"], to="audit.auditor")
cg("claim-whose-verdict-fell-still-bars-a-second-claim", r, "define.merge-claim-open",
   "Two reviewers said ready, and the owner claimed the merge on the first verdict. Then that reviewer's key is revoked and the first verdict "
   "falls. The claim stood where it landed and stays the merge claim on the submission. A second claim, on the other ready, finds a claim "
   "there: void, for claims are counted by the submission.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": (KR, "g1"), "v2": ADT, "c1": OWN, "g1": ST, "c2": HSPENT}, [sb(ready=["v2"], by="c1")],
   head="g1", fact="merge-claim-open")
MERGK2 = Key("merger 2")
LOSTM = put(put(MG(), ("bots", "rust.merger", "keys"), {"signing": MERGK2.pub}), ("revoked-keys", "merger-1"), {"public": MERGK.pub, "holder": "rust.merger", "cut": []})
r = ready(); claim(r, "c1", MRG, [MERGK]); then(r, LOSTM, after=["g0", "c1"]); claim(r, "c2", M, [ROOT], after=["v1", "g1"])
cg("claim-that-fell-leaves-room-for-another", r, "define.names-void",
   "A bot that may merge claimed the merge. Then its key is revoked and the claim falls: it is not there for what lands after its fall. The "
   "owner's claim on the same verdict finds no claim on the submission, and stands.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "c1": (KR, "g1"), "g1": ST, "c2": OWN}, [sb(ready=["v1"], by="c2")], head="g1")
r = review(); submit(r, "s1", BU, [BUILDER])
say(r, "q0", M, [ROOT], after=["s1"], at=11); say(r, "q1", M, [ROOT], after=["q0"], at=12, commit=same(r))
verdict_on(r, "v1", REV, [REVK], at=19, commit=same(r)); claim(r, "c1", HE, [PLANNER], after=["q1"], at=13, commit=same(r))
cg("merge-claim-that-stood-vouched-for-where-it-landed", r, RMC,
   "One commit brings a VERDICT at a late path, and at an earlier path a WILCO of a bot without a key that names it in re, signed by the filer "
   "of its team. The WILCO lands first: it names no VERDICT that has landed, and stands vouched for as any hail of the bot. It names in after "
   "a chain of two hails of that commit, so by the turns it comes after the verdict and claims the merge. The rule merge-claim asks whether "
   "its own sender signed it where it landed: a filer did, and it is void.",
   {"g0": ST, "m1": OWN, "s1": BLT, "q0": OWN, "q1": OWN, "c1": HMC, "v1": RVW}, [sb(ready=["v1"])], fact="merge-claim-signed")
r = review(); submit(r, "s1", M, [ROOT]); verdict_on(r, "v1", REV, [REVK], to="person.morgan"); claim(r, "c1", M, [ROOT])
cg("the-submitter-claims-the-merge", r, RMC,
   "An owner submits a head, a reviewer says ready, and the same owner claims the merge. The record asks that the reviewer is neither the "
   "submitter nor the merger; that the submitter merges is no fault here. What of a merger's own commits is read off the commits is asked "
   "where the merge is checked.", {"g0": ST, "m1": OWN, "s1": OWN, "v1": RVW, "c1": OWN}, [sb(ready=["v1"], by="c1")])
r = ready(); say(r, "y", M, [ROOT], after=["v1"], at=11)
submit(r, "s2", BU, [BUILDER], head=W2, sup="s1", after=["m1", "s1", "y"], at=12, commit=same(r))
say(r, "x", M, [ROOT], after=["s2"], at=13, commit=same(r))
r.hails["x"]["data"] = r.hails["x"]["data"].replace(b"\nafter: ", b"\nafter: none\nafter: ", 1)
claim(r, "c1", M, [ROOT], after=["x"], at=14, commit=same(r))
cg("turns-run-through-a-file-void-by-its-own-reading", r, "define.ancestors",
   "One commit brings four files. A plain hail; a hail of the builder that names it in after, withdraws the submission and submits another "
   "head; a file that names that hail in after and carries the word none beside the reference, so that its own reading fails; and a claim on "
   "the ready that names in after that file alone. The turns are read off the files as they landed, whatever is void: of the void file the "
   "after lines are read as its id is, its line with a reference names its parent, and so the claim is of the fourth turn, two turns after "
   "the withdrawal. It finds the submission withdrawn: void. Were the after lines of the void file not read, the claim would be of the "
   "second turn, in a tie with the withdrawal.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW, "y": OWN, "s2": BLT, "x": "h-after", "c1": HSPENT},
   [sb(ready=["v1"], withdrawn=True), sb("s2", W2)], fact="merge-claim-open")
# After the first proof of round 2: what define.later-version reads of a file that is not judged, where it lies outside the folder of
# the governing hails. No case of the joined tree tried it.
r = base(); say(r, "n1", A, [ALEX]); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT], folder="hails"); say(r, "n2", A, [ALEX], after=["g1"])
c2("governing-hail-of-a-later-version-among-the-other-hails", r, "define.later-version",
   "A governing hail states rules-version 2 and lies among the other hails, not in the folder of the governing hails. It is not judged. Its line "
   "of the marker says GOVERNANCE, and that line is read as an id is read: the file stops the reading wherever it lies. The hail that landed "
   "before it stands; the hail after it is not judged, with the cause of the governing hail.",
   {"g0": ST, "n1": SG(A, ALEX), "g1": STOPPED, "n2": STOPPED})
r = base(); say(r, "n1", A, [ALEX]); r.gov("gx", put(O(), ("record", "colour"), "blue"), sup="g0", after=["g0"], by=[ROOT], folder="hails")
say(r, "n2", A, [ALEX], after=["g0"])
c2("void-governing-hail-among-the-other-hails-stops-nothing", r, "define.later-version",
   "A signed GOVERNANCE hail of the root holder lies among the other hails and holds a key the body does not have: void by its own reading, "
   "with that code. A file stops the reading where it is not judged; a void one stops nothing, whatever its line of the marker says. The hail "
   "after it stands.", {"g0": ST, "n1": SG(A, ALEX), "gx": "h-gov-key", "n2": SG(A, ALEX)})
r = base(); say(r, "n1", A, [ALEX])
r.hail("im", "INFORMATION", "org.coordinator sess-1", ["The lane is open."], after=["g0"], folder="hails", to="rust.planner",
       keys=[("must-future", "yes"), ("marker", "GOVERNANCE")])
say(r, "n2", A, [ALEX], after=["g0"])
c2("file-with-a-second-marker-line-that-says-governance-stops-nothing", r, "define.later-version",
   "Among the other hails lies a file with a key that begins with must- and that this reader does not know, and after it a second line of the "
   "marker, which says GOVERNANCE. A key of the envelope stands after a key that is none: the own reading gives a fault, and a file with a "
   "fault is void, not unjudged, whatever else it holds. It stops nothing, and the hail after it stands.",
   {"g0": ST, "n1": SG(A, ALEX), "im": "h-envelope-order", "n2": SG(A, ALEX)})

# ---------------------------------------------------------------------------------------------
# What a verdict on a submission closes
# ---------------------------------------------------------------------------------------------
r = review(); submit(r, "s1", BU, [BUILDER], to="org.reviewer, audit.auditor")
cg("submission-asks-each-reviewer", r, "define.submission-does", "A submission to two reviewers asks of each what every REQUEST asks.",
   {"g0": ST, "m1": OWN, "s1": BLT}, [sb()], owed=[("s1", "org.reviewer", "wilco"), ("s1", "audit.auditor", "wilco")])
r = review(); submit(r, "s1", PL, [PLANNER], head=WFILE); verdict_on(r, "v1", REV, [REVK], head=WFILE, to="rust.planner")
cg("verdict-on-a-plain-request-closes-nothing", r, "define.owed-closes",
   "A REQUEST that pins no head, and a VERDICT of its addressee that names it. It is a verdict on no submission and closes nothing: the "
   "addressee still owes what the REQUEST asks.", {"g0": ST, "m1": OWN, "s1": SG("rust.planner", PLANNER), "v1": RVW}, [],
   owed=[("s1", "org.reviewer", "wilco")])
r = review(); submit(r, "s1", BU, [BUILDER], to="org.reviewer, audit.auditor"); verdict_on(r, "v1", REV, [REVK])
cg("verdict-closes-what-its-sender-owes-for-the-submission", r, "define.owed-closes",
   "One of the two reviewers gives a verdict on the submission. It closes what that reviewer owes for it, as a DONE would; the other still owes.",
   {"g0": ST, "m1": OWN, "s1": BLT, "v1": RVW}, [sb(ready=["v1"])], owed=[("s1", "audit.auditor", "wilco")])
