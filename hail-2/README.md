# hail/2 cases

The cases of the hail/2 draft. The contract they hold is in `shoalmark/hail`, `spec/`.
A case binds before a definition does (`spec/contract.toml`, `binds`). No implementation is the reference.

## Layout

- `envelope/<case>/`: cases of Layer 1, the envelope (`spec/envelope.toml`).
- `vocabulary/<case>/`: cases of the vocabulary and of the rules of one hail (`spec/vocabulary.toml`, the first part of
  `spec/rules-1.toml`). A case expects the reading of the envelope, then of these.
- `governance/<case>/`: cases of the body of a GOVERNANCE, SELF-GOVERNANCE, PROFILE or USAGE hail (the second part of
  `spec/rules-1.toml`). A case expects the whole reading of one hail, its body last.
- `ledger/hail-1-frame-cases.toml`, `ledger/hail-1-vocabulary-cases.toml`: every hail/1 case on frames, keys and
  markers, and where it went.
- `record/<case>/`: cases of a whole record (the third part of `spec/rules-1.toml`). So far: the governing chain
  and the keys; signing and vouching, with signing that is optional or enforced; a hail that lands once; matters; asks and
  decisions, with the stops in force, the presence of the principal, what is owed and who holds an act of hailing;
  sessions and checkpoints of usage; submissions, verdicts and merge claims; the place of a file, a commit with two
  parents, files that change, redactions and tombstones, profiles, pictures, and the head that a reader read last.
- `code/<case>/`: cases of what is read off a code repository (the fourth part of `spec/rules-1.toml`): whether a
  repository names the record, the check of a merge commit, the tier of a change, and who may push.
- `tree/<case>/`: cases of the tree of a record (the fifth part of `spec/rules-1.toml`): whether the checkpoints in a
  tree are what replay gives, whether a filing may be added to the branch of a record, and whether the sources of a
  hail name what they say.
- `ledger/sealanes-1-cases.toml`: every case of `sealanes-tests` and its home in hail/2;
  `ledger/sealanes-1-stage-2-cases.toml`: those on the body of a governing hail, and where each went;
  `ledger/sealanes-1-stage-3-chain-cases.toml`: those on the governing chain and the keys;
  `ledger/sealanes-1-stage-3-signing-cases.toml`: those on signing and vouching;
  `ledger/sealanes-1-stage-3-matters-cases.toml`: those on grants that end with a matter.
  `ledger/sealanes-1-stage-3-asks-cases.toml`: those on asks, decisions and who holds an act of hailing;
  `ledger/sealanes-1-stage-3-sessions-cases.toml`: those on sessions;
  `ledger/sealanes-1-stage-3-merges-cases.toml`: those on submissions, verdicts and merge claims;
  `ledger/sealanes-1-stage-3-code-cases.toml`: those on what is read off a code repository;
  `ledger/sealanes-1-stage-3-layout-cases.toml`: those on the tree of a record.
- `tools/make_cases.py`, `tools/make_vocabulary_cases.py`, `tools/make_body_cases.py`, `tools/make_record_cases.py`
  with `tools/record_cases.py`, `tools/signing_cases.py`, `tools/gradual_cases.py`, `tools/matter_cases.py`, `tools/ask_cases.py`,
  `tools/session_cases.py`, `tools/area_cases.py`, `tools/filers_cases.py`, `tools/merge_cases.py` and `tools/layout_cases.py`;
  `tools/make_code_cases.py` with `tools/code_cases.py`; and `tools/make_tree_cases.py` with `tools/tree_cases.py`: how the
  cases were written.
  Every expected result in them is written by hand from the contract; none is taken from a reader.

The other rules of a record add their cases to `record/`.

## A case

