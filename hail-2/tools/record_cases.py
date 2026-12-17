# The cases, read by make_record_cases.py. Each expected result is written by hand.
# ruff: noqa

def O(**record):
    """An organisation's record with enforced signing: root and spare, an owner, a member with a first key, three keyed bots."""
    d = copy.deepcopy(mb.ORG)
    d["record"].update({"root-keys": [ROOT.pub, SPARE.pub]})
    d["record"].update(record)
    d["people"]["alex"]["first-key"] = dict(mb.FIRST, public=ALEX.pub)
    d["bots"]["org.coordinator"]["keys"] = {"signing": COORD.pub}
    d["bots"]["rust.planner"]["keys"] = {"signing": PLANNER.pub}
    d["bots"]["rust.builder"]["keys"] = {"signing": BUILDER.pub}
    return d


def P(**record):
    """A personal record that names no root keys."""
    d = copy.deepcopy(mb.PERSONAL)
    d["record"]["date-depth"] = "day"
    d["record"].update(record)
    return d


def PON(**record):
    """The same record with enforced signing."""
    d = P(signing="enforced", **{"root-keys": [ROOT.pub, SPARE.pub], "root-holder": "person.morgan"})
    d["record"].update(record)
    d["bots"]["morgan.helper"]["keys"] = {"signing": HELPER.pub}
    return d


def C():
    """A channel that names no root keys: a host, a member, a collaborator."""
    return copy.deepcopy(mb.CHANNEL)


def OU():
    """An organisation's record that names no root keys: two people, one team, one bot."""
    return {"record": {"spec": "hail/2-draft", "rules-version": 1, "kind": "org", "name": "Example org", "signing": "optional", "date-depth": "day"},
            "people": {"morgan": {"role": "owner"}, "alex": {"role": "member"}},
            "teams": {"org": {"org": True, "principal": "org.coordinator"}},
            "bots": {"org.coordinator": {"answered-by": "org", "role": "principal"}}}


def put(doc, path, value):
    d = copy.deepcopy(doc)
    x = d
    for k in path[:-1]:
        x = x.setdefault(k, {})
    x[path[-1]] = value
    return d


def cut(doc, path):
    d = copy.deepcopy(doc)
    x = d
    for k in path[:-1]:
        x = x[k]
    del x[path[-1]]
    return d


def named(doc, name):
    return put(doc, ("record", "name"), name)


def old(key, holder):
    return {"public": key.pub, "holder": holder, "since": "2026-12-09"}


ST = "stands"
FORK, SIGN, POP, MONO, LEFT = "h-gov-chain-fork", "h-signature-required", "h-pop-missing", "h-gov-monotone-dropped", "h-gov-not-retired"
RG, RV, RS = "rule.genesis", "rule.governance", "rule.self"
ORGK = {"person.morgan": [(ROOT, ALL3), (SPARE, ALL3)], "person.alex": [(ALEX, ALL3)], "org.coordinator": [(COORD, [HAIL])],
        "rust.planner": [(PLANNER, [HAIL])], "rust.builder": [(BUILDER, [HAIL])]}
BOTH = [ROOT, SPARE]

# ---------------------------------------------------------------------------------------------
# The first hail, and the pin
# ---------------------------------------------------------------------------------------------
r = Rec(); r.gov("g0", O(), by=BOTH)
case("first-hail-signed", r, RG, "An organisation's record begins with a governing hail that proves both of its root keys.", head="g0",
     results={"g0": ST}, own={}, keys=ORGK, carries=["reading-chain/014-first-roster", "owner-keys/001-first-enrollment"],
     changed="The roster verified its first file against the identities and keys it brought; hail/2 asks the first hail to prove each root key.")
r = Rec(); r.gov("g0", P())
case("first-hail-unsigned-personal", r, RG, "A personal record that names no root keys begins with a hail of its owner: no signature is asked.", head="g0",
     results={"g0": ST}, own={}, keys={})
r = Rec(); r.gov("g0", C(), frm="person.ana")
case("first-hail-unsigned-channel", r, RG, "A channel that names no root keys begins with a hail of its host.", head="g0", results={"g0": ST})
r = Rec(); r.note("n0"); r.gov("g0", P())
case("first-hail-is-no-governing-hail", r, RG, "The first hail is an INFORMATION; the governing hail comes in the second commit.", halt="h-genesis",
     fact="genesis-form")
r = Rec(); r.gov("g0", put(P(), ("record", "colour"), "blue"))
case("first-hail-with-a-fault-of-its-own", r, RG, "The first hail holds a key the body does not have: its own reading fails, and so the record has no first hail.",
     halt="h-genesis", fact="genesis-form")
r = Rec(); r.gov("g0", P(), sup="20261208T0900Z-person.morgan-a2b3c4 " + "7" * 64)
case("first-hail-with-supersedes", r, RG, "The first hail says it replaces another.", halt="h-genesis", fact="genesis-form")
r = Rec(); r.gov("g0", P(), re=("20261208T0900Z-person.morgan-a2b3c4 " + "7" * 64,))
case("first-hail-with-a-reference", r, RG, "The first hail answers another in re.", halt="h-genesis", fact="genesis-form")
r = Rec(); r.gov("g0", P())
r.hails["g0"]["data"] = r.hails["g0"]["data"].replace(b"after: none", b"after: 20261208T0900Z-person.morgan-a2b3c4 " + b"7" * 64)
case("first-hail-with-a-parent", r, RG, "The first hail names a parent in after.", halt="h-genesis", fact="genesis-form")
r = Rec(); r.gov("g0", OU(), frm="person.alex")
case("first-hail-from-a-member", r, RG, "No root keys are named and the sender is a member, no owner.", halt="h-genesis", fact="genesis-form")
r = Rec(); r.gov("g0", O(), frm="person.alex", by=BOTH)
case("first-hail-not-from-the-root-holder", r, RG, "The first hail names root keys and its sender is not the root holder it names.", halt="h-genesis",
     fact="genesis-form")
r = Rec(); r.gov("g0", O())
case("first-hail-unsigned-where-root-keys-are-named", r, RG, "The first hail names root keys and carries no signature block.", halt="h-genesis",
     fact="genesis-signed")
r = Rec(); r.gov("g0", O(), by=[ROOT])
case("first-hail-spare-not-proven", r, RG, "The root key signs; the spare does not: a root key nobody has shown to work.", halt="h-genesis",
     fact="genesis-signed")
r = Rec(); r.gov("g0", O(), by=[(ROOT, HAIL), (SPARE, HAIL)])
case("first-hail-signed-in-another-namespace", r, RG, "Both keys sign, in the namespace hail: no proof in the namespace of governing.",
     halt="h-genesis", fact="genesis-signed")
r = Rec(); r.gov("g0", O(), by=[STRANGER, SPARE])
case("first-hail-signed-by-a-stranger", r, RG, "A key the hail does not name signs in place of the root key.", halt="h-genesis", fact="genesis-signed")
r = Rec(); r.gov("g0", O(), by=[(ROOT, G, {"frame": b"hail/2-draft\nend hail/2-draft\n"}), SPARE])
case("first-hail-signature-over-other-bytes", r, RG, "The root key's block is a good signature of other bytes than this frame.", halt="h-genesis",
     fact="genesis-signed")

r = Rec(); r.gov("g0", O(), by=BOTH); r.pin = (hashlib.sha256(r.hails["g0"]["data"]).hexdigest(), [SPARE, ROOT])
case("pin-holds", r, "define.record-id", "The reader's pin names this first hail and its two root keys, in another order.", head="g0", results={"g0": ST},
     carries=["discovery/028-fork-or-mirror", "discovery/029-renamed-repository"],
     changed="The roster compared no address of a repository and read a mirror as the original; hail/2 knows a record by the hash of its first hail, wherever the repository lies.")
r = Rec(); r.gov("g0", O(), by=BOTH); r.pin = ("7" * 64, None)
case("pin-of-another-record", r, "define.pin", "The reader pinned a record with another first hail.", halt="h-record-pin",
     carries=["owner-keys/002-recovery", "owner-keys/003-unverified-then-recovery"],
     changed="The roster counted a recovery made in person after every key was lost. hail/2 lets no reader follow a new beginning by itself: the record is another record until a person pins it.")
r2 = Rec(); r2.gov("g0", P()); r2.gov("g1", PON(**{"root-keys": [ROOT2.pub, SPARE.pub]}), sup="g0", after=["g0"], by=[ROOT2, SPARE])
r2.pin = (hashlib.sha256(r2.hails["g0"]["data"]).hexdigest(), [ROOT, SPARE])
case("pin-of-other-first-root-keys", r2, "define.pin", "The record began without root keys; a later hail named other root keys than the reader pinned.",
     halt="h-record-pin")
r = Rec(); r.gov("g0", P()); r.pin = (hashlib.sha256(r.hails["g0"]["data"]).hexdigest(), [ROOT, SPARE])
case("pin-with-root-keys-before-signing", r, "define.pin", "The pin holds root keys; the record has none yet: nothing to compare.", head="g0",
     results={"g0": ST})
r = Rec(); r.gov("g0", O(), by=BOTH)
r.gov("g1", put(O(**{"root-keys": [ROOT2.pub, SPARE.pub]}), ("retired-keys", "root-1"), old(ROOT, "person.morgan")), sup="g0", after=["g0"], by=[ROOT, ROOT2])
r.pin = (hashlib.sha256(r.hails["g0"]["data"]).hexdigest(), [ROOT, SPARE])
case("pin-holds-after-a-root-key-changed", r, "define.pin", "The pin holds the first root keys; that the record has changed one since is no mismatch.",
     head="g1", results={"g0": ST, "g1": ST})
r = Rec(); r.gov("g0", O(), by=BOTH); r.complete = False
case("record-not-whole", r, RG, "The reader's copy does not reach back to the first commit.", halt="h-record-incomplete", fact="whole-chain",
     carries=["reading-chain/013-unreadable-chain", "reading-chain/042-h11-unreadable"])

# ---------------------------------------------------------------------------------------------
# The chain where no root keys are named
# ---------------------------------------------------------------------------------------------
def two(doc0, doc1, frm="person.morgan", frm1=None, **kw):
    r = Rec(); r.gov("g0", doc0, frm=frm)
    kw.setdefault("sup", "g0"); kw.setdefault("after", ["g0"])
    r.gov("g1", doc1, frm=frm1 or frm, **kw)
    return r


case("unsigned-second-hail", two(P(), named(P(), "Morgan's own")), RV, "The owner changes the name of the record; the hail names the head.", head="g1",
     results={"g0": ST, "g1": ST})
