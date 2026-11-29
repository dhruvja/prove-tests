# prove-tests

Diff-scoped mechanical test and code-quality verification for AI coding agents across TypeScript, Rust, Python, and Swift.

AI agents often leave dead helpers behind and write tests that pass without exercising the change. `prove-tests` runs five mechanical checks strictly on lines added or modified against your base branch, paired with a structured smell review and an optional blind adversarial pass for high-risk logic.

## Install

Install with the skills CLI:

```bash
npx skills add dhruvja/prove-tests
```

Or clone and symlink `skills/prove-tests` manually:

```bash
git clone https://github.com/dhruvja/prove-tests.git
ln -s "$(pwd)/prove-tests/skills/prove-tests" ~/.agents/skills/prove-tests
# For Claude Code:
ln -s "$(pwd)/prove-tests/skills/prove-tests" ~/.claude/skills/prove-tests
```

## Example output

Running `prove.py all --base ts-base --path fixtures/ts` catches dead code, a hidden Stryker suppression, tests that still pass after reverting production changes, an unpinned `>=` boundary mutant, and uncovered lines in 3.9s:

```markdown
# prove-tests: fixtures/ts vs ts-base (ts, 3.9s)

## Unused code added (4)
- src/seasonal-coupons.ts `(file)` (knip:files)
- package.json:19 `dayjs` (knip:dependencies)
- src/tiers.ts:11 `nextTierThresholdCents` (knip:exports)
- src/coupons.ts:21 `normalizeCouponCode` (tsc:TS6133)

## Check suppressions added (1)
- src/cart.ts:16 mutation: `// Stryker disable next-line all: coupon math is covered in coupons.test.ts`

## Tests that still pass with the change reverted (3)
Checked 14 new or changed tests: 4 failed, 7 compile_only, 3 still_passes.
- src/cart.test.ts > cartTotal > rounds tax to the nearest cent
- src/tiers.test.ts > tiered discounts > discounts a cart that reaches the top tier
- src/tiers.test.ts > tiered discounts > applies the tier discount before adding tax

## Mutants no test kills (27 of 55; 28 killed)
2 on lines tests run (weak assertions):
- src/coupons.ts:15 ConditionalExpression: false
- src/tiers.ts:7 EqualityOperator: subtotalCents > t.minSubtotalCents
25 on code no test runs: src/coupons.ts (4, lines 15-22), src/seasonal-coupons.ts (12, lines 3-9), src/tiers.ts (9, lines 11-12)

## Changed lines no test runs (5)
- src/coupons.ts: 16, 22
- src/seasonal-coupons.ts: 3, 9
- src/tiers.ts: 12
```

## What it checks

- `unused`: finds dead files, exports, locals, imports, and unused manifest dependencies introduced by a branch.
- `suppress`: flags newly added lint, coverage, mutation, type, and test-skip suppressions in source and config diffs.
- `revert`: reruns changed tests in a detached git worktree with production code reverted to the merge base to catch tests that pass without proving the change.
- `mutate`: runs diff-scoped mutation testing with Stryker, `cargo-mutants` plus a `>=`/`<=` boundary pass, `mutmut`, or a zero-dependency AST and token fallback.
- `coverage`: reports changed executable lines never hit by tests.
- `smells`: pairs mechanical results with a T1 through T6 smell review recorded through `prove.py triage`.
- Blind adversarial pass: documented in [skills/prove-tests/references/blind-adversarial.md](skills/prove-tests/references/blind-adversarial.md) for money, auth, state-machine, and on-chain changes, because mutation testing cannot mutate checks the implementer forgot to write.

## Quick start

Check tool availability in your project:

```bash
python3 skills/prove-tests/scripts/prove.py doctor --path /path/to/project
```

Run fast checks without mutation testing:

```bash
python3 skills/prove-tests/scripts/prove.py fast --base main --path /path/to/project --out /tmp/prove.json
```

Run all checks including diff-scoped mutation testing:

```bash
python3 skills/prove-tests/scripts/prove.py all --base main --path /path/to/project --out /tmp/prove.json
```

Scope mutation testing on mixed UI and logic branches:

```bash
python3 skills/prove-tests/scripts/prove.py mutate --base main --path /path/to/project --mutate-only 'src/pricing/**' --max-mutants 40
```

Record triage decisions and enforce a strict gate:

```bash
python3 skills/prove-tests/scripts/prove.py triage --out /tmp/prove.json --accept mutants:0 --reason "Equivalent boundary because count is always positive"
python3 skills/prove-tests/scripts/prove.py triage --out /tmp/prove.json --mark-smells-reviewed
python3 skills/prove-tests/scripts/prove.py all --base main --path /path/to/project --out /tmp/prove.json --strict
```

## Compatibility

| Language | Unused | Tests and revert | Mutation | Coverage |
| --- | --- | --- | --- | --- |
| TypeScript / JavaScript | `knip`, `tsc` | Vitest, `tsc` | Stryker | Vitest v8 LCOV |
| Rust | `cargo clippy`, `cargo-machete`, module tree | `cargo test` | `cargo-mutants` plus boundary pass | `cargo llvm-cov` |
| Python | `ruff`, `vulture`, import scan | `pytest` or stdlib `unittest` | `mutmut` or built-in token fallback | `coverage.py` |
| Swift | Periphery, `Package.swift` manifest scan | Swift Testing, XCTest | Built-in token fallback | `llvm-cov` |

Current gaps: Jest, Mocha, Go, and JVM runners do not have built-in adapters yet. See [skills/prove-tests/references/adapters.md](skills/prove-tests/references/adapters.md) to add a new language adapter.

## Reproducing the fixture benchmark

This repository ships baseline and head tags for all four language fixtures. After installing a fixture's dependencies, run `prove.py` and `score.py`:

```bash
python3 -B skills/prove-tests/scripts/prove.py all --base ts-base --path fixtures/ts --out /tmp/ts.json
python3 -B score.py fixtures/ts --report /tmp/ts.json
```

Run the zero-dependency unit suite directly with Python 3.9+:

```bash
python3 -B skills/prove-tests/scripts/test_prove.py -v
```

## License

MIT
