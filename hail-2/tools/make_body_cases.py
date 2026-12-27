"""Write the cases of the body of a governing hail, and the ledger of the roster cases they carry.

    python3 -I tools/make_body_cases.py        writes governance/ and ledger/sealanes-1-stage-2-cases.toml of this suite

Every expected result is written by hand from the data file. No reader is asked. A case of this folder expects
the reading of the envelope, of the vocabulary and the rules of one hail, and then of the body.
"""
import base64
import copy
import hashlib
import json
import pathlib
import re
import shutil
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
SUITE = HERE.parent
OUT = SUITE / "governance"
H = "hail/2-draft"
REF_P = "20261209T1010Z-person.bob-p5q6r7 " + "5" * 64
CASES, LEDGER = [], {}


def blob(*parts):
    return b"".join(len(p).to_bytes(4, "big") + p for p in parts)


def K(n, typ="ssh-ed25519"):
    raw = blob(typ.encode(), bytes([n]) * 32) + (blob(b"ssh:") if typ.startswith("sk-") else b"")
    return typ + " " + base64.b64encode(raw).decode()


def SK(n, app=b"ssh:"):
    typ = "sk-ssh-ed25519@openssh.com"
    return typ + " " + base64.b64encode(blob(typ.encode(), bytes([n]) * 32, app)).decode()


def loose(key):
    """The same key in a base64 text that is not the one form base64 gives: other bits where no byte reads them."""
    body = key.rstrip("=")
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    for step in (1, 2, 3):
        other = body[:-1] + letters[(letters.index(body[-1]) + step) % 64] + key[len(body):]
        if base64.b64decode(other.split(" ")[1]) == base64.b64decode(key.split(" ")[1]):
            return other
    raise AssertionError(key)


