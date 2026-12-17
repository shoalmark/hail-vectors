# The cases of the third area, first part: matters. Read by make_record_cases.py after gradual_cases.py.
# Each expected result is written by hand, and so is every matter a case expects. A case here names every hail of its record.
# ruff: noqa

RM = "rule.matter"
MFORM, MUNK, MSCOPE, MTEAM, MACT, ENDED, MDUP, MCYC = ("h-matter-form", "h-matter-unknown", "h-collaborator-scope", "h-matter-team", "h-matter-act",
                                                       "h-grant-ended", "h-matter-duplicate", "h-matter-cycle")
BOB, CAROL = "person.bob", "person.carol"
NOMATTER = "20261208T0900Z-person.zoe-a2b3c4 " + "5" * 64            # a reference that names no matter of any record here
AU, DLD = "audit.auditor sess-1", "docs.lead sess-1"


def MO(**grants):
    """An organisation's record that names no root keys, so that every hail of it stands unsigned and nothing but the matters decides: the
    teams org, rust, docs and audit, an owner, a member of rust. grants: an address or a person's name, and the grants it holds beside its own."""
    d = mb.without_keys(mb.ORG)
    d["teams"]["docs"] = {"lead": "docs.lead"}
    d["bots"]["docs.lead"] = {"answered-by": "docs", "role": "lead", "kind": "planner"}
    d["teams"]["audit"] = {"audit": True, "principal": "audit.auditor"}
    d["bots"]["audit.auditor"] = {"answered-by": "audit", "role": "principal", "kind": "planner"}
    for who, more in grants.items():
        entry = d["bots"][who.replace("_", ".")] if "_" in who else d["people"][who]
        entry["grants"] = entry.get("grants", []) + list(more)
    return d


def GR(act, **keys):
    return dict({"act": act}, **keys)


def orgm(doc=None):
    r = Rec(); r.gov("g0", doc if doc is not None else MO())
    return r


def opens(r, name, frm, title="The lane", mname=None, team=None, parent=None, serves=(), tags=(), status=None, **kw):
    """A hail that opens a matter: an INFORMATION with matter-name and matter-title."""
    keys = [("matter-name", mname or name), ("matter-title", title)] + ([("matter-team", team)] if team else [])
    keys += ([("matter-parent", r.ref(parent))] if parent else []) + [("matter-serves", r.ref(x)) for x in serves]
    keys += ([("matter-status", status)] if status else []) + [("matter-tag", t) for t in tags]
    kw.setdefault("after", ["g0"] + ([parent] if parent else []) + list(serves))
    return say(r, name, frm, keys=keys, **kw)


def of(r, name, frm, matter, status=None, title=None, mname=None, parent=None, serves=(), tags=(), team=None, **kw):
    """A hail of a matter, and what it does to it."""
    keys = ([("matter-name", mname)] if mname else []) + ([("matter-title", title)] if title else []) + ([("matter-team", team)] if team else [])
    keys += ([("matter-parent", r.ref(parent))] if parent else []) + [("matter-serves", r.ref(x)) for x in serves]
    keys += ([("matter-status", status)] if status else []) + [("matter-tag", t) for t in tags]
    kw.setdefault("after", [matter] if matter in r.hails else ["g0"])
    return say(r, name, frm, keys=keys, matter=matter, **kw)


def mat(by, name=None, title="The lane", **more):
    return dict({"by": by, "name": name or by, "title": title}, **more)


def cm(name, r, rule, about, results, matters, head="g0", **kw):
    case(name, r, rule, about, head=head, results=results, every=True, matters=matters, **kw)


# ---------------------------------------------------------------------------------------------
# What a matter is, and who opens one
# ---------------------------------------------------------------------------------------------
r = orgm(); opens(r, "m1", PL); of(r, "n1", HE, "m1")
cm("matter-opened-by-a-bot-without-the-grant", r, RM,
   "In an organisation's record a lead opens a matter of its own team and holds no grant of matter.open: void. A hail of that matter is of a matter "
   "that is not there.", {"g0": ST, "m1": MACT, "n1": MUNK}, [], fact="matter-act")
r = orgm(MO(rust_planner=[GR("matter.open")])); opens(r, "m1", PL); of(r, "n1", HE, "m1")
cm("matter-opened-with-the-grant-of-its-team", r, "define.matter",
   "The lead holds matter.open with no key in: the grant reaches its home, the team rust. It opens a matter with no matter-team, and the matter is of "
   "rust. A hail of another bot carries matter and is of that matter; to be of a matter asks no right.",
   {"g0": ST, "m1": UN, "n1": UN}, [mat("m1", team="rust")])
r = orgm(); opens(r, "m1", M, team="docs"); opens(r, "m2", M)
cm("matter-opened-by-an-owner", r, RM,
   "An owner opens a matter for the team docs and needs no grant. A second opening hail of the owner names no team: a person belongs to no team, so "
   "the hail says which.", {"g0": ST, "m1": UN, "m2": MTEAM}, [mat("m1", team="docs")], fact="matter-team")
r = orgm(); opens(r, "m1", M, team="sales"); opens(r, "m2", HE, team="sales")
cm("matter-for-a-team-the-record-does-not-have", r, RM,
   "The team that matter-team names is no team of the record. The same from a bot that holds no grant to open a matter: the team is asked before the "
   "right.", {"g0": ST, "m1": MTEAM, "m2": MTEAM}, [], fact="matter-team")
r = orgm(MO(docs_lead=[GR("matter.open")])); opens(r, "m1", DLD)
r.gov("g1", cut(cut(MO(), ("teams", "docs")), ("bots", "docs.lead")), sup="g0", after=["g0"]); of(r, "n1", M, "m1", status="closed", after=["g1", "m1"])
opens(r, "m2", M, team="docs", after=["g1"])
cm("matter-keeps-its-team-when-the-team-leaves", r, RM,
   "The lead of the team docs opens a matter, which is of docs. A governing hail takes the team and its lead out of the record. The matter keeps the "
   "team it was opened with, and the owner closes it. A new matter for docs is void: the record has no such team where that hail lands.",
   {"g0": ST, "m1": UN, "g1": ST, "n1": UN, "m2": MTEAM}, head="g1", matters=[mat("m1", team="docs", status="closed")], fact="matter-team")
r = orgm(MO(rust_planner=[GR("matter.open")])); opens(r, "m1", PL, team="docs")
cm("matter-opened-for-another-team-than-the-grant-reaches", r, RM,
   "The lead of rust holds matter.open, which reaches its home. It opens a matter for the team docs.", {"g0": ST, "m1": MACT}, [], fact="matter-act")
