# The cases of the amendments of 9 Dec 2026, second set, read by make_record_cases.py after signing_cases.py:
# signing that is optional or enforced, cover that is kept, and a hail that lands once.
# Each expected result is written by hand. A case here names every hail of its record.
# ruff: noqa

COVER, DUPL, FIXED = "h-gov-cover-dropped", "h-id-duplicate-path", "h-record-fixed"
BOP = "person.bo"
DW, DL, AH = "docs.writer sess-1", "docs.lead sess-1", "alex.helper sess-1"
LO = "define.lands-once"
ROOTS = {"root-keys": [ROOT.pub, SPARE.pub], "root-holder": "person.morgan"}


def OPT(**record):
    """An organisation's record with optional signing and root keys. As O(), and beside it: a member without a key; a team whose lead
    has no key and that names no filer, with a second bot; and a bot of a person's home without a key."""
    d = O(signing="optional")
    d["people"]["bo"] = {"role": "member"}
    d["teams"]["docs"] = {"lead": "docs.lead"}
    d["bots"]["docs.lead"] = {"answered-by": "docs", "role": "lead", "kind": "planner"}
    d["bots"]["docs.writer"] = {"answered-by": "docs", "kind": "builder"}
    d["bots"]["alex.helper"] = {"answered-by": "person.alex", "kind": "builder"}
    d["record"].update(record)
    return d


def opt(doc=None):
    r = Rec(); r.gov("g0", doc if doc is not None else OPT(), by=BOTH)
    return r


def then(r, doc, name="g1", sup="g0", by=(ROOT,), **kw):
    """The next governing hail of the root holder."""
    kw.setdefault("after", [sup])
    r.gov(name, doc, sup=sup, by=list(by), **kw)
    return r


def again(r, name, of, first=False, commit=None):
    """A second file with the bytes of a hail of the record, at the other of the two paths of that hail: the one with the depth
    of months, which comes later in the order of paths. first: the second file takes the path with the day, and the hail the other."""
    r.hails[name] = dict(r.hails[of], path=month(r.hails[of]["path"]))
    if first:
        r.hails[name]["path"], r.hails[of]["path"] = r.hails[of]["path"], r.hails[name]["path"]
    if commit is None:
        r.commits.append([name])
    else:
        r.commits[commit].append(name)
    return r


# ---------------------------------------------------------------------------------------------
# The first hail and the chain where signing is optional and root keys are named
# ---------------------------------------------------------------------------------------------
case("first-hail-with-optional-signing-and-root-keys", opt(), RG,
     "A record begins with optional signing and names its root keys: the first hail is of its root holder and proves both. The keys in force are "
     "given as where signing is enforced.", head="g0", results={"g0": ST}, own={}, keys=ORGK)
r = Rec(); r.gov("g0", OPT(), by=[ROOT])
case("first-hail-with-optional-signing-spare-not-proven", r, RG, "The first hail names two root keys and proves one.", halt="h-genesis",
     fact="genesis-signed")
BOSS = put(OPT(), ("people", "bo", "role"), "owner")
r = Rec(); r.gov("g0", BOSS, frm="person.bo", by=BOTH)
case("first-hail-with-optional-signing-not-from-the-root-holder", r, RG,
     "Signing is optional and the first hail names root keys. Its sender is a second owner: where root keys are named the first hail is of the "
     "root holder it names, and of no other owner.", halt="h-genesis", fact="genesis-form")
case("optional-governing-hail-signed", then(opt(), named(OPT(), "Two")), RV,
     "Signing is optional and the head names root keys: the root holder governs, and signs with a root key.", head="g1", results={"g0": ST, "g1": ST})
case("optional-governing-hail-unsigned", then(opt(), named(OPT(), "Two"), by=[]), RV,
     "Optional signing leaves no governing hail unsigned where the head names root keys.", head="g0", results={"g0": ST, "g1": SIGN}, fact="root-signed")
r = opt(BOSS); r.gov("g1", named(BOSS, "Two"), frm="person.bo", sup="g0", after=["g0"])
case("optional-governing-hail-by-an-owner-who-is-not-the-root-holder", r, RV,
     "A second owner, who has no key, sends a governing hail where the head names root keys: the root holder alone governs.", head="g0",
     results={"g0": ST, "g1": "h-gov-sender"}, fact="may-govern")
PR = P(**ROOTS)
r = Rec(); r.gov("g0", P()); say(r, "n1", M, to="morgan.helper"); then(r, PR, by=BOTH)
say(r, "n2", M, to="morgan.helper", after=["g1"]); say(r, "n3", M, [ROOT], to="morgan.helper", after=["g1"]); say(r, "n4", MH, to="person.morgan", after=["g1"])
c2("hails-before-and-after-root-keys-are-named", r, RC,
   "The owner names the root keys and leaves signing optional. The hail before stands unsigned as it stood. After it the owner, who holds the root "
   "keys, is heard only signed. The owner's bot has no key yet and is heard unsigned.",
   {"g0": ST, "n1": UN, "g1": ST, "n2": SIGN, "n3": SG(M, ROOT), "n4": UN}, head="g1", fact="covered")
case("root-keys-named-with-optional-signing-without-a-signature", two(P(), PR), RV,
     "The hail that names the root keys carries no block, and signing stays optional: it is held like the hail that enforces signing.", head="g0",
     results={"g0": ST, "g1": SIGN}, fact="root-signed")
case("root-keys-named-with-optional-signing-spare-not-proven", two(P(), PR, by=[ROOT]), RV, "The root key signs; the spare is not proven.", head="g0",
     results={"g0": ST, "g1": POP}, fact="root-keys-proven")
r = two(P(), PR, by=BOTH); r.pin = (hashlib.sha256(r.hails["g0"]["data"]).hexdigest(), [ROOT, SPARE])
case("pin-holds-the-root-keys-named-with-optional-signing", r, "define.pin",
     "The first root keys of a record are those of the first standing hail that names root keys, whatever its signing.", head="g1",
     results={"g0": ST, "g1": ST})
