# The cases of the third area, third part: sessions and checkpoints of usage.
# Read by make_record_cases.py after ask_cases.py. Each expected result is written by hand. A case here names every hail of its record.
# ruff: noqa

WAKE = GR("bot.wake")


def start(r, name, frm, bot, sid, matter="m1", skills=(), **kw):
    """A START of the session sid of the bot, from the starter; it names the matter of the waiting work."""
    kw.setdefault("after", [matter])
    keys = [("bot", bot), ("session", sid), ("waiting", "Lane 4 waits for a builder.")] + [("skills", s) for s in skills]
    return r.hail(name, "START", frm, ["Start on lane 4."], keys=keys, folder="hails", to=bot, matter=matter, **kw)


def sess(r, name, marker, bot, sid, matter=None, frm=None, **kw):
    """An END, a CLAIM or a RELEASE; from the session itself where frm is not given."""
    kw.setdefault("after", [matter] if matter else ["g0"])
    return r.hail(name, marker, frm or "%s %s" % (bot, sid), ["Noted."], keys=[("bot", bot), ("session", sid)], folder="hails", to="org.coordinator",
                  matter=matter, **kw)


def forced(r, name, frm, bot, sid, re=(), **kw):
    kw.setdefault("after", list(re) or ["g0"])
    return r.hail(name, "FORCED END", frm, ["The session is ended."], keys=[("bot", bot), ("session", sid)], folder="hails", to=bot, re=tuple(re) or ("none",), **kw)


def usage(r, name, frm, bot, sid, counts, mode="cumulative", matter=None, re=(), sup=None, window=None, **kw):
    """A checkpoint of usage: counts is model -> counter -> number. window: the end of its window, where it states one."""
    kw.setdefault("after", ["g0"])
    body = ["[usage]", 'mode = "%s"' % mode] + (['window-end = "%s"' % window] if window else [])
    for model, row in counts.items():
        body += ["[models.%s]" % model] + ["%s = %d" % kv for kv in row.items()]
    return r.hail(name, "USAGE", frm, body, keys=[("bot", bot), ("session", sid)], folder="usage", to="record", matter=matter, re=tuple(re) or ("none",), sup=sup, **kw)


def wa(r, name):
    """The written-at of a hail, as it is written."""
    return next(l.split(": ", 1)[1] for l in r.hails[name]["data"].decode("utf-8").split("\n") if l.startswith("written-at: "))


def cs(name, r, rule, about, results, sessions, head="g0", **kw):
    case(name, r, rule, about, head=head, results=results, every=True, sessions=sessions, **kw)


BLD, B1, B2 = "rust.builder", "sess-b1", "sess-b2"
r = orgm(MO(rust_planner=[WAKE])); opens(r, "m1", M, mname="lane", team="rust"); start(r, "s1", PL, BLD, B1)
cs("lead-starts-a-builder-of-its-team", r, "rule.start",
   "The lead of a team holds a grant of bot.wake and starts a session of a builder of its own team: the START stands, and the session runs and holds no matter. "
   "The team has two bots of that kind; the start is of the one it names.",
   {"g0": ST, "m1": UN, "s1": UN}, [(BLD, B1, "s1", [])], carries=["sessions/007-lead-own-builder", "sessions/023-one-kind-two-bots"])
WK, SB, SR, SC, SK, SS, SE, SM = "h-wake", "h-session-bot", "h-session-reused", "h-session-cap", "h-start-skills", "h-session-sender", "h-session-ended", "h-session-matter"
FE, FS, US, UW, STIE = "h-forced-end", "h-forced-stop", "h-usage", "h-usage-withdrawal", "h-session-tie"
RST, RSE, RFE, RUS = "rule.start", "rule.session", "rule.forced-end", "rule.usage"
HLP, WAKES = "rust.helper", "bot.wake"


def lane(doc):
    """A record of the organisation with one matter of the team rust, opened by the owner."""
    r = orgm(doc); opens(r, "m1", M, mname="lane", team="rust")
    return r


r = lane(MO()); start(r, "s1", PL, BLD, B1)
cs("start-without-a-grant", r, RST, "The lead of a team holds no grant of bot.wake and starts a session of a builder of its team: void. No bot starts a session by its place alone.",
   {"g0": ST, "m1": UN, "s1": WK}, [], fact="start-may", carries=["sessions/006-lead-no-grant"])
r = lane(put(MO(rust_planner=[WAKE]), ("bots", "docs.writer"), {"answered-by": "docs", "kind": "builder"}))
start(r, "s1", PL, "docs.writer", "sess-w1"); start(r, "s2", PL, "rust.planner", "sess-p9")
cs("lead-starts-no-bot-of-another-team-and-not-itself", r, RST,
   "A lead with a grant of bot.wake starts a session of another team's builder, and one of itself: each is void. A lead's grant reaches the other bots of its own team.",
   {"g0": ST, "m1": UN, "s1": WK, "s2": WK}, [], fact="start-may", carries=["sessions/008-lead-other-builder", "sessions/009-lead-self"])
r = lane(MO(rust_planner=[GR("bot.wake", kinds=["planner"])])); start(r, "s1", PL, BLD, B1)
cs("grant-to-wake-names-kinds", r, RST, "The lead's grant of bot.wake names the kind planner. A start of a builder is void: the grant reaches bots of the kinds it names.",
   {"g0": ST, "m1": UN, "s1": WK}, [], fact="start-may", carries=["sessions/010-kinds-restrict"])
r = lane(MO(org_coordinator=[WAKE])); start(r, "s1", CO, "rust.planner", "sess-p2"); start(r, "s2", CO, BLD, B1)
cs("organisation-s-principal-starts-a-lead", r, RST,
   "The principal of the organisation's team holds a grant of bot.wake. It starts a session of another team's lead: the START stands. It starts one of that team's "
   "builder: void. Its grant reaches the leads of the other teams and the other bots of its own.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": WK}, [("rust.planner", "sess-p2", "s1", [])], fact="start-may",
   carries=["sessions/011-coordinator-lead", "sessions/012-coordinator-builder"])
r = lane(MO(org_coordinator=[WAKE], audit_auditor=[WAKE]))
start(r, "s1", M, "org.coordinator", "sess-c2"); start(r, "s2", M, "audit.auditor", "sess-a2"); start(r, "s3", CO, "audit.auditor", "sess-a3")
start(r, "s4", "audit.auditor sess-a2", BLD, "sess-b4")
cs("principals-are-an-owner-s-to-start", r, RST,
   "An owner starts a session of the principal of the organisation's team and one of the principal of the audit team: both stand. The organisation's principal, with "
   "a grant, starts one of the audit principal: void, for its grant reaches the leads of the other teams and the audit team has none. Nobody but an owner starts "
   "those two. The audit principal holds a grant of bot.wake too and starts a builder: void, for it is in no place that reaches a bot.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "s3": WK, "s4": WK},
   [("org.coordinator", "sess-c2", "s1", []), ("audit.auditor", "sess-a2", "s2", [])], fact="start-may",
   carries=["sessions/014-principal-org", "sessions/015-principal-audit", "sessions/016-owner-in-person"])