- `input.hail`: the bytes of one file, read byte for byte. Some are not text.
- `case.toml`:
  - `rule`: the id of the entry of the contract the case holds. Where the case expects a fault, the fault comes from that entry.
  - `checks`: what is tried; `["envelope"]` tries the envelope alone, and proves nothing about a marker, a key or a record.
  - `about`: one sentence.
  - `carries`: the hail/1 cases whose intent this case carries, by their folder in this repository.
  - `changed`: where the result differs from hail/1's, why.
  - `rules-held`: the newest rules file that the reader of the case holds; where it is absent, 1. A case that says 2, in
    any folder, is read by a reader that holds `spec/rules-1.toml` and `spec/rules-2.toml`: it reads a GOVERNANCE that
    states rules-version 2 under the second. A case without it is one of a reader that holds rules-version 1 alone: to
    that reader such a hail is of a later version.
  - `[[under-rules-1]]`, on a case of `envelope/` that the envelope passes: each fault, with `code` and `location`,
    that the rules of one hail of rules-version 1 give the same file. The envelope takes what a later rules-version
    may use; this says what the present one makes of it. Where the table is absent, those rules add nothing.
- `expect.toml`, format 3:
  - `verdict`: `pass`, `refuse` or `not-judged`.
  - `fault-count` and `[[faults]]`: every proven fault, in order, each with `code` and `location`.
  - `[[not-judged]]`: every cause for which the reader cannot judge, each with `code` and `location`.
  - `reports`: the notices of checks left out because an earlier fault took their input away, in order.
  - `file-sha256`: the SHA-256 of `input.hail`.

Format 3 compares codes and locations. It fixes no wording of a fault line.

## What an expected result means

The contract binds here, not this page:

- Verdict, exit, how often a code is given and the order of faults: `spec/contract.toml`, `result`.
- The locations and the lines they stand for: `spec/envelope.toml`, `location`.
- The notices, when each is given and what is then left unchecked: `spec/envelope.toml`, `report`.

## A case of a record

- `record.toml`: the record as a reader holds it.
  - `complete`: whether the reader holds every commit back to the first.
  - `[pin]`, where the reader holds one: `record-id`, and `root-keys` where it pinned them.
  - `[[commit]]`, in order, each the one parent of the next: `id`, and `[[commit.adds]]` with the `path` of a file
    in the record and the `file` of this case that holds its bytes.
- `files/`: the files, byte for byte. Their signature blocks are real. The keys that made them come from seeds
  written in `tools/make_record_cases.py`; they guard nothing.
- `case.toml`: `rule`, `checks = ["record"]`, `about`, `carries`, `changed` as above; and `fact`, the fact of the
  rule that is the first not to hold, where the case expects a code from a rule.
