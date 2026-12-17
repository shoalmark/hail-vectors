# ruff: noqa
# The amendment on several filers (the Owner's word of 11 Dec 2026). A team names its filers in one list. Each filer signs its own hails;
# for a bot without a key exactly one filer of its team vouches (define.vouched); who made the commit that brought a hail is asked by
# nobody (define.committer). Read by make_record_cases.py after area_cases.py; every expectation is written by hand.
RSG = "define.signer"
SC1 = "rust.scout sess-1"
OTHER_FRAME = {"frame": b"hail/2-draft\nend hail/2-draft\n"}                 # a block over another frame: it does not verify


def two_filers(doc=None):
    """The team rust names two filers, its lead and its builder, each with a key of its own."""
    d = copy.deepcopy(doc if doc is not None else O())
    d["teams"]["rust"]["filers"] = ["rust.planner", "rust.builder"]
    d["bots"]["rust.builder"]["grants"] = d["bots"]["rust.builder"]["grants"] + [{"act": "hail.file", "teams": ["rust"]}]
    return d


def scout(doc):
    """And a second bot of the team that has no key."""
    return put(doc, ("bots", "rust.scout"), {"answered-by": "rust", "kind": "builder"})


TWOF, ONE1 = scout(two_filers()), scout(O())


def base2(doc=None):
    r = Rec(); r.gov("g0", doc if doc is not None else TWOF, by=BOTH)
    return r


# ---------------------------------------------------------------------------------------------
# Each filer signs its own hails
# ---------------------------------------------------------------------------------------------
r = base2(); say(r, "n1", PL, [PLANNER]); say(r, "n2", BU, [BUILDER])
c2("two-filers-sign-their-own-hails", r, RSG,
   "A team names two filers, each with a key of its own. Each sends a hail and signs it itself, each in a commit of its own: each is the signer of "
   "its own hail.", {"g0": ST, "n1": SG("rust.planner", PLANNER), "n2": SG("rust.builder", BUILDER)})
r = base2(); say(r, "n1", PL, [PLANNER]); say(r, "n2", BU, [BUILDER], commit=same(r))
c2("two-filers-sign-their-own-hails-in-one-commit", r, RSG,
   "The same two hails in one commit. Who made the commit is asked by nobody: each hail is held to the signature in its own file.",
   {"g0": ST, "n1": SG("rust.planner", PLANNER), "n2": SG("rust.builder", BUILDER)})
r = base2(); say(r, "n1", BU, [PLANNER]); say(r, "n2", BU, [BUILDER, PLANNER]); say(r, "n3", PL, [BUILDER])
c2("filer-hail-by-another-filer", r, RC,
   "One filer signs the hail of the other filer of its team, and nobody else does: a filer has a key of its own, and nobody vouches for it. Beside "
   "the sender's own block the block of the other filer changes nothing. And the other way round as the first.",
   {"g0": ST, "n1": SIGN, "n2": SG("rust.builder", BUILDER), "n3": SIGN}, fact="covered")