r = lane(MO(alex=[WAKE])); start(r, "s1", A, "rust.planner", "sess-p2"); start(r, "s2", A, "docs.lead", "sess-d2"); start(r, "s3", A, "org.coordinator", "sess-c3")
cs("member-starts-the-bots-of-its-teams", r, RST,
   "A member of the team rust holds a grant of bot.wake. The member starts a session of that team's lead: the START stands. The member starts one of another team's "
   "lead, and one of the organisation's principal: each is void.", {"g0": ST, "m1": UN, "s1": UN, "s2": WK, "s3": WK}, [("rust.planner", "sess-p2", "s1", [])],
   fact="start-may", carries=["deciders/020-wake-tool-planner", "deciders/021-wake-org-coordinator", "deciders/022-wake-brand-builder"])
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, "sess-x1"); start(r, "s2", PL, HLP, "sess-x1")
cs("two-bots-use-one-session-value", r, "define.sessions-there",
   "Two bots of a team are each started with the same value of session: both STARTs stand. The sessions of one bot are told apart by that value; two bots may use one.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN}, [(BLD, "sess-x1", "s1", []), (HLP, "sess-x1", "s2", [])])
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, B1); sess(r, "e1", "END", BLD, B1); start(r, "s2", PL, BLD, B1); start(r, "s3", PL, BLD, B2)
cs("session-value-is-spent", r, RST,
   "A session is started and ends itself. A START of the same value for that bot is void: the value is spent. A START of a new value stands.",
   {"g0": ST, "m1": UN, "s1": UN, "e1": UN, "s2": SR, "s3": UN}, [(BLD, B2, "s3", [])], fact="start-new")
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2)
cs("bot-has-room-for-one-session", r, RST, "The entry of a bot states no number of sessions: it has room for one. While that one runs, a second START is void.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": SC}, [(BLD, B1, "s1", [])], fact="start-room")
TWO_S = put(MO(rust_planner=[WAKE]), ("bots", BLD, "sessions"), 2)
r = lane(TWO_S); opens(r, "m2", M, mname="docs", team="rust"); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2)
sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); sess(r, "c2", "CLAIM", BLD, B2, matter="m1"); sess(r, "c3", "CLAIM", BLD, B2, matter="m2")
cs("two-sessions-of-one-bot", r, RSE,
   "The entry of a bot states two sessions, and two run. The first takes a matter with a CLAIM. The CLAIM of the second for the same matter is void: one session of "
   "a bot holds a matter at a time. Its CLAIM of another matter stands.",
   {"g0": ST, "m1": UN, "m2": UN, "s1": UN, "s2": UN, "c1": UN, "c2": SM, "c3": UN}, [(BLD, B1, "s1", ["m1"]), (BLD, B2, "s2", ["m2"])], fact="session-matter",
   carries=["sessions/024-two-sessions-two-acts"])
SKILLED = put(MO(rust_planner=[WAKE]), ("kinds", "builder", "skills"), [{"repo": "org", "path": "skills/code-review"}])
r = lane(SKILLED); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B1, skills=["org:skills/code-review"])
start(r, "s3", M, "rust.planner", "sess-p2", skills=["org:skills/code-review"])
cs("start-names-the-skills-of-its-kind", r, RST,
   "The kind builder names one skill. A START of a builder that carries no skills is void; one that names that skill stands. The kind planner names none: a START "
   "of a planner that carries a skill is void.", {"g0": ST, "m1": UN, "s1": SK, "s2": UN, "s3": SK}, [(BLD, B1, "s2", [])], fact="start-skills",
   carries=["skills/054-skill-from-state-in-force"])
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, B1); sess(r, "c1", "CLAIM", BLD, B1, matter="m1", frm="rust.builder sess-zz")
sess(r, "c2", "CLAIM", BLD, B1, matter="m1", frm="rust.helper sess-b1"); sess(r, "c3", "CLAIM", BLD, B1, matter="m1")
cs("session-hails-come-from-the-session", r, RSE,
   "A CLAIM names a running session of a bot. From another session of that bot it is void; from another bot, which states that same value of session, it is "
   "void; from the session itself it stands.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": SS, "c2": SS, "c3": UN}, [(BLD, B1, "s1", ["m1"])], fact="session-own")
r = lane(MO(rust_planner=[WAKE])); sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); start(r, "s1", PL, BLD, B1); sess(r, "e1", "END", BLD, B1); sess(r, "e2", "END", BLD, B1)
cs("hail-of-a-session-that-is-not-running", r, RSE,
   "A CLAIM of a session that was never started is void. The session is started and ends itself; its second END is void, for it runs no more.",
   {"g0": ST, "m1": UN, "c1": SE, "s1": UN, "e1": UN, "e2": SE}, [], fact="session-runs")
r = lane(MO(rust_planner=[WAKE])); opens(r, "m2", M, mname="docs", team="rust"); start(r, "s1", PL, BLD, B1); sess(r, "c1", "CLAIM", BLD, B1, matter="m1")
sess(r, "x1", "RELEASE", BLD, B1, matter="m2"); sess(r, "x2", "RELEASE", BLD, B1, matter="m1"); sess(r, "c2", "CLAIM", BLD, B1, matter="m2")
sess(r, "c3", "CLAIM", BLD, B1, matter="m2")
cs("claim-and-release", r, "define.session-does",
   "A session takes a matter. Its RELEASE of a matter it does not hold is void. It gives the first matter back and takes the second: it holds the second alone. "
   "Its second CLAIM of that matter stands and changes nothing.",
   {"g0": ST, "m1": UN, "m2": UN, "s1": UN, "c1": UN, "x1": SM, "x2": UN, "c2": UN, "c3": UN}, [(BLD, B1, "s1", ["m2"])])
r = lane(MO(rust_planner=[WAKE])); opens(r, "m2", M, mname="docs", team="rust"); start(r, "s1", PL, BLD, B1)
sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); sess(r, "c2", "CLAIM", BLD, B1, matter="m2", commit=same(r))
sess(r, "x1", "RELEASE", BLD, B1, matter="m1"); sess(r, "c3", "CLAIM", BLD, B1, matter="m1", commit=same(r))
cs("claims-of-one-session-in-one-turn", r, "define.close-tie",
   "One commit brings two CLAIMs of one session, each of another matter, and neither names the other in after: both stand, for two hails that give a session "
   "matters are in no tie over the session. A second commit brings a RELEASE and a CLAIM of one of those matters from that session: both would change the hold "
   "of the bot on that matter. A tie: neither stands, and the session holds both matters still.",
   {"g0": ST, "m1": UN, "m2": UN, "s1": UN, "c1": UN, "c2": UN, "x1": (STIE, "c3"), "c3": (STIE, "x1")}, [(BLD, B1, "s1", ["m1", "m2"])], asks=[])
