# The cases of the second area, signing and vouching, read by make_record_cases.py after record_cases.py.
# Each expected result is written by hand. A case here names every hail of its record.
# ruff: noqa

RC = "rule.cover"
ADDR, KNS, REVOKED, INDEP = "h-address-listed", "h-key-namespace", "h-key-revoked", "h-verdict-independence"
UN = "unsigned"
A, M = "person.alex", "person.morgan"
CO, PL, BU, HE = "org.coordinator sess-1", "rust.planner sess-1", "rust.builder sess-1", "rust.helper sess-1"
MH = "morgan.helper sess-1"
CH = ("The roster read the signature of a commit and refused the whole filing. hail/2 reads the signature in the hail's own file "
      "and voids that hail alone.")


def SG(who, *keys):
    return ("signed", who, list(keys))


def VO(who, *keys):
    return ("vouched", who, list(keys))


def say(r, name, frm, by=(), marker="INFORMATION", to=None, body=("The lane is open.",), folder="hails", **kw):
    """A hail that is no governing hail. by: the keys that sign, each in the namespace hail, or (key, namespace), or
    (key, namespace, options)."""
    kw.setdefault("after", ["g0"])
    if to is None:
        to = "rust.planner" if frm.startswith("org.coordinator") else "org.coordinator"
    return r.hail(name, marker, frm, list(body), folder=folder, to=to, by=[(b, HAIL) if isinstance(b, Key) else b for b in by], **kw)


def c2(name, r, rule, about, results, head="g0", **kw):
    case(name, r, rule, about, head=head, results=results, every=True, **kw)


# ---------------------------------------------------------------------------------------------
# A person's hail where signing is enforced
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n1", A, [ALEX])
c2("person-hail-signed", r, RC, "A member's hail, signed in the namespace hail with the member's first key.", {"g0": ST, "n1": SG(A, ALEX)})
r = base(); say(r, "n1", A)
c2("person-hail-unsigned", r, RC, "A member's hail without a block, where signing is enforced.", {"g0": ST, "n1": SIGN}, fact="covered",
   carries=["carried-signatures/101-rev66-c2-01", "identities/003-unsigned-signed-identity"], changed=CH)
r = base(); say(r, "n1", A, [(ALEX, G)])
c2("person-hail-in-another-namespace", r, RC, "The member's first key signs the hail in the namespace of governing: no block names the namespace hail.",
   {"g0": ST, "n1": SIGN}, fact="covered", carries=["carried-signatures/102-rev66-c2-02"], changed=CH)
r = base(); say(r, "n1", A, [(ALEX, "git")])
c2("person-hail-signed-in-the-namespace-of-commits", r, RC,
   "The member's first key signs the hail in the namespace git, in which commits are signed: such a signature covers no hail.",
   {"g0": ST, "n1": SIGN}, fact="covered")
r = base(); say(r, "n1", A, [ROOT])
c2("person-hail-by-another-persons-key", r, RC, "The hail of one person carries a good signature of another person's key.", {"g0": ST, "n1": SIGN},
   fact="covered", carries=["carried-signatures/104-rev66-c2-04"], changed=CH)
r = base(); say(r, "n1", A, [STRANGER])
c2("person-hail-by-a-key-of-nobody", r, RC, "The block is of a key the record does not hold.", {"g0": ST, "n1": SIGN}, fact="covered")
r = base(); say(r, "n1", A, [PLANNER])
c2("person-hail-by-a-filers-key", r, RC, "A filer signs the hail of a person: a filer vouches for a bot without a key, and for nobody else.",
   {"g0": ST, "n1": SIGN}, fact="covered")
r = base(); say(r, "n1", A, [(ALEX, HAIL, {"frame": b"hail/2-draft\nend hail/2-draft\n"})])
c2("person-hail-signature-over-other-bytes", r, RC, "The block is a good signature of the member's key over other bytes than this frame.",
   {"g0": ST, "n1": SIGN}, fact="covered", carries=["carried-signatures/103-rev66-c2-03"], changed=CH)
r = base(); say(r, "n1", A, [ALEX, STRANGER])
c2("person-hail-with-a-block-of-nobody", r, "define.signs", "Beside the member's block stands a block of a key the record does not hold: it changes nothing.",
   {"g0": ST, "n1": SG(A, ALEX)})
r = base(); say(r, "n1", M, [ROOT]); say(r, "n2", M, [SPARE])
c2("root-holder-hails", r, RC, "The root holder signs one hail with the root key and one with the spare, a security key: a root key takes the three namespaces.",
   {"g0": ST, "n1": SG(M, ROOT), "n2": SG(M, SPARE)})
r = base(); say(r, "n1", M, [(SPARE, HAIL, {"flags": 0})])
c2("person-hail-by-a-security-key-without-presence", r, RC, "The spare signs without the mark that somebody touched the key: the block does not verify.",
   {"g0": ST, "n1": SIGN}, fact="covered")

