# Lattice polynomial arithmetic benchmarking and remediation

## Scope and limits

This repository contains a standard-library-only Python model. It does not execute postfiatd, does not execute any ML-KEM implementation, and does not measure wall-clock or cycle timing on target hardware. Operation counts are a deterministic cost model, not a benchmark result. Any production remediation decision requires cycle-accurate measurement on the deployment target with the actual implementation.

Pinned upstream reference commit: `0085a1ff885d6a446369cf73a4430f75af22be55` (postfiatorg/postfiatd). `verify_upstream.sh` checks that this commit resolves through the GitHub API. No source line in that tree is claimed to implement ML-KEM polynomial arithmetic; the pin is an upstream reference point only.

Primary parameter source: NIST FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard. The model uses its ring parameters n = 256 and q = 3329, with zeta = 17.

## Claims checked by harness.py

1. Ring parameters: n = 256, q = 3329 = 13*256 + 1, and 17 is a primitive 256th root of unity modulo 3329 (17^128 = -1 mod 3329). Because q - 1 = 13*256, q does not admit a primitive 512th root of unity, so a complete negacyclic NTT at n = 256 is unavailable; FIPS 203 therefore uses an incomplete NTT. The harness models naive negacyclic multiplication directly in R_q = Z_q[x]/(x^256 + 1).
2. Naive negacyclic correctness (model): zero and identity products, x^255 * x = -1 wrap, commutativity on deterministic pseudo-random inputs, and outputs reduced into [0, q).
3. Accumulator bounds: the worst-case unreduced coefficient magnitude with coefficients in [0, q-1] is 256*3328^2 = 2835349504, which fits an unsigned 32-bit accumulator and fits signed 64-bit with wide margin. With centered coefficients bounded by 1664 in magnitude, the bound is 256*1664^2 = 708837376. Remediation implication (model): a 32-bit unsigned accumulator is sufficient for one full naive product at these parameters, but any accumulation across multiple products must re-derive the bound before deferring reduction.
4. Operation-count comparison (model only): naive multiplication uses 65536 coefficient multiplications. A three-transform NTT multiplication at n = 256 uses 3072 butterflies plus 256 pointwise multiplications in the count model. This ratio is not a speedup claim: butterfly cost, modular reduction strategy, memory access, and the incomplete-NTT structure at q = 3329 all change real timing.
5. Complete NTT correctness is checked separately over the NTT-friendly prime 998244353 = 119*2^23 + 1 with primitive root 3: NTT-based cyclic multiplication agrees with naive cyclic multiplication at n = 8, 16, 64, and 256, and inverse(forward(p)) = p at each size. This validates the transform algorithm in the model; it is not evidence about an incomplete NTT modulo 3329.
6. Constant-time comparison (model only): the XOR-accumulate comparison performs exactly 256 steps regardless of mismatch position. This says nothing about compiler output, branch prediction, or cache behavior in a native implementation; remediation requires inspecting generated code and, where relevant, using vetted constant-time primitives.
7. Closure: coefficient addition and subtraction stay in [0, q) after reduction, and reduction is idempotent.

## Remediation guidance derived from the model

- Keep the accumulator bound derivation next to any deferred-reduction code, and re-derive it when accumulating more than one product.
- Do not quote operation-count ratios as performance; benchmark the incomplete NTT against naive multiplication on target hardware with fixed inputs and cycle counters.
- Treat constant-time properties as a code-generation and microarchitecture question, not a source-level step count.
- Pin benchmark inputs deterministically (as the harness does with a seeded LCG) so correctness regressions are reproducible.

## Reproduction

Run `python3 harness.py`. Expected final lines: a `cases=... passed=... failed=0` summary, a full 64-hex-character `results_sha256=...`, and `HARNESS OK`. Unedited output is preserved in `logs/harness.log` after the generate-evidence workflow runs.