- `expect.toml`, format `record-1`:
  - `inputs-sha256`: the SHA-256 of `record.toml` followed by the files in the order of their `adds`.
  - `verdict`: `read`, or `halt` with `halt`, the one code for which nothing of the record is judged.
  - `record-id` and `head`.
  - `[[hail]]`, in the order of landing, for every GOVERNANCE and SELF-GOVERNANCE hail and for the file that stops
    the reading: `id`, or `path` where the id cannot be read; `sha256`; `result`, one of `stands`, `void`,
    `not-judged`; `code`; and `by`, the id of the hail that made it void, where one did. A case on other hails
    names every hail of its record. A hail that is no governing hail and stands states `cover`, one of `signed`,
    `vouched`, `unsigned`; and, where it is signed or vouched for, `signer`, who covers it, and `keys`, the keys
    whose signatures on it count, in the order of their bytes. A reader's result agrees on every hail a case
    names.
  - `[own]`, where the case states it: the standing SELF-GOVERNANCE hail of each person.
  - `[[key]]`, where the case states them: every key in force at the head, with `holder`, `public` and `namespaces`.
  - `matters`, where the case states them: how many matters the record has at the head; and `[[matter]]` for each, in
    the order in which they were opened: `id` and `sha256` of the hail that opened it, `name`, `title`, `status`
    (`open` or `closed`), and where it has them `team`, `parent` (a reference), `serves` (references) and `tags`,
    each list in the order in which its entries came. A case on a matter states them.
  - `asks`, where the case states them: how many asks for a decision the record has at the head; and `[[ask]]` for each,
    in the order in which they landed: `id` and `sha256` of the ask, `state` (`open`, `closed`, `expired` or
    `withdrawn`), and where it has them `decision` (a reference to the decision in force), `claim` (a reference to the
    WILCO that claimed that decision), `lapsed = true` and `taker` (the member who has taken the ask up). A case on an
    ask or a decision states them.
  - `stops`, where the case states them: how many stops are in force at the head; and `[[stop]]` for each, in the order
    in which they landed: `id` and `sha256`. A case on a STOP states them.
  - `away`, where the case states it: whether the principal of the organisation's team is away at the head. A case on an
    AWAY or a BACK states it.
  - `owed`, where the case states it: how many things are owed at the head; and `[[due]]` for each, hail by hail in the
    order of landing, for each hail those it is to in the order of its `to`: `id` and `sha256` of the hail, `by`
    (an address, or the word `owner`), and `what`, one of `received`, `answer`, `wilco`, `done`, `decision`.
  - `sessions`, where the case states them: how many sessions of bots are running at the head; and `[[session]]` for
    each, in the order in which their STARTs landed: `bot`, `session` (its value), `id` and `sha256` of the START that
    started it, and `holds`, the matters it holds (references; a matter of another record with the id of its record
    before it), in the order in which its CLAIMs of them landed. A case on a session states them.
  - `checkpoints`, where the case states them: how many checkpoints of usage count at the head; and `[[checkpoint]]`
    for each, in the order in which they landed: `id` and `sha256` of the USAGE hail, `bot`, `session`, `by` (its
    sender), `mode`, where it names one `matter` (a reference, written as `holds` writes one), `re` (references), `at` (the end of its window where
    it states one, and else the time it was written at), `adds` (model by model and counter by counter, what the
    checkpoint adds) and `marks` (`mode-mix`, `counter-reset`, in that order). A case on a USAGE states them.
  - `submissions`, where the case states them: how many submissions the record has at the head; and `[[submission]]`
    for each, in the order in which they landed: `id` and `sha256` of the REQUEST, `head` (its first source), `matter` (a
    reference), `withdrawn = true` where it is, `ready` (references to the verdicts on it that are in force and say ready,
    in the order in which they landed) and, where one stands, `claim` (a reference to the merge claim). A case on a
    submission, a verdict or a merge claim states them.
  - `[[holds]]`, where the case asks who holds an act of hailing at the head: `who`, `act`, `to`, where the question
    needs them `marker` and `re` (a reference), and `holds`, true or false. A reader answers each row as the case does.

Since the fifth area a case of a record may hold more:

- in `record.toml`: `last-head` in `[pin]`, the id of the commit at which the reader last read the record; `parents = 2`
  on a `[[commit]]` that has two parents; `[[commit.changes]]`, a `path` under `events/` whose bytes a later commit
  changes, with the `file` of the new bytes; and `[[commit.removes]]`, a `path` that a later commit takes away. A file
  under `events/assets/` among the `adds` is a picture: replay does not read it.
- in `expect.toml`: `merge`, the id of the commit with two parents at which the reading stopped; `changed`, how many
  paths under `events/` were changed or taken away without a redaction that allows it, and `[[mutated]]` for each:
  `path`, `commit`, and `what` (`changed` or `taken away`); `redactions`, how many REDACTIONs stand, and `[[redaction]]`
  for each in the order of landing: `id` and `sha256` of the REDACTION and `takes`, a reference to the hail it takes or
  the path and hash of the picture; and `[profiles]`, the profile of each person and team of the record at the head, a
  reference by its subject. A case on a merge, a change, a redaction or a profile states them.

What these mean: `spec/rules-1.toml`, `define.replay-result`.

## A case of what is read off a code repository