# ---------------------------------------------------------------------------------------------
# One filer vouches for a bot without a key
# ---------------------------------------------------------------------------------------------
r = base2(); say(r, "n1", HE, [PLANNER]); say(r, "n2", SC1, [BUILDER]); say(r, "n3", HE, [BUILDER]); say(r, "n4", SC1, [PLANNER], commit=same(r))
c2("two-filers-vouch-for-the-bots-of-their-team", r, "define.vouched",
   "Two bots of a team have no key, and the team names two filers. Each filer vouches for a hail of each bot, two of them in one commit: whichever "
   "filer of its team signs the frame, the hail is vouched for by that one.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER), "n2": VO("rust.builder", BUILDER), "n3": VO("rust.builder", BUILDER), "n4": VO("rust.planner", PLANNER)})
r = base2(); say(r, "n1", HE, [PLANNER, BUILDER]); say(r, "n2", HE, [BUILDER, PLANNER])
c2("hail-vouched-for-by-two-filers", r, RC,
   "A hail of a bot without a key carries a good block of each of the two filers of its team, in either order. Exactly one filer vouches for a "
   "hail: where two answer for it, nobody covers it.", {"g0": ST, "n1": SIGN, "n2": SIGN}, fact="covered")
r = base2(); say(r, "n1", HE, [PLANNER, (BUILDER, G)]); say(r, "n2", HE, [PLANNER, (BUILDER, HAIL, OTHER_FRAME)]); say(r, "n3", HE, [COORD, BUILDER, STRANGER])
c2("blocks-beside-the-block-of-one-filer", r, "define.vouched",
   "Beside the block of one filer a hail carries: a block of the other filer in the namespace of governing; a block of the other filer that does "
   "not verify; a block of the filer of another team and a block of a key of nobody. None of these is a block of a second filer of the team in the "
   "namespace of the hail: one filer vouches, and the other blocks change nothing.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER), "n2": VO("rust.planner", PLANNER), "n3": VO("rust.builder", BUILDER)})


# ---------------------------------------------------------------------------------------------
# A filer leaves the list; a filer's key is revoked
# ---------------------------------------------------------------------------------------------
r = base2(); say(r, "n1", HE, [BUILDER]); say(r, "n2", HE, [PLANNER]); r.gov("g1", ONE1, sup="g0", after=["g0"], by=[ROOT])
say(r, "n3", HE, [BUILDER], after=["g1"]); say(r, "n4", HE, [PLANNER, BUILDER], after=["g1"])
c2("filer-taken-off-the-list-and-what-it-vouched-for", r, "define.vouched",
   "A team names two filers, and each vouches for a hail of a bot without a key. Then a governing hail takes one filer off the list and leaves its "
   "key as it is. What that filer vouched for stands: which filers a team names is asked where the hail lands. After it the block of that bot "
   "vouches for nothing, and beside the block of the filer that is left it changes nothing.",
   {"g0": ST, "n1": VO("rust.builder", BUILDER), "n2": VO("rust.planner", PLANNER), "g1": ST, "n3": SIGN, "n4": VO("rust.planner", PLANNER)},
   head="g1", fact="covered")
r = base2(ONE1); say(r, "n1", HE, [PLANNER, BUILDER]); r.gov("g1", TWOF, sup="g0", after=["g0"], by=[ROOT]); say(r, "n2", HE, [PLANNER, BUILDER], after=["g1"])
c2("second-filer-named-after-the-hail-landed", r, RC,
   "A hail of a bot without a key carries good blocks of the team's one filer and of another bot of the team: the filer vouches. Then the team "
   "names that other bot as a second filer. The hail stands as it stood, for it is held to the list where it landed. A hail with the same two "
   "blocks that lands after is covered by nobody.",
   {"g0": ST, "n1": VO("rust.planner", PLANNER), "g1": ST, "n2": SIGN}, head="g1", fact="covered")
NEWB2 = put(TWOF, ("bots", "rust.builder", "keys"), {"signing": BUILDER2.pub})
r = base2(); say(r, "n1", HE, [BUILDER]); say(r, "n2", HE, [PLANNER]); say(r, "n3", SC1, [BUILDER]); say(r, "n4", SC1, [BUILDER])
r.gov("g1", put(NEWB2, ("revoked-keys", "builder-1"), {"public": BUILDER.pub, "holder": "rust.builder", "cut": [r.ref("n4")]}), sup="g0", after=["g0", "n4"], by=[ROOT])
say(r, "n5", HE, [BUILDER], after=["g1"]); say(r, "n6", HE, [BUILDER2], after=["g1"])
c2("one-filers-key-revoked-and-what-each-filer-vouched-for", r, RC,
   "Two filers vouched for hails of the bots of their team. The key of one filer is revoked, and the cut names one hail that filer vouched for. "
   "What that filer vouched for falls, but for the hail the cut names; what the other filer vouched for stands. After the revocation the old "
   "key vouches for nothing, and the filer's new key does.",
   {"g0": ST, "n1": GONE1, "n2": VO("rust.planner", PLANNER), "n3": GONE1, "n4": VO("rust.builder", BUILDER), "g1": ST, "n5": SIGN,
    "n6": VO("rust.builder", BUILDER2)}, head="g1", fact="covered")
r = base2(); say(r, "n1", HE, [BUILDER]); say(r, "n2", HE, [PLANNER]); r.gov("g1", ONE1, sup="g0", after=["g0"], by=[ROOT])
r.gov("g2", put(put(ONE1, ("bots", "rust.builder", "keys"), {"signing": BUILDER2.pub}), ("revoked-keys", "builder-1"),
                {"public": BUILDER.pub, "holder": "rust.builder", "cut": []}), sup="g1", after=["g1"], by=[ROOT])
c2("key-of-a-former-filer-revoked", r, "define.cover-falls",
   "A filer vouched for a hail and was then taken off the list of its team: the hail stood. Later that bot's key is revoked with an empty cut. "
   "The hail falls, for it leaned on that key, whomever the team names now. What the other filer vouched for stands.",
   {"g0": ST, "n1": (REVOKED, "g2"), "n2": VO("rust.planner", PLANNER), "g1": ST, "g2": ST}, head="g2")

# ---------------------------------------------------------------------------------------------
# Optional signing: cover by a list of filers
# ---------------------------------------------------------------------------------------------
r = opt(two_filers(OPT())); say(r, "n1", HE); say(r, "n2", HE, [BUILDER]); say(r, "n3", HE, [PLANNER, BUILDER])
c2("optional-bot-under-two-filers", r, RC,
   "Signing is optional and root keys are named. A bot without a key whose team names two filers has cover: its hail without a block is void, "
   "one filer vouches, and with good blocks of both filers nobody covers it.",
   {"g0": ST, "n1": SIGN, "n2": VO("rust.builder", BUILDER), "n3": SIGN}, fact="covered")
r = opt(two_filers(OPT())); say(r, "n1", HE, [BUILDER]); then(r, OPT()); say(r, "n2", HE, after=["g1"]); say(r, "n3", HE, [PLANNER], after=["g1"])
c2("one-of-two-filers-leaves-the-list-and-cover-is-kept", r, "define.has-cover",
   "Signing is optional. A team names two filers, and a governing hail takes one off the list. The bot without a key has cover still, for its team "
   "names a filer: the governing hail stands, the bot's hail without a block is void, and the filer that is left vouches.",
   {"g0": ST, "n1": VO("rust.builder", BUILDER), "g1": ST, "n2": SIGN, "n3": VO("rust.planner", PLANNER)}, head="g1", fact="covered")

# ---------------------------------------------------------------------------------------------
# A checkpoint of usage from a filer of the bot's team
# ---------------------------------------------------------------------------------------------
TWOM = put(MO(rust_helper=[GR("hail.file", teams=["rust"])]), ("teams", "rust", "filers"), ["rust.planner", "rust.helper"])
r = orgm(TWOM); usage(r, "u1", PL, BLD, B1, ONE, mode="delta"); usage(r, "u2", HE, BLD, B1, ONE, mode="delta"); r.gov("g1", MO(), sup="g0", after=["g0"])
usage(r, "u3", HE, BLD, B1, ONE, mode="delta", after=["g1"]); usage(r, "u4", PL, BLD, B1, ONE, mode="delta", after=["g1"])
cu("usage-from-each-filer-of-the-team", r, RUS,
   "A team names two filers. A checkpoint for a session of a bot of the team from each of them stands: a filer of the bot's team may send it. Then "
   "a governing hail takes the second off the list: its next checkpoint is void, and that of the filer that is left stands.",
   {"g0": ST, "u1": UN, "u2": UN, "g1": ST, "u3": US, "u4": UN},
   [(n, BLD, B1, by, "delta", None, [], wa(r, n), ONE, []) for n, by in (("u1", "rust.planner"), ("u2", "rust.helper"), ("u4", "rust.planner"))],
   head="g1", fact="usage-sender")

# ---------------------------------------------------------------------------------------------
# An addition that is no part of the amendment: the cap for the file of every hail that is no GOVERNANCE hail
# ---------------------------------------------------------------------------------------------
def body_for(n):
    """The lines of a body that bring a member's signed INFORMATION to exactly n bytes, its block included."""
    t = base(); say(t, "x", A, [ALEX], body=("x",))
    fill, lines = 2 + n - len(t.hails["x"]["data"]), []
    while fill > 4002:
        lines.append("x" * 4000)
        fill -= 4001
    lines.append("x" * (fill - 1))
    return tuple(lines)


r = base(); say(r, "n1", A, [ALEX], body=body_for(65536)); say(r, "n2", A, [ALEX], body=body_for(65537))
assert [len(r.hails[n]["data"]) for n in ("n1", "n2")] == [65536, 65537], [len(r.hails[n]["data"]) for n in ("n1", "n2")]
c2("signed-hail-at-the-cap-and-one-byte-over", r, "define.own-reading",
   "Two hails of a member, each signed. The file of the first holds 65,536 bytes, its signature block included: it stands. The file of the second "
   "holds one byte more: its own reading refuses it, and it is void where it lands.",
   {"g0": ST, "n1": SG(A, ALEX), "n2": "h-limit-exceeded"})