r = two(P(), P(**{"root-keys": [ROOT2.pub, SPARE.pub], "root-holder": "person.morgan"}), by=[ROOT2, SPARE])
r.pin = (hashlib.sha256(r.hails["g0"]["data"]).hexdigest(), [ROOT, SPARE])
case("pin-of-other-root-keys-named-with-optional-signing", r, "define.pin", "The reader pinned other root keys than the record first names.",
     halt="h-record-pin")

# the record moves one way
case("root-keys-dropped", then(opt(), mb.without_keys(OPT())), RV,
     "The head names root keys; the next hail, signed with a root key, names none and holds no key. Root keys once named stay named.", head="g0",
     results={"g0": ST, "g1": FIXED}, fact="record-fixed")
case("enforced-signing-taken-back-to-optional", org2(O(signing="optional")), RV,
     "Signing was enforced; the next hail keeps every key and makes signing optional.", head="g0", results={"g0": ST, "g1": FIXED}, fact="record-fixed")
FULLY = put(put(OPT(signing="enforced"), ("people", "bo", "first-key"), dict(mb.FIRST, id="bo-1", public=BO.pub)),
            ("bots", "docs.lead", "keys"), {"signing": LEAD.pub})
r = opt(); say(r, "n1", DW); say(r, "n2", BOP); then(r, FULLY); say(r, "n3", DW, after=["g1"]); say(r, "n4", BOP, after=["g1"])
say(r, "n5", BOP, [BO], after=["g1"])
c2("hails-before-and-after-optional-signing-is-enforced", r, RC,
   "Signing was optional and is enforced, once the member and the lead have their keys. What stood unsigned stands. After it nobody is heard "
   "unsigned: the bot without a key, whose team names no filer, is covered by nobody.",
   {"g0": ST, "n1": UN, "n2": UN, "g1": ST, "n3": SIGN, "n4": SIGN, "n5": SG(BOP, BO)}, head="g1", fact="covered")
case("optional-signing-enforced-with-a-person-without-a-key", then(opt(), OPT(signing="enforced")), "define.own-reading",
     "A hail enforces signing while a member and a lead have no key: its own reading refuses it, and signing stays optional.", head="g0",
     results={"g0": ST, "g1": "h-gov-required"})

# ---------------------------------------------------------------------------------------------
# Who is heard unsigned where signing is optional and root keys are named
# ---------------------------------------------------------------------------------------------
r = opt(); say(r, "n1", BOP)
c2("optional-person-without-a-key-is-heard-unsigned", r, "define.covered",
   "A member who has no first key sends a hail without a block: it stands unsigned.", {"g0": ST, "n1": UN})
r = opt(); say(r, "n1", BOP, [STRANGER]); say(r, "n2", BOP, [ALEX]); say(r, "n3", BOP, [ROOT])
c2("optional-person-without-a-key-a-block-counts-for-nothing", r, "define.covered",
   "The hails of a member without a key carry a block of nobody's key, of another member's and of a root key: each stands unsigned, and no key "
   "counts for it.", {"g0": ST, "n1": UN, "n2": UN, "n3": UN})
r = opt(); say(r, "n1", A); say(r, "n2", A, [ALEX])
c2("optional-person-with-a-key-signs", r, RC, "A member who has a first key has cover: a hail in their name without a block is void, and the signed one stands.",
   {"g0": ST, "n1": SIGN, "n2": SG(A, ALEX)}, fact="covered")