- `record.toml` and `files/`: a record, as a case of a record holds it.
- `code.toml`: a code repository as a check is given it (`define.code-repository`).
  - `name`: the name by which the record lists it among the places of a team. `default-branch`, and `head`, the id
    of the commit at the head of that branch; either may be absent.
  - `[[commit]]`: `id`; `parents`, in their order; `tree`, the name of a tree of this file; `author` and `committer`,
    the addresses that the commit states; `trailers`; and `signed-by`, the public key whose signature on the commit
    verifies. `signature = "bad"` says that the commit carries a signature which counts for nothing: it does not
    verify, or it is one of several. A commit with neither is not signed.
  - `[tree."<name>"]`: every path of the tree, each `{ kind = "file", text = ... }`, `{ kind = "link" }` or
    `{ kind = "submodule" }`.
- `ask.toml`: what is asked. `check` is one of `repository`, `merge`, `tier`, `push`. `at`, where it is there, is the
  commit up to which the record is given; else all of it is given.
  - `merge`: `to`, the commit that the default branch moves to; and `asked`, `guard` or `later`.
  - `tier`: `of`, the head whose change is asked about; and `matter`, the matter of its submission, where it has one.
  - `push`: `who`, a holder; and `branch`, the full name of a branch.
- `case.toml`: `entry`, the check or the define the case is about; `fact`, where the case expects a refusal;
  `checks = ["code"]`; `about`.
- `expect.toml`, format `code-1`:
  - `inputs-sha256`: the SHA-256 of `record.toml`, `code.toml` and `ask.toml`, followed by the files of the record in
    the order of their `adds`.
  - `verdict`: `allowed`; or `refused`, with `check`, `fact` and `code`: the check whose fact was the first not to
    hold, that fact, and its code; or `told`, with `tier` (`critical` or `standard`) or `holds` (true or false), where
    a tier or who holds forge.push is asked and the check repository holds.

What these mean: `spec/rules-1.toml`, its fourth part; readable in `spec/hail-2-draft-code.md`.

## A case of the tree of a record

- `record.toml` and `files/`: a record, as a case of a record holds it. What its commits put under `events/` is the part
  of the tree that lies there.
- `tree.toml`: what the tree at the head of the record holds beside that. `[[file]]`: `path`, and `file`, the file of
  this case that holds its bytes; `kind`, where the path is no regular file: `link` (with `file`, where the case states
  the bytes that git keeps for the link) or `submodule`.
- `ask.toml`: `check`, one of `checkpoints`, `filing`, `sources`; and for `sources` the `hail` whose sources are asked,
  by its id.
- `filing.toml`, where a filing is asked: `by`, the holder who brings the commits; and `[[commit]]`, in order: `id`;
  `parents`, where it has not one; `parent`, the id of its one parent where that is not the commit before it; and
  `[[commit.adds]]`, `[[commit.changes]]` and `[[commit.removes]]`, each with `path`, and with `file` or `kind` as in
  `tree.toml`. A commit of a filing lists every path that it adds, changes or takes away, the checkpoints among them.
- `repos.toml`, where sources are asked: what the reader holds of the repositories. `[[repository]]`: `name`;
  `[[repository.commit]]` with `id`, `parents` and `tree`, the name of a tree; `[[repository.object]]` with `id` and
  `kind`, an object that is no commit; and `[repository.tree.<name>]`, path by path: `{ kind = "file", text = ... }`,
  `{ kind = "file", hex = ... }` for bytes that are no text, `{ kind = "link" }` or `{ kind = "submodule" }`. A
  repository that the reader does not hold is not listed; a commit that it does not hold is in no list.
- `case.toml`: `entry`, the check or the define the case is about; `fact`, where the case expects a refusal;
  `checks = ["tree"]`; `about`.
- `expect.toml`, format `tree-1`:
  - `inputs-sha256`: the SHA-256 over every other file of the case but `case.toml`, in the order of the bytes of their
    names, each as its name, a byte of the value zero, and its bytes.
  - `verdict`: `allowed`; or `refused`, with `check`, `fact` and `code`, and for the check sources `source`, the
    number of the source that broke the fact; or `not-judged`, with `code`: the check could not be asked, and says why.

What these mean: the fifth part of `spec/rules-1.toml`. The ledger of this part is held by `check_tree.py` (T5).
