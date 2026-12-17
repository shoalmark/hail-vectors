"""Write the cases of the vocabulary: hail-tests/hail-2/vocabulary/ and ledger/hail-1-vocabulary-cases.toml.

    python3 -I tools/make_vocabulary_cases.py        (from the suite folder)

Every expected result here is written by hand from vocabulary.toml, rules-1.toml and envelope.toml. No reader is asked.
A case of this folder expects the reading of the envelope, then of the vocabulary and the rules of one hail.
"""
import hashlib
import json
import pathlib
import shutil

SUITE = pathlib.Path(__file__).resolve().parent.parent
OUT = SUITE / "vocabulary"
H = "hail/2-draft"
REF_P = "20261209T1010Z-person.bob-p5q6r7 " + "5" * 64
REF_Q = "20261209T1000Z-person.alice-a1b2c3 " + "0" * 64
REF_M = "20261209T1005Z-person.alice-k2m3n4 " + "2" * 64
COMMIT, SHA = "950a7d8b4f3a6aa38cf0ef0685f88814a42701f5", "6" * 64
BOT, PERSON, GATE, REVIEWER = "rust.planner sess-alpha-01", "person.morgan", "org.coordinator sess-1", "rust.reviewer sess-9"
CASES, LEDGER = [], {}


def hail(marker="INFORMATION", frm=BOT, to="bob.pm", re=("none",), keys=(), body=("The lane is open.",), ask=None, matter=None,
         id=None, sources=()):
    """One plain hail as text. Line 2 is id, 3 from, 4 to, 5 the first re, then marker, written-at, after, matter, the keys."""
    lines = [H, "id: " + (id or "20261209T1100Z-%s-s8t9v2" % frm.split(" ")[0]), "from: " + frm, "to: " + to]
    lines += ["re: " + x for x in re] + ["marker: " + marker, "written-at: 2026-12-09T11:00:00Z", "after: " + REF_P]
    if matter:
        lines.append("matter: " + matter)
    lines += ["%s: %s" % kv for kv in keys] + ["sources: %d" % len(sources)]
    lines += ["[src#%d] %s" % (i, s) for i, s in enumerate(sources, 1)] + list(body)
    if ask is not None:
        lines.append("ask: " + ask)
    return "\n".join(lines + ["end " + H]) + "\n"


def case(name, data, rule, about, verdict="pass", faults=(), unjudged=(), reports=(), carries=(), changed=None):
    assert verdict == ("refuse" if faults else ("not-judged" if unjudged else "pass")), name
    assert name not in [c["name"] for c in CASES], name
    CASES.append(dict(name=name, data=data.encode("utf-8"), rule=rule, about=about, verdict=verdict, faults=list(faults),
                      unjudged=list(unjudged), reports=list(reports), carries=list(carries), changed=changed))
    for old in carries:
        assert old not in LEDGER or LEDGER[old]["status"] == "carried", old
        LEDGER.setdefault(old, {"status": "carried", "to": []})["to"].append("vocabulary/" + name)
        if changed:
            LEDGER[old]["changed"] = changed


def refuse(name, data, rule, about, *faults, **kw):
    case(name, data, rule, about, verdict="refuse", faults=faults, **kw)


def at(key):
    return "header " + key