r = lane(MO(rust_planner=[WAKE, GR("hail.stop", to=["rust.*"])])); start(r, "s1", PL, BLD, B1); forced(r, "f1", "rust.helper sess-1", BLD, B1)
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", "lane-9")]); forced(r, "f1b", PL, BLD, B1, re=["t1"]); forced(r, "f2", PL, BLD, B1)
cs("forced-end-of-a-session-that-holds-nothing", r, RFE,
   "A session runs and holds no matter. A FORCED END from a bot that may not stop its bot is void. One from the lead, which holds a grant of hail.stop over its "
   "team, that names a STOP is void: where nothing is held, no STOP is named. One that names none stands: the session is ended.",
   {"g0": ST, "m1": UN, "s1": UN, "f1": FE, "t1": UN, "f1b": FS, "f2": UN}, [], fact="forced-may")
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, B1); sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); forced(r, "f1", M, BLD, B1)
say(r, "t0", M, marker="STOP", to=HLP, keys=[("subject", r.ref("m1"))]); forced(r, "f2", M, BLD, B1, re=["t0"])
say(r, "t2", M, marker="STOP", to=BLD, keys=[("subject", "lane-9")]); forced(r, "f2b", M, BLD, B1, re=["t2"])
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1"))]); forced(r, "f2c", M, BLD, B1, re=["t1", "c1"], after=["t1", "c1"]); forced(r, "f3", M, BLD, B1, re=["t1"])
cs("forced-end-needs-a-stop-over-what-is-held", r, RFE,
   "A session holds a matter. The owner's FORCED END that names no STOP is void. One that names a STOP to another bot is void, and so is one that names a STOP "
   "to this bot over another thing. The owner stops the bot over that matter. A FORCED END that names this STOP and, beside it, a hail that is no STOP is void: "
   "its re names STOPs alone. The FORCED END that names this STOP alone stands: the session is ended and holds nothing.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": UN, "f1": FS, "t0": UN, "f2": FS, "t2": UN, "f2b": FS, "t1": UN, "f2c": FS, "f3": UN}, [], fact="forced-stop",
   stops=["t0", "t2", "t1"])
r = lane(MO()); forced(r, "f1", M, BLD, B1)
cs("forced-end-of-a-session-that-is-not-running", r, RFE, "A FORCED END names a session that was never started: void.", {"g0": ST, "m1": UN, "f1": SE}, [],
   fact="forced-runs")
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); sess(r, "c1", "CLAIM", BLD, B1, matter="m1")
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1"))]); answer(r, "d1", "rust.builder sess-b2", "DONE", "t1", to=M)
say(r, "t2", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1"))]); answer(r, "d2", "rust.builder sess-b1", "DONE", "t2", to=M)
cs("stop-is-answered-by-the-session-that-holds-its-subject", r, "define.owed-closes",
   "Two sessions of a bot run, and the first holds a matter. The owner stops the bot over that matter. The DONE of the second session stands and closes nothing: "
   "the bot still owes for that STOP. A second STOP over the matter is answered by the session that holds it: nothing is owed for it.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "t1": UN, "d1": UN, "t2": UN, "d2": UN}, [(BLD, B1, "s1", ["m1"]), (BLD, B2, "s2", [])],
   stops=["t1", "t2"], owed=[("t1", BLD, "done")])
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); sess(r, "c1", "CLAIM", BLD, B1, matter="m1")
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1"))]); sess(r, "e1", "END", BLD, B1, after=["t1"])
answer(r, "d1", "rust.builder sess-b2", "DONE", "t1", to=M, after=["t1"], commit=same(r))
cs("stop-answered-in-the-turn-in-which-its-holder-ends", r, "define.owed-closes",
   "Two sessions of a bot run, and the first holds a matter. The owner stops the bot over that matter. One commit brings the END of the first session and a DONE "
   "to the STOP from the second, and neither names the other in after: one turn. Both stand. The DONE finds the first session holding the matter, as it did "
   "before the turn, and closes nothing: the bot still owes for the STOP, whichever of the two paths comes first.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "t1": UN, "e1": UN, "d1": UN}, [(BLD, B2, "s2", [])], stops=["t1"], owed=[("t1", BLD, "done")])
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); sess(r, "c1", "CLAIM", BLD, B2, matter="m1")
r.gov("g1", MO(rust_planner=[WAKE]), sup="g0", after=["g0"]); sess(r, "c2", "CLAIM", BLD, B2, matter="m1", after=["g1", "m1"]); start(r, "s3", PL, BLD, B2, after=["g1", "m1"])
cs("governing-hail-ends-the-sessions-beyond-the-cap", r, "define.session-ends-with",
   "A bot may run two sessions, and two run; the second holds a matter. A governing hail states one session no more: the session that started last ends there, and "
   "holds nothing. Its CLAIM is void, and its value is spent: a START of it is void.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "g1": ST, "c2": SE, "s3": SR}, [(BLD, B1, "s1", [])], head="g1")
B3, B4 = "sess-b3", "sess-b4"
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); start(r, "s3", PL, BLD, B3); sess(r, "e1", "END", BLD, B1); start(r, "s4", PL, BLD, B4)
cs("room-for-two-sessions-fills-and-frees", r, RST,
   "The entry of a bot states two sessions. Two STARTs stand; a third is void while both run. One of the two ends itself, and a START of a new value stands: "
   "the room is counted on the sessions that run where the START lands.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "s3": SC, "e1": UN, "s4": UN}, [(BLD, B2, "s2", []), (BLD, B4, "s4", [])], fact="start-room")
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); r.gov("g1", MO(rust_planner=[WAKE]), sup="g0", after=["g0"])
start(r, "s3", PL, BLD, B3, after=["g1", "m1"]); sess(r, "e1", "END", BLD, B1, after=["g1"]); start(r, "s4", PL, BLD, B4, after=["g1", "m1"])
cs("room-after-a-governing-hail-lowers-it", r, RST,
   "A bot may run two sessions, and two run. A governing hail states one session no more: the session that started last ends there. A START of a new value is "
   "void, for one session runs and the room is one. That session ends itself, and a START of a new value stands.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "g1": ST, "s3": SC, "e1": UN, "s4": UN}, [(BLD, B4, "s4", [])], head="g1", fact="start-room")
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); r.gov("g1", TWO_S, sup="g0", after=["g0"])
start(r, "s3", PL, BLD, B3, after=["g1", "m1"])
cs("room-after-a-governing-hail-raises-it", r, RST,
   "The entry of a bot states no number of sessions, and one runs: a second START is void. A governing hail states two sessions. A START of a new value "
   "stands: the room is that of the governing state where the START lands.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": SC, "g1": ST, "s3": UN}, [(BLD, B1, "s1", []), (BLD, B3, "s3", [])], head="g1", fact="start-room")
r = Rec(); r.gov("g0", CH3, frm=AN); opens(r, "m1", AN, mname="lane"); start(r, "s1", BOB, "rust.planner", "sess-r2"); start(r, "s2", AN, "ana.helper", "sess-h2")
start(r, "s3", AN, "rust.planner", "sess-r3")
cs("person-starts-the-bot-that-answers-to-them", r, "define.wake",
   "A channel. A member starts a session of the bot that answers to them, and the host one of the host's own bot: both stand. The host starts one of the member's "
   "bot: void. A channel has no owner over everybody's bots.", {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "s3": WK},
   [("rust.planner", "sess-r2", "s1", []), ("ana.helper", "sess-h2", "s2", [])],
   holds=[(BOB, WAKES, "rust.planner", True), (AN, WAKES, "rust.planner", False), (AN, WAKES, "ana.helper", True), ("ana.helper", WAKES, "rust.planner", False)])