r = orgm(MO(rust_planner=[GR("matter.open", **{"in": ["docs"]})])); opens(r, "m1", PL, team="docs"); opens(r, "m2", PL)
cm("matter-opened-where-the-grant-names-teams", r, RM,
   "The grant names the team docs in its key in: it reaches docs and no other team, the holder's home neither.",
   {"g0": ST, "m1": UN, "m2": MACT}, [mat("m1", team="docs")], fact="matter-act")
r = orgm(MO(alex=[GR("matter.open")])); opens(r, "m1", A, team="rust"); opens(r, "m2", A, team="docs")
cm("matter-opened-by-a-member", r, RM,
   "A member of the team rust holds matter.open with no key in: it reaches the member's teams. The member opens a matter of rust, and may not open "
   "one of docs.", {"g0": ST, "m1": UN, "m2": MACT}, [mat("m1", team="rust")], fact="matter-act")
PB = put(MO(), ("bots", "alex.helper"), {"answered-by": "person.alex", "kind": "builder", "grants": [GR("matter.open", **{"in": ["rust"]})]})
r = orgm(PB); opens(r, "m1", "alex.helper sess-1"); opens(r, "m2", "alex.helper sess-1", team="rust")
cm("matter-opened-by-the-bot-of-a-person", r, RM,
   "In an organisation's record a bot whose home is a person opens a matter and names no team: its home is no team, so the hail is void. With "
   "matter-team, and a grant that names that team, it opens the matter.", {"g0": ST, "m1": MTEAM, "m2": UN}, [mat("m2", team="rust")], fact="matter-team")
r = Rec(); r.gov("g0", P()); opens(r, "m1", M, to="morgan.helper"); opens(r, "m2", MH, to=M)
cm("matters-of-a-personal-record", r, "define.matter",
   "In a personal record the owner and the owner's bot each open a matter. No matter has a team there.", {"g0": ST, "m1": UN, "m2": UN},
   [mat("m1"), mat("m2")])
r = Rec(); r.gov("g0", C(), frm=AN); opens(r, "m1", BOB, to=AN); opens(r, "m2", PL, to=AN); opens(r, "m3", BOB, to=AN, team="rust")
cm("matters-of-a-channel", r, RM,
   "In a channel a member and the member's bot each open a matter: everybody of the record does. A third opening hail names a team, and a channel has "
   "none.", {"g0": ST, "m1": UN, "m2": UN, "m3": MTEAM}, [mat("m1"), mat("m2")], fact="matter-team")

# ---------------------------------------------------------------------------------------------
# The shape of the keys
# ---------------------------------------------------------------------------------------------
r = orgm(); say(r, "n1", M, keys=[("matter-title", "A title alone")]); say(r, "n2", M, keys=[("matter-name", "alone")])
say(r, "n3", M, keys=[("matter-status", "closed")]); say(r, "n4", M, keys=[("matter-tag", "security")])
cm("matter-keys-without-a-matter", r, RM,
   "Four hails carry no matter and one key of a matter each: a title without a name, a name without a title, a status, a tag. None opens a matter "
   "and none is of one.", {"g0": ST, "n1": MFORM, "n2": MFORM, "n3": MFORM, "n4": MFORM}, [], fact="matter-shape")
r = orgm(); opens(r, "m1", M, team="rust", status="closed"); opens(r, "m2", M, team="rust", status="open")
cm("opening-hail-with-a-status", r, RM, "A hail that opens a matter and says it is closed fits no shape. With open it opens the matter, as without.",
   {"g0": ST, "m1": MFORM, "m2": UN}, [mat("m2", team="rust")], fact="matter-shape")
r = orgm(); opens(r, "m1", M, team="rust"); of(r, "n1", M, "m1", team="docs"); of(r, "n2", M, NOMATTER, team="docs")
cm("team-beside-matter", r, RM,
   "A hail of a matter carries matter-team: the team of a matter is the one it was opened with. The same beside a matter that is not there: the "
   "shape of the keys is asked before the matter.", {"g0": ST, "m1": UN, "n1": MFORM, "n2": MFORM}, [mat("m1", team="rust")], fact="matter-shape")
ELSE = "7" * 64 + "/20261208T0900Z-person.zoe-a2b3c4 " + "5" * 64
r = orgm(); of(r, "n1", M, ELSE); of(r, "n2", M, ELSE, status="closed")
cm("matter-of-another-record", r, RM,
   "A hail is of a matter of another record, written with that record's id. Nothing is asked of it here. A second hail would close that matter: "
   "beside a matter of another record no key stands that would change it.", {"g0": ST, "n1": UN, "n2": MFORM}, [], fact="matter-shape")

# ---------------------------------------------------------------------------------------------
# A matter that is there
# ---------------------------------------------------------------------------------------------
r = orgm(); opens(r, "m1", M, team="rust"); of(r, "n1", HE, NOMATTER); opens(r, "m2", M, team="rust", parent="m1")
say(r, "m3", M, keys=[("matter-name", "m3"), ("matter-title", "The lane"), ("matter-team", "rust"), ("matter-parent", NOMATTER)])
say(r, "m4", M, keys=[("matter-name", "m4"), ("matter-title", "The lane"), ("matter-team", "rust"), ("matter-serves", NOMATTER)])
cm("matter-that-is-not-there", r, RM,
   "A hail names a matter that nobody opened: it is void. So is an opening hail whose parent is no matter of the record, and one that would serve "
   "such a matter. An opening hail whose parent is there stands.",
   {"g0": ST, "m1": UN, "n1": MUNK, "m2": UN, "m3": MUNK, "m4": MUNK}, [mat("m1", team="rust"), mat("m2", team="rust", parent="m1")], fact="matter-known")
r = orgm(); opens(r, "m1", M, team="rust", at=5); of(r, "n1", HE, "m1", at=2, after=["g0"]); of(r, "n2", HE, "m1", at=3, after=["g0", "m1"])
r.commits = [["g0"], ["m1", "n1", "n2"]]
cm("hail-of-a-matter-lands-before-its-opening", r, RM,
   "One commit brings an opening hail and two hails of that matter, both at earlier paths. The first names nothing in after: it lands before the "
   "matter is opened, and is void. The second names the opening hail in after and lands after it.",
   {"g0": ST, "n1": MUNK, "m1": UN, "n2": UN}, [mat("m1", team="rust")], fact="matter-known")
r = orgm(); opens(r, "m1", M, team="rust")
rid = hashlib.sha256(r.hails["g0"]["data"]).hexdigest()
of(r, "n1", HE, rid + "/" + r.ref("m1")); of(r, "n2", M, rid + "/" + r.ref("m1"), status="closed")
cm("matter-of-this-record-written-with-its-id", r, "define.matter-known",
   "A hail names a matter with the id of this record before it: the reference is read as one of this record. The second such hail closes the matter.",
   {"g0": ST, "m1": UN, "n1": UN, "n2": UN}, [mat("m1", team="rust", status="closed")])

