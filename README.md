# hail conformance data

Two suites stand here. Each case names the rule it holds and gives the expected result; no implementation is the
reference.

## The hail/2 draft: `hail-2/`

The cases of `hail/2-draft`, rules-versions 1 and 2. The cases of rules-version 1 were published as v0.2.0. 33 cases
more hold rules-version 2 (governance 9, record 20, tree 4); each says `rules-held = 2` in its `case.toml`, and the
suite's README says how a reader takes that. The contract they hold is in
[shoalmark/hail](https://github.com/shoalmark/hail), `spec/`. How a case is laid out is in
[hail-2/README.md](hail-2/README.md). The draft is not locked.

[SHA256SUMS-hail-2](SHA256SUMS-hail-2) gives the sha256 of every file under `hail-2/`, 15,076 files. To check the
suite, run `sha256sum -c SHA256SUMS-hail-2` from this repository's root (on macOS, `shasum -a 256 -c`).

What has been run against it for v0.2.0:
- `hail` 0.2.0 gives the expected result on all 786 record cases.
- The Lean 4 oracle of [shoalmark/hail-proofs](https://github.com/shoalmark/hail-proofs) runs the cases of the rules
  its list names, and no others. It holds 616 of the 786 record cases. Those are every case of its 88 listed rules
  but for 9, each named in its README with the reason. 23 rules are not modelled yet. The list, the 9 and the 23 are
  in that repository, and this suite claims no more for the oracle than the list gives. hail/2 is not locked before
  the oracle holds the whole suite.

For rules-version 2, the six checkers of [shoalmark/hail](https://github.com/shoalmark/hail), `tools/hailspec/`, give
the expected result on its 33 cases. No released `hail` reads rules-version 2 yet.

A few files under `hail-2/` still name this repository by its earlier name, `hail-tests`. The cases are kept byte
for byte as they were checked.

## hail/1, third edition

This branch holds the vectors of hail/1's third edition, signed by the Owner's merge into `main`.

The current third-edition cases are in [edition-3/](edition-3/README.md).
Each case names the rule it holds. Current expected
faults have separate codes and locations, with exact lines or required repair content as that suite's README defines. The changed-case
manifest selects exactly the cases for the second implementation; there is no claim that a historical
runner already understands these data files.

The 519 original top-level case folders remain byte for byte as the compatibility corpus at vector
commit `ec89972a0e06909b0da2de946b72ae4ade82dfee`, interpreted against text commit
`c22b52e104d52dc8dcc9ee362a872b844dbe9ecd`. They preserve the earlier draft's pointer form, signature
and sealing fixtures, and single-fault expectations. They are not current third-edition filing tests.
Their original README and data contract remain available at that same vector pin. Select that text
explicitly when running them; do not feed them to the new-edition parser by guessing from their bytes.
A stage-B runner must select the suite rather than recursively treating every directory as an old case.

The third edition changes neither the historical fixture bytes nor their signatures. Current form
examples and new expectations are in that directory. No current expectation is derived
from what the old implementation happens to accept. Both repositories disable line-end conversion.