case("unsigned-second-hail-without-supersedes", two(P(), named(P(), "Morgan's own"), sup=None), RV, "The second governing hail names no head.",
     head="g0", results={"g0": ST, "g1": FORK}, fact="names-head")
r = Rec(); r.gov("g0", P()); r.gov("g1", named(P(), "Morgan's own"), sup=r.hails["g0"]["id"] + " " + "7" * 64, after=["g0"])
case("unsigned-second-hail-names-another-hash", r, RV, "It names the head by its id and another hash.", head="g0", results={"g0": ST, "g1": FORK},
     fact="names-head")
r = two(P(), named(P(), "One")); r.gov("g2", named(P(), "Two"), sup="g0", after=["g1"])
case("unsigned-third-hail-names-the-first", r, RV, "The third governing hail names the first, which is no longer the head.", head="g1",
     results={"g0": ST, "g1": ST, "g2": FORK}, fact="names-head")
case("unsigned-hail-from-a-member", two(OU(), named(OU(), "Other"), frm1="person.alex"), RV, "A member, no owner, sends a governing hail.", head="g0",
     results={"g0": ST, "g1": "h-gov-sender"}, fact="may-govern")
case("unsigned-hail-from-a-person-not-listed", two(P(), named(P(), "Other"), frm1="person.zed"), RV, "The sender is no person of the record.",
     head="g0", results={"g0": ST, "g1": "h-gov-sender"}, fact="may-govern")
case("unsigned-channel-hail-from-a-member", two(C(), put(C(), ("record", "name"), "Other"), frm="person.ana", frm1="person.bob"), RV,
     "In a channel a member, not the host, sends a governing hail.", head="g0", results={"g0": ST, "g1": "h-gov-sender"}, fact="may-govern")
r = two(OU(), put(OU(), ("people", "alex", "role"), "owner")); r.gov("g2", named(put(OU(), ("people", "alex", "role"), "owner"), "Other"),
                                                                          frm="person.alex", sup="g1", after=["g1"])
case("unsigned-hail-from-a-new-owner", r, "define.governing-state", "The owner makes a member an owner; the new owner then governs: the sender is held against the head.",
     head="g2", results={"g0": ST, "g1": ST, "g2": ST})
case("unsigned-kind-changed", two(P(), put(P(), ("record", "kind"), "channel"), frm1="person.morgan"), "define.own-reading",
     "A personal record's second hail calls the record a channel and keeps the body of a personal record: its own reading fails first, at the role of its person.",
     head="g0", results={"g0": ST, "g1": "h-gov-key"})
CH2 = put(put(P(), ("record", "kind"), "channel"), ("people", "morgan"), {"standing": "host"})
case("unsigned-kind-changed-with-a-body-of-that-kind", two(P(), CH2), RV, "The second hail is a sound body of a channel: the kind of a record does not change.",
     head="g0", results={"g0": ST, "g1": "h-record-fixed"}, fact="record-fixed")
r = two(P(), named(P(), "Morgan's own"), extra=STRANGER.block(b"other bytes\n"))
case("unsigned-hail-with-a-block-that-does-not-verify", r, "define.signature", "No root keys are named; the hail carries a block that verifies nothing: it counts for nothing.",
     head="g1", results={"g0": ST, "g1": ST})
GONE = cut(C(), ("people", "bob"))
GONE = cut(GONE, ("bots", "rust.planner"))
case("unsigned-person-leaves-unlisted", two(C(), GONE, frm="person.ana"), RV, "A member leaves the channel and is not listed as retired.", head="g0",
     results={"g0": ST, "g1": LEFT}, fact="leaves-listed")
LISTED = put(GONE, ("retired-people", "bob"), {"since": "2026-12-09"})
case("unsigned-person-leaves-listed", two(C(), LISTED, frm="person.ana"), RV, "The member leaves and stands in the table of retired people.", head="g1",
     results={"g0": ST, "g1": ST})
r = two(C(), LISTED, frm="person.ana"); r.gov("g2", GONE, frm="person.ana", sup="g1", after=["g1"])
case("retired-person-entry-dropped", r, RV, "The third hail no longer lists the retired person.", head="g1", results={"g0": ST, "g1": ST, "g2": MONO},
     fact="tables-kept", carries=["identities/010-retirement-drop", "identities/011-retirement-drop-and-reuse", "identities/015-drop-ordinary-forge-repair",
                                  "identities/016-restore-lost-retirement", "deciders/059-retirement-person-change"],
     changed="The roster kept the retirement in force and refused every right until it was put back. hail/2 voids the governing hail that drops the entry, and the head before it stays in force.")
r = two(C(), LISTED, frm="person.ana"); r.gov("g2", put(GONE, ("retired-people", "bob"), {"since": "2026-12-10"}), frm="person.ana", sup="g1", after=["g1"])
case("retired-person-entry-changed", r, RV, "The third hail lists the retired person with another day.", head="g1", results={"g0": ST, "g1": ST, "g2": MONO},
     fact="tables-kept")
r = two(C(), LISTED, frm="person.ana"); r.gov("g2", named(LISTED, "Workbook two"), frm="person.ana", sup="g1", after=["g1"])
case("retired-person-entry-kept", r, RV, "The third hail keeps the entry as it stood.", head="g2", results={"g0": ST, "g1": ST, "g2": ST},
     carries=["identities/014-retirement-remove-bot-keep-entry", "identities/017-restore-kept-retirement"])

# ---------------------------------------------------------------------------------------------
# Naming the root keys
# ---------------------------------------------------------------------------------------------
PK = {"person.morgan": [(ROOT, ALL3), (SPARE, ALL3)], "morgan.helper": [(HELPER, [HAIL])]}
case("root-keys-named-and-signing-enforced", two(P(), PON(), by=BOTH), RV, "The owner names the root keys and enforces signing in one hail, which proves both keys. The hail before it stands as it stood.",
     head="g1", results={"g0": ST, "g1": ST}, keys=PK)
case("root-keys-named-without-a-signature", two(P(), PON()), RV, "The hail that names the root keys carries no block.", head="g0",
     results={"g0": ST, "g1": SIGN}, fact="root-signed")
case("root-keys-named-by-a-key-the-hail-does-not-name", two(P(), PON(), by=[STRANGER]), RV, "It is signed by a key that is none of its root keys.",
     head="g0", results={"g0": ST, "g1": SIGN}, fact="root-signed")
case("root-keys-named-spare-not-proven", two(P(), PON(), by=[ROOT]), RV, "The root key signs; the spare is not proven.", head="g0",
     results={"g0": ST, "g1": POP}, fact="root-keys-proven")
OU2 = put(OU(), ("people", "alex", "role"), "owner")
ON2 = put(put(OU2, ("record", "signing"), "enforced"), ("record", "root-keys"), [ROOT.pub, SPARE.pub])
ON2 = put(put(ON2, ("record", "root-holder"), "person.alex"), ("people", "morgan", "first-key"), dict(mb.FIRST, id="morgan-1", public=MORGAN1.pub))
ON2 = put(ON2, ("bots", "org.coordinator", "keys"), {"signing": COORD.pub})
case("root-keys-named-for-another-holder", two(OU2, ON2, by=BOTH), RV,
     "Two owners; one sends the hail that names the root keys, and names the other as root holder: the sender is not its own root holder.", head="g0",
     results={"g0": ST, "g1": SIGN}, fact="root-signed")
case("root-keys-named-by-their-holder", two(OU2, ON2, frm1="person.alex", by=BOTH), RV, "The other owner sends it, and is its root holder.", head="g1",
     results={"g0": ST, "g1": ST})
case("root-keys-named-by-a-member-who-names-himself-owner", two(OU(), ON2, frm1="person.alex", by=BOTH), RV,
     "A member sends a hail that makes him owner and root holder: who may govern is read off the head.", head="g0",
     results={"g0": ST, "g1": "h-gov-sender"}, fact="may-govern")
r = two(P(), PON(), by=BOTH); r.gov("g2", P(), sup="g1", after=["g1"], by=[ROOT])
case("signing-enforced-and-taken-back", r, RV, "Signing was enforced; the next hail names no root keys and makes signing optional.", head="g1", results={"g0": ST, "g1": ST, "g2": "h-record-fixed"},
     fact="record-fixed")

# ---------------------------------------------------------------------------------------------
# The chain where root keys are named
# ---------------------------------------------------------------------------------------------
def org2(doc1, by=(ROOT,), frm1="person.morgan", **kw):
    r = Rec(); r.gov("g0", O(), by=BOTH)
    kw.setdefault("sup", "g0"); kw.setdefault("after", ["g0"])
    r.gov("g1", doc1, frm=frm1, by=list(by), **kw)
    return r


N1 = named(O(), "Example org two")
case("root-hail", org2(N1), RV, "The root holder changes the name of the record and signs with the root key.", head="g1", results={"g0": ST, "g1": ST},
     carries=["reading-chain/003-table-row-3", "owner-keys/004-add-key"])
case("root-hail-signed-by-the-spare", org2(N1, by=[SPARE]), RV, "The same, signed with the spare, a security key.", head="g1", results={"g0": ST, "g1": ST})
case("root-hail-unsigned", org2(N1, by=[]), RV, "A governing hail without a signature where the head names root keys.", head="g0", results={"g0": ST, "g1": SIGN},
     fact="root-signed", carries=["reading-chain/002-table-row-2", "reading-chain/010-restore-newcomer"],
     changed="The roster refused every right while an unverified change stood unhealed. hail/2 voids the hail, passes it over, and keeps the head in force.")
case("root-hail-signed-by-a-first-key", org2(N1, by=[ALEX]), RV, "The root holder's hail is signed with the first key of another person.", head="g0",
     results={"g0": ST, "g1": SIGN}, fact="root-signed")
case("governing-hail-from-a-member", org2(N1, by=[ALEX], frm1="person.alex"), RV,
     "A member signs a governing hail with a first key that takes the namespace of governing: only the root holder governs.", head="g0",
     results={"g0": ST, "g1": "h-gov-sender"}, fact="may-govern")
case("root-hail-in-the-namespace-hail", org2(N1, by=[(ROOT, HAIL)]), RV, "The root key signs in the namespace hail.", head="g0",
     results={"g0": ST, "g1": SIGN}, fact="root-signed")
case("root-hail-without-supersedes", org2(N1, sup=None), RV, "A signed governing hail that names no head.", head="g0", results={"g0": ST, "g1": FORK},
     fact="names-head")