def swap(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def ask_keys(drop=(), **over):
    keys = [("kind", "decide"), ("why", "The owner sets which of two tasks comes first."), ("clarify", "rust.planner, org.coordinator"),
            ("raised-by", "rust.planner"), ("decide-by", "2026-12-10T10:00:00+00:00"), ("option-a", "Do the small check now."),
            ("option-b", "Keep the check queued.")]
    keys = [(k, over.get(k.replace("-", "_"), v)) for k, v in keys if k not in drop]
    return keys + [(k.replace("_", "-"), v) for k, v in over.items() if k.replace("_", "-") not in dict(keys)]


def owner_ask(drop=(), frm=GATE, to="owner", **over):
    return hail("QUESTION", frm=frm, to=to, re=(REF_P,), keys=ask_keys(drop, **over), ask="Choose A or B.")


OPTIONS = ("option-a", "option-b")
START = [("bot", "rust.builder"), ("session", "sess-beta-02"), ("waiting", "The request p5q6r7 waits for a builder.")]
SUBJECT = [("subject", REF_M)]
RECEIPT = [("receipt", "received")]
OPT = "hail/1 wrote the options as lines of the body; hail/2 writes them as keys."
ALL = "hail/1 gave the first fault it met; hail/2 gives every fault."
GONE = "hail/1 knew the key on a sealed hail; hail/2 has no sealed hail and retires the key."

# ---------------------------------------------------------------------------------------------
# What passes
# ---------------------------------------------------------------------------------------------
case("information-plain", hail(), "marker.INFORMATION", "Information for the record: no ask, no receipt.",
     carries=["edition-3/information-no-receipt", "edition-3/body-sufficiency-not-checkable"])
case("information-receipt", hail(keys=RECEIPT), "key.receipt", "A receipt is asked for.", carries=["edition-3/information-receipt"])
case("advice-plain", hail("ADVICE"), "marker.ADVICE", "A recommendation.")
case("warning-with-receipt", hail("WARNING", keys=RECEIPT), "marker.WARNING", "A warning asks for its receipt.")
case("question-with-ask", hail("QUESTION", ask="Is the lane open?"), "marker.QUESTION", "A question to a bot.")
case("answer-with-reference", hail("ANSWER", re=(REF_P,)), "marker.ANSWER", "An answer.", carries=["edition-3/new-answer-not-owed"])
case("request-with-ask", hail("REQUEST", ask="Build lane 4."), "marker.REQUEST", "A request.", carries=["edition-3/request-answer-no-receipt"])
case("request-with-due-by", hail("REQUEST", ask="Build lane 4.", keys=[("due-by", "2026-12-20T10:00:00Z")]), "key.due-by",
     "A request that says by when it is to be done.")
case("request-with-due-by-and-an-offset", hail("REQUEST", ask="Build lane 4.", keys=[("due-by", "2026-12-20T12:00:00+02:00")]), "use.due-by",
     "The same time, written with an offset.")
case("stop-one-subject", hail("STOP", keys=SUBJECT), "marker.STOP", "A stop names one subject.")
case("received-one-reference", hail("RECEIVED", re=(REF_P,)), "marker.RECEIVED", "A receipt names what it answers.")
case("wilco-one-reference", hail("WILCO", re=(REF_P,)), "marker.WILCO", "Will comply.")
case("done-one-reference", hail("DONE", re=(REF_P,)), "marker.DONE", "Finished; no result source is asked.",
     carries=["receipt-re-one-id", "edition-3/done-no-result-source"])
case("done-two-references", hail("DONE", re=(REF_P, REF_Q)), "define.answers", "A receipt that answers two hails.",
     carries=["receipt-re-two-ids"], changed="hail/1 wrote two ids on one line; hail/2 writes one reference a line.")
case("declined-with-reason", hail("DECLINED", re=(REF_P,), keys=[("reason", "cant-act")]), "marker.DECLINED", "Declined, with a reason of the set.")
START3 = ("[record]", 'spec = "hail/2-draft"', "rules-version = 1")
GOV = dict(frm=PERSON, to="record", body=START3)
case("governance-from-a-person", hail("GOVERNANCE", **GOV), "marker.GOVERNANCE", "A governing hail: to the record, no source, from a person.")
B64 = "U1NIU0lHAAAAAQAAADMAAAALc3NoLWVkMjU1MTkAAAAgRXhhbXBsZQ=="


def signed(text, *labels):
    """The hail, followed by one signature block of each label."""
    return text + "".join("-----BEGIN %s SIGNATURE-----\n%s\n-----END %s SIGNATURE-----\n" % (x, B64, x) for x in labels)


case("signature-of-the-label-ssh", signed(hail(), "SSH", "SSH"), "define.signature-label", "Two signature blocks of the label SSH.")
case("self-governance-from-a-person", hail("SELF-GOVERNANCE", **GOV), "marker.SELF-GOVERNANCE", "A person's own part.")
case("profile-of-a-person", hail("PROFILE", keys=[("profile-for", "person.morgan")], **GOV), "marker.PROFILE", "A profile of a person.")
case("profile-of-a-team", hail("PROFILE", keys=[("profile-for", "rust")], **GOV), "key.profile-for", "A profile of a team.")
RED = dict(frm=PERSON, to="record", body=("A key was pasted into this hail.",))
case("redaction-of-a-hail", hail("REDACTION", re=(REF_P,), keys=[("reason", "secret-leak"), ("original-after", "none")], **RED),
     "marker.REDACTION", "A redaction of a hail: its reference, and what the hail's after lines held.")
ASSET = "events/assets/%s.png %s" % (SHA, SHA)
case("redaction-of-an-asset", hail("REDACTION", keys=[("reason", "legal-erasure"), ("redacted-asset", ASSET)], **RED),
     "define.redaction-target", "A redaction of a picture.")
DEC = dict(frm=PERSON, to="org.coordinator", re=(REF_P,))
case("decision-yes", hail("DECISION", keys=[("answer", "yes")], body=(), **DEC), "marker.DECISION", "A decision: yes needs no reason.")
case("decision-no-with-reason", hail("DECISION", keys=[("answer", "no")], body=("The window is closed.",), **DEC), "define.decision-reason",
     "A no with its reason in the body.")
case("decision-later", hail("DECISION", keys=[("answer", "later 2026-12-10T09:00:00+00:00")], body=(), **DEC), "key.answer", "Later, with a time.",
     carries=["answer-later"])
case("decision-option-standing", hail("DECISION", keys=[("answer", "option B"), ("scope", "standing")], body=(), **DEC), "key.scope",
     "An option, as a standing rule.")
VER = dict(frm=REVIEWER, re=(REF_P,))
case("verdict-ready", hail("VERDICT", keys=[("verdict", "ready"), ("tier", "standard")], **VER), "marker.VERDICT", "Ready, with its tier.")
case("verdict-changes-requested", hail("VERDICT", keys=[("verdict", "changes-requested")], **VER), "define.verdict-tier", "No tier beside another verdict.")
case("expire-one-reference", hail("EXPIRE", re=(REF_P,)), "marker.EXPIRE", "An ask is closed as expired.")
case("away-from-a-person", hail("AWAY", frm=PERSON, to="org.coordinator"), "marker.AWAY", "The principal is away.")
case("back-from-a-person", hail("BACK", frm=PERSON, to="org.coordinator"), "marker.BACK", "The principal is back.")
case("start-of-a-session", hail("START", keys=START, matter=REF_M), "marker.START", "A session is started by another.")
SELF = dict(frm="rust.builder sess-beta-02", keys=START[:2])
case("end-of-own-session", hail("END", **SELF), "marker.END", "A session ends itself.")
case("claim-of-a-matter", hail("CLAIM", matter=REF_M, **SELF), "marker.CLAIM", "A session takes a matter.")
case("release-of-a-matter", hail("RELEASE", matter=REF_M, **SELF), "marker.RELEASE", "A session lets a matter go.")
case("forced-end", hail("FORCED END", frm=GATE, keys=START[:2]), "marker.FORCED END", "A session is ended by another.")
COUNT = ("[usage]", 'mode = "cumulative"', "[models.model-a]", "input = 1200", "output = 340")
OWN = [("bot", "rust.planner"), ("session", "sess-alpha-01")]
USE = dict(to="record", body=COUNT)
case("usage-of-its-own-session", hail("USAGE", keys=OWN, **USE), "marker.USAGE",
     "A session files a checkpoint of its own use: the session in its keys is the one in from, and that is no fault here.")
case("usage-of-another-session", hail("USAGE", frm=GATE, keys=START[:2], **USE), "hail.USAGE", "Another bot files the checkpoint of a session.")
case("usage-from-a-person", hail("USAGE", frm=PERSON, keys=OWN, **USE), "hail.USAGE", "A person files the checkpoint of a session.")
case("usage-with-matter-reference-and-supersedes", hail("USAGE", re=(REF_P,), matter=REF_M, keys=[("supersedes", REF_Q)] + OWN, **USE), "hail.USAGE",
     "A checkpoint that names what it was used for, its matter, and an earlier checkpoint it withdraws.")
case("unknown-marker", hail("NUDGE", keys=RECEIPT), "define.unknown-marker", "A marker no file names is read as INFORMATION.")
case("owner-ask-decide", owner_ask(), "define.decision-ask", "An ask for a decision with two options.")
case("owner-ask-five-options", owner_ask(option_c="Ask the other team first.", option_d="Split the check.", option_e="Drop the check."),
     "define.options", "Five options, a to e.")
case("owner-ask-allow-once", owner_ask(drop=OPTIONS, kind="allow-once"), "define.options", "An ask to allow one act: no options.")
case("owner-ask-decide-by-with-z", owner_ask(decide_by="2026-12-10T10:00:00Z"), "key.decide-by", "A decide-by written with Z.",
     carries=["owner-ask-bad-decide-by"], changed="hail/1 asked an offset in digits; hail/2 has one form of a time, the envelope's, which takes Z.")
case("ask-to-a-person", owner_ask(to="person.bob"), "define.decision-ask", "A QUESTION to a person that carries kind is an ask for a decision.")
case("gate-question-urgent", hail("QUESTION", to="org.coordinator", ask="May I push lane 4 today?",
                                  keys=[("for", "owner"), ("urgent", "The window closes at noon."), ("harm-by", "2026-12-09T12:00:00Z")]),
     "define.gate", "A bot's question for the owner, urgent, with the time of harm.")
case("member-ask-for-team", hail("QUESTION", frm=PERSON, to="owner", ask="May the team take lane 5?",
                                 keys=ask_keys(drop=OPTIONS + ("raised-by",), kind="owner-act", clarify="person.morgan", for_team="rust")),
     "key.for-team", "A person's own ask, naming the team.")
case("keys-of-the-work", hail("REQUEST", ask="Build lane 4.", keys=[
    ("supersedes", REF_Q), ("written-against", "workbook@" + COMMIT), ("written-against", "pull request 9 open"), ("model", "model-5 high"),
    ("rule-file", "style workbook@" + COMMIT), ("brief", "lane-4.r2 " + SHA), ("subject", REF_M), ("decision", REF_Q)]),
     "key.written-against", "The keys that say what a hail was written against, by what, and under which brief.")
case("matter-keys", hail(keys=[("matter-name", "lane-four"), ("matter-title", "Lane four"), ("matter-team", "rust"), ("matter-parent", REF_M),
                               ("matter-serves", REF_Q), ("matter-status", "open"), ("matter-tag", "security"), ("matter-tag", "rust-lane")]),
     "key.matter-name", "The keys of a matter.", carries=["edition-3/plan-team-present"],
     changed="hail/1 wrote the team into the matter string; hail/2 names it in the key matter-team.")
case("disclosure", hail(keys=[("disclosure-to", "The auditor of the client, by mail."), ("disclosure-until", "2026-12-31T00:00:00Z")]),
     "define.disclosure", "A disclosure names to whom and until when.")
case("take-up", hail(keys=[("take-up", REF_P)]), "key.take-up", "A person takes up an ask.")
case("hand-back", hail(keys=[("hand-back", REF_P)]), "key.hand-back", "A person hands an ask back.")
case("start-with-skills", hail("START", keys=START + [("skills", "org:skills/code-review"), ("skills", "org:skills/release")], matter=REF_M),
     "key.skills", "A start that names the skills it supplies.")
case("unknown-key-skipped", hail(keys=[("sample", "one")]), "define.unknown-key-refused", "On a message a key no file names is skipped.")
case("warning-outcome", hail("WARNING", re=(REF_P,), keys=RECEIPT + [("outcome", "unknown")]), "key.outcome", "An act whose outcome is unknown.")
case("answer-disposition", hail("ANSWER", re=(REF_P,), keys=[("disposition", "relayed")]), "key.disposition", "A gate's answer.")
case("warning-urgent-concern", hail("WARNING", keys=RECEIPT + [("urgent", "The key may be leaked."), ("raised-by", "rust.builder")]),
     "key.raised-by", "An urgent concern, relayed.")

# ---------------------------------------------------------------------------------------------
# Markers
# ---------------------------------------------------------------------------------------------
RM = ("h-reserved-marker", at("marker"))
refuse("instruction", hail("INSTRUCTION"), "define.never", "The marker INSTRUCTION stands on no hail.", RM, carries=["instruction"])
refuse("decision-from-a-bot", hail("DECISION", re=(REF_P,), keys=[("answer", "yes")], body=()), "define.reserved-marker",
       "A decision is a person's.", RM, carries=["decision-from-a-bot"])
refuse("away-from-a-bot", hail("AWAY", to="org.coordinator"), "define.reserved-marker", "Only a person says that the principal is away.", RM,
       carries=["away-from-a-bot"])
refuse("governance-from-a-bot", hail("GOVERNANCE", to="record", body=START3), "define.reserved-marker", "A bot sends no governing hail.", RM)
refuse("ask-missing-on-request", hail("REQUEST"), "define.marker-ask", "A request without its ask.", ("h-ask-missing", "ask"), carries=["ask-missing"])
refuse("ask-missing-on-question", hail("QUESTION"), "define.marker-ask", "A question without its ask.", ("h-ask-missing", "ask"),
       carries=["ask-missing-on-question"])
refuse("ask-on-answer", hail("ANSWER", re=(REF_P,), ask="Is that all?"), "define.marker-ask", "An answer with an ask.", ("h-ask-forbidden", "ask"),
       carries=["ask-on-answer"])
refuse("unknown-marker-with-ask", hail("NUDGE", ask="Either decline, or send WILCO."), "define.marker-ask",
       "A marker read as INFORMATION takes no ask.", ("h-ask-forbidden", "ask"), carries=["marker-unknown-with-ask"])
for m in ("RECEIVED", "WILCO", "DONE", "DECLINED"):
    k = [("reason", "refused")] if m == "DECLINED" else []
    refuse("receipt-re-none-" + m.lower(), hail(m, keys=k), "define.answers", "A %s that names nothing." % m, ("h-receipt-re", at("re")),
           carries=["receipt-re-%s-none" % m.lower()])
    refuse("receipt-re-free-text-" + m.lower(), hail(m, re=("the previous request",), keys=k), "slot.re",
           "Free text in re is the envelope's fault; the vocabulary is then not checked.", ("h-re", at("re")), reports=["vocabulary-not-checked"],
           carries=["receipt-re-%s-free-description" % m.lower()])
refuse("decision-two-references", hail("DECISION", frm=PERSON, to="org.coordinator", re=(REF_P, REF_Q), keys=[("answer", "yes")], body=()),
       "define.answers", "A decision names its one ask.", ("h-receipt-re", at("re")))
refuse("verdict-names-nothing", hail("VERDICT", frm=REVIEWER, keys=[("verdict", "blocked")]), "define.answers", "A verdict names its submission.",
       ("h-receipt-re", at("re")))
refuse("done-names-nothing-and-carries-disposition", hail("DONE", keys=[("disposition", "answered")]), "define.answers",
       "Two faults of one receipt.", ("h-receipt-re", at("re")), ("h-key-not-allowed", at("disposition")),
       carries=["receipt-re-before-key-not-allowed"], changed=ALL)
refuse("done-id-of-another-sender", hail("DONE", id="20261209T1100Z-rust.builder-s8t9v2"), "define.id",
       "The id's sender is the envelope's fault; the vocabulary is then not checked.", ("h-id-sender", at("id")),
       reports=["vocabulary-not-checked"], carries=["receipt-re-after-id-sender"])
refuse("from-owner-pair", hail(frm="owner pair", id="20261209T1100Z-rust.planner-s8t9v2"), "slot.from",
       "The old sender owner pair fits no form of from.", ("h-address-form", at("from")), reports=["vocabulary-not-checked"],
       carries=["retired-owner-pair"], changed="hail/1 named the retired form; in hail/2 the envelope's form of from leaves no room for it.")
RC = "h-record-marker"
refuse("governance-to-a-bot", hail("GOVERNANCE", frm=PERSON, body=START3), "define.governance-frame", "A governing hail goes to the record.",
       (RC, at("to")))
refuse("profile-with-a-source", hail("PROFILE", frm=PERSON, to="record", keys=[("profile-for", "person.morgan")], sources=("workbook@" + COMMIT,),
                                    body=("See [src#1].",)), "define.record-marker", "A hail to the record holds no source.", (RC, at("sources")))
refuse("information-to-the-record", hail(to="record"), "define.record-marker", "Only a marker whose entry says so goes to the record.", (RC, at("to")))
refuse("usage-to-a-bot", hail("USAGE", keys=OWN, body=COUNT), "define.record-marker", "A checkpoint goes to the record and to nobody else.", (RC, at("to")))
refuse("usage-with-a-source", hail("USAGE", keys=OWN, to="record", sources=("workbook@" + COMMIT,), body=COUNT + ("# see [src#1]",)),
       "define.record-marker", "A checkpoint holds no source.", (RC, at("sources")))
refuse("usage-without-bot", hail("USAGE", keys=OWN[1:], **USE), "define.needed", "A checkpoint names the bot it counts.", ("h-key-missing", at("bot")))
refuse("usage-without-session", hail("USAGE", keys=OWN[:1], **USE), "define.needed", "A checkpoint names the session it counts.",
       ("h-key-missing", at("session")))
refuse("usage-with-a-receipt", hail("USAGE", keys=OWN + RECEIPT, **USE), "define.allowed", "A checkpoint asks for no receipt.",
       ("h-key-not-allowed", at("receipt")))
refuse("usage-with-a-brief", hail("USAGE", keys=OWN + [("brief", "lane-4.r2 " + SHA)], **USE), "define.allowed", "A checkpoint carries no brief.",
       ("h-key-not-allowed", at("brief")))
refuse("usage-with-waiting", hail("USAGE", keys=OWN + START[2:], **USE), "define.allowed", "The key waiting stands on a START alone.",
       ("h-key-not-allowed", at("waiting")))
refuse("usage-with-an-ask", hail("USAGE", keys=OWN, ask="Is that too much?", **USE), "define.marker-ask", "A checkpoint asks nothing.",
       ("h-ask-forbidden", "ask"))
refuse("usage-with-an-unknown-key", hail("USAGE", keys=OWN + [("sample", "one")], **USE), "define.unknown-key-refused",
       "A key that no file names is refused on a checkpoint.", ("h-key-not-allowed", at("sample")))
refuse("usage-of-a-person", hail("USAGE", keys=[("bot", "person.morgan")] + OWN[1:], **USE), "use.bot", "What is counted is a session of a bot.",
       ("h-address-form", at("bot")))
refuse("to-an-unknown-word", hail(to="everyone"), "define.to-word", "A single word in to is a word of the set to-word.", ("h-keyword-form", at("to")))
# who else is shown a hail
CP = "h-value-form"
case("copy-to-all", hail(keys=[("copy", "all")]), "key.copy", "A hail that everybody of the record is shown.")
case("copy-to-targets", hail("REQUEST", ask="Build lane 4.", keys=[("copy", "person.morgan, docs, owner, host, rust.builder")]), "define.copy",
     "A person, a team, the owners, the host and a bot are shown a request that is to another.")
case("question-with-copy-to-the-owner", hail("QUESTION", ask="Is lane 4 built?", keys=[("copy", "owner")]), "use.copy",
     "A question to a bot that the owner is shown. It is no ask for a decision: it carries none of the keys of one, and needs none.")
case("warning-with-a-copy", hail("WARNING", keys=RECEIPT + [("copy", "audit")]), "use.copy", "A warning that a team is shown.")
case("decision-with-a-copy", hail("DECISION", keys=[("answer", "yes"), ("copy", "rust")], body=(), **DEC), "use.copy", "A decision that a team is shown.")
case("unknown-marker-with-a-copy", hail("NUDGE", keys=[("copy", "rust")]), "use.copy", "A marker read as INFORMATION takes the key as that does.")
case("information-to-all-with-a-copy", hail(to="all", keys=[("copy", "all")]), "key.copy", "A hail to everybody may say that everybody is shown it; it says nothing more.")
case("copy-with-a-scope", hail(keys=[("copy", "acme~rust.planner")]), "define.scope", "A scope in an address of copy: the hail is not judged.",
     verdict="not-judged", unjudged=[("h-scope-unassigned", at("copy"))])
for word, value in (("all-beside-a-target", "all, rust"), ("a-target-beside-all", "rust, all"), ("a-session", "rust.planner sess-1"),
                    ("no-space-after-the-comma", "rust,docs"), ("a-capital", "Rust"), ("a-full-reference", REF_P)):
    refuse("copy-with-" + word, hail(keys=[("copy", value)]), "key.copy", "The value of copy is the word all alone, or addresses and names.", (CP, at("copy")))
for word in ("record", "person", "self", "hail"):
    refuse("copy-to-the-reserved-name-" + word, hail(keys=[("copy", "rust, " + word)]), "define.copy",
           "A reserved name alone in copy is owner or host.", ("h-name-reserved", at("copy")))
refuse("copy-to-an-address-with-a-reserved-name", hail(keys=[("copy", "person.owner")]), "define.reserved", "An address in copy is held as any address.",
       ("h-name-reserved", at("copy")))
refuse("copy-to-a-name-too-long", hail(keys=[("copy", "a" * 49)]), "define.copy", "A name of forty-nine bytes alone in copy.", ("h-limit-exceeded", at("copy")))
refuse("copy-twice", hail(keys=[("copy", "rust"), ("copy", "docs")]), "define.once", "The key stands on one line.", ("h-key-twice", at("copy")))
NO_COPY = [("GOVERNANCE", dict(GOV)), ("SELF-GOVERNANCE", dict(GOV)), ("PROFILE", dict(GOV, keys=[("profile-for", "person.morgan")])),
           ("REDACTION", dict(RED, re=(REF_P,), keys=[("reason", "secret-leak"), ("original-after", "none")])),
           ("RECEIVED", dict(re=(REF_P,))), ("WILCO", dict(re=(REF_P,))), ("DONE", dict(re=(REF_P,))), ("DECLINED", dict(re=(REF_P,), keys=[("reason", "cant-act")])),
           ("EXPIRE", dict(re=(REF_P,))), ("AWAY", dict(frm=PERSON, to="org.coordinator")), ("BACK", dict(frm=PERSON, to="org.coordinator")),
           ("START", dict(keys=START, matter=REF_M)), ("END", dict(SELF)), ("CLAIM", dict(SELF, matter=REF_M)), ("RELEASE", dict(SELF, matter=REF_M)),
           ("FORCED END", dict(frm=GATE, keys=START[:2])), ("USAGE", dict(USE, keys=OWN, matter=REF_M))]
for marker, base in NO_COPY:
    refuse("copy-on-%s" % marker.lower().replace(" ", "-"), hail(marker, **dict(base, keys=list(base.get("keys", [])) + [("copy", "rust")])),
           "define.allowed", "The key copy stands on no %s." % marker, ("h-key-not-allowed", at("copy")))
# no hail carries bcc
BCC = [("information", hail(keys=[("bcc", "person.morgan")])), ("advice", hail("ADVICE", keys=[("bcc", "audit.auditor")])),
       ("unknown-marker", hail("NUDGE", keys=[("bcc", "owner")])), ("question", hail("QUESTION", ask="Is lane 4 built?", keys=[("bcc", "person.morgan")])),
       ("request", hail("REQUEST", ask="Build lane 4.", keys=[("bcc", "person.morgan")])),
       ("warning", hail("WARNING", keys=RECEIPT + [("bcc", "person.morgan")])), ("answer", hail("ANSWER", re=(REF_P,), keys=[("bcc", "person.morgan")])),
       ("stop", hail("STOP", keys=[("subject", "lane-4"), ("bcc", "person.morgan")])), ("done", hail("DONE", re=(REF_P,), keys=[("bcc", "person.morgan")])),
       ("decision", hail("DECISION", keys=[("answer", "yes"), ("bcc", "person.morgan")], body=(), **DEC)),
       ("verdict", hail("VERDICT", keys=[("verdict", "ready"), ("tier", "standard"), ("bcc", "person.morgan")], **VER)),
       ("governance", hail("GOVERNANCE", keys=[("bcc", "person.morgan")], **GOV)),
       ("profile", hail("PROFILE", keys=[("profile-for", "person.morgan"), ("bcc", "person.morgan")], **GOV)),
       ("usage", hail("USAGE", keys=OWN + [("bcc", "person.morgan")], **USE)), ("start", hail("START", keys=START + [("bcc", "person.morgan")], matter=REF_M))]
for word, data in BCC:
    refuse("bcc-on-%s" % word, data, "define.allowed", "The key bcc stands on no marker: a hail that carries it is refused, and never read past it.",
           ("h-key-not-allowed", at("bcc")))
case("matter-parent-none", hail(keys=[("matter-parent", "none")], matter=REF_M), "key.matter-parent", "The word none in matter-parent: the matter is to have no parent.")
refuse("matter-parent-capitalised-none", hail(keys=[("matter-parent", "None")], matter=REF_M), "key.matter-parent", "The word is none, in small letters.",
       ("h-id", at("matter-parent")))
# a hail to everybody of the record
TA = "h-to-all"
case("information-to-all", hail(to="all"), "define.to-all", "An INFORMATION to everybody of the record.")
case("advice-to-all", hail("ADVICE", to="all", matter=REF_M), "set.to-all-marker", "An ADVICE to everybody, of a matter.")
case("unknown-marker-to-all", hail("NUDGE", to="all"), "define.to-all", "A marker no file names is read as INFORMATION, and goes to everybody as that does.")
refuse("information-to-all-with-a-receipt", hail(to="all", keys=RECEIPT), "define.to-all", "Nobody owes a receipt to a hail to everybody.",
       ("h-key-not-allowed", at("receipt")))
refuse("unknown-marker-to-all-with-a-receipt", hail("NUDGE", to="all", keys=RECEIPT), "define.to-all", "The same on a marker read as INFORMATION.",
       ("h-key-not-allowed", at("receipt")))
TO_ALL = [("question", hail("QUESTION", to="all", ask="Is lane 4 built?")), ("request", hail("REQUEST", to="all", ask="Build lane 4.")),
          ("answer", hail("ANSWER", to="all", re=(REF_P,))),
          ("stop", hail("STOP", to="all", keys=[("subject", "lane-4")])), ("received", hail("RECEIVED", to="all", re=(REF_P,))),
          ("wilco", hail("WILCO", to="all", re=(REF_P,))), ("done", hail("DONE", to="all", re=(REF_P,))),
          ("declined", hail("DECLINED", to="all", re=(REF_P,), keys=[("reason", "cant-act")])),
          ("decision", hail("DECISION", keys=[("answer", "yes")], body=(), **dict(DEC, to="all"))),
          ("verdict", hail("VERDICT", keys=[("verdict", "ready"), ("tier", "standard")], **dict(VER, to="all"))),
          ("expire", hail("EXPIRE", to="all", re=(REF_P,))), ("away", hail("AWAY", frm=PERSON, to="all")), ("back", hail("BACK", frm=PERSON, to="all")),
          ("start", hail("START", to="all", keys=START, matter=REF_M)), ("end", hail("END", **dict(SELF, to="all"))),
          ("claim", hail("CLAIM", matter=REF_M, **dict(SELF, to="all"))), ("release", hail("RELEASE", matter=REF_M, **dict(SELF, to="all"))),
          ("forced-end", hail("FORCED END", frm=GATE, to="all", keys=START[:2]))]
for word, data in TO_ALL:
    refuse("%s-to-all" % word, data, "define.to-all", "A hail of this marker names whom it is for; it does not go to everybody.", (TA, at("to")))
refuse("warning-to-all", hail("WARNING", to="all", keys=RECEIPT), "define.to-all",
       "A warning does not go to everybody. That is its one fault: its receipt is not barred, for the bar is of a hail that may go to everybody.",
       (TA, at("to")))
refuse("profile-to-all", hail("PROFILE", keys=[("profile-for", "person.morgan")], **dict(GOV, to="all")), "define.record-marker",
       "A profile goes to the record. The fault is that of its marker, once.", ("h-record-marker", at("to")))
refuse("usage-to-all", hail("USAGE", keys=OWN, **dict(USE, to="all")), "define.record-marker", "A checkpoint goes to the record.",
       ("h-record-marker", at("to")))

# ---------------------------------------------------------------------------------------------
# Keys: where they may stand, and what a marker needs
# ---------------------------------------------------------------------------------------------
NA = "h-key-not-allowed"
# the keys that make or change a matter stand on no hail that tells the record about the record, about a person's presence or about a session
case("request-opens-a-matter", hail("REQUEST", ask="Build lane 4.", keys=[("matter-name", "lane-four"), ("matter-title", "Lane four"),
                                    ("matter-team", "rust"), ("matter-parent", REF_M), ("matter-serves", REF_Q), ("matter-tag", "rust-lane")]),
     "use.matter-name", "A request that opens a matter: the keys of a matter stand on a hail of the work.")
case("decision-closes-a-matter", hail("DECISION", keys=[("answer", "yes"), ("matter-status", "closed")], body=(), matter=REF_M, **DEC),
     "use.matter-status", "A decision of a matter that closes it.")
case("done-closes-a-matter", hail("DONE", re=(REF_P,), matter=REF_M, keys=[("matter-status", "closed"), ("matter-title", "Lane four, built")]),
     "use.matter-title", "A receipt of a matter that closes it and gives it another title.")
NO_CHANGE = [("GOVERNANCE", dict(GOV)), ("SELF-GOVERNANCE", dict(GOV)), ("PROFILE", dict(GOV, keys=[("profile-for", "person.morgan")])),
             ("REDACTION", dict(RED, re=(REF_P,), keys=[("reason", "secret-leak"), ("original-after", "none")])), ("EXPIRE", dict(re=(REF_P,))),
             ("AWAY", dict(frm=PERSON, to="org.coordinator")), ("BACK", dict(frm=PERSON, to="org.coordinator")),
             ("START", dict(keys=START, matter=REF_M)), ("END", dict(SELF)), ("CLAIM", dict(SELF, matter=REF_M)), ("RELEASE", dict(SELF, matter=REF_M)),
             ("FORCED END", dict(frm=GATE, keys=START[:2])), ("USAGE", dict(USE, keys=OWN, matter=REF_M))]
MATTER_SAYS = [("matter-name", "lane-four"), ("matter-title", "Lane four"), ("matter-team", "rust"), ("matter-parent", REF_M),
               ("matter-serves", REF_Q), ("matter-tag", "security"), ("matter-status", "closed")]
for marker, base in NO_CHANGE:
    for key, value in MATTER_SAYS:
        refuse("%s-on-%s" % (key, marker.lower().replace(" ", "-")), hail(marker, **dict(base, keys=list(base.get("keys", [])) + [(key, value)])),
               "define.allowed", "The key %s stands on no %s: such a hail makes no matter and changes none." % (key, marker), (NA, at(key)))
refuse("profile-opens-a-matter", hail("PROFILE", **dict(GOV, keys=[("profile-for", "person.morgan"), ("matter-name", "sneak"), ("matter-title", "Sneak")])),
       "define.allowed", "A profile that would open a matter: each of the two keys is refused.", (NA, at("matter-name")), (NA, at("matter-title")))
refuse("bot-on-information", hail(keys=[("bot", "rust.builder")]), "define.allowed", "The key bot stands on the session controls and on a checkpoint of use, and on no other hail.",
       (NA, at("bot")), carries=["bot-on-information"])
refuse("brief-on-start", hail("START", keys=START + [("brief", "lane-4.r2 " + SHA)], matter=REF_M), "define.allowed", "A control carries no brief.",
       (NA, at("brief")), carries=["brief-on-start"])
refuse("disposition-on-question", hail("QUESTION", ask="Is the lane open?", keys=[("disposition", "answered")]), "define.allowed",
       "The key disposition stands on an ANSWER alone.", (NA, at("disposition")), carries=["disposition-on-question"])
refuse("for-on-request", hail("REQUEST", ask="Build lane 4.", keys=[("for", "owner")]), "define.allowed", "The key for stands on a QUESTION alone.",
       (NA, at("for")), carries=["for-on-request"])
refuse("outcome-on-information", hail(keys=[("outcome", "unknown")]), "define.allowed", "The key outcome stands on a WARNING alone.",
       (NA, at("outcome")), carries=["outcome-on-information"])
refuse("scope-on-question", hail("QUESTION", ask="Is the lane open?", keys=[("scope", "once")]), "define.allowed",
       "The key scope stands on a DECISION alone.", (NA, at("scope")), carries=["scope-on-question"])
refuse("waiting-on-claim", hail("CLAIM", matter=REF_M, frm="rust.builder sess-beta-02", keys=START), "define.allowed",
       "The key waiting stands on a START alone.", (NA, at("waiting")), carries=["waiting-on-claim"])
refuse("urgent-on-request", hail("REQUEST", ask="Build lane 4.", keys=[("urgent", "Today.")]), "define.allowed", "A request is not urgent by a key.",
       (NA, at("urgent")), carries=["urgent-on-request"])
refuse("receipt-on-received", hail("RECEIVED", re=(REF_P,), keys=RECEIPT), "define.receipt", "A receipt is not receipted.",
       ("h-receipt-loop", at("receipt")), carries=["edition-3/receipt-no-loop"])
refuse("receipt-on-answer", hail("ANSWER", re=(REF_P,), keys=RECEIPT), "define.allowed",
       "An answer owes no receipt: that is a rule of this version, where the loop of receipts is frozen.", (NA, at("receipt")))
refuse("key-not-allowed-is-not-checked-further", hail(keys=[("verdict", "maybe")]), "define.allowed",
       "A key that may not stand gives one fault: its value is not looked at.", (NA, at("verdict")))
refuse("key-twice-on-adjoining-lines", hail(keys=[("model", "model-5 high"), ("model", "model-5 high")]), "define.once",
       "A key of this file stands once, unless its entry says adjoining.", ("h-key-twice", at("model")))
KM = "h-key-missing"
refuse("stop-without-subject", hail("STOP"), "define.needed", "A stop names its subject.", (KM, at("subject")), carries=["stop-without-subject"])
refuse("declined-without-reason", hail("DECLINED", re=(REF_P,)), "define.needed", "A DECLINED gives its reason.", (KM, at("reason")))
refuse("decision-without-answer", hail("DECISION", body=(), **DEC), "define.needed", "A decision without its answer.", (KM, at("answer")),
       carries=["decision-without-answer"])
refuse("start-without-waiting", hail("START", keys=START[:2], matter=REF_M), "define.needed", "A start says what waits.", (KM, at("waiting")),
       carries=["start-without-waiting"])
refuse("claim-without-matter", hail("CLAIM", **SELF), "define.needed", "A claim names its matter.", (KM, at("matter")), carries=["claim-without-matter"])
refuse("warning-without-receipt", hail("WARNING"), "define.needed", "A warning asks for its receipt.", (KM, at("receipt")))
SL = "h-signature-label"
refuse("signature-of-another-label", signed(hail(), "PQ"), "define.signature-label",
       "A complete signature block of another label: the envelope takes it, this rules-version does not.", (SL, "signature 1"))
refuse("signature-of-another-label-after-one-of-ssh", signed(hail(), "SSH", "ML DSA 87"), "define.signature-label",
       "A block of the label SSH, then one of another label: the fault stands at the second block.", (SL, "signature 2"))
refuse("signature-two-of-another-label", signed(hail(), "PQ", "HAIL"), "define.signature-label", "Each block of another label is named.",
       (SL, "signature 1"), (SL, "signature 2"))
refuse("signature-of-another-label-and-a-missing-key", signed(hail("WARNING"), "PQ"), "define.signature-label",
       "A missing key stands after the sources line, a block after the closing line: the faults come in that order.",
       (KM, at("receipt")), (SL, "signature 1"))
refuse("governance-of-this-version-in-another-armor", signed(hail("GOVERNANCE", **GOV), "PQ"), "define.signature-label",
       "A governing hail of rules-version 1 with a block of another label: this version's rule is applied to it.", (SL, "signature 1"))
refuse("profile-without-profile-for", hail("PROFILE", **GOV), "define.needed", "A profile says whose it is.", (KM, at("profile-for")))
refuse("verdict-without-verdict", hail("VERDICT", **VER), "define.needed", "A verdict without its verdict.", (KM, at("verdict")))
refuse("start-missing-three-keys", hail("START", keys=START[:1]), "define.needed",
       "Three missing keys: the envelope's key first, then the keys of this file in the order of its table.",
       (KM, at("matter")), (KM, at("session")), (KM, at("waiting")))
refuse("decision-with-an-unknown-key", hail("DECISION", keys=[("answer", "yes"), ("sample", "one")], body=(), **DEC), "define.unknown-key-refused",
       "What a person signs as a decision holds no key a reader skips.", (NA, at("sample")))
refuse("governance-with-an-unknown-key", hail("GOVERNANCE", keys=[("sample", "one")], **GOV), "define.unknown-key-refused",
       "A governing hail holds no key a reader skips.", (NA, at("sample")))

# ---------------------------------------------------------------------------------------------
# Values
# ---------------------------------------------------------------------------------------------
refuse("decide-by-not-real", owner_ask(decide_by="2026-02-30T10:00:00Z"), "define.value", "The thirtieth of February.", ("h-time", at("decide-by")))
refuse("due-by-not-real", hail("REQUEST", ask="Build lane 4.", keys=[("due-by", "2026-02-30T10:00:00Z")]), "define.value",
       "A request that is due on the thirtieth of February.", ("h-time", at("due-by")))
refuse("due-by-on-a-question", hail("QUESTION", ask="Is lane 4 built?", keys=[("due-by", "2026-12-20T10:00:00Z")]), "define.allowed",
       "The key due-by stands on a REQUEST alone. A question that is no ask for a decision carries no deadline.", (NA, at("due-by")))
refuse("due-by-on-an-information", hail("INFORMATION", keys=[("due-by", "2026-12-20T10:00:00Z")]), "define.allowed",
       "Nor does it stand on a hail that asks nothing.", (NA, at("due-by")))
refuse("due-by-twice", hail("REQUEST", ask="Build lane 4.", keys=[("due-by", "2026-12-20T10:00:00Z"), ("due-by", "2026-12-21T10:00:00Z")]), "define.once",
       "A request with two deadlines.", ("h-key-twice", at("due-by")))
refuse("decide-by-offset-of-a-day", owner_ask(decide_by="2026-12-11T10:00:00+24:00"), "define.value", "An offset of twenty-four hours.",
       ("h-time-offset", at("decide-by")), carries=["owner-ask-decide-by-offset-outside-a-day"])
refuse("answer-later-offset-of-a-day", hail("DECISION", keys=[("answer", "later 2026-12-10T09:00:00+24:00")], body=(), **DEC), "define.words",
       "Later, with an offset of twenty-four hours.", ("h-time-offset", at("answer")))
refuse("answer-later-not-real", hail("DECISION", keys=[("answer", "later 2026-02-30T09:00:00Z")], body=(), **DEC), "define.words",
       "Later, at a time that is none.", ("h-time", at("answer")))
refuse("matter-name-too-long", hail(keys=[("matter-name", "a" * 49), ("matter-title", "Long")]), "define.value",
       "A name of forty-nine bytes.", ("h-limit-exceeded", at("matter-name")))
refuse("supersedes-a-reserved-name", hail(keys=[("supersedes", "20261209T1010Z-con.pm-p5q6r7 " + "5" * 64)]), "define.reserved",
       "A reference in a key of this file is held to the envelope's rules of an address.", ("h-name-reserved", at("supersedes")))
case("supersedes-with-a-scope", hail(keys=[("supersedes", "20261209T1010Z-acme~person.bob-p5q6r7 " + "5" * 64)]), "define.scope",
     "A scope in a reference of this file: the hail is not judged.", verdict="not-judged", unjudged=[("h-scope-unassigned", at("supersedes"))])
RT = "h-retired"
refuse("retired-pointer", hail(keys=[("pointer", "none")]), "define.retired", "The old key pointer.", ("h-pointer", at("pointer")),
       carries=["edition-3/sources-and-pointer"])
for old in ("acting-for", "handover", "roster"):
    refuse("retired-" + old, hail(keys=[(old, "one")]), "define.retired", "The retired key %s." % old, (RT, at(old)), carries=["retired-" + old])
refuse("retired-kind-grant-change", owner_ask(drop=OPTIONS, kind="grant-change"), "define.retired-kind", "The retired kind of ask.", (RT, at("kind")),
       carries=["retired-grant-change"])
refuse("retired-sealed-keys", hail(keys=[("sealed-to", "age1ve2k4cl39dnxy7vsp9ssa57ksmuqjknr0m68k6nrwmkarlfah9usm7vg9j"), ("min-class", "K1")]),
       "define.retired", "The two keys of a sealed hail.", (RT, at("sealed-to")), (RT, at("min-class")),
       carries=["sealed-keys-on-plain", "sealed-to-on-plain", "min-class-on-plain"], changed=GONE)
FORMS = [
    ("supersedes-is-no-reference", hail(keys=[("supersedes", "none")]), "supersedes", "h-id", ["supersedes-not-an-id"]),
    ("reason-of-no-set", hail("DECLINED", re=(REF_P,), keys=[("reason", "tired")]), "reason", "h-keyword-form", []),
    ("reason-of-the-other-marker", hail("REDACTION", re=(REF_P,), keys=[("reason", "cant-act"), ("original-after", "none")], **RED), "reason",
     "h-keyword-form", []),
    ("verdict-of-no-set", hail("VERDICT", keys=[("verdict", "maybe")], **VER), "verdict", "h-keyword-form", []),
    ("tier-of-no-set", hail("VERDICT", keys=[("verdict", "ready"), ("tier", "high")], **VER), "tier", "h-keyword-form", []),
    ("written-against-short-commit", hail(keys=[("written-against", "workbook@950a7d8")]), "written-against", "h-written-against-form",
     ["written-against-short-commit"]),
    ("written-against-upper-case-commit", hail(keys=[("written-against", "workbook@" + COMMIT.upper())]), "written-against",
     "h-written-against-form", ["written-against-upper-case-commit"]),
    ("written-against-a-time", hail(keys=[("written-against", "2026-12-09T11:00:00Z")]), "written-against", "h-written-against-form", []),
    ("model-one-word", hail(keys=[("model", "model")]), "model", "h-model-form", ["model-one-word"]),
    ("model-three-words", hail(keys=[("model", "model very high")]), "model", "h-model-form", ["model-three-words"]),
    ("rule-file-without-a-source", hail(keys=[("rule-file", "style")]), "rule-file", "h-value-form", []),
    ("receipt-capitalised", hail(keys=[("receipt", "Received")]), "receipt", "h-keyword-form", []),
    ("profile-for-a-bot", hail("PROFILE", keys=[("profile-for", "rust.planner")], **GOV), "profile-for", "h-value-form", []),
    ("original-after-is-no-reference", hail("REDACTION", re=(REF_P,), keys=[("reason", "secret-leak"), ("original-after", "nothing")], **RED),
     "original-after", "h-id", []),
    ("redacted-asset-without-a-hash", hail("REDACTION", keys=[("reason", "secret-leak"), ("redacted-asset", "events/assets/picture.png")], **RED),
     "redacted-asset", "h-value-form", []),
    ("written-against-a-time-with-a-fraction", hail(keys=[("written-against", "2026-12-09T11:00:00.5Z")]), "written-against",
     "h-written-against-form", []),
    ("matter-name-with-capitals", hail(keys=[("matter-name", "Lane Four")]), "matter-name", "h-value-form", []),
    ("matter-team-with-a-capital", hail(keys=[("matter-team", "Rust")]), "matter-team", "h-value-form", []),
    ("matter-parent-is-no-reference", hail(keys=[("matter-parent", "lane-three")]), "matter-parent", "h-id", []),   # none is a word of the key now
    ("matter-serves-is-no-reference", hail(keys=[("matter-serves", "lane-three")]), "matter-serves", "h-id", []),
    ("matter-status-of-no-set", hail(keys=[("matter-status", "done")]), "matter-status", "h-keyword-form", []),
    ("matter-tag-with-a-capital", hail(keys=[("matter-tag", "Security")]), "matter-tag", "h-value-form", []),
    ("for-capitalised", hail("QUESTION", ask="May I push?", keys=[("for", "Owner")]), "for", "h-keyword-form", ["for-capitalised"]),
    ("for-team-with-a-capital", hail("QUESTION", frm=PERSON, to="owner", ask="May the team take lane 5?",
                                     keys=ask_keys(drop=OPTIONS + ("raised-by",), kind="owner-act", clarify="person.morgan", for_team="Rust")),
     "for-team", "h-value-form", []),
    ("disposition-of-no-set", hail("ANSWER", re=(REF_P,), keys=[("disposition", "unknown")]), "disposition", "h-keyword-form", ["disposition-unknown"]),
    ("harm-by-is-no-time", hail("WARNING", keys=RECEIPT + [("urgent", "Soon."), ("harm-by", "noon")]), "harm-by", "h-time", []),
    ("decide-by-is-no-time", owner_ask(decide_by="tomorrow"), "decide-by", "h-time", []),
    ("due-by-is-no-time", hail("REQUEST", ask="Build lane 4.", keys=[("due-by", "by Friday")]), "due-by", "h-time", []),
    ("kind-capitalised", owner_ask(drop=OPTIONS, kind="Decide"), "kind", "h-keyword-form", ["owner-ask-kind-capitalised"]),
    ("kind-of-no-set", owner_ask(drop=OPTIONS, kind="approve"), "kind", "h-keyword-form", ["owner-ask-kind-unknown"]),
    ("clarify-with-a-bad-address", owner_ask(clarify="rust.planner, Org.coordinator"), "clarify", "h-address-form", ["clarify-bad-address"]),
    ("raised-by-a-person", hail("WARNING", keys=RECEIPT + [("raised-by", "person.morgan")]), "raised-by", "h-address-form", []),
    ("answer-option-f", hail("DECISION", keys=[("answer", "option F")], body=(), **DEC), "answer", "h-answer-form", ["answer-option-f"]),
    ("answer-of-no-form", hail("DECISION", keys=[("answer", "maybe")], body=(), **DEC), "answer", "h-answer-form", ["answer-unknown"]),
    ("answer-later-without-a-time", hail("DECISION", keys=[("answer", "later tomorrow")], body=(), **DEC), "answer", "h-answer-form",
     ["answer-later-bad-time"]),
    ("scope-capitalised", hail("DECISION", keys=[("answer", "yes"), ("scope", "Once")], body=(), **DEC), "scope", "h-keyword-form",
     ["scope-capitalised"]),
    ("outcome-of-no-set", hail("WARNING", re=(REF_P,), keys=RECEIPT + [("outcome", "known")]), "outcome", "h-keyword-form", []),
    ("disclosure-until-is-no-time", hail(keys=[("disclosure-to", "The auditor."), ("disclosure-until", "soon")]), "disclosure-until", "h-time", []),
    ("take-up-is-no-reference", hail(keys=[("take-up", "the ask")]), "take-up", "h-id", []),
    ("hand-back-is-no-reference", hail(keys=[("hand-back", "the ask")]), "hand-back", "h-id", []),
    ("brief-without-hash", hail("REQUEST", ask="Build lane 4.", keys=[("brief", "lane-4")]), "brief", "h-brief-form", ["brief-without-hash"]),
    ("decision-is-no-reference", hail("WILCO", re=(REF_P,), keys=[("decision", "the decision")]), "decision", "h-id", []),
    ("bot-with-a-capital", hail("START", keys=[("bot", "Rust.builder")] + START[1:], matter=REF_M), "bot", "h-address-form", ["start-bot-upper-case"]),
    ("session-with-a-space", hail("START", keys=[START[0], ("session", "sess beta"), START[2]], matter=REF_M), "session", "h-value-form", []),
    ("skills-without-a-path", hail("START", keys=START + [("skills", "org")], matter=REF_M), "skills", "h-value-form", []),
]
WORDS = ("reason", "verdict", "tier", "receipt", "matter-status", "for", "disposition", "kind", "scope", "outcome", "answer", "model", "rule-file",
         "written-against", "skills", "raised-by")
for name, data, key, code, old in FORMS:
    refuse(name, data, ("use." if key in WORDS else "key.") + key,
           "The value of %s is no word the rules give it." % key if key in WORDS else "The value of %s does not fit its form." % key,
           (code, at(key)), carries=old)

# ---------------------------------------------------------------------------------------------
# Rules that tie keys together
# ---------------------------------------------------------------------------------------------
for key in ("kind", "why", "clarify", "decide-by"):
    refuse("owner-ask-without-" + key, owner_ask(drop=(key,)), "define.decision-ask", "An ask for a decision without %s." % key, (KM, at(key)),
           carries=["owner-ask-without-" + key])
refuse("owner-ask-without-its-keys", hail("QUESTION", frm=GATE, to="owner", re=(REF_P,), ask="May I push lane 4?"), "define.decision-ask",
       "Four missing keys stand in the order of the table of keys, not in the order a reader looks for them.",
       (KM, at("decide-by")), (KM, at("kind")), (KM, at("why")), (KM, at("clarify")))
refuse("kind-on-a-question-to-a-bot", hail("QUESTION", ask="Which task first?", keys=[("kind", "decide")]), "define.decision-ask",
       "A bot decides nothing: a question to a bot is no ask for a decision, and carries no kind.", (NA, at("kind")))
refuse("why-on-a-plain-question", hail("QUESTION", ask="Is the lane open?", keys=[("why", "I need to know.")]), "define.decision-ask",
       "A key of an ask for a decision on another question.", (NA, at("why")))
refuse("for-team-on-a-bot-ask", owner_ask(for_team="rust"), "define.decision-ask", "Only a person's ask names a team.", (NA, at("for-team")),
       carries=["for-team-on-bot-owner-ask"])
OP = "h-options"
refuse("options-not-sequential", owner_ask(drop=("option-b",), option_c="Ask the other team first."), "define.options",
       "Options a and c: b is missing.", (OP, at("option-b")), carries=["options-not-sequential"], changed=OPT)
refuse("options-one", owner_ask(drop=("option-b",)), "define.options", "One option is no choice.", (OP, at("option-b")), carries=["options-one"],
       changed=OPT)
refuse("options-on-allow-once", owner_ask(kind="allow-once"), "define.options", "An ask to allow one act takes no options.",
       (OP, at("option-a")), (OP, at("option-b")), carries=["options-on-allow-once"], changed=OPT)
LETTER = OPT + " A sixth is a choice this reader does not know: the hail is not judged, where hail/1 refused it."
case("options-six", owner_ask(option_c="C.", option_d="D.", option_e="E.", option_f="F."), "define.option-name",
     "A sixth option is not skipped: the hail is not judged.", verdict="not-judged", unjudged=[("h-option-unknown", at("option-f"))],
     carries=["options-label-f", "options-six"], changed=LETTER)
refuse("options-out-of-order", owner_ask().replace("option-a: Do the small check now.\noption-b: Keep the check queued.\n",
                                                  "option-b: Keep the check queued.\noption-a: Do the small check now.\n"),
       "define.options", "Option b before option a: the key that steps back gives the fault.", (OP, at("option-a")))
THREE = "option-a: Do the small check now.\noption-b: Keep the check queued.\noption-c: Ask the other team first.\n"
refuse("options-b-c-a", swap(owner_ask(option_c="Ask the other team first."), THREE,
                             "option-b: Keep the check queued.\noption-c: Ask the other team first.\noption-a: Do the small check now.\n"),
       "define.options", "Options b, c, a: a steps back.", (OP, at("option-a")))
refuse("options-c-a-b", swap(owner_ask(option_c="Ask the other team first."), THREE,
                             "option-c: Ask the other team first.\noption-a: Do the small check now.\noption-b: Keep the check queued.\n"),
       "define.options", "Options c, a, b: a and b both stand after a later letter.", (OP, at("option-a")), (OP, at("option-b")))
refuse("option-f-on-a-decision", hail("DECISION", keys=[("answer", "yes"), ("option-f", "F.")], body=(), **DEC), "define.unknown-key-refused",
       "On a marker that refuses unknown keys, a sixth option is refused, and its cause stands beside the fault.", (NA, at("option-f")),
       unjudged=[("h-option-unknown", at("option-f"))])
refuse("options-repeated", owner_ask(drop=("option-b",)).replace("option-a: Do the small check now.\n",
                                                                 "option-a: Do the small check now.\noption-a: Keep the check queued.\n"),
       "define.options", "Option a twice and no option b.", ("h-key-twice", at("option-a")), (OP, at("option-b")),
       carries=["options-label-repeated"], changed=OPT)
case("option-f-on-information", hail(keys=[("option-f", "F.")]), "define.option-name", "A key that begins with option- and is none of the five.",
     verdict="not-judged", unjudged=[("h-option-unknown", at("option-f"))])
case("options-not-judged-without-kind", hail("QUESTION", frm=GATE, to="owner", re=(REF_P,), ask="Choose A or B.", keys=ask_keys(drop=("kind",))),
     "define.decision-ask", "No kind: the missing kind is the fault; the options are not judged.", verdict="refuse", faults=[(KM, at("kind"))])
refuse("clarify-gate-first", owner_ask(clarify="org.coordinator, rust.planner"), "define.clarify-order",
       "The bot that raised the need stands first in clarify.", ("h-clarify-order", at("clarify")), carries=["clarify-gate-first"])
refuse("urgent-on-a-plain-question", hail("QUESTION", ask="Is the lane open?", keys=[("urgent", "Today.")]), "define.gate",
       "A question to a bot is not urgent by a key.", (NA, at("urgent")))
refuse("harm-by-without-urgent", hail("WARNING", keys=RECEIPT + [("harm-by", "2026-12-09T12:00:00Z")]), "define.gate",
       "The time of harm stands beside urgent alone.", (NA, at("harm-by")), carries=["harm-by-without-urgent"])
refuse("verdict-ready-without-tier", hail("VERDICT", keys=[("verdict", "ready")], **VER), "define.verdict-tier", "Ready names its tier.",
       (KM, at("tier")))
refuse("tier-beside-blocked", hail("VERDICT", keys=[("verdict", "blocked"), ("tier", "standard")], **VER), "define.verdict-tier",
       "A tier stands beside ready alone.", (NA, at("tier")))
refuse("redaction-of-a-hail-without-original-after", hail("REDACTION", re=(REF_P,), keys=[("reason", "secret-leak")], **RED),
       "define.redaction-target", "A redaction of a hail says what its after lines held.", (KM, at("original-after")))
refuse("redaction-of-a-hail-with-an-asset", hail("REDACTION", re=(REF_P,), keys=[("reason", "secret-leak"), ("original-after", "none"),
                                                                                 ("redacted-asset", ASSET)], **RED),
       "define.redaction-target", "A redaction names one thing.", (NA, at("redacted-asset")))
refuse("redaction-of-nothing", hail("REDACTION", keys=[("reason", "secret-leak")], **RED), "define.redaction-target",
       "No reference and no asset.", (KM, at("redacted-asset")))
refuse("redaction-of-two-hails", hail("REDACTION", re=(REF_P, REF_Q), keys=[("reason", "secret-leak"), ("original-after", "none")], **RED),
       "define.redaction-target", "A redaction names one hail.", ("h-receipt-re", at("re")))
refuse("disclosure-without-until", hail(keys=[("disclosure-to", "The auditor.")]), "define.disclosure", "A disclosure says until when.",
       (KM, at("disclosure-until")))
refuse("take-up-and-hand-back", hail(keys=[("take-up", REF_P), ("hand-back", REF_P)]), "define.take-up", "Not both on one hail.",
       (NA, at("hand-back")))
refuse("stop-two-subjects", hail("STOP", keys=SUBJECT + [("subject", REF_Q)]), "define.stop-subject", "A stop names one subject.",
       ("h-stop-subject", at("subject")), carries=["stop-two-subjects"],
       changed="hail/1 wrote two items on one line; hail/2 writes one a line, and a STOP takes one line.")
SD = ("h-session-distinct", at("session"))
refuse("start-own-session", hail("START", keys=[START[0], ("session", "sess-alpha-01"), START[2]], matter=REF_M), "define.session-distinct",
       "The session named is the sender's own.", SD, carries=["start-own-session"])
refuse("forced-end-own-session", hail("FORCED END", keys=[START[0], ("session", "sess-alpha-01")]), "define.session-distinct",
       "A session does not end itself by force.", SD, carries=["forced-end-own-session"])
RR = ("h-reason-required", at("answer"))
refuse("decision-no-without-reason", hail("DECISION", keys=[("answer", "no")], body=(), **DEC), "define.decision-reason",
       "A no gives its reason in the body.", RR, carries=["decision-no-without-reason"])
refuse("decision-words-without-reason", hail("DECISION", keys=[("answer", "words")], body=(), **DEC), "define.decision-reason",
       "Words are in the body.", RR, carries=["decision-words-without-reason"])

# ---------------------------------------------------------------------------------------------
# After the first review of this half
# ---------------------------------------------------------------------------------------------
MUST = [("h-must-unknown", at("must-x"))]
case("must-key-on-information", hail(keys=[("must-x", "a")]), "define.unknown-key",
     "A key that begins with must-: the envelope does not judge the hail, and the vocabulary is still checked.", verdict="not-judged", unjudged=MUST)
refuse("decision-with-a-must-key", hail("DECISION", keys=[("answer", "yes"), ("must-x", "a")], body=(), **DEC), "define.unknown-key-refused",
       "On a decision a key no file names is refused whatever its first letters: the cause stands beside the fault.", (NA, at("must-x")), unjudged=MUST)
refuse("governance-with-a-must-key", hail("GOVERNANCE", keys=[("must-x", "a")], **GOV), "define.unknown-key-refused",
       "The same on a governing hail.", (NA, at("must-x")), unjudged=MUST)
refuse("must-key-beside-a-barred-key", hail(keys=[("bot", "rust.builder"), ("must-x", "a")]), "define.allowed",
       "A hail that is not judged still shows its faults.", (NA, at("bot")), unjudged=MUST)
PLAIN = dict(ask="Is the lane open?")
refuse("kind-retired-on-a-question-to-a-bot", hail("QUESTION", keys=[("kind", "grant-change")], **PLAIN), "define.decision-ask",
       "A barred key gives one fault: its retired word is not looked at.", (NA, at("kind")))
refuse("decide-by-barred-and-malformed", hail("QUESTION", keys=[("decide-by", "tomorrow")], **PLAIN), "define.decision-ask",
       "A barred key is not checked for its form.", (NA, at("decide-by")))
refuse("decide-by-barred-and-twice", hail("QUESTION", keys=[("decide-by", "tomorrow"), ("decide-by", "tomorrow")], **PLAIN), "define.decision-ask",
       "A barred key is not checked for repetition.", (NA, at("decide-by")))
refuse("clarify-barred-with-a-scope", hail("QUESTION", keys=[("clarify", "acme~rust.planner")], **PLAIN), "define.decision-ask",
       "A barred key gives no cause either.", (NA, at("clarify")))
refuse("tier-barred-and-of-no-set", hail("VERDICT", keys=[("verdict", "blocked"), ("tier", "high")], **VER), "define.verdict-tier",
       "A tier beside blocked: one fault.", (NA, at("tier")))
refuse("harm-by-barred-and-malformed", hail("WARNING", keys=RECEIPT + [("harm-by", "noon")]), "define.gate", "No urgent: one fault.",
       (NA, at("harm-by")))
refuse("redacted-asset-barred-and-malformed", hail("REDACTION", re=(REF_P,), keys=[("reason", "secret-leak"), ("original-after", "none"),
                                                                                   ("redacted-asset", "bad.gif")], **RED),
       "define.redaction-target", "The key of the other target: one fault.", (NA, at("redacted-asset")))
refuse("hand-back-barred-and-malformed", hail(keys=[("take-up", REF_P), ("hand-back", "bad")]), "define.take-up", "One fault.", (NA, at("hand-back")))
refuse("session-too-long", hail("START", keys=[START[0], ("session", "s" * 65), START[2]], matter=REF_M), "define.value",
       "A session of sixty-five bytes.", ("h-limit-exceeded", at("session")))
NR = "h-name-reserved"
refuse("profile-for-a-reserved-person", hail("PROFILE", keys=[("profile-for", "person.con")], **GOV), "define.value",
       "A person named as a device of Windows.", (NR, at("profile-for")))
refuse("profile-for-a-reserved-team", hail("PROFILE", keys=[("profile-for", "con")], **GOV), "define.value", "A team of that name.",
       (NR, at("profile-for")))
refuse("matter-team-reserved", hail(keys=[("matter-team", "con")]), "define.value", "The team of a matter.", (NR, at("matter-team")))
refuse("for-team-reserved", hail("QUESTION", frm=PERSON, to="owner", ask="May the team take lane 5?",
                                 keys=ask_keys(drop=OPTIONS + ("raised-by",), kind="owner-act", clarify="person.morgan", for_team="con")),
       "define.value", "The team of an ask.", (NR, at("for-team")))
case("matter-name-of-a-device", hail(keys=[("matter-name", "con"), ("matter-title", "The console")]), "key.matter-name",
     "A matter is no person and no team: its name is held to the limit alone.")
OA = ("h-id", at("original-after"))
REDH = dict(re=(REF_P,), **RED)
refuse("original-after-none-beside-a-reference", hail("REDACTION", keys=[("reason", "secret-leak"), ("original-after", "none"),
                                                                         ("original-after", REF_Q)], **REDH),
       "define.original-after", "The word none stands alone.", OA)
refuse("original-after-twice-the-same", hail("REDACTION", keys=[("reason", "secret-leak"), ("original-after", REF_Q), ("original-after", REF_Q)],
                                             **REDH), "define.original-after", "No reference twice.", OA)
KEYS32 = "0123456789abcdefghjkmnpqrstvwxyz"
MANY = ["20261209T1010Z-person.bob-p5q6%s%s %s" % (KEYS32[i // 32], KEYS32[i % 32], "5" * 64) for i in range(65)]
refuse("original-after-sixty-five", hail("REDACTION", keys=[("reason", "secret-leak")] + [("original-after", x) for x in MANY], **REDH),
       "define.original-after", "More lines than a hail may have of after.", ("h-limit-exceeded", at("original-after")))
refuse("redaction-of-two-hails-with-both-keys", hail("REDACTION", re=(REF_P, REF_Q), keys=[("reason", "secret-leak"), ("original-after", "none"),
                                                                                          ("redacted-asset", ASSET)], **RED),
       "define.redaction-target", "Two references: that is the fault, and the two keys are not judged.", ("h-receipt-re", at("re")))
refuse("tier-without-verdict", hail("VERDICT", keys=[("tier", "standard")], **VER), "define.needed",
       "No verdict: that is the fault, and the tier is not judged.", (KM, at("verdict")))
refuse("tier-beside-an-unknown-verdict", hail("VERDICT", keys=[("verdict", "maybe"), ("tier", "standard")], **VER), "use.verdict",
       "A verdict of no set: that is the fault, and the tier is not judged.", ("h-keyword-form", at("verdict")))
refuse("clarify-order-not-judged-on-a-bad-raised-by", owner_ask(raised_by="person.morgan"), "use.raised-by",
       "raised-by does not fit its form: the order of clarify is not judged.", ("h-address-form", at("raised-by")))
refuse("clarify-order-not-judged-on-a-bad-clarify", owner_ask(clarify="Org.coordinator, rust.planner"), "key.clarify",
       "clarify does not fit its form: its order is not judged.", ("h-address-form", at("clarify")))
TW = "h-key-twice"
refuse("answer-twice-yes-then-no", hail("DECISION", keys=[("answer", "yes"), ("answer", "no")], body=(), **DEC), "define.once",
       "The answer twice: no rule reads its value, whichever line comes first.", (TW, at("answer")))
refuse("answer-twice-no-then-yes", hail("DECISION", keys=[("answer", "no"), ("answer", "yes")], body=(), **DEC), "define.once",
       "The same two lines the other way round.", (TW, at("answer")))
refuse("verdict-twice", hail("VERDICT", keys=[("verdict", "blocked"), ("verdict", "ready")], **VER), "define.once",
       "The verdict twice: the tier is not judged.", (TW, at("verdict")))
refuse("session-twice", hail("START", keys=[START[0], ("session", "sess-beta-02"), ("session", "sess-alpha-01"), START[2]], matter=REF_M),
       "define.once", "The session twice: it is not compared with the sender's.", (TW, at("session")))
refuse("kind-twice-with-options", swap(owner_ask(), "kind: decide\n", "kind: allow-once\nkind: decide\n"), "define.once",
       "The kind twice: the options are not judged.", (TW, at("kind")))
refuse("for-from-a-person", hail("QUESTION", frm=PERSON, to="org.coordinator", keys=[("for", "owner")], **PLAIN), "define.gate",
       "A person asks the owner directly.", (NA, at("for")))
refuse("for-on-an-ask-to-the-owner", owner_ask(**{"for": "owner"}), "define.gate", "Who writes to the owner needs no gate.", (NA, at("for")))
refuse("urgent-beside-a-barred-for", hail("QUESTION", frm=PERSON, to="org.coordinator", keys=[("for", "owner"), ("urgent", "Today.")], **PLAIN),
       "define.gate", "A barred key does not count as standing: urgent has nothing to stand beside.", (NA, at("for")), (NA, at("urgent")))
refuse("outcome-without-a-reference", hail("WARNING", keys=RECEIPT + [("outcome", "unknown")]), "define.outcome",
       "An outcome speaks of a decision the warning names.", (NA, at("outcome")))
refuse("answer-names-nothing", hail("ANSWER"), "define.answers", "An answer names the question it answers.", ("h-receipt-re", at("re")))
case("brief-id-of-any-form", hail("REQUEST", ask="Build lane 4.", keys=[("brief", "Lane-4 " + SHA)]), "key.brief",
     "The form of a brief's id is not fixed here; the rules of briefs fix it.")
case("redacted-asset-of-any-kind", hail("REDACTION", keys=[("reason", "secret-leak"), ("redacted-asset", ASSET.replace(".png", ".gif"))], **RED),
     "key.redacted-asset", "A path and a hash: where assets lie and of which kinds they are is a rule of the record's layout.")

# ---------------------------------------------------------------------------------------------
# After the second review of this half
# ---------------------------------------------------------------------------------------------
refuse("clarify-order-beside-a-scope", owner_ask(clarify="org.coordinator, acme~rust.planner"), "define.clarify-order",
       "A scope in clarify gives its cause and no fault: both values fit their form, so the order is judged.",
       ("h-clarify-order", at("clarify")), unjudged=[("h-scope-unassigned", at("clarify"))])
KF = "h-keyword-form"
refuse("verdict-and-tier-of-no-set", hail("VERDICT", keys=[("verdict", "maybe"), ("tier", "high")], **VER), "use.tier",
       "The rule of the tier says nothing where the verdict is unknown; the tier is still held to its own set.", (KF, at("verdict")), (KF, at("tier")))
refuse("redaction-of-two-hails-with-malformed-keys",
       hail("REDACTION", re=(REF_P, REF_Q), keys=[("reason", "secret-leak"), ("original-after", "none"), ("original-after", REF_P),
                                                  ("redacted-asset", "bad")], **RED), "define.original-after",
       "Two references are one fault; the two keys are still held to their own rules.",
       ("h-receipt-re", at("re")), ("h-id", at("original-after")), ("h-value-form", at("redacted-asset")))
refuse("kind-of-no-set-and-an-option-twice", swap(owner_ask(kind="bogus"), "option-a: Do the small check now.\n",
                                                 "option-a: Do the small check now.\noption-a: Do it later.\n"), "define.once",
       "The rule of options says nothing where the kind is unknown; an option twice is still a key twice.",
       (KF, at("kind")), ("h-key-twice", at("option-a")))
refuse("kind-retired-twice", swap(owner_ask(drop=OPTIONS, kind="grant-change"), "kind: grant-change\n", "kind: grant-change\nkind: grant-change\n"),
       "define.retired-kind", "A retired word takes the place of the fault of a word of no set; a key twice is still a key twice.",
       ("h-key-twice", at("kind")), (RT, at("kind")))
refuse("governance-with-a-source", hail("GOVERNANCE", frm=PERSON, to="record", body=START3 + ("See [src#1].",), sources=("workbook@" + COMMIT,)),
       "define.governance-frame", "A governing hail holds no source.", (RC, at("sources")))
LATER = ("[record]", 'spec = "hail/2-draft"', "rules-version = 2")
case("governance-of-a-later-version", hail("GOVERNANCE", frm=PERSON, to="record", body=LATER), "define.rules-version",
     "A rules-version this reader holds no file for: the hail is not judged.", verdict="not-judged",
     unjudged=[("h-rules-version-unknown", at("marker"))])
case("governance-of-a-later-version-with-a-new-key", hail("GOVERNANCE", frm=PERSON, to="record", body=LATER, keys=[("sample", "one")]),
     "define.rules-version", "No rule of this version is applied to it: a header key that a later version may know is not refused.",
     verdict="not-judged", unjudged=[("h-rules-version-unknown", at("marker"))])
case("governance-of-a-later-version-in-another-armor", signed(hail("GOVERNANCE", frm=PERSON, to="record", body=LATER), "PQ"), "define.rules-version",
     "A governing hail of a later rules-version, signed in another armor: the envelope takes the block, and the hail is not judged, not refused.",
     verdict="not-judged", unjudged=[("h-rules-version-unknown", at("marker"))])
VF = ("h-rules-version-form", at("marker"))
refuse("governance-without-its-first-lines-in-another-armor", signed(hail("GOVERNANCE", frm=PERSON, to="record", body=("[people]",)), "PQ"),
       "define.rules-version", "No rule of a rules file is applied where the three lines do not stand: the block's label gives no fault.", VF)
refuse("governance-without-its-first-lines", hail("GOVERNANCE", frm=PERSON, to="record", body=("[people]",)), "define.rules-version",
       "The body does not begin with the three lines.", VF)
refuse("governance-of-another-spec", hail("GOVERNANCE", frm=PERSON, to="record", body=("[record]", 'spec = "hail/3"', "rules-version = 1")),
       "define.rules-version", "The spec named is not the first line of the file.", VF)
refuse("governance-of-version-zero", hail("GOVERNANCE", frm=PERSON, to="record", body=("[record]", 'spec = "hail/2-draft"', "rules-version = 0")),
       "define.rules-version", "A rules-version is a number from 1.", VF)
refuse("bot-is-a-person", hail("START", keys=[("bot", "person.morgan")] + START[1:], matter=REF_M), "use.bot",
       "The subject of a session control is a bot.", ("h-address-form", at("bot")))
refuse("raised-by-of-no-form", hail("WARNING", keys=RECEIPT + [("raised-by", "Rust.Planner")]), "key.raised-by", "No address at all.",
       ("h-address-form", at("raised-by")))

# ---------------------------------------------------------------------------------------------
# hail/1 cases on keys and markers that this file does not carry
# ---------------------------------------------------------------------------------------------
def other(status, why, *names, stage=None):
    for n in names:
        assert n not in LEDGER, n
        LEDGER[n] = {"status": status, "why": why}
        if stage:
            LEDGER[n]["stage"] = stage


other("later", "That an owner names the team of a matter is a rule of matters.", "edition-3/plan-team-required", stage=3)
other("later", "Whether a person's ask must name a team depends on the person's role in the record.", "decider-owner-ask-without-for-team", stage=3)
other("later", "Whose decision a use names is read from the record.", "decision-key-not-owner", stage=3)
other("retired", "hail/2 writes the options as keys; the body of an ask is free text.", "options-with-prose")


def q(s):
    return json.dumps(s)


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    for c in CASES:
        d = OUT / c["name"]
        d.mkdir(parents=True)
        (d / "input.hail").write_bytes(c["data"])
        lines = ["rule = %s" % q(c["rule"]), 'checks = ["envelope", "vocabulary"]', "about = %s" % q(c["about"])]
        if c["carries"]:
            lines.append("carries = [%s]" % ", ".join(q(x) for x in c["carries"]))
        if c["changed"]:
            lines.append("changed = %s" % q(c["changed"]))
        (d / "case.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        e = ["format = 3", "verdict = %s" % q(c["verdict"]), "fault-count = %d" % len(c["faults"]),
             "file-sha256 = %s" % q(hashlib.sha256(c["data"]).hexdigest()), "reports = [%s]" % ", ".join(q(x) for x in c["reports"])]
        for code, loc in c["faults"]:
            e += ["", "[[faults]]", "code = %s" % q(code), "location = %s" % q(loc)]
        for code, loc in c["unjudged"]:
            e += ["", "[[not-judged]]", "code = %s" % q(code), "location = %s" % q(loc)]
        (d / "expect.toml").write_text("\n".join(e) + "\n", encoding="utf-8")
    led = ["# The cases of hail/1 on keys and markers, and where each went. Written by tools/make_vocabulary_cases.py.",
           "# status: carried (to the cases named), later (the stage that takes it), retired (with the reason).",
           'source = "shoalmark/hail-tests at 1c259be: the compatibility corpus and edition-3"', ""]
    for old in sorted(LEDGER):
        row = LEDGER[old]
        led += ["[case.%s]" % q(old), "status = %s" % q(row["status"])]
        if "to" in row:
            led.append("to = [%s]" % ", ".join(q(x) for x in sorted(set(row["to"]))))
        if "stage" in row:
            led.append("stage = %d" % row["stage"])
        led += ["%s = %s" % (k, q(row[k])) for k in ("why", "changed") if row.get(k)] + [""]
    (SUITE / "ledger" / "hail-1-vocabulary-cases.toml").write_text("\n".join(led), encoding="utf-8")
    counts = {}
    for row in LEDGER.values():
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print("cases written: %d (pass %d, refuse %d, not judged %d)" % (
        len(CASES), sum(c["verdict"] == "pass" for c in CASES), sum(c["verdict"] == "refuse" for c in CASES),
        sum(c["verdict"] == "not-judged" for c in CASES)))
    print("ledger rows: %d %s" % (len(LEDGER), counts))


if __name__ == "__main__":
    write()
