# ruff: noqa
# The join of the third area. In the pass asks a hail finds the governing state, the matters and the fallen hails as the commits
# before its own and the turns before its own have left them (define.turns), wherever the files of its commit lie. Read by
# make_record_cases.py after session_cases.py; every expectation is written by hand.
RT = "define.turns"

# ---------------------------------------------------------------------------------------------
# The governing state
# ---------------------------------------------------------------------------------------------
r = lane(MO(rust_planner=[WAKE])); say(r, "n0", PL)
r.gov("g1", MO(), sup="g0", after=["g0", "n0"], commit=same(r)); start(r, "s1", PL, BLD, B1, commit=same(r))
start(r, "s2", PL, HLP, "sess-h1", after=["m1", "g1"], commit=same(r))
cs("start-beside-a-governing-hail-of-a-later-turn", r, RT,
   "One commit brings a plain hail; a governing hail that names it in after and takes the lead's grant of bot.wake away; and two STARTs from the lead. The "
   "first START names nothing of the commit: it is of the first turn. The governing hail is of the second turn and is not there for it, though its file "
   "landed before: the START finds the grant and stands. The second START names the governing hail in after: it is of the third turn, finds the grant gone, "
   "and is void.", {"g0": ST, "m1": UN, "n0": UN, "g1": ST, "s1": UN, "s2": WK}, [(BLD, B1, "s1", [])], head="g1")
r = orgm(MO()); ask(r, "q1", PL); say(r, "n0", PL)
r.gov("g1", put(MO(), ("people", "alex", "role"), "owner"), sup="g0", after=["g0", "n0"], commit=same(r)); dec(r, "d1", A, "q1", "option A", commit=same(r))
dec(r, "d2", A, "q1", "option A", after=["q1", "g1"])
ca("decision-beside-the-governing-hail-that-makes-its-sender-an-owner", r, RT,
   "A lead asks the owner. One commit brings a plain hail; a governing hail that names it in after and makes a member an owner; and that person's decision of "
   "the ask, which names nothing of the commit. The decision is of the first turn: for it its sender is a member still, and it is void, though its file landed "
   "after the governing hail. In the next commit the same person decides again, and that stands.",
   {"g0": ST, "q1": UN, "n0": UN, "g1": ST, "d1": DWHO, "d2": UN}, [("q1", "closed", "d2")], head="g1")
r = lane(MO(rust_planner=[GR("hail.stop", to=["rust.*"])])); say(r, "n0", PL)
r.gov("g1", MO(), sup="g0", after=["g0", "n0"], commit=same(r)); say(r, "t1", PL, marker="STOP", to=BLD, keys=[("subject", "lane-9")], commit=same(r))
say(r, "t2", PL, marker="STOP", to=BLD, keys=[("subject", "lane-9")], after=["g1"])
cx("stop-beside-a-governing-hail-of-a-later-turn", r, RT,
   "One commit brings a plain hail; a governing hail that names it in after and takes the lead's grant of hail.stop away; and the lead's STOP to a bot of its "
   "team, which names nothing of the commit. The STOP is of the first turn and finds the grant: it stands and is in force. The lead's next STOP, in the next "
   "commit, finds no grant and is void.", {"g0": ST, "m1": UN, "n0": UN, "g1": ST, "t1": UN, "t2": "h-stop"}, head="g1", stops=["t1"])
r = orgm(MO()); say(r, "n1", PL, marker="REQUEST", to="owner", ask="Open lane 4.", keys=[("receipt", "received")]); say(r, "n0", PL)
r.gov("g1", put(MO(), ("people", "alex", "role"), "owner"), sup="g0", after=["g0", "n0"], commit=same(r)); answer(r, "v1", A, "RECEIVED", "n1", to="rust.planner", commit=same(r))
cx("receipt-beside-the-governing-hail-that-makes-its-sender-an-owner", r, RT,
   "A lead sends the owner a REQUEST and asks for a receipt. One commit brings a plain hail; a governing hail that names it in after and makes a member an "
   "owner; and that person's RECEIVED, which names nothing of the commit. The RECEIVED is of the first turn: what it does is worked out under the governing "
   "state it found, in which its sender is no owner. It stands and closes nothing: the owner owes the receipt still.",
   {"g0": ST, "n1": UN, "n0": UN, "g1": ST, "v1": UN}, head="g1", owed=[("n1", "owner", "received"), ("n1", "owner", "wilco")])