r = org2(N1); r.gov("g2", named(O(), "Three"), sup="g0", after=["g1"], by=[ROOT])
case("root-hail-names-an-older-hail", r, RV, "A signed hail of the root holder names the first hail, not the head: no hail is taken out of the chain again.",
     head="g1", results={"g0": ST, "g1": ST, "g2": FORK}, fact="names-head")
r = Rec(); r.gov("g0", O(), by=BOTH)
b0 = r.hails["g0"]["data"].decode().split("end hail/2-draft\n")[1].split("\n")[:-1]
r.gov("g1", N1, sup="g0", after=["g0"], extra=b0[:b0.index("-----END SSH SIGNATURE-----") + 1])
case("root-hail-with-the-block-of-another-hail", r, RV, "The block is the root key's good signature of the first hail, copied.", head="g0",
     results={"g0": ST, "g1": SIGN}, fact="root-signed")
for nm, opt, about in (
        ("s-not-below-the-order", {"spoil": "s-plus-order"}, "The number S of the signature is its value plus the order of the group: the same point, another number."),
        ("inner-hash-sha256", {"hash_name": b"sha256"}, "The block names sha256 as its hash."),
        ("trailing-byte", {"spoil": "trailing"}, "One byte follows the signature inside the block."),
        ("version-2", {"version": 2}, "The block says version 2."),
        ("reserved-field-not-empty", {"reserved": b"x"}, "The reserved field of the block holds a byte.")):
    case("root-hail-block-" + nm, org2(N1, by=[(ROOT, G, opt)]), RV, about + " The block does not verify.", head="g0", results={"g0": ST, "g1": SIGN},
         fact="root-signed")
case("root-hail-security-key-without-presence", org2(N1, by=[(SPARE, G, {"flags": 0})]), RV,
     "The spare signs with a byte of flags in which presence is not set.", head="g0", results={"g0": ST, "g1": SIGN}, fact="root-signed")
case("root-hail-security-key-with-presence-and-verification", org2(N1, by=[(SPARE, G, {"flags": 5, "counter": 4000000000})]), "define.signature-security-key",
     "The spare signs with presence and verification set, and a high counter.", head="g1", results={"g0": ST, "g1": ST})
case("root-hail-with-a-block-that-verifies-nothing-beside-a-good-one", org2(N1, by=[(STRANGER, G), ROOT]), "define.signs",
     "A stranger's block stands before the root key's: another block changes nothing.", head="g1", results={"g0": ST, "g1": ST})

ROT = put(O(**{"root-keys": [ROOT2.pub, SPARE.pub]}), ("retired-keys", "root-1"), old(ROOT, "person.morgan"))
ROTK = dict(ORGK, **{"person.morgan": [(ROOT2, ALL3), (SPARE, ALL3)]})
case("root-key-changed", org2(ROT, by=[ROOT, ROOT2]), RV, "A new root key takes the place of the old: the old key signs, the new key proves itself, the old is listed as retired.",
     head="g1", results={"g0": ST, "g1": ST}, keys=ROTK, carries=["identities/008-owner-replacement-old", "owner-keys/005-revoke-key"])
case("root-key-changed-without-proof", org2(ROT, by=[ROOT]), RV, "The new root key does not prove itself.", head="g0", results={"g0": ST, "g1": POP},
     fact="root-keys-proven", keys=ORGK)
case("root-key-changed-signed-by-the-new-key-alone", org2(ROT, by=[ROOT2]), RV, "Only the new key signs: a key that the head does not name governs nothing.",
     head="g0", results={"g0": ST, "g1": SIGN}, fact="root-signed",
     carries=["identities/007-owner-replacement-new", "reading-chain/036-h7-untrusted-key-protected", "trusted-files/015-mismatched-key-repair-protected"])
case("root-key-leaves-unlisted", org2(O(**{"root-keys": [ROOT2.pub, SPARE.pub]}), by=[ROOT, ROOT2]), RV,
     "The old root key is gone from the root keys and stands in no table.", head="g0", results={"g0": ST, "g1": LEFT}, fact="leaves-listed")
case("root-key-leaves-listed-for-another-holder", org2(put(O(**{"root-keys": [ROOT2.pub, SPARE.pub]}), ("retired-keys", "root-1"), old(ROOT, "person.alex")),
                                                       by=[ROOT, ROOT2]), RV, "The old root key is listed as retired, as a key of another person.", head="g0",
     results={"g0": ST, "g1": LEFT}, fact="leaves-listed")
r = org2(ROT, by=[ROOT, ROOT2]); r.gov("g2", named(ROT, "Three"), sup="g1", after=["g1"], by=[ROOT])
case("retired-root-key-signs-again", r, RV, "After the change the old root key signs a governing hail: it is inactive from where its retirement landed.",
     head="g1", results={"g0": ST, "g1": ST, "g2": SIGN}, fact="root-signed",
     carries=["owner-keys/028-revocation-by-order", "owner-keys/033-removed-key-ordinary-file"],
     changed="The roster judged a commit by the key file in force; hail/2 judges a hail by the governing state where it lands, whatever date it claims.")
r = org2(ROT, by=[ROOT, ROOT2]); r.gov("g2", put(ROT, ("revoked-keys", "root-1"), {"public": ROOT.pub, "holder": "person.morgan", "cut": []}),
                                       sup="g1", after=["g1"], by=[ROOT2])
case("former-root-key-revoked", r, RV, "A later hail lists the old root key as revoked: that would take away the hails it signed, the chain among them.",
     head="g1", results={"g0": ST, "g1": ST, "g2": "h-root-protected"}, fact="root-not-revoked")
HAND = put(put(O(**{"root-keys": [ROOT2.pub, SPARE2.pub], "root-holder": "person.alex"}), ("people", "alex"), {"role": "owner"}),
           ("people", "morgan", "first-key"), dict(mb.FIRST, id="morgan-1", public=MORGAN1.pub))
HAND["retired-keys"] = {"root-1": old(ROOT, "person.morgan"), "spare-1": old(SPARE, "person.morgan"), "alex-1": old(ALEX, "person.alex")}
r = org2(HAND, by=[ROOT, ROOT2, SPARE2])
case("root-holder-handed-over", r, RV, "The root holder hands the record over: new root keys of another owner, each proven; the old keys retired.", head="g1",
     results={"g0": ST, "g1": ST},
     keys=dict(ORGK, **{"person.alex": [(ROOT2, ALL3), (SPARE2, ALL3)], "person.morgan": [(MORGAN1, ALL3)]}))
r = org2(HAND, by=[ROOT, ROOT2, SPARE2]); r.gov("g2", named(HAND, "Three"), frm="person.alex", sup="g1", after=["g1"], by=[ROOT2])
case("new-root-holder-governs", r, RV, "The new root holder signs the next hail.", head="g2", results={"g0": ST, "g1": ST, "g2": ST})
r = org2(HAND, by=[ROOT, ROOT2, SPARE2]); r.gov("g2", named(HAND, "Three"), sup="g1", after=["g1"], by=[MORGAN1])
case("old-root-holder-governs-no-more", r, RV, "The old root holder, still an owner, sends the next hail and signs with the first key he now has.",
     head="g1", results={"g0": ST, "g1": ST, "g2": "h-gov-sender"}, fact="may-govern")

# what leaves is listed; the tables only grow
NEWB = put(O(), ("bots", "rust.builder", "keys"), {"signing": BUILDER2.pub})
NEWBL = put(NEWB, ("retired-keys", "builder-1"), old(BUILDER, "rust.builder"))
case("bot-key-changed-unlisted", org2(NEWB), RV, "A bot gets a new signing key; the old one stands in no table.", head="g0", results={"g0": ST, "g1": LEFT},
     fact="leaves-listed")
case("bot-key-changed-listed", org2(NEWBL), RV, "The old key is listed as retired, with the bot as its holder.", head="g1", results={"g0": ST, "g1": ST},
     keys=dict(ORGK, **{"rust.builder": [(BUILDER2, [HAIL])]}))
case("bot-key-changed-listed-for-another-holder", org2(put(NEWB, ("retired-keys", "builder-1"), old(BUILDER, "rust.planner"))), RV,
     "The old key is listed as a key of another bot.", head="g0", results={"g0": ST, "g1": LEFT}, fact="leaves-listed")
