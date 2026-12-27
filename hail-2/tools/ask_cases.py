# The cases of the third area, second part: who is never heard unsigned; who holds an act; asks and decisions.
# Read by make_record_cases.py after matter_cases.py. Each expected result is written by hand. A case here names every hail of its record.
# ruff: noqa

STOPK = [("subject", "lane-4")]
ASKED = [("kind", "allow-once"), ("why", "Lane 4 is ready."), ("clarify", "rust.planner"), ("decide-by", "2026-12-09T10:00:00Z")]   # an ask whose time has passed

# ---------------------------------------------------------------------------------------------
# The set always-covered: AWAY, BACK, EXPIRE, FORCED END and STOP are never unsigned where root keys are named
# ---------------------------------------------------------------------------------------------
r = opt(); say(r, "n1", DW, marker="STOP", to="docs.lead", keys=STOPK); say(r, "n2", BOP, marker="STOP", to="docs.lead", keys=STOPK)
say(r, "n3", DW); say(r, "n4", BOP)
c2("optional-stop-of-a-sender-without-cover", r, RC,
   "Signing is optional and root keys are named. A bot without a key, in a team that names no filer, and a member without a first key each send "
   "a STOP without a block: void. Their plain hails stand unsigned as before.", {"g0": ST, "n1": SIGN, "n2": SIGN, "n3": UN, "n4": UN}, fact="covered")
r = opt(); say(r, "n1", M, [ROOT], marker="AWAY", to="org.coordinator"); say(r, "n2", M, [ROOT], marker="BACK", to="org.coordinator", after=["n1"])
opens(r, "m0", M, mname="lane", team="rust", by=[ROOT])
say(r, "n0", M, [ROOT], marker="START", to="rust.helper", keys=[("bot", "rust.helper"), ("session", "sess-9"), ("waiting", "Lane 4 waits for a helper.")], matter="m0", after=["m0"])
say(r, "n3", M, [ROOT], marker="FORCED END", to="rust.helper", keys=[("bot", "rust.helper"), ("session", "sess-9")])
say(r, "q1", BU, [BUILDER], marker="QUESTION", to=A, ask="May I push lane 4?", keys=ASKED)
say(r, "n4", A, [ALEX], marker="EXPIRE", to="rust.builder", re=("q1",), after=["q1"]); say(r, "n5", M, [ROOT], marker="STOP", to="rust.helper", keys=STOPK)
c2("optional-controls-signed-by-their-senders", r, "define.covered",
   "The owner signs an AWAY and a BACK to the organisation's principal, a STOP to a bot, and the START and the FORCED END of a bot's session; a bot "
   "with a signing key signs its ask; a member with a first key signs the EXPIRE of that ask, which the bot put to them and whose time has passed. Each "
   "stands signed.",
   {"g0": ST, "n1": SG(M, ROOT), "n2": SG(M, ROOT), "m0": SG(M, ROOT), "n0": SG(M, ROOT), "n3": SG(M, ROOT), "q1": SG("rust.builder", BUILDER), "n4": SG(A, ALEX),
    "n5": SG(M, ROOT)})