# ---------------------------------------------------------------------------------------------
# The matters
# ---------------------------------------------------------------------------------------------
r = orgm(MO()); opens(r, "m1", M, mname="lane", team="rust"); opens(r, "m2", M, mname="docs", team="rust")
r.gov("g1", MO(rust_planner=[GR("bot.wake", until=r.ref("m1"))]), sup="g0", after=["g0", "m1"])
of(r, "x1", M, "m1", status="closed", after=["g1", "m1"]); start(r, "s1", PL, BLD, B1, matter="m2", after=["g1", "m2"], commit=same(r))
start(r, "s2", PL, HLP, "sess-h1", matter="m2", after=["g1", "m2"])
cs("start-beside-the-hail-that-closes-the-matter-its-grant-ends-with", r, RT,
   "The lead's grant of bot.wake ends with a matter. One commit brings the owner's hail that closes that matter and, after it by the bytes of the paths, a "
   "START from the lead; neither names the other in after: one turn. The START finds the matter open, as it was before the turn, and stands. In the next "
   "commit the lead starts another bot: the grant has ended, and that START is void.",
   {"g0": ST, "m1": UN, "m2": UN, "g1": ST, "x1": UN, "s1": UN, "s2": WK}, [(BLD, B1, "s1", [])], head="g1")

# ---------------------------------------------------------------------------------------------
# The hails that have fallen
# ---------------------------------------------------------------------------------------------
r = Rec(); r.gov("g0", OWN2K, by=BOTH); opens(r, "m1", M, mname="lane", team="rust", by=[ROOT])
WAKE_UNTIL = O()["bots"]["rust.planner"].get("grants", []) + [GR("bot.wake", until=r.ref("m1"))]
r.gov("g1", put(OWN2K, ("bots", "rust.planner", "grants"), WAKE_UNTIL), sup="g0", after=["g0", "m1"], by=[ROOT])
of(r, "x1", A, "m1", status="closed", after=["g1", "m1"], by=[ALEX]); start(r, "s1", PL, "rust.builder", "sess-b1", after=["g1", "m1"], by=[(PLANNER, HAIL)])
r.gov("g2", put(OWN2R, ("bots", "rust.planner", "grants"), WAKE_UNTIL), sup="g1", after=["g1"], by=[ROOT])
start(r, "s2", PL, "rust.builder", "sess-b2", after=["g2", "m1"], by=[(PLANNER, HAIL)])
cs("grant-in-force-again-when-the-hail-that-closed-its-matter-falls", r, RT,
   "The lead's grant of bot.wake ends with a matter. A second owner closes that matter with a hail signed by their first key: the grant has ended, and the "
   "lead's START is void. Then that key is revoked and the closing hail falls: for the hails after it the matter is open again, the grant is in force, and "
   "the lead's next START stands.",
   {"g0": ST, "m1": SG(M, ROOT), "g1": ST, "x1": (REVOKED, "g2"), "s1": WK, "g2": ST, "s2": SG("rust.planner", PLANNER)},
   [("rust.builder", "sess-b2", "s2", [])], head="g2")
r = Rec(); r.gov("g0", OWN2K, by=BOTH); ask(r, "q1", PL, by=[PLANNER]); dec(r, "d0", A, "q1", "option A", by=[(ALEX, DEC)])
dec(r, "h1", M, "q1", "option B", sup="d0", after=["d0"], by=[(ROOT, DEC)]); r.gov("g1", OWN2R, sup="g0", after=["g0", "h1"], by=[ROOT], commit=same(r))
dec(r, "h2", M, "q1", "option B", after=["q1"], by=[(ROOT, DEC)], commit=same(r))
ca("decision-beside-the-governing-hail-that-makes-the-decision-in-force-fall", r, RT,
   "A second owner has decided an ask with their first key. One commit brings the first owner's decision that names that decision in supersedes; a governing "
   "hail that names this new decision in after and revokes the second owner's key; and another decision of the first owner, which names nothing. The governing "
   "hail is of the second turn: for both decisions of the first turn the old decision has not fallen yet. The one that names it in supersedes stands. The one "
   "that names nothing finds the ask closed and is void by that, in no tie, though its file landed after the governing hail. Then the old decision falls.",
   {"g0": ST, "q1": SG("rust.planner", PLANNER), "d0": (REVOKED, "g1"), "h1": SG(M, ROOT), "g1": ST, "h2": DCLOSED}, [("q1", "closed", "h1")], head="g1")