r = orgm(MO(rust_planner=[WAKE], org_coordinator=[WAKE], alex=[GR("bot.wake", **{"in": ["rust"]})]))
cx("who-may-start-whom", r, "define.wake",
   "An organisation. The lead of a team, the organisation's principal and a member each hold a grant of bot.wake. The lead reaches the other bots of its team. The "
   "principal reaches the leads of the other teams and no builder of theirs. The member reaches the bots of the team its grant names. An owner starts every bot, the "
   "two principals too, and nobody else starts those. A bot without a grant starts nobody.", {"g0": ST},
   holds=[("rust.planner", WAKES, BLD, True), ("rust.planner", WAKES, HLP, True), ("rust.planner", WAKES, "docs.lead", False), ("rust.planner", WAKES, "rust.planner", False),
          ("org.coordinator", WAKES, "rust.planner", True), ("org.coordinator", WAKES, "docs.lead", True), ("org.coordinator", WAKES, BLD, False),
          ("org.coordinator", WAKES, "audit.auditor", False), (M, WAKES, "org.coordinator", True), (M, WAKES, "audit.auditor", True), (A, WAKES, "rust.planner", True),
          (A, WAKES, BLD, True), (A, WAKES, "docs.lead", False), (HLP, WAKES, BLD, False), (M, WAKES, "ghost.bot", False)])
r = lane(put(MO(rust_planner=[WAKE]), ("bots", HLP, "sessions"), 2)); start(r, "s1", PL, HLP, "sess-h1"); start(r, "s2", PL, HLP, "sess-h2", commit=same(r))
start(r, "s3", PL, HLP, "sess-h3"); start(r, "s4", PL, HLP, "sess-h4", after=["m1", "s3"], commit=same(r)); start(r, "s5", PL, BLD, B1, commit=same(r))
cs("two-starts-of-one-bot-in-one-turn", r, RST,
   "A bot has room for two sessions. One commit brings two STARTs of it, and neither names the other in after: one turn. A tie, and neither stands, whatever "
   "room the bot has: which of the two started first, nothing but the bytes of their paths could say. The next commit brings two STARTs of it again, and the "
   "second names the first in after: it is of the next turn, and both stand. A START of another bot in that commit is in no tie with them.",
   {"g0": ST, "m1": UN, "s1": (STIE, "s2"), "s2": (STIE, "s1"), "s3": UN, "s4": UN, "s5": UN},
   [(HLP, "sess-h3", "s3", []), (HLP, "sess-h4", "s4", []), (BLD, B1, "s5", [])], fact="start-no-tie")
r = lane(TWO_S); say(r, "n1", PL); start(r, "s1", PL, BLD, B1, commit=same(r)); start(r, "s2", PL, BLD, B2, after=["m1", "n1"], commit=same(r)); first(r, "s2")
r.gov("g1", MO(rust_planner=[WAKE]), sup="g0", after=["g0"])
cs("lowered-cap-ends-the-session-of-the-later-turn", r, "define.session-ends-with",
   "A bot may run two sessions. One commit brings a plain hail and two STARTs of that bot. The second START names the plain hail in after and lies at the "
   "earliest path: it lands before the first START and is of the later turn. Both stand. A governing hail then states one session no more. The session whose "
   "START is of the later turn ends, though its file landed first.",
   {"g0": ST, "m1": UN, "n1": UN, "s2": UN, "s1": UN, "g1": ST}, [(BLD, B1, "s1", [])], head="g1")
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, B1); sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); sess(r, "e1", "END", BLD, B1, commit=same(r))
sess(r, "e2", "END", BLD, B1); forced(r, "f1", M, BLD, B1, commit=same(r))
cs("end-beside-a-claim-in-one-turn", r, RSE,
   "One commit brings a CLAIM and an END of one session. A hail that ends a session is in a tie with one that gives it a matter: neither stands, and the session "
   "runs on and holds nothing. The next commit brings its END and an owner's FORCED END: two hails that end one session say the same, and both stand.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": (STIE, "e1"), "e1": (STIE, "c1"), "e2": UN, "f1": UN}, [], fact="session-no-tie")