STOPS = put(OPT(), ("bots", "rust.helper", "grants"), OPT()["bots"]["rust.helper"].get("grants", []) + [GR("hail.stop", to=["rust.builder"])])
r = opt(STOPS); say(r, "n1", HE, [PLANNER], marker="STOP", to="rust.builder", keys=STOPK); say(r, "n2", HE, marker="STOP", to="rust.builder", keys=STOPK)
opens(r, "m0", M, mname="lane", team="rust", by=[ROOT])
say(r, "n0", M, [ROOT], marker="START", to="rust.builder", keys=[("bot", "rust.builder"), ("session", "sess-9"), ("waiting", "Lane 4 waits for a builder.")], matter="m0", after=["m0"])
say(r, "n3", HE, [PLANNER], marker="FORCED END", to="rust.builder", keys=[("bot", "rust.builder"), ("session", "sess-9")])
c2("stop-vouched-for-by-the-filer", r, RC,
   "A bot without a key, whose team names a filer and which holds a grant to stop the builder, sends a STOP, and a FORCED END of a session of "
   "the builder that the owner started, each signed by the filer: each stands, vouched for. The set "
   "always-covered asks a signature, not the sender's own; only a verdict is signed directly. Without a block the STOP is void.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER), "n2": SIGN, "m0": SG(M, ROOT), "n0": SG(M, ROOT), "n3": VO("rust.planner", PLANNER)}, fact="covered")
r = orgm(); say(r, "n1", M, marker="AWAY", to="org.coordinator"); say(r, "n2", M, marker="STOP", to="rust.helper", keys=STOPK)
say(r, "q1", HE, marker="QUESTION", to="owner", ask="May I push lane 4?", keys=ASKED); say(r, "n3", HE, marker="EXPIRE", to="owner", re=("q1",), after=["q1"])
c2("controls-where-no-root-keys-are-named", r, "define.covered",
   "An organisation's record that names no root keys: nothing in it is signed, and the owner's AWAY and STOP and a bot's EXPIRE stand unsigned "
   "like every hail. The EXPIRE is of the bot's own ask to the owner, whose time has passed.", {"g0": ST, "n1": UN, "n2": UN, "q1": UN, "n3": UN})

# ---------------------------------------------------------------------------------------------
# A hail to everybody, and who else is shown a hail: neither asks anything of replay
# ---------------------------------------------------------------------------------------------
r = orgm(); say(r, "n1", PL, marker="QUESTION", ask="Is lane 4 built?", to="rust.helper", keys=[("copy", "owner, sales, person.zoe, docs.lead")])
say(r, "n2", PL, keys=[("copy", "all")]); say(r, "n3", HE, to="all")
c2("copy-asks-nothing-of-replay", r, "define.copy-asks-nothing",
   "A question to a bot names in copy the owner, a team the record does not have, a person it does not list and a bot of another team. Replay "
   "asks none of it: the hail stands as it would without the key. So does a hail that everybody is shown, and a hail to everybody.",
   {"g0": ST, "n1": UN, "n2": UN, "n3": UN})
r = scoped(); of(r, "n1", CAROL, "m1", to="all", after=["g1"]); say(r, "n2", CAROL, to="all", after=["g1"])
say(r, "n3", CAROL, to=AN, keys=[("copy", "all")], matter="m1", after=["g1", "m1"]); say(r, "n4", CAROL, to=AN, keys=[("copy", "all")], after=["g1"])
cm("collaborator-hail-to-all-is-held-to-the-list", r, RM,
   "A collaborator who is held to one matter sends a hail to everybody. Of the listed matter it stands; of no matter it is void, as any hail of "
   "theirs is. A copy to everybody changes neither: of the listed matter the hail stands, of no matter it is void.",
   {"g0": ST, "m1": UN, "m2": UN, "g1": ST, "n1": UN, "n2": MSCOPE, "n3": UN, "n4": MSCOPE}, head="g1", matters=[mat("m1"), mat("m2")],
   fact="collaborator-scope")

# ---------------------------------------------------------------------------------------------
# An ask for a decision, and who decides it
# ---------------------------------------------------------------------------------------------
RD = "rule.decision"
DASK, DWHO, DCLOSED, DFIT, DTIE = "h-decision-ask", "h-decider", "h-decision-closed", "h-decision-fit", "h-close-tie"
RX, RCL = "rule.expire", "rule.claim"
XCLOSED, XMAY, CSPENT, CWHO = "h-expire-closed", "h-expire", "h-claim-spent", "h-claim"
EARLY = "2026-12-09T10:00:00Z"                                       # a decide-by that every hail of a case is written after
LATER_T = "later 2026-12-11T09:00:00Z"
CHD = ("The roster answered who may decide at a gate, off a grant of tracker.answer and a Board. hail/2 has neither: the owners decide, a member "
       "decides what they have taken up, and all of it is hails in the record.")


def ask(r, name, frm, to="owner", kind="decide", options=("a", "b"), due="2026-12-12T10:00:00Z", raised=None, team=None, **kw):
    """An ask for a decision: a QUESTION with the keys of one. due: its decide-by. raised: the bot it was relayed for. team: its for-team."""
    keys = ([("for-team", team)] if team else []) + [("kind", kind), ("why", "Two lanes wait for one builder."), ("clarify", "rust.planner")]
    keys += [("raised-by", raised)] if raised else []
    keys += [("decide-by", due)]
    keys += [("option-" + o, "Lane %s first." % o.upper()) for o in options]
    return say(r, name, frm, marker="QUESTION", to=to, ask="Which lane comes first?", keys=keys, **kw)


def dec(r, name, frm, of_ask, answer, to="rust.planner", scope=None, **kw):
    """A DECISION of an ask; to: the sender of the ask."""
    body = ["The window is closed."] if answer in ("no", "words") else []      # define.decision-reason: a no and words carry their reason
    kw.setdefault("after", [of_ask] if of_ask in r.hails else ["g0"])
    return r.hail(name, "DECISION", frm, body, re=(of_ask,), keys=[("answer", answer)] + ([("scope", scope)] if scope else []), folder="hails", to=to, **kw)


def expire(r, name, frm, target, to="owner", **kw):
    kw.setdefault("after", [target] if target in r.hails else ["g0"])
    return r.hail(name, "EXPIRE", frm, ["Nobody acted in time."], re=(target,), folder="hails", to=to, **kw)


def wilco(r, name, frm, target, to=M, **kw):
    kw.setdefault("after", [target])
    return r.hail(name, "WILCO", frm, ["I act on it."], re=(target,), folder="hails", to=to, **kw)


def ca(name, r, rule, about, results, asks, head="g0", **kw):
    case(name, r, rule, about, head=head, results=results, every=True, asks=asks, **kw)


r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A")
ca("decision-of-an-owner-closes-the-ask", r, RD,
   "A lead asks the owner which of two lanes comes first. The owner takes option A: the ask is closed, and that decision is in force.",
   {"g0": ST, "q1": UN, "d1": UN}, [("q1", "closed", "d1")], carries=["deciders/025-owner-no-scope", "deciders/029-cross-domain-owner"], changed=CHD)
r = orgm(); ask(r, "q1", PL); ask(r, "q2", PL, kind="allow-once", options=()); dec(r, "d1", M, "q1", LATER_T); dec(r, "d2", M, "q1", "talk", after=["d1"])
dec(r, "d3", M, "q1", "words", after=["d2"]); dec(r, "d4", M, "q2", "no")
ca("decision-that-keeps-the-ask-open", r, "define.decision-does",
   "The owner answers later, with a time, and then talk: each stands, and the ask stays open; neither names the other, for neither is in force. "
   "Then the owner answers words: that closes the ask. The owner's no closes the second ask.",
   {"g0": ST, "q1": UN, "q2": UN, "d1": UN, "d2": UN, "d3": UN, "d4": UN}, [("q1", "closed", "d3"), ("q2", "closed", "d4")])
r = orgm(); ask(r, "q1", PL); say(r, "q2", PL, marker="QUESTION", to="rust.helper", ask="Is lane 4 built?"); say(r, "n1", PL)
dec(r, "d1", M, "q2", "yes"); dec(r, "d2", M, "n1", "yes"); dec(r, "d3", M, NOMATTER, "yes")
ca("decision-that-names-no-ask", r, RD,
   "The owner's DECISION names a question that one bot put to another: that is no ask for a decision, and the DECISION is void. So is one "
   "that names a plain hail, and one that names nothing of the record. The ask to the owner is open.",
   {"g0": ST, "q1": UN, "q2": UN, "n1": UN, "d1": DASK, "d2": DASK, "d3": DASK}, [("q1", "open", None)], fact="decision-names-ask")
r = orgm(); ask(r, "q1", PL); ask(r, "q2", PL, to=A, kind="allow-once", options=()); dec(r, "d1", M, "q1", "option B"); dec(r, "d2", M, "q2", "yes")
ca("question-to-one-person-is-an-ask", r, "define.ask-for-a-decision",
   "Two asks for a decision: a question to the word owner, and a question to one person that carries kind. In an organisation's record an "
   "owner decides both.", {"g0": ST, "q1": UN, "q2": UN, "d1": UN, "d2": UN}, [("q1", "closed", "d1"), ("q2", "closed", "d2")])
r = orgm(); ask(r, "q1", PL); ask(r, "q2", PL, to=A, kind="allow-once", options=()); dec(r, "d1", A, "q1", "option A"); dec(r, "d2", A, "q2", "yes")
dec(r, "d3", M, "q2", "yes")
ca("decision-of-nobody-who-decides", r, RD,
   "A member who is no owner answers the ask to the owner with a DECISION: void, for in an organisation's record the owners decide. The same "
   "member is asked by name, and decides: void too. The owner decides that ask.",
   {"g0": ST, "q1": UN, "q2": UN, "d1": DWHO, "d2": DWHO, "d3": UN}, [("q1", "open", None), ("q2", "closed", "d3")], fact="decision-decider")
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A"); dec(r, "d2", M, "q1", "option B", after=["d1"])
dec(r, "d3", M, "q1", "option B", sup="d1", after=["d1"]); dec(r, "d4", M, "q1", "option A", sup="d1", after=["d3"])
dec(r, "d5", M, "q1", "talk", sup="d3", after=["d3"]); dec(r, "d6", M, "q1", "option A", sup="d3", after=["d5"])
ca("second-decision-names-the-first", r, RD,
   "The owner takes option A. A second decision that takes option B and names nothing is void: the ask is closed. One that names the first in "
   "supersedes stands, and is the decision in force. One that names the first again is void, for the first is in force no more. Then the owner "
   "says talk and names the decision in force: the ask is open again, with no decision. A decision that still names the one taken back is void.",
   {"g0": ST, "q1": UN, "d1": UN, "d2": DCLOSED, "d3": UN, "d4": DCLOSED, "d5": UN, "d6": DCLOSED}, [("q1", "open", None)], fact="decision-open",
   carries=["deciders/026-second-answer-decider", "deciders/027-second-answer-owner"], changed=CHD)
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A"); dec(r, "d2", M, "q1", "option B", commit=len(r.commits) - 1)
dec(r, "d3", M, "q1", LATER_T, commit=len(r.commits) - 1); dec(r, "d4", M, "q1", "option B", after=["q1"])
ca("two-decisions-in-one-commit", r, RD,
   "One commit brings three decisions of one ask: one for each option, and one that says later. None names another in after, so they are "
   "of one turn, and each would change the ask: all three are in a tie, the one that says later too, and none stands. A decision in the "
   "next commit finds the ask open and closes it.",
   {"g0": ST, "q1": UN, "d1": (DTIE, "d2"), "d2": (DTIE, "d1"), "d3": (DTIE, "d1"), "d4": UN}, [("q1", "closed", "d4")], fact="decision-no-tie")
r = orgm(); ask(r, "q1", PL, kind="allow-once", options=()); ask(r, "q2", PL); dec(r, "d1", M, "q1", "option A")
dec(r, "d2", M, "q1", "yes", scope="standing"); dec(r, "d3", M, "q1", "yes", to="rust.helper"); dec(r, "d4", M, "q1", "yes", scope="once")
dec(r, "d5", M, "q2", "option C"); dec(r, "d6", M, "q2", "option B", scope="standing")
ca("decision-fits-its-ask", r, RD,
   "An ask to be allowed once carries no options. A decision that takes an option of it is void, and so is a standing one: only a choice "
   "between options makes a standing rule. A decision that is to another bot than the one that asked is void. A plain yes, once, stands. "
   "The second ask carries options a and b: option C is void; option B as a standing rule stands.",
   {"g0": ST, "q1": UN, "q2": UN, "d1": DFIT, "d2": DFIT, "d3": DFIT, "d4": UN, "d5": DFIT, "d6": UN},
   [("q1", "closed", "d4"), ("q2", "closed", "d6")], fact="decision-fits")
CH2 = cut(cut(C(), ("people", "carol", "matters")), ("people", "carol", "ends"))
r = Rec(); r.gov("g0", CH2, frm=AN); ask(r, "q1", PL, to=BOB, kind="allow-once", options=()); ask(r, "q2", PL, to=AN, kind="allow-once", options=())
dec(r, "d1", AN, "q1", "yes"); dec(r, "d2", BOB, "q1", "yes"); dec(r, "d3", AN, "q2", "yes"); dec(r, "d4", BOB, "q2", "yes")
ca("decision-in-a-channel", r, "define.decider",
   "A channel. A member's bot asks the member, and asks the host. The host does not decide the ask to the member: void. The member decides it. "
   "The ask to the host comes from a bot that does not answer to the host: nobody decides it, the host's decision is void, and the member's "
   "too, for the ask is not to the member.", {"g0": ST, "q1": UN, "q2": UN, "d1": DWHO, "d2": UN, "d3": DWHO, "d4": DWHO},
   [("q1", "closed", "d2"), ("q2", "open", None)])
OWN2K = put(O(), ("people", "alex", "role"), "owner")
OWN2R = put(put(OWN2K, ("people", "alex", "first-key"), dict(mb.FIRST, id="alex-2", public=ALEXN.pub)), ("revoked-keys", "alex-1"),
            {"public": ALEX.pub, "holder": "person.alex", "cut": []})
r = Rec(); r.gov("g0", OWN2K, by=BOTH); ask(r, "q1", PL, by=[PLANNER]); dec(r, "d1", A, "q1", "option A", by=[(ALEX, DEC)])
dec(r, "x1", A, "q1", "option B", by=[(ALEX, DEC)], after=["d1"]); r.gov("g1", OWN2R, sup="g0", after=["g0"], by=[ROOT])
dec(r, "d2", A, "q1", "option B", by=[(ALEXN, DEC)], after=["g1", "q1"])
ca("decision-falls-with-its-key", r, "define.asks-there",
   "A second owner closes an ask with a decision signed by their first key. A second decision that names nothing is void: the ask is closed. "
   "Then that first key is revoked, and the decision falls: the ask is open again from there. The decision that was void stays void. The "
   "owner decides anew with the new key, naming nothing, for no decision is in force: that stands and closes the ask.",
   {"g0": ST, "q1": SG("rust.planner", PLANNER), "d1": (REVOKED, "g1"), "x1": DCLOSED, "g1": ST, "d2": SG(A, ALEXN)}, [("q1", "closed", "d2")], head="g1")

# ---------------------------------------------------------------------------------------------
# An ask expires; a decision is used once, or lapses
# ---------------------------------------------------------------------------------------------
r = orgm(); ask(r, "q1", PL, due="2026-12-09T10:04:30Z"); expire(r, "x1", PL, "q1"); expire(r, "x2", HE, "q1"); expire(r, "x3", HE, "q1")
expire(r, "x4", PL, "q1"); dec(r, "d1", M, "q1", "option A"); expire(r, "x5", M, "q1")
ca("ask-expires", r, RX,
   "The ask gives a time by which it is to be decided. Its sender files an EXPIRE that is written before that time: void. A bot that has no part "
   "in the ask files one, before the time and after it: void both. Then the sender files one that is written after the time: the ask has "
   "expired. The owner's decision comes too late and is void, and a second EXPIRE finds nothing open.",
   {"g0": ST, "q1": UN, "x1": XMAY, "x2": XMAY, "x3": XMAY, "x4": UN, "d1": DCLOSED, "x5": XCLOSED}, [("q1", "expired", None)], fact="expire-may")
r = orgm(); ask(r, "q1", PL, due=EARLY); ask(r, "q2", CO, due=EARLY, raised="rust.planner"); ask(r, "q3", PL, to=A, kind="allow-once", options=(), due=EARLY)
ask(r, "q4", PL, due=EARLY); expire(r, "x1", M, "q1"); expire(r, "x2", PL, "q2"); expire(r, "x3", A, "q3", to="rust.planner"); expire(r, "x4", PL, "q4")
ca("ask-expired-by-its-parties", r, "define.expire-may",
   "Four asks whose time has passed. An owner expires the first. The second was relayed by the organisation's principal for a lead: the lead "
   "expires it. The third is to a member by name: the member expires it. The sender expires the fourth.",
   {"g0": ST, "q1": UN, "q2": UN, "q3": UN, "q4": UN, "x1": UN, "x2": UN, "x3": UN, "x4": UN},
   [("q1", "expired", None), ("q2", "expired", None), ("q3", "expired", None), ("q4", "expired", None)])
r = Rec(); r.gov("g0", CH2, frm=AN); ask(r, "q1", PL, to=BOB, kind="allow-once", options=(), due=EARLY); expire(r, "x1", CAROL, "q1", to=BOB)
expire(r, "x2", AN, "q1", to=BOB)
ca("ask-of-a-channel-expired-by-the-host", r, RX,
   "A channel. A collaborator has no part in an ask of a member's bot to the member: their EXPIRE is void. The host may expire any ask of the "
   "channel.", {"g0": ST, "q1": UN, "x1": XMAY, "x2": UN}, [("q1", "expired", None)], fact="expire-may")
r = orgm(); ask(r, "q1", PL); say(r, "n1", PL); dec(r, "d1", M, "q1", "option A"); expire(r, "x1", PL, "q1"); expire(r, "x2", PL, "n1")
expire(r, "x3", PL, NOMATTER)
ca("expire-of-what-cannot-expire", r, RX,
   "The ask is decided: an EXPIRE of it is void. So is one that names a plain hail, and one that names nothing of the record.",
   {"g0": ST, "q1": UN, "n1": UN, "d1": UN, "x1": XCLOSED, "x2": XCLOSED, "x3": XCLOSED}, [("q1", "closed", "d1")], fact="expire-open")
r = orgm(); ask(r, "q1", PL, kind="allow-once", options=()); dec(r, "d1", M, "q1", "yes"); expire(r, "x1", PL, "d1", to=M); expire(r, "x2", M, "d1", to="rust.planner")
wilco(r, "w1", PL, "d1"); expire(r, "x3", M, "d1", to="rust.planner")
ca("decision-lapses-unused", r, "define.expires",
   "The owner allows a thing once, and the bot does not act. No bot ends a decision: the bot's EXPIRE of it is void. The owner's stands, and the "
   "decision has lapsed: the bot's claim comes too late and is void, and a second EXPIRE finds nothing to end.",
   {"g0": ST, "q1": UN, "d1": UN, "x1": XMAY, "x2": UN, "w1": CSPENT, "x3": XCLOSED}, [("q1", "closed", "d1", "lapsed")])
r = orgm(); ask(r, "q1", PL, kind="allow-once", options=()); dec(r, "d1", M, "q1", "yes"); wilco(r, "w1", HE, "d1"); wilco(r, "w2", PL, "d1")
ca("decision-claimed-by-the-one-it-is-to", r, RCL,
   "The owner allows a thing once. Another bot of the team claims the decision with a WILCO: void, for the decision is to the bot that asked. "
   "That bot's WILCO claims it.", {"g0": ST, "q1": UN, "d1": UN, "w1": CWHO, "w2": UN}, [("q1", "closed", "d1", "w2")], fact="claim-by")
r = orgm(); ask(r, "q1", PL, kind="allow-once", options=()); ask(r, "q2", PL, kind="allow-once", options=()); ask(r, "q3", PL, kind="allow-once", options=())
dec(r, "d1", M, "q1", "yes"); wilco(r, "w1", PL, "d1"); wilco(r, "w2", PL, "d1", after=["w1"]); expire(r, "x1", M, "d1", to="rust.planner")
dec(r, "d2", M, "q2", "no"); wilco(r, "w3", PL, "d2"); dec(r, "d3", M, "q3", "yes"); dec(r, "d4", M, "q3", "talk", sup="d3", after=["d3"])
wilco(r, "w4", PL, "d3", after=["d4"])
ca("claim-of-a-decision-that-is-spent", r, RCL,
   "A decision is used once: the second WILCO that claims it is void, and it can lapse no more. A decision that says no allows nothing to "
   "claim. A decision that its owner took back is in force no more, and a claim of it is void.",
   {"g0": ST, "q1": UN, "q2": UN, "q3": UN, "d1": UN, "w1": UN, "w2": CSPENT, "x1": XCLOSED, "d2": UN, "w3": CSPENT, "d3": UN, "d4": UN, "w4": CSPENT},
   [("q1", "closed", "d1", "w1"), ("q2", "closed", "d2"), ("q3", "open", None)], fact="claim-open")
r = orgm(); ask(r, "q1", PL, kind="allow-once", options=()); dec(r, "d1", M, "q1", "yes"); wilco(r, "w1", PL, "d1")
expire(r, "x1", M, "d1", to="rust.planner", commit=len(r.commits) - 1); wilco(r, "w2", PL, "d1")
ca("claim-and-expire-in-one-commit", r, RCL,
   "One commit brings the bot's claim of a decision and the owner's EXPIRE of it. Each would use the decision up: neither stands. The bot's "
   "claim in the next commit stands.", {"g0": ST, "q1": UN, "d1": UN, "w1": (DTIE, "x1"), "x1": (DTIE, "w1"), "w2": UN},
   [("q1", "closed", "d1", "w2")], fact="claim-no-tie")
r = orgm(); ask(r, "q1", PL, due=EARLY); dec(r, "d1", M, "q1", "option A"); expire(r, "x1", PL, "q1", commit=len(r.commits) - 1); expire(r, "x2", PL, "q1")
ca("decision-and-expire-in-one-commit", r, RX,
   "One commit brings the owner's decision of an ask and the sender's EXPIRE of it, after its time. Each would close the ask: neither stands, "
   "and the ask is open. The sender's EXPIRE in the next commit closes it.",
   {"g0": ST, "q1": UN, "d1": (DTIE, "x1"), "x1": (DTIE, "d1"), "x2": UN}, [("q1", "expired", None)], fact="expire-no-tie")
r = orgm(); ask(r, "q1", PL, due=EARLY); expire(r, "x1", PL, "q1"); expire(r, "x2", M, "q1", commit=len(r.commits) - 1)
dec(r, "d1", M, "q1", LATER_T, commit=len(r.commits) - 1); dec(r, "d2", M, "q1", "option B")
ca("two-expires-in-one-commit", r, "define.close-tie",
   "One commit brings two EXPIREs of one ask, the sender's and an owner's, and a decision that says later. The three are of one turn and "
   "each would change the ask: a tie of three, and none stands. The ask is open, and the owner decides it in the next commit.",
   {"g0": ST, "q1": UN, "x1": (DTIE, "x2"), "x2": (DTIE, "x1"), "d1": (DTIE, "x1"), "d2": UN}, [("q1", "closed", "d2")])
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A", scope="standing"); wilco(r, "w1", PL, "d1"); wilco(r, "w2", HE, "d1")
expire(r, "x1", M, "d1", to="rust.planner")
ca("standing-decision-is-used-again", r, "define.claim",
   "The owner makes option A a standing rule. A WILCO that names it claims nothing and stands as any receipt, from the bot that asked and from "
   "another. A standing decision does not lapse: the EXPIRE of it is void.",
   {"g0": ST, "q1": UN, "d1": UN, "w1": UN, "w2": UN, "x1": XCLOSED}, [("q1", "closed", "d1")])

# ---------------------------------------------------------------------------------------------
# STOP: who may stop a bot, and how long a stop is in force
# ---------------------------------------------------------------------------------------------
RS, RP, RW = "rule.stop", "rule.presence", "rule.withdrawal"
NOSTOP, PRES, WD = "h-stop", "h-presence", "h-withdrawal"


def stop(r, name, frm, to, **kw):
    return say(r, name, frm, marker="STOP", to=to, keys=[("subject", "lane-4")], **kw)


def cx(name, r, rule, about, results, head="g0", **kw):
    case(name, r, rule, about, head=head, results=results, every=True, **kw)


r = orgm(MO(rust_planner=[GR("hail.stop", to=["rust.*"])])); stop(r, "t1", M, "rust.builder"); stop(r, "t2", PL, "rust.helper"); stop(r, "t3", HE, "rust.planner")
stop(r, "t4", PL, "docs.lead"); stop(r, "t5", PL, A); stop(r, "t6", A, "rust.helper"); stop(r, "t7", PL, "rust.helper, rust.builder"); stop(r, "t8", M, A)
cx("stop-by-role-and-by-grant", r, RS,
   "An owner stops any bot. A lead holds hail.stop for every bot of its team: it stops one of them, and two of them with one hail. A bot "
   "without the grant stops nobody. The lead's grant does not reach a bot of another team, and no grant reaches a person. A member without the "
   "grant stops nobody. Nobody stops a person, an owner neither: a STOP is to bots.",
   {"g0": ST, "t1": UN, "t2": UN, "t3": NOSTOP, "t4": NOSTOP, "t5": NOSTOP, "t6": NOSTOP, "t7": UN, "t8": NOSTOP},
   stops=["t1", "t2", "t7"], fact="stop-act")
PAT = put(MO(org_coordinator=[GR("hail.stop", to=["*.helper", "rust.builder-*"])]), ("bots", "rust.builder-2"), {"answered-by": "rust", "kind": "builder"})
r = orgm(PAT); stop(r, "t1", CO, "rust.helper"); stop(r, "t2", CO, "rust.builder-2"); stop(r, "t3", CO, "rust.builder"); stop(r, "t4", CO, "docs.lead")
cx("stop-by-a-pattern", r, "define.grant-reach",
   "The organisation's principal holds hail.stop for every bot named helper, and for every bot of the team rust whose name begins with "
   "builder and a hyphen. It stops rust.helper and rust.builder-2. The bot rust.builder fits neither pattern, and a lead of another team "
   "neither.", {"g0": ST, "t1": UN, "t2": UN, "t3": NOSTOP, "t4": NOSTOP}, stops=["t1", "t2"])
CH3 = put(CH2, ("bots", "ana.helper"), {"answered-by": "person.ana"})
r = Rec(); r.gov("g0", CH3, frm=AN); stop(r, "t1", BOB, "rust.planner"); stop(r, "t2", AN, "rust.planner"); stop(r, "t3", PL, "ana.helper")
stop(r, "t4", AN, "ana.helper")
cx("stop-in-a-channel", r, "define.holds-stop",
   "A channel. A member stops the bot that answers to them. The host does not stop it: it is another person's bot, and no grant says so. That "
   "bot does not stop the host's bot. The host stops their own.", {"g0": ST, "t1": UN, "t2": NOSTOP, "t3": NOSTOP, "t4": UN},
   stops=["t1", "t4"])
r = orgm(); opens(r, "m1", M, team="rust")
r.gov("g1", MO(rust_planner=[GR("hail.stop", to=["rust.*"], until=r.ref("m1"))]), sup="g0", after=["g0", "m1"]); stop(r, "t1", PL, "rust.helper", after=["g1"])
of(r, "n1", M, "m1", status="closed", after=["g1"]); stop(r, "t2", PL, "rust.helper", after=["n1"])
cx("stop-by-a-grant-that-ended", r, RS,
   "The lead holds hail.stop until a matter is closed. While it is open the lead's STOP stands. The owner closes the matter: the grant is "
   "not in force, and the lead's next STOP is void. The first stays in force.",
   {"g0": ST, "m1": UN, "g1": ST, "t1": UN, "n1": UN, "t2": ENDED}, head="g1", stops=["t1"], fact="stop-act-in-force")
r = orgm(MO(rust_planner=[GR("hail.stop", to=["rust.*"])])); stop(r, "t1", PL, "rust.helper"); say(r, "n1", PL, sup="t1", after=["t1"])
stop(r, "t2", PL, "rust.builder"); ask(r, "q1", BU, kind="allow-once", options=(), re=("t2",), after=["t2"]); dec(r, "d1", M, "q1", "yes", to="rust.builder")
stop(r, "t3", PL, "rust.helper"); stop(r, "t4", PL, "rust.builder"); ask(r, "q2", BU, kind="allow-once", options=(), re=("t4",), after=["t4"])
dec(r, "d2", M, "q2", "no", to="rust.builder"); stop(r, "t5", PL, "rust.builder"); ask(r, "q3", BU, re=("t5",), after=["t5"])
dec(r, "d3", M, "q3", "yes", to="rust.builder")
cx("stop-lifted", r, "define.stop-does",
   "The lead stops a bot and then withdraws the STOP with a hail that names it in supersedes: it is in force no more. The lead stops the "
   "builder; the builder asks the owner to be allowed once, naming the STOP, and the owner says yes: that STOP is lifted. A third STOP that "
   "nobody withdraws stays in force, and so does a fourth to which the owner says no, and a fifth that an ask of another kind names, "
   "whatever the owner answers to it.",
   {"g0": ST, "t1": UN, "n1": UN, "t2": UN, "q1": UN, "d1": UN, "t3": UN, "t4": UN, "q2": UN, "d2": UN, "t5": UN, "q3": UN, "d3": UN},
   stops=["t3", "t4", "t5"], asks=[("q1", "closed", "d1"), ("q2", "closed", "d2"), ("q3", "closed", "d3")])

# ---------------------------------------------------------------------------------------------
# AWAY and BACK; a hail withdrawn by its sender
# ---------------------------------------------------------------------------------------------
r = orgm(); say(r, "a1", M, marker="AWAY", to="org.coordinator"); say(r, "b1", A, marker="BACK", to="org.coordinator", after=["a1"])
say(r, "a2", M, marker="BACK", to="rust.planner", after=["a1"])
cx("principal-away", r, RP,
   "An owner says that the organisation's principal is away. A member's BACK is void: only an owner says it. An owner's BACK to a lead is "
   "void: the hail is to the principal it speaks of. The principal is away.", {"g0": ST, "a1": UN, "b1": PRES, "a2": PRES}, away=True,
   fact="presence-may")
r = orgm(); say(r, "a1", M, marker="AWAY", to="org.coordinator"); say(r, "b1", M, marker="BACK", to="org.coordinator", after=["a1"])
cx("principal-back", r, "define.presence",
   "An owner says that the organisation's principal is away, and then that it is back. The last of the two counts: it is there.",
   {"g0": ST, "a1": UN, "b1": UN}, away=False)
r = Rec(); r.gov("g0", P()); say(r, "a1", M, marker="AWAY", to="morgan.helper")
cx("away-where-no-organisation-is", r, RP,
   "A personal record has no organisation's team and no principal to be away: the owner's AWAY is void.", {"g0": ST, "a1": PRES}, away=False,
   fact="presence-may")
r = orgm(); say(r, "n1", PL); say(r, "n3", HE, sup="n1", after=["n1"]); say(r, "n2", PL, sup="n1", after=["n1"]); say(r, "n4", PL, sup="n1", after=["n2"])
ask(r, "q1", PL); ask(r, "q2", PL, sup="q1", after=["q1"]); dec(r, "d1", M, "q1", "option A"); dec(r, "d2", M, "q2", "option A")
say(r, "n5", PL, sup="d2", after=["d2"]); say(r, "n6", PL, sup=NOMATTER); say(r, "n7", M, sup="d2", after=["d2"])
cx("withdrawal-by-its-sender", r, RW,
   "Another bot cannot withdraw a bot's hail. The bot withdraws it itself, with a hail that names it in supersedes, and nobody withdraws it twice. The "
   "bot asks the owner and then puts the ask anew, naming the first: the first is withdrawn, and the owner's decision of it is void; the "
   "owner decides the second. Nobody withdraws a decision so, its own sender neither, and nothing is withdrawn that is not there.",
   {"g0": ST, "n1": UN, "n3": WD, "n2": UN, "n4": WD, "q1": UN, "q2": UN, "d1": DCLOSED, "d2": UN, "n5": WD, "n6": WD, "n7": WD},
   asks=[("q1", "withdrawn", None), ("q2", "closed", "d2")], fact="withdraws-own")
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A"); say(r, "n1", PL, sup="q1", after=["q1"], commit=len(r.commits) - 1)
dec(r, "d2", M, "q1", "option A", after=["q1"])
cx("withdrawal-and-decision-in-one-commit", r, RW,
   "One commit brings the owner's decision of an ask and a hail of the asker that withdraws the ask. Each would close it: neither stands. "
   "The owner's decision in the next commit closes it.", {"g0": ST, "q1": UN, "d1": (DTIE, "n1"), "n1": (DTIE, "d1"), "d2": UN},
   asks=[("q1", "closed", "d2")], fact="withdrawal-no-tie")
r = orgm(); say(r, "n1", PL, marker="REQUEST", ask="Build lane 4."); say(r, "n2", PL, marker="REQUEST", ask="Build lane 5.", sup="n1", after=["n1"])
stop(r, "t1", M, "rust.helper"); stop(r, "t2", M, "rust.helper, rust.builder", sup="t1", after=["t1"])
cx("withdrawal", r, "define.withdrawal",
   "A request is withdrawn by a second request of its sender that names it. A STOP is withdrawn by a second STOP of its sender: the second "
   "is in force, the first no more.", {"g0": ST, "n1": UN, "n2": UN, "t1": UN, "t2": UN}, asks=[], stops=["t2"])

# ---------------------------------------------------------------------------------------------
# A member takes an ask up, and hands it back
# ---------------------------------------------------------------------------------------------
RT = "rule.take-up"
TUP, TCLOSED = "h-take-up", "h-take-up-closed"
ZOE = "person.zoe"
TWO = put(put(MO(), ("people", "zoe"), {"role": "member", "teams": ["rust", "docs"]}), ("people", "alex", "seen-by"), ["zoe"])   # zoe oversees alex


def take(r, name, frm, of_ask, key="take-up", **kw):
    kw.setdefault("after", [of_ask] if of_ask in r.hails else ["g0"])
    return say(r, name, frm, keys=[(key, r.ref(of_ask) if of_ask in r.hails else of_ask)], **kw)


r = orgm(); ask(r, "q1", PL); take(r, "u1", A, "q1"); dec(r, "d1", A, "q1", "option A", after=["u1"])
ca("ask-taken-up-by-a-member", r, RT,
   "A lead of the team rust asks the owner. A member whose teams hold rust takes the ask up, and decides it: the decision stands and closes "
   "the ask.", {"g0": ST, "q1": UN, "u1": UN, "d1": UN}, [("q1", "closed", "d1", A)], carries=["deciders/023-team-decider-decides"], changed=CHD)
r = orgm(TWO); ask(r, "q1", DLD); ask(r, "q2", A, team="rust"); take(r, "u1", A, "q1"); take(r, "u2", M, "q1"); take(r, "u3", PL, "q1")
dec(r, "d1", A, "q1", "option A", to="docs.lead", after=["u1"]); take(r, "u4", A, "q2"); take(r, "u5", ZOE, "q2"); take(r, "u6", ZOE, "q1", after=["u5"])
ca("take-up-outside-the-teams", r, RT,
   "A lead of the team docs asks the owner. A member of the team rust alone cannot take the ask up, and a take-up that is void gives no part "
   "in the ask: that member's decision is void. An owner does not take up: an owner decides. A bot takes nothing up. A member asks the owner "
   "for their team: they cannot take their own ask up, for nobody oversees themselves; the member who oversees them can. That member's teams "
   "hold docs too, and they take the first ask up as well.",
   {"g0": ST, "q1": UN, "q2": UN, "u1": TUP, "u2": TUP, "u3": TUP, "d1": DWHO, "u4": TUP, "u5": UN, "u6": UN},
   [("q1", "open", None, ZOE), ("q2", "open", None, ZOE)], fact="take-up-scope",
   carries=["deciders/024-wider-decider-decides", "deciders/034-take-up-outside-grant", "deciders/035-unreadable-takeups-m1"],
   changed="The roster answered who may decide at a gate, off a grant and a Board, and could meet a take-up it could not read. In hail/2 a record "
           "is read whole or not at all; a take-up that is void takes nothing up, and all of it is hails in the record.")
r = orgm(TWO); ask(r, "q1", PL); take(r, "u1", A, "q1"); dec(r, "d1", ZOE, "q1", "option A", after=["u1"]); take(r, "u2", ZOE, "q1", after=["u1"])
dec(r, "d2", A, "q1", "option B", after=["u1"])
ca("taken-up-ask-is-decided-by-its-taker", r, RD,
   "Two members are over the team rust. One takes the ask up. The other's decision is void, and so is their take-up: the ask is in the first "
   "member's hands. The first decides it.", {"g0": ST, "q1": UN, "u1": UN, "d1": DWHO, "u2": TCLOSED, "d2": UN}, [("q1", "closed", "d2", A)],
   fact="decision-decider", carries=["deciders/030-taken-up-answer-m1", "deciders/031-taken-up-answer-m2"], changed=CHD)
r = orgm(TWO); ask(r, "q1", PL); take(r, "u1", A, "q1"); take(r, "b1", A, "q1", key="hand-back", after=["u1"]); dec(r, "d1", A, "q1", "option A", after=["b1"])
take(r, "u2", ZOE, "q1", after=["b1"]); take(r, "b2", A, "q1", key="hand-back", after=["u2"]); dec(r, "d2", M, "q1", "option B", after=["u2"])
ca("ask-handed-back", r, "define.taken-up",
   "A member takes the ask up and hands it back. From there they decide it no more. Another member takes it up; the first cannot hand back "
   "what is not in their hands. An owner decides the ask all the same: an owner always may, and with that the ask is in nobody's hands.",
   {"g0": ST, "q1": UN, "u1": UN, "b1": UN, "d1": DWHO, "u2": UN, "b2": TCLOSED, "d2": UN}, [("q1", "closed", "d2")],
   carries=["deciders/032-handed-back", "deciders/036-unreadable-takeups-o1"], changed=CHD)
r = orgm(); ask(r, "q1", PL); say(r, "n1", PL); dec(r, "d1", M, "q1", "option A"); take(r, "u1", A, "q1", after=["d1"]); take(r, "u2", A, "n1")
take(r, "b1", A, "q1", key="hand-back", after=["d1"])
ca("take-up-of-an-ask-that-is-closed", r, RT,
   "The owner has decided the ask: a member's take-up of it is void, and so is a hand-back. A take-up that names a plain hail is void.",
   {"g0": ST, "q1": UN, "n1": UN, "d1": UN, "u1": TCLOSED, "u2": TCLOSED, "b1": TCLOSED}, [("q1", "closed", "d1")], fact="take-up-open",
   carries=["deciders/033-take-up-after-answer"], changed=CHD)
AWAYD = put(put(MO(), ("people", "alex", "teams"), ["docs"]), ("people", "alex", "grants"), [])
r = orgm(); ask(r, "q1", PL); take(r, "u1", A, "q1"); r.gov("g1", AWAYD, sup="g0", after=["g0"]); dec(r, "d1", A, "q1", "option A", after=["g1", "q1"])
r.gov("g2", MO(), sup="g1", after=["g1"]); dec(r, "d2", A, "q1", "option A", after=["g2", "q1"])
ca("taker-who-left-the-team", r, "define.decider",
   "A member of the team rust takes an ask of that team up. A governing hail moves the member to another team: their decision is void, for no "
   "team of the ask is among their teams there. A governing hail moves them back: the ask is in their hands still, and their decision stands.",
   {"g0": ST, "q1": UN, "u1": UN, "g1": ST, "d1": DWHO, "g2": ST, "d2": UN}, [("q1", "closed", "d2", A)], head="g2",
   carries=["deciders/037-take-up-expired", "deciders/038-take-up-narrowed-restored", "deciders/039-decider-expired-next",
            "deciders/040-decider-expired-owner"],
   changed="The roster ended a decider's part with the until of a grant. hail/2 has no grant for deciding: a member's part hangs on their teams, "
           "which a governing hail changes, and an owner decides in any case.")
r = orgm(); opens(r, "m1", M, team="rust"); opens(r, "m2", M, team="docs", parent="m1"); opens(r, "m3", M, team="docs", serves=["m1"])
ask(r, "q1", DLD, matter="m2", after=["m2"]); ask(r, "q2", DLD); ask(r, "q3", DLD, matter="m3", after=["m3"])
take(r, "u1", A, "q1"); take(r, "u2", A, "q2"); take(r, "u3", A, "q3")
ca("ask-of-a-matter-under-the-team", r, "define.ask-teams",
   "A lead of the team docs asks the owner, and the ask is of a matter of docs whose parent is a matter of the team rust. A member of rust "
   "is over the parent and so over the ask: the take-up stands. The same lead's ask of no matter is of docs alone, and an ask of a matter "
   "that only serves the matter of rust is too: the member takes neither up.",
   {"g0": ST, "m1": UN, "m2": UN, "m3": UN, "q1": UN, "q2": UN, "q3": UN, "u1": UN, "u2": TUP, "u3": TUP},
   [("q1", "open", None, A), ("q2", "open", None), ("q3", "open", None)])
r = orgm(TWO); ask(r, "q1", PL); take(r, "u1", A, "q1"); take(r, "u2", ZOE, "q1", commit=len(r.commits) - 1); take(r, "u3", ZOE, "q1")
ca("two-take-ups-in-one-commit", r, RT,
   "One commit brings the take-up of one ask by two members. Neither stands. The take-up in the next commit does.",
   {"g0": ST, "q1": UN, "u1": (DTIE, "u2"), "u2": (DTIE, "u1"), "u3": UN}, [("q1", "open", None, ZOE)], fact="take-up-no-tie")

# ---------------------------------------------------------------------------------------------
# What is owed: each one a hail is to owes their own
# ---------------------------------------------------------------------------------------------
RCV = [("receipt", "received")]
TWO_BOTS = "rust.helper, rust.builder"


def answer(r, name, frm, marker, target, to="rust.planner", keys=(), **kw):
    kw.setdefault("after", [target])
    return r.hail(name, marker, frm, ["Noted."], re=(target,), keys=list(keys) + ([("reason", "cant-act")] if marker == "DECLINED" else []), folder="hails",
                  to=to, **kw)


r = orgm(); say(r, "n1", PL, marker="QUESTION", to="rust.helper", ask="Is lane 4 built?"); say(r, "n2", PL, marker="REQUEST", to="rust.helper", ask="Build lane 4.")
stop(r, "n3", M, "rust.helper"); say(r, "n4", PL, marker="WARNING", to="rust.helper", keys=RCV); say(r, "n5", PL, to="rust.helper", keys=RCV)
say(r, "n6", PL, to="rust.helper"); say(r, "n7", PL, to="all"); say(r, "n8", PL, to="rust.helper", keys=[("copy", "rust.builder")]); ask(r, "q1", PL)
cx("what-a-hail-asks", r, "define.owed",
   "A question asks for an answer; a request for a WILCO or a DECLINED; a STOP for a DONE; a warning, and a hail that asks for a receipt, for a "
   "RECEIVED; an ask for a decision for a decision of the owners. A plain hail asks nothing, a hail to everybody asks nothing of anybody, and "
   "nobody who is named in copy owes anything.",
   {"g0": ST, "n1": UN, "n2": UN, "n3": UN, "n4": UN, "n5": UN, "n6": UN, "n7": UN, "n8": UN, "q1": UN}, stops=["n3"], asks=[("q1", "open", None)],
   owed=[("n1", "rust.helper", "answer"), ("n2", "rust.helper", "wilco"), ("n3", "rust.helper", "done"), ("n4", "rust.helper", "received"),
         ("n5", "rust.helper", "received"), ("q1", "owner", "decision")])
r = orgm(); say(r, "n1", PL, marker="REQUEST", to=TWO_BOTS, ask="Build lane 4."); answer(r, "w1", HE, "WILCO", "n1"); answer(r, "x1", BU, "DECLINED", "n1")
say(r, "n2", PL, marker="QUESTION", to=TWO_BOTS, ask="Is lane 4 built?"); answer(r, "a1", HE, "ANSWER", "n2"); answer(r, "a2", DLD, "ANSWER", "n2")
say(r, "n3", PL, marker="REQUEST", to=TWO_BOTS, ask="Build lane 5."); answer(r, "w2", HE, "WILCO", "n3"); answer(r, "y1", HE, "DONE", "n3", after=["w2"])
cx("each-one-owes-their-own", r, "define.owed-closes",
   "A request goes to two bots. One says WILCO and owes the DONE; the other declines and owes nothing. A question goes to the two: one "
   "answers; the other owes the answer still, and the answer of a third bot, which the question was not to, closes nothing and stands. A "
   "second request: the bot that says WILCO and then DONE owes nothing; the other owes its own answer.",
   {"g0": ST, "n1": UN, "w1": UN, "x1": UN, "n2": UN, "a1": UN, "a2": UN, "n3": UN, "w2": UN, "y1": UN},
   owed=[("n1", "rust.helper", "done"), ("n2", "rust.builder", "answer"), ("n3", "rust.builder", "wilco")])
r = orgm(); say(r, "n1", PL, marker="QUESTION", to="rust.helper", ask="Is lane 4 built?", keys=RCV); answer(r, "r1", HE, "RECEIVED", "n1")
say(r, "n2", PL, marker="QUESTION", to="rust.helper", ask="Is lane 5 built?", keys=RCV); answer(r, "a1", HE, "ANSWER", "n2")
say(r, "n3", PL, marker="WARNING", to="owner", keys=RCV); answer(r, "r2", A, "RECEIVED", "n3"); say(r, "n4", PL, marker="WARNING", to="owner", keys=RCV)
answer(r, "r3", M, "RECEIVED", "n4")
cx("receipt-and-answer", r, "define.owed-closes",
   "A question that also asks for a receipt: the RECEIVED closes the receipt, and the answer is owed still. An answer closes both. A warning "
   "to the owner asks the owners for a receipt: a member's RECEIVED closes nothing, an owner's closes it.",
   {"g0": ST, "n1": UN, "r1": UN, "n2": UN, "a1": UN, "n3": UN, "r2": UN, "n4": UN, "r3": UN},
   owed=[("n1", "rust.helper", "answer"), ("n3", "owner", "received")])
DUE = [("due-by", "2026-12-09T10:00:00Z")]
r = orgm(); say(r, "n1", PL, marker="REQUEST", to=TWO_BOTS, ask="Build lane 4.", keys=DUE); answer(r, "y1", HE, "DONE", "n1"); expire(r, "x1", HE, "n1", to="rust.planner")
expire(r, "x2", PL, "n1", to=TWO_BOTS); expire(r, "x3", PL, "n1", to=TWO_BOTS, after=["x2"]); say(r, "n2", PL, marker="REQUEST", to="rust.helper", ask="Build lane 5.")
expire(r, "x4", PL, "n2", to="rust.helper"); say(r, "n3", PL, marker="REQUEST", to="rust.helper", ask="Build lane 6.", keys=[("due-by", "2026-12-12T10:00:00Z")])
expire(r, "x5", PL, "n3", to="rust.helper"); say(r, "n4", PL, marker="REQUEST", to="rust.helper", ask="Build lane 7.", keys=DUE); answer(r, "y2", HE, "DONE", "n4")
expire(r, "x6", M, "n4", to="rust.helper")
cx("request-expires", r, RX,
   "A request with a time by which it is due goes to two bots. One is done; the other is silent. A bot the request was to does not expire it. "
   "Its sender does, after the time: nothing is owed for it any more, and a second EXPIRE finds nothing. A request without that time cannot "
   "expire. One whose time has not come cannot be expired yet. One for which nothing is owed any more cannot expire either.",
   {"g0": ST, "n1": UN, "y1": UN, "x1": XMAY, "x2": UN, "x3": XCLOSED, "n2": UN, "x4": XCLOSED, "n3": UN, "x5": XMAY, "n4": UN, "y2": UN, "x6": XCLOSED},
   asks=[], owed=[("n2", "rust.helper", "wilco"), ("n3", "rust.helper", "wilco")], fact="expire-may")
r = orgm(); say(r, "n1", PL, marker="REQUEST", to=TWO_BOTS, ask="Build lane 4."); say(r, "n2", PL, marker="REQUEST", to="rust.helper", ask="Build lane 5.", sup="n1", after=["n1"])
ask(r, "q1", PL); ask(r, "q2", PL, kind="allow-once", options=()); dec(r, "d1", M, "q1", "option A"); dec(r, "d2", M, "q2", LATER_T)
cx("what-is-owed-no-more", r, "define.owed-closes",
   "A request that its sender withdraws asks nothing of anybody; the request that takes its place does. An ask that the owner decides is owed "
   "no decision; one to which the owner says later is.",
   {"g0": ST, "n1": UN, "n2": UN, "q1": UN, "q2": UN, "d1": UN, "d2": UN}, asks=[("q1", "closed", "d1"), ("q2", "open", None)],
   owed=[("n2", "rust.helper", "wilco"), ("q2", "owner", "decision")])
r = Rec(); r.gov("g0", OWN2K, by=BOTH); say(r, "n1", PL, [PLANNER], marker="QUESTION", to=A, ask="Is lane 4 built?")
r.hail("a1", "ANSWER", A, ["It is."], re=("n1",), folder="hails", to="rust.planner", after=["n1"], by=[(ALEX, HAIL)])
r.gov("g1", OWN2R, sup="g0", after=["g0"], by=[ROOT])
cx("answer-falls-with-its-key", r, "define.owed",
   "A person answers a bot's question with a hail signed by their first key. The key is revoked and the answer falls: the answer is owed again.",
   {"g0": ST, "n1": SG("rust.planner", PLANNER), "a1": (REVOKED, "g1"), "g1": ST}, head="g1", owed=[("n1", A, "answer")])

# ---------------------------------------------------------------------------------------------
# Who holds an act of hailing: asked at the end of a record
# ---------------------------------------------------------------------------------------------
HO, HM, HA, HW, HB, HS = "hail.owner", "hail.message", "hail.answer", "hail.warn", "hail.brief", "hail.stop"
CHH = ("The roster answered such a question at a gate, for one filing. In hail/2 replay asks it of no ordinary hail: the tool that sends and a "
       "reader ask it by the same entry, and a case asks it at the end of its record.")
r = orgm()
cx("who-reaches-the-owner", r, "define.holds-owner",
   "An organisation's record with an organisation's team. The principal of that team and the principal of the audit team reach the owner, and "
   "so do a member and an owner. A lead does not while the organisation's principal is there, and a builder never does. Nobody the record "
   "does not list holds anything.", {"g0": ST},
   holds=[("org.coordinator", HO, "owner", True), ("audit.auditor", HO, "owner", True), ("rust.planner", HO, "owner", False),
          ("rust.builder", HO, "owner", False), (A, HO, "owner", True), (M, HO, "owner", True), ("person.zed", HO, "owner", False),
          ("org.coordinator", HO, "rust.planner", False)],
   carries=["grants/035-owner-coordinator", "grants/036-owner-auditor", "grants/037-owner-lead-present", "grants/054-builder-unasked-owner-hail",
            "deciders/057-hail-o1"], changed=CHH)
r = orgm(cut(cut(MO(), ("teams", "org")), ("bots", "org.coordinator")))
cx("lead-reaches-the-owner-where-no-organisation-team-is", r, "define.holds-owner",
   "The record has no organisation's team. Every lead reaches the owner itself; a bot that is no lead does not.", {"g0": ST},
   holds=[("rust.planner", HO, "owner", True), ("docs.lead", HO, "owner", True), ("rust.helper", HO, "owner", False), ("audit.auditor", HO, "owner", True)],
   carries=["grants/039-owner-lead-no-org", "grants/052-lead-hail-owner-no-org"], changed=CHH)
r = orgm(); say(r, "a1", M, marker="AWAY", to="org.coordinator")
cx("lead-reaches-the-owner-while-the-principal-is-away", r, "define.holds-owner",
   "An owner says that the organisation's principal is away. From there a lead reaches the owner itself; a bot that is no lead still does not.",
   {"g0": ST, "a1": UN}, away=True, holds=[("rust.planner", HO, "owner", True), ("docs.lead", HO, "owner", True), ("rust.helper", HO, "owner", False)])
r = orgm(); say(r, "a1", M, marker="AWAY", to="org.coordinator"); say(r, "b1", M, marker="BACK", to="org.coordinator", after=["a1"])
cx("lead-reaches-the-owner-no-more-when-the-principal-is-back", r, "define.holds-owner",
   "The principal is away and then back: a lead goes through it again.", {"g0": ST, "a1": UN, "b1": UN}, away=False,
   holds=[("rust.planner", HO, "owner", False), ("org.coordinator", HO, "owner", True)])
r = orgm(MO(docs_lead=[GR("hail.message", to=["rust.planner"], only=["REQUEST"])], alex=[GR("hail.message", to=["rust.*"])]))
cx("who-holds-hail-message", r, "define.holds-message",
   "A helper holds hail.message for its lead alone; the lead for every bot of its team. The lead of another team holds it for that lead, for "
   "a REQUEST only: its INFORMATION is not covered. No grant of hail.message sends a WARNING. A member holds it for the bots of one team by "
   "grant, and for the organisation's principal by rule; an owner for everybody. A person hails a person; no grant of a bot reaches a person.",
   {"g0": ST},
   holds=[("rust.helper", HM, "rust.planner", True), ("rust.helper", HM, "rust.builder", False), ("rust.planner", HM, "rust.builder", True),
          ("rust.planner", HM, "docs.lead", False), ("docs.lead", HM, "rust.planner", True, {"marker": "REQUEST"}),
          ("docs.lead", HM, "rust.planner", False, {"marker": "INFORMATION"}), ("rust.planner", HM, "rust.builder", False, {"marker": "WARNING"}),
          (A, HM, "rust.builder", True), (A, HM, "org.coordinator", True), (A, HM, "docs.lead", False), (M, HM, "docs.lead", True), (A, HM, M, True),
          ("rust.planner", HM, A, False)],
   carries=["deciders/041-in-one-team", "grants/032-marker-outside-only", "grants/045-message-warning", "deciders/056-hail-org"], changed=CHH)
r = orgm(MO(org_coordinator=[GR("hail.warn", to=["*.lead"])], rust_planner=[GR("hail.warn")]))
cx("who-holds-hail-warn", r, "define.holds-warn",
   "Every bot warns the bots of its own team. A grant of hail.warn without to gives nothing more: the lead warns its team, and no other "
   "team's lead. The organisation's principal holds it for every bot named lead. A member holds none; an owner warns anybody.", {"g0": ST},
   holds=[("rust.builder", HW, "rust.helper", True), ("rust.planner", HW, "rust.builder", True), ("rust.planner", HW, "docs.lead", False),
          ("org.coordinator", HW, "docs.lead", True), ("org.coordinator", HW, "rust.builder", False), (A, HW, "rust.builder", False),
          (M, HW, "rust.builder", True)],
   carries=["grants/042-warn-own-team", "grants/043-warn-no-to", "grants/044-warn-every-planner"], changed=CHH)
r = orgm(MO(rust_helper=[GR("hail.answer", to=["rust.planner"])])); say(r, "n1", M, marker="REQUEST", to="rust.builder", ask="Build lane 4.")
cx("who-holds-hail-answer", r, "define.holds-answer",
   "An owner sends a request to a builder. The builder answers that hail, naming it: by rule, with no grant. A bot the request was not to "
   "does not, and the builder holds no answer to the owner that names nothing. By grant a helper answers its lead, and no other bot.",
   {"g0": ST, "n1": UN}, owed=[("n1", "rust.builder", "wilco")],
   holds=[("rust.builder", HA, M, True, {"re": "n1"}), ("rust.helper", HA, M, False, {"re": "n1"}), ("rust.builder", HA, M, False),
          ("rust.helper", HA, "rust.planner", True), ("rust.helper", HA, "rust.builder", False)],
   carries=["grants/053-builder-answers-owner-request"], changed=CHH)
CH4 = put(CH3, ("bots", "carol.helper"), {"answered-by": "person.carol", "grants": [GR("hail.message", to=["ana.helper"])]})
r = Rec(); r.gov("g0", CH4, frm=AN)
cx("who-holds-what-in-a-channel", r, "define.holds",
   "A channel. A bot whose entry carries no grants hails and answers everybody of the channel, and warns them, a person too. So does a "
   "person of the channel. A bot whose entry carries "
   "grants holds what they give and no more: it warns nobody. A person stops the bot that answers to them, and nobody else's. Nobody of a channel holds "
   "hail.owner: a channel has no owner.", {"g0": ST},
   holds=[("rust.planner", HM, "ana.helper", True), ("rust.planner", HM, AN, True), ("rust.planner", HA, "ana.helper", True),
          ("rust.planner", HW, "ana.helper", True), ("rust.planner", HW, AN, True), (BOB, HW, "ana.helper", True), (BOB, HW, AN, True),
          ("carol.helper", HW, "ana.helper", False), ("carol.helper", HW, AN, False), ("carol.helper", HM, "ana.helper", True), ("carol.helper", HM, "rust.planner", False),
          (BOB, HS, "rust.planner", True), (AN, HS, "rust.planner", False), ("rust.planner", HO, "owner", False), (AN, HO, "owner", False)])
r = orgm(MO(rust_planner=[GR("hail.brief", to=["rust.*"])], docs_lead=[GR("hail.brief", to=["docs.lead"], until=NOMATTER)]))
cx("who-holds-hail-brief", r, "define.holds-brief",
   "A lead holds hail.brief for the bots of its team, and for no other. An owner needs no grant. A grant that ends with a matter which is "
   "not there is not in force.", {"g0": ST},
   holds=[("rust.planner", HB, "rust.helper", True), ("rust.planner", HB, "docs.lead", False), (M, HB, "rust.helper", True),
          ("docs.lead", HB, "docs.lead", False), ("rust.helper", HB, "rust.builder", False)],
   carries=["deciders/071-rev66-c7-01", "deciders/072-rev66-c7-02", "deciders/078-rev66-c7-08"],
   changed="The roster carried a brief in with a merge and judged its issuer there. In hail/2 a brief rides on a hail, and who may send that "
           "hail is asked by the tool that sends, by this entry.")

# ---------------------------------------------------------------------------------------------
# A filer whose grant has ended still covers its team
# ---------------------------------------------------------------------------------------------
def filer_until(ref):
    d = OPT()
    d["bots"]["rust.planner"]["grants"] = [dict(g, until=ref) if g["act"] == "hail.file" else g for g in d["bots"]["rust.planner"]["grants"]]
    return d


r = opt(); opens(r, "m1", M, by=[ROOT], team="rust"); r.gov("g1", filer_until(r.ref("m1")), sup="g0", after=["g0", "m1"], by=[ROOT])
say(r, "n1", HE, [PLANNER], after=["g1"]); of(r, "n2", M, "m1", by=[ROOT], status="closed", after=["g1"]); say(r, "n3", HE, [PLANNER], after=["n2"])
c2("filer-whose-grant-ended-still-covers-its-team", r, "define.vouched",
   "The filer of a team holds hail.file until a matter is closed. It vouches for a bot of its team. The matter is closed: the grant is not in "
   "force any more, and the filer vouches still, for the team names it. Whether it may add the file is asked by the tool that files.",
   {"g0": ST, "m1": SG(M, ROOT), "g1": ST, "n1": VO("rust.planner", PLANNER), "n2": SG(M, ROOT), "n3": VO("rust.planner", PLANNER)}, head="g1",
   carries=["grants/006-filer-ended"],
   changed="The roster let a filer file no more once its grant had ended. In hail/2 replay asks nobody's right to file: a filer covers the hails "
           "of its team while the team names it, and the tool that files asks whether the grant of hail.file is in force.")

# ---------------------------------------------------------------------------------------------
# A hail that is void by its own rule is in no tie (found by the model of asks, before any review)
# ---------------------------------------------------------------------------------------------
r = orgm(MO(rust_planner=[GR("hail.stop", to=["rust.*"])])); ask(r, "q1", PL); stop(r, "t1", PL, "docs.lead", sup="q1", after=["q1"])
say(r, "n1", PL, marker="QUESTION", to="rust.helper", ask="Is lane 4 built?", sup="q1", after=["q1"], commit=len(r.commits) - 1)
cx("void-hail-is-in-no-tie", r, "define.close-tie",
   "One commit brings two hails of a lead that each name its open ask in supersedes. The first is a STOP to a bot its grant does not reach: "
   "void by the rule of a STOP, so it withdraws nothing and is in no tie. The second, a plain question, withdraws the ask and stands.",
   {"g0": ST, "q1": UN, "t1": NOSTOP, "n1": UN}, asks=[("q1", "withdrawn", None)], stops=[], owed=[("n1", "rust.helper", "answer")])

# ---------------------------------------------------------------------------------------------
# Edges that a planted fault showed no case held
# ---------------------------------------------------------------------------------------------
r = orgm(TWO); ask(r, "q1", PL); take(r, "u1", A, "q1"); dec(r, "d1", M, "q1", "option A", commit=len(r.commits) - 1)
ask(r, "q2", PL); take(r, "u2", A, "q2"); dec(r, "d2", M, "q2", "option A", commit=len(r.commits) - 1)
r.firsts.add("d2"); dec(r, "d3", M, "q1", "option A")
ca("take-up-and-decision-in-one-commit", r, "define.close-tie",
   "One commit brings a member's take-up of an ask and an owner's decision of it, and neither names the other. Both would change the ask: "
   "a tie, and neither stands, whichever path comes first. The ask is open and in nobody's hands. The owner decides the first ask again "
   "in the next commit, and that decision stands.",
   {"g0": ST, "q1": UN, "u1": (DTIE, "d1"), "d1": (DTIE, "u1"), "q2": UN, "d2": (DTIE, "u2"), "u2": (DTIE, "d2"), "d3": UN},
   [("q1", "closed", "d3"), ("q2", "open", None)])
r = orgm(put(MO(), ("people", "morgan", "teams"), ["rust"])); ask(r, "q1", PL); take(r, "u1", M, "q1")
ca("owner-takes-nothing-up", r, RT,
   "An owner whose entry names a team sends a take-up of an ask of that team: void. A take-up is a member's; an owner decides without it.",
   {"g0": ST, "q1": UN, "u1": TUP}, [("q1", "open", None)], fact="take-up-scope")
r = Rec(); r.gov("g0", P())
cx("bot-of-a-personal-record-reaches-its-owner", r, "define.holds-owner",
   "A personal record has one person, the owner, and that person's bots. Each of them reaches the owner.", {"g0": ST},
   holds=[("morgan.helper", HO, "owner", True), (M, HO, "owner", True), ("morgan.helper", HM, M, False), ("morgan.helper", HO, M, False)])

# ---------------------------------------------------------------------------------------------
# Round 2: what the first review of this part found
# ---------------------------------------------------------------------------------------------
def first(r, name):
    """The file lands first in its commit, by its path: the other files of that commit lie at the depth of months (settled)."""
    r.firsts.add(name)


def same(r):
    return len(r.commits) - 1


def asks_once(r, name, frm, keys=(), **kw):
    """An ask to the owner to be allowed once, whose time has passed."""
    return say(r, name, frm, marker="QUESTION", to="owner", ask="May I push lane 4?", keys=ASKED + list(keys), **kw)


# ---- a receipt asked on an ask and on a decision (F1) ----
r = orgm(); asks_once(r, "q1", PL, RCV); asks_once(r, "q2", PL, RCV); asks_once(r, "q3", PL, RCV); expire(r, "x1", PL, "q1")
answer(r, "y1", M, "RECEIVED", "q2"); expire(r, "x2", PL, "q2", after=["y1"])
ca("expire-of-an-ask-that-asks-a-receipt", r, "define.owed-closes",
   "Three asks to the owner each ask for a receipt too. The first expires: nothing is owed for it. The owner receipts the second, and it "
   "expires then. For the third the owners owe the receipt and the decision.",
   {"g0": ST, "q1": UN, "q2": UN, "q3": UN, "x1": UN, "y1": UN, "x2": UN}, [("q1", "expired", None), ("q2", "expired", None), ("q3", "open", None)],
   owed=[("q3", "owner", "received"), ("q3", "owner", "decision")])
r = orgm(); asks_once(r, "q1", PL, RCV); asks_once(r, "q2", PL, RCV); dec(r, "d1", M, "q1", "talk"); dec(r, "d2", M, "q2", "yes")
ca("decision-closes-the-receipt-of-its-ask", r, "define.owed-closes",
   "Two asks to the owner ask for a receipt too. The owner answers the first with talk: the ask stays open and the decision is still owed, "
   "the receipt no more. The owner's yes closes the second: nothing is owed for it.",
   {"g0": ST, "q1": UN, "q2": UN, "d1": UN, "d2": UN}, [("q1", "open", None), ("q2", "closed", "d2")], owed=[("q1", "owner", "decision")])

# ---- a session after an address in to (F2) ----
r = orgm(); say(r, "n1", PL, marker="REQUEST", to="rust.helper sess-1", ask="Build lane 4."); answer(r, "y1", HE, "DONE", "n1")
stop(r, "t1", M, "rust.helper sess-1"); say(r, "a1", M, marker="AWAY", to="org.coordinator sess-1"); asks_once(r, "q1", PL)
dec(r, "d1", M, "q1", "yes", to="rust.planner sess-1, rust.planner sess-2"); wilco(r, "w1", PL, "d1")
say(r, "n2", M, marker="REQUEST", to="rust.builder sess-1, rust.builder sess-2", ask="Build lane 4.")
cx("session-after-an-address-in-to", r, "define.addressees",
   "Hails to a bot name a session of it. Each is read as a hail to the bot: the bot's DONE closes what the request asked; the owner's STOP "
   "stands, and so does the AWAY to the principal; the decision, which names two sessions of the bot that asked, is to that bot, and the bot claims it. A request that names two "
   "sessions of one bot asks that bot once, and the bot holds hail.answer toward the person who sent it.",
   {"g0": ST, "n1": UN, "y1": UN, "t1": UN, "a1": UN, "q1": UN, "d1": UN, "w1": UN, "n2": UN}, asks=[("q1", "closed", "d1", "w1")], stops=["t1"],
   away=True, owed=[("t1", "rust.helper", "done"), ("n2", "rust.builder", "wilco")],
   holds=[("rust.builder", HA, M, True, {"re": "n2"}), ("rust.helper", HA, M, False, {"re": "n2"})])

# ---- a tie is asked where each hail lands (F3) ----
r = orgm(); ask(r, "q1", PL); take(r, "u1", A, "q1"); dec(r, "d1", M, "q1", "option A", after=["q1"])
take(r, "b1", A, "q1", key="hand-back", after=["u1"], commit=same(r)); dec(r, "d2", A, "q1", "option B", after=["b1"], commit=same(r))
ca("hand-back-between-two-decisions-of-one-commit", r, "define.close-tie",
   "A member has taken an ask up. One commit brings the owner's decision and the member's hand-back, neither naming the other, and the "
   "member's own decision, which names the hand-back in after. The first two are of one turn and both would change the ask: a tie, and "
   "neither stands. The member's decision is of the next turn. It finds the ask open and still in the member's hands, for the hand-back "
   "did not stand: it stands and closes the ask. An owner who means otherwise decides again and names that decision in supersedes.",
   {"g0": ST, "q1": UN, "u1": UN, "d1": (DTIE, "b1"), "b1": (DTIE, "d1"), "d2": UN}, [("q1", "closed", "d2", A)])
r = orgm(put(MO(), ("people", "alex", "role"), "owner")); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A", after=["q1"])
r.gov("g1", MO(), sup="g0", after=["g0", "d1"], commit=same(r)); dec(r, "d2", A, "q1", "option B", after=["g1", "q1"], commit=same(r))
ca("governing-hail-between-two-decisions-of-one-commit", r, "define.close-tie",
   "Two owners. One commit brings the first owner's decision, a governing hail that names that decision in after and makes the second owner "
   "a member, and the decision of that member, which names the governing hail in after. The first decision is an ancestor of the second, "
   "through the governing hail: the two are in no tie. The first stands. Where the second lands its sender decides nothing: void.",
   {"g0": ST, "q1": UN, "d1": UN, "g1": ST, "d2": DWHO}, [("q1", "closed", "d1")], head="g1")
r = orgm(put(MO(), ("people", "alex", "role"), "owner")); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A", after=["q1"])
dec(r, "d2", A, "q1", "option B", after=["d1"], commit=same(r))
ca("decision-after-a-decision-of-its-commit", r, "define.close-tie",
   "One commit brings two decisions of one ask, and the second names the first in after. A hail and its ancestor are in no tie: the order "
   "between them is written down. The first stands; the second names no decision in supersedes and is void.",
   {"g0": ST, "q1": UN, "d1": UN, "d2": DCLOSED}, [("q1", "closed", "d1")])
r = orgm(TWO); ask(r, "q1", PL); ask(r, "q2", A, team="rust"); take(r, "u1", A, "q1", sup="q2", after=["q1", "q2"])
take(r, "u2", ZOE, "q1", commit=same(r)); dec(r, "d1", M, "q2", "option A", to=A, commit=same(r))
ask(r, "q3", PL); ask(r, "q4", A, team="rust"); take(r, "u3", A, "q3", sup="q4", after=["q3", "q4"])
take(r, "u4", ZOE, "q3", commit=same(r)); dec(r, "e1", M, "q4", "option A", to=A, commit=same(r)); first(r, "e1")
ca("take-up-in-a-tie-withdraws-nothing", r, "define.close-tie",
   "One commit brings two take-ups of one ask and the owner's decision of a second ask, all of one turn. The first take-up also withdraws "
   "that second ask, which is its sender's own. It would change two things, and is in a tie over either: with the other take-up over the "
   "first ask, and with the decision over the second. None of the three stands, and nothing is withdrawn. The same again with the "
   "decision at the earliest path: the same three are void.",
   {"g0": ST, "q1": UN, "q2": UN, "u1": (DTIE, "u2"), "u2": (DTIE, "u1"), "d1": (DTIE, "u1"), "q3": UN, "q4": UN, "e1": (DTIE, "u3"),
    "u3": (DTIE, "u4"), "u4": (DTIE, "u3")}, [("q1", "open", None), ("q2", "open", None), ("q3", "open", None), ("q4", "open", None)])
r = orgm(TWO); ask(r, "q1", PL); say(r, "n1", PL); take(r, "u1", A, "q1", sup="n1", after=["q1", "n1"]); take(r, "u2", ZOE, "q1", commit=same(r))
ca("take-up-whose-withdrawal-fails-ties-nobody", r, "define.close-tie",
   "One commit brings two take-ups of one ask. The first also names another sender's hail in supersedes, and is void for that. A hail that "
   "is void where it lands is in no tie: the second take-up stands.", {"g0": ST, "q1": UN, "n1": UN, "u1": WD, "u2": UN},
   [("q1", "open", None, ZOE)])

# ---- the ties this part did not name (F4) ----
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A"); dec(r, "d2", M, "q1", "talk", sup="d1", after=["d1"])
dec(r, "d3", M, "q1", "option B", sup="d1", after=["d1"], commit=same(r)); ask(r, "q2", PL); dec(r, "e1", M, "q2", "option A")
dec(r, "e2", M, "q2", "talk", sup="e1", after=["e1"]); dec(r, "e3", M, "q2", "option B", sup="e1", after=["e1"], commit=same(r)); first(r, "e3")
ca("two-that-supersede-one-decision", r, RD,
   "The owner has decided an ask. One commit brings two decisions that each name that decision in supersedes: one says talk, one takes the "
   "other option. Each would take the place of the one decision: a tie, and neither stands. The first decision stays in force. The same on a "
   "second ask, with the two files in the other order of their paths: the same result.",
   {"g0": ST, "q1": UN, "d1": UN, "d2": (DTIE, "d3"), "d3": (DTIE, "d2"), "q2": UN, "e1": UN, "e3": (DTIE, "e2"), "e2": (DTIE, "e3")},
   [("q1", "closed", "d1"), ("q2", "closed", "e1")], fact="decision-no-tie")
r = orgm(); say(r, "n1", PL, marker="REQUEST", to="rust.helper", ask="Build lane 4.", keys=DUE); expire(r, "x1", PL, "n1", to="rust.helper")
expire(r, "x2", M, "n1", to="rust.helper", commit=same(r)); say(r, "n2", PL, marker="REQUEST", to="rust.helper", ask="Build lane 5.", keys=DUE)
expire(r, "x3", M, "n2", to="rust.helper"); say(r, "w1", PL, sup="n2", after=["n2"], commit=same(r)); say(r, "n3", PL)
say(r, "w2", PL, sup="n3", after=["n3"]); say(r, "w3", PL, sup="n3", after=["n3"], commit=same(r))
cx("two-that-end-one-request", r, RX,
   "A request whose time has passed. One commit brings two EXPIREs of it, of its sender and of the owner: a tie, and neither stands. On a "
   "second request one commit brings an EXPIRE and the hail by which its sender withdraws it: a tie. And one commit brings two hails that "
   "each withdraw one plain hail: a tie. What the two requests ask is still owed.",
   {"g0": ST, "n1": UN, "x1": (DTIE, "x2"), "x2": (DTIE, "x1"), "n2": UN, "x3": (DTIE, "w1"), "w1": (DTIE, "x3"), "n3": UN, "w2": (DTIE, "w3"),
    "w3": (DTIE, "w2")}, asks=[], owed=[("n1", "rust.helper", "wilco"), ("n2", "rust.helper", "wilco")], fact="expire-no-tie")
r = orgm(); asks_once(r, "q1", PL); dec(r, "d1", M, "q1", "yes"); dec(r, "d2", M, "q1", "no", sup="d1", after=["d1"])
wilco(r, "w1", PL, "d1", commit=same(r)); asks_once(r, "q2", PL); dec(r, "e1", M, "q2", "yes"); dec(r, "e2", M, "q2", "no", sup="e1", after=["e1"])
expire(r, "x1", M, "e1", to="rust.planner", commit=same(r)); first(r, "x1")
ca("decision-taken-back-and-used-in-one-commit", r, RCL,
   "The owner has said yes. One commit brings the owner's no, which names that yes in supersedes, and the bot's WILCO, which claims it: "
   "each would do to the one decision what the other forbids. A tie: neither stands, and the yes is in force, unclaimed. On a second ask "
   "one commit brings such a no and an EXPIRE of the yes, the EXPIRE at the earlier path: a tie too.",
   {"g0": ST, "q1": UN, "d1": UN, "d2": (DTIE, "w1"), "w1": (DTIE, "d2"), "q2": UN, "e1": UN, "x1": (DTIE, "e2"), "e2": (DTIE, "x1")},
   [("q1", "closed", "d1"), ("q2", "closed", "e1")], fact="claim-no-tie")
r = orgm(); say(r, "a1", M, marker="AWAY", to="org.coordinator"); say(r, "b1", M, marker="BACK", to="org.coordinator", commit=same(r))
say(r, "a2", M, marker="AWAY", to="org.coordinator"); say(r, "a3", M, marker="AWAY", to="org.coordinator", commit=same(r))
cx("away-and-back-in-one-commit", r, RP,
   "One commit brings an AWAY and a BACK of the owner, and neither names the other: nothing says which was meant last. A tie: neither "
   "stands, and the principal is there as before. The next commit brings two AWAYs: they say the same, both stand, and the principal is away.",
   {"g0": ST, "a1": (DTIE, "b1"), "b1": (DTIE, "a1"), "a2": UN, "a3": UN}, away=True, fact="presence-no-tie")
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "talk"); dec(r, "d2", M, "q1", "option A", commit=same(r)); ask(r, "q2", PL)
dec(r, "e1", M, "q2", "talk"); dec(r, "e2", M, "q2", "option A", commit=same(r)); first(r, "e2")
ca("decision-that-leaves-the-ask-open-beside-one-that-closes", r, "define.close-tie",
   "One commit brings a decision that says talk and one that takes an option, of one ask and of one turn. Both would change the ask: a "
   "tie, whichever path comes first, and the ask stays open.",
   {"g0": ST, "q1": UN, "d1": (DTIE, "d2"), "d2": (DTIE, "d1"), "q2": UN, "e2": (DTIE, "e1"), "e1": (DTIE, "e2")},
   [("q1", "open", None), ("q2", "open", None)])