r = Rec(); r.gov("g0", OWN2K, by=BOTH); ask(r, "q1", PL, by=[PLANNER]); dec(r, "d0", A, "q1", "option A", by=[(ALEX, DEC)])
say(r, "h1", PL, [PLANNER], after=["g0"]); dec(r, "h2", M, "q1", "option A", sup="d0", after=["d0", "h1"], by=[(ROOT, DEC)], commit=same(r))
r.gov("g1", OWN2R, sup="g0", after=["g0", "h2"], by=[ROOT], commit=same(r)); dec(r, "h3", M, "q1", "option B", after=["q1"], by=[(ROOT, DEC)], commit=same(r))
ca("decisions-of-three-turns-beside-a-key-revoked-in-the-commit", r, RT,
   "The same record. One commit brings a plain hail; the first owner's decision that names it in after and the old decision in supersedes; a governing hail "
   "that names this decision in after and revokes the second owner's key; and another decision of the first owner, which names nothing of the commit. The "
   "last is of the first turn: it finds the old decision in force and the ask closed, and is void. The decision of the second turn finds the same, names the "
   "old decision in supersedes, and stands. The governing hail is of the third turn; with it the old decision falls.",
   {"g0": ST, "q1": SG("rust.planner", PLANNER), "d0": (REVOKED, "g1"), "h1": SG("rust.planner", PLANNER), "h2": SG(M, ROOT), "g1": ST, "h3": DCLOSED},
   [("q1", "closed", "h2")], head="g1")

# ---------------------------------------------------------------------------------------------
# Round 2. The order of what a hail finds: the turns say which hails are there for it, and nothing more
# ---------------------------------------------------------------------------------------------
r = orgm(MO()); ask(r, "q0", PL); ask(r, "q1", PL); ask(r, "q2", PL)
r.gov("ga", named(MO(), "Example org, second"), sup="g0", after=["g0"]); r.gov("g1", named(MO(), "Example org, third"), sup="ga", after=["g0", "ga"], commit=same(r))
r.gov("g2", put(named(MO(), "Example org, fourth"), ("people", "alex", "role"), "owner"), sup="g1", after=["g0"], commit=same(r))
dec(r, "d0", A, "q0", "option A", commit=same(r)); dec(r, "d1", A, "q1", "option A", after=["q1", "ga"], commit=same(r)); dec(r, "d2", A, "q2", "option A", after=["q2", "g1"], commit=same(r))
ca("governing-hails-of-two-turns-that-landed-in-another-order", r, RT,
   "One commit brings three governing hails, each naming the one before it in supersedes. The second names the first in after and is of the second turn. The "
   "third makes a member an owner; it names nothing of the commit in after and is of the first turn, though it landed last. That person decides three asks. "
   "The decision that names nothing of the commit finds the governing state of the commit before: its sender is a member, and it is void. The decision that "
   "names the first governing hail is of the second turn: the first and the third governing hail are there for it, the third landed last, and it stands. "
   "The decision that names the second governing hail is of the third turn: all three are there for it, and the third, which landed last, gives the "
   "governing state, though it is of an earlier turn than the second: it stands.",
   {"g0": ST, "q0": UN, "q1": UN, "q2": UN, "ga": ST, "g1": ST, "g2": ST, "d0": DWHO, "d1": UN, "d2": UN},
   [("q0", "open", None), ("q1", "closed", "d1"), ("q2", "closed", "d2")], head="g2", fact="decision-decider")
r = orgm(put(MO(), ("people", "zoe"), {"role": "member", "teams": ["docs"]})); opens(r, "m2", M, mname="pages", team="docs")
opens(r, "m1", M, mname="lane", team="rust", parent="m2", after=["g0", "m2"]); ask(r, "q1", PL, matter="m1", after=["m1"]); say(r, "p0", PL)
say(r, "x1", M, keys=[("matter-parent", "none")], matter="m1", after=["m1", "p0"], commit=same(r)); of(r, "x2", M, "m1", parent="m2", after=["m1", "m2"], commit=same(r))
take(r, "u1", ZOE, "q1", after=["q1", "x1"], commit=same(r))
ca("hails-of-one-matter-of-two-turns-that-landed-in-another-order", r, RT,
   "A matter of the team rust has a parent of the team docs, and a lead asks the owner about it. One commit brings a plain hail; a hail that names it in "
   "after and takes the parent from the matter; a hail that names nothing of the commit and gives the matter that parent again, and lands after the other by "
   "its path; and the take-up of the ask by a member of docs, which names the first of the two in after and is of the third turn. Both are there for it. "
   "The matters are worked out in the order of landing, not of the turns: the matter has its parent, the member is over it, and the take-up stands.",
   {"g0": ST, "m2": UN, "m1": UN, "q1": UN, "p0": UN, "x1": UN, "x2": UN, "u1": UN}, [("q1", "open", None, ZOE)])