# ---------------------------------------------------------------------------------------------
# Names
# ---------------------------------------------------------------------------------------------
r = orgm(); opens(r, "m1", M, team="rust", mname="lane"); opens(r, "m2", M, team="docs", mname="lane"); opens(r, "m3", M, team="docs", mname="lane-2")
of(r, "n1", M, "m3", mname="lane"); of(r, "n2", M, "m3", mname="lane-3"); of(r, "n3", M, "m3", mname="lane-3")
cm("matter-name-taken", r, RM,
   "A second matter is opened under a name that a matter of the record bears: void, in another team too. A matter is not given the name of another. "
   "It is given a free name, and given that name again, which changes nothing.",
   {"g0": ST, "m1": UN, "m2": MDUP, "m3": UN, "n1": MDUP, "n2": UN, "n3": UN},
   [mat("m1", name="lane", team="rust"), mat("m3", name="lane-3", team="docs")], fact="matter-new")
r = orgm(); opens(r, "m1", M, team="rust", at=7); opens(r, "m2", A, team="rust", at=7)
cm("matter-short-name-taken", r, RM,
   "Two opening hails of two senders, written in the same minute, end in the same six characters. The second would give the record two matters with "
   "one short name. Its sender holds no grant to open either; the first fault of the rule is that one.",
   {"g0": ST, "m1": UN, "m2": MACT}, [mat("m1", team="rust")], fact="matter-act")
r = orgm(MO(alex=[GR("matter.open")])); opens(r, "m1", M, team="rust", at=7); opens(r, "m2", A, team="rust", at=7)
cm("matter-short-name-taken-by-one-who-may-open", r, RM,
   "The same, and the second sender holds matter.open for the team: the hail is void for the short name alone.",
   {"g0": ST, "m1": UN, "m2": MDUP}, [mat("m1", team="rust")], fact="matter-new")

# ---------------------------------------------------------------------------------------------
# Closing, opening again, changing
# ---------------------------------------------------------------------------------------------
r = orgm(MO(rust_planner=[GR("matter.close")])); opens(r, "m1", M, team="rust"); opens(r, "m2", M, team="docs")
of(r, "n1", PL, "m1", status="closed"); of(r, "n2", PL, "m2", status="closed"); of(r, "n3", HE, "m1", status="open"); of(r, "n4", PL, "m1", status="open")
of(r, "n5", HE, "m1", status="open")
cm("matter-closed-and-opened-again", r, "define.matter-does",
   "The lead of rust holds matter.close. It closes a matter of rust, and may not close one of docs. A bot without the grant may not open the closed "
   "matter again; the lead may. Then the bot without the grant says that the matter is open: it is, so the hail changes nothing, asks no right, and "
   "stands.", {"g0": ST, "m1": UN, "m2": UN, "n1": UN, "n2": MACT, "n3": MACT, "n4": UN, "n5": UN},
   [mat("m1", team="rust"), mat("m2", team="docs")], fact="matter-act")
r = Rec(); r.gov("g0", C(), frm=AN); opens(r, "m1", BOB, to=AN); of(r, "n1", BOB, "m1", to=AN, status="closed"); of(r, "n2", AN, "m1", to=BOB, status="closed")
cm("matter-of-a-channel-closed-by-the-host", r, RM,
   "A member of a channel opens a matter and may not close it: who opened a matter has no right over it by that. The host closes it.",
   {"g0": ST, "m1": UN, "n1": MACT, "n2": UN}, [mat("m1", status="closed")], fact="matter-act")
CHG = put(C(), ("people", "bob", "grants"), [GR("matter.close"), GR("matter.triage")])
r = Rec(); r.gov("g0", CHG, frm=AN); opens(r, "m1", AN, to=BOB); of(r, "n1", BOB, "m1", to=AN, title="Another title"); of(r, "n2", BOB, "m1", to=AN, status="closed")
of(r, "n3", PL, "m1", to=AN, title="A third title")
cm("matter-of-a-channel-changed-by-grant", r, RM,
   "The host gives a member matter.close and matter.triage. In a channel such a grant reaches every matter: the member gives the host's matter another "
   "title and closes it. The member's bot holds no grant.",
   {"g0": ST, "m1": UN, "n1": UN, "n2": UN, "n3": MACT}, [mat("m1", title="Another title", status="closed")], fact="matter-act")
r = orgm(MO(rust_planner=[GR("matter.triage")])); opens(r, "m1", M, team="rust", mname="lane"); opens(r, "m2", M, team="rust", mname="yard")
of(r, "n1", PL, "m1", title="Another title", mname="lane-2", parent="m2", serves=["m2"], tags=["urgent"])
of(r, "n2", PL, "m1", serves=["m2"], tags=["urgent", "late"]); of(r, "n3", HE, "m1", tags=["late"]); of(r, "n4", HE, "m1", tags=["later"])
cm("matter-changed", r, "define.matter-does",
   "The lead of rust holds matter.triage. One hail gives a matter another title, another name and a parent, adds a matter it serves and a tag. A "
   "second names the same served matter and tag and one tag more: links and tags only grow, and what is there is not added twice. A bot without the "
   "grant names a tag the matter has: nothing changes, and the hail stands. With a new tag it is void.",
   {"g0": ST, "m1": UN, "m2": UN, "n1": UN, "n2": UN, "n3": UN, "n4": MACT},
   [mat("m1", name="lane-2", title="Another title", team="rust", parent="m2", serves=["m2"], tags=["urgent", "late"]), mat("m2", name="yard", team="rust")],
   fact="matter-act")
r = orgm(); opens(r, "m1", M, team="rust"); opens(r, "m2", M, team="rust"); of(r, "n1", HE, "m1", serves=["m2"]); of(r, "n2", M, "m1", serves=["m2"])
of(r, "n3", HE, "m1", serves=["m2"])
cm("link-added-without-the-right", r, RM,
   "A bot without a grant says that one matter serves another: void. The owner says it, and it is so. Then the bot says it again: nothing "
   "changes, and the hail stands.", {"g0": ST, "m1": UN, "m2": UN, "n1": MACT, "n2": UN, "n3": UN},
   [mat("m1", team="rust", serves=["m2"]), mat("m2", team="rust")], fact="matter-act")
r = Rec(); r.gov("g0", P()); opens(r, "m1", MH, to=M); of(r, "n1", MH, "m1", to=M, status="closed"); of(r, "n2", M, "m1", to="morgan.helper", status="closed")
cm("matter-of-a-personal-record-closed-by-its-owner", r, RM, "The owner's bot opens a matter and may not close it; the owner closes it.",
   {"g0": ST, "m1": UN, "n1": MACT, "n2": UN}, [mat("m1", status="closed")], fact="matter-act")