# ---- who holds an act: an owner holds what the entry of the act gives (F6) ----
r = orgm()
cx("owner-holds-each-act-as-its-entry-says", r, "define.holds",
   "An owner holds hail.message toward a bot, for a plain hail; a WARNING and a STOP are not sent by that act, by an owner neither. An owner "
   "holds hail.brief toward a bot and toward no person, and hail.warn toward a bot and a person. Nobody holds an act that the entries do "
   "not name.", {"g0": ST},
   holds=[(M, HM, "rust.planner", True), (M, HM, "rust.planner", False, {"marker": "WARNING"}), (M, HM, "rust.planner", False, {"marker": "STOP"}),
          (M, HB, "rust.planner", True), (M, HB, A, False), (M, HW, "rust.planner", True), (M, HW, A, True), (M, "hail.shout", "rust.planner", False),
          (A, HW, M, True), (A, HW, "rust.planner", False), ("rust.planner", HW, A, False)])

# ---- a STOP and the yes that lifts it (F7) ----
r = orgm(); stop(r, "t1", M, "rust.builder"); asks_once(r, "q1", BU, re=("t1",), after=["t1"]); dec(r, "d1", M, "q1", "yes", to="rust.builder")
expire(r, "x1", M, "d1", to="rust.builder"); stop(r, "t2", M, "rust.helper"); asks_once(r, "q2", HE, re=("t2",), after=["t2"])
dec(r, "d2", M, "q2", "yes", to="rust.helper")
cx("lapsed-yes-lifts-no-stop", r, "define.stop-does",
   "The owner stops two bots. Each asks to be allowed once, and the owner says yes to each. The first yes is ended unused: it has lapsed, "
   "the STOP is in force again, and the bot owes its DONE. The second yes is in force: it lifts its STOP, and nothing is owed for a STOP "
   "that is lifted.", {"g0": ST, "t1": UN, "q1": UN, "d1": UN, "x1": UN, "t2": UN, "q2": UN, "d2": UN},
   asks=[("q1", "closed", "d1", "lapsed"), ("q2", "closed", "d2")], stops=["t1"], owed=[("t1", "rust.builder", "done")])