case("bot-key-changed-and-revoked", org2(put(NEWB, ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": []})), RV,
     "The old key is listed as revoked: that too is a way a key ends.", head="g1", results={"g0": ST, "g1": ST})
NOBOT = cut(O(), ("bots", "rust.builder"))
case("bot-removed-key-unlisted", org2(NOBOT), RV, "A bot with a signing key is removed, and its key stands in no table.", head="g0",
     results={"g0": ST, "g1": LEFT}, fact="leaves-listed")
case("bot-removed-key-listed", org2(put(NOBOT, ("retired-keys", "builder-1"), old(BUILDER, "rust.builder"))), RV, "The bot is removed and its key retired.",
     head="g1", results={"g0": ST, "g1": ST})
NEWF = put(O(), ("people", "alex", "first-key"), dict(mb.FIRST, id="alex-2", public=ALEXN.pub))
case("first-key-changed-unlisted", org2(NEWF), RV, "A person gets a new first key; the old one stands in no table.", head="g0", results={"g0": ST, "g1": LEFT},
     fact="leaves-listed")
NEWFL = put(NEWF, ("retired-keys", "alex-1"), old(ALEX, "person.alex"))
case("first-key-changed-listed", org2(NEWFL), RV, "The old first key is listed as retired.", head="g1", results={"g0": ST, "g1": ST},
     keys=dict(ORGK, **{"person.alex": [(ALEXN, ALL3)]}), carries=["identities/009-key-change-keeps-attribution"])
NOALEX = put(cut(O(), ("people", "alex")), ("retired-people", "alex"), {"since": "2026-12-09"})
case("person-removed-key-unlisted", org2(NOALEX), RV, "A person leaves and is listed as retired; the person's first key stands in no table.", head="g0",
     results={"g0": ST, "g1": LEFT}, fact="leaves-listed")
NOALEXL = put(NOALEX, ("retired-keys", "alex-1"), old(ALEX, "person.alex"))
case("person-removed-and-all-listed", org2(NOALEXL), RV, "The person and the person's first key are both listed.", head="g1", results={"g0": ST, "g1": ST},
     keys={k: v for k, v in ORGK.items() if k != "person.alex"})
r = org2(NEWBL); r.gov("g2", NEWB, sup="g1", after=["g1"], by=[ROOT])
case("retired-key-entry-dropped", r, RV, "The next hail no longer lists the retired key.", head="g1", results={"g0": ST, "g1": ST, "g2": MONO}, fact="tables-kept")
r = org2(NEWBL); r.gov("g2", put(cut(NEWBL, ("retired-keys", "builder-1")), ("retired-keys", "builder-old"), old(BUILDER, "rust.builder")), sup="g1", after=["g1"], by=[ROOT])
case("retired-key-entry-renamed", r, RV, "The entry stands under another name with the same content: an entry is kept under its name.", head="g1",
     results={"g0": ST, "g1": ST, "g2": MONO}, fact="tables-kept")
IDR = put(O(), ("retired-identities", "old@forge.example.org"), {"bot": "rust.builder"})
r = org2(IDR); r.gov("g2", put(O(), ("retired-identities", "old@forge.example.org"), {"person": "person.alex"}), sup="g1", after=["g1"], by=[ROOT])
case("retired-identity-entry-changed", r, RV, "A retired identity of a bot is listed again as a person's.", head="g1", results={"g0": ST, "g1": ST, "g2": MONO},
     fact="tables-kept", carries=["deciders/060-retirement-to-bot", "identities/013-retirement-change-bot", "deciders/063-retired-identity"],
     changed="As for the retired person: the hail that changes the entry is void, and the head before it stays in force.")
REVB = put(NEWB, ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": []})
r = org2(REVB); r.gov("g2", put(NEWB, ("retired-keys", "builder-1"), old(BUILDER, "rust.builder")), sup="g1", after=["g1"], by=[ROOT])
case("revoked-key-entry-dropped", r, RV, "A revoked key is listed as retired in the next hail, and no longer as revoked.", head="g1",
     results={"g0": ST, "g1": ST, "g2": MONO}, fact="tables-kept")

# the cut of a revocation
def with_note(revoke_after, cut_of):
    r = Rec(); r.gov("g0", O(), by=BOTH); r.note("n1", after=["g0"]); r.note("n2", after=["n1"]); r.note("n3", after=["g0"])
    doc = put(NEWB, ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": [r.ref(x) if x in r.hails else x for x in cut_of]})
    r.gov("g1", doc, sup="g0", after=revoke_after, by=[ROOT])
    return r


case("cut-names-an-ancestor", with_note(["g0", "n2"], ["n2"]), RV, "The hail that revokes a key names a hail in its cut that is one of its parents.",
     head="g1", results={"g0": ST, "g1": ST})
case("cut-names-an-ancestor-of-a-parent", with_note(["g0", "n2"], ["n1"]), "define.ancestors", "The cut names a parent of a parent.", head="g1", results={"g0": ST, "g1": ST})
case("cut-names-no-ancestor", with_note(["g0", "n2"], ["n3"]), RV, "The cut names a hail of the record that the hail does not descend from.", head="g0",
     results={"g0": ST, "g1": "h-cut-not-ancestor"}, fact="cut-in-ancestors")
case("cut-names-a-hail-that-is-not-there", with_note(["g0", "n2"], ["20261208T0900Z-rust.builder-a2b3c4 " + "7" * 64]), RV,
     "The cut names a hail the record does not hold.", head="g0", results={"g0": ST, "g1": "h-cut-not-ancestor"}, fact="cut-in-ancestors")
r = with_note(["g0", "n2"], ["n2"])
doc2 = put(NEWB, ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": [r.ref("n2")]})
r.gov("g2", named(doc2, "Three"), sup="g1", after=["g0"], by=[ROOT])
case("cut-of-an-entry-the-head-holds", r, RV,
     "The entry stands unchanged in the next hail, which does not descend from the hail the cut names: a cut is held where its entry is added.", head="g2",
     results={"g0": ST, "g1": ST, "g2": ST})

# ties, void hails, a later version
r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT]); r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], by=[SPARE], commit=1)
case("two-governing-hails-in-one-commit", r, RV, "Two hails of the root holder land in one commit and both name the head: neither stands.", head="g0",
     results={"g0": ST, "g1": (FORK, "g2"), "g2": (FORK, "g1")}, fact="no-tie")
r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT]); r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], commit=1)
case("two-in-one-commit-and-the-second-unsigned", r, RV,
     "Of two hails in one commit that name the head, the second is unsigned: it ties with nobody. The first stands; where the second lands it names a hail that is no longer the head.",
     head="g1", results={"g0": ST, "g1": ST, "g2": FORK}, fact="names-head")
r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"]); r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT], commit=1)
case("two-in-one-commit-and-the-first-unsigned", r, RV, "Here the unsigned hail lands first: it is void for its missing signature, and the second stands.",
     head="g2", results={"g0": ST, "g1": SIGN, "g2": ST}, fact="root-signed")
r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT]); r.gov("g2", named(O(), "Two"), sup="g1", after=["g1"], by=[ROOT], commit=1)
case("two-in-one-commit-one-after-the-other", r, RV, "The second names the first, which names the head, and names it in after: both stand.", head="g2",
     results={"g0": ST, "g1": ST, "g2": ST})
r = org2(N1, by=[]); r.gov("g2", named(O(), "Three"), sup="g0", after=["g0"], by=[ROOT])
case("void-hail-is-passed-over", r, RV, "An unsigned hail is void; the next hail names the head before it and stands.", head="g2",
     results={"g0": ST, "g1": SIGN, "g2": ST}, fact="root-signed", carries=["reading-chain/001-table-row-1", "identities/006-uncounted-retirement"])
r = org2(N1, by=[]); r.gov("g2", named(O(), "Three"), sup="g1", after=["g1"], by=[ROOT])
case("hail-names-a-void-hail", r, RV, "The next hail names the void hail as its head.", head="g0", results={"g0": ST, "g1": SIGN, "g2": FORK}, fact="names-head")
r = org2(ROT, by=[]); r.gov("g2", named(ROT, "Three"), sup="g0", after=["g0"], by=[ROOT2, ROOT2])
case("key-of-a-void-hail-governs-nothing", r, RV, "A void hail named a new root key; that key then signs a hail: it is no root key of the head.", head="g0",
     results={"g0": ST, "g1": SIGN, "g2": SIGN}, fact="root-signed",
     carries=["reading-chain/037-h7-untrusted-key-ordinary", "trusted-files/016-mismatched-key-repair-ordinary"])
case("later-hail-with-a-fault-of-its-own", org2(put(O(), ("record", "colour"), "blue")), "define.own-reading",
     "A signed hail of the root holder holds a key the body does not have: void by its own reading, with that code.", head="g0",
     results={"g0": ST, "g1": "h-gov-key"}, carries=["reading-chain/004-table-row-4", "unknowns/024-owner-commit-unknown-value", "reading-chain/017-unknown-act-local",
                                                   "reading-chain/005-duplicate-identity-repair"],
     changed="The roster refused every right while an unsound state stood unhealed. hail/2 voids the hail and keeps the head in force.")
V2 = put(O(), ("record", "rules-version"), 2)
r = org2(V2); r.gov("g2", named(O(), "Three"), sup="g0", after=["g0"], by=[ROOT]); r.own("s1", "alex", {"intervals": {}}, after=["g0"], by=[ALEX])
case("governing-hail-of-a-later-version", r, "define.later-version", "A governing hail states rules-version 2: it and everything after it is not judged; the state is the one before.",
     head="g0", results={"g0": ST, "g1": ("not-judged", "h-rules-version-unknown"), "g2": ("not-judged", "h-rules-version-unknown"),
                         "s1": ("not-judged", "h-rules-version-unknown")}, own={})

# ---------------------------------------------------------------------------------------------
# A person's own chain
# ---------------------------------------------------------------------------------------------
def kd(key, ns=(HAIL,), label="laptop"):
    return {"public": key.pub, "kind": "signing", "namespaces": list(ns), "label": label, "added": "2026-12-09"}


def base():
    r = Rec(); r.gov("g0", O(), by=BOTH)
    return r


S1 = {"keys": {"laptop": kd(ALEX2, (HAIL, G))}}
S2 = {"keys": {"laptop": kd(ALEX2, (HAIL, G)), "phone": kd(ALEX3)}}
AK = dict(ORGK, **{"person.alex": [(ALEX, ALL3), (ALEX2, [HAIL, G])]})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
case("own-first-hail", r, RS, "A person gives themself a second key: the first key signs, the new key proves itself.", head="g0", results={"g0": ST, "s1": ST},
     own={"alex": "s1"}, keys=AK)
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
case("own-second-hail-signed-by-an-own-key", r, RS, "The next hail names the one before and is signed with the person's own key, which takes the namespace of governing.",
     head="g0", results={"g0": ST, "s1": ST, "s2": ST}, own={"alex": "s2"},
     keys=dict(ORGK, **{"person.alex": [(ALEX, ALL3), (ALEX2, [HAIL, G]), (ALEX3, [HAIL])]}))
r = base(); r.own("s1", "alex", {"keys": {"laptop": kd(ALEX2)}}, after=["g0"], by=[ALEX, ALEX2])
r.own("s2", "alex", {"keys": {"laptop": kd(ALEX2), "phone": kd(ALEX3)}}, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
case("own-hail-signed-by-a-key-without-the-namespace", r, RS, "The own key that signs takes the namespace hail alone.", head="g0",
     results={"g0": ST, "s1": ST, "s2": "h-key-namespace"}, fact="self-key-governs", own={"alex": "s1"})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, after=["s1"], by=[ALEX, ALEX3])
case("own-second-hail-without-supersedes", r, RS, "A second hail of the person names no hail before it.", head="g0", results={"g0": ST, "s1": ST, "s2": FORK},
     fact="self-names-own", own={"alex": "s1"})
r = base(); r.own("s1", "alex", S1, sup="g0", after=["g0"], by=[ALEX, ALEX2])
case("own-first-hail-with-supersedes", r, RS, "The person's first hail says it replaces another.", head="g0", results={"g0": ST, "s1": FORK}, fact="self-names-own",
     own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["g0"], by=[ALEX, ALEX3])
case("own-hail-supersedes-no-ancestor", r, RS, "It names the hail before it in supersedes and not among its ancestors.", head="g0",
     results={"g0": ST, "s1": ST, "s2": FORK}, fact="self-names-own", own={"alex": "s1"})
r = base(); r.own("s1", "zed", {"intervals": {}}, after=["g0"], by=[ALEX])
case("own-hail-of-a-person-not-listed", r, RS, "The sender is no person of the record.", head="g0", results={"g0": ST, "s1": "h-address-listed"},
     fact="self-person", own={})