# ---------------------------------------------------------------------------------------------
# Round 2. A key revoked in a later turn of the commit: what falls with it, and for which hails
# ---------------------------------------------------------------------------------------------
r = Rec(); r.gov("g0", OWN2K, by=BOTH); opens(r, "m1", M, mname="lane", team="rust", by=[ROOT])
r.gov("g1", put(OWN2K, ("bots", "rust.planner", "grants"), WAKE_UNTIL), sup="g0", after=["g0", "m1"], by=[ROOT])
of(r, "x1", A, "m1", status="closed", after=["g1", "m1"], by=[ALEX]); say(r, "p0", PL, [PLANNER], after=["g1"])
r.gov("g2", put(OWN2R, ("bots", "rust.planner", "grants"), WAKE_UNTIL), sup="g1", after=["g1", "p0"], by=[ROOT], commit=same(r))
start(r, "s1", PL, "rust.builder", "sess-b1", after=["g1", "m1"], by=[(PLANNER, HAIL)], commit=same(r))
start(r, "s2", PL, "rust.builder", "sess-b2", after=["g2", "m1"], by=[(PLANNER, HAIL)], commit=same(r))
cs("starts-beside-the-governing-hail-that-makes-the-closing-of-a-matter-fall", r, RT,
   "The lead's grant of bot.wake ends with a matter, and a second owner has closed that matter with a hail signed by their first key. One commit brings a "
   "plain hail; a governing hail that names it in after and revokes that key; and two STARTs from the lead. The first names nothing of the commit: for it "
   "the closing hail has not fallen, the grant has ended, and it is void, though its file landed after the governing hail. The second names the governing "
   "hail in after: for it the closing hail has fallen, the matter is open, the grant is in force, and it stands.",
   {"g0": ST, "m1": SG(M, ROOT), "g1": ST, "x1": (REVOKED, "g2"), "p0": SG("rust.planner", PLANNER), "g2": ST, "s1": WK, "s2": SG("rust.planner", PLANNER)},
   [("rust.builder", "sess-b2", "s2", [])], head="g2", fact="start-may")
r = Rec(); r.gov("g0", OWN2K, by=BOTH); opens(r, "m1", M, mname="lane", team="rust", by=[ROOT]); opens(r, "m2", M, mname="docs", team="rust", by=[ROOT])
start(r, "s0", A, "rust.builder", "sess-b1", by=[(ALEX, HAIL)]); say(r, "p0", PL, [PLANNER], after=["g0"])
r.gov("g1", OWN2R, sup="g0", after=["g0", "p0"], by=[ROOT], commit=same(r))
sess(r, "c1", "CLAIM", "rust.builder", "sess-b1", matter="m1", by=[(BUILDER, HAIL)], commit=same(r))
sess(r, "c2", "CLAIM", "rust.builder", "sess-b1", matter="m2", after=["m2", "g1"], by=[(BUILDER, HAIL)], commit=same(r))
cs("claims-beside-the-governing-hail-that-makes-the-start-of-their-session-fall", r, RT,
   "A second owner has started a session of a builder with a START signed by their first key. One commit brings a plain hail; a governing hail that names it "
   "in after and revokes that key; and two CLAIMs of the session. The first names nothing of the commit: for it the START has not fallen, the session runs, "
   "and the CLAIM stands. The second names the governing hail in after: for it the START has fallen, no such session runs, and it is void. At the end the "
   "START has fallen and no session runs: the CLAIM that stands holds nothing.",
   {"g0": ST, "m1": SG(M, ROOT), "m2": SG(M, ROOT), "s0": (REVOKED, "g1"), "p0": SG("rust.planner", PLANNER), "g1": ST, "c1": SG("rust.builder", BUILDER), "c2": SE},
   [], head="g1", fact="session-runs")