# ---- the teams of an ask that a person sends for a bot (F8) ----
r = orgm(TWO); ask(r, "q1", A, raised="rust.planner"); take(r, "u1", ZOE, "q1"); dec(r, "d1", ZOE, "q1", "option A", to=A, after=["u1"])
ask(r, "q2", A); take(r, "u2", ZOE, "q2")
ca("ask-of-a-person-for-a-bot", r, "define.ask-teams",
   "A member sends an ask that names in raised-by the lead of the team rust, and no for-team: the team of the ask is the home of that bot. "
   "A member of that team who oversees the sender takes it up and decides it. An ask of the member that names neither has no team: nobody "
   "takes it up.", {"g0": ST, "q1": UN, "u1": UN, "d1": UN, "q2": UN, "u2": TUP}, [("q1", "closed", "d1", ZOE), ("q2", "open", None)])

# ---- an ask is withdrawn only while it is open (F9) ----
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A"); say(r, "w1", PL, sup="q1", after=["d1"])
dec(r, "d2", M, "q1", "talk", sup="d1", after=["w1"]); say(r, "w2", PL, sup="q1", after=["d2"]); ask(r, "q2", PL, due=EARLY); expire(r, "x1", PL, "q2")
say(r, "w3", PL, sup="q2", after=["x1"])
ca("closed-ask-is-not-withdrawn", r, RW,
   "The owner has decided an ask: the hail by which its sender withdraws it is void, for the ask is closed. The owner takes the decision "
   "back with talk; the ask is open again, and now its sender withdraws it. An ask that has expired is not withdrawn either.",
   {"g0": ST, "q1": UN, "d1": UN, "w1": WD, "d2": UN, "w2": UN, "q2": UN, "x1": UN, "w3": WD}, [("q1", "withdrawn", None), ("q2", "expired", None)],
   fact="withdraws-own")