r = org2(NOALEXL); r.own("s1", "alex", {"intervals": {}}, after=["g1"], by=[ALEX])
case("own-hail-of-a-retired-person", r, RS, "The person was retired by the head; a hail of their own lands after it.", head="g1",
     results={"g0": ST, "g1": ST, "s1": "h-address-listed"}, fact="self-person", own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.gov("g1", NOALEXL, sup="g0", after=["g0"], by=[ROOT])
case("own-hail-before-the-person-is-retired", r, RS, "The hail landed while the person was listed and stands; the person has no standing hail once retired.",
     head="g1", results={"g0": ST, "s1": ST, "g1": ST}, own={}, keys={k: v for k, v in ORGK.items() if k != "person.alex"})
r = base(); r.own("s1", "alex", S1, after=["g0"])
case("own-hail-unsigned", r, RS, "Root keys are named and the person's hail carries no block.", head="g0", results={"g0": ST, "s1": SIGN}, fact="self-signed", own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ROOT, ALEX2])
case("own-hail-signed-by-the-root-key-of-another", r, RS, "The root key signs a hail of a person who is not the root holder.", head="g0",
     results={"g0": ST, "s1": SIGN}, fact="self-signed", own={})
r = base(); r.own("s1", "morgan", {"keys": {"laptop": kd(MORGAN1)}}, after=["g0"], by=[ROOT, MORGAN1])
case("own-hail-of-the-root-holder", r, RS, "The root holder signs a hail of their own with the root key.", head="g0", results={"g0": ST, "s1": ST},
     own={"morgan": "s1"}, keys=dict(ORGK, **{"person.morgan": [(ROOT, ALL3), (SPARE, ALL3), (MORGAN1, [HAIL])]}))
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX])
case("own-key-without-proof", r, RS, "The new key does not prove itself.", head="g0", results={"g0": ST, "s1": POP}, fact="self-keys-proven", own={}, keys=ORGK)
r = base(); r.own("s1", "alex", {"keys": {"laptop": kd(BUILDER)}}, after=["g0"], by=[ALEX, BUILDER])
case("own-key-that-is-a-bots", r, RS, "The person gives themself the signing key of a bot.", head="g0", results={"g0": ST, "s1": "h-identity-duplicate"},
     fact="self-keys-new", own={})
r = org2(NEWBL); r.own("s1", "alex", {"keys": {"laptop": kd(BUILDER)}}, after=["g1"], by=[ALEX, BUILDER])
case("own-key-that-is-listed-as-retired", r, RS, "The person gives themself a key that the record lists as retired.", head="g1",
     results={"g0": ST, "g1": ST, "s1": "h-identity-retired-live"}, fact="self-keys-not-ended", own={})
r = base(); r.own("s1", "morgan", {"keys": {"laptop": kd(MORGAN1)}}, after=["g0"], by=[ROOT, MORGAN1])
r.own("s2", "alex", {"keys": {"laptop": kd(MORGAN1)}}, after=["g0"], by=[ALEX, MORGAN1])
case("own-key-that-is-another-persons-own", r, RS, "A person gives themself a key that another person gave themself before.", head="g0",
     results={"g0": ST, "s1": ST, "s2": "h-identity-duplicate"}, fact="self-keys-new", own={"morgan": "s1"})
GONE2 = {"keys": {"phone": kd(ALEX3)}}
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", GONE2, sup="s1", after=["s1"], by=[ALEX, ALEX3])
case("own-key-leaves-unlisted", r, RS, "The next hail no longer gives the laptop's key and does not list it as retired.", head="g0",
     results={"g0": ST, "s1": ST, "s2": LEFT}, fact="self-leaves-listed", own={"alex": "s1"})
GONE2L = dict(GONE2, **{"retired-keys": {"laptop": {"public": ALEX2.pub}}})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", GONE2L, sup="s1", after=["s1"], by=[ALEX, ALEX3])
case("own-key-leaves-listed", r, RS, "The key is listed in the person's table of retired keys.", head="g0", results={"g0": ST, "s1": ST, "s2": ST},
     own={"alex": "s2"}, keys=dict(ORGK, **{"person.alex": [(ALEX, ALL3), (ALEX3, [HAIL])]}))
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", GONE2L, sup="s1", after=["s1"], by=[ALEX, ALEX3])
r.own("s3", "alex", GONE2, sup="s2", after=["s2"], by=[ALEX])
case("own-retired-key-entry-dropped", r, RS, "The third hail no longer lists the retired key.", head="g0", results={"g0": ST, "s1": ST, "s2": ST, "s3": MONO},
     fact="self-tables-kept", own={"alex": "s2"})
r2 = base(); r2.own("s1", "alex", {"keys": {"laptop": kd(ALEX2)}}, after=["g0"], by=[ALEX, ALEX2]); r2.own("s2", "alex", {"keys": {"tablet": kd(BO)}}, after=["g0"], by=[ALEX, BO], commit=1)
case("two-own-hails-in-one-commit", r2, RS, "Two first hails of one person land in one commit: neither stands.", head="g0",
     results={"g0": ST, "s1": (FORK, "s2"), "s2": (FORK, "s1")}, fact="self-no-tie", own={}, keys=ORGK)
r = Rec(); r.gov("g0", P()); r.own("s1", "morgan", {"intervals": {"morgan.helper": {"wake-interval": 600}}}, after=["g0"])
case("own-hail-where-no-root-keys-are-named", r, RS, "No root keys are named; a person sets an interval for a bot of theirs, unsigned.", head="g0", results={"g0": ST, "s1": ST},
     own={"morgan": "s1"}, keys={})
r = Rec(); r.gov("g0", P()); r.own("s1", "morgan", {"keys": {"laptop": kd(MORGAN1)}}, after=["g0"], by=[MORGAN1])
case("own-keys-where-no-root-keys-are-named", r, RS, "No root keys are named and the person's hail gives a key: a key given so would count on the day root keys are named.",
     head="g0", results={"g0": ST, "s1": "h-gov-key"}, fact="self-keys-with-root-keys", own={})

# retirement counts from where it lands
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.gov("g1", NEWFL, sup="g0", after=["g0"], by=[ROOT])
case("own-hail-before-its-key-is-retired", r, "define.retirement", "The first key signed a hail of the person; a later governing hail retires that key. What it signed before stands.",
     head="g1", results={"g0": ST, "s1": ST, "g1": ST}, own={"alex": "s1"},
     keys=dict(ORGK, **{"person.alex": [(ALEXN, ALL3), (ALEX2, [HAIL, G])]}),
     carries=["identities/004-retire-before-after", "trusted-files/017-old-record-new-act"])
r = org2(NEWFL); r.own("s1", "alex", S1, after=["g1"], by=[ALEX, ALEX2])
case("own-hail-after-its-key-is-retired", r, RS, "The retired first key signs a hail that lands after its retirement.", head="g1",
     results={"g0": ST, "g1": ST, "s1": SIGN}, fact="self-signed", own={})
r = base(); r.gov("g1", NEWFL, sup="g0", after=["g0"], by=[ROOT]); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2], commit=1)
case("own-hail-in-the-commit-that-retires-its-key", r, "define.landing",
     "One commit holds the governing hail that retires a key and a hail signed with it. The governing hail's path comes first in the order of bytes, so it lands first.",
     head="g1", results={"g0": ST, "g1": ST, "s1": SIGN}, own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.gov("g1", NEWFL, sup="g0", after=["g0"], by=[ROOT], commit=1)
case("own-hail-first-in-the-commit-that-retires-its-key", r, "define.landing", "The same two hails; here the person's hail has the path that comes first, and stands.",
     head="g1", results={"g0": ST, "s1": ST, "g1": ST}, own={"alex": "s1"})
r2 = base(); r2.gov("g1", NEWFL, sup="g0", after=["g0"], by=[ROOT]); r2.own("s1", "alex", S1, after=["g1"], by=[ALEX, ALEX2], commit=1)
case("own-hail-names-the-hail-that-retires-its-key", r2, "define.landing", "The person's hail names the governing hail of its commit in after, and so lands after it.",
     head="g1", results={"g0": ST, "g1": ST, "s1": SIGN}, own={})

# revocation reaches back
def revoked(cut_of, third=False):
    r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
    if third:
        r.own("s3", "alex", dict(S2, intervals={}), sup="s2", after=["s2"], by=[ALEX])
    last = "s3" if third else "s2"
    doc = put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": [r.ref(x) for x in cut_of]})
    r.gov("g1", doc, sup="g0", after=["g0", last], by=[ROOT])
    return r


case("own-hail-signed-by-a-key-revoked-later", revoked([]), "define.falls",
     "A person's own key signs a hail of theirs; a later governing hail revokes that key with an empty cut. The hail falls, and what it gave is gone.",
     head="g1", results={"g0": ST, "s1": ST, "s2": ("h-key-revoked", "g1"), "g1": ST}, own={"alex": "s1"}, keys=ORGK)
case("own-hail-kept-by-the-cut", revoked(["s2"]), "define.revocation", "The cut names that hail: it stands. The revoked key is no key of the person any more; the key the hail gave is.",
     head="g1", results={"g0": ST, "s1": ST, "s2": ST, "g1": ST}, own={"alex": "s2"}, keys=dict(ORGK, **{"person.alex": [(ALEX, ALL3), (ALEX3, [HAIL])]}))
case("own-hail-an-ancestor-of-the-cut", revoked(["s3"], third=True), "define.revocation", "The cut names a later hail, whose ancestor the signed hail is: kept.",
     head="g1", results={"g0": ST, "s1": ST, "s2": ST, "s3": ST, "g1": ST}, own={"alex": "s3"})
case("own-chain-after-a-revoked-hail", revoked([], third=True), "define.falls",
     "The hail signed by the revoked key falls; the hail after it named it and falls with it.",
     head="g1", results={"g0": ST, "s1": ST, "s2": ("h-key-revoked", "g1"), "s3": (FORK, "s2"), "g1": ST}, own={"alex": "s1"})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
r.gov("g1", put(O(), ("retired-keys", "alex-laptop"), old(ALEX2, "person.alex")), sup="g0", after=["g0"], by=[ROOT])
case("governing-hail-retires-an-own-key", r, "define.active-keys", "The root holder lists a person's own key as retired: it is no key of the person from there.",
     head="g1", results={"g0": ST, "s1": ST, "g1": ST}, own={"alex": "s1"}, keys=ORGK)
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
r.gov("g1", put(put(O(), ("bots", "rust.builder", "keys"), {"signing": ALEX2.pub}), ("retired-keys", "builder-1"), old(BUILDER, "rust.builder")),
      sup="g0", after=["g0"], by=[ROOT])
case("governing-hail-gives-an-own-key-to-a-bot", r, "define.active-keys", "The governing state gives a bot the key a person had given themself: it is the bot's, and the person's no more.",
     head="g1", results={"g0": ST, "s1": ST, "g1": ST}, own={"alex": "s1"}, keys=dict(ORGK, **{"rust.builder": [(ALEX2, [HAIL])]}))

# ---------------------------------------------------------------------------------------------
# Sharper cases
# ---------------------------------------------------------------------------------------------
r = Rec(); r.gov("g0", put(O(), ("record", "rules-version"), 2), by=BOTH)
case("first-hail-of-a-later-version", r, "define.first-not-judged", "The record begins under a rules-version the reader holds no file for.",
     halt="h-rules-version-unknown")
ONE = O(**{"root-keys": [ROOT.pub]})
r = Rec(); r.gov("g0", ONE, by=[ROOT])
case("first-hail-with-one-root-key", r, RG, "A record with one root key and no spare.", head="g0", results={"g0": ST},
     keys=dict(ORGK, **{"person.morgan": [(ROOT, ALL3)]}))
r = Rec(); r.gov("g0", ONE, by=[ROOT]); r.gov("g1", O(), sup="g0", after=["g0"], by=[ROOT, SPARE])
case("spare-added", r, "define.proof-of-possession", "The root holder adds a spare: the root key signs and the spare proves itself.", head="g1", results={"g0": ST, "g1": ST}, keys=ORGK)
r = Rec(); r.gov("g0", ONE, by=[ROOT]); r.gov("g1", O(), sup="g0", after=["g0"], by=[ROOT])
case("spare-added-without-proof", r, RV, "The spare is added and does not prove itself.", head="g0", results={"g0": ST, "g1": POP}, fact="root-keys-proven")
case("root-keys-in-another-order", org2(O(**{"root-keys": [SPARE.pub, ROOT.pub]})), RV, "The next hail writes the two root keys in the other order: no key has left.",
     head="g1", results={"g0": ST, "g1": ST})
case("root-key-changed-signed-by-the-spare", org2(ROT, by=[SPARE, ROOT2]), RV, "The spare signs the hail that replaces the root key.", head="g1",
     results={"g0": ST, "g1": ST})
r = base(); r.own("s1", "morgan", {"keys": {"laptop": kd(MORGAN1, ALL3)}}, after=["g0"], by=[ROOT, MORGAN1])
r.gov("g1", N1, sup="g0", after=["g0"], by=[MORGAN1])
case("root-holder-signs-with-an-own-key", r, RV, "The root holder has given themself a key for every namespace and signs a governing hail with it: only a root key governs.",
     head="g0", results={"g0": ST, "s1": ST, "g1": SIGN}, fact="root-signed", own={"morgan": "s1"})
r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT])
r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], by=[SPARE], commit=1); r.gov("g3", named(O(), "Three"), sup="g0", after=["g0"], by=[ROOT], commit=1)
case("three-governing-hails-in-one-commit", r, RV, "Three hails in one commit name the head: none stands.", head="g0",
     results={"g0": ST, "g1": (FORK, "g2"), "g2": (FORK, "g1"), "g3": (FORK, "g1")}, fact="no-tie")