r = orgm(); opens(r, "m1", M, team="rust"); say(r, "q1", CO, marker="QUESTION", to=A, keys=ASK, body=("Two tasks wait.",), ask="Choose A or B.")
say(r, "d1", A, marker="DECISION", to="org.coordinator", re=("q1",), keys=[("answer", "yes"), ("matter-status", "closed")], body=(), after=["q1", "m1"], matter="m1")
cm("decision-of-a-member-closes-no-matter", r, RM,
   "A member answers an ask with a DECISION that would close a matter. In this part a DECISION is held to the rule as any hail, and the member holds "
   "no matter.close: void. What more a decision may do, the rules of asks say.",
   {"g0": ST, "m1": UN, "q1": UN, "d1": MACT}, [mat("m1", team="rust")], fact="matter-act")

# ---------------------------------------------------------------------------------------------
# The tag security
# ---------------------------------------------------------------------------------------------
r = orgm(MO(rust_planner=[GR("matter.open"), GR("matter.triage")], rust_helper=[GR("matter.open")]))
opens(r, "m1", PL, tags=["security"]); opens(r, "m2", HE, tags=["security"]); opens(r, "m3", HE, tags=["urgent"]); of(r, "n1", AU, "m3", tags=["security"])
of(r, "n2", AU, "m3", tags=["late"]); of(r, "n3", CO, "m3", tags=["security", "late"])
cm("tag-security", r, RM,
   "Who may open a matter may tag it on the opening hail, but not with security. That tag is set by one who may change the matter, here a lead with "
   "matter.triage, or by the principal of the audit team, on any matter. The audit team's principal sets no other tag. The organisation's principal "
   "names security, which the matter bears, and a new tag: it holds no grant, and the new tag is the fault.",
   {"g0": ST, "m1": UN, "m2": MACT, "m3": UN, "n1": UN, "n2": MACT, "n3": MACT},
   [mat("m1", team="rust", tags=["security"]), mat("m3", team="rust", tags=["urgent", "security"])], fact="matter-act")

# ---------------------------------------------------------------------------------------------
# Parents and served matters
# ---------------------------------------------------------------------------------------------
r = orgm(); opens(r, "m1", M, team="rust"); opens(r, "m2", M, team="rust", parent="m1"); opens(r, "m3", M, team="rust", serves=["m2"])
of(r, "n1", M, "m1", parent="m3"); of(r, "n2", M, "m1", serves=["m2"]); of(r, "n3", M, "m1", parent="m1"); of(r, "n4", M, "m2", serves=["m1"])
cm("matter-cycle", r, RM,
   "m2 has the parent m1, and m3 serves m2. Then m1 is to get the parent m3: m1 would reach itself over m3 and m2. Or m1 is to serve m2, whose "
   "parent it is; or to be its own parent. Each is void. That m2 also serves m1, its own parent, is no circle: both steps lead from m2 to m1.",
   {"g0": ST, "m1": UN, "m2": UN, "m3": UN, "n1": MCYC, "n2": MCYC, "n3": MCYC, "n4": UN},
   [mat("m1", team="rust"), mat("m2", team="rust", parent="m1", serves=["m1"]), mat("m3", team="rust", serves=["m2"])], fact="matter-no-cycle")

# ---------------------------------------------------------------------------------------------
# A grant that ends with a matter
# ---------------------------------------------------------------------------------------------
def until(r, who="rust_planner", act="matter.close", matter="m1", name="g1", sup="g0"):
    """The next governing hail: the holder gets the act until the matter is closed."""
    r.gov(name, MO(**{who: [GR(act, until=r.ref(matter))]}), sup=sup, after=[sup, matter])
    return r


r = orgm(); opens(r, "m1", M, team="rust"); opens(r, "m2", M, team="rust"); opens(r, "m3", M, team="rust"); until(r)
of(r, "n1", PL, "m2", status="closed", after=["g1", "m2"]); of(r, "n2", M, "m1", status="closed", after=["g1"])
of(r, "n3", PL, "m3", status="closed", after=["n2", "m3"]); of(r, "n4", M, "m1", status="open", after=["n2"])
of(r, "n5", PL, "m3", status="closed", after=["n4", "m3"])
cm("grant-ends-with-its-matter", r, "define.grant-in-force",
   "The lead holds matter.close until the matter m1 is closed. While m1 is open it closes m2. The owner closes m1: from there the grant is not in "
   "force, and the lead's next closing is void. The owner opens m1 again: the grant does not come back.",
   {"g0": ST, "m1": UN, "m2": UN, "m3": UN, "g1": ST, "n1": UN, "n2": UN, "n3": ENDED, "n4": UN, "n5": ENDED}, head="g1",
   matters=[mat("m1", team="rust"), mat("m2", team="rust", status="closed"), mat("m3", team="rust")], fact="matter-act-in-force",
   carries=["grants/026-until-closed-reopened", "reading-chain/038-h8-close-reopen"],
   changed="The roster ended a grant with the closing of a tracker file. hail/2 has no tracker: the grant names a matter of the record, and ends where "
           "a hail that stands closes it.")
r = orgm(); opens(r, "m1", M, team="rust"); opens(r, "m2", M, team="rust")
r.gov("g1", MO(rust_planner=[GR("matter.close", until=NOMATTER)]), sup="g0", after=["g0"]); of(r, "n1", PL, "m2", status="closed", after=["g1", "m2"])
cm("grant-until-a-matter-that-is-not-there", r, RM,
   "The grant names in until a reference that is no matter of the record. The governing hail stands; the grant is not in force.",
   {"g0": ST, "m1": UN, "m2": UN, "g1": ST, "n1": ENDED}, head="g1", matters=[mat("m1", team="rust"), mat("m2", team="rust")], fact="matter-act-in-force",
   carries=["grants/027-until-unreadable", "grants/028-until-unknown-prefix", "grants/047-until-history-unreadable", "grants/048-until-tracker-unreadable",
            "grants/051-until-other-team-prefix"],
   changed="The roster named an unreadable tracker as the cause. A record is whole or replay halts: a grant whose until names no matter of the record "
           "is not in force, with the code of an ended grant.")