# ---- an owner's decision ends a take-up (F10) ----
r = orgm(TWO); ask(r, "q1", PL); take(r, "u1", ZOE, "q1"); dec(r, "d1", ZOE, "q1", "option A", after=["u1"])
dec(r, "d2", M, "q1", "option B", sup="d1", after=["d1"]); dec(r, "d3", ZOE, "q1", "option A", sup="d2", after=["d2"]); take(r, "u2", ZOE, "q1", after=["d2"])
ca("member-does-not-overrule-an-owner", r, RD,
   "A member takes an ask up and decides it. The owner decides otherwise, and names the member's decision in supersedes: that ends the "
   "take-up. The member's next decision, which names the owner's in supersedes, is void: the ask is in their hands no more, and it is "
   "closed, so they cannot take it up again.", {"g0": ST, "q1": UN, "u1": UN, "d1": UN, "d2": UN, "d3": DWHO, "u2": TCLOSED},
   [("q1", "closed", "d2")], fact="decision-decider")
r = orgm(TWO); ask(r, "q1", PL, due=EARLY); take(r, "u1", ZOE, "q1"); expire(r, "x1", PL, "q1", after=["u1"]); ask(r, "q2", PL); take(r, "u2", ZOE, "q2")
say(r, "w1", PL, sup="q2", after=["u2"])
ca("ask-that-ended-is-in-nobody-s-hands", r, "define.taken-up",
   "A member has taken two asks up. One expires and one is withdrawn by its sender: each is in nobody's hands from there.",
   {"g0": ST, "q1": UN, "u1": UN, "x1": UN, "q2": UN, "u2": UN, "w1": UN}, [("q1", "expired", None), ("q2", "withdrawn", None)])