r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT])
r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], by=[SPARE], commit=1); r.gov("g3", named(O(), "Three"), sup="g1", after=["g1"], by=[ROOT], commit=1)
case("hail-names-one-of-two-in-a-tie", r, RV, "Two hails in a tie, and a third in the same commit that names one of them: that one does not stand, so the third names no head.",
     head="g0", results={"g0": ST, "g1": (FORK, "g2"), "g2": (FORK, "g1"), "g3": FORK}, fact="names-head")
r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", N1, sup="g0", after=["g0"], by=[ROOT], commit=0)
case("second-governing-hail-in-the-first-commit", r, RV, "The first commit holds the first hail and a second that names it, also in after.", head="g1",
     results={"g0": ST, "g1": ST})
r = Rec(); r.gov("g0", P()); r.gov("g1", PON(), sup="g0", after=["g0"], by=BOTH); r.pin = (hashlib.sha256(r.hails["g0"]["data"]).hexdigest(), [ROOT, SPARE])
case("pin-holds-where-root-keys-were-named-later", r, "define.pin", "The record began without root keys; the pin holds the root keys of the hail that first named them.",
     head="g1", results={"g0": ST, "g1": ST})
r = base(); r.own("s1", "alex", {"keys": {"laptop": kd(ALEX)}}, after=["g0"], by=[ALEX])
case("own-key-that-is-the-persons-first-key", r, RS, "A person gives themself, as a key of their own, the first key they already have.", head="g0",
     results={"g0": ST, "s1": "h-identity-duplicate"}, fact="self-keys-new", own={})
r = org2(put(O(), ("revoked-keys", "found"), {"public": STRANGER.pub, "holder": "person.alex", "cut": []}))
r.own("s1", "alex", {"keys": {"laptop": kd(STRANGER)}}, after=["g1"], by=[ALEX, STRANGER])
case("own-key-that-is-listed-as-revoked-and-was-never-given", r, RS, "The record lists a key as revoked that no hail ever gave; a person gives it to themself.",
     head="g1", results={"g0": ST, "g1": ST, "s1": "h-identity-retired-live"}, fact="self-keys-not-ended", own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[(ALEX, HAIL), ALEX2])
case("own-hail-signed-in-the-namespace-hail", r, RS, "The first key signs the person's hail in the namespace hail.", head="g0", results={"g0": ST, "s1": SIGN},
     fact="self-signed", own={})
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX, ALEX3])
r.gov("g1", put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []}), sup="g0", after=["g0", "s2"], by=[ROOT])
case("own-hail-signed-twice-and-one-key-revoked", r, "define.revocation",
     "Two keys of the person sign the hail; one is revoked later with an empty cut. The other signature counts, and the hail stands.", head="g1",
     results={"g0": ST, "s1": ST, "s2": ST, "g1": ST}, own={"alex": "s2"}, keys=dict(ORGK, **{"person.alex": [(ALEX, ALL3), (ALEX3, [HAIL])]}))
r = Rec(); r.gov("g0", O(), by=BOTH); r.note("n1", after=["g0"], commit=0)
case("first-commit-holds-more-than-the-first-hail", r, "define.landing", "The first commit holds the first hail and a hail that names it in after: the governing hail is the first in the order of landing.",
     head="g0", results={"g0": ST})

r = Rec(); r.gov("g0", O(), by=BOTH); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT], at=50)
r.gov("g2", named(O(), "Two"), sup="g1", after=["g1"], by=[ROOT], commit=1, at=20)
case("child-with-the-earlier-path", r, "define.landing",
     "Two hails in one commit; the one whose path comes first in the order of bytes names the other in after, and so lands after it: both stand.", head="g2",
     results={"g0": ST, "g1": ST, "g2": ST})


class Small:
    """The key that is the neutral point of the curve, of order one. Under a check that is not strict, the point
    five times the base point with the number five verifies for every message under this key. That point R is
    of no small order: only the rule on the key refuses the block."""
    pub = sig.key_text("ssh-ed25519", (1).to_bytes(32, "little"))

    def block(self, frame, namespace=G, **kw):
        import base64
        raw = sig.enc(sig.mul(5, sig.G)) + (5).to_bytes(32, "little")
        key, sg = sig.s(b"ssh-ed25519") + sig.s((1).to_bytes(32, "little")), sig.s(b"ssh-ed25519") + sig.s(raw)
        blob = b"SSHSIG" + (1).to_bytes(4, "big") + sig.s(key) + sig.s(namespace.encode()) + sig.s(b"") + sig.s(b"sha512") + sig.s(sg)
        b64 = base64.b64encode(blob).decode()
        return ["-----BEGIN SSH SIGNATURE-----"] + [b64[i:i + 70] for i in range(0, len(b64), 70)] + ["-----END SSH SIGNATURE-----"]


SMALL = Small()
r = base(); r.hail("s1", "SELF-GOVERNANCE", "person.alex", mb.emit({"self": {"alex": {"keys": {"laptop": kd(SMALL)}}}}), after=["g0"], by=[ALEX],
                   extra=SMALL.block(b""))
case("own-key-of-small-order", r, RS,
     "A person gives themself a key of small order and adds a signature that a loose check takes for any message under such a key: it is no proof.",
     head="g0", results={"g0": ST, "s1": POP}, fact="self-keys-proven", own={})

case("root-hail-block-signed-for-another-namespace", org2(N1, by=[(ROOT, G, {"signed_for": b"hail"})]), RV,
     "The root key signed these bytes for the namespace hail; the block names the namespace of governing. The namespace is part of what is signed: the block does not verify.",
     head="g0", results={"g0": ST, "g1": SIGN}, fact="root-signed")

# ---------------------------------------------------------------------------------------------
# After the first review of this area
# ---------------------------------------------------------------------------------------------
V2D = put(O(), ("record", "rules-version"), 2)
r = base(); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT]); r.gov("g2", V2D, sup="g0", after=["g0"], by=[ROOT], commit=1)
r.gov("g3", named(O(), "Three"), sup="g0", after=["g0"], by=[SPARE], commit=1)
case("later-version-between-two-in-one-commit", r, "define.later-version",
     "One commit holds a hail that names the head, a hail of a later rules-version, and a second hail that names the head. The first lands before the reading stops and stands; the third is not judged and so ties with nobody.",
     head="g1", results={"g0": ST, "g1": ST, "g2": ("not-judged", "h-rules-version-unknown"), "g3": ("not-judged", "h-rules-version-unknown")})
r = base(); r.gov("g3", named(O(), "Three"), sup="g0", after=["g0"], by=[ROOT], at=50); r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], commit=1, at=2)
r.gov("g2", named(O(), "Two"), sup="g3", after=["g0"], by=[ROOT], commit=1, at=3)
case("hail-names-a-hail-that-lands-after-it", r, RV,
     "In one commit: an unsigned hail that names the head, a hail that names the third, and the third, which names the head. Where the second lands the third is not yet the head.",
     head="g3", results={"g0": ST, "g1": SIGN, "g2": FORK, "g3": ST}, fact="names-head")