r = opt(); say(r, "n1", M); say(r, "n2", M, [SPARE])
c2("optional-root-holder-signs", r, RC, "The root holder has cover by the root keys.", {"g0": ST, "n1": SIGN, "n2": SG(M, SPARE)}, fact="covered")
r = opt(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX2], after=["s1"])
c2("optional-person-with-a-key-gives-a-key-of-their-own", r, RS,
   "A member who has a first key gives themselves a second key by their own hail, signed with the first, and signs a hail with it.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX2)}, own={"alex": "s1"})
r = opt(); r.own("s1", "bo", {"keys": {"laptop": kd(BO, (HAIL, G))}}, after=["g0"], by=[BO])
c2("optional-person-without-a-key-enrols-none", r, RS,
   "A member who has no key sends a SELF-GOVERNANCE hail that gives a key and proves it. No active key of the sender signs it: nobody gives "
   "themselves a first key.", {"g0": ST, "s1": SIGN}, fact="self-signed", own={})
BOBOT = put(OPT(), ("bots", "bo.helper"), {"answered-by": "person.bo", "kind": "builder"})
r = opt(BOBOT); r.own("s1", "bo", {"intervals": {"bo.helper": {"wake-interval": 600}}}, after=["g0"])
c2("optional-person-without-a-key-sets-no-interval", r, RS,
   "A member who has no key sets an interval for a bot of theirs, as they could where no root keys are named. Where root keys are named a "
   "SELF-GOVERNANCE hail is signed: until the root holder enrols a first key, the member sets none.", {"g0": ST, "s1": SIGN}, fact="self-signed", own={})
r = opt(); say(r, "n1", BU); say(r, "n2", BU, [BUILDER])
c2("optional-bot-with-a-key-signs", r, RC, "A bot that has a signing key has cover.", {"g0": ST, "n1": SIGN, "n2": SG("rust.builder", BUILDER)},
   fact="covered")
r = opt(); say(r, "n1", HE); say(r, "n2", HE, [PLANNER])
c2("optional-bot-under-a-filer-is-vouched-for", r, RC,
   "A bot without a key whose team names a filer has cover: its hail without a block is void, and the one its filer signs is vouched for.",
   {"g0": ST, "n1": SIGN, "n2": VO("rust.planner", PLANNER)}, fact="covered")
r = opt(); say(r, "n1", DW); say(r, "n2", DL); say(r, "n3", DW, [PLANNER])
c2("optional-bot-without-key-or-filer-is-heard-unsigned", r, "define.has-cover",
   "A team names no filer. Its bot and its lead have no key: both are heard unsigned. A block of the filer of another team counts for nothing.",
   {"g0": ST, "n1": UN, "n2": UN, "n3": UN})
r = opt(); say(r, "n1", AH); say(r, "n2", AH, [ALEX])
c2("optional-bot-of-a-persons-home-is-heard-unsigned", r, "define.has-cover",
   "A bot whose home is a person has no filer. Without a key it is heard unsigned; the key of the person it answers to covers no hail of it.",
   {"g0": ST, "n1": UN, "n2": UN})
r = opt(); say(r, "n1", "person.dave")
c2("optional-hail-of-nobody", r, RC, "A hail in the name of a person the record does not list is void, with optional signing too.",
   {"g0": ST, "n1": ADDR}, fact="sender-listed")

# a channel whose host signs, while those the host works with have no key yet
CHO = C()
CHO["record"].update({"root-keys": [ROOT.pub, SPARE.pub], "root-holder": "person.ana"})
CHO["bots"]["ana.helper"] = {"answered-by": "person.ana", "keys": {"signing": HELPER.pub}}
AN, HB = "person.ana", "ana.helper sess-1"
r = Rec(); r.gov("g0", cut(CHO, ("people", "carol", "matters")), frm=AN, by=BOTH)   # the collaborator's entry lists no matters: held to none
say(r, "n1", AN, [ROOT], to="person.bob"); say(r, "n2", HB, [HELPER], to=AN); say(r, "n3", "person.bob", to=AN); say(r, "n4", "person.carol", to=AN)
say(r, "n5", PL, to=AN); say(r, "n6", AN, to="person.bob"); say(r, "n7", HB, to=AN)
c2("channel-host-signs-and-the-others-are-heard-unsigned", r, RC,
   "A channel with optional signing. The host holds the root keys and signs, and so does the host's bot, which has its key. A member, a "
   "collaborator and the member's bot have no key yet: their hails stand unsigned. A hail in the host's name or in the name of the host's bot "
   "without a block is void.",
   {"g0": ST, "n1": SG(AN, ROOT), "n2": SG("ana.helper", HELPER), "n3": UN, "n4": UN, "n5": UN, "n6": SIGN, "n7": SIGN}, fact="covered")
JOINED = put(CHO, ("people", "dave"), {"standing": "collaborator", "ends": "2026-12-31T00:00:00Z"})   # taken in for no named matters
ENROLLED = put(JOINED, ("people", "dave", "first-key"), dict(mb.FIRST, id="dave-1", public=BO2.pub))
r = Rec(); r.gov("g0", CHO, frm=AN, by=BOTH); r.gov("g1", JOINED, frm=AN, sup="g0", after=["g0"], by=[ROOT])
say(r, "n1", "person.dave", to=AN, after=["g1"]); r.gov("g2", ENROLLED, frm=AN, sup="g1", after=["g1"], by=[SPARE])
say(r, "n2", "person.dave", to=AN, after=["g2"]); say(r, "n3", "person.dave", [BO2], to=AN, after=["g2"])
c2("channel-collaborator-joins-and-is-enrolled-later", r, RC,
   "The host takes a new collaborator into the channel with a governing hail signed with a root key. The collaborator has no key and is heard "
   "unsigned. Later the host enrols a first key for them: from there their hail without a block is void, the signed one stands, and what "
   "stood unsigned stands.",
   {"g0": ST, "g1": ST, "n1": UN, "g2": ST, "n2": SIGN, "n3": SG("person.dave", BO2)}, head="g2", fact="covered")

# decisions, verdicts and redactions never stand unsigned
r = opt(); say(r, "q1", CO, [COORD], marker="QUESTION", to=BOP, keys=ASK, body=("Two tasks wait.",), ask="Choose A or B.")
say(r, "d1", BOP, marker="DECISION", to="org.coordinator", re=("q1",), keys=[("answer", "yes")], body=(), after=["q1"])
c2("optional-decision-of-a-person-without-a-key", r, RC,
   "A member without a key is asked to decide and answers with a DECISION without a block. A decision never stands unsigned where root keys are "
   "named: who decides has a key.", {"g0": ST, "q1": QS, "d1": SIGN}, fact="covered")
r = opt(put(OPT(), ("people", "alex", "role"), "owner")); say(r, "q1", CO, [COORD], marker="QUESTION", to=A, keys=ASK, body=("Two tasks wait.",), ask="Choose A or B.")
say(r, "d1", A, [(ALEX, DEC)], marker="DECISION", to="org.coordinator", re=("q1",), keys=[("answer", "yes")], body=(), after=["q1"])
c2("optional-decision-of-a-person-with-a-key", r, "define.namespace-of-a-marker", "An owner with a first key signs the DECISION in its namespace.",
   {"g0": ST, "q1": QS, "d1": SG(A, ALEX)})


def judged(frm, by):
    r = opt(); say(r, "n1", PL, [PLANNER])
    say(r, "v1", frm, by, marker="VERDICT", to="rust.planner", re=("n1",), keys=[("verdict", "ready"), ("tier", "standard")], after=["n1"])
    return r


c2("optional-verdict-of-a-bot-without-cover", judged(DW, []), RC,
   "A bot without a key, whose team names no filer, sends a VERDICT without a block. Its other hails stand unsigned; a verdict never does.",
   {"g0": ST, "n1": PS, "v1": SIGN}, fact="covered")
c2("optional-verdict-vouched", judged(HE, [PLANNER]), RC, "With optional signing too a verdict is never vouched for.", {"g0": ST, "n1": PS, "v1": INDEP},
   fact="signed-directly")
c2("optional-verdict-signed-by-its-sender", judged(BU, [BUILDER]), RC, "A bot signs its own VERDICT.",
   {"g0": ST, "n1": PS, "v1": SG("rust.builder", BUILDER)})
r = opt(); say(r, "n1", A, [ALEX], after=None)
say(r, "x1", BOP, marker="REDACTION", to="record", re=("n1",), keys=[("reason", "secret-leak"), ("original-after", "none")],
    body=("A key was pasted into this hail.",), folder="governance", after=["n1"])
c2("optional-redaction-of-a-person-without-a-key", r, RC,
   "A REDACTION is of the namespace of governing. From a member without a key it is void: it never stands unsigned.",
   {"g0": ST, "n1": SG(A, ALEX), "x1": SIGN}, fact="covered")
r = opt(); say(r, "n1", BOP, marker="AWAY"); say(r, "n2", BOP, marker="BACK", after=["n1"])
say(r, "n3", DL, marker="FORCED END", to="docs.writer", keys=[("bot", "docs.writer"), ("session", "sess-9")])
say(r, "n4", DW, marker="EXPIRE", re=("n1",), after=["n1"])
c2("optional-controls-of-senders-without-cover", r, RC,
   "AWAY, BACK, FORCED END and EXPIRE are of the set always-covered: where root keys are named, none of them stands unsigned, from a sender "
   "without cover neither.", {"g0": ST, "n1": SIGN, "n2": SIGN, "n3": SIGN, "n4": SIGN}, fact="covered")

# cover comes, and what stood unsigned stands
BOK = put(OPT(), ("people", "bo", "first-key"), dict(mb.FIRST, id="bo-1", public=BO.pub))
r = opt(); say(r, "n1", BOP); then(r, BOK); say(r, "n2", BOP, after=["g1"]); say(r, "n3", BOP, [BO], after=["g1"])
c2("person-gets-a-key-and-is-heard-unsigned-no-more", r, RC,
   "The root holder enrols a first key for a member. The member's earlier hail stands unsigned as it stood. From there a hail in the member's name "
   "without a block is void.", {"g0": ST, "n1": UN, "g1": ST, "n2": SIGN, "n3": SG(BOP, BO)}, head="g1", fact="covered")
BOK2 = put(put(BOK, ("people", "bo", "first-key"), dict(mb.FIRST, id="bo-2", public=BO2.pub)), ("revoked-keys", "bo-1"),
           {"public": BO.pub, "holder": "person.bo", "cut": []})
r = opt(); say(r, "n1", BOP); then(r, BOK); say(r, "n2", BOP, [BO], after=["g1"]); then(r, BOK2, name="g2", sup="g1")
c2("unsigned-hail-does-not-fall", r, "define.cover-falls",
   "A member's hail stands unsigned. The member gets a key and signs a second hail; then the key is revoked. The signed hail falls. The unsigned "
   "one leans on no signature and stands.", {"g0": ST, "n1": UN, "g1": ST, "n2": (REVOKED, "g2"), "g2": ST}, head="g2")
FILED = put(put(OPT(), ("teams", "docs", "filers"), ["docs.lead"]), ("bots", "docs.lead"),
            {"answered-by": "docs", "role": "lead", "kind": "planner", "keys": {"signing": LEAD.pub}, "grants": [{"act": "hail.file", "teams": ["docs"]}]})
r = opt(); say(r, "n1", DW); then(r, FILED); say(r, "n2", DW, after=["g1"]); say(r, "n3", DW, [LEAD], after=["g1"])
c2("bot-comes-under-a-filer-and-is-heard-unsigned-no-more", r, RC,
   "A team names its lead as filer, with a key. Its bot without a key has cover from there: its hail without a block is void, and the filer vouches.",
   {"g0": ST, "n1": UN, "g1": ST, "n2": SIGN, "n3": VO("docs.lead", LEAD)}, head="g1", fact="covered")

# ---------------------------------------------------------------------------------------------
# Cover that is kept
# ---------------------------------------------------------------------------------------------
BARE = put(cut(OPT(), ("people", "alex", "first-key")), ("retired-keys", "alex-1"), old(ALEX, "person.alex"))
case("person-left-without-a-key", then(opt(), BARE), RV,
     "A member's first key is retired and none takes its place, while the member stays a person of the record: who had cover would be heard unsigned "
     "again.", head="g0", results={"g0": ST, "g1": COVER}, fact="cover-kept")
case("person-key-dropped-and-not-listed", then(opt(), cut(OPT(), ("people", "alex", "first-key"))), RV,
     "The first key is gone and stands in no table: that fault comes first.", head="g0", results={"g0": ST, "g1": LEFT}, fact="leaves-listed")
NEWA = put(BARE, ("people", "alex", "first-key"), dict(mb.FIRST, id="alex-2", public=ALEXN.pub))
case("person-key-replaced-with-optional-signing", then(opt(), NEWA), RV, "The first key is retired and another takes its place: cover is kept.", head="g1",
     results={"g0": ST, "g1": ST})
AWAYA = cut(cut(OPT(), ("people", "alex")), ("bots", "alex.helper"))
AWAYA["retired-people"] = {"alex": {"since": "2026-12-09"}}
AWAYA["retired-keys"] = {"alex-1": old(ALEX, "person.alex")}
case("person-with-a-key-leaves-the-record", then(opt(), AWAYA), RV,
     "The member leaves the record, with the bot of their home: who is no person of the hail needs no cover there.", head="g1", results={"g0": ST, "g1": ST})
HANDO = put(O(signing="optional", **{"root-keys": [ROOT2.pub, SPARE2.pub], "root-holder": "person.alex"}), ("people", "alex"), {"role": "owner"})
HANDO["retired-keys"] = {"root-1": old(ROOT, "person.morgan"), "spare-1": old(SPARE, "person.morgan"), "alex-1": old(ALEX, "person.alex")}
r = Rec(); r.gov("g0", O(signing="optional"), by=BOTH); then(r, HANDO, by=[ROOT, ROOT2, SPARE2])
case("former-root-holder-left-without-a-key", r, RV,
     "The root holder hands the record over and stays an owner without a first key: who held the root keys had cover, and keeps it or leaves.",
     head="g0", results={"g0": ST, "g1": COVER}, fact="cover-kept")
r = Rec(); r.gov("g0", O(signing="optional"), by=BOTH)
then(r, put(HANDO, ("people", "morgan", "first-key"), dict(mb.FIRST, id="morgan-1", public=MORGAN1.pub)), by=[ROOT, ROOT2, SPARE2])
case("former-root-holder-gets-a-first-key", r, RV, "The same, and the former root holder gets a first key.", head="g1", results={"g0": ST, "g1": ST})
WK = put(OPT(), ("bots", "docs.writer", "keys"), {"signing": BUILDER2.pub})
case("bot-left-without-a-key-and-without-a-filer", then(opt(WK), put(OPT(), ("retired-keys", "writer-1"), old(BUILDER2, "docs.writer"))), RV,
     "A bot whose team names no filer had a key. The key is retired and none takes its place: the bot would be heard unsigned again.", head="g0",
     results={"g0": ST, "g1": COVER}, fact="cover-kept")
HK1 = put(OPT(), ("bots", "rust.helper", "keys"), {"signing": HELPER.pub})
r = opt(HK1); say(r, "n1", HE, [HELPER]); then(r, put(OPT(), ("retired-keys", "helper-1"), old(HELPER, "rust.helper")))
say(r, "n2", HE, [PLANNER], after=["g1"]); say(r, "n3", HE, [HELPER], after=["g1"])
c2("bot-drops-its-key-and-goes-back-under-its-filer", r, RC,
   "A bot whose team names a filer had a key. The key is retired: the bot keeps cover, for its filer vouches from there.",
   {"g0": ST, "n1": SG("rust.helper", HELPER), "g1": ST, "n2": VO("rust.planner", PLANNER), "n3": SIGN}, head="g1", fact="covered")
NOFILER = put(cut(OPT(), ("teams", "rust", "filers")), ("bots", "rust.planner", "grants"), [{"act": "hail.message", "to": ["rust.*"]}])
case("team-drops-its-filer-over-a-bot-without-a-key", then(opt(), NOFILER), RV,
     "A team names no filer any more. Its bot without a key was vouched for and would be heard unsigned.", head="g0",
     results={"g0": ST, "g1": COVER}, fact="cover-kept")
case("team-drops-its-filer-and-its-bot-gets-a-key", then(opt(), put(NOFILER, ("bots", "rust.helper", "keys"), {"signing": HELPER.pub})), RV,
     "The same, and the bot gets a signing key: cover is kept.", head="g1", results={"g0": ST, "g1": ST})
case("team-drops-its-filer-and-its-bot-leaves", then(opt(), cut(NOFILER, ("bots", "rust.helper"))), RV,
     "The same, and the bot leaves the record.", head="g1", results={"g0": ST, "g1": ST})
OTHER = put(put(OPT(), ("teams", "rust", "filers"), ["rust.builder"]), ("bots", "rust.planner", "grants"), [{"act": "hail.message", "to": ["rust.*"]}])
OTHER = put(OTHER, ("bots", "rust.builder", "grants"), [mb.PUSH, {"act": "hail.file", "teams": ["rust"]}])
r = opt(); then(r, OTHER); say(r, "n1", HE, [BUILDER], after=["g1"]); say(r, "n2", HE, [PLANNER], after=["g1"])
c2("team-names-another-filer-with-optional-signing", r, RC, "The team names another bot as its filer: the bot without a key keeps cover, and the new filer vouches.",
   {"g0": ST, "g1": ST, "n1": VO("rust.builder", BUILDER), "n2": SIGN}, head="g1", fact="covered")
ENF = put(cut(O(), ("teams", "rust", "filers")), ("bots", "rust.planner", "grants"), [{"act": "hail.message", "to": ["rust.*"]}])
r = Rec(); r.gov("g0", O(signing="optional"), by=BOTH); say(r, "n1", HE, [PLANNER]); then(r, ENF); say(r, "n2", HE, [PLANNER], after=["g1"])
say(r, "n3", HE, after=["g1"])
c2("filer-dropped-where-the-hail-enforces-signing", r, "define.cover-kept",
   "The hail enforces signing and drops the filer of a team. That cover is kept is asked where the hail's signing is optional: under enforced "
   "signing nobody is heard unsigned. The bot without a key is covered by nobody from there, as in every record with enforced signing.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER), "g1": ST, "n2": SIGN, "n3": SIGN}, head="g1")

# who leaves and comes back is still the one who had cover
WGONE = put(cut(WK, ("bots", "docs.writer")), ("retired-keys", "writer-1"), old(BUILDER2, "docs.writer"))
WBACK = put(WGONE, ("bots", "docs.writer"), {"answered-by": "docs", "kind": "builder"})
r = opt(WK); say(r, "n1", DW, [BUILDER2]); then(r, WGONE); then(r, WBACK, name="g2", sup="g1"); say(r, "n2", DW, after=["g1"])
c2("bot-with-a-key-leaves-and-comes-back-without-one", r, RV,
   "A bot whose team names no filer had a key. One governing hail takes the bot out of the record and retires its key; the next brings the bot "
   "back without a key. Held against the head alone nothing is amiss, for the head holds no such bot. The bot had cover in a governing hail that "
   "stood: the hail that brings it back without cover is void, and the bot stays out.",
   {"g0": ST, "n1": SG("docs.writer", BUILDER2), "g1": ST, "g2": COVER, "n2": ADDR}, head="g1", fact="cover-kept")
WNEW = put(WGONE, ("bots", "docs.writer"), {"answered-by": "docs", "kind": "builder", "keys": {"signing": HELPER.pub}})
r = opt(WK); then(r, WGONE); then(r, WNEW, name="g2", sup="g1"); say(r, "n1", DW, after=["g2"]); say(r, "n2", DW, [HELPER], after=["g2"])
c2("bot-with-a-key-leaves-and-comes-back-with-another", r, RC,
   "The same, and the bot comes back with another key: it has cover, and is held to a signature as before.",
   {"g0": ST, "g1": ST, "g2": ST, "n1": SIGN, "n2": SG("docs.writer", HELPER)}, head="g2", fact="covered")
r = opt(WK); then(r, WGONE); then(r, named(WGONE, "Two"), name="g2", sup="g1"); then(r, named(WGONE, "Three"), name="g3", sup="g2")
then(r, named(WBACK, "Three"), name="g4", sup="g3")
case("bot-comes-back-without-a-key-four-hails-later", r, RV,
     "The bot that had a key left three governing hails ago. Neither the head nor the hail before the head holds it. Cover is read off every "
     "governing hail that stood: the bot comes back with cover or not at all.", head="g3",
     results={"g0": ST, "g1": ST, "g2": ST, "g3": ST, "g4": COVER}, fact="cover-kept")
r = opt(); then(r, cut(NOFILER, ("bots", "rust.helper"))); then(r, NOFILER, name="g2", sup="g1"); say(r, "n1", HE, after=["g1"])
c2("bot-under-a-filer-leaves-and-comes-back-where-the-team-names-none", r, RV,
   "A bot without a key was vouched for by the filer of its team. One governing hail takes the bot out and drops the filer; the next brings the "
   "bot back. Its team names no filer now and it has no key: it had cover, and the hail that brings it back is void.",
   {"g0": ST, "g1": ST, "g2": COVER, "n1": ADDR}, head="g1", fact="cover-kept")
r = opt(); then(r, cut(NOFILER, ("bots", "rust.helper"))); then(r, OPT(), name="g2", sup="g1"); say(r, "n1", HE, after=["g2"])
say(r, "n2", HE, [PLANNER], after=["g2"])
c2("bot-under-a-filer-leaves-and-comes-back-under-a-filer", r, RC,
   "The same, and the team names its filer again in the hail that brings the bot back: the bot has cover, and the filer vouches.",
   {"g0": ST, "g1": ST, "g2": ST, "n1": SIGN, "n2": VO("rust.planner", PLANNER)}, head="g2", fact="covered")
r = opt(); then(r, cut(OPT(), ("bots", "docs.writer"))); then(r, OPT(), name="g2", sup="g1"); say(r, "n1", DW, after=["g2"])
c2("bot-without-cover-leaves-and-comes-back", r, "define.cover-kept",
   "A bot that had no key, in a team that names no filer, leaves and comes back as it was. It never had cover: the hail stands, and the bot is "
   "heard unsigned as before.", {"g0": ST, "g1": ST, "g2": ST, "n1": UN}, head="g2")
r = opt(); then(r, WK, by=[]); then(r, named(OPT(), "Two"), name="g2", sup="g0"); say(r, "n1", DW, after=["g2"])
c2("key-given-by-a-void-hail-is-no-cover", r, RV,
   "A governing hail that gives a bot a key carries no block and is void. The next governing hail leaves the bot without a key. Cover is read off "
   "the governing hails that stood: the bot never had it.", {"g0": ST, "g1": SIGN, "g2": ST, "n1": UN}, head="g2", fact="root-signed")
CGONE = put(cut(CHO, ("bots", "ana.helper")), ("retired-keys", "helper-1"), old(HELPER, "ana.helper"))
r = Rec(); r.gov("g0", CHO, frm=AN, by=BOTH); say(r, "n1", HB, [HELPER], to=AN); r.gov("g1", CGONE, frm=AN, sup="g0", after=["g0"], by=[ROOT])
r.gov("g2", put(CGONE, ("bots", "ana.helper"), {"answered-by": "person.ana"}), frm=AN, sup="g1", after=["g1"], by=[ROOT])
c2("channel-bot-leaves-and-comes-back-without-a-key", r, RV,
   "In a channel the host's bot had a key. The host takes the bot out and retires the key, then brings the bot back without one: void.",
   {"g0": ST, "n1": SG("ana.helper", HELPER), "g1": ST, "g2": COVER}, head="g1", fact="cover-kept")
TGONE = cut(cut(cut(FILED, ("teams", "docs")), ("bots", "docs.lead")), ("bots", "docs.writer"))
TGONE["retired-keys"] = {"lead-1": old(LEAD, "docs.lead")}
TBACK = put(OPT(), ("retired-keys", "lead-1"), old(LEAD, "docs.lead"))
r = opt(FILED); then(r, TGONE); then(r, TBACK, name="g2", sup="g1")
case("team-leaves-and-comes-back-without-its-filer", r, RV,
     "A team named its lead as filer; the lead had a key and vouched for the team's second bot. The team leaves with both bots and comes back, "
     "naming no filer, both bots without a key. Each had cover.", head="g1", results={"g0": ST, "g1": ST, "g2": COVER}, fact="cover-kept")
r = opt(FILED); then(r, TGONE); then(r, put(TBACK, ("bots", "docs.lead", "keys"), {"signing": HELPER.pub}), name="g2", sup="g1")
case("team-comes-back-and-only-its-lead-has-a-key", r, RV,
     "The same, and the lead comes back with another key while the team names no filer. The second bot was vouched for and comes back with no key "
     "and no filer: cover by a filer is remembered like cover by a key.", head="g1", results={"g0": ST, "g1": ST, "g2": COVER}, fact="cover-kept")
r = opt(WK); then(r, WGONE); then(r, put(FULLY, ("retired-keys", "writer-1"), old(BUILDER2, "docs.writer")), name="g2", sup="g1")
say(r, "n1", DW, after=["g2"])
c2("bot-comes-back-without-a-key-where-the-hail-enforces-signing", r, "define.cover-kept",
   "The bot that had a key comes back without one in the hail that enforces signing. That cover is kept is asked where the hail's signing is "
   "optional: the hail stands, and under enforced signing the bot without a key is heard by nobody.",
   {"g0": ST, "g1": ST, "g2": ST, "n1": SIGN}, head="g2")

# ---------------------------------------------------------------------------------------------
# A hail lands once
# ---------------------------------------------------------------------------------------------
r = base(); say(r, "n1", A, [ALEX]); again(r, "copy", "n1")
c2("hail-filed-twice", r, LO, "A signed hail stands. A second file with the same bytes lands at another path: the id is held, and the file is void.",
   {"g0": ST, "n1": SG(A, ALEX), "copy": DUPL})
r = base(); say(r, "n1", A, [ALEX]); again(r, "copy", "n1", commit=1)
c2("hail-and-its-copy-in-one-commit", r, LO,
   "One commit brings two files of the same bytes. One of them holds the id and stands, and the other is void. Which of the two it is shows in no "
   "result, for their bytes are equal; the next case tells them apart.",
   {"g0": ST, "n1": SG(A, ALEX), "copy": DUPL})
r = base(); say(r, "n1", A, [ALEX]); say(r, "copy", A, [ALEX], body=("Another text.",), at=2, commit=1)
r.hails["n1"]["path"] = month(r.hails["n1"]["path"])
assert r.hails["copy"]["data"] != r.hails["n1"]["data"]
c2("of-two-files-in-one-commit-the-first-by-path-holds-the-id", r, LO,
   "One commit brings two files that state one id and hold other texts, each rightly signed. The second lies at the path with the day of the "
   "id, the first at the path with the month alone, which comes later in the order of paths: the second holds the id and stands, and the "
   "first is void. The hash of the hail that stands says which of the two it is.",
   {"g0": ST, "copy": SG(A, ALEX), "n1": DUPL})
r = base(); then(r, named(O(), "Two")); again(r, "copy", "g1", commit=1)
case("governing-hail-and-its-copy-in-one-commit", r, LO,
     "A governing hail and a second file of its bytes in one commit. The second file is in no tie: the hail stands and is the head.", head="g1",
     results={"g0": ST, "g1": ST, "copy": DUPL})
r = base(); say(r, "n1", A, [ALEX]); say(r, "n2", A, [ALEX], body=("Another text.",), at=2)
r.hails["n2"]["path"] = month(r.hails["n2"]["path"])
c2("second-file-with-the-id-and-other-bytes", r, LO,
   "A second hail of the same sender states the id of the first and holds another text, rightly signed: void, whatever it holds.",
   {"g0": ST, "n1": SG(A, ALEX), "n2": DUPL})
r = base(); say(r, "nx", A, [ALEX], body=("Another text.",)); say(r, "n1", A, [ALEX], after=["g0", "nx"], at=2, commit=1)
r.hails["nx"]["path"] = month(r.hails["nx"]["path"])
c2("the-file-at-the-earlier-path-holds-the-id-and-names-the-other-in-vain", r, LO,
   "One commit brings two files that state one id. The file at the earlier path names the other in after. Who holds an id is read off the paths "
   "before any file of the commit is read: the file at the earlier path holds it, its after line names no file, and the other is void.",
   {"g0": ST, "n1": SG(A, ALEX), "nx": DUPL})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); say(r, "n1", A, [ALEX])
r.own("s2", "alex", dict(S1, intervals={}), sup="s1", after=["s1", "n1"], by=[ALEX2])
r.gov("g1", put(O(), ("retired-keys", "alex-laptop"), old(ALEX2, "person.alex")), sup="g0", after=["g0"], by=[ROOT], commit=3)
again(r, "copy", "n1", commit=3)
c2("second-file-does-not-delay-a-hail-that-names-the-first", r, "define.landing",
   "One commit brings a member's own hail, a governing hail that retires the key which signed it, and a second file of an earlier hail that the "
   "own hail names in after. An after line names the file that holds the id, of the commit before: the own hail does not wait for the second "
   "file. It lands before the governing hail, by its path, and its signature counts where it lands.",
   {"g0": ST, "s1": ST, "n1": SG(A, ALEX), "s2": ST, "g1": ST, "copy": DUPL}, head="g1", own={"alex": "s2"})
r = base(); r.gov("gx", V2, sup="g0", after=["g0"], by=[ROOT], at=1)
r.hails["gx"]["path"] = month(r.hails["gx"]["path"]); say(r, "n1", A, [ALEX])
c2("second-file-of-a-later-version-stops-no-reading", r, LO,
   "A governing hail of rules-version 2 would stop the reading. This one states the id of the first hail: it counts for nothing, and the hail "
   "after it is judged.", {"g0": ST, "gx": DUPL, "n1": SG(A, ALEX)})
r = base(); say(r, "n1", A, [ALEX2]); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); again(r, "copy", "n1")
c2("void-hail-filed-again-after-its-key-is-given", r, LO,
   "A hail is void where it lands: its key is given only later. Its bytes are filed again after the key is given. Judged afresh they would stand; "
   "the id is spent, and nothing that was void comes back.", {"g0": ST, "n1": SIGN, "s1": ST, "copy": DUPL}, own={"alex": "s1"})