# ---- who owes the decision ----
r = orgm(); ask(r, "q1", PL, to=A, kind="allow-once", options=())
ca("ask-to-a-member-is-owed-by-the-owners", r, "define.owed",
   "In an organisation's record a bot puts an ask to a member by name. The owners decide it (define.decider), so the owners owe the decision.",
   {"g0": ST, "q1": UN}, [("q1", "open", None)], owed=[("q1", "owner", "decision")])
r = Rec(); r.gov("g0", CH2, frm=AN); ask(r, "q1", PL, to=BOB, kind="allow-once", options=())
ca("ask-in-a-channel-is-owed-by-its-person", r, "define.owed",
   "In a channel a member's bot puts an ask to the member: that person owes the decision.", {"g0": ST, "q1": UN}, [("q1", "open", None)],
   owed=[("q1", BOB, "decision")])

# ---------------------------------------------------------------------------------------------
# Round 3: the hails of one commit are read in turns (define.turns), and two of one turn that would change one thing are in a tie
# ---------------------------------------------------------------------------------------------
r = orgm(); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A", after=["g0"], commit=same(r))
say(r, "n1", PL, marker="REQUEST", to="rust.helper", ask="Build lane 4."); answer(r, "w1", HE, "WILCO", "n1", after=["g0"], commit=same(r))
ask(r, "q2", PL); dec(r, "d2", M, "q2", "option A", commit=same(r))
ca("hail-finds-nothing-of-its-own-turn", r, "define.turns",
   "One commit brings an ask and the owner's decision of it. The decision names the ask in re and not in after: the two are of one turn, "
   "and the ask is not there for the decision, though its file comes first by path. The decision is void. So with a REQUEST and the "
   "WILCO of the bot it is to: the WILCO stands, as every answer does, and closes nothing, so the bot still owes it. A third commit "
   "brings an ask and a decision that names it in after: that decision is of the second turn, finds the ask and closes it.",
   {"g0": ST, "q1": UN, "d1": DASK, "n1": UN, "w1": UN, "q2": UN, "d2": UN}, [("q1", "open", None), ("q2", "closed", "d2")],
   owed=[("q1", "owner", "decision"), ("n1", "rust.helper", "wilco")])