r = base(); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}}, after=["g0"])
r.gov("g1", put(O(), ("retired-keys", "x"), old(ALEX3, "person.alex")), sup="g0", after=["g0"], by=[ROOT], commit=1)
r.own("s2", "alex", {"keys": {"a": kd(ALEX3)}}, after=["g0"], by=[ALEX, ALEX3], commit=1)
case("own-key-retired-by-a-hail-of-the-same-commit", r, RS,
     "In one commit: an unsigned hail of a person, a governing hail that lists a key as retired, and a hail of the person that takes that key. The governing hail lands first.",
     head="g1", results={"g0": ST, "s1": SIGN, "g1": ST, "s2": "h-identity-retired-live"}, fact="self-keys-not-ended", own={})
OB = put(O(), ("people", "bo"), {"role": "member", "first-key": dict(mb.FIRST, id="bo-1", public=BO.pub), "teams": ["rust"], "seen-by": ["alex"]})
r = Rec(); r.gov("g0", OB, by=BOTH); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}}, after=["g0"])
r.own("sb", "bo", {"keys": {"a": kd(ALEX3)}}, after=["g0"], by=[BO, ALEX3], commit=1); r.own("s2", "alex", {"keys": {"a": kd(ALEX3)}}, after=["g0"], by=[ALEX, ALEX3], commit=1)
case("own-key-taken-by-another-person-first-in-the-commit", r, RS,
     "In one commit two people take the same new key, each with its proof; an unsigned hail of the second person stands before them. The hail that lands first has the key.",
     head="g0", results={"g0": ST, "s1": SIGN, "sb": ST, "s2": "h-identity-duplicate"}, fact="self-keys-new", own={"bo": "sb"})
r = base(); r.note("future", after=["g0"]); later = r.commits.pop()
r.gov("g1", put(NEWB, ("revoked-keys", "b"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": [r.ref("future")]}), sup="g0", after=["g0", "future"], by=[ROOT])
r.commits.append(later)
case("cut-names-a-hail-that-lands-later", r, RV,
     "The hail that revokes names, in after and in its cut, a hail by the hash of its file; that hail lands in the next commit. A hail that lands later is no parent.",
     head="g0", results={"g0": ST, "g1": "h-cut-not-ancestor"}, fact="cut-in-ancestors")
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.note("bridge", after=["s1"]); later = r.commits.pop()
r.own("s2", "alex", dict(S1, intervals={}), sup="s1", after=["bridge"], by=[ALEX]); r.commits.append(later)
case("own-hail-descends-through-a-hail-that-lands-later", r, RS,
     "A person's second hail names the first in supersedes, and in after only a hail that lands in a later commit and itself names the first.",
     head="g0", results={"g0": ST, "s1": ST, "s2": FORK}, fact="self-names-own", own={"alex": "s1"})
case("root-hail-security-key-of-another-application", org2(N1, by=[(SPARE, G, {"app": b"ssh:another"})]), RV,
     "The spare is a security key written with one application; the block holds the same 32 bytes with another application, and its signature fits that other one.",
     head="g0", results={"g0": ST, "g1": SIGN}, fact="root-signed")
r = base(); r.pin = (hashlib.sha256(r.hails["g0"]["data"]).hexdigest(), [ROOT, Key("spare", SK, b"ssh:another")])
case("pin-root-key-of-another-application", r, "define.pin", "The pin holds the spare with another application than the record writes: not the same key as written.",
     halt="h-record-pin")
GOOD, EVIL = Key("builder 2", SK, b"ssh:good"), Key("builder 2", SK, b"ssh:evil")


def bot_key(k):
    return put(put(O(), ("bots", "rust.builder", "keys"), {"signing": k.pub}), ("retired-keys", "b"), old(BUILDER, "rust.builder"))


r = base(); r.gov("g1", bot_key(EVIL), sup="g0", after=["g0"]); r.gov("g2", bot_key(GOOD), sup="g0", after=["g0"], by=[ROOT])
case("key-written-by-a-void-hail-with-another-application", r, "define.key-of-a-block",
     "An unsigned hail, void, gives a bot a security key with one application; the hail that stands gives the same 32 bytes with another. The key in force is the one the standing hail writes.",
     head="g2", results={"g0": ST, "g1": SIGN, "g2": ST}, keys=dict(ORGK, **{"rust.builder": [(GOOD, [HAIL])]}))
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX2, ALEX3])
D1 = put(O(), ("revoked-keys", "lap-1"), {"public": ALEX2.pub, "holder": "person.alex", "cut": [r.ref("s2")]})
r.gov("g1", D1, sup="g0", after=["g0", "s2"], by=[ROOT])
r.gov("g2", put(D1, ("revoked-keys", "lap-2"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []}), sup="g1", after=["g1"], by=[ROOT])
case("key-revoked-a-second-time", r, RV,
     "A key is revoked with a cut that keeps a hail. The next governing hail keeps that entry and adds a second entry for the same key with an empty cut.",
     head="g1", results={"g0": ST, "s1": ST, "s2": ST, "g1": ST, "g2": "h-key-revoked-again"}, fact="revoked-once", own={"alex": "s2"})
r = base(); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}}, after=["g0"], by=[ALEX, ALEX2])
r.own("s2", "alex", {"retired-keys": {"a": {"public": ALEX2.pub}}}, sup="s1", after=["s1"], by=[ALEX])
r.gov("g1", put(put(O(), ("bots", "rust.builder", "keys"), {"signing": ALEX2.pub}), ("retired-keys", "b"), old(BUILDER, "rust.builder")), sup="g0", after=["g0"], by=[ROOT])
case("governing-hail-gives-a-key-a-person-retired", r, "define.retirement",
     "A person retired a key of their own in their own table. The root holder then gives that key to a bot: a person's own table ends the key as that person's own, and no more.",
     head="g1", results={"g0": ST, "s1": ST, "s2": ST, "g1": ST}, own={"alex": "s2"}, keys=dict(ORGK, **{"rust.builder": [(ALEX2, [HAIL])]}))
r = Rec(); r.gov("g0", P()); r.hails["g0"]["data"] = b"hail/3\n" + r.hails["g0"]["data"].split(b"\n", 1)[1]
case("first-hail-of-another-edition", r, "define.first-not-judged",
     "The first file of the record is of an edition this reader does not read: the reader cannot judge the record, and says so with that cause.",
     halt="h-unknown-form")
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2]); r.own("s2", "alex", S2, sup="s1", after=["s1"], by=[ALEX, ALEX3], commit=1)
case("two-own-hails-in-one-commit-one-after-the-other", r, "define.self-no-tie",
     "One commit holds a person's first hail and a second that names it, also in after: they are held against different standing hails, and both stand.",
     head="g0", results={"g0": ST, "s1": ST, "s2": ST}, own={"alex": "s2"})
case("root-hail-block-point-r-of-small-order", org2(N1, by=[(ROOT, G, {"spoil": "small-order-r"})]), RV,
     "The signature's point R is the neutral point, and its number S is the one that then fits the equation for this key. A point of small order is refused.",
     head="g0", results={"g0": ST, "g1": SIGN}, fact="root-signed")
PLAIN = {"intervals": {}}
r = base(); r.own("s1", "alex", PLAIN, after=["g0"], by=[ALEX]); r.gov("g1", NEWFL, sup="g0", after=["g0"], by=[ROOT]); r.own("s2", "alex", PLAIN, after=["g1"], by=[ALEXN])
r.gov("g2", put(NEWFL, ("revoked-keys", "alex-1"), {"public": ALEX.pub, "holder": "person.alex", "cut": []}), sup="g1", after=["g1"], by=[ROOT])
case("void-own-hail-stays-void-when-another-falls", r, "define.falls",
     "A person's second hail names no hail before it and is void. Later the key that signed the first is revoked and the first falls. The second was void where it landed and stays void.",
     head="g2", results={"g0": ST, "s1": ("h-key-revoked", "g2"), "g1": ST, "s2": FORK, "g2": ST}, own={})
OBR = put(put(OB, ("people", "alex", "first-key"), dict(mb.FIRST, id="alex-2", public=ALEXN.pub)), ("revoked-keys", "alex-1"),
          {"public": ALEX.pub, "holder": "person.alex", "cut": []})
r = Rec(); r.gov("g0", OB, by=BOTH); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}}, after=["g0"], by=[ALEX, ALEX2])
r.own("sb", "bo", {"keys": {"a": kd(ALEX2)}}, after=["g0"], by=[BO, ALEX2]); r.gov("g1", OBR, sup="g0", after=["g0"], by=[ROOT])
case("void-duplicate-stays-void-when-the-first-falls", r, "define.falls",
     "Two people take the same key; the second hail is void. Later the hail of the first falls to a revoked key. The second stays void.",
     head="g1", results={"g0": ST, "s1": ("h-key-revoked", "g1"), "sb": "h-identity-duplicate", "g1": ST}, own={})
r = Rec(); r.gov("g0", PON(), by=BOTH); r.own("s1", "morgan", {"intervals": {"morgan.helper": {"wake-interval": 600}}}, after=["g0"], by=[ROOT])
case("own-interval-for-a-bot-of-ones-own", r, RS, "A person sets an interval for a bot that is answered by them.", head="g0", results={"g0": ST, "s1": ST},
     own={"morgan": "s1"})
r = base(); r.own("s1", "alex", {"intervals": {"rust.builder": {"wake-interval": 600}}}, after=["g0"], by=[ALEX])
case("own-interval-for-a-bot-of-a-team", r, RS, "A person sets an interval for a bot that is answered by a team.", head="g0",
     results={"g0": ST, "s1": "h-interval-scope"}, fact="self-intervals-own", own={})
r = base(); r.own("s1", "alex", {"intervals": {"alex.helper": {"wake-interval": 600}}}, after=["g0"], by=[ALEX])
case("own-interval-for-a-bot-the-record-does-not-list", r, RS, "A person sets an interval for a bot that the record does not have.", head="g0",
     results={"g0": ST, "s1": "h-interval-scope"}, fact="self-intervals-own", own={})
r = base(); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}, "retired-keys": {"b": {"public": ALEX3.pub}}}, after=["g0"], by=[ALEX, ALEX2])
case("own-first-hail-lists-a-retired-key", r, RS, "A person's first hail lists a key as retired: no hail of theirs gave it.", head="g0",
     results={"g0": ST, "s1": "h-key-not-own"}, fact="self-retires-own", own={})
r = base(); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}}, after=["g0"], by=[ALEX, ALEX2])
r.own("s2", "alex", {"keys": {"a": kd(ALEX2)}, "retired-keys": {"b": {"public": BO.pub}}}, sup="s1", after=["s1"], by=[ALEX])
case("own-hail-retires-a-key-that-was-never-its-senders", r, RS, "A person lists as retired a key that was never a key of their own.", head="g0",
     results={"g0": ST, "s1": ST, "s2": "h-key-not-own"}, fact="self-retires-own", own={"alex": "s1"})