r = orgm(); opens(r, "m1", M, team="docs"); opens(r, "m2", M, team="rust")
r.gov("g1", MO(rust_planner=[GR("matter.close", until=r.ref("m1"), **{"in": ["rust"]})]), sup="g0", after=["g0", "m1"])
of(r, "n1", PL, "m2", status="closed", after=["g1", "m2"])
cm("grant-until-a-matter-of-another-team", r, "define.grant-in-force",
   "The grant reaches the team rust and ends with a matter of the team docs. A grant's until is held against no team: while that matter is open the "
   "grant is in force.", {"g0": ST, "m1": UN, "m2": UN, "g1": ST, "n1": UN}, head="g1",
   matters=[mat("m1", team="docs"), mat("m2", team="rust", status="closed")], carries=["deciders/045-until-in-two-teams"],
   changed="The roster refused a grant whose until named a tracker outside the teams of its key in. hail/2 reads until where the grant is used, and "
           "asks only whether that matter is open.")
r = orgm(MO(rust_planner=[GR("matter.close"), GR("matter.close", until=NOMATTER)])); opens(r, "m1", M, team="rust"); of(r, "n1", PL, "m1", status="closed")
cm("one-grant-ended-and-one-in-force", r, "define.matter-act-in-force",
   "The lead holds matter.close twice: once with no until, once until a matter that is not there. One grant in force is enough.",
   {"g0": ST, "m1": UN, "n1": UN}, [mat("m1", team="rust", status="closed")])

# ---------------------------------------------------------------------------------------------
# What a hail did to a matter stands and falls with the hail
# ---------------------------------------------------------------------------------------------
KM = put(put(O(), ("bots", "rust.planner", "grants"), O()["bots"]["rust.planner"]["grants"] + [GR("matter.open"), GR("matter.close")]),
         ("people", "alex", "grants"), O()["people"]["alex"]["grants"] + [GR("matter.open"), GR("matter.close")])
r = Rec(); r.gov("g0", KM, by=BOTH); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
opens(r, "m1", A, by=[ALEX2], team="rust", after=["s1"]); opens(r, "m2", A, by=[ALEX], team="rust", after=["s1"])
of(r, "n1", A, "m2", by=[ALEX2], status="closed", after=["m2"]); opens(r, "m3", PL, by=[PLANNER], mname="m1", after=["g0"])
of(r, "n0", A, NOMATTER, by=[ALEX2], after=["s1"])
r.gov("g1", put(KM, ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []}), sup="g0", after=["g0"], by=[ROOT])
opens(r, "m4", PL, by=[PLANNER], mname="m1", after=["g1"]); of(r, "n2", PL, "m1", by=[PLANNER], status="closed", after=["g1"])
cm("matter-falls-with-its-opening-hail", r, "define.matters-there",
   "A member opens one matter with a key of their own and one with the first key, and closes the second with the key of their own. While the first "
   "matter is there, the lead may not open another under its name. Then the key of the member's own is revoked. The opening hail of the first "
   "matter falls, and with it the matter: its name is free, and the lead opens a matter under it; a hail of the fallen matter is of nothing. The "
   "closing of the second matter falls too, and that matter is open. The opening hail that was void for the name stays void. So does a hail "
   "that the member signed with the revoked key and that named a matter which was not there: it was void where it landed, for that.",
   {"g0": ST, "s1": ST, "m1": (REVOKED, "g1"), "m2": SG(A, ALEX), "n1": (REVOKED, "g1"), "m3": MDUP, "n0": MUNK, "g1": ST,
    "m4": SG("rust.planner", PLANNER), "n2": MUNK}, head="g1", matters=[mat("m2", team="rust"), mat("m4", name="m1", team="rust")], fact="matter-new", own={"alex": "s1"})

# ---------------------------------------------------------------------------------------------
# The scope of a collaborator
# ---------------------------------------------------------------------------------------------
def scoped():
    """A channel whose host opened two matters and then took in a collaborator for the first, with the collaborator's bot."""
    r = Rec(); r.gov("g0", cut(C(), ("people", "carol")), frm=AN); opens(r, "m1", AN, to=BOB); opens(r, "m2", AN, to=BOB)
    d = put(C(), ("people", "carol", "matters"), [r.ref("m1")])
    d = put(d, ("bots", "carol.helper"), {"answered-by": "person.carol"})
    r.gov("g1", d, frm=AN, sup="g0", after=["g0", "m1"])
    return r


r = scoped(); of(r, "n1", CAROL, "m1", to=AN, after=["g1"]); of(r, "n2", CAROL, "m2", to=AN, after=["g1", "m2"]); say(r, "n3", CAROL, to=AN, after=["g1"])
opens(r, "m3", CAROL, to=AN, after=["g1"]); of(r, "n4", "carol.helper sess-1", "m1", to=AN, after=["g1"]); say(r, "n5", "carol.helper sess-1", to=AN, after=["g1"])
of(r, "n6", BOB, "m2", to=AN, after=["g1", "m2"]); say(r, "n7", BOB, to=AN, after=["g1"])
opens(r, "m4", CAROL, to=AN, team="rust", after=["g1"]); of(r, "n8", CAROL, NOMATTER, to=AN, after=["g1"])
cm("collaborator-keeps-to-the-listed-matters", r, RM,
   "The entry of a collaborator lists one matter. The collaborator's hail of that matter stands. A hail of another matter, a hail of no matter and "
   "an opening hail are void, and the same holds for the collaborator's bot. A member is held to no list. An opening hail of the collaborator that "
   "names a team is void for the list, which is asked before the team; a hail of a matter that is not there is void for that, which is asked first.",
   {"g0": ST, "m1": UN, "m2": UN, "g1": ST, "n1": UN, "n2": MSCOPE, "n3": MSCOPE, "m3": MSCOPE, "n4": UN, "n5": MSCOPE, "n6": UN, "n7": UN, "m4": MSCOPE,
    "n8": MUNK}, head="g1", matters=[mat("m1"), mat("m2")], fact="collaborator-scope")
r = Rec(); r.gov("g0", cut(cut(C(), ("people", "carol", "matters")), ("people", "carol", "ends")), frm=AN); say(r, "n1", CAROL, to=AN); opens(r, "m1", CAROL, to=AN)
cm("collaborator-without-a-list", r, "define.collaborator-scope",
   "The entry of a collaborator lists no matters: the collaborator is held to none, and opens a matter as everybody of a channel does.",
   {"g0": ST, "n1": UN, "m1": UN}, [mat("m1")])

# ---------------------------------------------------------------------------------------------
# What a fall leaves, and that it voids no other hail (the first review of this part: F1, F4, F5)
# ---------------------------------------------------------------------------------------------
KT = put(put(O(), ("bots", "rust.planner", "grants"), O()["bots"]["rust.planner"]["grants"] + [GR("matter.open"), GR("matter.triage")]),
         ("people", "alex", "grants"), O()["people"]["alex"]["grants"] + [GR("matter.open"), GR("matter.triage")])
KTR = put(KT, ("revoked-keys", "alex-laptop"), {"public": ALEX2.pub, "holder": "person.alex", "cut": []})
PLS = SG("rust.planner", PLANNER)