r = orgm(put(MO(), ("people", "alex", "role"), "owner")); ask(r, "q1", PL); say(r, "n1", PL)
dec(r, "d1", M, "q1", "option A", commit=same(r)); dec(r, "d2", A, "q1", "option B", after=["q1", "n1"], commit=same(r)); first(r, "d2")
ca("hail-of-a-later-turn-finds-what-the-earlier-did", r, "define.turns",
   "Two owners. One commit brings a plain hail, the first owner's decision of an ask, and the second owner's decision of it, which names "
   "the plain hail in after and lies at the earliest path. The second decision is of the second turn: it is in no tie with the first, and "
   "it is read after it, though its file lands before. It finds the ask closed and names no decision in supersedes: void. The first stands.",
   {"g0": ST, "q1": UN, "n1": UN, "d2": DCLOSED, "d1": UN}, [("q1", "closed", "d1")])
r = orgm(); say(r, "n1", PL); say(r, "b1", M, marker="BACK", to="org.coordinator", commit=same(r))
say(r, "a1", M, marker="AWAY", to="org.coordinator", after=["g0", "n1"], commit=same(r)); first(r, "a1")
cx("away-of-a-later-turn-is-the-last-word", r, "define.turns",
   "One commit brings a plain hail, the owner's BACK, and the owner's AWAY, which names the plain hail in after and lies at the earliest "
   "path. The AWAY lands before the BACK and is of the later turn: the two are in no tie, and the AWAY is read last. The principal is away.",
   {"g0": ST, "n1": UN, "a1": UN, "b1": UN}, away=True)
r = orgm(); asks_once(r, "q1", PL); dec(r, "d1", M, "q1", "yes", commit=same(r)); wilco(r, "w1", PL, "d1", after=["q1", "d1"], commit=same(r))
ca("ask-decision-and-claim-in-one-commit", r, "define.turns",
   "One commit brings an ask, the owner's yes to it, which names the ask in after, and the WILCO of the bot that asked, which names the "
   "ask and the decision in after. Three turns: the WILCO is of the turn after the last of its parents, and each hail finds what the "
   "turns before did. All three stand, and the decision is claimed.",
   {"g0": ST, "q1": UN, "d1": UN, "w1": UN}, [("q1", "closed", "d1", "w1")])
r = orgm(); asks_once(r, "q1", PL); dec(r, "d1", M, "q1", "yes"); wilco(r, "w1", PL, "d1", after=["q1"], commit=same(r)); wilco(r, "w2", PL, "d1")
ca("wilco-of-its-own-turn-claims-nothing", r, "define.turns",
   "One commit brings the owner's yes to an ask and a WILCO that names that decision in re and not in after. The two are of one turn: the "
   "decision is not there for the WILCO, which claims nothing and stands as any receipt. The WILCO of the next commit finds the decision "
   "and claims it.", {"g0": ST, "q1": UN, "d1": UN, "w1": UN, "w2": UN}, [("q1", "closed", "d1", "w2")])
r = orgm(); say(r, "n1", PL); ask(r, "q2", PL, commit=same(r)); stop(r, "t2", M, "rust.builder", commit=same(r))
ask(r, "q1", PL, after=["g0", "n1"], commit=same(r)); stop(r, "t1", M, "rust.helper", after=["g0", "n1"], commit=same(r)); first(r, "q1"); first(r, "t1")
ca("lists-are-in-the-order-of-landing", r, "define.replay-result",
   "One commit brings a plain hail, an ask and a STOP, and a second ask and a second STOP that name the plain hail in after and lie at "
   "earlier paths. Those two land before the first two and are of the later turn. What replay gives lists the asks, the stops and what "
   "is owed in the order of landing, whatever the turns.",
   {"g0": ST, "n1": UN, "q1": UN, "t1": UN, "q2": UN, "t2": UN}, [("q1", "open", None), ("q2", "open", None)], stops=["t1", "t2"],
   owed=[("q1", "owner", "decision"), ("t1", "rust.helper", "done"), ("q2", "owner", "decision"), ("t2", "rust.builder", "done")])
r = orgm(TWO); ask(r, "q1", PL); dec(r, "d1", M, "q1", "option A"); take(r, "u1", A, "q1", commit=same(r)); dec(r, "d2", A, "q1", "option B", commit=same(r))
ask(r, "q2", PL); dec(r, "e1", M, "q2", "option A", at=40); take(r, "v1", A, "q2", commit=same(r)); dec(r, "e2", A, "q2", "option B", commit=same(r))
first(r, "e2")                                                              # e2, then v1, then e1, whose id states a later minute: the three paths in the other order
ca("three-hails-of-one-turn-on-an-ask-in-nobody-s-hands", r, "define.close-tie",
   "An ask is open and in nobody's hands. One commit brings the owner's decision of it, a member's take-up, and a decision of that member, "
   "and none names another in after. The member's decision is held against the state before its turn, where the ask is not in the "
   "member's hands: it is void by its own rule and in no tie, though the take-up lies before it. The owner's decision and the take-up "
   "would both change the ask: a tie. The same again with the three paths in the other order: the same result.",
   {"g0": ST, "q1": UN, "d1": (DTIE, "u1"), "u1": (DTIE, "d1"), "d2": DWHO, "q2": UN, "e2": DWHO, "v1": (DTIE, "e1"), "e1": (DTIE, "v1")},
   [("q1", "open", None), ("q2", "open", None)])
r = orgm(TWO); ask(r, "q1", PL); take(r, "u0", A, "q1")
dec(r, "d1", M, "q1", "option A", after=["q1"]); take(r, "b1", A, "q1", key="hand-back", after=["u0"], commit=same(r)); dec(r, "d2", A, "q1", "option B", after=["u0"], commit=same(r))
ca("three-hails-of-one-turn-on-an-ask-a-member-has", r, "define.close-tie",
   "A member has taken an ask up. One commit brings the owner's decision of it, the member's hand-back and the member's own decision, and "
   "none names another in after. Each holds its rule against the state before the turn, and each would change the ask: a tie of three. "
   "None stands; the ask is open and still in the member's hands.",
   {"g0": ST, "q1": UN, "u0": UN, "d1": (DTIE, "b1"), "b1": (DTIE, "d1"), "d2": (DTIE, "d1")}, [("q1", "open", None, A)])
r = orgm(TWO); ask(r, "q1", PL); take(r, "u0", A, "q1"); dec(r, "d1", M, "q1", "talk", after=["q1"]); dec(r, "d2", A, "q1", "option B", after=["u0"], commit=same(r))
ask(r, "q2", PL); take(r, "v0", A, "q2"); dec(r, "e1", A, "q2", "option B", after=["v0"]); take(r, "c1", A, "q2", key="hand-back", after=["v0"], commit=same(r))
ask(r, "q3", PL); take(r, "u3", A, "q3"); dec(r, "f1", M, "q3", "talk", after=["q3"], commit=same(r))
ca("owner-and-member-on-one-ask-in-one-turn", r, "define.close-tie",
   "A member has taken an ask up. One commit brings the owner's talk and the member's decision of it: a tie, neither stands, and the ask "
   "is open in the member's hands. So with the member's decision and the member's own hand-back of a second ask. And a member's take-up "
   "of a third ask beside the owner's talk on it: a tie, and the ask is in nobody's hands. No order of paths makes one of two such hails "
   "the first.",
   {"g0": ST, "q1": UN, "u0": UN, "d1": (DTIE, "d2"), "d2": (DTIE, "d1"), "q2": UN, "v0": UN, "e1": (DTIE, "c1"), "c1": (DTIE, "e1"),
    "q3": UN, "u3": (DTIE, "f1"), "f1": (DTIE, "u3")}, [("q1", "open", None, A), ("q2", "open", None, A), ("q3", "open", None)])
r = orgm(TWO); ask(r, "q1", PL); ask(r, "q2", A, team="rust"); take(r, "u0", A, "q1")
take(r, "b1", A, "q1", key="hand-back", after=["u0"]); take(r, "b2", A, "q1", key="hand-back", sup="q2", after=["u0", "q2"], commit=same(r))
ca("two-hand-backs-in-one-commit", r, RT,
   "One commit brings two hand-backs of one ask by the member who has it; the second also withdraws another ask of that member. A "
   "hand-back changes the ask as a take-up does: the two are in a tie. Neither stands, the ask stays in the member's hands, and nothing "
   "is withdrawn.", {"g0": ST, "q1": UN, "q2": UN, "u0": UN, "b1": (DTIE, "b2"), "b2": (DTIE, "b1")},
   [("q1", "open", None, A), ("q2", "open", None)], fact="take-up-no-tie")
r = orgm(); say(r, "n1", PL, marker="REQUEST", to="rust.helper", ask="Build lane 4.", keys=[("due-by", EARLY)])
answer(r, "y1", HE, "DONE", "n1"); expire(r, "x1", PL, "n1", to="rust.helper", commit=same(r))
say(r, "n2", PL, marker="REQUEST", to="rust.helper", ask="Build lane 5.", keys=[("due-by", EARLY)])
answer(r, "y2", HE, "DONE", "n2"); expire(r, "x2", PL, "n2", to="rust.helper", commit=same(r)); first(r, "x2")
ca("answer-and-expire-in-one-turn", r, "define.close-tie",
   "A REQUEST whose time has passed. One commit brings the DONE of the bot it is to and the EXPIRE of its sender. An answer is in no tie: "
   "the DONE stands and closes what the bot owed. The EXPIRE is held against the state before its turn, where something is still owed: "
   "it stands. The same with the EXPIRE at the earlier path. Nothing is owed for either.",
   {"g0": ST, "n1": UN, "y1": UN, "x1": UN, "n2": UN, "x2": UN, "y2": UN}, [], owed=[])
EMPTY = put(CH3, ("bots", "ana.empty"), {"answered-by": "person.ana", "grants": []})
r = Rec(); r.gov("g0", EMPTY, frm=AN)
cx("bot-of-a-channel-with-an-empty-list-of-grants", r, "define.holds-message",
   "A channel. The entry of one bot carries the key grants with an empty list. It carries the key: that bot does not hail, answer or "
   "warn by rule as a bot without the key does, and it holds no grant. A person still stops the bot that answers to them.", {"g0": ST},
   holds=[("ana.empty", HM, BOB, False), ("ana.empty", HM, "rust.planner", False), ("ana.empty", HA, BOB, False), ("ana.empty", HW, BOB, False),
          ("ana.empty", HW, "rust.planner", False), ("ana.helper", HM, BOB, True), ("ana.helper", HW, BOB, True), (AN, HS, "ana.empty", True)])