r = base(); say(r, "n1", A, [ALEX])
r.hails["bad"] = dict(r.hails["n1"], data=r.hails["n1"]["data"].replace(b"sources: 0\n", b"sources: 1\n[src#1] hail:" + r.ref("g0").encode() + b"\n"))
r.hails["n1"]["path"] = month(r.hails["n1"]["path"])
r.commits = [["g0"], ["bad"], ["n1"]]
c2("refused-file-holds-its-id", r, LO,
   "A file states an id and is refused in its own reading, for a source no line cites. The hail as it was meant lands after it with the same id: "
   "the first file holds the id, and the second is void.", {"g0": ST, "bad": "h-source-uncited", "n1": DUPL})
r = base(); say(r, "n1", CO, [COORD]); say(r, "nx", CO, [COORD], body=("Another text.",), at=2)
r.hails["nx"]["path"] = month(r.hails["nx"]["path"])
r.gov("g1", put(NEWB, ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": [r.ref("nx")]}), sup="g0",
      after=["g0", "nx"], by=[ROOT])
c2("cut-names-a-second-file", r, RV,
   "A hail that revokes a key names in its cut, and in after, a second file by its id and its own hash. No reference names such a file: it is no "
   "parent and no ancestor.", {"g0": ST, "n1": SG("org.coordinator", COORD), "nx": DUPL, "g1": "h-cut-not-ancestor"}, fact="cut-in-ancestors")

# who holds an id is read off the commits and the paths, and no hail waits for a file that holds none
def other_file(r, name, of):
    """A second file with the id of a hail of the record and another text, at the other path of that hail. It is put into no commit."""
    h = r.hails[of]
    data = h["data"].replace(b"The lane is open.", b"Another text.")
    assert data != h["data"]
    r.hails[name] = dict(h, data=data, path=month(h["path"]))


def held_back(one_commit):
    """An owner's hail n1, and a second file nx with its id and another text. Two governing hails in one commit: g2, at the earlier path,
    replaces g1 and names nx in after, by its id and its own hash."""
    r = Rec(); r.gov("g0", P()); say(r, "n1", M, to="morgan.helper"); other_file(r, "nx", "n1")
    r.gov("g1", named(P(), "One"), sup="g0", after=["g0"], at=5); r.gov("g2", named(P(), "Two"), sup="g1", after=["nx"], at=4)
    r.commits = [["g0"], ["n1", "g2", "g1", "nx"]] if one_commit else [["g0"], ["n1"], ["g2", "g1", "nx"]]
    return r


c2("second-file-of-other-bytes-holds-back-no-hail-that-names-it", held_back(False), "define.landing",
   "A hail holds its id from an earlier commit. A later commit brings two governing hails and a second file with that id and other bytes. The "
   "governing hail at the earlier path replaces the other, and names the second file in after by its id and its own hash. An after line names "
   "the file that holds the id, and the hash it names is not that file's: it names no file, and the hail waits for nothing. It lands first, "
   "by its path, names a head that is not the head, and is void, as it is without the second file.",
   {"g0": ST, "n1": UN, "g2": FORK, "g1": ST, "nx": DUPL}, head="g1", fact="names-head")
c2("second-file-of-other-bytes-in-the-commit-of-the-first-holds-back-no-hail", held_back(True), "define.landing",
   "The same in one commit. Of the two files with one id the one at the earlier path holds it, before any file of the commit is read; the "
   "other holds nothing, and the hail that names it waits for nothing.",
   {"g0": ST, "g2": FORK, "g1": ST, "n1": UN, "nx": DUPL}, head="g1", fact="names-head")
r = base(); say(r, "n9", CO, [COORD], at=3); say(r, "n1", A, [ALEX], after=["g0", "n9"], at=2); say(r, "nx", A, [ALEX], body=("Another text.",), at=2)
r.hails["nx"]["path"] = month(r.hails["nx"]["path"])
r.commits = [["g0"], ["n1", "nx", "n9"]]
c2("the-file-that-holds-the-id-waits-and-keeps-it", r, LO,
   "One commit brings two files that state one id, and a third hail. The file at the earlier path names the third hail in after and so is read "
   "after it; the other file waits for nothing. Who holds an id is read off the paths, not off the order in which the files of a commit are "
   "read: the file at the earlier path holds it and stands, and the other is void.",
   {"g0": ST, "n9": QS, "n1": SG(A, ALEX), "nx": DUPL})
r = base(); say(r, "n1", A, [ALEX]); r.gov("g1", V2, sup="g0", after=["g0"], by=[ROOT]); again(r, "copy", "g0", first=True, commit=2)
c2("second-file-in-the-commit-where-the-reading-stops", r, LO,
   "One commit brings a governing hail of rules-version 2 and, at an earlier path, a second file with the bytes of the first hail. A file whose "
   "id another file holds stands after every other file of its commit: it stands after the stop, and is not judged.",
   {"g0": ST, "n1": SG(A, ALEX), "g1": STOPPED, "copy": STOPPED})

# ---------------------------------------------------------------------------------------------
# Identities in a channel: replay reads none of them, and the table of the retired is kept
# ---------------------------------------------------------------------------------------------
CID = put(put(C(), ("people", "ana", "identities"), ["forge:ana"]), ("people", "bob", "identities"), ["forge:bob"])
CID2 = put(put(CID, ("people", "bob", "identities"), ["forge:bob-2"]), ("retired-identities", "forge:bob"), {"person": "person.bob"})
r = Rec(); r.gov("g0", CID, frm=AN); say(r, "n1", "person.bob", to=AN); r.gov("g1", CID2, frm=AN, sup="g0", after=["g0"])
say(r, "n2", "person.bob", to=AN, after=["g1"]); r.gov("g2", cut(CID2, ("retired-identities",)), frm=AN, sup="g1", after=["g1"])
c2("channel-identities-ride-along-and-the-retired-stay", r, RV,
   "A channel that names no root keys lists an identity for its host and one for a member. The host retires the member's identity and gives the "
   "member another: the hail stands, and the member is heard unsigned before and after, for replay reads no identity and nobody's right to "
   "file. A third hail drops the retired identity from its table: what is retired stays listed, in a channel as in every record.",
   {"g0": ST, "n1": UN, "g1": ST, "n2": UN, "g2": MONO}, head="g1", fact="tables-kept")
