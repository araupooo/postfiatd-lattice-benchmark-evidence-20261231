# Index

| Claim | Harness case(s) | Source |
| --- | --- | --- |
| n=256, q=3329 ring parameters | fips-params, q-factor-form | NIST FIPS 203 |
| zeta=17 primitive 256th root mod 3329 | zeta-order-256 | NIST FIPS 203; harness arithmetic |
| Naive negacyclic product correctness | zero-product, identity-product, negacyclic-wrap, commutativity-fips, coeff-range | harness.py model |
| Accumulator bounds | accumulator-bound-u32, accumulator-bound-i64, centered-bound | harness.py arithmetic |
| Operation-count model | naive-op-count, ntt-butterfly-count, ntt-pointwise-count, op-count-ratio | harness.py count model (not timing) |
| Complete NTT correctness over 998244353 | ntt-eq-naive-8/16/64/256, ntt-roundtrip-8/16/64/256, ntt-prime-form, ntt-root-order | harness.py model |
| Constant-time comparison step count | ct-compare-equal, ct-compare-position-independent | harness.py model only |
| Coefficient closure and reduction | reduction-idempotent, addition-closure, subtraction-closure | harness.py model |
| Upstream pin resolves | logs/upstream-pin.log | verify_upstream.sh; postfiatorg/postfiatd commit 0085a1ff885d6a446369cf73a4430f75af22be55 |