# a person's own keys
OWNG = {"keys": {"laptop": kd(ALEX2, (G,))}}
r = base(); r.own("s1", "alex", OWNG, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["s1"])
c2("person-hail-by-a-key-without-the-namespace", r, RC,
   "The member's own key lists the namespace of governing alone, and signs a hail in the namespace hail: the block is good, and the key does not take it.",
   {"g0": ST, "s1": ST, "n1": KNS}, fact="key-takes-namespace")
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["s1"])
c2("person-hail-by-an-own-key", r, RC, "A key that the member's own hail gives signs a hail of the member.", {"g0": ST, "s1": ST, "n1": SG(A, ALEX2)})
r = base(); say(r, "n1", A, [ALEX2]); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
c2("person-hail-by-an-own-key-not-yet-given", r, RC,
   "The hail lands before the member's own hail that gives its key: void where it lands, and it stays void when the key is given.",
   {"g0": ST, "n1": SIGN, "s1": ST}, fact="covered")
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["g0"], commit=1)
c2("hail-in-the-commit-of-the-own-hail-that-gives-its-key", r, "define.landing",
   "One commit brings a member's own hail and a hail that the key it gives signed. Neither names the other, so the path decides: the own hail lands first, "
   "and the key is the member's where the hail lands.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX2)})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX, ALEX2], after=["s1"])
c2("person-hail-signed-with-two-keys", r, "define.signs", "Two keys of the member sign the hail: both signatures count.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX, ALEX2)})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["s1"])
r.own("s2", "alex", GONE2L, sup="s1", after=["s1"], by=[ALEX, ALEX3]); say(r, "n2", A, [ALEX2], after=["s1"])
c2("person-hail-by-an-own-key-the-person-retired", r, RC,
   "The member retires the laptop's key. The hail it signed before stands. A second hail names only the earlier own hail in after and lands after the "
   "retirement: the state where it lands decides, and it is void.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX2), "s2": ST, "n2": SIGN}, fact="covered")

# ---------------------------------------------------------------------------------------------
# The namespace of a marker
# ---------------------------------------------------------------------------------------------
ASK = [("kind", "decide"), ("why", "The owner sets which of two tasks comes first."), ("clarify", "rust.planner, org.coordinator"),
       ("raised-by", "rust.planner"), ("decide-by", "2026-12-10T10:00:00Z"), ("option-a", "Do the small check now."), ("option-b", "Keep the check queued.")]


def asked(to=M):
    r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
    say(r, "q1", CO, [COORD], marker="QUESTION", to=to, keys=ASK, body=("Two tasks wait.",), ask="Choose A or B.")
    return r


def decide(r, frm, by):
    say(r, "d1", frm, by, marker="DECISION", to="org.coordinator", re=("q1",), keys=[("answer", "yes")], body=(), after=["q1"])
    return r


QS = SG("org.coordinator", COORD)
c2("decision-signed-in-its-namespace", decide(asked(), M, [(ROOT, DEC)]), "define.namespace-of-a-marker",
   "A bot asks the owner to decide. The owner's DECISION is signed with the root key in the namespace hail-decision.",
   {"g0": ST, "s1": ST, "q1": QS, "d1": SG(M, ROOT)})
c2("decision-signed-in-the-namespace-hail", decide(asked(), M, [(ROOT, HAIL)]), RC,
   "The DECISION is signed with the root key in the namespace hail: a signature made to send a message is no decision.",
   {"g0": ST, "s1": ST, "q1": QS, "d1": SIGN}, fact="covered")
c2("decision-by-a-key-without-the-namespace", decide(asked(A), A, [(ALEX2, DEC)]), RC,
   "A member's own key that lists hail and hail-governance signs a DECISION in the namespace hail-decision: the key does not take it.",
   {"g0": ST, "s1": ST, "q1": QS, "d1": KNS}, fact="key-takes-namespace")
r = base(); say(r, "n1", A, [(ALEX, DEC)])
c2("information-signed-in-the-namespace-of-decisions", r, RC, "An INFORMATION signed in the namespace hail-decision: its marker asks the namespace hail.",
   {"g0": ST, "n1": SIGN}, fact="covered")


def redact(by):
    r = base(); say(r, "n1", A, [ALEX], after=None)
    say(r, "x1", M, by, marker="REDACTION", to="record", re=("n1",), keys=[("reason", "secret-leak"), ("original-after", "none")],
        body=("A key was pasted into this hail.",), folder="governance", after=["n1"])
    return r


c2("redaction-signed-in-its-namespace", redact([(ROOT, G)]), "define.namespace-of-a-marker",
   "A REDACTION is signed in the namespace of governing, with the root key. It stands, and the hail it names is redacted from there on.",
   {"g0": ST, "n1": ("h-redacted", "x1"), "x1": SG(M, ROOT)}, redactions=[("x1", "n1")])
c2("redaction-signed-in-the-namespace-hail", redact([(ROOT, HAIL)]), RC, "A REDACTION signed with the root key in the namespace hail.",
   {"g0": ST, "n1": SG(A, ALEX), "x1": SIGN}, fact="covered")

# ---------------------------------------------------------------------------------------------
# Bots: their own key, their filer, and nobody else
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n1", CO, [COORD])
c2("bot-hail-signed", r, RC, "A bot with a signing key signs its own hail.", {"g0": ST, "n1": SG("org.coordinator", COORD)},
   carries=["carried-signatures/001-filer-signed-ordinary"])
r = base(); say(r, "n1", CO)
c2("bot-hail-unsigned", r, RC, "A bot with a signing key sends a hail without a block.", {"g0": ST, "n1": SIGN}, fact="covered",
   carries=["identities/003-unsigned-signed-identity"], changed=CH)
r = base(); say(r, "n1", CO, [(COORD, G)])
c2("bot-hail-in-another-namespace", r, RC, "The bot's key signs in the namespace of governing.", {"g0": ST, "n1": SIGN}, fact="covered",
   carries=["identities/018-signature-wrong-namespace"], changed=CH)
r = base(); say(r, "n1", CO, [BUILDER])
c2("bot-hail-by-another-bots-key", r, RC, "The hail of one bot carries a good signature of another bot's key.", {"g0": ST, "n1": SIGN}, fact="covered",
   carries=["identities/019-signature-wrong-key"], changed=CH)
r = base(); say(r, "n1", BU, [ROOT])
c2("bot-hail-by-a-persons-key", r, RC, "The root key signs the hail of a bot: no key of a person covers the hail of a bot.", {"g0": ST, "n1": SIGN},
   fact="covered")
r = base(); say(r, "n1", BU, [PLANNER])
c2("keyed-bot-hail-by-the-filer", r, RC, "The team's filer signs the hail of a bot that has a signing key of its own: nobody vouches for such a bot.",
   {"g0": ST, "n1": SIGN}, fact="covered", carries=["carried-signatures/105-rev66-c2-05", "carried-signatures/114-rev66-c2-14"], changed=CH)
r = base(); say(r, "n1", HE, [PLANNER])
c2("unkeyed-bot-hail-vouched", r, "define.vouched", "A bot without a signing key sends a hail, and the filer of its team signs the bot's frame: vouched for.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER)})
r = base(); say(r, "n1", HE)
c2("unkeyed-bot-hail-unsigned", r, RC, "A bot without a signing key sends a hail that nobody signed.", {"g0": ST, "n1": SIGN}, fact="covered")
r = base(); say(r, "n1", HE, [COORD])
c2("unkeyed-bot-hail-by-another-teams-filer", r, RC, "The filer of another team signs: a filer vouches for the bots of its own team.", {"g0": ST, "n1": SIGN},
   fact="covered", carries=["filings/003-outside-folders"],
   changed="The roster bound a filer to folders and refused the whole filing. hail/2 binds a filer to the bots of its team and voids the one hail.")
r = base(); say(r, "n1", HE, [ROOT])
c2("unkeyed-bot-hail-by-a-persons-key", r, RC, "The root key signs the hail of a bot without a key: only the filer of its team vouches.",
   {"g0": ST, "n1": SIGN}, fact="covered")
r = base(); say(r, "n1", HE, [BUILDER])
c2("unkeyed-bot-hail-by-a-bot-that-is-no-filer", r, RC, "Another bot of the same team signs, which is not the team's filer.", {"g0": ST, "n1": SIGN},
   fact="covered")
r = base(); say(r, "n1", HE, [(PLANNER, G)])
c2("unkeyed-bot-hail-vouched-in-another-namespace", r, RC, "The filer signs the bot's frame in the namespace of governing.", {"g0": ST, "n1": SIGN},
   fact="covered")
DOCS = put(O(), ("teams", "docs"), {"places": ["org"], "lead": "docs.lead"})
DOCS = put(DOCS, ("bots", "docs.lead"), {"answered-by": "docs", "role": "lead", "kind": "planner", "signing-required": True, "keys": {"signing": LEAD.pub}})
DOCS = put(DOCS, ("bots", "docs.writer"), {"answered-by": "docs", "kind": "builder"})
r = org2(DOCS); say(r, "n1", "docs.writer sess-1", [LEAD], after=["g1"]); say(r, "n2", "docs.writer sess-1", [COORD], after=["g1"])
c2("unkeyed-bot-of-a-team-without-a-filer", r, RC,
   "A team names a lead and no filer. Its lead signs the hail of the team's bot without a key, and then the filer of another team does: nobody vouches for this bot.",
   {"g0": ST, "g1": ST, "n1": SIGN, "n2": SIGN}, head="g1", fact="covered")
PH = put(O(), ("bots", "alex.helper"), {"answered-by": "person.alex", "kind": "builder"})
r = org2(PH); say(r, "n1", "alex.helper sess-1", [ALEX], after=["g1"]); say(r, "n2", "alex.helper sess-1", [COORD], after=["g1"])
c2("unkeyed-bot-of-a-persons-home", r, RC,
   "In an organisation's record a bot whose home is a person has no signing key. The person signs its hail, and then the filer of the organisation's "
   "team does: a person's key covers no bot, and a filer vouches for the bots of its own team. Such a bot is heard only once it has a key.",
   {"g0": ST, "g1": ST, "n1": SIGN, "n2": SIGN}, head="g1", fact="covered")
HK = put(O(), ("bots", "rust.helper", "keys"), {"signing": HELPER.pub})
r = base(); say(r, "n1", HE, [PLANNER]); r.gov("g1", HK, sup="g0", after=["g0"], by=[ROOT])
say(r, "n2", HE, [PLANNER], after=["g1"]); say(r, "n3", HE, [HELPER], after=["g1"])
c2("bot-gets-a-key-and-is-vouched-for-no-more", r, RC,
   "A bot is vouched for; then a governing hail gives it a signing key. What was vouched for stands. After it the filer's signature no longer covers "
   "the bot's hail, and the bot's own does.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER), "g1": ST, "n2": SIGN, "n3": SG("rust.helper", HELPER)}, head="g1", fact="covered")
BACK = put(O(), ("retired-keys", "helper-1"), old(HELPER, "rust.helper"))
r = base(); r.gov("g1", HK, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", HE, [HELPER], after=["g1"])
r.gov("g2", BACK, sup="g1", after=["g1"], by=[ROOT]); say(r, "n2", HE, [HELPER], after=["g2"]); say(r, "n3", HE, [PLANNER], after=["g2"])
c2("bot-loses-its-key-and-is-vouched-for-again", r, RC,
   "A bot has a signing key and signs its hail. Then the key is retired and the bot has none. The hail it signed stands. After it the old key covers "
   "nothing, and the filer of its team vouches again.",
   {"g0": ST, "g1": ST, "n1": SG("rust.helper", HELPER), "g2": ST, "n2": SIGN, "n3": VO("rust.planner", PLANNER)}, head="g2", fact="covered")
FILER = O()
FILER["teams"]["rust"]["filers"] = ["rust.builder"]
FILER["bots"]["rust.planner"]["grants"] = [x for x in FILER["bots"]["rust.planner"]["grants"] if x["act"] != "hail.file"]
FILER["bots"]["rust.builder"]["grants"] = FILER["bots"]["rust.builder"]["grants"] + [{"act": "hail.file", "teams": ["rust"]}]
r = base(); say(r, "n1", HE, [PLANNER]); r.gov("g1", FILER, sup="g0", after=["g0"], by=[ROOT])
say(r, "n2", HE, [PLANNER], after=["g0"]); say(r, "n3", HE, [BUILDER], after=["g1"])
c2("team-names-another-filer", r, RC,
   "A team names another of its bots as its filer. What the old filer vouched for stands. A hail the old filer signs lands after the change: void, "
   "though its after line names only the first hail. The new filer vouches.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER), "g1": ST, "n2": SIGN, "n3": VO("rust.builder", BUILDER)}, head="g1", fact="covered")
r = Rec(); r.gov("g0", PON(), by=BOTH); say(r, "n1", MH, [HELPER], to="person.morgan"); say(r, "n2", MH, [ROOT], to="person.morgan")
c2("personal-record-bot-and-its-owner", r, RC, "In a personal record with enforced signing the owner's bot signs its own hail. The owner's root key does not cover it.",
   {"g0": ST, "n1": SG("morgan.helper", HELPER), "n2": SIGN}, fact="covered")

CON = cut(C(), ("people", "carol", "matters"))             # a collaborator whose entry lists no matters: held to none (define.collaborator-scope)
CON["record"].update({"signing": "enforced", "root-keys": [ROOT.pub, SPARE.pub], "root-holder": "person.ana"})
CON["people"]["bob"]["first-key"] = dict(mb.FIRST, id="bob-1", public=BO.pub)
CON["people"]["carol"]["first-key"] = dict(mb.FIRST, id="carol-1", public=BO2.pub)
CON["bots"]["rust.planner"]["keys"] = {"signing": PLANNER.pub}
r = Rec(); r.gov("g0", CON, frm="person.ana", by=BOTH)
say(r, "n1", "person.ana", [ROOT], to="person.bob"); say(r, "n2", "person.bob", [BO], to="person.ana"); say(r, "n3", PL, [PLANNER], to="person.ana")
say(r, "n4", PL, [BO], to="person.ana"); say(r, "n5", "person.carol", [BO2], to="person.ana"); say(r, "n6", "person.bob", to="person.ana")
c2("channel-with-enforced-signing", r, RC,
   "A channel with enforced signing. The host signs with a root key, a member and a collaborator with their first keys, and the member's bot with its own key. "
   "The member's key does not cover the bot's hail, and a hail without a block is void.",
   {"g0": ST, "n1": SG("person.ana", ROOT), "n2": SG("person.bob", BO), "n3": SG("rust.planner", PLANNER), "n4": SIGN, "n5": SG("person.carol", BO2),
    "n6": SIGN}, fact="covered")

# a verdict is signed by its sender
def verdict(frm, by):
    r = base(); say(r, "n1", PL, [PLANNER])
    say(r, "v1", frm, by, marker="VERDICT", to="rust.planner", re=("n1",), keys=[("verdict", "ready"), ("tier", "standard")], after=["n1"])
    return r


PS = SG("rust.planner", PLANNER)
c2("verdict-vouched", verdict(HE, [PLANNER]), RC, "A bot without a key sends a VERDICT, and its team's filer signs it: a verdict is never vouched for.",
   {"g0": ST, "n1": PS, "v1": INDEP}, fact="signed-directly")
c2("verdict-signed-by-its-sender", verdict(BU, [BUILDER]), RC,
   "A bot signs its own VERDICT. This case holds it to its signature alone; what a verdict asks beyond that, the rules of review say.",
   {"g0": ST, "n1": PS, "v1": SG("rust.builder", BUILDER)})

# ---------------------------------------------------------------------------------------------
# The sender is of the record
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n1", "rust.ghost sess-1", [PLANNER])
c2("hail-of-a-bot-the-record-does-not-list", r, RC, "The sender is a bot the governing state does not hold; the filer of the team it names signs.",
   {"g0": ST, "n1": ADDR}, fact="sender-listed")
r = base(); say(r, "n1", "person.zed", [STRANGER])
c2("hail-of-a-person-the-record-does-not-list", r, RC, "The sender is a person the governing state does not hold.", {"g0": ST, "n1": ADDR},
   fact="sender-listed")
r = base(); say(r, "n1", A, [ALEX]); r.gov("g1", NOALEXL, sup="g0", after=["g0"], by=[ROOT]); say(r, "n2", A, [ALEX], after=["g0"])
c2("hail-of-a-person-who-left", r, RC,
   "A member's hail stands. Then the member leaves and the member's key is retired. The hail before stands as it stood; a hail of the member that lands "
   "after is of nobody of the record.",
   {"g0": ST, "n1": SG(A, ALEX), "g1": ST, "n2": ADDR}, head="g1", fact="sender-listed")

r = base(); r.gov("g1", NOALEXL, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", A, [ALEX], commit=1)
c2("hail-in-the-commit-of-the-hail-that-removes-its-sender", r, RC,
   "One commit brings the governing hail by which a member leaves and a hail of that member. Neither names the other, so the path decides: the "
   "governing hail lands first, and the hail is of nobody of the record.",
   {"g0": ST, "g1": ST, "n1": ADDR}, head="g1", fact="sender-listed")

# ---------------------------------------------------------------------------------------------
# The state where a hail lands
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n1", BU, [BUILDER]); r.gov("g1", NEWBL, sup="g0", after=["g0"], by=[ROOT])
say(r, "n2", BU, [BUILDER], after=["g0"]); say(r, "n3", BU, [BUILDER2], after=["g1"])
c2("bot-hail-by-a-retired-key", r, RC,
   "A bot's key is retired and a new one given. The hail the old key signed before stands. A hail signed with the old key lands after: void, though its "
   "after line names only the first hail. The new key covers.",
   {"g0": ST, "n1": SG("rust.builder", BUILDER), "g1": ST, "n2": SIGN, "n3": SG("rust.builder", BUILDER2)}, head="g1", fact="covered")
r = base(); say(r, "n1", BU, [BUILDER2]); r.gov("g1", NEWBL, sup="g0", after=["g0"], by=[ROOT])
c2("bot-hail-by-a-key-given-later", r, RC, "The hail is signed with a key that a later governing hail gives the bot: void where it lands, and it stays void.",
   {"g0": ST, "n1": SIGN, "g1": ST}, head="g1", fact="covered")
r = base(); r.gov("g1", NEWBL, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", BU, [BUILDER], commit=1)
c2("hail-in-the-commit-of-the-hail-that-retires-its-key", r, RC,
   "One commit brings the governing hail that retires a bot's key and a hail that key signed. Neither names the other, so the path decides: the governing "
   "hail lands first.",
   {"g0": ST, "g1": ST, "n1": SIGN}, head="g1", fact="covered")
r = base(); say(r, "n1", BU, [BUILDER]); r.gov("g1", NEWBL, sup="g0", after=["g0", "n1"], by=[ROOT], commit=1)
c2("hail-named-by-the-governing-hail-of-its-commit", r, "define.landing",
   "The same commit, and the governing hail names the bot's hail in after: the bot's hail lands first, and stands.",
   {"g0": ST, "n1": SG("rust.builder", BUILDER), "g1": ST}, head="g1")

TAKEN = put(put(O(), ("bots", "rust.builder", "keys"), {"signing": ALEX2.pub}), ("retired-keys", "builder-1"), old(BUILDER, "rust.builder"))
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["s1"])
r.gov("g1", TAKEN, sup="g0", after=["g0"], by=[ROOT]); say(r, "n2", A, [ALEX2], after=["g1"]); say(r, "n3", BU, [ALEX2], after=["g1"])
c2("own-key-that-the-governing-state-gives-to-a-bot", r, RC,
   "A member's own key signs a hail of the member. Then a governing hail gives that same key to a bot. The governing state decides whose a key is: the "
   "member's hail before stands; after, the key covers the bot's hail and no longer the member's.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX2), "g1": ST, "n2": SIGN, "n3": SG("rust.builder", ALEX2)}, head="g1", fact="covered", own={"alex": "s1"})

# ---------------------------------------------------------------------------------------------
# Where no root keys are named, and where they are named later
# ---------------------------------------------------------------------------------------------
r = Rec(); r.gov("g0", P()); say(r, "n1", M, to="morgan.helper"); say(r, "n2", MH, to="person.morgan", after=["n1"])
c2("unsigned-record", r, "define.covered", "A personal record that names no root keys: the hails of the owner and of the owner's bot carry no block.",
   {"g0": ST, "n1": UN, "n2": UN})
r = Rec(); r.gov("g0", P()); say(r, "n1", M, [STRANGER], to="morgan.helper")
c2("unsigned-record-a-block-counts-for-nothing", r, "define.covered", "No root keys are named and the hail carries a block of some key: unsigned all the same.",
   {"g0": ST, "n1": UN})
r = Rec(); r.gov("g0", C(), frm="person.ana"); say(r, "n1", "person.bob", to="person.ana"); say(r, "n2", "rust.planner sess-1", to="person.ana")
say(r, "n3", "person.dave", to="person.ana")
c2("unsigned-channel", r, RC, "A channel that names no root keys. A member's hail and a bot's stand unsigned. A hail in the name of a person the channel does not list is void.",
   {"g0": ST, "n1": UN, "n2": UN, "n3": ADDR}, fact="sender-listed")
r = Rec(); r.gov("g0", OU()); say(r, "n1", "person.alex"); say(r, "v1", CO, marker="VERDICT", to="person.alex", re=("n1",),
                                                                 keys=[("verdict", "ready"), ("tier", "standard")], after=["n1"])
c2("unsigned-record-verdict", r, "define.signed-directly", "No root keys are named: a bot's VERDICT carries no block, and nothing is asked of who signed.",
   {"g0": ST, "n1": UN, "v1": UN})
r = Rec(); r.gov("g0", P()); say(r, "n1", M, to="morgan.helper"); r.gov("g1", PON(), sup="g0", after=["g0"], by=BOTH)
say(r, "n2", M, to="morgan.helper", after=["g1"]); say(r, "n3", M, [ROOT], to="morgan.helper", after=["g1"]); say(r, "n4", MH, [HELPER], to="person.morgan", after=["g1"])
c2("hails-before-and-after-signing-is-enforced", r, RC,
   "The owner names the root keys and enforces signing. The hail before it stands unsigned as it stood. After it a hail without a block is void, and signed hails stand.",
   {"g0": ST, "n1": UN, "g1": ST, "n2": SIGN, "n3": SG(M, ROOT), "n4": SG("morgan.helper", HELPER)}, head="g1", fact="covered")

# ---------------------------------------------------------------------------------------------
# What a revocation takes from these hails
# ---------------------------------------------------------------------------------------------
def lost(cut_of, more=()):
    """A member's own key signs three hails: n1; n2, which names n1; n3 beside them. Then the key is revoked."""
    r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
    say(r, "n1", A, [ALEX2] + list(more), after=["s1"]); say(r, "n2", A, [ALEX2], after=["n1"]); say(r, "n3", A, [ALEX2], after=["s1"])
    doc = put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": [r.ref(x) for x in cut_of]})
    r.gov("g1", doc, sup="g0", after=["g0"] + list(cut_of), by=[ROOT])
    return r


GONE1 = (REVOKED, "g1")
c2("hails-signed-by-a-key-revoked-later", lost([]), "define.cover-falls",
   "A member's own key signs three hails. A later governing hail revokes the key with an empty cut: all three fall.",
   {"g0": ST, "s1": ST, "n1": GONE1, "n2": GONE1, "n3": GONE1, "g1": ST}, head="g1", own={"alex": "s1"})
c2("hail-kept-by-the-cut", lost(["n1"]), "define.cover-falls", "The cut names the first of the three hails: it stands by the revoked key's signature. The others fall.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX2), "n2": GONE1, "n3": GONE1, "g1": ST}, head="g1")
c2("hails-kept-as-ancestors-of-the-cut", lost(["n2"]), "define.cover-falls",
   "The cut names the second hail, which names the first in after: both are kept. The third, beside them, falls.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX2), "n2": SG(A, ALEX2), "n3": GONE1, "g1": ST}, head="g1")
c2("hail-with-a-second-signature-that-counts", lost([], more=[ALEX]), "define.cover-falls",
   "The first hail is signed with the first key too. The own key is revoked: the hail stands by the signature that still counts.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX), "n2": GONE1, "n3": GONE1, "g1": ST}, head="g1")
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2, ALEX], after=["s1"])
REVL = put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []})
r.gov("g1", REVL, sup="g0", after=["g0"], by=[ROOT])
REVF = put(put(REVL, ("people", "alex", "first-key"), dict(mb.FIRST, id="alex-2", public=ALEXN.pub)), ("revoked-keys", "alex-1"),
           {"public": ALEX.pub, "holder": "person.alex", "cut": []})
r.gov("g2", REVF, sup="g1", after=["g1"], by=[ROOT])
c2("hail-whose-two-keys-are-revoked-one-after-the-other", r, "define.cover-falls",
   "Two keys of the member sign a hail. The first revocation takes one signature, and the hail stands by the other. The second takes the other: the hail "
   "falls, and the hail that made it fall is the second. The member's own hail, signed with the first key alone, falls there too.",
   {"g0": ST, "s1": (REVOKED, "g2"), "n1": (REVOKED, "g2"), "g1": ST, "g2": ST}, head="g2", own={})
# the hail that made a hail fall
S3 = {"keys": dict(S2["keys"], tablet=kd(BO))}


def twice(second=False):
    """The first own hail, signed with the first key, gives the laptop's key and the phone's. The second, signed with the laptop's key alone, gives
    the tablet's key too. The phone's key signs n1; the phone's and the tablet's sign n2. Then the laptop's key is revoked, and then the first key."""
    r = base(); r.own("s1", "alex", S2, after=["g0"], by=[ALEX, ALEX2, ALEX3]); r.own("s2", "alex", S3, sup="s1", after=["s1"], by=[ALEX2, BO])
    say(r, "n1", A, [ALEX3], after=["s2"]); say(r, "n2", A, [ALEX3, BO], after=["s2"])
    r.gov("g1", REVL, sup="g0", after=["g0"], by=[ROOT])
    if second:
        r.gov("g2", REVF, sup="g1", after=["g1"], by=[ROOT])
    return r


c2("hails-stand-by-the-own-hail-before-when-the-later-falls", twice(), "define.cover-falls",
   "The laptop's key is revoked and the second own hail falls. The first own hail stands again and gives the phone's key: both hails stand by it. "
   "The tablet's key went with the second own hail, and the hail it signed has one signature fewer.",
   {"g0": ST, "s1": ST, "s2": GONE1, "n1": SG(A, ALEX3), "n2": SG(A, ALEX3), "g1": ST}, head="g1", own={"alex": "s1"})
c2("hails-fall-with-the-second-own-hail-that-falls", twice(second=True), "define.cover-falls",
   "Then the first key is revoked, and the first own hail falls too. The two hails fall with it: the hail that made them fall is the first own hail, "
   "which gave the phone's key until then, and not the second, which had fallen before.",
   {"g0": ST, "s1": (REVOKED, "g2"), "s2": GONE1, "n1": (REVOKED, "s1"), "n2": (REVOKED, "s1"), "g1": ST, "g2": ST}, head="g2", own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX, ALEX2], after=["s1"])
r.gov("g1", put(NEWF, ("revoked-keys", "alex-1"), {"public": ALEX.pub, "holder": "person.alex", "cut": []}), sup="g0", after=["g0"], by=[ROOT])
c2("revocation-takes-one-key-and-fells-the-own-hail-of-the-other", r, "define.cover-falls",
   "The first key signs a member's own hail and a hail; the key that own hail gives signs the hail too. The first key is revoked: one signature goes "
   "by the revocation itself, the other with the own hail that falls by it. The governing hail took one of them itself, and so it is the hail that "
   "made the hail fall.",
   {"g0": ST, "s1": GONE1, "n1": GONE1, "g1": ST}, head="g1", own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
say(r, "n1", A, [ALEX3], after=["s2"])
r.gov("g1", put(REVL, ("revoked-keys", "alex-phone"), {"public": ALEX3.pub, "holder": "person.alex", "cut": []}), sup="g0", after=["g0"], by=[ROOT])
c2("revocation-takes-the-key-and-fells-the-own-hail-that-gave-it", r, "define.cover-falls",
   "One governing hail revokes the phone's key, which signed the hail, and the laptop's key, which signed the own hail that gave the phone's key. "
   "The key itself is revoked: the governing hail is the hail that made the hail fall.",
   {"g0": ST, "s1": ST, "s2": GONE1, "n1": GONE1, "g1": ST}, head="g1", own={"alex": "s1"})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
say(r, "n1", A, [ALEX, ALEX3], after=["s2"]); r.gov("g1", REVF, sup="g0", after=["g0"], by=[ROOT])
c2("revocation-takes-a-first-key-and-the-key-of-an-own-hail", r, "define.cover-falls",
   "The hail is signed with the first key and with the phone's key, which the second own hail gave. One governing hail revokes the first key and "
   "the laptop's key: both own hails fall, the first signature goes by the revocation and the second with the own hails. The governing hail is the "
   "hail that made the hail fall.",
   {"g0": ST, "s1": GONE1, "s2": GONE1, "n1": GONE1, "g1": ST}, head="g1", own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
say(r, "n1", A, [ALEX3], after=["g0"])
r.gov("g1", put(REVL, ("revoked-keys", "alex-phone"), {"public": ALEX3.pub, "holder": "person.alex", "cut": [r.ref("n1")]}), sup="g0", after=["g0", "n1"],
      by=[ROOT])
c2("cut-keeps-a-hail-from-the-revocation-and-not-from-the-fall", r, "define.cover-falls",
   "One governing hail revokes the phone's key, which signed the hail, and its cut names the hail; and it revokes the laptop's key, which signed the "
   "own hail that gave the phone's key. The cut keeps the hail from the revocation of its key. It does not keep the own hail, which falls, and the "
   "phone's key with it: the hail falls, and the hail that made it fall is the own hail, for the revocation itself took nothing from it.",
   {"g0": ST, "s1": ST, "s2": GONE1, "n1": (REVOKED, "s2"), "g1": ST}, head="g1", own={"alex": "s1"})
r = base(); r.own("s0", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s1", "alex", S2, sup="s0", after=["s0"], by=[ALEX2, ALEX3])
r.own("s2", "alex", S3, sup="s1", after=["s1"], by=[ALEX, BO])
r.hails["s1-again"] = dict(r.hails["s1"], path=month(r.hails["s1"]["path"]))
r.commits = [["g0"], ["s1"], ["s0"], ["s1-again"], ["s2"]]
r.gov("g1", REVL, sup="g0", after=["g0"], by=[ROOT])
c2("void-own-hail-filed-again", r, "define.lands-once",
   "A member's second own hail lands before the first and is void. The first lands and stands. The bytes of the second land again at another path. "
   "Judged afresh that file would name the standing hail and stand; its id is spent, and it is void. A third own hail names it, and so names no "
   "standing hail: void. The key that a later hail revokes signed the first own hail beside the first key, which still counts: the first own hail "
   "stands.",
   {"g0": ST, "s1": FORK, "s0": ST, "s1-again": "h-id-duplicate-path", "s2": FORK, "g1": ST}, head="g1", own={"alex": "s0"})
r = lost([]); say(r, "n4", A, [ALEX2], after=["g1"])
c2("hail-by-a-revoked-key-after-the-revocation", r, RC, "A hail signed with the revoked key lands after the revocation: the key is no active key there.",
   {"g0": ST, "s1": ST, "n1": GONE1, "n2": GONE1, "n3": GONE1, "g1": ST, "n4": SIGN}, head="g1", fact="covered")
r = base(); say(r, "n1", BU, [BUILDER]); r.gov("g1", REVB, sup="g0", after=["g0"], by=[ROOT])
c2("bot-hail-signed-by-a-key-revoked-later", r, "define.cover-falls", "A bot's key is revoked: the hail it signed before falls.",
   {"g0": ST, "n1": GONE1, "g1": ST}, head="g1")
NEWP = put(O(), ("bots", "rust.planner", "keys"), {"signing": PLANNER2.pub})
r = base(); say(r, "n1", HE, [PLANNER]); say(r, "n2", HE, [PLANNER])
r.gov("g1", put(NEWP, ("revoked-keys", "planner-1"), {"public": PLANNER.pub, "holder": "rust.planner", "cut": [r.ref("n2")]}), sup="g0", after=["g0", "n2"], by=[ROOT])
say(r, "n3", HE, [PLANNER], after=["g1"]); say(r, "n4", HE, [PLANNER2], after=["g1"])
c2("vouched-hails-and-the-filers-key-revoked", r, RC,
   "A filer vouched for two hails of a bot; then the filer's key is revoked, and the cut names the second. The first falls, the second is kept. After the "
   "revocation the old key vouches for nothing, and the filer's new key does.",
   {"g0": ST, "n1": GONE1, "n2": VO("rust.planner", PLANNER), "g1": ST, "n3": SIGN, "n4": VO("rust.planner", PLANNER2)}, head="g1", fact="covered")

# a key that a fallen own hail gave
def given(cut_of=()):
    """The member's second own hail, signed with the laptop's key, gives the phone's key, which signs n1. Then the laptop's key is revoked."""
    r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
    say(r, "n1", A, [ALEX3], after=["s2"])
    doc = put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": [r.ref(x) for x in cut_of]})
    r.gov("g1", doc, sup="g0", after=["g0"] + list(cut_of), by=[ROOT])
    return r


c2("hail-by-a-key-of-an-own-hail-that-falls", given(), "define.cover-falls",
   "The laptop's key is revoked. The own hail it signed falls, and with it the phone's key that hail gave: the hail the phone's key signed falls too, "
   "though nobody revoked the phone's key.",
   {"g0": ST, "s1": ST, "s2": GONE1, "n1": (REVOKED, "s2"), "g1": ST}, head="g1", own={"alex": "s1"})
r2 = base(); r2.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r2.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
say(r2, "n1", A, [ALEX3], after=["g0"])
r2.gov("g1", put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": [r2.ref("n1")]}), sup="g0", after=["g0", "n1"], by=[ROOT])
c2("cut-names-a-hail-and-not-the-own-hail-that-gave-its-key", r2, "define.cover-falls",
   "The cut of the laptop's key names the hail that the phone's key signed, and that hail names only the first hail in after. The cut keeps what the "
   "revoked key signed among the hails it names and their ancestors; the own hail that gave the phone's key is none of them and falls, and the hail falls "
   "with it.",
   {"g0": ST, "s1": ST, "s2": GONE1, "n1": (REVOKED, "s2"), "g1": ST}, head="g1", own={"alex": "s1"})
c2("hail-whose-own-hail-the-cut-keeps", given(["n1"]), "define.cover-falls",
   "The cut names the hail the phone's key signed. The own hail that gave the phone's key is an ancestor of it, and so is kept: both stand.",
   {"g0": ST, "s1": ST, "s2": ST, "n1": SG(A, ALEX3), "g1": ST}, head="g1", own={"alex": "s2"})
r = base(); r.own("s1", "alex", S2, after=["g0"], by=[ALEX, ALEX2, ALEX3]); r.own("s2", "alex", dict(S2, intervals={}), sup="s1", after=["s1"], by=[ALEX2])
say(r, "n1", A, [ALEX3], after=["s2"])
r.gov("g1", put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []}), sup="g0", after=["g0"], by=[ROOT])
c2("hail-by-a-key-the-own-hail-before-also-gave", r, "define.cover-falls",
   "Here the first own hail already gave the phone's key, and the second, signed with the laptop's key alone, kept it. The second falls; the first stands "
   "again and gives the phone's key: the hail stands.",
   {"g0": ST, "s1": ST, "s2": GONE1, "n1": SG(A, ALEX3), "g1": ST}, head="g1", own={"alex": "s1"})
WIDE = {"keys": {"laptop": kd(ALEX2, (HAIL, G)), "phone": kd(ALEX3, (HAIL, DEC))}}
OWN2 = put(O(), ("people", "alex", "role"), "owner")          # in an organisation's record an owner decides an ask (define.decider)
r = Rec(); r.gov("g0", OWN2, by=BOTH); r.own("s1", "alex", S2, after=["g0"], by=[ALEX, ALEX2, ALEX3]); r.own("s2", "alex", WIDE, sup="s1", after=["s1"], by=[ALEX2])
say(r, "q1", CO, [COORD], marker="QUESTION", to=A, keys=ASK, body=("Two tasks wait.",), ask="Choose A or B.")
say(r, "d1", A, [(ALEX3, DEC)], marker="DECISION", to="org.coordinator", re=("q1",), keys=[("answer", "yes")], body=(), after=["q1", "s2"])
r.gov("g1", put(OWN2, ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []}), sup="g0", after=["g0"], by=[ROOT])
c2("hail-by-a-key-whose-namespace-a-fallen-own-hail-gave", r, "define.cover-falls",
   "The first own hail gives the phone's key for the namespace hail. The second, signed with the laptop's key alone, gives it for hail-decision too, and "
   "the phone's key signs a DECISION. The laptop's key is revoked and the second own hail falls: the phone's key is the person's still, but not for "
   "decisions, and the DECISION falls. The person is an owner here, for an owner decides.",
   {"g0": ST, "s1": ST, "s2": GONE1, "q1": QS, "d1": (REVOKED, "s2"), "g1": ST}, head="g1", own={"alex": "s1"})
S12 = {"keys": {"laptop": kd(ALEX2, (HAIL, G)), "phone": kd(ALEX3, (HAIL, G))}}
GONEL = {"keys": {"phone": kd(ALEX3, (HAIL, G))}, "retired-keys": {"laptop": {"public": ALEX2.pub}}}
def retired(cut_of=()):
    """The member's second own hail, signed with the phone's key, retires the laptop's key. Two hails follow; then the phone's key is revoked."""
    r = base(); r.own("s1", "alex", S12, after=["g0"], by=[ALEX, ALEX2, ALEX3]); r.own("s2", "alex", GONEL, sup="s1", after=["s1"], by=[ALEX3])
    say(r, "n1", A, [ALEX2], after=["s2"]); say(r, "n2", A, [ALEX2, ALEX3], after=["s2"])
    doc = put(O(), ("revoked-keys", "alex-phone"), {"public": ALEX3.pub, "holder": "person.alex", "cut": [r.ref(x) for x in cut_of]})
    r.gov("g1", doc, sup="g0", after=["g0"] + list(cut_of), by=[ROOT])
    say(r, "n3", A, [ALEX2], after=["g1"])
    return r


c2("what-did-not-count-never-counts", retired(), RC,
   "The member's second own hail, signed with the phone's key, retires the laptop's key. A hail signed with the laptop's key lands: void. A second hail "
   "is signed with both keys and stands by the phone's alone. Then the phone's key is revoked. The second own hail falls, and the first, which gives the "
   "laptop's key, stands again. The void hail stays void. The second hail falls: the laptop's signature did not count where it landed, and never "
   "does. A hail the laptop's key signs after all this stands.",
   {"g0": ST, "s1": ST, "s2": GONE1, "n1": SIGN, "n2": GONE1, "g1": ST, "n3": SG(A, ALEX2)}, head="g1", fact="covered", own={"alex": "s1"})
c2("cut-keeps-the-own-hail-that-retired-a-key", retired(["s2"]), RC,
   "The same record, and the cut of the phone's key names the own hail that retired the laptop's key. That hail is kept, and with it the retirement: "
   "the laptop's key stays no key of the member, and the hail it signs after the revocation is void. The hail signed with both keys is not kept by "
   "the cut and falls.",
   {"g0": ST, "s1": ST, "s2": ST, "n1": SIGN, "n2": GONE1, "g1": ST, "n3": SIGN}, head="g1", fact="covered", own={"alex": "s2"})

# ---------------------------------------------------------------------------------------------
# A hail's own reading, a later version, and who brings a hail
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n1", A, [ALEX], ask="Is the lane open?"); say(r, "n2", A, [ALEX])
c2("hail-with-a-fault-of-its-own", r, "define.own-reading", "A signed INFORMATION carries an ask: void by its own reading, with that code. The next hail is read as ever.",
   {"g0": ST, "n1": "h-ask-forbidden", "n2": SG(A, ALEX)})
r = base(); say(r, "v3", A, [ALEX]); say(r, "n2", A, [ALEX])
r.hails["v3"]["data"] = b"hail/3\n" + r.hails["v3"]["data"].split(b"\n", 1)[1].replace(b"end hail/2-draft", b"end hail/3")
r.hails["v3"]["nameless"] = True
c2("file-of-another-edition-among-the-hails", r, "define.name-of-a-file",
   "A file under events/hails states an edition this reader does not read: not judged, and it counts for nothing. It is no governing file, so the reading goes on.",
   {"g0": ST, "v3": ("not-judged", "h-unknown-form"), "n2": SG(A, ALEX)})
# how a file is named
def broken(change, body=("The lane is open.",)):
    """The first hail; a file under events/hails that is changed after it was written; and a signed hail of a member."""
    r = base(); say(r, "x", A, body=body); say(r, "n2", A, [ALEX])
    r.hails["x"]["data"] = change(r.hails["x"]["data"])
    r.hails["x"]["nameless"] = True
    return r


def without(*starts):
    return lambda data: b"\n".join(l for l in data.split(b"\n") if not l.startswith(starts))


NF = "define.name-of-a-file"
c2("hail-without-an-id-line", broken(without(b"id: ")), NF,
   "A file under events/hails has no line of the key id: void by its own reading, and named by its path. The reading goes on.",
   {"g0": ST, "x": "h-key-missing", "n2": SG(A, ALEX)})
c2("hail-with-two-id-lines", broken(lambda d: d.replace(b"\nfrom: ", b"\n" + [l for l in d.split(b"\n") if l.startswith(b"id: ")][0] + b"\nfrom: ", 1)), NF,
   "The id line stands twice: neither names the file.", {"g0": ST, "x": "h-key-twice", "n2": SG(A, ALEX)})
c2("hail-with-an-id-that-is-no-id", broken(lambda d: b"\n".join(b"id: not-an-id" if l.startswith(b"id: ") else l for l in d.split(b"\n"))), NF,
   "The value of the id line has not the pattern of an id.", {"g0": ST, "x": "h-id", "n2": SG(A, ALEX)})
c2("hail-with-an-id-line-that-is-no-header-line", broken(lambda d: d.replace(b"\nid: ", b"\nid:x", 1)), NF,
   "The id line holds a letter where its one space should stand. What follows that letter has the pattern of an id, and names nothing.",
   {"g0": ST, "x": "h-header", "n2": SG(A, ALEX)})
c2("file-with-an-id-line-in-its-body-alone", broken(without(b"id: 2026", b"sources: "), body=("id: 20261209T1002Z-person.alex-a2b3c4",)), NF,
   "The file has no id line and no line of sources, and a line of its body begins with id and holds an id: that is no header line, and names nothing.",
   {"g0": ST, "x": "h-key-missing", "n2": SG(A, ALEX)})
c2("file-without-its-closing-line", broken(without(b"end hail/2-draft")), NF,
   "The file has an id line and no closing line: its reading finds no header.", {"g0": ST, "x": "h-frame", "n2": SG(A, ALEX)})
c2("file-that-is-not-utf-8", broken(lambda d: d.replace(b"The lane is open.", b"The lane is \xff open.")), NF,
   "One byte of the body is no UTF-8: the file is named by its path, though its id line could be made out.",
   {"g0": ST, "x": "h-encoding", "n2": SG(A, ALEX)})
# a result for every file, a file at a time
def put_file(r, name, path, data):
    """A file that is put into the record as it is, in a commit of its own."""
    r.hails[name] = {"id": "", "data": data, "path": path, "marker": None, "frame": data, "nameless": True}
    r.commits.append([name])


def twice_a_file(first, second, data):
    """A file; then a governing hail of rules-version 2, which stops the reading; then a file of the same bytes at another path."""
    r = base(); put_file(r, "a", first, data)
    r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); put_file(r, "z", second, data)
    return r


STOPPED = ("not-judged", "h-rules-version-unknown")
c2("two-empty-files-around-the-stop", twice_a_file("events/hails/2026/12/09/a-empty.txt", "events/hails/2026/12/09/z-empty.txt", b""),
   "define.later-version",
   "An empty file lands and is void. A governing hail of rules-version 2 stops the reading. Then an empty file lands at another path: the same bytes, "
   "and no id in either. Each file has its own result: the second lies after the stop and is not judged.",
   {"g0": ST, "a": "h-frame", "g1": STOPPED, "z": STOPPED})
c2("two-equal-files-of-another-edition-around-the-stop",
   twice_a_file("events/hails/2026/12/09/a-v3.txt", "events/hails/2026/12/09/z-v3.txt", b"hail/3\nend hail/3\n"), "define.later-version",
   "The same with two equal files of another edition. The first is not judged for its edition; the second, after the stop, is not judged with the "
   "cause of the governing hail.",
   {"g0": ST, "a": ("not-judged", "h-unknown-form"), "g1": STOPPED, "z": STOPPED})
r = base(); say(r, "n1", A, [ALEX]); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT])
r.hails["copy"] = dict(r.hails["n1"], path=month(r.hails["n1"]["path"]))
r.commits.append(["copy"])
c2("two-files-of-one-hail-around-the-stop", r, "define.name-of-a-file",
   "A signed hail of a member stands. After the stop a second file holds the same bytes at another path: it has the id and the hash of the first, "
   "and it is another file. It is not judged. The two results are named alike and stand in the order of landing.",
   {"g0": ST, "n1": SG(A, ALEX), "g1": STOPPED, "copy": STOPPED})
r = base(); say(r, "n1", A, [ALEX]); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); say(r, "n2", A, [ALEX], after=["g1"])
c2("hails-around-a-governing-hail-of-a-later-version", r, "define.later-version",
   "A governing hail states rules-version 2. The hail that landed before it stands. The hail after it is not judged, with the cause of the governing hail.",
   {"g0": ST, "n1": SG(A, ALEX), "g1": ("not-judged", "h-rules-version-unknown"), "n2": ("not-judged", "h-rules-version-unknown")})
r = base(); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", A, [ALEX], commit=1); say(r, "n2", CO, [COORD], commit=1)
say(r, "n3", HE, [PLANNER], commit=1); say(r, "n4", M, [ROOT], commit=1)
c2("one-commit-brings-the-hails-of-four-senders", r, "define.committer",
   "One commit brings a governing hail of the root holder and the hails of a member, of two bots and of the owner. A case holds no name of a commit: "
   "each hail stands by its own signature, whoever brought it.",
   {"g0": ST, "g1": ST, "n1": SG(A, ALEX), "n2": SG("org.coordinator", COORD), "n3": VO("rust.planner", PLANNER), "n4": SG(M, ROOT)}, head="g1",
   carries=["carried-trees/113-rev66-c3-13", "carrying-filings/105-rev66-c1-05", "deciders/062-default-push", "deciders/069-rev66-direct-brief"],
   changed="The roster asked who filed a commit, and refused a filing by one without the right to file. Replay in hail/2 reads no name of a commit: "
           "a hail stands by its own signature and where it lands. Who may push is the repository's to guard, and a tool's to ask before it files.")