TWOS, TWOSR = put(OWN2K, ("bots", "rust.builder", "sessions"), 2), put(OWN2R, ("bots", "rust.builder", "sessions"), 2)
r = Rec(); r.gov("g0", TWOS, by=BOTH); opens(r, "m1", M, mname="lane", team="rust", by=[ROOT]); opens(r, "m2", M, mname="docs", team="rust", by=[ROOT])
start(r, "s1", M, "rust.builder", "sess-b1", by=[(ROOT, HAIL)]); start(r, "s2", M, "rust.builder", "sess-b2", by=[(ROOT, HAIL)])
sess(r, "c1", "CLAIM", "rust.builder", "sess-b1", matter="m1", by=[(BUILDER, HAIL)]); sess(r, "c2", "CLAIM", "rust.builder", "sess-b2", matter="m2", by=[(BUILDER, HAIL)])
say(r, "t1", A, [ALEX], marker="STOP", to="rust.builder", keys=[("subject", r.ref("m1"))], after=["m1"])
say(r, "t2", A, [ALEX], marker="STOP", to="rust.builder", keys=[("subject", r.ref("m2"))], after=["m2"])
say(r, "p0", PL, [PLANNER], after=["g0"]); r.gov("g1", TWOSR, sup="g0", after=["g0", "p0"], by=[ROOT], commit=same(r))
forced(r, "f2", M, "rust.builder", "sess-b2", re=["t2"], by=[(ROOT, HAIL)], commit=same(r))
forced(r, "f1", M, "rust.builder", "sess-b1", re=["t1"], after=["t1", "g1"], by=[(ROOT, HAIL)], commit=same(r))
cs("forced-ends-beside-the-governing-hail-that-makes-their-stops-fall", r, RT,
   "Two sessions of a builder hold a matter each, and a second owner has stopped the bot over each matter with a STOP signed by their first key. One commit "
   "brings a plain hail; a governing hail that names it in after and revokes that key; and two FORCED ENDs from the first owner, each naming the STOP over "
   "the matter its session holds. The one that names nothing else of the commit finds its STOP in force: it stands, and that session is ended. The one that "
   "names the governing hail in after finds that its STOP has fallen: it is void, and that session runs on and holds its matter. No STOP is in force at "
   "the end.",
   {"g0": ST, "m1": SG(M, ROOT), "m2": SG(M, ROOT), "s1": SG(M, ROOT), "s2": SG(M, ROOT), "c1": SG("rust.builder", BUILDER), "c2": SG("rust.builder", BUILDER),
    "t1": (REVOKED, "g1"), "t2": (REVOKED, "g1"), "p0": SG("rust.planner", PLANNER), "g1": ST, "f2": SG(M, ROOT), "f1": FS},
   [("rust.builder", "sess-b1", "s1", ["m1"])], head="g1", fact="forced-stop", stops=[])

# ---------------------------------------------------------------------------------------------
# Round 2. What a hail does is worked out under the governing state it found
# ---------------------------------------------------------------------------------------------
r = orgm(MO()); ask(r, "q1", PL); take(r, "u0", A, "q1"); say(r, "p0", PL)
r.gov("g1", put(MO(), ("people", "alex", "role"), "owner"), sup="g0", after=["g0", "p0"], commit=same(r)); dec(r, "d1", A, "q1", "talk", after=["u0"], commit=same(r))
ca("talk-of-the-member-who-has-the-ask-beside-the-governing-hail-that-makes-them-an-owner", r, RT,
   "A member has taken an ask up. One commit brings a plain hail; a governing hail that names it in after and makes that member an owner; and the member's "
   "DECISION with talk, which names nothing of the commit. It is of the first turn: where it lands its sender is a member, and a member's talk leaves the "
   "ask in their hands. A decision of an owner would have ended the take-up.",
   {"g0": ST, "q1": UN, "u0": UN, "p0": UN, "g1": ST, "d1": UN}, [("q1", "open", None, A)], head="g1")