r = lane(MO(rust_planner=[WAKE])); start(r, "s1", PL, BLD, B1); sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); forced(r, "f1", M, BLD, B1, commit=same(r))
cs("forced-end-beside-a-claim-in-one-turn", r, RFE,
   "One commit brings a session's CLAIM and an owner's FORCED END of that session, which names no STOP. Each is held against the state before its turn, where the "
   "session holds nothing: both hold their rules, and they are in a tie. Neither stands.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": (STIE, "f1"), "f1": (STIE, "c1")}, [(BLD, B1, "s1", [])], fact="forced-no-tie")
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B1)
cs("session-that-runs-is-not-started-again", r, RST, "A bot has room for two sessions, and one runs. A START of the value that runs is void: a value names one session of a bot, once.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": SR}, [(BLD, B1, "s1", [])], fact="start-new")
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); sess(r, "c2", "CLAIM", BLD, B2, matter="m1", commit=same(r))
cs("two-sessions-claim-one-matter-in-one-turn", r, "define.close-tie",
   "Two sessions of one bot run. One commit brings a CLAIM of one matter from each, and neither names the other in after: both would change that bot's hold on the "
   "matter. A tie: neither stands, and neither session holds it.", {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": (STIE, "c2"), "c2": (STIE, "c1")},
   [(BLD, B1, "s1", []), (BLD, B2, "s2", [])], asks=[])
r = lane(MO(rust_planner=[GR("bot.wake", until=NOMATTER), GR("hail.stop", to=["rust.*"], until=NOMATTER)])); start(r, "s1", PL, BLD, B1); start(r, "s2", M, BLD, B1)
forced(r, "f1", PL, BLD, B1)
cs("grant-that-has-ended-starts-and-stops-nothing", r, RST,
   "The lead's grants of bot.wake and of hail.stop each end with a matter that the record does not have: neither is in force. Its START is void. The owner starts "
   "the session, and the lead's FORCED END of it is void.", {"g0": ST, "m1": UN, "s1": WK, "s2": UN, "f1": FE}, [(BLD, B1, "s2", [])], fact="start-may")
r = lane(MO()); start(r, "s1", M, "ghost.bot", "sess-g1")
cs("start-of-no-bot", r, RST, "A START names a bot that the record does not have: void, an owner's too.", {"g0": ST, "m1": UN, "s1": SB}, [], fact="start-bot")

# ---------------------------------------------------------------------------------------------
# Checkpoints of usage
# ---------------------------------------------------------------------------------------------
FAB, SELF1 = "model-a", "rust.builder sess-b1"


def cu(name, r, rule, about, results, checkpoints, head="g0", **kw):
    case(name, r, rule, about, head=head, results=results, every=True, checkpoints=checkpoints, **kw)


r = lane(MO()); usage(r, "u1", SELF1, BLD, B1, {FAB: {"input": 100, "output": 10}}, matter="m1", after=["m1"])
usage(r, "u2", SELF1, BLD, B1, {FAB: {"input": 250, "output": 30}}, window="2026-12-09T09:30:00Z")
cu("usage-of-a-session", r, RUS,
   "A session files two checkpoints of running totals for itself; the record holds no START of it. Both stand. The first adds what it states; the second adds what "
   "each counter has grown. The first is of the time it was written at; the second states the end of its window, and is of that time.",
   {"g0": ST, "m1": UN, "u1": UN, "u2": UN},
   [("u1", BLD, B1, BLD, "cumulative", "m1", [], wa(r, "u1"), {FAB: {"input": 100, "output": 10}}, []),
    ("u2", BLD, B1, BLD, "cumulative", None, [], "2026-12-09T09:30:00Z", {FAB: {"input": 150, "output": 20}}, [])])
r = lane(MO()); usage(r, "u1", SELF1, BLD, B1, {FAB: {"input": 100, "output": 10, "requests": 4}}); usage(r, "u2", SELF1, BLD, B1, {FAB: {"input": 150, "output": 12}})
usage(r, "u3", SELF1, BLD, B1, {FAB: {"input": 180, "output": 25, "requests": 9}})
cu("counter-left-out-of-a-checkpoint", r, "define.usage-adds",
   "Three checkpoints of running totals of one session. The second leaves out a counter that the first stated. The third states it again: that counter adds what "
   "it has grown since the last checkpoint that stated it, the others what they have grown since the second, and no checkpoint is marked.",
   {"g0": ST, "m1": UN, "u1": UN, "u2": UN, "u3": UN},
   [("u1", BLD, B1, BLD, "cumulative", None, [], wa(r, "u1"), {FAB: {"input": 100, "output": 10, "requests": 4}}, []),
    ("u2", BLD, B1, BLD, "cumulative", None, [], wa(r, "u2"), {FAB: {"input": 50, "output": 2}}, []),
    ("u3", BLD, B1, BLD, "cumulative", None, [], wa(r, "u3"), {FAB: {"input": 30, "output": 13, "requests": 5}}, [])])
r = lane(MO()); usage(r, "u1", SELF1, BLD, B1, {FAB: {"input": 100, "output": 10}}); usage(r, "u2", SELF1, BLD, B1, {FAB: {"input": 150, "output": 12}}, commit=same(r))
usage(r, "u3", SELF1, BLD, B1, {FAB: {"input": 200, "output": 20}}); usage(r, "u4", SELF1, BLD, B1, {FAB: {"input": 7, "output": 1}}, mode="delta", commit=same(r))
cu("two-running-totals-of-one-session-in-one-turn", r, "define.close-tie",
   "One commit brings two running totals of one session, and neither names the other in after: one turn. Which of the two came first, nothing but the bytes of "
   "their paths could say, and what each adds would hang on it. A tie: neither counts. The next commit brings a running total and beside it a difference for "
   "that session: a difference adds what it states, whatever came before, and the two are in no tie. Both stand; the session mixes the two modes, and each is marked.",
   {"g0": ST, "m1": UN, "u1": (STIE, "u2"), "u2": (STIE, "u1"), "u3": UN, "u4": UN},
   [("u3", BLD, B1, BLD, "cumulative", None, [], wa(r, "u3"), {FAB: {"input": 200, "output": 20}}, ["mode-mix"]),
    ("u4", BLD, B1, BLD, "delta", None, [], wa(r, "u4"), {FAB: {"input": 7, "output": 1}}, ["mode-mix"])], asks=[])
r = lane(MO()); say(r, "n1", PL); usage(r, "u1", SELF1, BLD, B1, {FAB: {"input": 100, "output": 10}}, commit=same(r))
usage(r, "u2", SELF1, BLD, B1, {FAB: {"input": 150, "output": 12}}, after=["g0", "n1"], commit=same(r)); first(r, "u2")
cu("running-totals-in-two-turns-of-one-commit", r, "define.usage-adds",
   "One commit brings a plain hail and two running totals of one session. The second total names the plain hail in after and lies at the earlier path: it lands "
   "before the first total and is of the later turn. The totals are taken by turns and not as their files landed: the first adds all it states, the second what "
   "each counter has grown, and neither is marked.",
   {"g0": ST, "m1": UN, "n1": UN, "u2": UN, "u1": UN},
   [("u2", BLD, B1, BLD, "cumulative", None, [], wa(r, "u2"), {FAB: {"input": 50, "output": 2}}, []),
    ("u1", BLD, B1, BLD, "cumulative", None, [], wa(r, "u1"), {FAB: {"input": 100, "output": 10}}, [])])
r = lane(MO()); start(r, "s1", M, BLD, B1); sess(r, "c1", "CLAIM", BLD, B1, matter="m1"); say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1"))])
ask(r, "q1", SELF1, kind="allow-once", options=(), re=("t1",), after=["t1"]); dec(r, "d1", M, "q1", "yes", to=BLD); forced(r, "f1", M, BLD, B1, re=["t1"])
cs("lifted-stop-serves-no-forced-end", r, RFE,
   "A session holds a matter, and the owner stops its bot over that matter. The session asks to be allowed once, naming the STOP, and the owner says yes: the "
   "STOP is lifted. A FORCED END that names it is void, for the STOP is not in force. The session runs on and holds the matter.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": UN, "t1": UN, "q1": UN, "d1": UN, "f1": FS}, [(BLD, B1, "s1", ["m1"])], fact="forced-stop", stops=[],
   asks=[("q1", "closed", "d1")])
r = lane(MO()); start(r, "s1", M, HLP, "sess-h1"); sess(r, "c1", "CLAIM", HLP, "sess-h1", matter="m1"); r.gov("g1", cut(MO(), ("bots", HLP)), sup="g0", after=["g0"])
cs("governing-hail-that-drops-a-bot-ends-its-sessions", r, "define.session-ends-with",
   "A session of a bot runs and holds a matter. A governing hail states the record without that bot: the session ends there, and nothing is held.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": UN, "g1": ST}, [], head="g1")
