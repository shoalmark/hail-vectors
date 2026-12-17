"""Writes the cases of hail-2/envelope and the ledger of the hail/1 cases they carry.

Every expected result below is written by hand from the contract (hail: spec/envelope.toml).
No expected result is taken from a reader's output. The only computed value is the SHA-256 of
each input file.

Run from the suite folder:  python3 -I tools/make_cases.py
"""
import hashlib
import json
import pathlib
import shutil

SUITE = pathlib.Path(__file__).resolve().parent.parent
OUT = SUITE / "envelope"

H = "hail/2-draft"
REF_P = "20261209T1010Z-person.bob-p5q6r7 " + "5" * 64
REF_Q = "20261209T1000Z-person.alice-a1b2c3 " + "0" * 64
REF_M = "20261209T1005Z-person.alice-k2m3n4 " + "2" * 64
COMMIT, COMMIT2, SHA = "950a7d8b4f3a6aa38cf0ef0685f88814a42701f5", "1" * 40, "6" * 64
FILE = "workbook:scripts/board.py@%s sha256 %s" % (COMMIT, SHA)
SIG = ["-----BEGIN SSH SIGNATURE-----", "U1NIU0lHAAAAAQAAADMAAAALc3NoLWVkMjU1MTkAAAAgRXhhbXBsZQ==",
       "-----END SSH SIGNATURE-----"]
CITE = "Please check PR #9 and Issue #8 against the hook in [src#1]."
ASK = "Confirm whether the probe cap matches your workbook config."
KEYS = "0123456789abcdefghjkmnpqrstvwxyz"


def frame(id="20261209T1100Z-rust.planner-s8t9v2", frm="rust.planner sess-alpha-01", to="bob.pm",
          re=("none",), marker="REQUEST", at="2026-12-09T11:00:00Z", after=(REF_P,), matter=REF_M,
          vocab=(("sample", "one"),), sources=(FILE,), body=(CITE,), ask=ASK, sigs=1, first=H, end=None,
          head=None, count=None):
    """One hail file as text. head replaces the header lines from id to the last vocabulary line."""
    lines = [first]
    if head is None:
        lines += ["id: " + id, "from: " + frm, "to: " + to] + ["re: " + x for x in re]
        lines += ["marker: " + marker, "written-at: " + at] + ["after: " + x for x in after]
        if matter:
            lines.append("matter: " + matter)
        lines += ["%s: %s" % kv for kv in vocab]
    else:
        lines += list(head)
    lines.append("sources: %s" % (len(sources) if count is None else count))
    lines += ["[src#%d] %s" % (i, s) for i, s in enumerate(sources, 1)]
    lines += list(body)
    if ask is not None:
        lines.append("ask: " + ask)
    lines.append(end or "end " + first)
    for _ in range(sigs):
        lines += SIG
    return "\n".join(lines) + "\n"


def plain(**kw):
    """A plain INFORMATION from a person: no matter, no key, no source, no ask, no signature."""
    base = dict(id="20261209T0900Z-person.morgan-a2b3c4", frm="person.morgan", to="rust.planner",
                marker="INFORMATION", at="2026-12-09T09:00:00Z", matter=None, vocab=(), sources=(),
                body=("The lane is open.",), ask=None, sigs=0)
    base.update(kw)
    return frame(**base)


A, B = frame(), plain()
A_HEAD = A.split("\n")[1:10]            # the nine header lines of A before its sources line
CASES, LEDGER = [], {}


def case(name, data, rule, about, verdict="pass", faults=(), unjudged=(), reports=(), carries=(), changed=None, rules1=()):
    """rules1: for a file the envelope passes, the faults the rules of one hail of rules-version 1 give it."""
    assert not rules1 or verdict == "pass", name
    if isinstance(data, str):
        data = data.encode("utf-8")
    assert verdict == ("refuse" if faults else ("not-judged" if unjudged else "pass")), name
    assert name not in [c["name"] for c in CASES], name
    CASES.append(dict(name=name, data=data, rule=rule, about=about, verdict=verdict, faults=list(faults),
                      unjudged=list(unjudged), reports=list(reports), carries=list(carries), changed=changed, rules1=list(rules1)))
    for old in carries:
        LEDGER.setdefault(old, {"status": "carried", "to": []})["to"].append("envelope/" + name)
        if changed:
            LEDGER[old]["changed"] = changed


def refuse(name, data, rule, about, *faults, **kw):
    case(name, data, rule, about, verdict="refuse", faults=faults, **kw)


HEAD = "header "
NOT_READ = ["frame-not-checked"]
MSG = "hail/1 read a hail out of a message and rebuilt its canonical form first; a hail/2 file is canonical as filed and holds nothing else."

# ---------------------------------------------------------------------------------------------
# What passes
# ---------------------------------------------------------------------------------------------
case("plain-request", A, "form.plain", "A request with one source, one key, an ask and one signature block.",
     carries=["c06-request", "edition-3/sources-one"])
case("plain-information", B, "form.plain", "The least a hail holds: the required keys, sources: 0, one body line.",
     carries=["c01-information", "edition-3/sources-zero"])
case("hash-of-whole-file", A, "define.whole-file-hash", "The expected hash is over every byte of the file, the signature block included; a hash of the frame alone differs.")
case("signature-two-blocks", frame(sigs=2), "block.signature", "Two signature blocks follow the frame.",
     carries=["signature-second-block"], changed="hail/2 takes several blocks: a proof of possession, or several signers.")
case("body-empty", plain(body=()), "define.body", "No body line at all.", carries=["edition-3/request-no-source-or-subject"])
case("body-many-lines", plain(body=["Line %d." % i for i in range(1, 13)]), "define.body", "Twelve body lines: a body has no budget of lines.",
     carries=["body-five-lines", "body-six-lines", "edition-3/body-six-lines"], changed="The third edition already took the budget of five lines away.")
case("sources-nine", frame(sources=[FILE] * 9, body=["See " + " ".join("[src#%d]" % i for i in range(1, 10)) + "."]),
     "slot.sources", "Nine sources, each cited.", carries=["edition-3/sources-nine"])
case("sources-ask-citation", frame(body=["Please check the hook."], ask="Confirm against [src#1]."), "define.citation",
     "The one citation stands in the ask.", carries=["edition-3/sources-ask-citation"])
EVERY = ["workbook@" + COMMIT, "workbook@%s..%s" % (COMMIT2, COMMIT), "workbook:scripts/board.py@%s..%s" % (COMMIT2, COMMIT),
         FILE, "workbook:scripts/board.py@%s:2-3" % COMMIT, "workbook:scripts/board.py@%s:2-3 key" % COMMIT,
         "hail:" + REF_P, "asset:media:charts/q3.png sha256 " + SHA]
case("source-every-form", frame(sources=EVERY, body=["See " + " ".join("[src#%d]" % i for i in range(1, 9)) + "."]),
     "define.source-value", "One source of each of the eight forms.")
ASSET = "asset:media:charts/q3.png"
case("source-asset", frame(sources=[ASSET + " sha256 " + SHA]), "define.source-value",
     "A file of a store of attachments: the word asset, the short name of the store, the path, and the sha256 of the bytes. No commit.")
case("source-asset-of-any-kind", frame(sources=["asset:voice-notes:2026/12/.drafts/call..1.m4a sha256 " + SHA, "asset:m:a sha256 " + SHA],
                                        body=["See [src#1] and [src#2]."]), "define.source-value",
     "The envelope asks nothing of what a file is: a recording in a folder whose name begins with a full stop, and a file without an ending.")
case("source-asset-beside-a-file-of-the-same-name", frame(sources=[ASSET + " sha256 " + SHA, "media:charts/q3.png@%s sha256 %s" % (COMMIT, SHA)],
                                                           body=["See [src#1] and [src#2]."]), "define.source-value",
     "A store and a repository of one short name, and one path in both: the form says which is meant, and no value is of both forms.")
case("source-repository-whose-name-begins-with-asset", frame(sources=["assets:scripts/board.py@%s sha256 %s" % (COMMIT, SHA), "asset-1@" + COMMIT],
                                                              body=["See [src#1] and [src#2]."]), "define.source-value",
     "The word asset alone is reserved: a repository may be called assets or asset-1.")
case("source-prose-ids-in-body", frame(body=["Run 950a7d8 on branch lane/hail-next is in [src#1]."]), "define.citation",
     "A short commit id and a branch name in the body are prose, not sources.", carries=["edition-3/source-id-in-body"])
case("citation-prose-number-signs", plain(body=["Issue #8, PR #9 and #1 are not citations."]), "define.citation",
     "A number sign in prose is no citation.")
case("re-two-references", frame(re=[REF_P, REF_Q]), "define.none", "Two references in re, one a line.",
     carries=["re-two-ids"], changed="hail/2 writes one reference on each line; hail/1 joined ids by comma and space.")