r = Rec(); r.gov("g0", CH3, frm=AN); ask(r, "q1", "ana.helper sess-1", to=BOB, kind="allow-once", options=())
dec(r, "d1", BOB, "q1", "yes", to="ana.helper")
ca("ask-in-a-channel-that-nobody-decides", r, "define.owed",
   "In a channel the bot of one person puts an ask to another person. Nobody decides it: a person decides for the bots they brought, and "
   "for no other. So nobody owes a decision for it, and the decision of the person it is to is void. The ask stays open until it "
   "expires or its sender withdraws it.", {"g0": ST, "q1": UN, "d1": DWHO}, [("q1", "open", None)], owed=[])

# ---------------------------------------------------------------------------------------------
# Rules 2: hail.owner by a grant, and the move from rules-version 1 to 2. The reader of each case holds rules-2.toml too
# (rules-held = 2). Every expected result is written by hand from rules-2.toml.
# ---------------------------------------------------------------------------------------------
def v2(doc):
    return put(doc, ("record", "rules-version"), 2)


def owns(**grants):
    """MO under rules-version 2: the organisation's record that names no root keys, with the grants."""
    return v2(MO(**grants))


def g2c(name, r, rule, about, results, **kw):
    cx(name, r, rule, about, results, held=2, **kw)


HG = lambda **keys: GR("hail.owner", **keys)
VBACK, UNKV = "h-rules-version-back", ("not-judged", "h-rules-version-unknown")

r = orgm(owns(rust_helper=[HG()]))
g2c("rules-2-owner-held-by-a-grant", r, "define.holds-owner",
    "An organisation's record with an organisation's team, whose principal is there. A helper, which is no principal and no lead, holds a "
    "grant of hail.owner: it holds the act, toward the word owner and toward nothing else. A builder without the grant does not, and a lead "
    "does not while the principal is there. The principals, a member and an owner hold it by rule. The grant gives no other act toward the "
    "word owner.", {"g0": ST},
    holds=[("rust.helper", HO, "owner", True), ("rust.builder", HO, "owner", False), ("rust.planner", HO, "owner", False),
           ("org.coordinator", HO, "owner", True), ("audit.auditor", HO, "owner", True), (A, HO, "owner", True), (M, HO, "owner", True),
           ("person.zed", HO, "owner", False), ("rust.helper", HO, "rust.planner", False), ("rust.helper", HA, "owner", False),
           ("rust.helper", HW, "owner", False), ("rust.helper", HS, "owner", False), ("rust.helper", HM, "owner", False)])
r = Rec(); r.gov("g0", v2(put(put(P(), ("bots", "morgan.helper", "grants"), [HG()]), ("bots", "morgan.second"), {"answered-by": "person.morgan"})))
g2c("rules-2-owner-grant-in-a-personal-record", r, "define.holds-owner",
    "A personal record. One bot carries a grant of hail.owner and one carries none: both hold the act, by rule. The grant gives nothing more.",
    {"g0": ST}, holds=[("morgan.helper", HO, "owner", True), ("morgan.second", HO, "owner", True), (M, HO, "owner", True)])
r = Rec(); r.gov("g0", v2(put(C(), ("bots", "rust.planner", "grants"), [HG()])), frm=AN)
g2c("rules-2-owner-grant-in-a-channel", r, "define.holds-owner",
    "A channel. A bot carries a grant of hail.owner: the governing hail stands, and nobody holds the act, the bot neither. The entry of the "
    "bot carries the key grants now, so it hails nobody by the rule of a bot without that key.", {"g0": ST},
    holds=[("rust.planner", HO, "owner", False), (BOB, HO, "owner", False), (AN, HO, "owner", False), ("rust.planner", HM, AN, False)])

r = orgm(owns(rust_helper=[HG()])); say(r, "n1", HE, to="owner")
g2c("rules-2-owner-held-before-the-grant-is-dropped", r, "define.holds-owner",
    "A helper that holds a grant of hail.owner sends a hail to the owner: it holds the act.", {"g0": ST, "n1": UN},
    holds=[("rust.helper", HO, "owner", True)])
r = orgm(owns(rust_helper=[HG()])); say(r, "n1", HE, to="owner"); r.gov("g1", owns(), sup="g0", after=["g0", "n1"]); say(r, "n2", HE, to="owner", after=["g1"])
g2c("rules-2-owner-not-held-once-the-grant-is-dropped", r, "define.holds-owner",
    "The same record, and a later GOVERNANCE drops the grant. The helper holds hail.owner no more. A hail to the owner that it sends after "
    "that stands in replay, which asks nobody's right to send it (define.holds): a tool that sends asks, and refuses.",
    {"g0": ST, "n1": UN, "g1": ST, "n2": UN}, head="g1", holds=[("rust.helper", HO, "owner", False)])

r = orgm(owns(rust_helper=[HG()]))
say(r, "n1", M, marker="REQUEST", to="rust.helper, rust.builder", ask="Build lane 4.")
answer(r, "y1", HE, "DONE", "n1", to="owner")
g2c("rules-2-done-to-the-owner-asks-hail-owner", r, "define.holds-answer",
    "A request of the owner is to a helper that holds a grant of hail.owner and to a builder that holds none. The helper says DONE to the "
    "word owner: a hail to the word owner asks hail.owner, which the helper holds and the builder does not. Neither holds hail.answer toward "
    "the word owner, not even for the request it answers; toward the person who asked, each does.", {"g0": ST, "n1": UN, "y1": UN},
    holds=[("rust.helper", HO, "owner", True), ("rust.helper", HA, "owner", False, {"re": "n1"}), ("rust.helper", HA, M, True, {"re": "n1"}),
           ("rust.builder", HO, "owner", False), ("rust.builder", HA, "owner", False, {"re": "n1"}), ("rust.builder", HA, M, True, {"re": "n1"})])
r = orgm(owns(rust_helper=[HG()])); say(r, "w1", HE, marker="WARNING", to="owner", keys=RCV)
g2c("rules-2-warning-to-the-owner-asks-hail-owner", r, "define.holds-warn",
    "A helper that holds a grant of hail.owner warns the word owner: it holds hail.owner, and no hail.warn toward the word owner. A builder "
    "without the grant holds neither, though it warns the bots of its own team.", {"g0": ST, "w1": UN},
    holds=[("rust.helper", HO, "owner", True), ("rust.helper", HW, "owner", False), ("rust.builder", HO, "owner", False),
           ("rust.builder", HW, "owner", False), ("rust.builder", HW, "rust.helper", True)])
r = orgm(owns(rust_helper=[HG()])); stop(r, "t1", HE, "owner")
g2c("rules-2-stop-to-the-owner-asks-hail-owner", r, "define.holds-stop",
    "A helper that holds a grant of hail.owner sends a STOP to the word owner: the act of that hail is hail.owner, which it holds, and no "
    "hail.stop goes toward the word owner. In replay the STOP is void, for a STOP is to bots and an owner is a person.",
    {"g0": ST, "t1": "h-stop"}, fact="stop-act", stops=[],
    holds=[("rust.helper", HO, "owner", True), ("rust.helper", HS, "owner", False), ("rust.builder", HO, "owner", False),
           ("rust.builder", HS, "owner", False), (M, HS, "owner", False)])


def until_case(closes):
    """A record in which a matter is opened, then a GOVERNANCE gives the helper hail.owner until that matter is closed, and the builder hail.owner until a
    matter that is not there; then the owner's hails of that matter, one for each status of closes."""
    r = orgm(owns()); opens(r, "m1", M, team="rust")
    r.gov("g1", owns(rust_helper=[HG(until=r.ref("m1"))], rust_builder=[HG(until=NOMATTER)]), sup="g0", after=["g0", "m1"])
    last = "g1"
    for i, status in enumerate(closes, 1):
        of(r, "n%d" % i, M, "m1", status=status, after=[last]); last = "n%d" % i
    return r


r = until_case([])
g2c("rules-2-owner-grant-that-ends-with-a-matter-that-is-open", r, "define.grant-in-force",
    "A helper holds hail.owner until a matter is closed, and it is open: the grant is in force. A builder's grant names a matter that is not "
    "there: it is not in force.", {"g0": ST, "m1": UN, "g1": ST}, head="g1", matters=[mat("m1", team="rust")],
    holds=[("rust.helper", HO, "owner", True), ("rust.builder", HO, "owner", False)])
r = until_case(["closed"])
g2c("rules-2-owner-grant-that-ends-with-a-matter-that-is-closed", r, "define.grant-in-force",
    "The same record, and the matter is closed: the grant has ended.", {"g0": ST, "m1": UN, "g1": ST, "n1": UN}, head="g1",
    matters=[mat("m1", team="rust", status="closed")], holds=[("rust.helper", HO, "owner", False)])
r = until_case(["closed", "open"])
g2c("rules-2-owner-grant-that-ended-does-not-come-back", r, "define.grant-in-force",
    "The matter is closed and opened again: the grant has ended and stays ended.", {"g0": ST, "m1": UN, "g1": ST, "n1": UN, "n2": UN}, head="g1",
    matters=[mat("m1", team="rust")], holds=[("rust.helper", HO, "owner", False)])
r = orgm(owns(rust_helper=[HG(earned="Three lanes delivered.")])); r.gov("g1", owns(), sup="g0", after=["g0"])
g2c("rules-2-owner-grant-earned-and-withdrawn", r, "define.holds-owner",
    "A grant of hail.owner says how it was earned, and a later GOVERNANCE takes it back: the helper holds the act no more.",
    {"g0": ST, "g1": ST}, head="g1", holds=[("rust.helper", HO, "owner", False)])
r = orgm(owns(rust_helper=[HG(earned="Three lanes delivered.")])); r.gov("g1", owns(rust_helper=[HG()]), sup="g0", after=["g0"])
g2c("rules-2-owner-grant-that-loses-its-earned-note", r, "define.holds-owner",
    "A later GOVERNANCE keeps the grant and takes the note of how it was earned away. No tool reads that note: the grant stands and is held.",
    {"g0": ST, "g1": ST}, head="g1", holds=[("rust.helper", HO, "owner", True)])

r = orgm(); say(r, "n1", HE, to="owner")
g2c("rules-2-owner-not-held-before-the-move", r, "define.holds-owner",
    "A record of rules-version 1. A helper sends a hail to the owner: it does not hold hail.owner, and no GOVERNANCE of this version can "
    "give it.", {"g0": ST, "n1": UN}, holds=[("rust.helper", HO, "owner", False)])
r = orgm(); say(r, "n1", HE, to="owner"); r.gov("g1", owns(rust_helper=[HG()]), sup="g0", after=["g0", "n1"]); say(r, "n2", HE, to="owner", after=["g1"])
g2c("rules-2-record-moves-to-rules-version-2", r, "define.version-kept",
    "The same record. A GOVERNANCE states rules-version 2 and gives the helper hail.owner: it stands and governs from where it lands. The "
    "helper holds the act.", {"g0": ST, "n1": UN, "g1": ST, "n2": UN}, head="g1", holds=[("rust.helper", HO, "owner", True)])
r = orgm(); r.gov("g1", owns(rust_helper=[HG()]), sup="g0", after=["g0"]); r.gov("g2", MO(), sup="g1", after=["g1"])
g2c("rules-2-record-cannot-go-back-to-rules-version-1", r, "rule.governance",
    "A record that has moved to rules-version 2. A later GOVERNANCE states rules-version 1: it is void, and the record stays governed by the "
    "last that stood, under which the helper holds hail.owner.", {"g0": ST, "g1": ST, "g2": VBACK}, head="g1", fact="version-kept",
    holds=[("rust.helper", HO, "owner", True)])
r = orgm(owns()); r.gov("b1", MO(), sup="g0", after=["g0"]); r.gov("g1", owns(rust_helper=[HG()]), sup="g0", after=["g0"], commit=len(r.commits) - 1)
g2c("rules-2-a-lower-rules-version-ties-with-nothing", r, "define.version-kept",
    "One commit brings two governing hails that name the head: one states rules-version 1 and lands first, one states 2. The first is void by "
    "its version, so it is in no tie: the second stands.", {"g0": ST, "b1": VBACK, "g1": ST}, head="g1", fact="version-kept",
    holds=[("rust.helper", HO, "owner", True)])
r = orgm(owns()); r.gov("g1", MO(rust_helper=[HG()]), sup="g0", after=["g0"])
g2c("rules-2-a-lower-rules-version-is-read-by-its-own-rules", r, "define.own-reading",
    "A GOVERNANCE that states rules-version 1 gives a helper hail.owner in a record of rules-version 2. Its own reading is that of the "
    "version it states, under which the grant may not stand: it is void with that code, before anything is asked of its place in the chain.",
    {"g0": ST, "g1": "h-role-act"}, head="g0", holds=[("rust.helper", HO, "owner", False)])
r = orgm(owns(rust_helper=[HG()])); r.gov("g1", put(MO(), ("record", "rules-version"), 3), sup="g0", after=["g0"]); say(r, "n1", HE, to="owner", after=["g1"])
g2c("rules-2-reader-meets-rules-version-3", r, "define.later-version",
    "A reader that holds rules 1 and 2 meets a GOVERNANCE that states rules-version 3: it and every hail after it is not judged, and the state "
    "is that of the last GOVERNANCE that stood, under which the helper holds hail.owner.",
    {"g0": ST, "g1": UNKV, "n1": UNKV}, head="g0", holds=[("rust.helper", HO, "owner", True)])
d = v2(O()); d["bots"]["rust.builder"]["grants"] = d["bots"]["rust.builder"]["grants"] + [HG()]
r = Rec(); r.gov("g0", d, by=BOTH); say(r, "n1", BU, [BUILDER], to="owner")
g2c("rules-2-record-begins-at-rules-version-2", r, "rule.genesis",
    "A record begins at rules-version 2, signed by both root keys, and its first hail already gives a builder hail.owner. The builder's signed "
    "hail to the owner stands, and it holds the act; a lead without the grant does not.", {"g0": ST, "n1": SG("rust.builder", BUILDER)},
    holds=[("rust.builder", HO, "owner", True), ("rust.planner", HO, "owner", False)])