TWO_P = put(P(), ("bots", "morgan.second"), {"answered-by": "person.morgan"})
r = Rec(); r.gov("g0", TWO_P); opens(r, "m1", M, mname="lane"); start(r, "s1", M, "morgan.helper", "sess-h2"); start(r, "s2", "morgan.second sess-1", "morgan.helper", "sess-h3")
usage(r, "u1", "morgan.helper sess-h2", "morgan.helper", "sess-h2", {FAB: {"input": 1, "output": 1}}, mode="delta")
usage(r, "u2", M, "morgan.helper", "sess-h2", {FAB: {"input": 1, "output": 1}}, mode="delta")
usage(r, "u3", "morgan.second sess-1", "morgan.helper", "sess-h2", {FAB: {"input": 1, "output": 1}}, mode="delta")
cs("sessions-and-usage-in-a-personal-record", r, "define.wake",
   "A personal record with two bots of its owner. The owner starts a session of the first: the START stands. The second bot starts one of the first: void, for "
   "in a personal record the owner alone starts a bot. The first bot files a checkpoint for itself, and the owner files one for it: both stand. The second "
   "bot files one for the first: void.", {"g0": ST, "m1": UN, "s1": UN, "s2": WK, "u1": UN, "u2": UN, "u3": US},
   [("morgan.helper", "sess-h2", "s1", [])],
   checkpoints=[(n, "morgan.helper", "sess-h2", by, "delta", None, [], wa(r, n), {FAB: {"input": 1, "output": 1}}, []) for n, by in (("u1", "morgan.helper"), ("u2", M))],
   holds=[(M, WAKES, "morgan.helper", True), (M, WAKES, "morgan.second", True), ("morgan.second", WAKES, "morgan.helper", False),
          ("morgan.helper", WAKES, "morgan.helper", False)])
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2); sess(r, "c1", "CLAIM", BLD, B1, matter="m1")
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1")), ("receipt", "received")]); answer(r, "v2", "rust.builder sess-b2", "RECEIVED", "t1", to=M)
cs("receipt-of-a-stop-from-a-session-that-does-not-hold-its-subject", r, "define.owed-closes",
   "Two sessions of a bot run, and the first holds a matter. The owner stops the bot over that matter and asks for a receipt. The RECEIVED of the second "
   "session stands and closes nothing: the receipt and the DONE are owed still, for the session that holds the matter alone answers.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "t1": UN, "v2": UN}, [(BLD, B1, "s1", ["m1"]), (BLD, B2, "s2", [])], stops=["t1"],
   owed=[("t1", BLD, "received"), ("t1", BLD, "done")])
OTHER_A = "7" * 64 + "/20261208T0900Z-person.zoe-a2b3c4 " + "5" * 64
OTHER_B = "8" * 64 + "/20261208T0901Z-person.zoe-b2b3c4 " + "6" * 64
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2)
sess(r, "c1", "CLAIM", BLD, B1, matter=OTHER_A, after=["g0"]); sess(r, "c2", "CLAIM", BLD, B2, matter=OTHER_B, after=["g0"])
sess(r, "x1", "RELEASE", BLD, B1, matter=OTHER_B, after=["g0"]); sess(r, "c3", "CLAIM", BLD, B2, matter=OTHER_A, after=["g0"])
sess(r, "x2", "RELEASE", BLD, B1, matter=OTHER_A, after=["g0"])
cs("sessions-hold-matters-of-other-records", r, RSE,
   "Two sessions of one bot each take a matter of another record, each written with the id of its record: both CLAIMs stand, for they are two matters. The "
   "first session's RELEASE of the second's matter is void: it does not hold it. The second session's CLAIM of the first's matter is void: another session of "
   "the bot holds it. The first session then gives its own matter back, and holds nothing.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "c2": UN, "x1": SM, "c3": SM, "x2": UN},
   [(BLD, B1, "s1", []), (BLD, B2, "s2", [OTHER_B])], fact="session-matter")
r = lane(TWO_S); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2)
sess(r, "c1", "CLAIM", BLD, B1, matter=OTHER_A, after=["g0"]); sess(r, "c2", "CLAIM", BLD, B2, matter=OTHER_B, after=["g0"], commit=same(r))
sess(r, "x1", "RELEASE", BLD, B1, matter=OTHER_A, after=["g0"]); sess(r, "c3", "CLAIM", BLD, B2, matter=OTHER_A, after=["g0"], commit=same(r))
cs("two-matters-of-other-records-in-one-turn", r, "define.close-tie",
   "One commit brings two CLAIMs of two sessions of one bot, each of another matter of another record, and neither names the other in after: they are two "
   "matters and two sessions, no tie, and both stand. A second commit brings the first session's RELEASE of its matter and the second session's CLAIM of that "
   "same matter. The CLAIM finds the matter held by the other session, as it was before the turn: it is void by that fact and so in no tie, and the RELEASE "
   "stands.", {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "c2": UN, "x1": UN, "c3": SM},
   [(BLD, B1, "s1", []), (BLD, B2, "s2", [OTHER_B])], asks=[])
r = lane(TWO_S); start(r, "s1", M, BLD, B1); start(r, "s2", M, BLD, B2); sess(r, "c1", "CLAIM", BLD, B1, matter=OTHER_A, after=["g0"])
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", "crates/hail")]); forced(r, "f1", M, BLD, B1, re=["t1"]); answer(r, "d2", "rust.builder sess-b2", "DONE", "t1", to=M)
say(r, "t2", M, marker="STOP", to=BLD, keys=[("subject", OTHER_A)]); forced(r, "f2", M, BLD, B1, re=["t2"])
cs("stop-over-plain-words-is-over-no-held-matter", r, RFE,
   "A session holds a matter of another record. The owner stops its bot, and the subject of the STOP is plain words with a slash in them. A FORCED END of the "
   "session that names this STOP is void: the STOP is over nothing that the session holds. And the DONE of another session of the bot closes what the bot owes "
   "for the STOP: no session holds its subject. The owner then stops the bot over the matter of the other record, written as the CLAIM wrote it: the FORCED END "
   "that names this STOP stands.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "t1": UN, "f1": FS, "d2": UN, "t2": UN, "f2": UN}, [(BLD, B2, "s2", [])], fact="forced-stop",
   stops=["t1", "t2"], owed=[("t2", BLD, "done")])
r = lane(TWO_S); start(r, "s1", M, BLD, B1); start(r, "s2", M, BLD, B2); sess(r, "c1", "CLAIM", BLD, B1, matter=OTHER_A, after=["g0"])
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", hashlib.sha256(r.hails["g0"]["data"]).hexdigest() + "/" + OTHER_A)]); forced(r, "f1", M, BLD, B1, re=["t1"])
answer(r, "d2", "rust.builder sess-b2", "DONE", "t1", to=M)
cs("id-of-this-record-before-a-matter-of-another-record-is-no-reference", r, RFE,
   "A session holds a matter of another record. The subject of the owner's STOP writes the id of this record before the reference of that matter: words, and "
   "the reference of no matter. A FORCED END of the session that names this STOP is void: the STOP is over nothing that the session holds. And the DONE of "
   "another session of the bot closes what the bot owes for it.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "c1": UN, "t1": UN, "f1": FS, "d2": UN}, [(BLD, B1, "s1", [OTHER_A]), (BLD, B2, "s2", [])], fact="forced-stop",
   stops=["t1"], owed=[])
r = lane(MO()); start(r, "s1", M, BLD, B1); HERE_M1 = hashlib.sha256(r.hails["g0"]["data"]).hexdigest() + "/" + r.ref("m1")
sess(r, "c1", "CLAIM", BLD, B1, matter=HERE_M1, after=["m1"]); usage(r, "u1", "rust.builder sess-b1", BLD, B1, {"model-a": {"input": 1, "output": 1}}, mode="delta", matter=HERE_M1, after=["m1"])
cs("matter-of-this-record-is-given-without-the-id-of-the-record", r, "define.session-does",
   "A CLAIM and a USAGE each write a matter of this record with the id of the record before its reference. Both stand. What replay gives names the matter "
   "without that id: in what the session holds, and in the checkpoint.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": UN, "u1": UN}, [(BLD, B1, "s1", ["m1"])],
   checkpoints=[("u1", BLD, B1, BLD, "delta", "m1", [], wa(r, "u1"), {"model-a": {"input": 1, "output": 1}}, [])])