def keyed():
    """An organisation's record with root keys; a member whose own hail gives a second key; the lead and the member open and change matters."""
    r = Rec(); r.gov("g0", KT, by=BOTH); r.own("s1", "alex", S1, after=["g0"], by=[ALEX, ALEX2])
    return r


r = keyed(); opens(r, "m1", PL, by=[PLANNER]); opens(r, "m2", PL, by=[PLANNER], parent="m1"); opens(r, "m3", A, by=[ALEX2], team="rust", after=["s1"])
of(r, "r1", A, "m2", by=[ALEX2], parent="m3", after=["s1", "m2", "m3"]); of(r, "r2", PL, "m1", by=[PLANNER], serves=["m2"], after=["r1", "m1", "m2"])
r.gov("g1", KTR, sup="g0", after=["g0"], by=[ROOT])
say(r, "n1", M, [ROOT], after=["g1"]); opens(r, "m4", M, by=[ROOT], team="rust", after=["g1"])
of(r, "n2", PL, "m2", by=[PLANNER], serves=["m1"], after=["g1", "m2", "m1"]); of(r, "r3", M, "m2", by=[ROOT], parent="m4", after=["m2", "m4"])
of(r, "n3", PL, "m4", by=[PLANNER], parent="m1", after=["r3", "m4", "m1"])
cm("circle-left-by-a-fall", r, RM,
   "The matter m2 has the parent m1. A member gives it another parent, m3, with a key of their own, and then the lead lets m1 serve m2: no circle, "
   "for m2 hangs on m3. The member's key is revoked. The new parent falls with the hail that gave it, m2 has its first parent again, and m1 and m2 "
   "now lead to each other. That circle voids no hail that had no part in it: the owner's plain hail stands, and so does the opening of a matter. "
   "A hail that would add a link from m2 to m1 is void, for m1 leads to m2. The owner gives m2 the parent m4, which leads nowhere: that stands, and "
   "the circle is gone. A link from m4 to m1 would now close one over m2, and is void.",
   {"g0": ST, "s1": ST, "m1": PLS, "m2": PLS, "m3": (REVOKED, "g1"), "r1": (REVOKED, "g1"), "r2": PLS, "g1": ST, "n1": SG(M, ROOT), "m4": SG(M, ROOT),
    "n2": MCYC, "r3": SG(M, ROOT), "n3": MCYC}, head="g1", own={"alex": "s1"}, fact="matter-no-cycle",
   matters=[mat("m1", team="rust", serves=["m2"]), mat("m2", team="rust", parent="m4"), mat("m4", team="rust")])
r = keyed(); opens(r, "m1", PL, by=[PLANNER]); opens(r, "m2", PL, by=[PLANNER], parent="m1"); opens(r, "m3", A, by=[ALEX2], team="rust", after=["s1"])
of(r, "r1", A, "m2", by=[ALEX2], parent="m3", after=["s1", "m2", "m3"]); of(r, "r2", PL, "m1", by=[PLANNER], serves=["m2"], after=["r1", "m1", "m2"])
r.gov("g1", KTR, sup="g0", after=["g0"], by=[ROOT]); of(r, "n1", PL, "m2", by=[PLANNER], after=["g1", "m2"])
of(r, "n2", PL, "m2", by=[PLANNER], parent="m1", after=["g1", "m2", "m1"]); of(r, "n3", PL, "m1", by=[PLANNER], serves=["m2"], after=["g1", "m1", "m2"])
cm("circle-left-by-a-fall-stays-in-the-matters", r, "define.matters-there",
   "The same record up to the revocation, and nobody puts it right. The matters are what the hails that still count say: m1 serves m2, and m2 has "
   "the parent m1. A hail of m2 stands. So does a hail that names again the parent m2 has, and one that names again the matter m1 serves: neither "
   "sets a link anew, and so neither is held to the circle.",
   {"g0": ST, "s1": ST, "m1": PLS, "m2": PLS, "m3": (REVOKED, "g1"), "r1": (REVOKED, "g1"), "r2": PLS, "g1": ST, "n1": PLS, "n2": PLS, "n3": PLS}, head="g1",
   own={"alex": "s1"}, matters=[mat("m1", team="rust", serves=["m2"]), mat("m2", team="rust", parent="m1")])
r = keyed(); opens(r, "m1", A, by=[ALEX2], team="rust", after=["s1"]); opens(r, "m2", PL, by=[PLANNER], parent="m1", serves=["m1"], after=["g0", "m1"])
opens(r, "m3", PL, by=[PLANNER]); opens(r, "m5", PL, by=[PLANNER], parent="m1")
r.gov("g1", KTR, sup="g0", after=["g0"], by=[ROOT])
of(r, "n1", PL, "m2", by=[PLANNER], after=["g1", "m2"]); of(r, "n2", PL, "m2", by=[PLANNER], parent="m1", after=["g1", "m2"])
of(r, "n3", PL, "m3", by=[PLANNER], serves=["m2"], after=["g1", "m2", "m3"]); of(r, "r1", PL, "m2", by=[PLANNER], parent="m5", after=["m2", "m5"])
cm("links-left-by-a-fall", r, "define.matters-there",
   "A member opens m1 with a key of their own; m2 hangs on it and serves it, and m5 hangs on it. The key is revoked and m1 falls. Its children "
   "stand, and each keeps a parent that is not there; m2 still serves it. A plain hail of m2 stands. A hail that names m1 as the parent of m2 "
   "says what m2 has, and is void all the same: it names a matter that is not there. A link from m3 to m2 stands: from m2 the steps lead to m1 "
   "alone, which is not there and leads nowhere. The lead gives m2 the parent m5; the served matter stays, for no hail takes a link away.",
   {"g0": ST, "s1": ST, "m1": (REVOKED, "g1"), "m2": PLS, "m3": PLS, "m5": PLS, "g1": ST, "n1": PLS, "n2": MUNK, "n3": PLS, "r1": PLS}, head="g1",
   own={"alex": "s1"}, matters=[mat("m2", team="rust", parent="m5", serves=["m1"]), mat("m3", team="rust", serves=["m2"]),
                                mat("m5", team="rust", parent="m1")])