r = org2(N1); r.gov("g2", named(O(), "Three"), sup="g0", after=["g1"])
case("two-faults-and-the-first-gives-the-code", r, RV, "A hail that names an older hail and is unsigned: the first fact that does not hold gives the code.",
     head="g1", results={"g0": ST, "g1": ST, "g2": FORK}, fact="names-head")
r = org2(NEWBL); r.gov("g2", named(NEWBL, "Two"), sup="g1", after=["g1"], by=[ROOT]); r.gov("g3", named(NEWB, "Three"), sup="g1", after=["g1"], by=[SPARE], commit=2)
case("tie-with-a-signed-hail-that-breaks-a-later-fact", r, RV,
     "Two hails in one commit name the head and are rightly signed; one of them drops an entry of a table. Both are rightly sent and signed, so they tie, and the tie comes first.",
     head="g1", results={"g0": ST, "g1": ST, "g2": (FORK, "g3"), "g3": (FORK, "g2")}, fact="no-tie")
r = base(); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
r.gov("g1", put(O(), ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": [r.ref("s1")]}), sup="g0", after=["g0", "s1"], by=[ROOT])
r.own("s2", "alex", dict(S1, intervals={}), sup="s1", after=["s1", "g1"], by=[ALEX2])
case("own-hail-signed-by-a-revoked-key-after-the-revocation", r, RS,
     "A key is revoked; the cut keeps the hail that gave it. A hail that lands after the revocation is signed with that key: from where the revocation lands the key is inactive.",
     head="g1", results={"g0": ST, "s1": ST, "g1": ST, "s2": SIGN}, fact="self-signed", own={"alex": "s1"})

r = revoked([]); r.own("s4", "alex", dict(S1, intervals={}), sup="s1", after=["s1", "g1"], by=[ALEX])
case("own-hail-after-a-fall-names-the-hail-before", r, "define.governing-state",
     "A person's second hail has fallen to a revoked key. Their next hail lands after the revocation and names the first, which is again their standing hail.",
     head="g1", results={"g0": ST, "s1": ST, "s2": ("h-key-revoked", "g1"), "g1": ST, "s4": ST}, own={"alex": "s4"})

# ---------------------------------------------------------------------------------------------
# After the second review of this area
# ---------------------------------------------------------------------------------------------
KR = "h-key-revoked"
S0 = {"keys": {"a": kd(ALEX2, (HAIL, G))}}
SR = {"keys": {"a": kd(ALEX2, (HAIL, G)), "b": kd(ALEX3)}}
REV2 = put(O(), ("revoked-keys", "lap"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []})


def fallen_head():
    """A person's second hail is signed with a key of their own; the commit to come revokes that key."""
    r = base(); r.own("s0", "alex", S0, after=["g0"], by=[ALEX, ALEX2]); r.own("srev", "alex", SR, sup="s0", after=["s0"], by=[ALEX2, ALEX3])
    return r


r = fallen_head(); r.own("s1", "alex", dict(S0, intervals={}), sup="s0", after=["s0"], by=[ALEX])
r.gov("g1", REV2, sup="g0", after=["g0"], by=[ROOT], commit=3); r.own("s2", "alex", dict(S0, intervals={}), sup="s0", after=["s0"], by=[ALEX], commit=3)
case("own-tie-is-held-where-each-hail-lands", r, "define.self-no-tie",
     "One commit: a hail of a person that names their first hail; a governing hail that revokes the key behind their second, which falls; and another hail that names the first. Where the first of the three lands the second hail still stands, so it names the wrong hail and is void. It ties with nobody, and the last stands.",
     head="g1", results={"g0": ST, "s0": ST, "srev": (KR, "g1"), "s1": FORK, "g1": ST, "s2": ST}, own={"alex": "s2"}, keys=ORGK)
r = fallen_head(); r.own("s1", "alex", dict(SR, intervals={}), sup="srev", after=["srev"], by=[ALEX])
r.gov("g1", REV2, sup="g0", after=["g0"], by=[ROOT], commit=3); r.own("s2", "alex", dict(SR, intervals={}), sup="srev", after=["srev"], by=[ALEX], commit=3)
case("own-hail-falls-with-the-hail-it-named-in-its-commit", r, "define.falls",
     "One commit: a hail that names the person's second hail and stands where it lands; a governing hail that makes the second fall, and with it the hail that named it; and another hail that names the second, which is then no standing hail.",
     head="g1", results={"g0": ST, "s0": ST, "srev": (KR, "g1"), "s1": (FORK, "srev"), "g1": ST, "s2": FORK}, own={"alex": "s0"}, keys=ORGK)
r = base(); r.own("s1", "alex", {"keys": {"laptop": kd(ALEX2)}}, after=["g0"], by=[ALEX, ALEX2]); r.gov("g1", N1, sup="g0", after=["g0"], by=[ROOT], commit=1)
r.own("s2", "alex", {"keys": {"tablet": kd(BO)}}, after=["g0"], by=[ALEX, BO], commit=1)
case("own-tie-with-a-governing-hail-between", r, RS,
     "Two first hails of one person in one commit, and between them a governing hail that changes nothing for them: each is rightly signed where it lands, against no standing hail. They tie.",
     head="g1", results={"g0": ST, "s1": (FORK, "s2"), "g1": ST, "s2": (FORK, "s1")}, fact="self-no-tie", own={})
r = base(); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}, "retired-keys": {}}, after=["g0"], by=[ALEX, ALEX2])
case("own-first-hail-with-an-empty-table-of-retired-keys", r, RS, "A first hail with a table of retired keys that holds no entry: it lists no key as retired.",
     head="g0", results={"g0": ST, "s1": ST}, own={"alex": "s1"})
TYPO = Key("spare", SK, b"ssh:typo")
RETYPED = O(**{"root-keys": [ROOT.pub, TYPO.pub]})
case("spare-written-with-another-application-without-proof", org2(RETYPED), RV,
     "The next governing hail writes the spare, a security key, with another application, and only the root key signs. A key as written anew is proven anew.",
     head="g0", results={"g0": ST, "g1": POP}, fact="root-keys-proven")
case("spare-written-with-another-application-and-proven", org2(RETYPED, by=[ROOT, TYPO]), RV,
     "The same, and the spare signs with the application it is now written with.", head="g1", results={"g0": ST, "g1": ST},
     keys=dict(ORGK, **{"person.morgan": [(ROOT, ALL3), (TYPO, ALL3)]}))
SKO, SKT = Key("alex security key", SK, b"ssh:hail"), Key("alex security key", SK, b"ssh:typo")
r = base(); r.own("s1", "alex", {"keys": {"a": kd(SKO)}}, after=["g0"], by=[ALEX, SKO]); r.own("s2", "alex", {"keys": {"a": kd(SKT)}}, sup="s1", after=["s1"], by=[ALEX])
case("own-key-written-with-another-application-without-proof", r, RS,
     "A person writes a security key of their own with another application and does not prove it so.", head="g0",
     results={"g0": ST, "s1": ST, "s2": POP}, fact="self-keys-proven", own={"alex": "s1"})
r = base(); r.gov("v3", O(), sup="g0", after=["g0"], by=[ROOT])
r.hails["v3"]["data"] = b"hail/3\n" + r.hails["v3"]["data"].split(b"\n", 1)[1].replace(b"end hail/2-draft", b"end hail/3")
r.hails["v3"]["nameless"] = True
r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT])
case("file-of-another-edition-among-the-governing-hails", r, "define.later-version",
     "Among the governing hails lies a file of an edition this reader does not read. It may govern; the reader cannot know. It and every hail after it are not judged.",
     head="g0", results={"g0": ST, "v3": ("not-judged", "h-unknown-form"), "g2": ("not-judged", "h-unknown-form")})
r = base(); r.note("x3", after=["g0"])
r.hails["x3"]["data"] = b"hail/3\n" + r.hails["x3"]["data"].split(b"\n", 1)[1].replace(b"end hail/2-draft", b"end hail/3")
r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT])
case("file-of-another-edition-among-other-hails", r, "define.later-version",
     "A file of another edition lies among the ordinary hails, not among the governing ones: it is not judged and counts for nothing, and the reading goes on.",
     head="g2", results={"g0": ST, "g2": ST})
r = base(); r.own("s1", "alex", {"keys": {"a": kd(ALEX2)}}, after=["g0"], by=[ALEX, ALEX2])
r.own("s2", "alex", {"retired-keys": {"k0": {"public": ALEX2.pub}}}, sup="s1", after=["s1"], by=[ALEX])
r.own("s3", "alex", {"retired-keys": {"k0-renamed": {"public": ALEX2.pub}}}, sup="s2", after=["s2"], by=[ALEX])
case("own-retired-key-entry-renamed", r, RS, "The person's next hail lists the same retired key under another name: an entry is kept under its name.",
     head="g0", results={"g0": ST, "s1": ST, "s2": ST, "s3": MONO}, fact="self-tables-kept", own={"alex": "s2"})

# ---------------------------------------------------------------------------------------------
# After the third review of this area
# ---------------------------------------------------------------------------------------------
r = base(); r.gov("g2", named(O(), "Two"), sup="g0", after=["g0"], by=[ROOT], at=20)
r.gov("g1", named(O(), "One"), sup="g2", after=["g0"], by=[ROOT], commit=1, at=10); r.gov("g3", named(O(), "Three"), sup="g2", after=["g2"], by=[ROOT], commit=1, at=30)
case("governing-tie-is-held-where-each-hail-lands", r, "define.no-tie",
     "One commit holds three signed hails. The first names the second, which is not yet the head where the first lands: void. The second names the head and stands. The third names the second. The first and the third name the same hail, but the first was void where it landed and ties with nobody.",
     head="g3", results={"g0": ST, "g1": FORK, "g2": ST, "g3": ST})
r = base(); r.hail("im", "INFORMATION", "org.coordinator sess-1", ["The lane is open."], after=["g0"], folder="governance", to="rust.planner",
                   keys=[("must-future", "yes")])
r.hails["im"]["stops"] = True
r.gov("g1", named(O(), "One"), sup="g0", after=["g0"], by=[ROOT])
case("hail-that-is-not-judged-among-the-governing-hails", r, "define.later-version",
     "Among the governing hails lies an INFORMATION with a key that begins with must- and that this reader does not know: not judged. Its id can be read, so it is named by its id; it stops the reading all the same.",
     head="g0", results={"g0": ST, "im": ("not-judged", "h-must-unknown"), "g1": ("not-judged", "h-must-unknown")})