r = lane(MO()); start(r, "s1", M, BLD, B1)
sess(r, "c1", "CLAIM", BLD, B1, matter=hashlib.sha256(r.hails["g0"]["data"]).hexdigest() + "/" + r.ref("m1"), after=["m1"])
say(r, "t1", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1"))]); forced(r, "f1", M, BLD, B1, re=["t1"])
cs("held-matter-written-with-the-id-of-this-record", r, "define.session-does",
   "A session takes a matter of this record, and its CLAIM writes the reference with the id of the record before it. The owner's STOP names that matter "
   "without the id. They are one matter: the FORCED END that names the STOP stands.",
   {"g0": ST, "m1": UN, "s1": UN, "c1": UN, "t1": UN, "f1": UN}, [], stops=["t1"])
r = lane(MO()); say(r, "a0", PL)
r.gov("g1", cut(MO(), ("bots", BLD)), sup="g0", after=["g0", "a0"], commit=same(r)); r.gov("g2", MO(), sup="g1", after=["g1"], commit=same(r))
start(r, "s1", M, BLD, B1, commit=same(r))
cs("governing-hails-inside-a-commit-end-no-session-there", r, "define.session-ends-with",
   "One commit brings a plain hail, a governing hail that names it in after and states the record without the builder, a second governing hail that states "
   "the record with the builder again, and a START of the builder, which lands last. The START finds the builder in the governing state where it lands, and "
   "stands. At the end of the commit the record has the builder: the session runs.",
   {"g0": ST, "m1": UN, "a0": UN, "g1": ST, "g2": ST, "s1": UN}, [(BLD, B1, "s1", [])], head="g2")
r = lane(TWO_S); start(r, "s2", M, BLD, B2); start(r, "s1", M, BLD, B1); sess(r, "c1", "CLAIM", BLD, B1, matter="m1")
say(r, "t0", M, marker="STOP", to=BLD, keys=[("subject", r.ref("m1"))]); say(r, "a0", PL)
r.gov("g1", MO(rust_planner=[WAKE]), sup="g0", after=["g0", "a0"], commit=same(r))
answer(r, "d2", "rust.builder sess-b2", "DONE", "t0", to=M, after=["t0"], commit=same(r)); answer(r, "d3", "rust.builder sess-b2", "DONE", "t0", to=M, after=["t0", "g1"])
cs("lowered-cap-ends-a-session-at-the-end-of-its-commit", r, "define.session-ends-with",
   "Two sessions of a bot run; the one that started last holds a matter, and the owner has stopped the bot over it. One commit brings a plain hail, a governing "
   "hail that names it in after and states one session no more, and a DONE to the STOP from the session that holds nothing. Inside the commit no session is "
   "ended: the DONE finds the other session holding the matter and closes nothing. At the end of the commit the session that started last ends. In the next "
   "commit the same session's DONE closes what the bot owes: no session holds the matter any more.",
   {"g0": ST, "m1": UN, "s2": UN, "s1": UN, "c1": UN, "t0": UN, "a0": UN, "g1": ST, "d2": UN, "d3": UN}, [(BLD, B2, "s2", [])], head="g1", stops=["t0"], owed=[])
r = lane(TWO_S); start(r, "s2", M, BLD, B2); start(r, "s1", M, BLD, B1); say(r, "a0", PL)
r.gov("g1", MO(rust_planner=[WAKE]), sup="g0", after=["g0", "a0"], commit=same(r)); sess(r, "e2", "END", BLD, B2, after=["s1"], commit=same(r))
sess(r, "c1", "CLAIM", BLD, B1, matter="m1", after=["s1", "m1"], commit=same(r)); sess(r, "c2", "CLAIM", BLD, B1, matter="m1", after=["g1", "e2", "c1", "m1"])
cs("session-that-a-commit-leaves-running-stays-so", r, "define.session-ends-with",
   "Two sessions of a bot run. One commit brings a plain hail, a governing hail that names it in after and states one session no more, the END of the first "
   "session and a CLAIM of the second. Inside the commit the governing hail ends no session: the CLAIM stands. At the end of the commit one session runs, and "
   "the bot has no more than stated: none ends. In the next commit that session claims the matter again, and holds it.",
   {"g0": ST, "m1": UN, "s2": UN, "s1": UN, "a0": UN, "g1": ST, "e2": UN, "c1": UN, "c2": UN}, [(BLD, B1, "s1", ["m1"])], head="g1")
r = lane(MO()); forced(r, "f1", M, "ghost.bot", "sess-g1")
cs("forced-end-of-no-bot", r, RFE, "A FORCED END names a bot that the record does not have: void.", {"g0": ST, "m1": UN, "f1": FE}, [], fact="forced-may")
ONE = {FAB: {"input": 1, "output": 1}}
NOT_THERE = "20261208T0900Z-person.zoe-a2b3c4 " + "5" * 64
r = lane(MO()); usage(r, "u1", SELF1, BLD, B1, ONE, mode="delta", re=[NOT_THERE])
cu("usage-names-a-hail-that-is-not-there", r, "define.usage-does",
   "A checkpoint names in re a hail that the record does not have. Replay asks nothing of the re of a USAGE: it stands, and what replay gives names that "
   "reference as it is written.", {"g0": ST, "m1": UN, "u1": UN}, [("u1", BLD, B1, BLD, "delta", None, [NOT_THERE], wa(r, "u1"), ONE, [])])
r = lane(MO()); usage(r, "u1", SELF1, BLD, B1, ONE, mode="delta", matter=OTHER_A, after=["g0"])
cu("usage-names-a-matter-of-another-record", r, "define.usage-does",
   "A checkpoint names a matter of another record, written with the id of that record. It stands, and what replay gives names that matter so.",
   {"g0": ST, "m1": UN, "u1": UN}, [("u1", BLD, B1, BLD, "delta", OTHER_A, [], wa(r, "u1"), ONE, [])])
r = orgm(put(MO(org_coordinator=[WAKE]), ("people", "zoe"), {"role": "member", "teams": ["docs"]})); usage(r, "u1", SELF1, BLD, B1, ONE, mode="delta"); usage(r, "u2", PL, BLD, B1, ONE, mode="delta")
usage(r, "u3", A, BLD, B1, ONE, mode="delta"); usage(r, "u4", M, BLD, B1, ONE, mode="delta"); usage(r, "u5", "docs.lead sess-1", BLD, B1, ONE, mode="delta")
usage(r, "u6", CO, BLD, B1, ONE, mode="delta"); usage(r, "u7", "person.zoe", BLD, B1, ONE, mode="delta"); usage(r, "u8", CO, "rust.planner", "sess-p9", ONE, mode="delta")
cu("who-may-send-a-usage", r, RUS,
   "Checkpoints for one session of a builder. From the session itself, from the filer of its team, from a member of its team and from an owner each stands. From the "
   "lead of another team, from the organisation's principal, which is filer of another team and may not start that bot, and from a member of another team each is void. "
   "The organisation's principal holds a grant of bot.wake and may start the lead of that team: its checkpoint for a session of the lead stands.",
   {"g0": ST, "u1": UN, "u2": UN, "u3": UN, "u4": UN, "u5": US, "u6": US, "u7": US, "u8": UN},
   [(n, BLD, B1, by, "delta", None, [], wa(r, n), ONE, []) for n, by in (("u1", BLD), ("u2", "rust.planner"), ("u3", A), ("u4", M))]
   + [("u8", "rust.planner", "sess-p9", "org.coordinator", "delta", None, [], wa(r, "u8"), ONE, [])], fact="usage-sender")
r = orgm(MO()); usage(r, "u1", M, "ghost.bot", "sess-g1", ONE)
cu("usage-of-no-bot", r, RUS, "A checkpoint names a bot that the record does not have: void.", {"g0": ST, "u1": SB}, [], fact="usage-bot")
r = orgm(MO()); usage(r, "u1", SELF1, BLD, B1, {FAB: {"input": 100, "output": 10}}); usage(r, "u2", SELF1, BLD, B1, {FAB: {"input": 90, "output": 9}}, sup="u1", after=["u1"])
usage(r, "u3", SELF1, BLD, B1, {FAB: {"input": 91, "output": 9}}, sup="u1", after=["u2"]); usage(r, "u4", M, BLD, B1, {FAB: {"input": 95, "output": 9}}, sup="u2", after=["u2"])
usage(r, "u5", M, BLD, B2, ONE, sup="u4", after=["u4"]); usage(r, "u6", PL, BLD, B1, ONE, sup="u4", after=["u4"])
cu("usage-withdrawn", r, RUS,
   "A session files a checkpoint and then one that names the first in supersedes: the first is withdrawn and counts no more. A third that names the first again is "
   "void. An owner withdraws the second so. A checkpoint of another session that names the owner's is void: a checkpoint is withdrawn by one of its own session. "
   "And the filer of the team, who may file for that bot, does not withdraw what another sent.",
   {"g0": ST, "u1": UN, "u2": UN, "u3": UW, "u4": UN, "u5": UW, "u6": UW},
   [("u4", BLD, B1, M, "cumulative", None, [], wa(r, "u4"), {FAB: {"input": 95, "output": 9}}, [])], fact="usage-names")
r = orgm(MO()); usage(r, "u1", SELF1, BLD, B1, {FAB: {"input": 100, "output": 50}}); usage(r, "u2", SELF1, BLD, B1, {FAB: {"input": 80, "output": 60}})
usage(r, "u3", SELF1, BLD, B1, {FAB: {"input": 5, "output": 5}}, mode="delta"); usage(r, "u4", "rust.builder sess-b2", BLD, B2, {FAB: {"input": 7, "output": 0}})
cu("usage-marks", r, "define.usage-adds",
   "A session files running totals, then lower ones for one counter, then a difference. No hail is void. Each of its checkpoints is marked mode-mix. The second is "
   "also marked counter-reset: it adds the value the lower counter states, and what the other has grown. A running total of another session of that bot bears no "
   "mark and adds all it states: sessions are counted apart.",
   {"g0": ST, "u1": UN, "u2": UN, "u3": UN, "u4": UN},
   [("u1", BLD, B1, BLD, "cumulative", None, [], wa(r, "u1"), {FAB: {"input": 100, "output": 50}}, ["mode-mix"]),
    ("u2", BLD, B1, BLD, "cumulative", None, [], wa(r, "u2"), {FAB: {"input": 80, "output": 10}}, ["mode-mix", "counter-reset"]),
    ("u3", BLD, B1, BLD, "delta", None, [], wa(r, "u3"), {FAB: {"input": 5, "output": 5}}, ["mode-mix"]),
    ("u4", BLD, B2, BLD, "cumulative", None, [], wa(r, "u4"), {FAB: {"input": 7, "output": 0}}, [])])
r = orgm(MO()); usage(r, "u1", SELF1, BLD, B1, ONE); usage(r, "u2", SELF1, BLD, B1, ONE, mode="delta", sup="u1", after=["u1"])
usage(r, "u3", M, BLD, B1, ONE, mode="delta", sup="u1", after=["u1"], commit=same(r))
cu("two-usages-withdraw-one-checkpoint", r, RUS,
   "One commit brings two checkpoints, each a difference, that each name one earlier checkpoint in supersedes, and neither names the other in after. A tie: "
   "neither stands, and the earlier checkpoint counts on.", {"g0": ST, "u1": UN, "u2": (STIE, "u3"), "u3": (STIE, "u2")},
   [("u1", BLD, B1, BLD, "cumulative", None, [], wa(r, "u1"), ONE, [])], fact="usage-no-tie")
r = Rec(); r.gov("g0", CH3, frm=AN); usage(r, "u1", "rust.planner sess-1", "rust.planner", "sess-1", ONE, mode="delta"); usage(r, "u2", BOB, "rust.planner", "sess-1", ONE, mode="delta")
usage(r, "u3", AN, "rust.planner", "sess-1", ONE, mode="delta"); usage(r, "u4", BOB, "rust.planner", "sess-1", ONE, mode="delta", sup="u1", after=["u1"])
cu("usage-in-a-channel", r, "define.usage-may",
   "A channel. A bot files a checkpoint for itself, and the person it answers to files one for it: both stand. The host files one for another person's bot: void. "
   "The person the bot answers to withdraws the checkpoint that the bot sent: the withdrawing checkpoint stands, and the bot's counts no more.",
   {"g0": ST, "u1": UN, "u2": UN, "u3": US, "u4": UN},
   [("u2", "rust.planner", "sess-1", BOB, "delta", None, [], wa(r, "u2"), ONE, []), ("u4", "rust.planner", "sess-1", BOB, "delta", None, [], wa(r, "u4"), ONE, [])])
r = lane(MO()); say(r, "n1", PL, marker="REQUEST", to=HLP, ask="Build lane 4."); usage(r, "u1", SELF1, BLD, B1, {FAB: {"input": 10, "output": 1}}, mode="delta", matter="m1", re=["n1"], after=["m1", "n1"])
usage(r, "u2", "rust.helper sess-h7", HLP, "sess-h7", {FAB: {"input": 20, "output": 2}}, mode="delta", matter="m1", re=["n1"], after=["m1", "n1"])
cu("usage-names-a-matter-and-a-hail", r, "define.usage-does",
   "Two bots each file a checkpoint that names one matter and one REQUEST. Neither session has a START or holds the matter: both checkpoints stand, and a reader "
   "may add them up by the matter or by the hail. A checkpoint answers nothing: the REQUEST is still owed.",
   {"g0": ST, "m1": UN, "n1": UN, "u1": UN, "u2": UN},
   [("u1", BLD, B1, BLD, "delta", "m1", ["n1"], wa(r, "u1"), {FAB: {"input": 10, "output": 1}}, []),
    ("u2", HLP, "sess-h7", HLP, "delta", "m1", ["n1"], wa(r, "u2"), {FAB: {"input": 20, "output": 2}}, [])], owed=[("n1", HLP, "wilco")])