r = keyed(); opens(r, "m1", PL, by=[PLANNER], mname="gamma"); of(r, "r1", A, "m1", by=[ALEX2], mname="delta", after=["s1", "m1"])
opens(r, "m2", PL, by=[PLANNER], mname="gamma", after=["r1"]); opens(r, "m3", PL, by=[PLANNER], mname="kappa")
of(r, "r2", A, "m3", by=[ALEX2], mname="lambda", after=["s1", "m3"]); opens(r, "m4", PL, by=[PLANNER], mname="kappa", after=["r2"])
r.gov("g1", KTR, sup="g0", after=["g0"], by=[ROOT])
of(r, "n1", PL, "m1", by=[PLANNER], mname="gamma", after=["g1", "m1"]); opens(r, "m5", PL, by=[PLANNER], mname="gamma", after=["g1"])
of(r, "n2", PL, "m4", by=[PLANNER], mname="lambda", after=["g1", "m4"])
cm("name-left-twice-by-a-fall", r, RM,
   "A member gives the matter gamma the name delta, and the matter kappa the name lambda, with a key of their own; the lead then opens a second "
   "gamma and a second kappa, and both names are free. The key is revoked: the two new names fall, and the record has two matters gamma and two "
   "matters kappa. A hail that gives the first gamma its own name again changes nothing and stands. A third gamma is void. The lead gives the "
   "second kappa the name lambda, which is free again: that pair is put right, and the two matters gamma stay until a hail renames one.",
   {"g0": ST, "s1": ST, "m1": PLS, "r1": (REVOKED, "g1"), "m2": PLS, "m3": PLS, "r2": (REVOKED, "g1"), "m4": PLS, "g1": ST, "n1": PLS, "m5": MDUP,
    "n2": PLS}, head="g1", own={"alex": "s1"}, fact="matter-new",
   matters=[mat("m1", name="gamma", team="rust"), mat("m2", name="gamma", team="rust"), mat("m3", name="kappa", team="rust"),
            mat("m4", name="lambda", team="rust")])
KTF = put(put(KT, ("people", "alex", "first-key"), dict(mb.FIRST, id="alex-2", public=ALEXN.pub)), ("revoked-keys", "alex-1"),
          {"public": ALEX.pub, "holder": "person.alex", "cut": []})
r = keyed(); opens(r, "m1", A, by=[ALEX2], team="rust", after=["s1"]); of(r, "n0", A, NOMATTER, by=[ALEX2], after=["s1"])
of(r, "h1", PL, "m1", by=[PLANNER]); r.gov("g1", KTF, sup="g0", after=["g0"], by=[ROOT])
of(r, "h2", PL, "m1", by=[PLANNER], after=["g1"]); opens(r, "m2", PL, by=[PLANNER], mname="m1", after=["g1"])
cm("matter-falls-with-the-own-hail-that-gave-its-key", r, "define.matters-there",
   "A member opens a matter with a key that their own hail gave them. Later the member's first key is revoked, and not the key of their own. The "
   "own hail falls there, and with it the opening hail, which no signature covers any more: the hail that made it fall is the own hail, which "
   "landed long before. The matter is there until the governing hail lands, and not after: the lead's hail of it before that stands, the one "
   "after is void, and the name is free. A hail the member signed with the same key and that named no matter of the record was void where it "
   "landed, for that; it keeps that code and names no hail that made it void.",
   {"g0": ST, "s1": (REVOKED, "g1"), "m1": (REVOKED, "s1"), "n0": MUNK, "h1": PLS, "g1": ST, "h2": MUNK, "m2": PLS}, head="g1", own={},
   matters=[mat("m2", name="m1", team="rust")])
r = keyed(); opens(r, "m1", A, by=[ALEX2], team="rust", after=["s1"])
r.gov("g1", KTR, sup="g0", after=["g0"], by=[ROOT]); of(r, "n1", PL, "m1", by=[PLANNER], commit=len(r.commits) - 1)
cm("fall-and-a-hail-in-one-commit", r, RM,
   "One commit brings the governing hail that revokes the key under which a matter was opened, and a hail of that matter. The governing file "
   "lands first, by its path. The matter is gone where the other hail lands: void.",
   {"g0": ST, "s1": ST, "m1": (REVOKED, "g1"), "g1": ST, "n1": MUNK}, head="g1", own={"alex": "s1"}, matters=[], fact="matter-known")

# ---------------------------------------------------------------------------------------------
# Hails that are of no matter: a profile, a governing hail (the first review of this part: F2, F3)
# ---------------------------------------------------------------------------------------------
NOKEY = "h-key-not-allowed"


def prof(r, name, frm, shown, keys=(), **kw):
    return r.hail(name, "PROFILE", frm, ['display-name = "%s"' % shown], keys=[("profile-for", frm)] + list(keys), folder="profiles", to="record", **kw)


r = scoped(); prof(r, "p1", CAROL, "Carol", after=["g1"]); prof(r, "p2", CAROL, "Carol", after=["g1", "m1"], matter="m1")
prof(r, "p3", CAROL, "Carol", [("matter-name", "sneak"), ("matter-title", "Sneak")], after=["g1"])
prof(r, "p4", CAROL, "Carol", [("matter-title", "Taken")], after=["g1", "m2"], matter="m2"); prof(r, "p5", AN, "Ana", after=["g1", "m1"], matter="m1")
of(r, "n1", CAROL, "m1", to=AN, after=["g1"])
cm("profile-is-of-no-matter", r, RM,
   "A collaborator who is held to one matter sends a profile of themselves: it stands, for a profile is the one hail outside the list. A profile "
   "that carries matter is void, though the matter is the listed one, and so is the host's. A profile that carries a key of a matter is refused "
   "by its own reading: it opens no matter and changes none.",
   {"g0": ST, "m1": UN, "m2": UN, "g1": ST, "p1": UN, "p2": MFORM, "p3": NOKEY, "p4": NOKEY, "p5": MFORM, "n1": UN}, head="g1",
   matters=[mat("m1"), mat("m2")], fact="matter-shape")
NOLIST = cut(cut(C(), ("people", "carol", "matters")), ("people", "carol", "ends"))
r = Rec(); r.gov("g0", NOLIST, frm=AN); opens(r, "m1", AN, to=BOB)
r.gov("g1", put(NOLIST, ("people", "carol", "matters"), []), frm=AN, sup="g0", after=["g0"]); say(r, "n1", CAROL, to=AN)
r.gov("g2", put(NOLIST, ("people", "carol", "matters"), [r.ref("m1")]), frm=AN, sup="g0", after=["g0", "m1"]); say(r, "n2", CAROL, to=AN, after=["g2"])
cm("collaborator-list-is-never-empty", r, RM,
   "The host takes a collaborator in for no named matters, and then files a governing hail that gives the collaborator an empty list. That hail is "
   "void by its own reading, the first stays the head, and the collaborator is held to nothing. A governing hail with one matter in the list "
   "stands, and from there a hail of the collaborator without matter is void.",
   {"g0": ST, "m1": UN, "g1": "h-gov-value", "n1": UN, "g2": ST, "n2": MSCOPE}, head="g2", matters=[mat("m1")], fact="collaborator-scope")