case("after-two-references", frame(after=[REF_P, REF_Q]), "define.none", "Two references in after, one a line.")
MANY = ["20261209T1010Z-person.bob-p5q6%s%s %s" % (KEYS[i // 32], KEYS[i % 32], "5" * 64) for i in range(65)]
case("after-sixty-four", frame(after=MANY[:64]), "limit.after", "Sixty-four lines of after: the limit itself.")
case("to-two-addresses", frame(to="bob.pm sess-beta-02, person.alice"), "define.address",
     "A bot with its session and a person, separated by comma and space.", carries=["to-with-session"])
case("to-keyword", frame(to="owner"), "define.address", "One keyword alone in to. What the word means is the vocabulary's.")
case("key-unknown-skipped", frame(vocab=[("sample", "one"), ("other", "two")]), "define.unknown-key",
     "Two keys this file does not define: a reader skips them.", carries=["header-unknown-key", "header-unknown-key-on-information"])
case("key-unknown-repeated-adjoining", frame(vocab=[("sample", "one"), ("sample", "two")]), "define.repeat",
     "An unknown key on two lines that follow one another.")
case("value-with-parentheses", frame(vocab=[("sample", "text (with parentheses) inside.")]), "define.header",
     "Parentheses are text of the value; hail/2 has no remark.", carries=["header-parentheses-inside-why"])
for name, at, old in (("time-offset-colon", "2026-12-09T12:00:00+01:00", ["edition-3/time-colon"]),
                      ("time-offset-compact", "2026-12-09T12:00:00+0100", ["edition-3/time-compact", "time-offset-without-colon"]),
                      ("time-offset-last-minute", "2026-12-10T10:59:00+23:59", ["time-offset-last-minute-of-a-day"])):
    case(name, frame(at=at), "define.time", "written-at with the offset %s." % at[19:], carries=old)
LEDGER["edition-3/time-z"] = {"status": "carried", "to": ["envelope/plain-request"]}
LEDGER["time-with-z"] = {"status": "carried", "to": ["envelope/plain-request"],
                         "changed": "Z is a permitted zone since the third edition."}
case("id-minute-differs", frame(id="20280229T1100Z-rust.planner-s8t9v2", at="2028-02-29T11:01:00Z"), "define.id",
     "The id's minute, on a leap day, differs from the minute of written-at: both are real, and nothing compares them.",
     carries=["time-id-minute-differs", "id-stamp-valid-minute-differs"])
case("body-near-misses", frame(body=[CITE, "end hail/1x", "hail/", "Hail/2", "-----BEGIN SSH SIGNATURE----- follows"]),
     "define.body", "Four lines that only look like a frame line or an armor line are body text.",
     carries=["body-near-end-hail-1x", "body-near-hail-slash", "body-near-hail-upper-case", "body-near-armor-more-text"])
case("body-direction-marks", frame(body=[CITE, "Marks \u061c, \u200e and \u200f are text."]), "charset.frame-text",
     "U+061C, U+200E and U+200F are not barred.",
     carries=["body-arabic-letter-mark", "body-left-to-right-mark", "body-right-to-left-mark"])
case("body-non-ascii", frame(body=[CITE, "An em dash \u2014 and caf\u00e9, already in NFC."]), "define.canonical",
     "Text other than ASCII, filed in NFC.", carries=["canonical-non-ascii-body"],
     changed="hail/1 composed the text while reading; a hail/2 file is filed in NFC.")
case("body-unassigned-in-unicode-13", frame(body=[CITE, "A code point Unicode 13.0.0 does not know: \U0001fae0."]),
     "define.canonical", "U+1FAE0 is unassigned in Unicode 13.0.0 and passes through unchanged.")
case("body-line-like-a-key", frame(body=[CITE, "note: the forge is down", "model: m1 high"]), "define.header",
     "After the sources line, a line of the form key: value is body text.",
     carries=["header-body-line-like-a-key", "header-model-after-pointer"])
case("matter-other-record", frame(matter="9" * 64 + "/" + REF_M), "slot.matter", "A matter of another record: the form alone is read here.")
case("marker-unknown-word", plain(marker="NUDGE"), "slot.marker", "A marker in upper case that no file defines yet has the form of a marker.",
     carries=["marker-unknown"])
LONGER = "hail/2 takes a line of 16,384 bytes, so that a longer key of a later rules-version fits on one line; hail/1 took 4,096."
case("limit-line-4096", frame(body=["x" * 4096, CITE]), "limit.line", "A line of 4,096 bytes, the limit of hail/1.", carries=["limit-line-at"])
case("limit-line-4097", frame(body=["x" * 4097, CITE]), "limit.line", "A line of 4,097 bytes, one more than hail/1 took.",
     carries=["limit-line-over"], changed=LONGER)
case("limit-line-at", frame(body=["x" * 16384, CITE]), "limit.line", "A line of 16,384 bytes: the limit itself.")
PQ = ["-----BEGIN PQ SIGNATURE-----", SIG[1], "-----END PQ SIGNATURE-----"]
ML = ["-----BEGIN ML DSA 87 SIGNATURE-----", SIG[1], "-----END ML DSA 87 SIGNATURE-----"]


def block(*lines):
    return "".join(x + "\n" for x in lines)


SL = "h-signature-label"
case("signature-another-label", B + block(*PQ), "block.signature", "A complete signature block of another label: the envelope takes any label.",
     rules1=[(SL, "signature 1")])
case("signature-two-labels", A + block(*ML), "block.signature", "A block of the label SSH, then one of a label of three words.",
     rules1=[(SL, "signature 2")])
case("signature-label-ends-in-the-word", B + block("-----BEGIN SSH SIGNATURE SIGNATURE-----", SIG[1], "-----END SSH SIGNATURE SIGNATURE-----"),
     "pattern.signature-label", "The label is SSH SIGNATURE: all that stands between the two fixed parts of the line.",
     rules1=[(SL, "signature 1")])
case("limit-name-at", frame(to="a" * 48 + ".pm"), "limit.name", "A name of 48 bytes.")
case("limit-session-at", frame(frm="rust.planner " + "s" * 64), "limit.session", "A session of 64 bytes.")

# ---------------------------------------------------------------------------------------------
# Bytes
# ---------------------------------------------------------------------------------------------
refuse("encoding-not-utf8", A.encode().replace(b"Please", b"Ple\xffase"), "define.utf8", "A byte that is not UTF-8.",
       ("h-encoding", "file"), reports=["file-not-checked"], carries=["canonical-not-utf8"])
CONTROL = [("tab", "\t", ["control-tab"]), ("escape", "\x1b", ["control-escape"]), ("nul", "\x00", ["control-nul"]),
           ("del", "\x7f", ["control-del"]), ("c1-0085", "\x85", ["control-c1-0085"]), ("cr-in-body", "\r", ["control-cr-in-body"])]
CONTROL += [("direction-%04x" % c, chr(c), ["control-direction-%04x" % c]) for c in (0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069)]
CONTROL += [("line-separator-2028", "\u2028", []), ("paragraph-separator-2029", "\u2029", []), ("feff-in-body", "\ufeff", [])]
for name, ch, old in CONTROL:
    refuse("control-" + name, frame(body=["Please check" + ch + "the hook in [src#1]."]), "charset.frame-text",
           "U+%04X inside a body line." % ord(ch), ("h-control-character", "body line 1"), carries=old)
refuse("control-cr-at-line-end", frame(body=[CITE + "\r\r"]), "charset.frame-text", "Two carriage returns before the line feed of a body line.",
       ("h-control-character", "body line 1"), carries=["control-cr-at-line-end"])
refuse("control-cr-in-header", frame(vocab=[("sample", "o\rne")]), "charset.frame-text", "A carriage return inside a header value.",
       ("h-control-character", HEAD + "sample"), carries=["control-cr-in-header"])
refuse("control-crlf-line-ends", A.replace("\n", "\r\n"), "charset.frame-text", "Every line ends in carriage return and line feed.",
       ("h-control-character", "frame"), ("h-frame", "frame"), reports=NOT_READ, carries=["canonical-crlf"], changed=MSG)
refuse("control-bom-at-start", "\ufeff" + A, "charset.frame-text", "A byte order mark before the first line.",
       ("h-control-character", "frame"), ("h-frame", "frame"), reports=NOT_READ)
refuse("control-in-signature-block", A.replace("U1NIU0lH", "U1NI\tU0lH"), "charset.frame-text", "A tab inside a line of the signature block.",
       ("h-control-character", "signature 1"), ("h-signature-block", "signature 1"), carries=["control-in-signature-block"])
refuse("control-tab-in-ask", frame(ask="Confirm\tthe cap."), "charset.frame-text", "A tab inside the ask.", ("h-control-character", "ask"))
refuse("canonical-trailing-space", frame(body=[CITE + " "]), "define.canonical", "A body line that ends in a space.",
       ("h-canonical", "body line 1"), carries=["canonical-trailing-spaces"], changed=MSG)
refuse("canonical-trailing-space-in-header", frame(vocab=[("sample", "one ")]), "define.canonical", "A header value that ends in a space.",
       ("h-canonical", HEAD + "sample"))
refuse("canonical-not-nfc-in-body", frame(body=[CITE, "cafe\u0301"]), "define.canonical", "An e with a combining acute, not composed.",
       ("h-canonical", "body line 2"))
refuse("canonical-not-nfc-in-header", frame(vocab=[("sample", "a\u0387b")]), "define.canonical", "U+0387, which NFC maps to U+00B7, in a header value.",
       ("h-canonical", HEAD + "sample"), carries=["canonical-nfc-middle-dot"], changed=MSG)
refuse("canonical-not-nfc-in-marker", plain(marker="BAC\u212a"), "define.canonical", "A marker ending in U+212A KELVIN SIGN, which NFC maps to K.",
       ("h-canonical", HEAD + "marker"), ("h-marker", HEAD + "marker"), carries=["canonical-nfc-kelvin-sign"], changed=MSG)
refuse("canonical-no-final-line-feed", A[:-1], "define.canonical", "The last line of the file has no line feed.", ("h-canonical", "file"))
refuse("canonical-first-line-trailing-space", A.replace(H + "\n", H + " \n", 1), "define.canonical", "A space after the first line.",
       ("h-canonical", "frame"), ("h-frame", "frame"), reports=NOT_READ)

# ---------------------------------------------------------------------------------------------
# The file and its first line
# ---------------------------------------------------------------------------------------------
refuse("frame-leading-text", "Hello,\n" + A, "define.first-line", "A greeting before the frame.", ("h-frame", "frame"),
       reports=NOT_READ, carries=["frame-in-wrapper"], changed=MSG)
refuse("frame-no-closing-line", "\n".join(A.split("\n")[:13]) + "\n", "define.file", "The frame has no closing line.", ("h-frame", "frame"),
       reports=NOT_READ, carries=["frame-no-end", "frame-unterminated-among-text"], changed=MSG + " hail/1 gave no verdict; a broken file is refused.")
refuse("frame-empty-file", b"", "define.first-line", "A file of no bytes.", ("h-frame", "frame"), reports=NOT_READ,
       carries=["frame-no-span"], changed=MSG + " hail/1 gave no verdict; an empty file is refused.")
refuse("frame-two-hails", B + B, "define.file", "Two frames in one file.", ("h-frame", "after frame"),
       carries=["frame-two-hails", "frame-second-hail-refused"], changed=MSG)
refuse("frame-text-after-block", A + "Regards\n", "define.file", "Text after the last signature block.", ("h-frame", "after frame"))
refuse("frame-blank-line-before-block", A.replace("end " + H + "\n", "end " + H + "\n\n"), "define.file",
       "A blank line between the closing line and the signature block.", ("h-frame", "after frame"))
refuse("frame-blank-line-at-end", B + "\n", "define.file", "A blank line after the closing line.", ("h-frame", "after frame"))
refuse("frame-closing-line-in-body", frame(body=[CITE, "end " + H, "More text."]), "define.file",
       "A body line that equals the closing line closes the frame; what follows stands outside it.", ("h-frame", "after frame"),
       carries=["body-end-hail-1-ends-the-span"])
NOT_JUDGED = dict(verdict="not-judged", unjudged=[("h-unknown-form", "frame")], reports=NOT_READ)
case("frame-other-edition", plain(first="hail/1"), "define.dispatch", "The first line names another edition.",
     carries=["frame-unknown-form"], changed="hail/1 refused; hail/2 does not judge what it cannot read, and acts on nothing.", **NOT_JUDGED)
case("frame-other-edition-sealed", plain(first="hail/3 sealed"), "define.dispatch", "The first line names another edition and a word.",
     carries=["frame-unknown-form-sealed"], changed="hail/1 refused; hail/2 does not judge what it cannot read, and acts on nothing.", **NOT_JUDGED)
case("frame-named-form", plain(first=H + " sample"), "form.named", "A named form: this file defines none.", **NOT_JUDGED)
case("frame-locked-line", plain(first="hail/2"), "define.dispatch", "The line of the locked edition, met by a reader of the draft.", **NOT_JUDGED)
refuse("signature-unclosed", A.replace(SIG[2] + "\n", ""), "block.signature", "A signature block without its last line.",
       ("h-signature-block", "signature 1"), carries=["signature-unclosed"])
refuse("signature-empty", A.replace(SIG[1] + "\n", ""), "block.signature", "A signature block with no line between its armor lines.",
       ("h-signature-block", "signature 1"))
refuse("signature-line-not-base64", A.replace(SIG[1], "not*base64"), "block.signature", "A line of the block that is not base64.",
       ("h-signature-block", "signature 1"))
refuse("signature-last-line-of-another-label", B + block(SIG[0], SIG[1], PQ[2]), "block.signature",
       "A block of the label SSH whose last line holds the label PQ: the block has no last line and runs to the end of the file.",
       ("h-signature-block", "signature 1"))
refuse("signature-last-line-of-another-label-then-its-own", B + block(SIG[0], SIG[1], PQ[2], SIG[2]), "block.signature",
       "The same, then the last line of its own label: the block ends there, and a line between is not base64.",
       ("h-signature-block", "signature 1"))
refuse("signature-without-a-label", B + block("-----BEGIN SIGNATURE-----", SIG[1], "-----END SIGNATURE-----"), "define.file",
       "An armor of the word SIGNATURE alone: no label, so no block begins.", ("h-frame", "after frame"))
refuse("signature-label-in-small-letters", B + block("-----BEGIN ssh SIGNATURE-----", SIG[1], "-----END ssh SIGNATURE-----"), "define.file",
       "A label in small letters is no label: no block begins.", ("h-frame", "after frame"))
refuse("signature-label-with-two-spaces", B + block("-----BEGIN ML  DSA SIGNATURE-----", SIG[1], "-----END ML  DSA SIGNATURE-----"),
       "define.file", "Two spaces between the words of a label: no block begins.", ("h-frame", "after frame"))
refuse("armor-that-is-no-signature", B + block("-----BEGIN AGE ENCRYPTED FILE-----", SIG[1], "-----END AGE ENCRYPTED FILE-----"), "define.file",
       "Another armor after the closing line: only a signature block stands there.", ("h-frame", "after frame"))

# ---------------------------------------------------------------------------------------------
# The header
# ---------------------------------------------------------------------------------------------
def with_line(i, new):
    head = list(A_HEAD)
    head[i] = new
    return frame(head=head)


FROM = "rust.planner sess-alpha-01"
refuse("header-no-space", with_line(1, "from:" + FROM), "define.header", "No space after the colon.", ("h-header", HEAD + "from"),
       carries=["header-no-space"])
refuse("header-two-spaces", with_line(1, "from:  " + FROM), "define.header", "Two spaces after the colon.", ("h-header", HEAD + "from"),
       carries=["header-two-spaces"])
refuse("header-wrong-case-key", with_line(1, "From: " + FROM), "define.header", "A key with an upper-case letter is no key; from is then missing.",
       ("h-header", "header line 3"), ("h-key-missing", HEAD + "from"), carries=["header-wrong-case-key"])
refuse("header-value-empty", with_line(8, "sample:"), "define.header", "A key with no value.", ("h-header", HEAD + "sample"))
refuse("header-frame-line", frame(head=A_HEAD[:3] + [H] + A_HEAD[3:]), "define.header", "A frame line among the header lines is no header line.",
       ("h-header", "header line 5"), carries=["body-frame-line-in-header"])
refuse("header-key-twice", frame(head=A_HEAD[:3] + ["to: person.alice"] + A_HEAD[3:]), "define.repeat", "to on two lines.",
       ("h-key-twice", HEAD + "to"), carries=["header-key-twice"])
refuse("header-key-apart", frame(vocab=[("sample", "one"), ("other", "two"), ("sample", "three")]), "define.repeat",
       "An unknown key that stands again after another key.", ("h-key-twice", HEAD + "sample"))
refuse("header-pairs-on-one-line", frame(head=A_HEAD[:1] + ["from: " + FROM + " \u00b7 to: bob.pm"] + A_HEAD[3:]), "slot.from",
       "Two pairs joined on one line: hail/2 has one pair a line, so the value of from has no form and to is missing.",
       ("h-address-form", HEAD + "from"), ("h-key-missing", HEAD + "to"),
       carries=["header-pairs-on-one-line", "header-key-twice-on-one-line"], changed="hail/2 has one pair on each line.")
refuse("header-remark", frame(to="bob.pm (lane 4)"), "slot.to", "A remark in parentheses after an address: hail/2 has no remark.",
       ("h-address-form", HEAD + "to"), carries=["header-remark-on-pointer", "header-remark-nested"], changed="hail/2 has no remark.")
refuse("order-marker-before-re", frame(head=A_HEAD[:3] + [A_HEAD[4], A_HEAD[3]] + A_HEAD[5:]), "define.order", "marker stands before re.",
       ("h-envelope-order", HEAD + "re"))
refuse("order-key-before-after", plain(head=B.split("\n")[1:7] + ["sample: one", B.split("\n")[7]]), "define.order",
       "A key that is no envelope key stands before after.", ("h-envelope-order", HEAD + "after"))
refuse("order-matter-after-key", frame(head=A_HEAD[:7] + [A_HEAD[8], A_HEAD[7]]), "define.order", "matter stands after a key of the slot *.",
       ("h-envelope-order", HEAD + "matter"))
refuse("missing-re", frame(head=A_HEAD[:3] + A_HEAD[4:]), "define.required", "No re.", ("h-key-missing", HEAD + "re"), carries=["missing-re"])
refuse("missing-after", frame(head=A_HEAD[:6] + A_HEAD[7:]), "define.required", "No after.", ("h-key-missing", HEAD + "after"))
refuse("missing-written-at", frame(head=A_HEAD[:5] + A_HEAD[6:]), "define.required", "No written-at.", ("h-key-missing", HEAD + "written-at"),
       carries=["missing-written-against"])
refuse("missing-sources", A.replace("sources: 1\n", ""), "define.required", "No sources line: the header does not end.",
       ("h-key-missing", HEAD + "sources"), reports=["sources-delimiter-not-checked"], carries=["missing-pointer", "edition-3/sources-legacy-header"])
MUST = [("h-must-unknown", HEAD + "must-x")]
case("must-unknown-key", frame(vocab=[("must-x", "a")]), "define.unknown-key", "A key that begins with must- and that this reader does not know.",
     verdict="not-judged", unjudged=MUST)
case("must-unknown-key-twice-adjoining", frame(vocab=[("must-x", "a"), ("must-x", "b")]), "define.unknown-key",
     "The same on two lines that follow one another: not judged, and no fault of form.", verdict="not-judged", unjudged=MUST)
refuse("must-unknown-key-twice-apart", frame(vocab=[("must-x", "a"), ("sample", "one"), ("must-x", "b")]), "define.repeat",
       "The same standing again after another key: a proven fault comes before not judged.", ("h-key-twice", HEAD + "must-x"), unjudged=MUST)
refuse("three-independent-faults", plain(to="Missing.Bot", at="yesterday", body=["See [src#3]."]), "define.citation",
       "Three faults that do not depend on one another are all given, in the order of the file.",
       ("h-address-form", HEAD + "to"), ("h-time", HEAD + "written-at"), ("h-citation", "body line 1"),
       carries=["edition-3/three-independent-faults"])

# ---- id ------------------------------------------------------------------------------------
for name, value, code, about, old in (
        ("id-key-holds-l", "20261209T1100Z-rust.planner-s8t9vl", "h-id", "The key holds l, a character outside its alphabet.", ["id-key-holds-l"]),
        ("id-key-upper-case", "20261209T1100Z-rust.planner-S8T9V2", "h-id", "The key is in upper case.", ["id-key-upper-case"]),
        ("id-counter", "20261209T1100Z-rust.planner-001", "h-id", "A counter in place of the random key.", ["id-date-and-counter"]),
        ("id-sender-first", "rust.planner-20261209T1100Z-s8t9v2", "h-id", "The sender before the time: the form of hail/1.", []),
        ("id-stamp-not-in-calendar", "20261399T9999Z-rust.planner-s8t9v2", "h-id", "A time that is no calendar time.", ["id-stamp-invalid-calendar"]),
        ("id-sender-differs", "20261209T1100Z-rust.builder-s8t9v2", "h-id-sender", "The id names rust.builder; from names rust.planner.", ["id-sender-differs"])):
    refuse(name, frame(id=value), "define.id" if code == "h-id-sender" else "slot.id", about, (code, HEAD + "id"), carries=old)

# ---- addresses -----------------------------------------------------------------------------
refuse("from-without-session", frame(frm="rust.planner"), "define.address", "A bot in from without its session.", ("h-address-form", HEAD + "from"),
       carries=["from-without-session"])
refuse("from-person-with-session", plain(frm="person.morgan s1"), "define.address", "A person in from with a session.", ("h-address-form", HEAD + "from"))
refuse("from-owner-device", frame(frm="owner desktop"), "slot.from", "The form owner and a device, of hail/1, is no address.",
       ("h-address-form", HEAD + "from"), carries=["from-owner-phone"], changed="A person sends as person.<name>; the form owner <device> is retired.")
refuse("to-keyword-beside-address", frame(to="owner, bob.pm"), "slot.to", "A keyword stands alone.", ("h-address-form", HEAD + "to"),
       carries=["to-owner-with-a-bot"])
refuse("to-free-text", frame(to="a builder"), "slot.to", "Free text in to.", ("h-address-form", HEAD + "to"), carries=["to-free-text"])
refuse("to-comma-without-space", frame(to="bob.pm,person.alice"), "slot.to", "Addresses joined by a comma alone.", ("h-address-form", HEAD + "to"))
refuse("to-person-with-session", frame(to="person.alice s1"), "define.address", "A person in to with a session.", ("h-address-form", HEAD + "to"))
refuse("name-reserved-home", frame(to="owner.pm"), "define.reserved", "owner as the home of a bot.", ("h-name-reserved", HEAD + "to"))
refuse("name-reserved-device", frame(to="con.pm"), "define.reserved", "con, a device name of Windows, as the home of a bot.", ("h-name-reserved", HEAD + "to"))
refuse("name-reserved-person", frame(to="person.self"), "define.reserved", "self as the name of a person.", ("h-name-reserved", HEAD + "to"))
case("scope-unassigned", frame(to="acme~bob.pm"), "define.scope", "A scope before an address.", verdict="not-judged",
     unjudged=[("h-scope-unassigned", HEAD + "to")])
refuse("limit-name-over", frame(to="a" * 49 + ".pm"), "limit.name", "A name of 49 bytes.", ("h-limit-exceeded", HEAD + "to"))
refuse("limit-session-over", frame(frm="rust.planner " + "s" * 65), "limit.session", "A session of 65 bytes.", ("h-limit-exceeded", HEAD + "from"))
# Two faults of one from line, and a from line with a fault beside an id of another sender (added 11 Dec 2026: a second reader passed every case
# and gave one fault where these give two).
refuse("from-without-session-and-id-of-another-sender", frame(id="20261209T1100Z-rust.builder-s8t9v2", frm="rust.planner"), "define.id",
       "A bot in from without its session, and an id that names another sender. The from line fits its slot, so the id is compared with it: "
       "both faults stand.", ("h-id-sender", HEAD + "id"), ("h-address-form", HEAD + "from"))
refuse("from-person-with-session-and-id-of-another-sender", plain(id="20261209T0900Z-person.zed-a2b3c4", frm="person.morgan s1"), "define.id",
       "A person in from with a session, and an id that names another person: both faults stand.",
       ("h-id-sender", HEAD + "id"), ("h-address-form", HEAD + "from"))
refuse("from-person-with-an-overlong-session", plain(frm="person.morgan " + "s" * 65), "define.address",
       "A person in from with a session of 65 bytes: the session is too long, and a person has none.",
       ("h-limit-exceeded", HEAD + "from"), ("h-address-form", HEAD + "from"))

# ---- marker --------------------------------------------------------------------------------
refuse("marker-not-upper-case", frame(marker="Request"), "slot.marker", "A marker is written in upper case.", ("h-marker", HEAD + "marker"),
       carries=["marker-defined-information-case", "marker-defined-stop-case", "marker-reserved-decision-case", "marker-unknown-mixed-case"],
       changed="hail/1 read an unknown word in mixed case as INFORMATION; in hail/2 no marker has a lower-case letter.")
refuse("marker-two-spaces", frame(marker="FORCED  END"), "slot.marker", "Two spaces inside a marker.", ("h-marker", HEAD + "marker"))

# ---- re, after, matter ---------------------------------------------------------------------
refuse("re-free-text", frame(re=["the previous request"]), "slot.re", "Free text in re.", ("h-re", HEAD + "re"),
       carries=["re-free-text-with-matter", "re-free-text-without-matter", "re-id-and-free-text"],
       changed="hail/2 takes no free text in re, with or without a matter.")
refuse("re-none-capitalised", frame(re=["None"]), "slot.re", "None is not none.", ("h-re", HEAD + "re"), carries=["re-none-capitalised"])
refuse("re-list-on-one-line", frame(re=[REF_P + ", " + REF_Q]), "slot.re", "Two references on one line.", ("h-re", HEAD + "re"),
       carries=["re-ids-comma-alone", "re-ids-semicolon"])
refuse("re-none-beside-reference", frame(re=["none", REF_P]), "define.none", "none beside a reference.", ("h-re", HEAD + "re"))
refuse("re-same-reference-twice", frame(re=[REF_P, REF_P]), "define.none", "One reference on two lines.", ("h-re", HEAD + "re"))
refuse("re-stamp-not-in-calendar", frame(re=["20261399T9999Z-person.bob-p5q6r7 " + "5" * 64]), "slot.re",
       "A reference whose id holds a time that is no calendar time.", ("h-re", HEAD + "re"),
       carries=["re-id-stamp-invalid-information", "re-id-stamp-invalid-information-with-text", "re-id-stamp-invalid-received",
                "re-id-stamp-invalid-received-with-text"])
refuse("re-short-hash", frame(re=[REF_P[:-1]]), "slot.re", "A hash of 63 characters.", ("h-re", HEAD + "re"))
refuse("after-free-text", frame(after=["the genesis"]), "slot.after", "Free text in after.", ("h-after", HEAD + "after"))
refuse("after-none-beside-reference", frame(after=["none", REF_P]), "define.none", "none beside a reference.", ("h-after", HEAD + "after"))
refuse("after-sixty-five", frame(after=MANY), "limit.after", "Sixty-five lines of after.", ("h-limit-exceeded", HEAD + "after"))
refuse("matter-not-a-reference", frame(matter="tracker:SP-042"), "slot.matter", "A matter string of hail/1 is no reference.",
       ("h-matter", HEAD + "matter"), carries=["matter-lower-case-tracker", "matter-plan", "matter-thread-not-an-id"],
       changed="A matter is named by the reference to the hail that opened it.")

# ---- time ----------------------------------------------------------------------------------
for name, value, code, about, old in (
        ("time-not-a-date", "2027-02-29T11:00:00Z", "h-time", "29 February of a common year.", ["time-not-a-date"]),
        ("time-hour-24", "2026-12-09T24:00:00Z", "h-time", "Hour 24.", []),
        ("time-with-fraction", "2026-12-09T11:00:00.5Z", "h-time", "A fraction of a second.", ["time-with-fraction"]),
        ("time-without-zone", "2026-12-09T11:00:00", "h-time", "Neither Z nor an offset.", []),
        ("time-twice", "2026-12-09T11:00:00Z 2026-12-09T11:00:01Z", "h-time", "Two times.", ["time-twice"]),
        ("time-offset-minute-60", "2026-12-09T11:00:00+12:60", "h-time-offset", "An offset whose minute is 60.", ["time-offset-minute-60", "edition-3/time-offset-invalid"]),
        ("time-offset-outside-a-day", "2026-12-09T11:00:00+24:00", "h-time-offset", "An offset of 24 hours.", ["time-offset-outside-a-day"]),
        ("time-offset-compact-outside-a-day", "2026-12-09T11:00:00-2400", "h-time-offset", "An offset of 24 hours, written without a colon.",
         ["time-offset-without-colon-outside-a-day"])):
    refuse(name, frame(at=value), "define.time" if code == "h-time-offset" else "slot.written-at", about, (code, HEAD + "written-at"), carries=old)

# ---- sources and citations -----------------------------------------------------------------
COUNT = dict(reports=["source-count-not-checked"])
refuse("sources-ten", frame(count="10"), "slot.sources", "A count of ten.", ("h-source-count", HEAD + "sources"), carries=["edition-3/sources-ten"], **COUNT)
refuse("sources-not-a-digit", frame(count="x"), "slot.sources", "A count that is no digit.", ("h-source-count", HEAD + "sources"), **COUNT)
refuse("sources-no-space", A.replace("sources: 1", "sources:1"), "define.header", "No space after the colon of sources: the sources line is a header line.",
       ("h-header", HEAD + "sources"), **COUNT)
LABELS = dict(reports=["source-labels-not-checked"])
refuse("sources-gap", frame(sources=[FILE, FILE], body=["See [src#1] and [src#3]."]).replace("[src#2] ", "[src#3] "), "define.sources",
       "The second source line carries the label of a third.", ("h-source-label", "source 2"), carries=["edition-3/sources-gap"], **LABELS)
refuse("sources-fewer-lines", frame(count="2", body=["See [src#1] and [src#2]."]), "define.sources",
       "A count of two with one source line: the line in the place of source 2 lacks its label.", ("h-source-label", "source 2"), **LABELS)
refuse("sources-label-of-hail-1", A.replace("[src#1] workbook", "#1 workbook"), "define.sources", "The label #1 of hail/1's third edition.",
       ("h-source-label", "source 1"), **LABELS)
refuse("sources-uncited", frame(body=["Please check the hook."]), "define.citation", "A source no line cites.", ("h-source-uncited", "source 1"),
       carries=["edition-3/sources-uncited"])
refuse("citation-zero", plain(body=["See [src#0]."]), "define.citation", "There is no citation zero.", ("h-citation", "body line 1"),
       carries=["edition-3/sources-zero-citation"])
refuse("citation-beyond-count", frame(body=["See [src#1] and [src#3]."]), "define.citation", "A citation of a third source where one exists.",
       ("h-citation", "body line 1"))
refuse("citation-leading-zero", frame(body=["See [src#1] and [src#01]."]), "define.citation", "A citation with a leading zero.", ("h-citation", "body line 1"))
refuse("citation-in-ask-beyond-count", frame(ask="Confirm [src#2]."), "define.citation", "The ask cites a second source where one exists.",
       ("h-citation", "ask"))
P = "workbook:scripts/board.py@" + COMMIT
for name, value, code, about, old in (
        ("source-branch", "workbook@main", "h-source-form", "A branch name in place of a commit id.", ["edition-3/source-branch", "edition-3/source-tag", "edition-3/source-note"]),
        ("source-no-commit", "workbook:scripts/board.py", "h-source-commit", "A file with no commit.", ["edition-3/source-no-commit"]),
        ("source-short-commit", "workbook@950a7d8", "h-source-commit", "A commit id of seven characters.", ["pointer-commit-7-digits", "pointer-commit-6-digits"]),
        ("source-upper-case-commit", "workbook@" + COMMIT.upper(), "h-source-form", "A commit id in upper case.", ["pointer-hex-upper-case"]),
        ("source-file-without-hash", P, "h-source-hash-required", "A whole file without its sha256.", ["edition-3/source-hash-required"]),
        ("source-commit-with-hash", "workbook@%s sha256 %s" % (COMMIT, SHA), "h-source-hash-form", "A sha256 on a commit.", ["edition-3/source-commit-hash"]),
        ("source-range-with-hash", P + ":2-3 sha256 " + SHA, "h-source-hash-form", "A sha256 on a range.", ["edition-3/source-range-hash"]),
        ("source-malformed-hash", P + " sha256 abc", "h-source-form", "A sha256 of three characters.", ["edition-3/source-malformed-hash"]),
        ("source-path-leading-slash", "workbook:/scripts/board.py@%s sha256 %s" % (COMMIT, SHA), "h-source-form", "A path that begins with a slash.",
         ["edition-3/source-malformed-path", "pointer-path-leading-slash"]),
        ("source-path-dot-dot", "workbook:scripts/../board.py@%s sha256 %s" % (COMMIT, SHA), "h-source-form", "A part of the path is two dots.",
         ["pointer-path-dot-dot", "pointer-path-dot"]),
        ("source-workbench", "workbench:notes.md", "h-source-commit", "A file of a workbench names no commit.", ["pointer-workbench", "pointer-workbench-file"]),
        ("source-range-reversed", P + ":3-2", "h-source-range-order", "A range from line 3 to line 2.", ["edition-3/source-range-reversed"]),
        ("source-range-zero", P + ":0-2", "h-source-form", "A range that begins at line 0.", []),
        ("source-label-two-words", P + ":1-2 two words", "h-source-form", "A label of two words.", []),
        ("source-label-no-break-space", P + ":1-2 key\u00a0word", "h-source-form", "A label that holds a no-break space.", []),
        ("source-malformed", "not a source", "h-source-form", "A value of no form.", ["edition-3/source-malformed"]),
        ("source-malformed-escaping", 'wor"k:pa\\th@' + COMMIT, "h-source-form", "A double quote and a backslash in the value.",
         ["edition-3/source-malformed-escaping"]),
        ("source-hail-without-hash", "hail:" + REF_P.split(" ")[0], "h-source-form", "A hail named without its hash.", []),
        ("source-legacy-form", "legacy:docs/hail/org/example.coord-20261125T0806Z-1h9p6m.txt " + SHA, "h-source-form",
         "The form legacy: of revision 4 is no form: every existing hail is archived, and hail/2 names none of them.", []),
        ("source-hail-stamp-not-in-calendar", "hail:20261399T9999Z-person.bob-p5q6r7 " + "5" * 64, "h-source-form",
         "A hail whose id holds a time that is no calendar time.", []),
        ("source-asset-without-hash", ASSET, "h-source-hash-required", "A file of a store without its sha256.", []),
        ("source-asset-with-a-commit", "%s@%s sha256 %s" % (ASSET, COMMIT, SHA), "h-source-form", "A file of a store is named with no commit.", []),
        ("source-asset-with-a-commit-and-no-hash", "%s@%s" % (ASSET, COMMIT), "h-source-form",
         "A value that begins with asset and a colon is of that form or of none: not a whole file without its sha256.", []),
        ("source-asset-without-a-store", "asset:charts/q3.png sha256 " + SHA, "h-source-form", "The short name of the store is missing.", []),
        ("source-asset-store-alone", "asset:media", "h-source-form", "A store and no path: no file with no commit, as it would be for a repository.", []),
        ("source-asset-malformed-hash", ASSET + " sha256 abc", "h-source-form", "A sha256 of three characters.", []),
        ("source-asset-hash-in-upper-case", ASSET + " sha256 " + "A" * 64, "h-source-form", "A sha256 in upper case.", []),
        ("source-asset-two-spaces", ASSET + "  sha256 " + SHA, "h-source-form", "Two spaces before the word sha256.", []),
        ("source-asset-path-leading-slash", "asset:media:/charts/q3.png sha256 " + SHA, "h-source-form", "A path that begins with a slash.", []),
        ("source-asset-path-dot-dot", "asset:media:charts/../q3.png sha256 " + SHA, "h-source-form", "A part of the path is two dots.", []),
        ("source-asset-path-with-a-colon", "asset:media:charts:q3.png sha256 " + SHA, "h-source-form", "No part of a path holds a colon.", []),
        ("source-asset-store-in-upper-case", "asset:Media:charts/q3.png sha256 " + SHA, "h-source-form", "The short name of a store is in lower case.", []),
        ("source-asset-with-a-range", "asset:media:notes.md:2-3 sha256 " + SHA, "h-source-form", "Lines of a file of a store: the form names a whole file.", []),
        ("source-asset-store-named-asset", "asset:asset:charts/q3.png sha256 " + SHA, "h-source-form", "No store bears the reserved name.", []),
        ("source-file-of-a-repository-named-asset", "asset:scripts/board.py@%s sha256 %s" % (COMMIT, SHA), "h-source-form",
         "This would be a whole file of a repository called asset. No repository bears that name, so the value is no source.", []),
        ("source-commit-of-a-repository-named-asset", "asset@" + COMMIT, "h-source-form", "A commit of a repository called asset.", []),
        ("source-change-of-a-repository-named-asset", "asset@%s..%s" % (COMMIT2, COMMIT), "h-source-form", "A change of a repository called asset.", []),
        ("source-range-of-a-repository-named-asset", "asset:scripts/board.py@%s:2-3" % COMMIT, "h-source-form", "Lines of a file of a repository called asset.", []),
        ("source-asset-word-in-upper-case", "Asset:media:charts/q3.png sha256 " + SHA, "h-source-form", "The word asset is written in lower case.", []),
        ("source-asset-store-named-asset-without-hash", "asset:asset:charts/q3.png", "h-source-form",
         "A store called asset, and no sha256. No store bears that name: the value lacks more than its sha256, and has no form.", []),
        ("source-repository-named-asset-alone", "asset", "h-source-form",
         "The word alone. For another name this is a repository with no commit; no repository bears this one, and the value has no form.", []),
        ("source-repository-named-asset-with-a-short-commit", "asset@" + COMMIT[:7], "h-source-form",
         "A repository called asset and a commit of seven characters: no form, whatever else the value lacks.", []),
        ("source-commit-of-a-repository-named-asset-with-a-hash", "asset@%s sha256 %s" % (COMMIT, SHA), "h-source-form",
         "A commit of a repository called asset, with a sha256 that a commit does not take: no form.", []),
        ("source-file-of-a-repository-named-asset-without-commit", "asset:scripts/board.py", "h-source-form",
         "A file of a repository called asset with no commit, or a store with no path: no form.", []),
        ("source-repository-whose-name-begins-with-asset-alone", "assets", "h-source-commit",
         "The word asset alone is reserved. A repository called assets with no commit lacks its commit, as any repository.", []),
        ("source-repository-whose-name-begins-with-asset-with-a-short-commit", "asset-1@" + COMMIT[:7], "h-source-commit",
         "A repository called asset-1 and a commit of seven characters: the commit is not written in full.", [])):
    refuse(name, frame(sources=[value]), "charset.label" if name == "source-label-no-break-space" else "define.source-value", about,
           (code, "source 1"), carries=old,
           changed="hail/2 writes every commit in full." if name == "source-short-commit" else None)

# ---- body and ask --------------------------------------------------------------------------
for name, line, old in (("hail-2-draft", H, ["body-frame-line-hail-2"]), ("end-hail-2", "end hail/2", ["body-frame-line-end-hail-2"]),
                        ("hail-1", "hail/1", ["body-frame-line-hail-1"]), ("hail-3-sealed", "hail/3 sealed", ["body-frame-line-hail-1-sealed", "body-frame-line-hail-2-sealed"]),
                        ("end-named-form", "end " + H + " tombstone", ["body-frame-line-end-hail-1-sealed", "body-frame-line-end-hail-2-sealed"]),
                        ("ssh-begin", SIG[0], ["body-frame-line-ssh-begin"]), ("ssh-end", SIG[2], ["body-frame-line-ssh-end"]),
                        ("another-label-begin", "-----BEGIN ML DSA 87 SIGNATURE-----", []), ("another-label-end", "-----END PQ SIGNATURE-----", []),
                        ("age-begin", "-----BEGIN AGE ENCRYPTED FILE-----", ["body-frame-line-age-begin"]),
                        ("age-end", "-----END AGE ENCRYPTED FILE-----", ["body-frame-line-age-end"])):
    refuse("body-frame-line-" + name, frame(body=[CITE, line]), "define.body", "The second body line is %s." % line, ("h-body-frame", "body line 2"), carries=old)
refuse("body-frame-line-trailing-spaces", frame(body=[CITE, "hail/12   "]), "define.canonical",
       "hail/12 with spaces after it: the spaces are the fault; the reader removes nothing.", ("h-canonical", "body line 2"),
       carries=["body-frame-line-trailing-spaces"], changed=MSG)
refuse("ask-without-space", A.replace("ask: Confirm", "ask:Confirm"), "define.ask", "No space after the colon of ask.", ("h-ask-form", "ask"),
       carries=["ask-without-space"])
refuse("ask-empty", A.replace("ask: " + ASK, "ask:"), "define.ask", "An ask with no value.", ("h-ask-form", "ask"), carries=["ask-empty"])
refuse("ask-two-spaces", A.replace("ask: Confirm", "ask:  Confirm"), "define.ask", "Two spaces after the colon of ask.", ("h-ask-form", "ask"))
refuse("ask-twice", frame(body=[CITE, "ask: One."], ask="Two."), "define.ask", "A second ask.", ("h-ask-twice", "body line 3"), carries=["ask-twice"])
refuse("ask-then-body", frame(body=[CITE, "ask: One.", "More text."], ask=None), "define.ask", "A body line after the ask.", ("h-after-ask", "body line 3"),
       carries=["ask-then-body"])
refuse("limit-line-over", frame(body=["x" * 16385, CITE]), "limit.line", "A line of 16,385 bytes.", ("h-limit-exceeded", "body line 1"))
refuse("limit-line-over-in-a-signature-block", B + block(SIG[0], "A" * 16385, SIG[2]), "limit.line",
       "A line of 16,385 bytes inside a signature block: the limit holds for every line of the file.", ("h-limit-exceeded", "signature 1"))

# ---------------------------------------------------------------------------------------------
# Cases added after the first independent review (stage-1/review-1), one group for each finding
# ---------------------------------------------------------------------------------------------
SCOPED = "20261209T1010Z-acme~person.bob-p5q6r7 " + "5" * 64
CON = "20261209T1010Z-con.pm-p5q6r7 " + "5" * 64
SCOPE = [("h-scope-unassigned", HEAD + "re")]
# 1. the rules of an address hold wherever an address stands
case("scope-in-re", frame(re=[SCOPED]), "define.scope", "A scope inside the id of a reference in re.", verdict="not-judged", unjudged=SCOPE)
case("scope-in-after", frame(after=[SCOPED]), "define.scope", "A scope inside the id of a reference in after.", verdict="not-judged",
     unjudged=[("h-scope-unassigned", HEAD + "after")])
case("scope-in-matter", frame(matter="20261209T1005Z-acme~person.alice-k2m3n4 " + "2" * 64), "define.scope", "A scope inside the id of a matter.",
     verdict="not-judged", unjudged=[("h-scope-unassigned", HEAD + "matter")])
case("scope-in-hail-source", frame(sources=["hail:" + SCOPED]), "define.scope", "A scope inside the id of a hail source.", verdict="not-judged",
     unjudged=[("h-scope-unassigned", "source 1")])
refuse("name-reserved-in-re", frame(re=[CON]), "define.reserved", "A reference whose id holds the reserved name con.", ("h-name-reserved", HEAD + "re"))
refuse("name-reserved-in-hail-source", frame(sources=["hail:" + CON]), "define.reserved", "A hail source whose id holds the reserved name con.",
       ("h-name-reserved", "source 1"))
refuse("limit-name-over-in-re", frame(re=["20261209T1010Z-" + "a" * 49 + ".pm-p5q6r7 " + "5" * 64]), "limit.name",
       "A reference whose id holds a name of 49 bytes.", ("h-limit-exceeded", HEAD + "re"))
refuse("id-address-rules-without-from", frame(head=["id: 20261209T1100Z-owner~" + "a" * 49 + ".con-s8t9v2"] + A_HEAD[2:]), "define.reserved",
       "The id carries a scope, a reserved name and a name of 49 bytes, and from is missing: the rules of an address hold in the id by themselves.",
       ("h-limit-exceeded", HEAD + "id"), ("h-name-reserved", HEAD + "id"), ("h-key-missing", HEAD + "from"),
       unjudged=[("h-scope-unassigned", HEAD + "id")])
refuse("scope-reserved-word", frame(to="owner~bob.pm"), "define.reserved", "The scope is a name: owner is reserved there too. A proven fault comes before not judged.",
       ("h-name-reserved", HEAD + "to"), unjudged=[("h-scope-unassigned", HEAD + "to")])
# 2. only the first line is examined before the reading is chosen
case("dispatch-named-form-not-read-further", b"hail/2-draft sample\n\xff\xfe payload \n" + b"x" * 5000 + b"\nno final line feed", "form.named",
     "After the first line stand bytes that are no UTF-8, a line that ends in a space, a line of 5,000 bytes and no last line feed: none of it is examined.",
     **NOT_JUDGED)
case("dispatch-other-edition-not-read-further", b"hail/3\n\xff\xfe\x00\n", "define.dispatch", "Another edition, followed by bytes that are no UTF-8.", **NOT_JUDGED)
refuse("first-line-not-utf8", b"\xff\xfe\nrest\n", "define.utf8", "The first line is not UTF-8.", ("h-encoding", "file"), reports=["file-not-checked"])
refuse("first-line-other-edition-trailing-space", b"hail/3 \nx\nend hail/3\n", "define.first-line",
       "A space after hail/3: the first line is checked as a line, and it is no opening line.", ("h-canonical", "frame"), ("h-frame", "frame"), reports=NOT_READ)
# 3. a closing line is no first line
refuse("first-line-closing-line", b"end hail/3\n", "define.first-line", "A file that begins with a closing line.", ("h-frame", "frame"), reports=NOT_READ)
# 5. the sources line is a header line; a missing sources line stops the reading of the frame
refuse("sources-two-spaces", A.replace("sources: 1", "sources:  1"), "define.header", "Two spaces after the colon of sources.", ("h-header", HEAD + "sources"), **COUNT)
refuse("sources-empty", A.replace("sources: 1", "sources:"), "define.header", "A sources line with no value.", ("h-header", HEAD + "sources"), **COUNT)
refuse("sources-line-in-body-only", B.replace("sources: 0\n", "").replace("The lane is open.\n", "The lane is open.\nsources: see appendix\n"),
       "define.header", "The first line that begins with sources and a colon is the sources line, wherever it stands: the line before it is then a header line, and its value is no digit.",
       ("h-header", "header line 9"), ("h-source-count", HEAD + "sources"), **COUNT)
refuse("missing-sources-malformed-header", with_line(1, "from:" + FROM).replace("sources: 1\n", ""), "define.required",
       "No sources line, and a header line that is malformed: the missing key alone is given, and nothing else of the frame is checked.",
       ("h-key-missing", HEAD + "sources"), reports=["sources-delimiter-not-checked"])
# 6. sources
refuse("source-labeled-range-with-hash", frame(sources=[P + ":2-3 key sha256 " + SHA]), "define.source-value", "A sha256 on a labeled range.",
       ("h-source-hash-form", "source 1"))
refuse("source-path-dot-dot-without-hash", frame(sources=["workbook:../secret.txt@" + COMMIT]), "define.source-value",
       "A path that begins with two dots, on a file without its sha256: the path has no form, whatever else is missing.", ("h-source-form", "source 1"))
refuse("source-repository-named-hail-no-commit", frame(sources=["hail:spec/envelope.toml"]), "define.source-value",
       "A repository named hail, a file, no commit: read as a file of a repository.", ("h-source-commit", "source 1"))
case("source-repository-named-hail", frame(sources=["hail:spec/envelope.toml@%s sha256 %s" % (COMMIT, SHA)]), "define.source-value",
     "A whole file of a repository named hail.")
# 7. the calendar
for name, value, about in (("time-year-0000", "0000-01-01T00:00:00Z", "Year 0000."), ("time-second-60", "2016-12-31T23:59:60Z", "Second 60: no leap second is written."),
                           ("time-leap-day-1900", "1900-02-29T00:00:00Z", "29 February 1900: 1900 is no leap year.")):
    refuse(name, frame(at=value), "slot.written-at", about, ("h-time", HEAD + "written-at"))
case("time-leap-day-2000", frame(at="2000-02-29T00:00:00Z"), "define.calendar", "29 February 2000: 2000 is a leap year.")
case("time-year-0001", frame(at="0001-01-01T00:00:00Z"), "define.calendar", "The first second of year 0001.")
refuse("id-year-0000", frame(id="00000101T0000Z-rust.planner-s8t9v2"), "slot.id", "An id in year 0000.", ("h-id", HEAD + "id"))
# 8. a label is text, not ASCII alone
case("source-label-not-ascii", frame(sources=[P + ":2-3 caf" + chr(0xE9)]), "define.source-value", "A label with a letter outside ASCII.")
# 9. order and count of faults
refuse("order-id-sender-before-time", frame(id="20261209T1100Z-rust.builder-s8t9v2", at="2027-02-29T11:00:00Z"), "define.id",
       "A fault of the id line stands before a fault of the written-at line.", ("h-id-sender", HEAD + "id"), ("h-time", HEAD + "written-at"))
refuse("order-re-before-time", frame(re=[REF_P, REF_P], at="2027-02-29T11:00:00Z"), "define.none",
       "A fault of the re lines stands before a fault of the written-at line.", ("h-re", HEAD + "re"), ("h-time", HEAD + "written-at"))
refuse("once-two-bad-re-lines", frame(re=["foo", "foo"]), "slot.re", "Two lines of re with free text, the same text: the code is given once at its location.",
       ("h-re", HEAD + "re"))
refuse("ask-then-frame-line", frame(body=[CITE, "ask: One.", "hail/1"], ask=None), "define.ask",
       "The line after the ask is a frame line: two faults at one location, in the order of the table of codes.",
       ("h-body-frame", "body line 3"), ("h-after-ask", "body line 3"))
refuse("ask-then-two-lines", frame(body=[CITE, "ask: One.", "Line 2.", "Line 3."], ask=None), "define.ask",
       "Two lines after the ask: each is refused at its own place.", ("h-after-ask", "body line 3"), ("h-after-ask", "body line 4"))
# 10. the space U+0020, the digits 0 to 9
case("line-ends-in-no-break-space", plain(body=["The lane is open." + chr(0xA0)]), "define.canonical", "A line that ends in U+00A0: only the space U+0020 may not end a line.")
case("citation-digit-not-ascii", frame(body=[CITE, "See [src#" + chr(0x661) + "]."]), "define.citation", "An Arabic-Indic digit after the number sign makes no citation.")
# what the review noted on the reference reader
refuse("source-out-of-place-with-tab", A.replace("[src#1] workbook", "#1\tworkbook"), "define.sources",
       "A source line without its label, holding a tab: the line is still checked as a line.",
       ("h-control-character", "source 1"), ("h-source-label", "source 1"), **LABELS)
refuse("id-not-real-and-other-sender", frame(id="20261399T9999Z-rust.builder-s8t9v2"), "slot.id",
       "An id whose minute is not real does not fit its slot; its sender is then not compared with from.", ("h-id", HEAD + "id"))
refuse("after-frame-with-tab", A + "Regards\tall\n", "define.file", "Text after the last block, holding a tab.",
       ("h-control-character", "after frame"), ("h-frame", "after frame"))

# ---------------------------------------------------------------------------------------------
# After the second review
# ---------------------------------------------------------------------------------------------
def swap(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


BEGIN, B64, END = SIG[0] + "\n", SIG[1] + "\n", SIG[2] + "\n"
BROKEN = BEGIN + "not*base64\n" + END
case("first-line-other-edition-no-line-feed", b"hail/3", "define.dispatch",
     "Another edition, and no line feed in the file: the line feed is asked of a plain hail file alone.", **NOT_JUDGED)
case("first-line-named-form-no-line-feed", b"hail/2-draft sealed", "form.named", "A named form, and no line feed in the file.", **NOT_JUDGED)
refuse("first-line-no-hail-no-line-feed", b"Hello", "define.first-line", "No hail, and no line feed in the file: one fault.",
       ("h-frame", "frame"), reports=NOT_READ)
refuse("frame-one-line-no-line-feed", H.encode(), "define.file",
       "The first line of a plain hail and nothing else, not even a line feed: no closing line stands, so the line feed is not checked.",
       ("h-frame", "frame"), reports=NOT_READ)
refuse("frame-unclosed-no-final-line-feed", (H + "\nbody without closing line").encode(), "define.file",
       "No closing line and no line feed at the end: nothing after the first line is checked.", ("h-frame", "frame"), reports=NOT_READ)
refuse("canonical-closing-line-no-line-feed", B[:-1], "define.canonical", "The closing line stands and has no line feed.", ("h-canonical", "file"))
refuse("file-not-utf8-and-unclosed", (H + "\n").encode() + b"\xff\n", "define.utf8",
       "A plain hail file that is no UTF-8 and has no closing line: the encoding is decided first, and nothing else is given.",
       ("h-encoding", "file"), reports=["file-not-checked"])
OVERRUN = swap(B, "sources: 0\nThe lane is open.\n", "sources: 3\n")
refuse("sources-overrun-then-text", OVERRUN + "Regards\n", "define.sources",
       "Three sources are counted and the closing line follows at once: the missing sources stand at the closing line, before what follows the frame.",
       ("h-source-label", "source 1"), ("h-source-label", "source 2"), ("h-source-label", "source 3"), ("h-frame", "after frame"), **LABELS)
refuse("sources-overrun-then-broken-block", OVERRUN + BEGIN + END, "define.sources", "The same, followed by a signature block with no line in it.",
       ("h-source-label", "source 1"), ("h-source-label", "source 2"), ("h-source-label", "source 3"), ("h-signature-block", "signature 1"), **LABELS)
refuse("missing-sources-then-text", swap(B, "sources: 0\n", "") + "Regards\n", "define.required",
       "No sources line, and text after the frame: the missing key stands at the closing line.",
       ("h-key-missing", HEAD + "sources"), ("h-frame", "after frame"), reports=["sources-delimiter-not-checked"])
refuse("signature-broken-then-text", B + BROKEN + "Regards\ttab\n", "define.file",
       "A block with a bad line, closed, then text: the block ends at its last line, and the text stands after the frame.",
       ("h-signature-block", "signature 1"), ("h-control-character", "after frame"), ("h-frame", "after frame"))
refuse("signature-two-broken-blocks", B + BROKEN + BEGIN + END, "block.signature", "Two blocks, neither complete: each is named.",
       ("h-signature-block", "signature 1"), ("h-signature-block", "signature 2"))
refuse("signature-broken-then-complete", B + BROKEN + BEGIN + B64 + END, "block.signature", "A broken block, then a complete one.",
       ("h-signature-block", "signature 1"))
refuse("signature-begin-inside-block", B + BEGIN + BEGIN + B64 + END, "block.signature",
       "A first line of a block inside a block: one block, and it is not complete.", ("h-signature-block", "signature 1"))
refuse("signature-unclosed-holds-the-rest", B + BEGIN + B64 + "Regards\ttab\n", "block.signature",
       "A block without its last line runs to the end of the file.", ("h-control-character", "signature 1"), ("h-signature-block", "signature 1"))
refuse("header-malformed-then-well-formed", swap(B, "re: none\n", "re:foo\nre: none\n"), "define.header",
       "A malformed line of a key, then a good line of the same key: the two adjoin, and the key does not stand twice.", ("h-header", HEAD + "re"))
refuse("header-well-formed-then-malformed", swap(B, "re: none\n", "re: none\nre:foo\n"), "define.header", "The same two lines the other way round.",
       ("h-header", HEAD + "re"))
refuse("header-malformed-line-out-of-place", swap(B, "marker: INFORMATION\n", "marker: INFORMATION\nre:foo\n"), "define.header",
       "A malformed line is a line of its key: out of order, and the key again after another.",
       ("h-header", HEAD + "re"), ("h-envelope-order", HEAD + "re"), ("h-key-twice", HEAD + "re"))
refuse("must-unknown-key-malformed", frame(vocab=[("must-x", "a")]).replace("must-x: a\n", "must-x:a\n"), "define.header",
       "A malformed line of an unknown key that begins with must-: it is a line of that key, so the cause is given beside the fault.",
       ("h-header", HEAD + "must-x"), unjudged=MUST)
refuse("after-sixty-five-with-malformed", swap(frame(after=MANY[:64]), "after: " + MANY[63] + "\n", "after: " + MANY[63] + "\nafter:bad\n"),
       "limit.after", "Sixty-four good lines of after and one malformed: a malformed line is a line of its key, so the limit is passed.",
       ("h-limit-exceeded", HEAD + "after"), ("h-header", HEAD + "after"))
assert frame(after=MANY).count("after: ") == 65
refuse("after-sixty-five-malformed", frame(after=MANY).replace("after: ", "after:"), "limit.after", "Sixty-five lines of after, each malformed.",
       ("h-limit-exceeded", HEAD + "after"), ("h-header", HEAD + "after"))
refuse("header-word-without-colon", swap(B, "marker: INFORMATION\n", "marker: INFORMATION\nurgent\n"), "define.header",
       "A word without a colon is a line of no key.", ("h-header", "header line 7"))
refuse("key-adjoining-broken-by-other-line", swap(plain(vocab=[("sample", "one"), ("sample", "two")]), "sample: one\n", "sample: one\nno key here\n"),
       "define.repeat", "A line of no key between two lines of one key: the two do not adjoin.",
       ("h-key-twice", HEAD + "sample"), ("h-header", "header line 10"))
refuse("id-twice-other-sender-then-malformed",
       swap(B, "id: 20261209T0900Z-person.morgan-a2b3c4\n", "id: 20261209T0900Z-person.alice-a2b3c4\nid: bad\n"), "define.repeat",
       "The id twice: each line is checked by itself, so the first is compared with from and the second does not fit.",
       ("h-key-twice", HEAD + "id"), ("h-id", HEAD + "id"), ("h-id-sender", HEAD + "id"))

# ---------------------------------------------------------------------------------------------
# hail/1 cases on frames that this stage does not carry, each with where it goes
# ---------------------------------------------------------------------------------------------
def later(stage, why, *names):
    for n in names:
        assert n not in LEDGER, n
        LEDGER[n] = {"status": "later", "stage": stage, "why": why}


def retired(why, *names):
    for n in names:
        assert n not in LEDGER, n
        LEDGER[n] = {"status": "retired", "why": why}


later(2, "Which markers take an ask names markers.", "ask-missing-on-question", "ask-missing", "ask-on-answer", "marker-unknown-with-ask")
later(2, "Which markers must name a hail in re names markers.",
      *["receipt-re-" + x for x in ("after-id-sender", "before-key-not-allowed", "declined-free-description", "declined-none",
                                    "done-free-description", "done-none", "one-id", "received-free-description", "received-none",
                                    "two-ids", "wilco-free-description", "wilco-none")])
later(3, "Reserved markers refuse an unknown key; a DECISION names exactly its ask.",
      "header-unknown-key-on-away", "header-unknown-key-on-back", "header-unknown-key-on-decision", "re-decision-two-ids")
later(4, "A check against a clock is a duty of a running tool; replay reads none.",
      "time-reference-a-day-later", "time-reference-committer-a-day-before", "time-reference-other-offset",
      "time-reference-past-two-minutes", "time-reference-two-minutes-before")
retired("hail/2 has no sealed span.", "control-in-sealed-span")
E3 = "edition-3/"
later(2, "Rules of keys, markers and receipts.", *[E3 + x for x in (
    "body-sufficiency-not-checkable", "done-no-result-source", "plan-team-present", "plan-team-required", "receipt-no-loop",
    "information-no-receipt", "information-receipt", "request-answer-no-receipt", "new-answer-not-owed", "sources-and-pointer")])
later(3, "Checking a source against git objects reads the repositories of the governance.", *[E3 + "source-" + x for x in (
    "change-equal", "change-graph-unavailable", "change-pass", "change-unrelated", "commit-hash-setting", "commit-object", "commit-only",
    "commit-pass", "commit-unavailable", "file-absent", "file-change-absent", "file-change-added", "file-change-deleted", "file-hash-pass",
    "file-pass", "folder", "hash-valid", "hash-wrong", "label-case", "label-later-line", "label-pass", "missing-file", "mixed-unavailable",
    "range-binary", "range-final-no-lf", "range-pass", "range-past-end")])
later(3, "Rules of the record: landing, routes, grants, deciders, signing, sessions, settings.", *[E3 + x for x in (
    "filed-source-unavailable", "carried-stop-no-grant", "decider-publisher", "decider-publisher-changes",
    "direct-granted-route", "owner-return-exempt", "stop-return-exempt", "record-line-ends", "record-move-quiet",
    "record-move-stop-and-request-open", "forge-after-push", "session-catch-up", "session-unreadable-owed", "settings-listed-any-path",
    "settings-no-roster", "settings-roster-unreadable", "settings-roster-wins", "settings-unknown-bot", "settings-unlisted-name",
    "signing-disable-other-owner", "signing-disable-owner", "signing-disable-unsigned", "signing-missing", "signing-off", "signing-old-hail",
    "signing-on", "signing-roster", "signing-roster-false", "signing-roster-omitted", "signing-unchecked", "unlanded-branch", "unlanded-chat",
    "unlanded-local")])
retired("The Owner's ruling of 8 December 2026: every existing hail is archived; hail/2 reads no earlier edition.",
        E3 + "first-edition-pointer-read")
later(4, "What a notification may carry is a tool duty.", *[E3 + x for x in ("notification-generic-only", "notification-reference-only",
                                                                              "notification-with-result")])


# ---------------------------------------------------------------------------------------------
def toml_str(s):
    return json.dumps(s, ensure_ascii=False)


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    for c in CASES:
        d = OUT / c["name"]
        d.mkdir(parents=True)
        (d / "input.hail").write_bytes(c["data"])
        lines = ["rule = %s" % toml_str(c["rule"]), 'checks = ["envelope"]', "about = %s" % toml_str(c["about"])]
        if c["carries"]:
            lines.append("carries = [%s]" % ", ".join(toml_str(x) for x in c["carries"]))
        if c["changed"]:
            lines.append("changed = %s" % toml_str(c["changed"]))
        for code, loc in c["rules1"]:
            lines += ["", "[[under-rules-1]]", "code = %s" % toml_str(code), "location = %s" % toml_str(loc)]
        (d / "case.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        e = ["format = 3", "verdict = %s" % toml_str(c["verdict"]), "fault-count = %d" % len(c["faults"]),
             "file-sha256 = %s" % toml_str(hashlib.sha256(c["data"]).hexdigest()),
             "reports = [%s]" % ", ".join(toml_str(x) for x in c["reports"])]
        for code, loc in c["faults"]:
            e += ["", "[[faults]]", "code = %s" % toml_str(code), "location = %s" % toml_str(loc)]
        for code, loc in c["unjudged"]:
            e += ["", "[[not-judged]]", "code = %s" % toml_str(code), "location = %s" % toml_str(loc)]
        (d / "expect.toml").write_text("\n".join(e) + "\n", encoding="utf-8")
    led = ["# The cases of hail/1 on frames, and where each went. Written by tools/make_cases.py.",
           "# status: carried (to the cases named), later (the stage that takes it), retired (with the reason).",
           'source = "shoalmark/hail-tests at 1c259be: the compatibility corpus and edition-3"', ""]
    for old in sorted(LEDGER):
        row = LEDGER[old]
        led.append("[case.%s]" % toml_str(old))
        led.append("status = %s" % toml_str(row["status"]))
        if "to" in row:
            led.append("to = [%s]" % ", ".join(toml_str(x) for x in sorted(set(row["to"]))))
        if "stage" in row:
            led.append("stage = %d" % row["stage"])
        for k in ("why", "changed"):
            if row.get(k):
                led.append("%s = %s" % (k, toml_str(row[k])))
        led.append("")
    (SUITE / "ledger").mkdir(exist_ok=True)
    (SUITE / "ledger" / "hail-1-frame-cases.toml").write_text("\n".join(led), encoding="utf-8")
    counts = {}
    for row in LEDGER.values():
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print("cases written: %d (pass %d, refuse %d, not judged %d)" % (
        len(CASES), sum(c["verdict"] == "pass" for c in CASES), sum(c["verdict"] == "refuse" for c in CASES),
        sum(c["verdict"] == "not-judged" for c in CASES)))
    print("ledger rows: %d %s" % (len(LEDGER), counts))


if __name__ == "__main__":
    write()
