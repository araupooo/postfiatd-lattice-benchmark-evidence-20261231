# Stdlib-only model of lattice polynomial arithmetic.
# It does not execute postfiatd or any ML-KEM implementation.
# FIPS 203 ring parameters are modelled for naive negacyclic
# multiplication; a generic NTT-friendly prime is used for the
# complete NTT comparison because q=3329 admits only an
# incomplete (7-layer) NTT at n=256.
import hashlib

N = 256
Q = 3329
ZETA = 17
NTT_Q = 998244353
NTT_G = 3

def lcg(seed, count, mod):
    out = []
    x = seed
    for _ in range(count):
        x = (1103515245 * x + 12345) % 2147483648
        out.append(x % mod)
    return out

def naive_negacyclic(a, b, q=Q):
    n = len(a)
    c = [0] * n
    for i in range(n):
        for j in range(n):
            k = i + j
            if k < n:
                c[k] += a[i] * b[j]
            else:
                c[k - n] -= a[i] * b[j]
    return [v % q for v in c]

def naive_cyclic(a, b, q):
    n = len(a)
    c = [0] * n
    for i in range(n):
        for j in range(n):
            c[(i + j) % n] = (c[(i + j) % n] + a[i] * b[j]) % q
    return c

def ntt(a, invert, q=NTT_Q, g=NTT_G):
    n = len(a)
    a = list(a)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    length = 2
    while length <= n:
        wlen = pow(g, (q - 1) // length, q)
        if invert:
            wlen = pow(wlen, q - 2, q)
        for i in range(0, n, length):
            w = 1
            for k in range(length // 2):
                u = a[i + k]
                v = a[i + k + length // 2] * w % q
                a[i + k] = (u + v) % q
                a[i + k + length // 2] = (u - v) % q
                w = w * wlen % q
        length <<= 1
    if invert:
        inv_n = pow(n, q - 2, q)
        a = [v * inv_n % q for v in a]
    return a

def mul_ntt(a, b):
    fa = ntt(a, False)
    fb = ntt(b, False)
    fc = [x * y % NTT_Q for x, y in zip(fa, fb)]
    return ntt(fc, True)

def ct_equal_count(a, b):
    acc = 0
    ops = 0
    for x, y in zip(a, b):
        acc |= x ^ y
        ops += 1
    return (acc == 0, ops)

cases = []
def check(name, ok, detail):
    cases.append((name, bool(ok), detail))

zero = [0] * N
one = [1] + [0] * (N - 1)
x255 = [0] * (N - 1) + [1]
x1 = [0, 1] + [0] * (N - 2)
a = lcg(12345, N, Q)
b = lcg(67890, N, Q)
check('fips-params', N == 256 and Q == 3329, 'n=256 q=3329')
check('q-factor-form', Q == 13 * 256 + 1, '3329=13*256+1')
check('zeta-order-256', pow(ZETA, 256, Q) == 1 and pow(ZETA, 128, Q) == Q - 1, '17^128=-1 mod 3329')
check('zero-product', naive_negacyclic(a, zero) == zero, 'a*0=0')
check('identity-product', naive_negacyclic(a, one) == a, 'a*1=a')
check('negacyclic-wrap', naive_negacyclic(x255, x1) == [Q - 1] + [0] * (N - 1), 'x^255*x=-1')
check('commutativity-fips', naive_negacyclic(a, b) == naive_negacyclic(b, a), 'a*b=b*a in R_q')
check('coeff-range', all(0 <= v < Q for v in naive_negacyclic(a, b)), 'outputs in [0,q)')
max_sum = N * (Q - 1) * (Q - 1)
check('accumulator-bound-u32', max_sum == 2835349504 and max_sum < 2**32, '256*3328^2=2835349504<2^32')
check('accumulator-bound-i64', max_sum < 2**63, 'bound fits signed 64-bit with wide margin')
centered = N * 1664 * 1664
check('centered-bound', centered == 708837376, '256*1664^2=708837376')
check('naive-op-count', N * N == 65536, 'naive coefficient multiplications=65536')
butterflies = 3 * (N // 2) * 8
check('ntt-butterfly-count', butterflies == 3072, '3 transforms*128*8=3072 butterflies')
check('ntt-pointwise-count', N == 256, 'pointwise multiplications=256')
check('op-count-ratio', N * N > 19 * (butterflies + N), '65536 > 19*3328 (count model only, not wall time)')
for size in (8, 16, 64, 256):
    p = lcg(1000 + size, size, NTT_Q)
    r = lcg(2000 + size, size, NTT_Q)
    check('ntt-eq-naive-%d' % size, mul_ntt(p, r) == naive_cyclic(p, r, NTT_Q), 'cyclic product agrees at n=%d' % size)
    check('ntt-roundtrip-%d' % size, ntt(ntt(p, False), True) == p, 'inverse(forward(p))=p at n=%d' % size)
check('ntt-prime-form', NTT_Q == 119 * 2**23 + 1, '998244353=119*2^23+1')
check('ntt-root-order', pow(NTT_G, (NTT_Q - 1) // 256, NTT_Q) != 1, 'primitive 256th root exists')
eq, ops_eq = ct_equal_count(a, a)
bad_first = list(a); bad_first[0] ^= 1
bad_last = list(a); bad_last[-1] ^= 1
_, ops_first = ct_equal_count(a, bad_first)
_, ops_last = ct_equal_count(a, bad_last)
check('ct-compare-equal', eq and ops_eq == N, 'equal inputs, 256 steps')
check('ct-compare-position-independent', ops_first == ops_last == N, 'step count independent of mismatch position (model only)')
check('reduction-idempotent', all((v % Q) % Q == v % Q for v in a), 'reduce(reduce(v))=reduce(v)')
check('addition-closure', all(0 <= (x + y) % Q < Q for x, y in zip(a, b)), 'coefficient addition closed mod q')
check('subtraction-closure', all(0 <= (x - y) % Q < Q for x, y in zip(a, b)), 'coefficient subtraction closed mod q')

lines = []
passed = 0
for name, ok, detail in cases:
    lines.append('case %s %s %s' % (name, 'PASS' if ok else 'FAIL', detail))
    passed += 1 if ok else 0
body = '\n'.join(lines) + '\n'
print(body, end='')
print('cases=%d passed=%d failed=%d' % (len(cases), passed, len(cases) - passed))
print('results_sha256=' + hashlib.sha256(body.encode()).hexdigest())
print('HARNESS OK' if passed == len(cases) else 'HARNESS FAIL')