r = orgm(cut(put(TWO, ("people", "alex", "role"), "owner"), ("people", "alex", "seen-by"))); ask(r, "q1", PL); take(r, "u0", ZOE, "q1"); say(r, "p0", PL)
r.gov("g1", TWO, sup="g0", after=["g0", "p0"], commit=same(r)); dec(r, "d1", A, "q1", "talk", after=["u0"], commit=same(r))
ca("talk-of-an-owner-beside-the-governing-hail-that-makes-them-a-member", r, RT,
   "The other way round. A member has taken an ask up, and a second owner talks on it in the commit whose governing hail, of a later turn, makes that owner "
   "a member. Where the DECISION lands its sender is an owner: it ends the take-up, and the ask is in nobody's hands.",
   {"g0": ST, "q1": UN, "u0": UN, "p0": UN, "g1": ST, "d1": UN}, [("q1", "open", None)], head="g1")
r = lane(MO()); say(r, "p0", PL)
r.gov("g1", put(put(MO(), ("people", "alex", "teams"), ["docs"]), ("people", "alex", "grants"), []), sup="g0", after=["g0", "p0"], commit=same(r))
usage(r, "u1", A, BLD, B1, ONE, mode="delta", commit=same(r)); usage(r, "u2", A, BLD, B1, ONE, mode="delta", after=["g1"], commit=same(r))
cu("checkpoints-beside-the-governing-hail-that-takes-the-team-from-their-sender", r, RT,
   "A member whose teams hold the home of a builder sends two checkpoints for a session of it, in the commit whose governing hail, of the second turn, "
   "takes that team from the member. The checkpoint that names nothing of the commit is of the first turn: it finds the member over the team, and stands. "
   "The one that names the governing hail in after finds the team gone, and is void.",
   {"g0": ST, "m1": UN, "p0": UN, "g1": ST, "u1": UN, "u2": US}, [("u1", BLD, B1, A, "delta", None, [], wa(r, "u1"), ONE, [])], head="g1", fact="usage-sender")

# ---------------------------------------------------------------------------------------------
# Round 3. The hails of this pass are taken turn by turn in every commit, the earlier ones too
# ---------------------------------------------------------------------------------------------
r = orgm(MO()); ask(r, "q1", PL)
say(r, "p0", PL); dec(r, "d1", M, "q1", "talk", after=["q1", "p0"], commit=same(r)); take(r, "u1", A, "q1", commit=same(r)); first(r, "d1")
dec(r, "d2", A, "q1", "option A", after=["u1"])
ca("talk-of-a-later-turn-that-lies-before-the-take-up-and-a-decision-in-the-next-commit", r, "define.asks-there",
   "One commit brings a plain hail; the owner's DECISION with talk, which names it in after and is of the second turn; and a member's take-up of the ask, of "
   "the first turn, whose file lies after the owner's. The take-up comes first, by its turn, and the owner's talk ends it. In the next commit the member "
   "decides the ask: for that hail too the earlier commit is taken turn by turn, so the ask is in nobody's hands and the decision is void.",
   {"g0": ST, "q1": UN, "p0": UN, "d1": UN, "u1": UN, "d2": DWHO}, [("q1", "open", None)], fact="decision-decider")
r = lane(put(MO(rust_planner=[WAKE]), ("bots", BLD, "sessions"), 2)); start(r, "s1", PL, BLD, B1); start(r, "s2", PL, BLD, B2)
say(r, "p0", PL); sess(r, "rl", "RELEASE", BLD, B1, matter="m1", after=["m1", "p0"], commit=same(r)); sess(r, "cl", "CLAIM", BLD, B1, matter="m1", commit=same(r))
first(r, "rl"); sess(r, "c2", "CLAIM", BLD, B2, matter="m1", after=["m1", "cl"])
cs("release-of-a-later-turn-that-lies-before-the-claim-and-a-claim-in-the-next-commit", r, "define.sessions-there",
   "Two sessions of a builder run. One commit brings a plain hail; a RELEASE of a matter by the first session, which names the plain hail in after and is "
   "of the second turn; and that session's CLAIM of the matter, of the first turn, whose file lies after the RELEASE. The CLAIM comes first, by its turn, "
   "and the RELEASE gives the matter back. In the next commit the second session claims it: for that hail too the earlier commit is taken turn by turn, "
   "so no session holds the matter, and the CLAIM stands.",
   {"g0": ST, "m1": UN, "s1": UN, "s2": UN, "p0": UN, "rl": UN, "cl": UN, "c2": UN}, [(BLD, B1, "s1", []), (BLD, B2, "s2", ["m1"])])
