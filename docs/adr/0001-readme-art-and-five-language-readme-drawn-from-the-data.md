<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# 1. README art and five-language README drawn from the data; numbers locked by tests

- Status: accepted
- Date: 2026-12-22

## Context

Version 1.0.0 is cited by DOI, and its SHA-256 chain seals `code/`, `tests/`, `harness/`, `data/` and
`output/results.json` (64 files). The README, `assets/`, `docs/`, `.github/` and anything outside those globs are not
under the seal, so nothing stops a number in the README or in a picture from drifting away from the results. The README
existed only in English, without a banner, finding cards, a chart or a terminal recording, and several of its sentences
said more or less than the recorded runs show:

1. It said the Cyber Verification Program "buys fewer interruptions, not measurably more intelligence". The runs compare two
   models inside one tier; none was made outside the tier, and the planted-bug review hit its ceiling, so it cannot rank
   the models.
2. It said "three reviews did not move either weekly pointer". The readings show two blocks of three: the Fable block
   and the Opus block each left both readings unchanged.
3. Its expected output showed `results written: output/results.json`; the script prints the absolute path.
4. It said users report stops of Mythos 5.1, which this repository does not record, and carried a note that the repository
   goes up before the article, which is now online.

## Decision

1. **The README and its art are drawn from the data.** `assets/brand/make_brand.py` reads `output/results.json`,
   `output/provenance.json` and the quota readings, and writes `facts.json`, the banner, four finding cards and a chart in
   five languages (en, pt-BR, es, it, he) and two themes. No number is typed in the script.
2. **The test lives in `tests_readme/`, not in `tests/`.** `tests/*.py` is under the seal: a new file there changes the
   chain hash that `output/` and the README print. `tests_readme/test_brand_numbers.py` locks `facts.json`, every
   picture byte for byte, the headline numbers in each of the five READMEs, the claims about the stop notice and the
   fallback events in `data/runs/`, and the structural parity of the five files. The CI runs it as a separate step.
3. **Nothing sealed changes.** `python -I make_provenance.py --verify` prints the same chain hash and file count before and
   after this change. The recordings in `assets/demo/` print that hash, so they are outside the seal and are recorded
   last.
4. **Claims are reduced to what the runs support.** The sentences above are rewritten or removed; the README now states
   that no run was made outside the tier, that the pre-registration order is self-attested and that no quota reading
   from before the Mythos review block is in the data.

## Alternatives considered

- Put the new test in `tests/`: rejected, it would change the chain hash and the published seal.
- Reseal and cut a new version for a documentation change: rejected, the DOI and the article keep pointing to the bytes
  they describe.
- Leave the numbers in the README typed by hand: rejected, nothing would fail when they drift.

## Consequences

- A change to a result that is not reflected in the pictures and the five READMEs turns `tests_readme/` red.
- The suite is not part of `python run_all.py`; it runs with `python -m unittest discover -s tests_readme` and in the CI.
- Translations are read by other models and checked against the data, but they are not sealed; parity of numbers,
  link targets and structure is what the test enforces.