RSA = "ssh-rsa " + base64.b64encode(blob(b"ssh-rsa", b"\x01\x00\x01", b"\x00" + bytes([7]) * 64)).decode()
ECDSA = "ecdsa-sha2-nistp256 " + base64.b64encode(blob(b"ecdsa-sha2-nistp256", b"nistp256", b"\x04" + bytes([7]) * 64)).decode()
SHORT = "ssh-ed25519 " + base64.b64encode(blob(b"ssh-ed25519", bytes([9]) * 31)).decode()
LONG = "ssh-ed25519 " + base64.b64encode(blob(b"ssh-ed25519") + (33).to_bytes(4, "big") + bytes([9]) * 32).decode()
FIRST = {"id": "alex-1", "public": K(3), "namespaces": ["hail", "hail-decision", "hail-governance"], "label": "laptop", "added": "2026-12-01"}
ORG = {
    "record": {"spec": "hail/2-draft", "rules-version": 1, "kind": "org", "name": "Example org", "signing": "enforced", "date-depth": "day",
               "root-keys": [K(1), SK(2)], "root-holder": "person.morgan"},
    "repositories": {"org": "https://forge.example.org/example/org", "rust": "https://forge.example.org/example/rust"},
    "people": {"morgan": {"role": "owner", "identities": ["morgan@forge.example.org"]},
               "alex": {"role": "member", "first-key": FIRST, "identities": ["alex@forge.example.org"], "teams": ["rust"],
                        "grants": [{"act": "forge.merge", "in": ["rust"], "after": "ready"}]}},
    "teams": {"org": {"org": True, "places": ["org"], "principal": "org.coordinator", "filers": ["org.coordinator"]},
              "rust": {"places": ["rust"], "lead": "rust.planner", "filers": ["rust.planner"]}},
    "kinds": {"planner": {"name": "Planner", "model": "standard", "effort": "high"}, "builder": {"name": "Builder"}},
    "bots": {"org.coordinator": {"answered-by": "org", "role": "principal", "kind": "planner", "signing-required": True,
                                 "keys": {"signing": K(4)}, "identities": ["coordinator@bots.example.org"],
                                 "grants": [{"act": "hail.file", "teams": ["org"]}]},
             "rust.planner": {"answered-by": "rust", "role": "lead", "kind": "planner", "signing-required": True, "keys": {"signing": K(5)},
                              "grants": [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": ["rust.*"]}]},
             "rust.builder": {"answered-by": "rust", "kind": "builder", "keys": {"signing": K(13)},
                              "grants": [{"act": "forge.push", "in": ["rust"], "branches": ["lane/*"]}]},
             "rust.helper": {"answered-by": "rust", "kind": "builder", "grants": [{"act": "hail.message", "to": ["rust.planner"]}]}},
    "owner-acts": {"acts": ["release"]},
}
PERSONAL = {"record": {"spec": "hail/2-draft", "rules-version": 1, "kind": "personal", "name": "Morgan", "signing": "optional", "date-depth": "month"},
            "people": {"morgan": {"role": "owner"}}, "bots": {"morgan.helper": {"answered-by": "person.morgan"}}}
CHANNEL = {"record": {"spec": "hail/2-draft", "rules-version": 1, "kind": "channel", "name": "Workbook", "signing": "optional", "date-depth": "day"},
           "people": {"ana": {"standing": "host"}, "bob": {"standing": "member", "origin": "Example org"},
                      "carol": {"standing": "collaborator", "matters": [REF_P], "ends": "2026-12-31T00:00:00Z"}},
           "bots": {"rust.planner": {"answered-by": "person.bob"}}}
INLINE = ("first-key", "definition", "keys", "intervals", "picture", "profile")


def emit(doc):
    """A body as TOML: one table after another, no blank line, inline tables where the schema speaks of one value."""
    out = []

    def key(k):
        return k if re.fullmatch("[A-Za-z0-9_-]+", k) else json.dumps(k, ensure_ascii=False)

    def val(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, dict):
            return "{ " + ", ".join("%s = %s" % (key(k), val(x)) for k, x in v.items()) + " }"
        if isinstance(v, list):
            return "[" + ", ".join(val(x) for x in v) + "]"
        return json.dumps(v, ensure_ascii=False) if isinstance(v, str) else str(v)

    def table(path, t):
        flat = path and path[0] in ("retired-people", "retired-identities")
        if path:
            out.append("[%s]" % ".".join(key(p) for p in path))
        for k, v in t.items():
            if not isinstance(v, dict) or k in INLINE or flat:
                out.append("%s = %s" % (key(k), val(v)))
        for k, v in t.items():
            if isinstance(v, dict) and k not in INLINE and not flat:
                table(path + [k], v)
    table([], doc)
    return out


def hail(marker, body, frm="person.morgan", keys=()):
    """A governing hail as text: nine header lines, the body, the closing line."""
    lines = [H, "id: 20261209T1100Z-%s-s8t9v2" % frm.split(" ")[0], "from: " + frm, "to: record", "re: none", "marker: " + marker,
             "written-at: 2026-12-09T11:00:00Z", "after: " + REF_P] + ["%s: %s" % kv for kv in keys] + ["sources: 0"]
    return "\n".join(lines + list(body) + ["end " + H]) + "\n"


def case(name, data, rule, about, faults=(), unjudged=(), carries=(), changed=None, reports=(), held=None):
    assert name not in [c["name"] for c in CASES], name
    loc = [(c, p if p.startswith("header ") else ("body " + p if p else "body")) for c, p in faults]
    assert loc == sorted(loc, key=lambda x: x[1].encode()) or len({x[1] for x in loc}) < len(loc), (name, "faults are not in the order of their locations")
    CASES.append(dict(name=name, data=data.encode("utf-8"), rule=rule, about=about, faults=loc,
                      unjudged=[(c, p if p.startswith("header ") else "body " + p) for c, p in unjudged], carries=list(carries), changed=changed, reports=list(reports), held=held,
                      verdict="refuse" if faults else ("not-judged" if unjudged else "pass")))
    for old in carries:
        LEDGER.setdefault(old, {"to": [], "changed": None})
        LEDGER[old]["to"].append("governance/" + name)
        LEDGER[old]["changed"] = (changed.get(old) if isinstance(changed, dict) else changed) or LEDGER[old]["changed"]


def S(path, value):
    def f(d):
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = copy.deepcopy(value)
    return f


def D(path):
    def f(d):
        for k in path[:-1]:
            d = d[k]
        del d[path[-1]]
    return f


def A(path, value):
    def f(d):
        for k in path:
            d = d[k]
        d.append(copy.deepcopy(value))
    return f


def gov(name, muts, rule, about, *faults, base=ORG, **kw):
    d = copy.deepcopy(base)
    for m in muts:
        m(d)
    case(name, hail("GOVERNANCE", emit(d)), rule, about, faults, **kw)


def text(name, change, rule, about, *faults, **kw):
    case(name, hail("GOVERNANCE", change(emit(ORG))), rule, about, faults, **kw)


NOTE = "The roster passed this with a remark; a reader of hail/2 gives no remark, a writing tool may."
ONE = "The roster let a bot read on where its check refused; hail/2 gives one result for every reader."
AUDIT = [S(("teams", "audit"), {"audit": True, "principal": "audit.auditor"}),
         S(("bots", "audit.auditor"), {"answered-by": "audit", "role": "principal", "kind": "planner", "signing-required": True, "keys": {"signing": K(6)}})]
BO = S(("people", "bo"), {"role": "member", "first-key": dict(FIRST, id="bo-1", public=K(7)), "teams": ["rust"]})
CY = S(("people", "cy"), {"role": "member", "first-key": dict(FIRST, id="cy-1", public=K(8)), "teams": ["rust"]})
NOGRANT = S(("people", "alex", "grants"), [])
AG, BG, PG, CG = ("people", "alex", "grants"), ("bots", "rust.builder", "grants"), ("bots", "rust.planner", "grants"), ("bots", "org.coordinator", "grants")
MERGE, PUSH = {"act": "forge.merge", "in": ["rust"], "after": "ready"}, {"act": "forge.push", "in": ["rust"], "branches": ["lane/*"]}

# ---------------------------------------------------------------------------------------------
# What passes
# ---------------------------------------------------------------------------------------------
gov("org-governance", [], "define.schema",
    "The governance of an organisation: two root keys of the two key types, a member who may merge, two teams, and four bots, one of them without a key.",
    carries=["deciders/001", "teams/001", "teams/004", "teams/016", "teams/018", "unknowns/020", "owner-keys/014", "discovery/027"],
    changed={"discovery/027": "The roster took the URLs of one origin alone; a record of hail/2 lists repositories of any origin.", "teams/004": NOTE})
FULL = AUDIT + [
    S(("record", "critical-paths"), ["infra/**"]),
    S(("people", "bo"), {"role": "member", "first-key": dict(FIRST, id="bo-1", public=K(7)), "teams": ["rust"], "seen-by": ["alex"]}),
    S(("people", "alex", "grants"), [MERGE, {"act": "hail.stop", "to": ["rust.*"]}, {"act": "hail.warn"}, {"act": "matter.open", "in": ["rust"]},
                                     {"act": "matter.close", "in": ["rust"]}, {"act": "matter.triage", "in": ["rust"]},
                                     {"act": "bot.wake", "in": ["rust"], "kinds": ["builder"]}]),
    S(("teams", "rust", "critical-paths"), ["src/**", {"repo": "rust", "path": "ci/**"}]), S(("teams", "rust", "mode"), "shadow"),
    S(("teams", "rust", "private-id-prefixes"), ["RV-"]),
    S(("teams", "rust", "public-destinations"), ["org", "https://forge.example.org/example/site"]),
    S(("bots", "rust.planner", "intervals"), {"watcher": 900, "wake": 0, "notice": 3600}),
    S(("bots", "rust.planner", "keys"), {"signing": K(5), "namespaces": ["hail"]}), S(("bots", "rust.planner", "model"), "strongest"),
    S(("bots", "rust.planner", "sessions"), 2),
    S(("bots", "rust.planner", "grants"), [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": ["rust.*"], "only": ["ADVICE"]},
                                           {"act": "hail.brief", "to": ["rust.builder-*", "rust.helper"]},
                                           {"act": "hail.answer", "to": ["rust.*", "*.coordinator"]}, {"act": "bot.wake", "kinds": ["builder"]},
                                           {"act": "forge.open-pr", "in": ["rust"]}, {"act": "forge.ready-pr", "in": ["rust"], "after": "ready"}]),
    S(("bots", "rust.reviewer"), {"answered-by": "rust", "kind": "builder", "signing-required": True, "keys": {"signing": K(12)},
                                  "links-from": "org.reviewer", "grants": [{"act": "forge.review", "in": ["rust"], "until": REF_P}]}),
    S(("retired-identities",), {"old-bot@bots.example.org": {"bot": "rust.old"}}),
]
gov("org-governance-in-full", FULL, "define.grants",
    "Every field of an organisation's record that the plain case leaves out, an audit team, and a grant of every act a grant may name.")
gov("personal-governance", [], "define.roles", "A personal record that names no root keys: one owner and a bot, and no key.", base=PERSONAL)
gov("personal-governance-signed", [S(("record", "signing"), "enforced"), S(("record", "root-keys"), [K(1)]), S(("record", "root-holder"), "person.morgan"),
                                   S(("bots", "morgan.helper", "keys"), {"signing": K(4)})], "define.keys",
    "A personal record with enforced signing: one root key, and the bot has its key.", base=PERSONAL)
gov("channel-governance", [], "define.roles", "A channel that names no root keys: a host, a member, a collaborator with a matter, and a bot one of them brought.",
    base=CHANNEL)
gov("org-without-an-organisation-team", [D(("teams", "org")), D(("bots", "org.coordinator"))], "define.teams",
    "No team is the organisation's team or the audit team.", carries=["teams/008"])
gov("team-org-false", [S(("teams", "rust", "org"), False)], "define.teams", "A team that says it is not the organisation's team.", carries=["syntax/027"])
gov("identity-differs-in-case", [S(("bots", "rust.builder", "identities"), ["Coordinator@bots.example.org"])], "define.identities",
    "Two identities that differ in the case of a letter are two identities.", carries=["syntax/010"])
gov("second-owner", [S(("people", "alex", "role"), "owner")], "define.roles", "An organisation's record may have more than one owner.",
    carries=["reading-chain/011"], changed="The roster knew one Owner; hail/2 says one owner at least.")
gov("grant-with-earned", [S(AG, [dict(MERGE, earned="After ten clean merges.")])], "define.grants", "A grant says how it was earned.",
    carries=["merges/022"])
gov("member-holds-hail-brief", [A(AG, {"act": "hail.brief", "to": ["rust.*"]})], "define.holders", "A person may issue briefs.",
    carries=["grants/050"], changed="hail.brief was no act of the roster's edition; it is one of hail/2, and a person may hold it.")
gov("kind-name-of-two-words", [S(("kinds", "planner", "name"), "Code Reviewer")], "define.role-name", "A name of two words.", carries=["names/008"])
gov("kind-no-bot-uses", [S(("kinds", "spare"), {"name": "Spare"})], "define.kinds", "A kind no bot uses.", carries=["syntax/023"], changed=NOTE)
gov("kind-required-and-present", [S(("kinds", "builder", "required"), True)], "define.kinds", "A required kind, and the team has a bot of it.")
gov("kind-required-single-bot-team", [S(("kinds", "reviewer"), {"required": True}), D(("bots", "rust.builder")), D(("bots", "rust.helper"))], "define.kinds",
    "A team of one bot owes no bot of a required kind.", carries=["teams/003"])
gov("effort-of-each-class", [S(("kinds", "planner", "effort"), "highest"), S(("kinds", "builder", "effort"), "standard"),
                             S(("bots", "rust.builder", "effort"), "high")], "define.schema", "Each class of effort.", carries=["unknowns/019"])
SAND = {"isolation": "container", "writes": "worktree", "network": "restricted", "hosts": ["9.forge.example.org:443"], "escape": "never",
        "held-by": "admin", "secrets": "kept-out"}
gov("profile-with-hosts", [S(("kinds", "planner", "profile"), SAND)], "define.sandbox", "A declared sandbox with one host whose first label is a digit.",
    carries=["syntax/022"])
gov("bot-profile-beside-its-kind", [S(("kinds", "builder", "profile"), SAND), S(("bots", "rust.builder", "profile"), {"isolation": "vm"})],
    "define.sandbox", "A bot's own profile stands in place of its kind's.", carries=["profile/004"], changed=NOTE)
gov("kind-with-definition-and-skills", [S(("kinds", "planner", "definition"), {"repo": "org", "path": "org/kinds/planner.md", "sha256": "b" * 64}),
                                        S(("kinds", "planner", "skills"), [{"repo": "org", "path": "skills/code-review"}])], "define.kinds",
    "A kind with its pinned definition and a skill.")
gov("retired-tables", [S(("retired-people",), {"zoe": {"since": "2026-11-01"}}), S(("retired-identities",), {"zoe@forge.example.org": {"person": "person.zoe"}}),
                       S(("retired-keys",), {"zoe-1": {"public": K(20), "holder": "person.zoe", "since": "2026-11-01"}}),
                       S(("revoked-keys",), {"old-bot": {"public": K(21), "holder": "rust.builder", "cut": [REF_P]}})], "define.key-unique",
    "The four tables of the retired, none of them in use.")

# ---------------------------------------------------------------------------------------------
# The body as TOML, its version, its boundary
# ---------------------------------------------------------------------------------------------
SY = ("h-gov-syntax", "")
text("toml-key-twice", lambda b: b[:4] + [b[3]] + b[4:], "define.body-toml", "A key stands twice.", SY, carries=["syntax/001"])
text("toml-array-of-tables", lambda b: b + ["[[extra]]", "a = 1"], "define.body-toml", "An array of tables.", SY, carries=["syntax/002"])
text("toml-date-value", lambda b: b + ["[retired-people]", "zoe = { since = 2026-11-01 }"], "define.body-toml", "A date that is no string.", SY,
     carries=["syntax/003"])
text("toml-later-escape", lambda b: [l.replace('"Example org"', '"Example\\eorg"') for l in b], "define.body-toml", "An escape of a later TOML.", SY,
     carries=["syntax/029"])
text("toml-later-escape-of-a-byte", lambda b: [l.replace('"Example org"', '"Example\\x20org"') for l in b], "define.body-toml",
     "An escape of one byte, which a later TOML added.", SY)
text("toml-comma-before-the-closing-brace", lambda b: [l.replace('label = "laptop", added = "2026-12-01" }', 'label = "laptop", added = "2026-12-01", }')
                                                      for l in b], "define.body-toml", "A comma before the brace that closes an inline table.", SY)
CUT = ' label = "laptop"'
text("toml-inline-table-over-two-lines", lambda b: [x for l in b for x in ((l.split(CUT)[0], CUT[1:] + l.split(CUT)[1]) if CUT in l else (l,))],
     "define.body-toml", "An inline table that does not close on its line.", SY)
text("toml-table-twice", lambda b: b + ['[bots."rust.builder"]', 'answered-by = "rust"'], "define.body-toml", "The table of one bot twice.", SY,
     carries=["grants/012"])
text("toml-three-quotation-marks", lambda b: [l.replace('"Example org"', '"""Example org"""') for l in b], "define.body-toml",
     "Three quotation marks in a row.", SY)
text("governance-file-too-long", lambda b: b + ["# " + "x" * 4000] * 66, "limit.body-governance", "A governing hail of more than 262,144 bytes.",
     ("h-limit-exceeded", ""))
# limit.body-depth: no table and no array of a body lies deeper than 32, counted on the body as a tree. The table record
# lies at depth 1, so a value under one of its keys begins at depth 2. At the limit the body is TOML of the subset and
# is held to the schema as any body: the key that holds the deep value is one no entry names. One level beyond, the
# body is no TOML of the subset.
DEEP, DKEY, DSY = 32, ("h-gov-key", "record/deep"), ("h-gov-syntax", "")


def in_record(line):
    """The body with one more line in its table record, after the root holder."""
    return lambda b: [x for l in b for x in ((l, line) if l.startswith("root-holder = ") else (l,))]


assert sum(l.startswith("root-holder = ") for l in emit(ORG)) == 1 and emit(ORG)[0] == "[record]"
text("depth-arrays-at-the-limit", in_record("deep = " + "[" * (DEEP - 1) + "]" * (DEEP - 1)), "define.schema",
     "Thirty-one arrays one in another under a key of the table record: the innermost lies at depth 32 and is empty. "
     "The body is read, and the key is one no entry names (limit.body-depth: an empty array counts as any other).", DKEY)
text("depth-arrays-one-beyond", in_record("deep = " + "[" * DEEP + "]" * DEEP), "limit.body-depth",
     "Thirty-two arrays one in another under a key of the table record: the innermost lies at depth 33.", DSY)
text("depth-arrays-far-beyond", in_record("deep = " + "[" * 2000 + "]" * 2000), "limit.body-depth",
     "Two thousand arrays one in another: a reader refuses the body and does not fail on it.", DSY)
text("depth-inline-tables-at-the-limit", in_record("deep = " + "{ a = " * (DEEP - 2) + "{}" + " }" * (DEEP - 2)), "define.schema",
     "Thirty-one inline tables one in another under a key of the table record: the innermost lies at depth 32 and is empty. "
     "The body is read, and the key is one no entry names (limit.body-depth: an empty table counts as any other).", DKEY)
text("depth-inline-tables-one-beyond", in_record("deep = " + "{ a = " * (DEEP - 1) + "{}" + " }" * (DEEP - 1)), "limit.body-depth",
     "Thirty-two inline tables one in another under a key of the table record: the innermost lies at depth 33.", DSY)
text("depth-dotted-key-at-the-limit", in_record(".".join(["deep"] + ["a"] * (DEEP - 1)) + " = 1"), "define.schema",
     "A dotted key of thirty-two parts in the table record: every part but the last makes a table, the deepest at depth 32. "
     "The body is read, and the first part is a key no entry names.", DKEY)
text("depth-dotted-key-one-beyond", in_record(".".join(["deep"] + ["a"] * DEEP) + " = 1"), "limit.body-depth",
     "A dotted key of thirty-three parts in the table record: its tables reach depth 33.", DSY)
text("depth-header-path-at-the-limit", lambda b: b + ["[" + ".".join(["deep"] * DEEP) + "]"], "define.schema",
     "A header whose path has thirty-two parts: every part makes a table, the deepest at depth 32, and it is empty. "
     "The body is read, and the first part is a key no entry names.", ("h-gov-key", "deep"))
text("depth-header-path-one-beyond", lambda b: b + ["[" + ".".join(["deep"] * (DEEP + 1)) + "]"], "limit.body-depth",
     "A header whose path has thirty-three parts: its tables reach depth 33.", DSY)
text("depth-array-in-a-table-of-a-header", lambda b: b + ["[" + ".".join(["deep"] * (DEEP - 1)) + "]", "a = []"], "define.schema",
     "A header of thirty-one parts and in its table one empty array, at depth 32: counted on the tree, however it is written.",
     ("h-gov-key", "deep"))
text("depth-array-in-a-table-of-a-header-one-beyond", lambda b: b + ["[" + ".".join(["deep"] * (DEEP - 1)) + "]", "a = [[]]"], "limit.body-depth",
     "A header of thirty-one parts and in its table an array in an array: the inner one lies at depth 33.", DSY)
MIXED = lambda arrays: (lambda b: b + ["[" + ".".join(["deep"] * 8) + "]", ".".join(["a"] * 7 + ["x"]) + " = " + "{ a = " * 8 + "[" * arrays + "]" * arrays + " }" * 8])
text("depth-mixed-at-the-limit", MIXED(9), "define.schema",
     "A header of eight parts; in its table a dotted key of eight parts; its value eight inline tables one in another; and in the innermost "
     "nine arrays one in another. Counted on the tree the innermost array lies at depth 32, however each level is written. The body is "
     "read, and the first part of the header is a key no entry names.", ("h-gov-key", "deep"))
text("depth-mixed-one-beyond", MIXED(10), "limit.body-depth",
     "The same with ten arrays: the innermost lies at depth 33.", DSY)
text("depth-inline-tables-far-beyond", in_record("deep = " + "{ a = " * 1500 + "{}" + " }" * 1500), "limit.body-depth",
     "Fifteen hundred inline tables one in another under a key of the table record: refused as one beyond the limit is, however deep.", DSY)
case("body-not-checked-where-the-hail-has-a-fault", hail("GOVERNANCE", emit(dict(ORG, record=dict(ORG["record"], color="blue"))),
                                                          keys=[("sample", "one")]), "define.unknown-key-refused",
     "A key in the header that no file names: the hail has its fault, and its body, which has one too, is not checked.",
     faults=[("h-key-not-allowed", "header sample")])
gov("rules-version-unknown", [S(("record", "rules-version"), 2)], "define.rules-version",
    "A rules-version this reader holds no file for: not judged, and nothing of the body is checked.",
    unjudged=[("h-rules-version-unknown", "header marker")], carries=["unknowns/001"],
    changed="The roster refused an edition it did not know; hail/2 does not judge a version it does not know.")
gov("spec-of-another-edition", [S(("record", "spec"), "hail/3"), S(("record", "color"), "blue")], "define.rules-version",
    "The spec named is not the first line of the file: a fault, and nothing of the body is checked.", ("h-rules-version-form", "header marker"))
gov("governance-with-self", [S(("self",), {"morgan": {"keys": {}}})], "define.boundary", "A person's own part inside the record's part.",
    ("h-gov-boundary", "self"))
gov("record-unknown-key", [S(("record", "color"), "blue")], "define.schema", "A key no entry names.", ("h-gov-key", "record/color"), carries=["unknowns/002"])
gov("record-unknown-word", [S(("record", "date-depth"), "week")], "define.schema", "A word of no set.", ("h-gov-value", "record/date-depth"),
    carries=["unknowns/003"])
gov("record-needed-key-missing", [D(("record", "name"))], "define.schema", "A needed key is missing.", ("h-gov-required", "record/name"),
    carries=["unknowns/004"])
gov("teams-in-a-personal-record", [S(("teams",), {})], "define.schema", "A table that is not of this kind of record.", ("h-gov-key", "teams"), base=PERSONAL)
gov("standing-in-an-organisation", [S(("people", "alex", "standing"), "member")], "define.schema", "A key of a channel in an organisation's record.",
    ("h-gov-key", "people/alex/standing"))
gov("hash-in-upper-case", [S(("kinds", "planner", "definition"), {"repo": "org", "path": "org/kinds/planner.md", "sha256": "B" * 64})], "define.hash",
    "A hash in upper case.", ("h-hash-form", "kinds/planner/definition/sha256"), carries=["syntax/004"])
gov("identities-as-tables", [S(("people", "morgan", "identities"), [{"signed": "morgan@forge.example.org"}])], "define.schema",
    "An identity given as a table.", ("h-gov-value", "people/morgan/identities"), carries=["syntax/009", "deciders/002"])

# ---------------------------------------------------------------------------------------------
# Names, roles, keys, identities
# ---------------------------------------------------------------------------------------------
gov("person-named-owner", [S(("people", "owner"), {"role": "member", "first-key": dict(FIRST, id="o-1", public=K(9))})], "define.names",
    "A person named as a word of the protocol.", ("h-name-reserved", "people/owner"), carries=["deciders/006"],
    changed="The roster gave its code for a wrong value; hail/2 names the reserved name.")
gov("bot-named-as-a-pattern", [S(("bots", "rust.builder-*"), {"answered-by": "rust"})], "define.names", "A bot whose name is a pattern.",
    ("h-gov-value", "bots/rust.builder-*"), carries=["grants/013"])
gov("person-name-too-long", [S(("people", "a" * 49), {"role": "member", "first-key": dict(FIRST, id="a-1", public=K(9))})], "define.names",
    "A name of forty-nine bytes.", ("h-limit-exceeded", "people/" + "a" * 49))
gov("person-of-a-retired-name", [S(("retired-people",), {"alex": {"since": "2026-11-01"}})], "define.homes", "A retired name is not given again.",
    ("h-gov-value", "people/alex"))
gov("bot-of-no-home", [S(("bots", "ghost.helper"), {"answered-by": "ghost"})], "define.homes", "A bot whose home is no person and no team.",
    ("h-gov-value", "bots/ghost.helper"))
gov("bot-answered-by-another", [S(("bots", "rust.builder", "answered-by"), "org")], "define.homes", "A bot answers for its home.",
    ("h-gov-value", "bots/rust.builder/answered-by"))
gov("channel-bot-of-nobody", [S(("bots", "rust.planner", "answered-by"), "person.dan")], "define.homes", "In a channel a bot is brought by a person of it.",
    ("h-gov-value", "bots/rust.planner/answered-by"), base=CHANNEL)
gov("channel-bot-under-another-person", [S(("bots", "ana.helper"), {"answered-by": "person.bob"})], "define.homes",
    "In a channel no bot is named under another person of it.", ("h-gov-value", "bots/ana.helper"), base=CHANNEL)
gov("organisation-without-an-owner", [S(("people", "morgan", "role"), "member")], "define.roles", "No owner; and the root holder is then no owner.",
    ("h-gov-value", "people"), ("h-gov-value", "record/root-holder"))
gov("personal-record-of-two", [S(("people", "alex"), {"role": "member"})], "define.roles", "A personal record has one person.", ("h-gov-value", "people"),
    base=PERSONAL)
gov("channel-of-two-hosts", [S(("people", "bob", "standing"), "host")], "define.roles", "A channel has one host.", ("h-gov-value", "people"), base=CHANNEL)
gov("matters-on-a-member-of-a-channel", [S(("people", "bob", "matters"), [REF_P])], "define.collaborator",
    "The matters a person is held to are a collaborator's.", ("h-gov-key", "people/bob/matters"), base=CHANNEL)
gov("member-without-a-key", [D(("people", "alex", "first-key"))], "define.keys", "Where signing is enforced, every person but the root holder has a first key.",
    ("h-gov-required", "people/alex/first-key"), carries=["deciders/003"])
gov("bot-signing-required-without-a-key", [D(("bots", "rust.planner", "keys"))], "define.keys", "A bot that must sign has no key.",
    ("h-gov-required", "bots/rust.planner/keys/signing"), carries=["identities/005"],
    changed="The roster took the roster and refused what the bot then filed; hail/2 refuses the governing hail itself.")
gov("bot-keys-given-as-a-word", [S(("bots", "rust.planner", "keys"), "team")], "define.schema",
    "Keys given as the word team: that is the one fault; what was faulted is read by no other rule.",
    ("h-gov-value", "bots/rust.planner/keys"), carries=["grants/016"])
gov("three-root-keys", [S(("record", "root-keys"), [K(1), SK(2), K(10)])], "define.keys", "A root key and a spare; not three.",
    ("h-gov-value", "record/root-keys"))
gov("root-holder-is-a-member", [S(("record", "root-holder"), "person.alex")], "define.keys",
    "The root holder is an owner; and the owner, who then holds no root key, owes a first key.",
    ("h-gov-required", "people/morgan/first-key"), ("h-gov-value", "record/root-holder"))
PK = "h-public-key-type"
FILE = "The roster judged the key file a later commit brought; hail/2 refuses the governing hail that names the key, with the code of a key's type."
gov("root-key-rsa", [S(("record", "root-keys"), [RSA])], "define.public-key", "A root key of the type RSA.", (PK, "record/root-keys"), carries=["owner-keys/012"],
    changed=FILE)
gov("root-key-ecdsa", [S(("record", "root-keys"), [ECDSA])], "define.public-key", "A root key of the type ECDSA.", (PK, "record/root-keys"),
    carries=["owner-keys/013"], changed=FILE)
gov("bot-key-rsa", [S(("bots", "rust.planner", "keys"), {"signing": RSA})], "define.public-key", "A bot's key of the type RSA.",
    (PK, "bots/rust.planner/keys/signing"), carries=["syntax/014"])
gov("bot-key-too-short", [S(("bots", "rust.planner", "keys"), {"signing": SHORT})], "define.public-key", "A key of 31 bytes, rightly declared.",
    (PK, "bots/rust.planner/keys/signing"))
gov("bot-key-of-a-wrong-length", [S(("bots", "rust.planner", "keys"), {"signing": LONG})], "define.public-key",
    "A key whose bytes declare 33 bytes of key and hold 32.", (PK, "bots/rust.planner/keys/signing"), carries=["syntax/051"])
DUP, LIVE = "h-identity-duplicate", "h-identity-retired-live"
gov("key-on-two-bots", [S(("bots", "rust.builder", "keys"), {"signing": K(5)})], "define.key-unique", "One key on two bots.",
    (DUP, "bots/rust.planner/keys/signing"), carries=["identities/021"])
gov("key-on-a-bot-and-a-person", [S(("people", "alex", "first-key"), dict(FIRST, public=K(4)))], "define.key-unique", "One key on a bot and a person.",
    (DUP, "people/alex/first-key/public"), carries=["identities/022"])
gov("key-on-a-bot-and-the-root", [S(("bots", "rust.planner", "keys"), {"signing": K(1)})], "define.key-unique", "A root key as a bot's key.",
    (DUP, "bots/rust.planner/keys/signing"), carries=["identities/023"])
gov("retired-key-in-use", [S(("retired-keys",), {"old": {"public": K(5), "holder": "rust.planner", "since": "2026-11-01"}})], "define.key-unique",
    "A key of the table of retired keys is still a bot's key.", (LIVE, "bots/rust.planner/keys/signing"))
gov("root-key-revoked", [S(("revoked-keys",), {"x": {"public": K(1), "holder": "person.morgan", "cut": []}})], "define.key-unique",
    "A root key is retired, never revoked: one fault alone, at the entry of the table of revoked keys.", ("h-gov-value", "revoked-keys/x/public"))
gov("identity-of-a-bot-on-a-person", [S(("people", "alex", "identities"), ["coordinator@bots.example.org"])], "define.identities",
    "One identity on a bot and a person.", (DUP, "people/alex/identities"), carries=["deciders/004"])
gov("identity-of-the-owner-on-a-member", [S(("people", "alex", "identities"), ["morgan@forge.example.org"])], "define.identities",
    "One identity on two people.", (DUP, "people/morgan/identities"), carries=["deciders/005"])
gov("identity-on-two-bots", [S(("bots", "rust.builder", "identities"), ["coordinator@bots.example.org"])], "define.identities", "One identity on two bots.",
    (DUP, "bots/rust.builder/identities"), carries=["grants/014"])
gov("identity-of-a-bot-retired", [S(("retired-identities",), {"coordinator@bots.example.org": {"bot": "org.coordinator"}})], "define.identities",
    "An identity in use and retired.", (LIVE, "bots/org.coordinator/identities"), carries=["grants/015"])
gov("identity-of-the-owner-retired", [S(("retired-identities",), {"morgan@forge.example.org": {"person": "person.morgan"}})], "define.identities",
    "The owner's identity in use and retired.", (LIVE, "people/morgan/identities"), carries=["teams/021"])

# ---------------------------------------------------------------------------------------------
# Teams, filers, kinds, members
# ---------------------------------------------------------------------------------------------
TS, RF, MS = "h-team-shape", "h-record-filer", "h-member-scope"
gov("place-of-no-repository", [S(("teams", "rust", "places"), ["ghost"])], "define.schema", "A place that is no repository of the record.",
    ("h-gov-value", "teams/rust/places"), carries=["discovery/025"])
gov("two-organisation-teams", [NOGRANT, S(("people", "alex", "teams"), []), S(("teams", "rust"), {"org": True, "places": ["rust"], "principal": "rust.planner", "filers": ["rust.planner"]}),
                               S(("bots", "rust.planner", "role"), "principal")], "define.teams", "Two teams say they are the organisation's.",
    (TS, "teams/rust"), carries=["teams/005"])
gov("two-audit-teams", AUDIT + [NOGRANT, S(("people", "alex", "teams"), []), S(("teams", "rust"), {"audit": True, "places": ["rust"], "principal": "rust.planner", "filers": ["rust.planner"]}),
                                S(("bots", "rust.planner", "role"), "principal")], "define.teams", "Two audit teams.", (TS, "teams/rust"),
    carries=["teams/006"])
gov("team-both-organisation-and-audit", [S(("teams", "org", "audit"), True)], "define.teams", "One team is both.", (TS, "teams/org"), carries=["teams/007"])
gov("principal-of-another-team", [S(("teams", "org", "principal"), "rust.planner")], "define.teams",
    "The principal is a bot of another team; and the team's own principal is then one too many.",
    (TS, "bots/org.coordinator/role"), (TS, "teams/org/principal"), carries=["teams/009"])
gov("lead-of-another-team", [S(("teams", "rust", "lead"), "org.coordinator")], "define.teams", "The lead is a bot of another team.",
    (TS, "bots/rust.planner/role"), (TS, "teams/rust/lead"), carries=["teams/010"])
gov("lead-given-by-a-name", [S(("teams", "rust", "lead"), "Planner")], "define.teams", "The lead given by a kind's name, not by an address.",
    (TS, "bots/rust.planner/role"), (TS, "teams/rust/lead"), carries=["names/030"])
gov("principal-on-an-ordinary-team", [S(("teams", "rust", "principal"), "rust.planner")], "define.team-head", "An ordinary team has a lead and no principal.",
    (TS, "teams/rust/principal"), carries=["teams/012"])
gov("lead-on-the-organisation-team", [S(("teams", "org", "lead"), "org.coordinator")], "define.team-head", "The organisation's team has no lead.",
    (TS, "teams/org/lead"), carries=["teams/013"])
gov("lead-on-the-audit-team", AUDIT + [S(("teams", "audit", "lead"), "audit.auditor")], "define.team-head", "The audit team has no lead.",
    (TS, "teams/audit/lead"), carries=["teams/014"])
gov("team-without-a-lead", [D(("teams", "rust", "lead"))], "define.team-head",
    "A team names no lead: the key that is missing is the one fault. The bot that says lead is not held against a key that is not known.",
    ("h-gov-required", "teams/rust/lead"), carries=["teams/015"])
gov("team-with-keys", [S(("teams", "rust", "keys"), {"signing": K(11)})], "define.schema", "A team holds no key: a key belongs to one bot.",
    ("h-gov-key", "teams/rust/keys"), carries=["teams/040"])
gov("filer-of-another-team", [S(("teams", "rust", "filers"), ["org.coordinator"])], "define.filer",
    "The filer is a bot of another team; and the team's own bot then files without being its filer.",
    (RF, "bots/rust.planner/grants/1/teams"), (RF, "teams/rust/filers"), carries=["teams/011"])
gov("filer-without-the-grant", [S(PG, [{"act": "hail.message", "to": ["rust.*"]}])], "define.filer", "The filer holds no hail.file.",
    (RF, "teams/rust/filers"), carries=["grants/017"])
gov("bot-files-and-is-no-filer", [A(BG, {"act": "hail.file", "teams": ["rust"]})], "define.filer", "A bot holds hail.file for a team whose filer is another.",
    (RF, "bots/rust.builder/grants/2/teams"), carries=["grants/002"])
gov("required-kind-missing", [S(("kinds", "reviewer"), {"required": True})], "define.kinds", "A team of two bots has none of a required kind.",
    (TS, "teams/rust"), carries=["teams/002"])
gov("skill-of-no-repository", [S(("kinds", "planner", "skills"), [{"repo": "ghost", "path": "skills/review"}])], "define.skills",
    "A skill in a repository the record does not name.", ("h-gov-value", "kinds/planner/skills"))
gov("critical-path-with-a-dot-segment", [S(("record", "critical-paths"), ["lane/../secrets/**"])], "define.paths",
    "A glob with a segment of two full stops.", ("h-path-invalid", "record/critical-paths"))
gov("skill-path-with-dots", [S(("kinds", "planner", "skills"), [{"repo": "org", "path": "skills/../x"}])], "define.skills", "A skill's path with two full stops.",
    ("h-path-invalid", "kinds/planner/skills"))
gov("bot-effort-of-no-class", [S(("bots", "rust.builder", "effort"), "max")], "define.schema", "An effort that is no class.",
    ("h-gov-value", "bots/rust.builder/effort"), carries=["unknowns/018"])
gov("member-of-the-organisation-team", [NOGRANT, S(("people", "alex", "teams"), ["org"])], "define.member-scope",
    "A person's teams are not the organisation's team.", (MS, "people/alex/teams"), carries=["deciders/007"])
gov("member-of-the-audit-team", AUDIT + [NOGRANT, S(("people", "alex", "teams"), ["audit"])], "define.member-scope", "Nor the audit team.",
    (MS, "people/alex/teams"), carries=["deciders/008"])
gov("member-of-no-team", [NOGRANT, S(("people", "alex", "teams"), ["ghost"])], "define.member-scope", "A team the record does not have.",
    (MS, "people/alex/teams"), carries=["deciders/009"])
gov("member-sees-itself", [S(("people", "alex", "seen-by"), ["alex"])], "define.member-scope", "A person oversees themselves.",
    (MS, "people/alex/seen-by"), carries=["deciders/010"])
gov("member-seen-by-nobody-of-the-record", [S(("people", "alex", "seen-by"), ["ghost"])], "define.member-scope", "An overseer the record does not have.",
    (MS, "people/alex/seen-by"), carries=["deciders/011"])
gov("overseer-of-fewer-teams", [BO, S(("people", "bo", "teams"), []), S(("people", "alex", "seen-by"), ["bo"])], "define.member-scope",
    "The overseer's teams do not hold the team of the person overseen.", (MS, "people/alex/seen-by"), carries=["deciders/012"])
gov("two-members-one-team-no-order", [BO], "define.member-scope", "Two people share a team and neither names the other.", (MS, "people/bo/teams"),
    carries=["deciders/013"])
gov("oversight-cycle-of-two", [BO, S(("people", "alex", "seen-by"), ["bo"]), S(("people", "bo", "seen-by"), ["alex"])], "define.member-scope",
    "Two people oversee each other.", (MS, "people/alex/seen-by"), (MS, "people/bo/seen-by"), carries=["deciders/014"])
gov("oversight-cycle-of-three", [BO, CY, S(("people", "alex", "seen-by"), ["bo"]), S(("people", "bo", "seen-by"), ["cy"]),
                                 S(("people", "cy", "seen-by"), ["alex"])], "define.member-scope", "A ring of three.",
    (MS, "people/alex/seen-by"), (MS, "people/bo/seen-by"), (MS, "people/cy/seen-by"), carries=["deciders/015"])
gov("member-grant-outside-its-teams", [S(AG, [dict(MERGE, **{"in": ["org"]})])], "define.grant-scope",
    "A member's grant names a team that is none of the member's.", ("h-grant-value", "people/alex/grants/1/in"), carries=["deciders/042"])

# ---------------------------------------------------------------------------------------------
# Grants
# ---------------------------------------------------------------------------------------------
RA, UA, UK, NAK, MK, GV = "h-role-act", "h-unknown-act", "h-unknown-grant-key", "h-grant-key-inapplicable", "h-missing-grant-key", "h-grant-value"
gov("person-holds-forge-push", [A(AG, PUSH)], "define.holders", "A person submits by rule and holds no forge.push.", (RA, "people/alex/grants/2/act"),
    carries=["deciders/016"])
gov("person-holds-hail-file", [A(AG, {"act": "hail.file", "teams": ["rust"]})], "define.holders", "A filer is a bot.", (RA, "people/alex/grants/2/act"),
    carries=["deciders/017"])
gov("person-holds-hail-answer", [A(AG, {"act": "hail.answer", "to": ["rust.*"]})], "define.holders", "A person holds no hail.answer.",
    (RA, "people/alex/grants/2/act"), carries=["deciders/018"])
OWN = "The roster let this grant stand without effect on a principal, a lead and a decider; hail/2 refuses it on every holder."
gov("hail-owner-on-a-builder", [A(BG, {"act": "hail.owner"})], "define.holders", "hail.owner is held by rule and stands in no grant.",
    (RA, "bots/rust.builder/grants/2/act"), carries=["grants/010"])
gov("hail-owner-on-a-principal", [A(CG, {"act": "hail.owner"})], "define.holders", "Nor on a principal.", (RA, "bots/org.coordinator/grants/2/act"),
    carries=["grants/041"], changed=OWN)
gov("hail-owner-on-a-lead", [A(PG, {"act": "hail.owner"})], "define.holders", "Nor on a lead.", (RA, "bots/rust.planner/grants/3/act"),
    carries=["grants/040"], changed=OWN)
gov("hail-owner-on-a-person", [A(AG, {"act": "hail.owner"})], "define.holders", "Nor on a person.", (RA, "people/alex/grants/2/act"),
    carries=["deciders/044"], changed=OWN)
gov("builder-holds-hail-brief", [A(BG, {"act": "hail.brief", "to": ["rust.*"]})], "define.lead-acts", "Of the bots, a principal or a lead issues briefs.",
    (RA, "bots/rust.builder/grants/2/act"), carries=["grants/049"],
    changed="hail.brief was no act of the roster's edition; in hail/2 it is one, and a bot that is no principal and no lead may not hold it.")
gov("builder-holds-bot-wake", [A(BG, {"act": "bot.wake"})], "define.lead-acts", "Of the bots, a principal or a lead starts sessions.",
    (RA, "bots/rust.builder/grants/2/act"), carries=["sessions/013"])
gov("forge-push-in-a-channel", [S(("bots", "rust.planner", "grants"), [{"act": "forge.push", "branches": ["lane/*"]}])], "define.holders",
    "A channel has no code review of its own: the forge acts stand in an organisation's record alone. An act that may not stand asks for no key.",
    (RA, "bots/rust.planner/grants/1/act"), base=CHANNEL)
gov("forge-push-in-a-channel-with-keys-of-no-form", [S(("bots", "rust.planner", "grants"), [{"act": "forge.push", "in": [], "branches": 5, "mood": "calm"}])],
    "define.holders", "A grant whose act may not stand is not there: that is its one fault, whatever its other keys hold.",
    (RA, "bots/rust.planner/grants/1/act"), base=CHANNEL)
gov("merge-grant-with-to", [S(AG, [dict(MERGE, to=["rust.*"])])], "define.grants", "A grant key the act does not take.", (NAK, "people/alex/grants/1/to"),
    carries=["deciders/019", "unknowns/009", "unknowns/010"], changed={"unknowns/010": ONE})
gov("merge-grant-with-branches", [S(AG, [dict(MERGE, branches=["lane/*"])])], "define.grants", "forge.merge takes no branches.",
    (NAK, "people/alex/grants/1/branches"), carries=["merges/020"])
gov("merge-grant-without-after", [S(AG, [{"act": "forge.merge", "in": ["rust"]}])], "define.grants", "forge.merge needs after.",
    (MK, "people/alex/grants/1/after"), carries=["merges/019"])
gov("push-grant-without-branches", [S(BG, [{"act": "forge.push", "in": ["rust"]}])], "define.grants", "forge.push needs branches.",
    (MK, "bots/rust.builder/grants/1/branches"), carries=["grants/018"])
gov("push-grant-with-no-branch", [S(BG, [dict(PUSH, branches=[])])], "define.grants", "An empty list where one is needed.",
    (MK, "bots/rust.builder/grants/1/branches"), carries=["syntax/007"])
gov("grant-until-a-time", [S(BG, [dict(PUSH, until="2026-12-01T00:00:00Z")])], "define.grants", "until names a matter, never a time.",
    (GV, "bots/rust.builder/grants/1/until"), carries=["grants/029"])
gov("grant-in-no-team", [S(BG, [dict(PUSH, **{"in": ["ghost"]})])], "define.grants", "A team the record does not have.",
    (GV, "bots/rust.builder/grants/1/in"), carries=["grants/046"])
gov("grant-to-as-one-string", [S(PG, [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": "rust.*"}])], "define.grants",
    "A list given as one string.", (GV, "bots/rust.planner/grants/2/to"), carries=["unknowns/011", "unknowns/012"], changed={"unknowns/012": ONE})
gov("grant-to-a-name", [S(PG, [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": ["Skipper"]}])], "define.grants",
    "A pattern names addresses, never a display name.", (GV, "bots/rust.planner/grants/2/to"), carries=["names/031"],
    changed="The roster asked whether the pattern matched; in hail/2 a word that is no address and no pattern is no value of to.")
gov("grant-only-of-no-marker", [S(PG, [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": ["rust.*"], "only": ["NUDGE"]}])],
    "define.grants", "only names markers of the vocabulary.", (GV, "bots/rust.planner/grants/2/only"))
gov("push-grant-with-a-bad-glob", [S(BG, [dict(PUSH, branches=["lane/a**b"])])], "define.grants", "Two asterisks inside a segment.",
    ("h-path-invalid", "bots/rust.builder/grants/1/branches"))
gov("wake-grant-with-in-on-a-bot", [A(PG, {"act": "bot.wake", "in": ["rust"]})], "define.holders", "The key in of bot.wake is a person's.",
    (NAK, "bots/rust.planner/grants/3/in"), carries=["sessions/019"])
gov("wake-grant-with-after", [A(PG, {"act": "bot.wake", "after": "ready"})], "define.grants", "bot.wake takes no after.",
    (NAK, "bots/rust.planner/grants/3/after"), carries=["sessions/020"])
gov("wake-grant-of-no-kind", [A(PG, {"act": "bot.wake", "kinds": ["ghost"]})], "define.grants", "A kind the record does not have.",
    (GV, "bots/rust.planner/grants/3/kinds"), carries=["syntax/042"])
gov("grant-with-an-unknown-key", [S(AG, [dict(MERGE, color="blue")])], "define.grants", "A key that is no grant key.", (UK, "people/alex/grants/1/color"),
    carries=["deciders/043", "unknowns/007", "unknowns/008"], changed=ONE)
gov("filer-grant-with-an-unknown-key", [S(CG, [{"act": "hail.file", "teams": ["org"], "color": "blue"}])], "define.grants", "The same on a filer.",
    (UK, "bots/org.coordinator/grants/1/color"), carries=["grants/005"], changed=ONE)
gov("wake-grant-with-tiers", [A(PG, {"act": "bot.wake", "tiers": ["critical"]})], "define.grants", "tiers is no grant key.",
    (UK, "bots/rust.planner/grants/3/tiers"), carries=["sessions/021"], changed=ONE)
gov("grant-of-an-unknown-act", [A(BG, {"act": "merge"})], "define.grants", "An act this version does not have.", (UA, "bots/rust.builder/grants/2/act"),
    carries=["grants/011", "unknowns/005", "unknowns/006"], changed={"unknowns/006": ONE})
gov("unknown-act-with-a-bad-glob", [A(BG, {"act": "hail.dance", "branches": ["a**b"]})], "define.grants",
    "An unknown act: its grant keys are still held to their forms.", (UA, "bots/rust.builder/grants/2/act"),
    ("h-path-invalid", "bots/rust.builder/grants/2/branches"), carries=["unknowns/017"], changed="hail/2 gives both faults.")
gov("grant-without-act", [A(BG, {"in": ["rust"]})], "define.grants", "A grant names its act.", (MK, "bots/rust.builder/grants/2/act"))
gov("grant-that-is-no-table", [S(BG, ["forge.push"])], "define.grants", "A grant given as a word.", (GV, "bots/rust.builder/grants/1"))

# ---------------------------------------------------------------------------------------------
# Kind names, sandbox profiles, URLs, paths, owner's acts
# ---------------------------------------------------------------------------------------------
NF = ("h-name-form", "kinds/planner/name")
gov("kind-name-not-a-string", [S(("kinds", "planner", "name"), 7)], "define.schema", "A name that is a number.", ("h-gov-value", "kinds/planner/name"),
    carries=["names/007"])
gov("kind-name-two-spaces", [S(("kinds", "planner", "name"), "Code  Reviewer")], "define.role-name", "Two spaces in a row.", NF, carries=["names/009"])
gov("kind-name-leading-hyphen", [S(("kinds", "planner", "name"), "-Planner")], "define.role-name", "A hyphen first.", NF, carries=["names/010"])
gov("kind-name-not-ascii", [S(("kinds", "planner", "name"), "Plan" + chr(0xE9) + "r")], "define.role-name", "A letter outside ASCII.", NF,
    carries=["names/011"])
gov("kind-name-without-a-letter", [S(("kinds", "planner", "name"), "42")], "define.role-name", "Digits alone.", NF, carries=["names/012"])
PP = "kinds/planner/profile"
gov("profile-of-no-isolation", [S(("kinds", "planner", "profile"), {"isolation": "cage"})], "define.sandbox", "A word of no set.",
    ("h-gov-value", PP + "/isolation"), carries=["profile/001"])
gov("profile-with-an-unknown-key", [S(("kinds", "planner", "profile"), {"color": "blue"})], "define.sandbox", "A key no profile has.",
    ("h-gov-key", PP + "/color"))
gov("profile-hosts-with-open-network", [S(("kinds", "planner", "profile"), {"network": "open", "hosts": ["forge.example.org"]})], "define.sandbox",
    "Hosts beside an open network.", ("h-profile-hosts", PP + "/hosts"), carries=["profile/002"])
gov("profile-hosts-without-network", [S(("kinds", "planner", "profile"), {"hosts": ["forge.example.org"]})], "define.sandbox", "Hosts and no network.",
    ("h-profile-hosts", PP + "/hosts"), carries=["profile/003"])
for name, host, old in (("an-address", "10.0.0.1", "016"), ("an-address-out-of-range", "10.0.0.256", "017"), ("digits-and-dots", "1.2.3", "018"),
                        ("an-underscore", "forge_internal.example.org", "019"), ("a-trailing-dot", "forge.example.org.", "020"),
                        ("a-port-with-a-zero", "forge.example.org:0443", "021")):
    gov("profile-host-with-" + name, [S(("kinds", "planner", "profile"), {"network": "restricted", "hosts": [host]})], "define.sandbox",
        "The host %s." % host, ("h-host-form", PP + "/hosts"), carries=["syntax/" + old])
U = "https://forge.example.org/"
for name, url, old in (("a-double-slash", "https://forge.example.org//cases/shoalmark", "030"),
                       ("an-underscore-in-the-host", "https://forge_internal.example.org/cases/shoalmark", "031"),
                       ("localhost", "https://localhost/cases/shoalmark", "032"), ("an-address-as-host", "https://10.0.0.1/cases/shoalmark", "033"),
                       ("a-bad-user", "ssh://us+er@forge.example.org/cases/shoalmark", "034"), ("an-encoded-path", U + "cases/%73hoalmark", "035"),
                       ("a-dot-segment", U + "cases/./shoalmark", "036"), ("a-port-too-high", "https://forge.example.org:70000/cases/shoalmark", "037"),
                       ("a-port-with-a-zero", "https://forge.example.org:0443/cases/shoalmark", "038"),
                       ("a-query", U + "cases/shoalmark?view=source", "039")):
    gov("url-with-" + name, [S(("repositories", "rust"), url)], "define.urls", "The URL %s." % url, ("h-url-form", "repositories/rust"),
        carries=["syntax/" + old])
gov("two-short-names-one-origin", [S(("repositories", "org2"), "git@forge.example.org:example/org.git"),
                                   S(("repositories", "org3"), "ssh://git@forge.example.org:2222/example/org")], "define.origins",
    "The same repository by two other forms of URL: scheme, user, port and a last .git are no part of the origin.",
    ("h-gov-value", "repositories/org2"), ("h-gov-value", "repositories/org3"),
    carries=["syntax/008"], changed="The roster asked whether two URLs have one origin; hail/2 shows it by refusing a second short name for it.")
gov("two-short-names-host-in-upper-case", [S(("repositories", "org2"), "https://FORGE.example.org/example/org")], "define.origins",
    "The host's case is no part of the origin.", ("h-gov-value", "repositories/org2"), carries=["syntax/040"],
    changed="The roster asked whether two URLs have one origin; hail/2 shows it by refusing a second short name for it.")
gov("critical-path-with-a-bad-glob", [S(("record", "critical-paths"), ["lane/a**b"])], "define.paths", "Two asterisks inside a segment.",
    ("h-path-invalid", "record/critical-paths"), carries=["syntax/043"])
gov("critical-path-unassigned", [S(("record", "critical-paths"), ["docs/" + chr(0x1FAE0) + "/**"])], "define.paths",
    "A path with U+1FAE0, which Unicode 13.0.0 leaves unassigned.", ("h-unicode-unassigned", "record/critical-paths"), carries=["syntax/049"])
gov("critical-path-of-no-repository", [S(("teams", "rust", "critical-paths"), [{"repo": "ghost", "path": "src/**"}])], "define.paths",
    "A repository the record does not name.", ("h-gov-value", "teams/rust/critical-paths"), carries=["tiers/013"],
    changed="The roster refused a repository other than its own; hail/2 refuses one the record does not list.")
gov("owner-acts-as-one-string", [S(("owner-acts", "acts"), "release")], "define.schema", "A list given as one string.", ("h-gov-value", "owner-acts/acts"),
    carries=["unknowns/021"])
gov("owner-acts-with-a-number", [S(("owner-acts", "acts"), ["release", 7])], "define.schema", "A number in a list of strings.",
    ("h-gov-value", "owner-acts/acts"), carries=["unknowns/022"])
gov("owner-acts-with-an-unknown-key", [S(("owner-acts", "color"), "blue")], "define.schema", "A key beside acts.", ("h-gov-key", "owner-acts/color"),
    carries=["unknowns/023"])

# ---------------------------------------------------------------------------------------------
# A person's own part, and a profile
# ---------------------------------------------------------------------------------------------
SELF = {"self": {"morgan": {"keys": {"laptop": {"public": K(30), "kind": "signing", "namespaces": ["hail", "hail-decision"], "label": "laptop",
                                                "added": "2026-12-02"}},
                            "retired-keys": {"old-phone": {"public": K(31), "retired-note": "lost"}},
                            "intervals": {"morgan.helper": {"watcher-interval": 900, "wake-interval": 0, "notice-interval": 3600}}}}}
SELF["self"]["morgan"]["keys"]["laptop"]["device-kind"] = "security key"


def own(name, muts, rule, about, *faults, **kw):
    d = copy.deepcopy(SELF)
    for m in muts:
        m(d)
    case(name, hail("SELF-GOVERNANCE", emit(d)), rule, about, faults, **kw)


own("self-governance", [], "define.schema", "A person's own part: a key, a retired key, the intervals of a bot.")
own("self-governance-of-another", [S(("self", "alex"), {"keys": {}})], "define.boundary", "A table of another person.", ("h-gov-boundary", "self/alex"))
own("self-governance-with-a-record-table", [S(("record",), {"name": "x"})], "define.boundary", "A table of the record's part.", ("h-gov-boundary", "record"))
own("self-key-of-another-kind", [S(("self", "morgan", "keys", "laptop", "kind"), "sealing")], "define.schema", "A key is a signing key.",
    ("h-gov-value", "self/morgan/keys/laptop/kind"))
own("self-key-with-an-unknown-key", [S(("self", "morgan", "keys", "laptop", "color"), "blue")], "define.schema", "A key no entry names.",
    ("h-gov-key", "self/morgan/keys/laptop/color"))
own("self-interval-below-zero", [S(("self", "morgan", "intervals", "morgan.helper", "wake-interval"), -1)], "define.schema", "An interval below zero.",
    ("h-gov-value", "self/morgan/intervals/morgan.helper/wake-interval"))
PF = [("profile-for", "person.morgan")]


def prof(name, body, rule, about, *faults, **kw):
    case(name, hail("PROFILE", body, keys=PF), rule, about, faults, **kw)


prof("profile-plain", ['display-name = "Morgan"', 'title = "Owner"', 'language = "en"'], "define.schema", "A profile.")
PIC = 'picture = { path = "events/assets/%s.png", sha256 = "%s" }' % ("6" * 64, "6" * 64)
prof("profile-in-full", ['display-name = "Morgan"', PIC, '[bots."morgan.helper"]', 'display-name = "Helper"', 'title = "Assistant"', PIC],
     "define.schema", "A profile with a picture, and the name, title and picture of a bot.")
prof("profile-display-name-not-ascii", ['display-name = "Zo%s"' % chr(0xEB)], "define.schema", "A display name with a letter outside ASCII.",
     carries=["names/014"])
prof("profile-display-name-zero-width", ['display-name = "Mor%sgan"' % chr(0x200B)], "define.schema",
     "A display name with a zero-width space: the envelope does not bar it.", carries=["names/044"])
prof("profile-with-a-role", ['display-name = "Morgan"', 'role = "owner"'], "define.schema", "A profile holds no role.", ("h-gov-key", "role"))
prof("profile-picture-path-with-dots", ['picture = { path = "events/../x.png", sha256 = "%s" }' % ("6" * 64)], "define.paths",
     "A picture's path with two full stops.", ("h-path-invalid", "picture/path"))
prof("profile-file-too-long", ['display-name = "Morgan"'] + ["# " + "x" * 4000] * 17, "limit.body-other", "A profile of more than 65,536 bytes.",
     ("h-limit-exceeded", ""))

# ---------------------------------------------------------------------------------------------
# After the first review of this half
# ---------------------------------------------------------------------------------------------
GV, GK, GR = "h-gov-value", "h-gov-key", "h-gov-required"
case("self-not-a-table", hail("SELF-GOVERNANCE", ['self = "nope"']), "define.boundary", "The key self holds a word: no table, and a key before any header.",
     [("h-gov-boundary", ""), (GV, "self")])
case("self-empty", hail("SELF-GOVERNANCE", ["[self]"]), "define.boundary", "The table self without the sender's own table.", [(GR, "self/morgan")])
case("self-key-before-a-header", hail("SELF-GOVERNANCE", ['self.morgan.intervals."morgan.helper".wake-interval = 60']), "define.boundary",
     "A key written with full stops and no header before it: laid after the record's part, it would fall into that part's last table.",
     [("h-gov-boundary", "")])
gov("no-root-key", [S(("record", "root-keys"), [])], "define.keys", "Signing is enforced and the list of root keys is empty.", (GV, "record/root-keys"))
gov("root-key-in-loose-base64", [S(("record", "root-keys"), [K(1), loose(SK(2))])], "define.public-key",
    "A key whose base64 text is not the one form base64 gives its bytes.", (PK, "record/root-keys"))
gov("root-key-without-application", [S(("record", "root-keys"), [K(1), SK(2, b"")])], "define.public-key",
    "A key of the type that begins with sk, with an empty application.", (PK, "record/root-keys"))
gov("root-keys-of-one-key-and-two-applications", [S(("record", "root-keys"), [SK(2, b"ssh:one"), SK(2, b"ssh:two")])], "define.key-unique",
    "The application is no part of what makes two keys the same.", (DUP, "record/root-keys"))
gov("bot-keys-without-a-signing-key", [S(("bots", "rust.planner", "keys"), {"namespaces": ["hail"]})], "define.keys",
    "The table of keys stands and holds no signing key: the fault stands at the key that is missing.", (GR, "bots/rust.planner/keys/signing"))
gov("lead-says-it-need-not-sign", [S(("bots", "rust.planner", "signing-required"), False)], "define.keys",
    "A lead must sign and does not say otherwise.", (GV, "bots/rust.planner/signing-required"))
gov("lead-without-a-key", [D(("bots", "rust.planner", "signing-required")), D(("bots", "rust.planner", "keys"))], "define.keys",
    "A lead must sign whether it says so or not.", (GR, "bots/rust.planner/keys/signing"))
gov("person-key-of-a-wrong-length", [S(("people", "alex", "first-key"), dict(FIRST, public=LONG))], "define.public-key",
    "A person's key whose bytes declare 33 bytes of key and hold 32.", (PK, "people/alex/first-key/public"), carries=["syntax/051"])
gov("root-key-of-a-wrong-length", [S(("record", "root-keys"), [LONG])], "define.public-key", "The same in a root key.", (PK, "record/root-keys"),
    carries=["syntax/051"])
gov("toml-integer-too-wide", [S(("bots", "rust.builder", "sessions"), 2 ** 63)], "define.body-toml", "An integer beyond 64 bits with a sign.", SY)
gov("toml-float", [S(("bots", "rust.builder", "sessions"), 1.5)], "define.body-toml", "A float.", SY)
OLD = 'acts = ["release"]'
text("toml-array-over-lines", lambda b: [x for l in b for x in (["acts = [", '  "release",', "]"] if l == OLD else [l])], "define.body-toml",
     "An array over three lines, with a comma after its last string: TOML 1.0.0 takes both.")
text("toml-array-of-arrays-over-lines", lambda b: [x for l in b for x in (["acts = [", '  [["a"]]', "]"] if l == OLD else [l])], "define.schema",
     "A line inside an array that begins with two brackets is no array of tables; the value is no list of strings.", (GV, "owner-acts/acts"))
text("toml-escape-of-a-line-feed", lambda b: [l.replace('"Example org"', '"Example\\norg"') for l in b], "define.body-toml",
     "An escape that stands for a line feed.", SY)
text("toml-escape-of-a-control-by-number", lambda b: [l.replace('"Example org"', '"Example\\u0000org"') for l in b], "define.body-toml",
     "An escape by number that stands for a character the envelope bars.", SY)
text("toml-escape-of-a-letter-by-number", lambda b: [l.replace('"Example org"', '"Example \\u00e9"') for l in b], "define.body-toml",
     "An escape by number of a letter: taken.")
FILL = ["# " + "x" * 4000] * 66
text("governance-too-long-and-no-toml", lambda b: b + ["not valid = = ="] + FILL, "limit.body-governance",
     "Too long and no TOML: the length is the one fault, and the body is not read.", ("h-limit-exceeded", ""))
case("governance-too-long-of-a-later-version", hail("GOVERNANCE", emit(dict(ORG, record=dict(ORG["record"], **{"rules-version": 2}))) + FILL),
     "define.rules-version", "Too long and of a later version: the limit is a rule of this version, and none of them is applied.",
     unjudged=[("h-rules-version-unknown", "header marker")])
gov("rules-version-zero", [S(("record", "rules-version"), 0)], "define.rules-version", "A rules-version is a number from 1.",
    ("h-rules-version-form", "header marker"))
case("governance-key-before-the-record", hail("GOVERNANCE", ["self = 1"] + emit(ORG)), "define.rules-version",
     "A key before the table record: the body does not begin with its three lines.", [("h-rules-version-form", "header marker")])
gov("record-kind-as-a-list", [S(("record", "kind"), ["org"])], "define.schema", "A list where a word stands.", (GV, "record/kind"))
gov("record-name-empty", [S(("record", "name"), "")], "define.schema", "An empty string.", (GV, "record/name"))
gov("profile-isolation-as-a-list", [S(("kinds", "planner", "profile"), {"isolation": ["vm"]})], "define.sandbox", "A list where a word stands.",
    (GV, PP + "/isolation"))
gov("teams-with-a-team-in-a-personal-record", [S(("teams",), {"rust": {}})], "define.schema",
    "A table that is not of this kind of record gives one fault: nothing in it is read.", (GK, "teams"), base=PERSONAL)
gov("person-teams-in-a-personal-record", [S(("people", "morgan", "teams"), ["ghost"])], "define.schema", "The same for a key.",
    (GK, "people/morgan/teams"), base=PERSONAL)
gov("team-of-a-bad-name", [S(("teams", "Bad"), {})], "define.names", "A team whose name is of no form gives one fault.", (GV, "teams/Bad"))
gov("filer-as-a-number", [S(("teams", "rust", "filers"), 42)], "define.schema", "A filer of another type gives one fault.", (GV, "teams/rust/filers"))
gov("profile-open-network-and-a-bad-host", [S(("kinds", "planner", "profile"), {"network": "open", "hosts": ["10.0.0.1"]})], "define.sandbox",
    "Hosts that may not stand are not checked for their form.", ("h-profile-hosts", PP + "/hosts"))
gov("profile-host-with-a-port-too-high", [S(("kinds", "planner", "profile"), {"network": "restricted", "hosts": ["forge.example.org:70000"]})],
    "define.sandbox", "A port above 65535.", ("h-host-form", PP + "/hosts"))
gov("root-holder-first-key-is-a-root-key", [S(("people", "morgan", "first-key"), dict(FIRST, id="m-1", public=K(1)))], "define.key-unique",
    "The root keys count as first: the fault stands at the other holder.", (DUP, "people/morgan/first-key/public"))
gov("name-of-a-person-and-a-team", [S(("people", "rust"), {"role": "member", "first-key": dict(FIRST, id="r-1", public=K(9))})], "define.homes",
    "One name for a person and a team: the fault stands at the second in the order of the paths, and the bots of that home are not judged by it.",
    (GV, "teams/rust"))
gov("team-called-all", [S(("teams", "all"), {"lead": "rust.planner"})], "define.names",
    "No team is called all: in to and in copy the word stands for everybody.", ("h-name-reserved", "teams/all"))
gov("kind-of-a-reserved-name", [S(("kinds", "con"), {})], "define.names", "A kind is named like a person or a team.", ("h-name-reserved", "kinds/con"))
gov("collaborator-ends-on-no-day", [S(("people", "carol", "ends"), "2026-02-30T00:00:00Z")], "define.values", "The thirtieth of February.",
    (GV, "people/carol/ends"), base=CHANNEL)
gov("collaborator-with-an-empty-list-of-matters", [S(("people", "carol", "matters"), [])], "define.values",
    "A collaborator who is held to no matters has no key matters. An empty list is refused: it could be read as nothing allowed or as everything "
    "allowed.", (GV, "people/carol/matters"), base=CHANNEL)
gov("collaborator-matter-with-a-scope", [S(("people", "carol", "matters"), ["20261209T1010Z-acme~person.bob-p5q6r7 " + "5" * 64])], "define.values",
    "A scope in a reference of a body is a fault.", (GV, "people/carol/matters"), base=CHANNEL)
gov("first-key-added-on-no-day", [S(("people", "alex", "first-key"), dict(FIRST, added="2026-02-30"))], "define.values", "A date that is no day.",
    (GV, "people/alex/first-key/added"))
gov("first-key-without-a-namespace", [S(("people", "alex", "first-key"), dict(FIRST, namespaces=[]))], "define.values", "A key for nothing.",
    (GV, "people/alex/first-key/namespaces"))
gov("links-from-a-person", [S(("bots", "rust.builder", "links-from"), "person.morgan")], "define.values", "The address of a bot is not a person's.",
    (GV, "bots/rust.builder/links-from"))
gov("retired-key-holder-with-a-scope", [S(("retired-keys",), {"k1": {"public": K(40), "holder": "acme~person.bob", "since": "2026-11-01"}})],
    "define.values", "A scope in an address of a body.", (GV, "retired-keys/k1/holder"))
TO = "bots/rust.planner/grants/2/to"
gov("grant-to-a-person", [S(PG, [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": ["person.alex"]}])], "define.grants",
    "to holds addresses of bots.", ("h-grant-value", TO))
gov("grant-to-a-reserved-home", [S(PG, [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": ["owner.*"]}])], "define.grants",
    "A pattern over a reserved name.", ("h-grant-value", TO))
gov("grant-until-of-no-minute", [S(BG, [dict(PUSH, until="20269999T9999Z-person.bob-p5q6r7 " + "5" * 64)])], "define.grants",
    "A reference whose minute is none.", ("h-grant-value", "bots/rust.builder/grants/1/until"))
gov("grant-act-as-a-number", [A(BG, {"act": 123})], "define.grants", "An act that is no string.", ("h-grant-value", "bots/rust.builder/grants/2/act"))
gov("builder-says-principal", [S(("bots", "rust.builder", "role"), "principal")], "define.teams", "A role its team does not give it.",
    (TS, "bots/rust.builder/role"))
gov("bot-of-the-organisation-team-says-lead", [S(("bots", "org.helper"), {"answered-by": "org", "role": "lead"})], "define.teams",
    "The organisation's team has no lead.", (TS, "bots/org.helper/role"))
gov("role-in-a-personal-record", [S(("bots", "morgan.helper", "role"), "principal")], "define.schema", "Roles of bots are an organisation's.",
    (GK, "bots/morgan.helper/role"), base=PERSONAL)
gov("leads-where-the-team-names-none", [D(("teams", "rust", "lead")), S(("bots", "rust.builder", "role"), "lead")], "define.team-head",
    "No lead is named and two bots say lead: which of them the team would name is not known, so the key that is missing is the one fault.",
    (GR, "teams/rust/lead"))
gov("oversight-chain-of-three", [S(("people", "bo"), {"role": "member", "first-key": dict(FIRST, id="bo-1", public=K(7)), "teams": ["rust"],
                                                      "seen-by": ["alex"]}),
                                 S(("people", "cy"), {"role": "member", "first-key": dict(FIRST, id="cy-1", public=K(8)), "teams": ["rust"],
                                                      "seen-by": ["bo"]})], "define.member-scope",
    "Three people in a line: the first oversees the third through the second.")
gov("member-seen-by-the-owner", [S(("people", "alex", "seen-by"), ["morgan"])], "define.member-scope", "An owner oversees any person.")
gov("owner-grant-in-any-team", [S(("people", "morgan", "grants"), [MERGE])], "define.grant-scope", "An owner's grant may name any team.")
gov("person-with-a-publisher", [S(("people", "alex", "publisher"), "rust.planner")], "define.schema",
    "A person has no publisher: a person signs their own hails, and replay asks nobody who brought one. The key is no key of a body.",
    (GK, "people/alex/publisher"))
gov("destination-of-no-repository", [S(("teams", "rust", "public-destinations"), ["ghost"])], "define.urls",
    "A short name the record does not list.", (GV, "teams/rust/public-destinations"))
gov("destination-url-with-an-address", [S(("teams", "rust", "public-destinations"), ["https://10.0.0.1/a/b"])], "define.urls",
    "A destination is held to the rules of a URL.", ("h-url-form", "teams/rust/public-destinations"))
gov("skill-path-not-ascii", [S(("kinds", "planner", "skills"), [{"repo": "org", "path": "skills/caf" + chr(0xE9)}])], "define.paths",
    "A path may hold letters outside ASCII.")
gov("branch-glob-unassigned", [S(BG, [dict(PUSH, branches=["lane/" + chr(0x1FAE0) + "/*"])])], "define.paths",
    "Branches are compared byte for byte: the rule on unassigned code points does not hold for a branch glob.")
gov("retired-identity-of-a-bot-and-a-person", [S(("retired-identities",), {"x@forge.example.org": {"bot": "rust.old", "person": "person.zoe"}})],
    "define.retired-identities", "One of bot and person, not both.", (GV, "retired-identities/x@forge.example.org"))
gov("retired-identity-of-nobody", [S(("retired-identities",), {"x@forge.example.org": {}})], "define.retired-identities", "Nor neither.",
    (GV, "retired-identities/x@forge.example.org"))
own("self-key-twice", [S(("self", "morgan", "keys", "phone"), dict(SELF["self"]["morgan"]["keys"]["laptop"]))], "define.key-unique",
    "One key under two names in a person's own part.", (DUP, "self/morgan/keys/phone/public"))
own("self-key-also-retired", [S(("self", "morgan", "retired-keys", "old-phone", "public"), K(30))], "define.key-unique",
    "A key in use and in the table of retired keys.", (LIVE, "self/morgan/keys/laptop/public"))
prof("profile-picture-of-another-hash", ['picture = { path = "events/assets/%s.png", sha256 = "%s" }' % ("6" * 64, "7" * 64)], "define.picture",
     "The hash beside the path is the one in the path.", (GV, "picture/sha256"))

# ---------------------------------------------------------------------------------------------
# After the second review of this half: the two steps
# ---------------------------------------------------------------------------------------------
VAL, KEY, REQ, GVAL = "h-gov-value", "h-gov-key", "h-gov-required", "h-grant-value"
# A fault at one key leaves the table it stands in, and the other keys of that table, as they stand.
gov("personal-with-a-second-person-and-a-stray-key", [S(("people", "alex"), {"role": "member", "color": "blue"})], "define.roles",
    "A key no entry names on a second person: the person still stands, and a personal record has one.",
    (VAL, "people"), (KEY, "people/alex/color"), base=PERSONAL)
gov("no-owner-beside-a-stray-key", [S(("people", "morgan"), {"role": "member", "first-key": dict(FIRST, id="m-1", public=K(9))}),
                                    S(("people", "alex", "color"), "blue")], "define.roles",
    "No person is an owner, and one holds a key no entry names: every role stands, so the record is known to have no owner.",
    (VAL, "people"), (KEY, "people/alex/color"), (VAL, "record/root-holder"))
gov("stray-principal-beside-a-wrong-mode", [S(("teams", "rust", "mode"), "bogus"), S(("bots", "rust.builder", "role"), "principal")], "define.teams",
    "The mode of the team is faulted; what the team names as its head is not, so the bot's role is still held against it.",
    (TS, "bots/rust.builder/role"), (VAL, "teams/rust/mode"))
gov("signing-key-missing-beside-wrong-namespaces", [S(("bots", "rust.planner", "keys"), {"namespaces": ["bogus"]})], "define.keys",
    "The namespaces are faulted; the signing key beside them is not there, and a lead must have one.",
    (VAL, "bots/rust.planner/keys/namespaces"), (REQ, "bots/rust.planner/keys/signing"))
gov("filer-of-another-team-beside-an-unknown-act", [S(("teams", "rust", "filers"), ["org.coordinator"]), A(CG, {"act": "hail.dance"})], "define.filer",
    "The filer named is a bot of another team, whatever it holds; and the bot that holds hail.file for the team is then no filer of it.",
    (UA, "bots/org.coordinator/grants/2/act"), (RF, "bots/rust.planner/grants/1/teams"), (RF, "teams/rust/filers"))
gov("filer-without-hail-file-beside-a-wrong-address", [S(PG, [{"act": "hail.message", "to": ["Skipper"]}])], "define.filer",
    "The one grant of the filer is faulted in its key to; its act stands and is not hail.file, so the filer is known to hold none.",
    (GVAL, "bots/rust.planner/grants/1/to"), (RF, "teams/rust/filers"))
gov("forge-push-with-a-wrong-team-on-a-bot-without-a-key", [A(("bots", "rust.helper", "grants"), {"act": "forge.push", "in": ["nope"], "branches": ["lane/*"]})],
    "define.keys", "The key in of the grant is faulted; its act stands, so the bot must sign and has no key.",
    (GVAL, "bots/rust.helper/grants/2/in"), (REQ, "bots/rust.helper/keys/signing"))
# A key that is not known may hold anything: no rule of the second step gives a fault that it could mend.
gov("teams-of-a-wrong-type-and-a-grant-in-them", [S(("people", "alex", "teams"), "rust")], "define.schema",
    "The teams of the member are not known, so the grant is not held against them.", (VAL, "people/alex/teams"))
gov("lead-with-a-wrong-role-holds-bot-wake", [S(("bots", "rust.planner", "role"), "bogus"), A(PG, {"act": "bot.wake"})], "define.schema",
    "The role is faulted; the team names the bot as its lead, and that decides who holds bot.wake.", (VAL, "bots/rust.planner/role"))
gov("filer-with-a-wrong-team-in-hail-file", [S(PG, [{"act": "hail.file", "teams": ["rust", "nope"]}])], "define.grants",
    "The teams of the grant are faulted: for which teams the filer holds hail.file is not known.", (GVAL, "bots/rust.planner/grants/1/teams"))
gov("filer-with-a-misspelt-act", [S(PG, [{"act": "hail.fiel", "teams": ["rust"]}])], "define.grants",
    "The act is not known: it may be hail.file, so the filer is not held to hold none.", (UA, "bots/rust.planner/grants/1/act"))
gov("personal-with-a-second-person-that-is-no-table", [S(("people", "alex"), 5)], "define.schema",
    "The second person is not known: it may not be there, so the record is not held to have two.", (VAL, "people/alex"), base=PERSONAL)
gov("channel-bot-answered-by-one-who-is-no-table", [S(("people", "bob"), 5)], "define.schema",
    "The person who answers for the bot is not known: the bot is not held to be answered by nobody.", (VAL, "people/bob"), base=CHANNEL)
gov("seen-by-of-a-wrong-type-on-one-of-two-who-share-a-team", [BO, S(("people", "bo", "seen-by"), "alex")], "define.schema",
    "Who oversees the one is not known: it may be the other.", (VAL, "people/bo/seen-by"))
gov("two-share-a-team-beside-a-third-whose-overseers-are-not-known", [BO, CY, S(("people", "cy", "seen-by"), "alex")], "define.member-scope",
    "Three share a team. The overseers of the third are not known, so nothing is said of a pair with it; the other two stand as they are.",
    (MS, "people/bo/teams"), (VAL, "people/cy/seen-by"))
gov("overseer-through-one-whose-overseers-are-not-known", [BO, CY, S(("people", "cy", "seen-by"), 5), S(("people", "alex", "seen-by"), ["cy"])],
    "define.schema", "One is overseen by a third whose own overseers are not known: the third may be overseen by the other.", (VAL, "people/cy/seen-by"))
gov("lead-of-a-wrong-type-and-bot-wake", [S(("teams", "rust", "lead"), 5), A(PG, {"act": "bot.wake"})], "define.schema",
    "The lead of the team is not known: no bot of it is held to be no lead.", (VAL, "teams/rust/lead"))
gov("member-of-a-wrong-role-with-a-grant-outside", [S(("people", "alex", "role"), "boss"), S(AG, [{"act": "forge.merge", "in": ["org"], "after": "ready"}])],
    "define.schema", "The role is not known: the person may be an owner, whose grant may name any team.", (VAL, "people/alex/role"))
gov("required-kind-beside-a-bot-that-is-no-table", [S(("kinds", "reviewer"), {"name": "Reviewer", "required": True}), S(("bots", "rust.x"), 5)],
    "define.schema", "A bot of the team is not known: it may be of the kind that is required.", (VAL, "bots/rust.x"))
gov("retired-identity-with-a-misspelt-address", [S(("retired-identities",), {"old@bots.example.org": {"bot": "Bad"}})], "define.schema",
    "The key bot is faulted, so the entry is not held to hold neither key.", (VAL, "retired-identities/old@bots.example.org/bot"))
gov("retired-identities-whose-names-hold-a-slash", [S(("retired-identities",), {"x": 5, "x/y": {}})], "define.retired-identities",
    "One entry is no table; another, whose name begins like it and holds a slash, is a table of its own and holds neither key.",
    (VAL, "retired-identities/x"), (VAL, "retired-identities/x/y"))
# A key that may not stand gives that one fault, is held to no form, and is not there for the second step.
gov("matters-of-no-form-on-a-member-of-a-channel", [S(("people", "bob", "matters"), ["bad"])], "define.collaborator",
    "Matters on a member may not stand: that is the one fault, whatever they hold.", (KEY, "people/bob/matters"), base=CHANNEL)
gov("filer-that-holds-hail-owner-alone", [S(PG, [{"act": "hail.owner"}])], "define.filer",
    "An act that stands in no grant is not there: the filer is known to hold no hail.file.",
    (RA, "bots/rust.planner/grants/1/act"), (RF, "teams/rust/filers"))
# Where the key that decides is itself faulted or missing, the other is neither refused nor asked for.
gov("matters-beside-a-wrong-standing", [S(("people", "bob", "standing"), "guest"), S(("people", "bob", "matters"), [REF_P])], "define.schema",
    "The standing decides whether matters may stand, and it is faulted.", (VAL, "people/bob/standing"), base=CHANNEL)
gov("matters-where-the-standing-is-missing", [D(("people", "bob", "standing")), S(("people", "bob", "matters"), [REF_P])], "define.schema",
    "The standing is missing: matters are not refused.", (REQ, "people/bob/standing"), base=CHANNEL)
gov("profile-hosts-beside-a-wrong-network", [S(("kinds", "planner", "profile"), {"network": "bogus", "hosts": ["forge.example.org"]})], "define.sandbox",
    "The network decides whether hosts may stand, and it is faulted: hosts are not refused.", (VAL, PP + "/network"))
gov("profile-bad-host-beside-a-wrong-network", [S(("kinds", "planner", "profile"), {"network": "bogus", "hosts": ["10.0.0.1"]})], "define.sandbox",
    "Hosts that are not refused are still held to their form.", ("h-host-form", PP + "/hosts"), (VAL, PP + "/network"))
gov("team-flag-of-a-wrong-type", [S(("teams", "org", "org"), "yes")], "define.schema",
    "Whether the team is the organisation's is not known: its principal is neither refused nor asked for.", (VAL, "teams/org/org"))
gov("signing-of-no-set-beside-root-keys", [S(("record", "signing"), "maybe")], "define.schema",
    "Signing is faulted. The root keys stand whatever it is, and with them the root holder and every key: nothing more is asked or refused.",
    (VAL, "record/signing"))
# The owner, and the points of form
gov("owner-shares-a-team-with-a-member", [S(("people", "morgan", "teams"), ["rust"])], "define.member-scope",
    "Of two who share a team one is an owner: nothing more is asked.")
gov("grant-earned-empty", [S(AG, [dict(MERGE, earned="")])], "define.grants", "No string of a body is empty: earned too.", (GVAL, "people/alex/grants/1/earned"))
gov("root-key-application-not-ascii", [S(("record", "root-keys"), [K(1), SK(2, b"ssh:\xff")])], "define.public-key",
    "The application holds a byte above 0x7E.", (PK, "record/root-keys"))
gov("root-key-application-with-a-space", [S(("record", "root-keys"), [K(1), SK(2, b"ssh: x")])], "define.public-key",
    "The application holds a space.", (PK, "record/root-keys"))
gov("root-key-application-with-a-name", [S(("record", "root-keys"), [K(1), SK(2, b"ssh:workbook")])], "define.public-key",
    "The application is ssh, a colon and a name.")
gov("message-to-bots-by-the-beginning-of-a-name", [S(PG, [{"act": "hail.file", "teams": ["rust"]},
                                                         {"act": "hail.message", "to": ["rust.owner-*", "rust." + "a" * 46 + "-*"]}])], "define.grants",
    "The beginning of a name is no name: no reserved name is asked of it, and 46 bytes leave room for two more.")
gov("message-to-a-beginning-too-long", [S(PG, [{"act": "hail.file", "teams": ["rust"]}, {"act": "hail.message", "to": ["rust." + "a" * 47 + "-*"]}])],
    "define.grants", "A beginning of 47 bytes: no name of 48 can begin so and go on.", (GVAL, TO))
gov("root-key-retired", [S(("retired-keys",), {"old": {"public": K(1), "holder": "person.morgan", "since": "2026-11-01"}})], "define.key-unique",
    "A root key in the table of retired keys is a retired key in use: the fault stands at the root keys.", (LIVE, "record/root-keys"))
gov("revoked-root-key-on-a-bot-too", [S(("revoked-keys",), {"x": {"public": K(1), "holder": "person.morgan", "cut": []}}),
                                      S(("bots", "rust.planner", "keys"), {"signing": K(1)})], "define.key-unique",
    "A root key that is revoked and is a bot's key too: the bot holds the key of another holder, and a revoked key; and a root key is never revoked.",
    (DUP, "bots/rust.planner/keys/signing"), (LIVE, "bots/rust.planner/keys/signing"), (VAL, "revoked-keys/x/public"))
gov("bot-of-no-home-and-no-answerer", [S(("bots", "ghost.helper"), {"answered-by": 5})], "define.homes",
    "Who answers for the bot is not known; that its home is nobody of the record is known all the same.",
    (VAL, "bots/ghost.helper"), (VAL, "bots/ghost.helper/answered-by"))
gov("person-and-a-team-that-is-no-table-of-one-name", [S(("people", "rust"), {"role": "member", "first-key": dict(FIRST, id="r-1", public=K(9))}),
                                                       S(("teams", "rust"), 5)], "define.schema",
    "A team of the name of a person is not known: it may be there, so a bot answered by that name is not held to be the person's.",
    (VAL, "teams/rust"))

gov("rules-version-beyond-64-bits", [S(("record", "rules-version"), 9223372036854775808)], "define.rules-version",
    "A number that 64 bits do not hold is a number all the same: a version this reader holds no file for, and no rule of this version is applied.",
    unjudged=[("h-rules-version-unknown", "header marker")])

# ---------------------------------------------------------------------------------------------
# After the third review of this half
# ---------------------------------------------------------------------------------------------


def REC(kind, signing, *more):
    return ["[record]", 'spec = "hail/2-draft"', "rules-version = 1", 'kind = "%s"' % kind, 'name = "Example"', 'signing = "%s"' % signing,
            'date-depth = "day"'] + list(more)


def raw(name, body, rule, about, *faults, **kw):
    case(name, hail("GOVERNANCE", body), rule, about, faults, **kw)


ROOT1 = ['root-keys = ["%s"]' % K(1), 'root-holder = "person.morgan"']
OWNER = ["[people.morgan]", 'role = "owner"']
REVOKED = ["[revoked-keys]", 'x = { public = "%s", holder = "person.morgan", cut = [] }' % K(1)]
# Where the key that decides is not known, what it decides is neither refused nor asked for, and is not known either.
raw("signing-of-no-set-and-a-root-key-revoked", REC("personal", "maybe", *ROOT1) + OWNER + REVOKED, "define.schema",
    "Signing is faulted. Root keys stand whatever it is, so the revoked key is held to be one of them.",
    (VAL, "record/signing"), (VAL, "revoked-keys/x/public"))
gov("signing-missing-and-a-root-key-revoked", [D(("record", "signing")), S(("record", "root-keys"), [K(1)]), S(("record", "root-holder"), "person.morgan"),
                                               S(("revoked-keys",), {"x": {"public": K(1), "holder": "person.morgan", "cut": []}})], "define.schema",
    "Signing is missing: the same.", (REQ, "record/signing"), (VAL, "revoked-keys/x/public"), base=PERSONAL)
raw("team-flag-of-a-wrong-type-with-a-head-that-stands", REC("org", "enforced", *ROOT1) + OWNER + [
    "[teams.rust]", 'org = "yes"', 'principal = "rust.helper"', '[bots."rust.helper"]', 'answered-by = "rust"', "signing-required = false"], "define.schema",
    "Whether the team may have a principal is not known, so the principal is not known: the bot it names is not held to that role, nor to sign.",
    (VAL, "teams/rust/org"))
raw("team-flag-of-a-wrong-type-with-no-head", REC("org", "optional") + OWNER + [
    "[teams.org]", 'org = "yes"', '[bots."org.coordinator"]', 'answered-by = "org"', 'role = "principal"', 'grants = [{ act = "bot.wake" }]'], "define.schema",
    "Which head the team must have is not known, so neither head is known: the team may name the bot that says principal.", (VAL, "teams/org/org"))
raw("kind-of-no-set-with-keys-of-two-kinds", REC("bogus", "enforced", *ROOT1) + [
    "[people.morgan]", 'role = "member"', 'standing = "host"', "[teams.rust]", 'lead = "rust.helper"', '[bots."rust.helper"]', 'answered-by = "rust"',
    'keys = { signing = "%s" }' % K(2)], "define.schema",
    "The kind of the record is faulted: role, standing, the teams and all else it decides are held to their forms and are not known.",
    (VAL, "record/kind"))
gov("kind-missing", [D(("record", "kind"))], "define.schema",
    "The kind of the record is missing: nothing it decides is refused, asked for or read by a rule of the second step.", (REQ, "record/kind"))
gov("kind-of-no-set-and-a-push-grant-on-a-bot-without-a-key", [S(("record", "kind"), "bogus"), A(("bots", "rust.helper", "grants"), PUSH)], "define.keys",
    "Whatever the kind is, the bot must sign: in a personal record and a channel every bot must, and in an organisation's it holds forge.push.",
    (REQ, "bots/rust.helper/keys/signing"), (VAL, "record/kind"))
gov("signing-of-no-set-and-a-bot-that-says-it-need-not-sign", [S(("record", "signing"), "maybe"), S(("bots", "morgan.helper", "signing-required"), False)],
    "define.keys", "Signing is faulted; that a bot of a personal record must sign does not hang on it.",
    (VAL, "bots/morgan.helper/signing-required"), (VAL, "record/signing"), base=PERSONAL)
gov("kind-of-no-set-and-one-key-on-two-bots", [S(("record", "kind"), "bogus"), S(("bots", "rust.builder", "keys"), {"signing": K(5)})], "define.key-unique",
    "The kind is faulted; that one key belongs to one holder does not hang on it.", (DUP, "bots/rust.planner/keys/signing"), (VAL, "record/kind"))
raw("member-grants-without-a-standing-act", REC("org", "optional") + OWNER + [
    "[people.alex]", 'role = "member"', 'teams = ["rust"]', 'grants = [{ act = "hail.dance", in = ["org"] }, { act = "hail.owner", in = ["org"] }]',
    "[teams.org]", "org = true", 'principal = "org.coordinator"', "[teams.rust]", 'lead = "rust.planner"', '[bots."org.coordinator"]', 'answered-by = "org"',
    'role = "principal"', '[bots."rust.planner"]', 'answered-by = "rust"', 'role = "lead"'], "define.grants",
    "An act that is not known, and one that may not stand: the other keys of such a grant are not known, so in is not held to the member's teams.",
    (UA, "people/alex/grants/1/act"), (RA, "people/alex/grants/2/act"))
# A fault is given where it would be given whatever the keys that are not known hold: no more, and no less.
raw("bot-answered-by-neither-form-beside-a-team-that-is-no-table", REC("org", "optional") + OWNER + [
    "[teams]", "rust = 5", '[bots."rust.helper"]', 'answered-by = "garbage"'], "define.homes",
    "The team is not known; the bot's answered-by is neither form of its home, whatever the team holds.",
    (VAL, "bots/rust.helper/answered-by"), (VAL, "teams/rust"))
gov("bot-answered-by-the-address-of-a-person-beside-a-team-that-is-no-table", [S(("teams", "rust"), 5), S(("bots", "rust.helper", "answered-by"), "person.rust")],
    "define.schema", "The team is not known. Were it there, answered-by would be faulted; were it not, the home would be. Neither fault is given whatever it holds.",
    (VAL, "teams/rust"))
gov("bot-of-a-team-answered-by-the-address-of-a-person", [S(("bots", "rust.helper", "answered-by"), "person.rust")], "define.homes",
    "The home is a team and no person: answered-by is the team's name, not a person's address.", (VAL, "bots/rust.helper/answered-by"))
gov("bot-of-no-home-answered-by-neither-form", [S(("bots", "ghost.helper"), {"answered-by": "garbage"})], "define.homes",
    "Two mistakes: the home is nobody of the record, and answered-by is neither form of it.",
    (VAL, "bots/ghost.helper"), (VAL, "bots/ghost.helper/answered-by"))
raw("channel-bot-of-the-home-of-a-person-answered-by-one-who-is-no-table", REC("channel", "optional") + [
    "[people]", "ana = 5", "[people.bob]", 'standing = "member"', '[bots."bob.helper"]', 'answered-by = "person.ana"'], "define.homes",
    "Who answers is not known; the home is the name of another person of the channel all the same.", (VAL, "bots/bob.helper"), (VAL, "people/ana"))
gov("channel-bot-of-the-home-of-a-person-answered-by-nobody", [S(("bots", "bob.pm"), {"answered-by": "person.zed"})], "define.homes",
    "Two rules broken: answered-by names no person of the channel, and the home is the name of another.",
    (VAL, "bots/bob.pm"), (VAL, "bots/bob.pm/answered-by"), base=CHANNEL)
KINDS3 = REC("org", "optional") + OWNER + ["[teams.rust]", 'lead = "rust.planner"', "[kinds.planner]", "[kinds.reviewer]", "required = true"]
BOTS3 = ['[bots."rust.planner"]', 'answered-by = "rust"', 'role = "lead"', 'kind = "planner"', '[bots."rust.builder"]', 'answered-by = "rust"',
         'kind = "planner"', '[bots."rust.helper"]', 'answered-by = "rust"', 'kind = "ghost"']
raw("two-required-kinds-missing-and-one-bot-of-no-kind", KINDS3 + ["[kinds.qa]", "required = true"] + BOTS3, "define.kinds",
    "One bot's kind is not known. It may be one of the two kinds the team lacks, not both.", (VAL, "bots/rust.helper/kind"), (TS, "teams/rust"))
raw("one-required-kind-missing-and-one-bot-of-no-kind", KINDS3 + BOTS3, "define.schema",
    "One bot's kind is not known: it may be the one kind the team lacks.", (VAL, "bots/rust.helper/kind"))
# A table that may not stand has no keys.
raw("barred-teams-named-by-a-grant", REC("personal", "optional") + ["[people.morgan]", 'role = "owner"', 'grants = [{ act = "matter.open", in = ["rust"] }]',
                                                             "[teams.rust]"], "define.grants",
    "A personal record has no teams: a table of teams there is not there, and a grant cannot name a team of it.",
    (GVAL, "people/morgan/grants/1/in"), (KEY, "teams"))
# Of entries in conflict the first is the one whose whole path stands first in bytes: a hyphen before a slash.
KEYA = dict(SELF["self"]["morgan"]["keys"]["laptop"])
own("own-keys-whose-names-differ-by-a-hyphen", [S(("self", "morgan", "keys"), {"a": KEYA, "a-b": KEYA})], "define.key-unique",
    "The whole paths are compared: keys/a-b/public stands before keys/a/public.", (DUP, "self/morgan/keys/a/public"))
gov("two-members-whose-names-differ-by-a-hyphen", [S(("people", "alex-2"), {"role": "member", "first-key": dict(FIRST, id="alex-2-1", public=K(7)),
                                                                           "teams": ["rust"]})], "define.member-scope",
    "The whole paths are compared: people/alex-2/teams stands before people/alex/teams.", (MS, "people/alex/teams"))
# Names and strings
gov("retired-identity-of-no-name", [S(("retired-identities",), {"": {"bot": "Bad"}})], "define.names",
    "An entry of no name is faulted for its name and read no further.", (VAL, "retired-identities/"), base=PERSONAL)
raw("empty-names-as-targets", REC("org", "optional") + OWNER + [
    "[repositories]", '"" = "https://forge.example.org/a/b"', "[teams]", '"" = {}', "[teams.rust]", 'lead = "rust.planner"', "[kinds.planner]",
    'skills = [{ repo = "", path = "skills/a" }]', '[bots."rust.planner"]', 'answered-by = "rust"', 'role = "lead"',
    'grants = [{ act = "forge.push", in = [""], branches = ["lane/*"] }]'], "define.grants",
    "No string of a body is empty, though a key of no name stands in the table it would name.",
    (GVAL, "bots/rust.planner/grants/1/in"), (VAL, "kinds/planner/skills"), (VAL, "repositories/"), (VAL, "teams/"))
gov("retired-identities-two-keys-one-location", [S(("retired-identities",), {"x/bot": {}, "x": {"bot": "Bad"}})], "define.schema",
    "A slash in a name is written as it stands: two keys give one location, and the code is given there once.",
    (VAL, "retired-identities/x/bot"), base=PERSONAL)

# ---------------------------------------------------------------------------------------------
# After the fourth review of this half
# ---------------------------------------------------------------------------------------------
BOB = ["[people.bob]", 'standing = "member"']
# A key that is itself neither refused nor asked for decides nothing, and no key within such a table does.
raw("matters-on-a-member-where-the-kind-is-not-known", REC("bogus", "optional") + BOB + ['matters = ["%s"]' % REF_P], "define.schema",
    "The standing is a key of a channel, and whether the record is one is not known: it decides nothing, so matters are not refused.",
    (VAL, "record/kind"))
raw("ends-on-a-member-where-the-kind-is-missing", [l for l in REC("x", "optional") if not l.startswith("kind")] + BOB + ['ends = "2026-12-31T00:00:00Z"'],
    "define.schema", "The same with the kind missing.", (REQ, "record/kind"))
raw("matters-of-no-form-where-the-kind-is-not-known", REC("bogus", "optional") + BOB + ['matters = ["bad"]'], "define.schema",
    "Matters that are not refused are held to their form.", (VAL, "people/bob/matters"), (VAL, "record/kind"))
gov("principal-on-an-ordinary-team-where-the-kind-is-not-known", [S(("record", "kind"), "bogus"), S(("teams", "rust", "principal"), "rust.planner")],
    "define.schema", "Within a table that is neither refused nor asked for, the keys org and audit decide nothing.", (VAL, "record/kind"))
gov("profile-hosts-beside-an-open-network-where-the-kind-is-not-known",
    [S(("record", "kind"), "bogus"), S(("kinds", "planner", "profile"), {"network": "open", "hosts": ["forge.example.org"]})], "define.schema",
    "Nor does the network of a profile there.", (VAL, "record/kind"))
gov("push-grant-without-its-keys-where-the-kind-is-not-known", [S(("record", "kind"), "bogus"), S(BG, [{"act": "forge.push"}])], "define.schema",
    "The act is of one kind of record, and the kind is not known: the act decides nothing, so its keys are not asked for.", (VAL, "record/kind"))
# Where a key that is not known decides another, the second step is read for each value it may hold.
raw("bot-wake-where-the-kind-is-not-known-and-no-team-stands", REC("bogus", "optional") + OWNER + [
    '[bots."morgan.helper"]', 'answered-by = "person.morgan"', 'grants = [{ act = "bot.wake" }]'], "define.lead-acts",
    "No table of teams is written, and none is asked for under any kind: no team names the bot, whatever the kind is.",
    (RA, "bots/morgan.helper/grants/1/act"), (VAL, "record/kind"))
gov("bot-wake-on-a-builder-where-the-kind-is-not-known", [S(("record", "kind"), "bogus"), A(BG, {"act": "bot.wake"})], "define.lead-acts",
    "In an organisation's record the team names another bot; in any other the table of teams is not there. No team names the builder under any kind.",
    (RA, "bots/rust.builder/grants/2/act"), (VAL, "record/kind"))
gov("team-flag-of-a-wrong-type-and-a-second-bot-that-says-principal", [S(("teams", "org", "org"), "yes"),
                                                                      S(("bots", "org.helper"), {"answered-by": "org", "role": "principal"})], "define.teams",
    "Whether the team has a principal is not known. If it has, it is the one written, another bot; if not, there is none. The bot is no principal either way.",
    (TS, "bots/org.helper/role"), (VAL, "teams/org/org"))
gov("required-kind-missing-on-a-team-whose-flag-is-of-a-wrong-type", [S(("kinds", "reviewer"), {"name": "Reviewer", "required": True}),
                                                                      S(("teams", "rust", "org"), "yes")], "define.schema",
    "Were the team the organisation's, there would be two of them; were it not, it would lack a required kind. Two rules, one place, one code: "
    "neither rule gives its fault whatever the key holds.", (VAL, "teams/rust/org"))
gov("filer-with-a-misspelt-act-for-another-team", [S(PG, [{"act": "hail.fiel", "teams": ["org"]}])], "define.filer",
    "The act is not known. Were it hail.file, the teams it wrote are another team's: the filer holds none for its own, whatever the act is.",
    (UA, "bots/rust.planner/grants/1/act"), (RF, "teams/rust/filers"))

# ---------------------------------------------------------------------------------------------
# The body of a USAGE hail (the Owner's ruling of 9 Dec 2026)
# ---------------------------------------------------------------------------------------------
UK = [("bot", "rust.planner"), ("session", "sess-alpha-01")]
UU = ["[usage]", 'mode = "cumulative"']
UM = ["[models.model-a]", "input = 1200", "output = 340"]
UP = "models/model-a/"


def use(name, body, rule, about, *faults, keys=UK, **kw):
    case(name, hail("USAGE", body, frm="rust.planner sess-alpha-01", keys=keys), rule, about, faults, **kw)


def window(start, end):
    return UU + (['window-start = "%s"' % start] if start else []) + (['window-end = "%s"' % end] if end else []) + UM


use("usage-plain", UU + UM, "define.usage", "A checkpoint of the running totals of one session, for one model.")
use("usage-in-full", ["[usage]", 'mode = "delta"', 'harness = "harness-a 2.1"', 'window-start = "2026-12-09T09:00:00Z"',
                      'window-end = "2026-12-09T11:00:00+01:00"', "[models.model-a]", "input = 1200", "output = 340", "cache-read = 90000",
                      "cache-write = 4000", "reasoning = 2100", "requests = 12", "cost-microusd = 184000", '[models."vendor/model-4.1"]', "input = 0",
                      "output = 0"],
    "define.usage-counters", "A checkpoint of differences with every key: the program that counted, a window, two models, all seven counters.")
use("usage-model-as-an-inline-table", UU + ["[models]", "model-a = { input = 1200, output = 340 }"], "define.usage",
    "The counters of a model written as a table on one line.")
use("usage-counter-at-the-greatest-integer", UU + [UM[0], "input = 9223372036854775807", "output = 0"], "define.usage-counters",
    "A counter of the greatest integer a body takes.")
use("usage-model-name-of-128-characters", UU + ['[models."%s"]' % ("m" * 128)] + UM[1:], "pattern.model-id", "The name of a model at its limit.")
use("usage-window-of-equal-instants", window("2026-12-09T10:00:00Z", "2026-12-09T11:00:00+01:00"), "define.usage-window",
    "Eleven o'clock an hour east of Greenwich is ten o'clock there: the window ends where it begins, and that passes.")
use("usage-window-in-order-across-offsets", window("2026-12-09T23:30:00+02:00", "2026-12-09T20:00:00-03:00"), "define.usage-window",
    "As text the end comes first; as instants the window begins at 21:30 and ends at 23:00.")
use("usage-window-start-alone", window("2026-12-09T10:00:00Z", None), "define.usage-window", "One end of a window alone: nothing to put in order.")
UW = "h-usage-window"
use("usage-window-ends-before-it-begins", window("2026-12-09T10:00:00Z", "2026-12-09T09:59:59Z"), "define.usage-window",
    "The window ends one second before it begins.", (UW, "usage/window-end"))
use("usage-window-ends-before-it-begins-across-offsets", window("2026-12-09T10:00:00-05:00", "2026-12-09T12:00:00+02:00"), "define.usage-window",
    "As text the end comes last; as instants the window begins at 15:00 and ends at 10:00.", (UW, "usage/window-end"))
use("usage-window-start-on-no-real-day", window("2026-02-30T10:00:00Z", "2026-02-01T10:00:00Z"), "define.values",
    "A window that begins on 30 February: that one fault, and the window is not put in order.", (GV, "usage/window-start"))
use("usage-window-end-of-no-form", window("2026-12-09T10:00:00Z", "tomorrow"), "define.schema", "An end that is no time.", (GV, "usage/window-end"))
use("usage-window-end-with-an-offset-of-25-hours", window("2026-12-09T10:00:00Z", "2026-12-09T09:00:00+25:00"), "define.values",
    "An offset the envelope does not allow: that one fault, though the instant would lie before the start.", (GV, "usage/window-end"))
use("usage-without-the-table-usage", UM, "define.schema", "The counters without the table that says how to read them.", (GR, "usage"))
use("usage-without-mode", ["[usage]", 'harness = "harness-a 2.1"'] + UM, "define.schema", "A checkpoint that does not say whether it holds totals or differences.",
    (GR, "usage/mode"))
use("usage-mode-of-no-set", ["[usage]", 'mode = "total"'] + UM, "define.schema", "A mode that is neither of the two words.", (GV, "usage/mode"))
use("usage-harness-empty", UU + ['harness = ""'] + UM, "define.schema", "No string of a body is empty.", (GV, "usage/harness"))
use("usage-unknown-key-in-usage", UU + ['currency = "EUR"'] + UM, "define.schema", "A key the table usage does not have.", (GK, "usage/currency"))
use("usage-unknown-table", UU + UM + ["[totals]", "input = 1200"], "define.schema", "A table a checkpoint does not have.", (GK, "totals"))
use("usage-without-models", UU, "define.schema", "A checkpoint without the table of models.", (GR, "models"))
use("usage-models-empty", UU + ["[models]"], "define.usage-models", "A table of models that holds none.", (GV, "models"))
use("usage-model-not-a-table", UU + ["[models]", "model-a = 1200"], "define.schema", "A model that holds a number, not its counters.",
    (GV, "models/model-a"))
use("usage-model-without-output", UU + UM[:2], "define.schema", "A model with what was read and not what was written.", (GR, UP + "output"))
use("usage-model-without-counters", UU + UM[:1], "define.schema", "A model with no counter: both that are needed are missing.",
    (GR, UP + "input"), (GR, UP + "output"))
use("usage-counter-negative", UU + [UM[0], "input = -1", UM[2]], "define.schema", "A counter below zero.", (GV, UP + "input"))
use("usage-counter-a-string", UU + [UM[0], 'input = "1200"', UM[2]], "define.schema", "A counter written as text.", (GV, UP + "input"))
use("usage-counter-beyond-64-bits", UU + [UM[0], "input = 9223372036854775808", UM[2]], "define.body-toml",
    "A counter one above the greatest integer: the body is no TOML of the subset.", ("h-gov-syntax", ""))
use("usage-cost-with-a-decimal-point", UU + UM + ["cost-microusd = 0.184"], "define.body-toml",
    "A cost written in dollars with a decimal point: a body holds no float. The cost stands in whole millionths.", ("h-gov-syntax", ""))
use("usage-cost-negative", UU + UM + ["cost-microusd = -5"], "define.schema", "A cost below zero.", (GV, UP + "cost-microusd"))
use("usage-counter-unknown", UU + UM + ["tokens = 1540"], "define.schema", "A counter no entry names.", (GK, UP + "tokens"))
use("usage-model-name-with-a-space", UU + ['[models."two words"]'] + UM[1:], "define.usage-models",
    "A name with a space: that one fault, and nothing within the table is read.", (GV, "models/two words"))
use("usage-model-name-of-129-characters", UU + ['[models."%s"]' % ("m" * 129)] + UM[1:], "define.usage-models", "A name one character too long.",
    (GV, "models/" + "m" * 129))
use("usage-model-name-with-a-full-stop-and-no-quotation-marks", UU + ["[models.model-4.1]"] + UM[1:], "define.schema",
    "In TOML a full stop in a bare key parts two keys: the model is model-4, and it holds the table 1 and no counter.",
    (GK, "models/model-4/1"), (GR, "models/model-4/input"), (GR, "models/model-4/output"))
use("usage-body-empty", [], "define.schema", "A checkpoint with no body: both tables are missing.", (GR, "models"), (GR, "usage"))
use("usage-body-not-toml", ["1,540 tokens"], "define.body-toml", "A body that is no TOML.", ("h-gov-syntax", ""))
use("usage-file-too-long", UU + UM + ["# " + "x" * 4000] * 17, "limit.body-other", "A checkpoint of more than 65,536 bytes.", ("h-limit-exceeded", ""))
use("usage-three-mistakes", ["[usage]", 'mode = "total"', 'window-start = "2026-12-09T10:00:00Z"', 'window-end = "2026-12-09T09:00:00Z"', UM[0],
                             "input = -1", UM[2]], "define.usage-window",
    "A mode of no set, a counter below zero and a window that ends before it begins: three mistakes, three faults.",
    (GV, UP + "input"), (GV, "usage/mode"), (UW, "usage/window-end"))
use("usage-body-not-read-where-the-hail-is-faulted", UU + [UM[0], "input = -1", UM[2]], "define.needed",
    "The key session is missing: that is the one fault, and nothing of the body is checked.", ("h-key-missing", "header session"), keys=UK[:1])

# ---------------------------------------------------------------------------------------------
# The amendments of 9 Dec 2026, second set: signing that is optional or enforced; stores of attachments
# ---------------------------------------------------------------------------------------------
NR, UF = "h-name-reserved", "h-url-form"


def without_keys(doc):
    """The same record with optional signing and no key at all."""
    d = copy.deepcopy(doc)
    d["record"]["signing"] = "optional"
    for k in ("root-keys", "root-holder"):
        d["record"].pop(k, None)
    for p in d["people"].values():
        p.pop("first-key", None)
    for b in d["bots"].values():
        b.pop("keys", None)
    return d


OPT0 = without_keys(ORG)                                   # optional signing, no root keys
OPT1 = copy.deepcopy(ORG)                                  # optional signing, root keys named, every key of the plain record
OPT1["record"]["signing"] = "optional"
ALEX1, PLK, BLK = ("people", "alex", "first-key"), ("bots", "rust.planner", "keys"), ("bots", "rust.builder", "keys")
OLDKEY = S(("retired-keys",), {"old": {"public": K(20), "holder": "person.alex", "since": "2026-12-01"}})
BADKEY = S(("revoked-keys",), {"x": {"public": K(21), "holder": "person.alex", "cut": []}})
DOCS = [S(("teams", "docs"), {"lead": "docs.lead"}), S(("bots", "docs.lead"), {"answered-by": "docs", "role": "lead", "kind": "planner"})]
MAYBE = S(("record", "signing"), "maybe")

# -- optional signing and no root keys: the record holds no key
gov("optional-record-without-root-keys", [], "define.schema",
    "Optional signing and no root keys: the record holds no key at all. Its filers, its lead and the bot that pushes say that they must sign, and "
    "nothing is asked of them yet.", base=OPT0)
gov("first-key-without-root-keys", [S(ALEX1, FIRST)], "define.schema", "A first key in a record that names no root keys.", (KEY, "people/alex/first-key"),
    base=OPT0)
gov("bot-keys-without-root-keys", [S(PLK, {"signing": K(5)})], "define.schema", "A bot's key in a record that names no root keys.",
    (KEY, "bots/rust.planner/keys"), base=OPT0)
gov("retired-keys-without-root-keys", [OLDKEY], "define.schema", "A table of retired keys in a record that names no root keys.", (KEY, "retired-keys"),
    base=OPT0)
gov("revoked-keys-without-root-keys", [BADKEY], "define.schema", "A table of revoked keys in a record that names no root keys.", (KEY, "revoked-keys"),
    base=OPT0)
gov("root-holder-without-root-keys", [S(("record", "root-holder"), "person.morgan")], "define.schema",
    "A root holder and no root keys: the root keys decide, so the holder may not stand.", (KEY, "record/root-holder"), base=OPT0)
gov("empty-table-of-retired-keys-without-root-keys", [S(("retired-keys",), {})], "define.schema",
    "The table may not stand, also where it is empty.", (KEY, "retired-keys"), base=OPT0)
gov("first-key-of-no-form-without-root-keys", [S(ALEX1, dict(FIRST, public=RSA))], "define.schema",
    "A key that may not stand gives that one fault and is held to no form.", (KEY, "people/alex/first-key"), base=OPT0)
gov("one-key-on-two-bots-without-root-keys", [S(PLK, {"signing": K(5)}), S(BLK, {"signing": K(5)})], "define.schema",
    "Two keys that may not stand are not there for the second step: that they are one key is not asked.",
    (KEY, "bots/rust.builder/keys"), (KEY, "bots/rust.planner/keys"), base=OPT0)
gov("every-key-without-root-keys", [S(ALEX1, FIRST), S(PLK, {"signing": K(5)}), OLDKEY, BADKEY, S(("record", "root-holder"), "person.morgan")],
    "define.schema", "Every place a key may stand, in a record that names no root keys: one fault at each.",
    (KEY, "bots/rust.planner/keys"), (KEY, "people/alex/first-key"), (KEY, "record/root-holder"), (KEY, "retired-keys"), (KEY, "revoked-keys"), base=OPT0)

# -- optional signing with root keys
gov("optional-record-with-every-key", [], "define.keys", "Optional signing asks for fewer keys and refuses none: the plain record with all its keys.",
    base=OPT1)
gov("optional-record-with-root-keys", [D(ALEX1)] + DOCS, "define.keys",
    "Optional signing, and the record names its root keys. A member has no first key yet, and a lead that files for nobody has no signing key "
    "yet, nor has the helper. The filers and the bot that pushes have theirs.", base=OPT1)
gov("root-keys-where-signing-is-optional", [S(("record", "root-keys"), [K(1)]), S(("record", "root-holder"), "person.morgan")], "define.keys",
    "A personal record with optional signing names a root key and its holder. The owner's bot has no key yet.", base=PERSONAL)
gov("optional-channel-with-root-keys", [S(("record", "root-keys"), [K(1)]), S(("record", "root-holder"), "person.ana")], "define.keys",
    "A channel whose host holds the root key. The member, the collaborator and the member's bot have no key yet.", base=CHANNEL)
gov("optional-root-keys-without-a-root-holder", [D(("record", "root-holder"))], "define.schema",
    "Root keys and root holder come together: the holder is needed wherever root keys are named.", (REQ, "record/root-holder"), base=OPT1)
gov("root-key-without-a-root-holder-and-revoked", [S(("record", "root-keys"), [K(1)]),
                                                   S(("revoked-keys",), {"x": {"public": K(1), "holder": "person.morgan", "cut": []}})], "define.schema",
    "Optional signing and a root key: its holder is needed, and the key is a root key, so it stands in no table of revoked keys.",
    (REQ, "record/root-holder"), (VAL, "revoked-keys/x/public"), base=PERSONAL)
gov("optional-root-holder-who-is-a-member", [S(("record", "root-holder"), "person.alex")], "define.keys",
    "The root holder is an owner or the host, with optional signing too.", (VAL, "record/root-holder"), base=OPT1)
gov("optional-channel-root-holder-who-is-a-member", [S(("record", "root-keys"), [K(1)]), S(("record", "root-holder"), "person.bob")], "define.keys",
    "In a channel the root holder is the host.", (VAL, "record/root-holder"), base=CHANNEL)
gov("optional-three-root-keys", [S(("record", "root-keys"), [K(1), SK(2), K(22)])], "define.keys", "One or two root keys, with optional signing too.",
    (VAL, "record/root-keys"), base=OPT1)
gov("optional-list-of-root-keys-empty", [S(("record", "root-keys"), [])], "define.keys",
    "An empty list is written: the record names root keys and holds none.", (VAL, "record/root-keys"), base=OPT1)
gov("optional-filer-without-a-key", [S(("teams", "rust", "filers"), ["rust.helper"]), S(PG, [{"act": "hail.message", "to": ["rust.*"]}]),
                                     S(("bots", "rust.helper", "grants"), [{"act": "hail.file", "teams": ["rust"]}])], "define.keys",
    "Where root keys are named, a filer answers with its key for the bots it files for: it has one from the start.",
    (REQ, "bots/rust.helper/keys/signing"), base=OPT1)
gov("optional-bot-that-says-it-must-sign-without-a-key", [S(("bots", "rust.helper", "signing-required"), True)], "define.keys",
    "A bot that says its signing is required has a key wherever root keys are named.", (REQ, "bots/rust.helper/keys/signing"), base=OPT1)
gov("optional-push-grant-without-a-key", [D(BLK)], "define.keys", "A bot that holds forge.push has a key wherever root keys are named.",
    (REQ, "bots/rust.builder/keys/signing"), base=OPT1)
gov("optional-review-grant-without-a-key", [A(("bots", "rust.helper", "grants"), {"act": "forge.review", "in": ["rust"]})], "define.keys",
    "A bot that holds forge.review has a key wherever root keys are named.", (REQ, "bots/rust.helper/keys/signing"), base=OPT1)
gov("optional-merge-grant-without-a-key", [A(("bots", "rust.helper", "grants"), MERGE)], "define.keys",
    "A bot that holds forge.merge has a key wherever root keys are named.", (REQ, "bots/rust.helper/keys/signing"), base=OPT1)
gov("optional-lead-says-it-need-not-sign", DOCS + [S(("bots", "docs.lead", "signing-required"), False)], "define.keys",
    "A lead need not have its key yet while signing is optional. It may not say that it need not sign.",
    (VAL, "bots/docs.lead/signing-required"), base=OPT1)
gov("enforced-record-without-root-keys", [D(("record", "root-keys"))], "define.schema",
    "Enforced signing asks for the root keys. The record is held to name them: its holder and its keys stand.", (REQ, "record/root-keys"))
gov("enforced-lead-without-a-key", DOCS, "define.keys", "The lead that optional signing lets wait has its key where signing is enforced.",
    (REQ, "bots/docs.lead/keys/signing"))

# -- what decides is not known: the signing, or whether root keys are named
gov("signing-missing-and-a-first-key-without-root-keys", [D(("record", "signing")), S(ALEX1, FIRST)], "define.schema",
    "Signing is missing and no root keys are written. Enforced, it would ask for them; optional, it would refuse the first key. Neither is known: "
    "the first key is neither refused nor asked for.", (REQ, "record/signing"), base=OPT0)
gov("signing-of-no-set-and-a-member-without-a-key", [MAYBE, D(ALEX1)], "define.schema",
    "Signing is faulted. Only enforced signing asks every person for a first key: nothing is asked.", (VAL, "record/signing"))
gov("signing-of-no-set-and-a-push-grant-without-a-key", [MAYBE, D(BLK)], "define.keys",
    "Signing is faulted and root keys are written. Optional or enforced, a bot that holds forge.push has a key.",
    (REQ, "bots/rust.builder/keys/signing"), (VAL, "record/signing"))
gov("signing-of-no-set-without-root-keys-and-a-push-grant", [MAYBE], "define.schema",
    "Signing is faulted and no root keys are written. Optional, the record would hold no key: the bot that pushes is asked for none.",
    (VAL, "record/signing"), base=OPT0)
gov("signing-of-no-set-and-root-keys-without-a-root-holder", [MAYBE, D(("record", "root-holder"))], "define.schema",
    "Signing is faulted and root keys are written: whatever the signing is, the record names them, and their holder is needed.",
    (REQ, "record/root-holder"), (VAL, "record/signing"))
gov("signing-missing-and-root-keys-without-a-root-holder", [D(("record", "signing")), D(("record", "root-holder"))], "define.schema",
    "Signing is missing and root keys are written. Signing decides only whether root keys are needed, never whether they may stand: they stand, "
    "the record names them whatever its signing is, and their holder is needed.", (REQ, "record/root-holder"), (REQ, "record/signing"))
gov("root-keys-of-no-form-and-no-root-holder", [S(("record", "root-keys"), [RSA]), D(("record", "root-holder"))], "define.public-key",
    "Optional signing, and the root keys are faulted: whether the record names root keys is not known. The holder is not asked for, and the keys "
    "of the record are not refused.", (PK, "record/root-keys"), base=OPT1)
gov("root-keys-of-no-form-and-one-key-on-two-bots", [S(("record", "root-keys"), [RSA]), S(BLK, {"signing": K(5)})], "define.public-key",
    "Optional signing and faulted root keys. Were no root keys named, the two keys would not be there: that they are one key is no fault that "
    "stands either way.", (PK, "record/root-keys"), base=OPT1)
gov("root-keys-of-no-form-where-signing-is-enforced-and-one-key-on-two-bots", [S(("record", "root-keys"), [RSA]), S(BLK, {"signing": K(5)})],
    "define.key-unique", "Enforced signing names root keys, faulted or not: the keys of the bots stand, and one key is on two of them.",
    (DUP, "bots/rust.planner/keys/signing"), (PK, "record/root-keys"))
gov("root-keys-of-no-form-and-a-filer-without-a-key", [S(("record", "root-keys"), [RSA]), D(PLK)], "define.public-key",
    "Optional signing and faulted root keys: the filer is asked for its key only where root keys are named, and that is not known.",
    (PK, "record/root-keys"), base=OPT1)
gov("root-keys-of-no-form-and-a-root-holder-who-is-a-member", [S(("record", "root-keys"), [RSA]), S(("record", "root-holder"), "person.alex")],
    "define.public-key", "Optional signing and faulted root keys: the holder is held to no rule that reads the root keys.", (PK, "record/root-keys"), base=OPT1)
gov("root-keys-as-a-word", [S(("record", "root-keys"), "none")], "define.schema",
    "Root keys of a wrong type are faulted like those of no form: nothing that hangs on them is asked or refused.", (VAL, "record/root-keys"), base=OPT1)
gov("signing-of-no-set-and-root-keys-of-no-form", [MAYBE, S(("record", "root-keys"), [RSA]), D(ALEX1)], "define.schema",
    "Both that decide are faulted: two faults, and nothing follows from either.", (PK, "record/root-keys"), (VAL, "record/signing"))

# -- several filers of one team (the Owner's word of 11 Dec 2026)
FILERS, HGRANTS = ("teams", "rust", "filers"), ("bots", "rust.helper", "grants")
FILES = {"act": "hail.file", "teams": ["rust"]}
TWOF = [S(FILERS, ["rust.planner", "rust.builder"]), A(BG, FILES)]
gov("two-filers-of-a-team", TWOF, "define.filer",
    "A team names two filers. Each is a bot of the team, holds hail.file for it and has a key of its own.")
gov("list-of-filers-empty", [S(FILERS, []), S(PG, [{"act": "hail.message", "to": ["rust.*"]}])], "define.filer",
    "A list of filers that names nobody. A team that has no filer writes no list.", ("h-record-filer", "teams/rust/filers"))
gov("filer-named-twice", [S(FILERS, ["rust.planner", "rust.planner"])], "define.filer", "The list names one bot twice.",
    ("h-record-filer", "teams/rust/filers"))
gov("filers-as-one-string", [S(FILERS, "rust.planner")], "define.schema",
    "The filers of a team are a list, where the team names one filer too. A string is of another type: one fault, and the bot that files is not "
    "faulted, for whom the team names is not known.", ("h-gov-value", "teams/rust/filers"))
gov("team-that-still-writes-filer", [S(("teams", "rust", "filer"), "rust.planner")], "define.schema",
    "The key filer is no key of a body any more. Beside the list it is faulted, and nothing else is.", ("h-gov-key", "teams/rust/filer"))
gov("filer-in-place-of-filers", [D(FILERS), S(("teams", "rust", "filer"), "rust.planner")], "define.filer",
    "The team writes the key filer and no list. The key is no key of a body, and the team names no filer: the bot that holds hail.file for it is "
    "no filer of it.", ("h-record-filer", "bots/rust.planner/grants/1/teams"), ("h-gov-key", "teams/rust/filer"))
gov("second-filer-of-another-team", [S(FILERS, ["rust.planner", "org.coordinator"])], "define.filer",
    "The second bot of the list is a bot of another team. Every filer of the list is a bot of the team.", ("h-record-filer", "teams/rust/filers"))
gov("first-filer-of-another-team", [S(FILERS, ["org.coordinator", "rust.planner"])], "define.filer", "The same, and that bot stands first.",
    ("h-record-filer", "teams/rust/filers"))
gov("second-filer-without-the-grant", [S(FILERS, ["rust.planner", "rust.builder"])], "define.filer",
    "The second bot of the list holds no hail.file. Every filer of the list holds it for the team.", ("h-record-filer", "teams/rust/filers"))
gov("second-filer-that-is-no-bot", [S(FILERS, ["rust.planner", "rust.ghost"])], "define.filer", "The list names a bot the record does not have.",
    ("h-record-filer", "teams/rust/filers"))
gov("bot-files-beside-two-filers", TWOF + [A(HGRANTS, FILES)], "define.filer",
    "A team names two filers, and a third bot of the team holds hail.file for it: no bot that the list does not name holds it.",
    ("h-record-filer", "bots/rust.helper/grants/2/teams"))
gov("second-filer-with-a-misspelt-act", [S(FILERS, ["rust.planner", "rust.builder"]), A(BG, {"act": "hail.fiel", "teams": ["rust"]})], "define.grants",
    "The act of the second filer's grant is not known: it may be hail.file, so the list is not faulted.",
    ("h-unknown-act", "bots/rust.builder/grants/2/act"))
gov("filer-with-a-misspelt-act-beside-a-filer-of-another-team",
    [S(FILERS, ["rust.planner", "rust.builder", "org.coordinator"]), A(BG, {"act": "hail.fiel", "teams": ["rust"]})], "define.filer",
    "What one filer holds is not known, and another bot of the list is of another team whatever the first holds: the list is faulted.",
    ("h-unknown-act", "bots/rust.builder/grants/2/act"), ("h-record-filer", "teams/rust/filers"))
gov("second-filer-without-a-key", [S(FILERS, ["rust.planner", "rust.helper"]), A(HGRANTS, FILES)], "define.keys",
    "Each filer of a team must sign, the second as the first: it has a signing key of its own.", ("h-gov-required", "bots/rust.helper/keys/signing"))
gov("second-filer-says-it-need-not-sign", [S(FILERS, ["rust.planner", "rust.helper"]), A(HGRANTS, FILES), S(("bots", "rust.helper", "keys"), {"signing": K(23)}),
                                           S(("bots", "rust.helper", "signing-required"), False)], "define.keys",
    "A filer must sign and does not say otherwise, the second as the first.", ("h-gov-value", "bots/rust.helper/signing-required"))
gov("optional-second-filer-without-a-key", [S(FILERS, ["rust.planner", "rust.helper"]), A(HGRANTS, FILES)], "define.keys",
    "Signing is optional and root keys are named: each filer answers with its own key for the bots it files for, the second as the first.",
    ("h-gov-required", "bots/rust.helper/keys/signing"), base=OPT1)
gov("optional-two-filers-with-their-keys", [S(FILERS, ["rust.planner", "rust.helper"]), A(HGRANTS, FILES), S(("bots", "rust.helper", "keys"), {"signing": K(23)})],
    "define.keys", "The same, and the second filer has its key.", base=OPT1)
gov("two-filers-without-root-keys", [S(FILERS, ["rust.planner", "rust.helper"]), A(HGRANTS, FILES)], "define.keys",
    "Optional signing and no root keys: the record holds no key at all, and nothing is asked of its filers yet, however many a team names.", base=OPT0)

# -- the cap for the file of every hail that is no GOVERNANCE hail (the Owner's word of 11 Dec 2026)
def sized(n, frm="person.morgan", to="rust.planner"):
    """A plain INFORMATION of exactly n bytes: its body is lines of x, none longer than 4,000 bytes."""
    def make(lines):
        return hail("INFORMATION", lines, frm=frm).replace("to: record", "to: " + to)
    fill, lines = n - len(make([]).encode("utf-8")), []
    assert fill >= 2, fill
    while fill > 4002:
        lines.append("x" * 4000)
        fill -= 4001
    lines.append("x" * (fill - 1))
    assert len(make(lines).encode("utf-8")) == n, n
    return make(lines)


case("plain-hail-file-at-the-cap", sized(65536), "limit.body-other", "An INFORMATION whose file holds 65,536 bytes: at the cap.")
case("plain-hail-file-one-byte-over", sized(65537), "limit.body-other",
     "The same with one byte more. The file of every hail that is no GOVERNANCE hail holds 65,536 bytes at most.", (("h-limit-exceeded", ""),))
case("plain-hail-of-a-bot-file-too-long", sized(70000, frm="rust.planner sess-alpha-01", to="org.coordinator"), "limit.body-other",
     "A bot's INFORMATION of 70,000 bytes.", (("h-limit-exceeded", ""),))

# -- the cap, round 2 (the first review's F1): when the limit of a file is asked, and where its fault stands (define.body-checked)
def sized2(n, marker="INFORMATION", frm="person.morgan", to="rust.planner", keys=(), body=True, re=None):
    """A hail of exactly n bytes. Its bytes are lines of a body, or, where it has none, header lines of keys that nobody knows."""
    def make(lines, pad=()):
        t = hail(marker, lines, frm=frm, keys=tuple(keys) + tuple(pad)).replace("to: record", "to: " + to)
        return t.replace("re: none", "re: " + re) if re else t
    if body:
        fill, lines = n - len(make([]).encode("utf-8")), []
        assert fill >= 2, fill
        while fill > 4002:
            lines.append("x" * 4000)
            fill -= 4001
        lines.append("x" * (fill - 1))
        text = make(lines)
    else:
        pad = []
        while len(make([], pad).encode("utf-8")) != n:
            left = n - len(make([], pad).encode("utf-8"))
            key = "pad-%03d" % (len(pad) + 1)
            room = left - len(key) - 3                                          # the key, a colon, a space, the line feed
            assert room >= 1, (left, room)
            take = min(room, 900)
            if 0 < room - take < 12:                                            # leave room for one more whole line
                take = room - 12
            pad.append((key, "x" * take))
        text = make([], pad)
    assert len(text.encode("utf-8")) == n, n
    return text


VERDICT_KEYS = (("verdict", "ready"), ("tier", "standard"))
case("plain-hail-without-a-body-at-the-cap", sized2(65536, body=False), "limit.body-other",
     "An INFORMATION with no line of a body; header lines of keys nobody knows bring its file to 65,536 bytes: at the cap.")
case("plain-hail-without-a-body-one-byte-over", sized2(65537, body=False), "limit.body-other",
     "The same with one byte more. The limit is of the file, and its fault stands at body, also on a hail that holds no line of a body.",
     (("h-limit-exceeded", ""),))
case("verdict-file-at-the-cap", sized2(65536, marker="VERDICT", frm="rust.planner sess-alpha-01", to="org.coordinator", keys=VERDICT_KEYS, re=REF_P),
     "limit.body-other", "A VERDICT whose file holds 65,536 bytes: at the cap.")
case("verdict-file-one-byte-over", sized2(65537, marker="VERDICT", frm="rust.planner sess-alpha-01", to="org.coordinator", keys=VERDICT_KEYS, re=REF_P),
     "limit.body-other", "The same with one byte more. The limit is of the file of every hail that is no GOVERNANCE hail, whatever its marker.",
     (("h-limit-exceeded", ""),))


def exact(n, marker, frm, to, last=(), fill="x"):
    """A plain hail of exactly n bytes: lines of a body made of one character, then the lines given."""
    def make(lines):
        return hail(marker, list(lines) + list(last), frm=frm).replace("to: record", "to: " + to)
    unit, left, lines = len(fill.encode("utf-8")), n - len(make([]).encode("utf-8")), []
    while left > 4003:                                                          # a whole line: 4,000 bytes and its line feed
        lines.append(fill * (4000 // unit))
        left -= 4001
    lines.append(fill * ((left - 1) // unit) + "x" * ((left - 1) % unit))       # the last line, with its line feed
    out = make(lines)
    assert len(out.encode("utf-8")) == n and left >= 2, (len(out.encode("utf-8")), n, left)
    return out


E_ACUTE = "\u00e9"                                                           # one character, two bytes
case("plain-hail-of-two-byte-characters-at-the-cap", exact(65536, "INFORMATION", "person.morgan", "rust.planner", fill=E_ACUTE), "limit.body-other",
     "An INFORMATION whose file holds 65,536 bytes and far fewer characters: its body is of a character of two bytes. The limit counts "
     "bytes: it is at the cap.")
case("plain-hail-of-two-byte-characters-one-byte-over", exact(65537, "INFORMATION", "person.morgan", "rust.planner", fill=E_ACUTE), "limit.body-other",
     "The same with one byte more: 65,537 bytes, and fewer than 33,000 characters. A reader that counts characters lets it pass.",
     (("h-limit-exceeded", ""),))
case("request-file-at-the-cap", exact(65536, "REQUEST", "rust.planner sess-alpha-01", "bob.pm", last=["ask: Build lane 4."]), "limit.body-other",
     "A REQUEST whose file holds 65,536 bytes: at the cap. The limit is of every marker but GOVERNANCE.")
case("request-file-one-byte-over", exact(65537, "REQUEST", "rust.planner sess-alpha-01", "bob.pm", last=["ask: Build lane 4."]), "limit.body-other",
     "The same with one byte more.", (("h-limit-exceeded", ""),))
case("governance-file-too-long-of-an-unknown-rules-version",
     hail("GOVERNANCE", [l.replace("rules-version = 1", "rules-version = 2") for l in emit(ORG)] + ["# " + "x" * 4000] * 66), "define.rules-version",
     "A governing hail of more than 262,144 bytes whose first lines state a rules-version this reader holds no file for. It is not judged, "
     "and no rule of a rules file is applied to it: the limit of its file is a rule of this file, and is not asked (define.body-checked).",
     unjudged=[("h-rules-version-unknown", "header marker")])
assert sum("rules-version = 1" in l for l in emit(ORG)) == 1
case("plain-hail-over-the-cap-that-the-envelope-refuses", sized2(65537, frm="person.morgan badsess"), "define.address",
     "An INFORMATION of 65,537 bytes whose from line gives a person a session. The envelope refuses it, and that is its one fault: the limit "
     "of a file is asked where the reading of the hail gives no fault and no notice.",
     (("h-address-form", "header from"),), reports=("vocabulary-not-checked",))
case("plain-hail-over-the-cap-that-the-vocabulary-refuses", sized2(65537, keys=(("verdict", "ready"),)), "define.allowed",
     "An INFORMATION of 65,537 bytes that carries the key verdict, which its marker does not allow. The vocabulary refuses it, and that is its "
     "one fault: the limit of the file is not asked.", (("h-key-not-allowed", "header verdict"),))
case("plain-hail-over-the-cap-with-a-key-it-must-know", sized2(65537, keys=(("must-foo", "bar"),)), "limit.body-other",
     "An INFORMATION of 65,537 bytes that carries a key beginning with must- which this file does not know. That is a cause and no fault: the "
     "limit is asked, the file is refused, and the cause stands beside the fault.",
     (("h-limit-exceeded", ""),), unjudged=[("h-must-unknown", "header must-foo")])
gov("bot-key-that-takes-the-namespace-of-decisions", [S(("bots", "rust.planner", "keys"), {"signing": K(5), "namespaces": ["hail-decision"]})], "define.schema",
    "A bot's key takes the namespace hail and no other (set.bot-namespace). So no filer has a key that takes another namespace: the first "
    "review asked what such a second filer would count for.", (GV, "bots/rust.planner/keys/namespaces"))

# -- stores of attachments
MEDIA, VOICE = "https://forge.example.org/example/media.git", "git@files.example.org:example/voice.git"
ST1 = S(("attachments",), {"media": MEDIA})
gov("attachments-one-store", [ST1], "define.attachments", "An organisation's record lists one store of attachments beside its repositories.")
gov("attachments-two-stores", [S(("attachments",), {"media": MEDIA, "voice": VOICE})], "define.attachments",
    "Two stores, each of its own origin.")
gov("attachments-in-a-personal-record", [ST1], "define.attachments", "A personal record that names no root keys lists a store.", base=PERSONAL)
gov("attachments-in-a-channel", [ST1], "define.attachments", "A channel lists a store.", base=CHANNEL)
gov("two-stores-one-origin", [S(("attachments",), {"media": MEDIA, "media-2": "git@forge.example.org:example/media"})], "define.origins",
    "Two short names of the table of attachments name one origin: the fault stands at the later one.", (VAL, "attachments/media-2"))
gov("three-stores-one-origin", [S(("attachments",), {"m3": "ssh://git@forge.example.org:2222/example/media", "media": MEDIA,
                                                      "m2": "git@forge.example.org:example/media"})], "define.origins",
    "Three short names of one origin: a fault at each after the first, in the order of their bytes.", (VAL, "attachments/m3"), (VAL, "attachments/media"))
gov("store-with-the-origin-of-a-repository", [S(("attachments",), {"media": "git@forge.example.org:example/org.git"})], "define.origins",
    "A store at the origin of a repository of the record, written in another form.", (VAL, "attachments/media"))
gov("store-with-the-origin-of-a-repository-host-in-upper-case", [S(("attachments",), {"media": "https://FORGE.example.org/example/rust"})],
    "define.origins", "The host's case is no part of the origin.", (VAL, "attachments/media"))
gov("store-named-as-a-repository", [S(("attachments",), {"org": MEDIA})], "define.origins",
    "One short name in both tables, with two origins.", (VAL, "attachments/org"))
gov("store-named-as-a-repository-and-of-its-origin", [S(("attachments",), {"org": "https://forge.example.org/example/org"})], "define.origins",
    "One short name and one origin in both tables: one fault.", (VAL, "attachments/org"))
gov("store-named-as-a-repository-of-no-url", [S(("repositories", "org"), "nowhere"), S(("attachments",), {"org": MEDIA})], "define.urls",
    "The repository is faulted and so not known: the store is not held against it.", (UF, "repositories/org"))
gov("store-named-asset", [S(("attachments",), {"asset": MEDIA})], "define.names", "The word asset is reserved: no store bears it.",
    (NR, "attachments/asset"))
gov("repository-named-asset", [S(("repositories", "asset"), "https://forge.example.org/example/asset")], "define.names",
    "No repository bears it either.", (NR, "repositories/asset"))
gov("store-named-asset-with-the-origin-of-a-repository", [S(("attachments",), {"asset": "https://forge.example.org/example/org"})], "define.names",
    "A name that is faulted leaves the entry not known: its origin is held against nothing.", (NR, "attachments/asset"))
gov("store-of-no-url", [S(("attachments",), {"media": "media"})], "define.urls", "A store is named by a URL of one of the three forms.",
    (UF, "attachments/media"))
gov("store-name-of-no-form", [S(("attachments",), {"Media": MEDIA})], "define.names", "A short name in upper case.", (VAL, "attachments/Media"))
gov("store-that-is-a-table", [S(("attachments",), {"media": {"url": MEDIA}})], "define.schema", "A store is one URL, no table.", (VAL, "attachments/media"))
gov("place-of-a-store", [ST1, S(("teams", "rust", "places"), ["rust", "media"])], "define.schema",
    "A store is no repository: no team has it as a place.", (VAL, "teams/rust/places"))
gov("destination-of-a-store", [ST1, S(("teams", "rust", "public-destinations"), ["media"])], "define.urls",
    "A public destination is a repository of the record or a URL: the short name of a store is neither.", (VAL, "teams/rust/public-destinations"))
gov("skill-in-a-store", [ST1, S(("kinds", "planner", "skills"), [{"repo": "media", "path": "skills/review"}])], "define.skills",
    "A skill lies in a repository of the record, not in a store.", (VAL, "kinds/planner/skills"))
gov("critical-path-in-a-store", [ST1, S(("teams", "rust", "critical-paths"), [{"repo": "media", "path": "src/**"}])], "define.paths",
    "A critical path names a repository of the record, not a store.", (VAL, "teams/rust/critical-paths"))

# ---------------------------------------------------------------------------------------------
# Roster cases of this stage that no case here carries
# ---------------------------------------------------------------------------------------------
LATER = {"syntax/041": (3, "Whether a pattern matches an address is asked where a grant is used: the rules of who may hail whom.")}


def q(s):
    return json.dumps(s, ensure_ascii=False)


# -- identities in every kind of record
IDS = [S(("people", "ana", "identities"), ["forge:ana"]), S(("people", "bob", "identities"), ["forge:bob", "bob@mail.example.org"]),
       S(("bots", "rust.planner", "identities"), ["forge:example-planner"])]
gov("channel-identities", IDS, "define.identities",
    "A channel with optional signing and no root keys lists an identity for its host, two for a member and one for the member's bot. An identity "
    "is no key: it stands where the record names no root keys, and in every kind of record.", base=CHANNEL)
gov("personal-identities", [S(("people", "morgan", "identities"), ["forge:morgan"]), S(("bots", "morgan.helper", "identities"), ["forge:morgan-helper"])],
    "define.identities", "A personal record lists an identity for its owner and one for the owner's bot.", base=PERSONAL)
gov("channel-identity-on-two-people", IDS + [S(("people", "carol", "identities"), ["forge:ana"])], "define.identities",
    "The host's identity stands on a collaborator too: in a channel, as in an organisation's record, one identity is of one holder.",
    (DUP, "people/carol/identities"), base=CHANNEL)
gov("channel-identity-of-a-person-on-their-bot", [S(("people", "bob", "identities"), ["forge:bob"]), S(("bots", "rust.planner", "identities"), ["forge:bob"])],
    "define.identities", "A member's identity stands on the member's own bot too. That the bot answers to the member makes them no one holder.",
    (DUP, "people/bob/identities"), base=CHANNEL)
gov("channel-identity-retired-and-in-use", [S(("people", "carol", "identities"), ["forge:carol"]),
                                            S(("retired-identities",), {"forge:carol": {"person": "person.carol"}})], "define.identities",
    "A collaborator's identity stands in the table of retired identities and on the collaborator.", (LIVE, "people/carol/identities"), base=CHANNEL)
gov("personal-identity-of-the-owner-on-the-bot", [S(("people", "morgan", "identities"), ["forge:morgan"]),
                                                  S(("bots", "morgan.helper", "identities"), ["forge:morgan"])], "define.identities",
    "In a personal record the owner's identity stands on the owner's bot too.", (DUP, "people/morgan/identities"), base=PERSONAL)
gov("channel-identities-as-a-word", [S(("people", "bob", "identities"), "forge:bob")], "define.schema",
    "The identities of a member of a channel are a word and no list: the key may stand there, so it is held to its type and is not refused as a "
    "key of another kind of record.", (VAL, "people/bob/identities"), base=CHANNEL)
gov("personal-identity-empty", [S(("bots", "morgan.helper", "identities"), [""])], "define.schema",
    "An identity of a bot of a personal record is the empty string.", (VAL, "bots/morgan.helper/identities"), base=PERSONAL)
gov("kind-of-no-set-and-one-identity-on-two-people", [S(("record", "kind"), "bogus"), S(("people", "alex", "identities"), ["morgan@forge.example.org"])],
    "define.identities",
    "The kind of the record is faulted. Identities stand in every kind, so the kind decides nothing of them: that one identity is on two people is "
    "a fault whatever the kind is.", (DUP, "people/morgan/identities"), (VAL, "record/kind"))


# ---------------------------------------------------------------------------------------------
# Rules 2: a bot that is no principal may be granted hail.owner. The reader of each case holds rules-2.toml too (rules-held).
# ---------------------------------------------------------------------------------------------
V2 = S(("record", "rules-version"), 2)


def rules2(name, muts, rule, about, *faults, base=ORG):
    """A case of rules 2: a GOVERNANCE that states rules-version 2."""
    gov(name, [V2] + muts, rule, about, *faults, base=base, held=2)


rules2("rules-2-hail-owner-on-a-builder", [A(BG, {"act": "hail.owner"})], "define.grants",
       "Under rules-version 2 a grant of hail.owner stands in the entry of a bot that is no principal. It holds no key.")
rules2("rules-2-hail-owner-on-a-builder-until-a-matter", [A(BG, {"act": "hail.owner", "until": REF_P})], "define.grants",
       "The same grant may end with a matter: it carries until.")
rules2("rules-2-hail-owner-on-a-builder-earned", [A(BG, {"act": "hail.owner", "earned": "Three lanes delivered."})], "define.grants",
       "The same grant may say how it was earned. No tool reads it.")
gov("rules-2-hail-owner-grant-under-rules-version-1", [A(BG, {"act": "hail.owner", "until": REF_P, "earned": "Three lanes delivered."})],
    "define.holders", "A reader that holds rules-2.toml reads a GOVERNANCE that states rules-version 1 under rules-1.toml: there the grant "
    "of hail.owner is refused as before, and its other keys are held to no form.", (RA, "bots/rust.builder/grants/2/act"), held=2)
rules2("rules-2-hail-owner-grant-to-the-word-owner", [A(BG, {"act": "hail.owner", "to": ["owner"]})], "define.grants",
       "A grant of hail.owner holds no to: not even the word owner.", (NAK, "bots/rust.builder/grants/2/to"))
rules2("rules-2-hail-owner-grant-to-a-pattern", [A(BG, {"act": "hail.owner", "to": ["rust.*"]})], "define.grants",
       "A grant of hail.owner holds no to: not a pattern of addresses.", (NAK, "bots/rust.builder/grants/2/to"))
rules2("rules-2-hail-owner-on-a-person", [A(AG, {"act": "hail.owner"})], "define.holders",
       "The grant stands in the entry of a bot alone: on a person it is refused.", (RA, "people/alex/grants/2/act"))
rules2("rules-2-hail-owner-on-a-bot-of-a-personal-record", [S(("bots", "morgan.helper", "grants"), [{"act": "hail.owner"}])], "define.grants",
       "In a personal record the grant stands. It gives nothing more: every bot of such a record holds hail.owner by rule.", base=PERSONAL)
rules2("rules-2-hail-owner-on-a-bot-of-a-channel", [S(("bots", "rust.planner", "grants"), [{"act": "hail.owner"}])], "define.grants",
       "In a channel the grant stands. It gives nothing: nobody of a channel holds hail.owner.", base=CHANNEL)


def write(ledger_path):
    led = tomllib.loads(pathlib.Path(ledger_path).read_text(encoding="utf-8"))
    stage2 = {c["case"]: c for c in led["case"] if led["home"][c["home"]]["kind"] == "rewrite" and led["home"][c["home"]].get("stage") == 2}

    def full(short):
        hits = [n for n in stage2 if n.startswith(short + "-")]
        assert len(hits) == 1, (short, hits)
        return hits[0]
    if OUT.exists():
        shutil.rmtree(OUT)
    for c in CASES:
        d = OUT / c["name"]
        d.mkdir(parents=True)
        (d / "input.hail").write_bytes(c["data"])
        lines = ["rule = %s" % q(c["rule"]), 'checks = ["envelope", "vocabulary", "body"]', "about = %s" % q(c["about"])]
        if c["carries"]:
            lines.append("carries = [%s]" % ", ".join(q(full(x)) for x in c["carries"]))
        if c["changed"]:
            lines.append("changed = %s" % q("; ".join("%s: %s" % kv for kv in c["changed"].items()) if isinstance(c["changed"], dict) else c["changed"]))
        lines += ["rules-held = %d" % c["held"]] if c["held"] else []      # the newest rules file the reader of the case holds
        (d / "case.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        e = ["format = 3", "verdict = %s" % q(c["verdict"]), "fault-count = %d" % len(c["faults"]),
             "file-sha256 = %s" % q(hashlib.sha256(c["data"]).hexdigest()), "reports = [%s]" % ", ".join(q(x) for x in c["reports"])]
        for code, loc in c["faults"]:
            e += ["", "[[faults]]", "code = %s" % q(code), "location = %s" % q(loc)]
        for code, loc in c["unjudged"]:
            e += ["", "[[not-judged]]", "code = %s" % q(code), "location = %s" % q(loc)]
        (d / "expect.toml").write_text("\n".join(e) + "\n", encoding="utf-8")
    rows = ["# The roster cases sorted to stage 2, and the case of hail/2 that carries each. Written by make_body_cases.py.",
            'source = "sealanes-tests at %s"' % led["meta"]["commit"][:7], ""]
    done = {full(k): v for k, v in LEDGER.items()}
    later = {full(k): v for k, v in LATER.items()}
    missing = sorted(set(stage2) - set(done) - set(later))
    for name in sorted(stage2):
        if name in missing:
            continue
        rows += ["[case.%s]" % q(name), "manifest-sha256 = %s" % q(stage2[name]["manifest-sha256"]), "roster = %s" % q(stage2[name]["expected"])]
        if name in done:
            rows += ["status = \"carried\"", "to = [%s]" % ", ".join(q(x) for x in sorted(set(done[name]["to"])))]
            if done[name]["changed"]:
                rows.append("changed = %s" % q(done[name]["changed"]))
        else:
            rows += ["status = \"later\"", "stage = %d" % later[name][0], "why = %s" % q(later[name][1])]
        rows.append("")
    (SUITE / "ledger" / "sealanes-1-stage-2-cases.toml").write_text("\n".join(rows), encoding="utf-8")
    print("cases written: %d (pass %d, refuse %d, not judged %d)" % (
        len(CASES), sum(c["verdict"] == "pass" for c in CASES), sum(c["verdict"] == "refuse" for c in CASES),
        sum(c["verdict"] == "not-judged" for c in CASES)))
    print("roster cases of stage 2: %d; carried %d; later %d; without a row %d %s" % (len(stage2), len(done), len(later), len(missing), missing[:40]))


if __name__ == "__main__":
    write(sys.argv[1] if sys.argv[1:] else SUITE / "ledger" / "sealanes-1-cases.toml")