r = orgm(); opens(r, "m1", M, team="rust"); r.gov("g1", MO(rust_planner=[GR("matter.open")]), sup="g0", after=["g0"], matter=NOMATTER)
r.gov("g2", MO(rust_planner=[GR("matter.open"), GR("matter.close")]), sup="g1", after=["g1"], keys=[("matter-name", "roster"), ("matter-title", "The roster")])
of(r, "n1", HE, "m1", after=["g1", "m1"])
cm("governing-hail-is-of-no-matter", r, "define.matter",
   "A governing hail carries matter and names a reference that is no matter of the record. The rule of matters does not judge a governing hail: "
   "it stands and governs. A governing hail that carries the keys which open a matter is refused by its own reading, and opens none.",
   {"g0": ST, "m1": UN, "g1": ST, "g2": NOKEY, "n1": UN}, head="g1", matters=[mat("m1", team="rust")])
CONL = copy.deepcopy(CON)
r = Rec(); r.gov("g0", CONL, frm=AN, by=BOTH); opens(r, "m1", AN, by=[ROOT], to=BOB)
r.gov("g1", put(CONL, ("people", "carol", "matters"), [r.ref("m1")]), frm=AN, sup="g0", after=["g0", "m1"], by=[ROOT])
r.own("s1", "carol", {"keys": {"laptop": kd(ALEX3)}}, after=["g1"], by=[BO2, ALEX3])
of(r, "n1", CAROL, "m1", by=[ALEX3], to=AN, after=["s1", "m1"]); say(r, "n2", CAROL, [ALEX3], to=AN, after=["s1"])
cm("own-hail-of-a-collaborator-is-of-no-matter", r, RM,
   "A channel with enforced signing. A collaborator who is held to one matter files a hail of their own that gives them a second key. It carries "
   "no matter and stands: the rule of matters does not judge it. With the new key the collaborator signs a hail of the listed matter, which "
   "stands, and one of no matter, which is void.",
   {"g0": ST, "m1": SG(AN, ROOT), "g1": ST, "s1": ST, "n1": SG(CAROL, ALEX3), "n2": MSCOPE}, head="g1", own={"carol": "s1"}, matters=[mat("m1")],
   fact="collaborator-scope")
r = orgm(); opens(r, "m1", M, team="rust", mname="lane"); opens(r, "m2", M, team="docs", mname="lane", commit=len(r.commits) - 1)
of(r, "n1", HE, "m1", commit=len(r.commits) - 1)
cm("two-openings-under-one-name-in-one-commit", r, RM,
   "One commit brings two hails that open a matter under one name, and a hail of the first. The files land in the order of their paths, a file "
   "after those it names in after: the first opening stands, the second is void for the name, and the hail of the first matter stands.",
   {"g0": ST, "m1": UN, "m2": MDUP, "n1": UN}, [mat("m1", name="lane", team="rust")], fact="matter-new")

# ---------------------------------------------------------------------------------------------
# A parent taken away: the word none in matter-parent (the Owner's word of 10 Dec 2026)
# ---------------------------------------------------------------------------------------------
NOPARENT = [("matter-parent", "none")]
r = orgm(MO(rust_planner=[GR("matter.triage")])); opens(r, "m1", M, team="rust"); opens(r, "m2", M, team="rust", parent="m1")
say(r, "n1", HE, keys=NOPARENT, matter="m2", after=["m2"]); say(r, "n2", PL, keys=NOPARENT, matter="m2", after=["m2"])
say(r, "n3", HE, keys=NOPARENT, matter="m2", after=["n2"])
say(r, "m3", M, keys=[("matter-name", "m3"), ("matter-title", "The lane"), ("matter-team", "rust")] + NOPARENT)
say(r, "n4", HE, keys=NOPARENT + [("matter-serves", r.ref("m1"))], matter="m3", after=["m3", "m1"])
cm("parent-taken-away", r, RM,
   "The matter m2 has the parent m1. A bot without a grant says that m2 is to have none: void, for to take a parent away asks matter.triage. The "
   "lead holds it: the parent is gone. The first bot says none again: m2 has none, so the hail changes nothing, asks no right and stands. A matter "
   "is opened with the word none and has no parent. A hail that says none where there is none, and also adds a served matter, asks the right for "
   "the link and is void.",
   {"g0": ST, "m1": UN, "m2": UN, "n1": MACT, "n2": UN, "n3": UN, "m3": UN, "n4": MACT},
   [mat("m1", team="rust"), mat("m2", team="rust"), mat("m3", team="rust")], fact="matter-act")
r = keyed(); opens(r, "m1", A, by=[ALEX2], team="rust", after=["s1"]); opens(r, "m2", PL, by=[PLANNER], parent="m1")
r.gov("g1", KTR, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", PL, [PLANNER], keys=NOPARENT, matter="m2", after=["g1", "m2"])
cm("hanging-parent-taken-away", r, "define.matter-does",
   "A matter's parent fell with the key that had opened it, and the matter kept a parent that is not there. The lead says none: the word names no "
   "matter, so nothing is asked to be there, and the matter has no parent.",
   {"g0": ST, "s1": ST, "m1": (REVOKED, "g1"), "m2": PLS, "g1": ST, "n1": PLS}, head="g1", own={"alex": "s1"}, matters=[mat("m2", team="rust")])
r = keyed(); opens(r, "m1", PL, by=[PLANNER]); opens(r, "m2", PL, by=[PLANNER], parent="m1"); opens(r, "m3", A, by=[ALEX2], team="rust", after=["s1"])
of(r, "r1", A, "m2", by=[ALEX2], parent="m3", after=["s1", "m2", "m3"]); of(r, "r2", PL, "m1", by=[PLANNER], serves=["m2"], after=["r1", "m1", "m2"])
r.gov("g1", KTR, sup="g0", after=["g0"], by=[ROOT]); say(r, "n1", PL, [PLANNER], keys=NOPARENT, matter="m2", after=["g1", "m2"])
of(r, "n2", PL, "m2", by=[PLANNER], parent="m1", after=["n1", "m1"])
cm("circle-ended-by-taking-the-parent-away", r, RM,
   "A fall left a circle: m1 serves m2, and m2 has the parent m1 again. One hail ends it: the lead says that m2 has no parent. To give m2 the "
   "parent m1 once more would close the circle anew, and is void.",
   {"g0": ST, "s1": ST, "m1": PLS, "m2": PLS, "m3": (REVOKED, "g1"), "r1": (REVOKED, "g1"), "r2": PLS, "g1": ST, "n1": PLS, "n2": MCYC}, head="g1",
   own={"alex": "s1"}, fact="matter-no-cycle", matters=[mat("m1", team="rust", serves=["m2"]), mat("m2", team="rust")])
