import os
from math import gcd, isqrt, prod

# Primes up to 1000 (sieve) and their product. One gcd against the
# primorial strips every prime factor <= 1000 in C speed.
_sieve = bytearray(b"\x01") * 1001
_sieve[0:2] = b"\x00\x00"
for _i in range(2, 32):
    if _sieve[_i]:
        _sieve[_i * _i :: _i] = b"\x00" * len(_sieve[_i * _i :: _i])
PRIMES = [i for i in range(1001) if _sieve[i]]
PRIMORIAL = prod(PRIMES)
del _sieve, _i


def is_prime(n):
    # Caller guarantees n has no prime factor <= 1000.
    if n < 1000000:
        return n > 1
    d = n - 1
    s = 1
    d >>= 1
    while not d & 1:
        d >>= 1
        s += 1
    # Deterministic for n < 2**64 (Sinclair base set); the smaller
    # set is deterministic for n < 4759123141.
    bases = (2, 7, 61) if n < 4759123141 else (
        2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        if a >= n:
            a %= n
            if a == 0:
                continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    # Pollard-Brent, gcd batched over 128 steps; deterministic
    # restarts. Inner loops unrolled x4 with q reduced mod n only
    # every 4th step: measured ~7% faster than the plain loop on
    # 24 semiprimes with 29-31-bit factors (458 vs 493 ms), and
    # batch 128 beat 16/32/64 in the same benchmark.
    c = 1
    while True:
        y = 2
        g = 1
        r = 1
        x = 0
        ys = 0
        while g == 1:
            x = y
            for _ in range(r >> 2):
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
            for _ in range(r & 3):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k
                if lim > 128:
                    lim = 128
                q = 1
                for _ in range(lim >> 2):
                    y = (y * y + c) % n
                    q = q * (x - y)
                    y = (y * y + c) % n
                    q = q * (x - y)
                    y = (y * y + c) % n
                    q = q * (x - y)
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                for _ in range(lim & 3):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            # Backtrack one step at a time to isolate the factor.
            while True:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
                if g > 1:
                    break
        if g != n:
            return g
        c += 1


def collect(n, out):
    stack = [n]
    while stack:
        n = stack.pop()
        if n == 1:
            continue
        if is_prime(n):
            out.append(n)
            continue
        r = isqrt(n)
        if r * r == n:
            stack.append(r)
            stack.append(r)
            continue
        # Perfect cube check (float root, verified exactly).
        r = round(n ** (1.0 / 3.0))
        for cand in (r - 2, r - 1, r, r + 1, r + 2):
            if cand > 1 and cand * cand * cand == n:
                stack.append(cand)
                stack.append(cand * cand)
                break
        else:
            d = rho(n)
            stack.append(d)
            stack.append(n // d)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read().split()
    nums = list(map(int, data[1:]))
    lines = []
    for n in nums:
        out = []
        g = gcd(n, PRIMORIAL)
        if g > 1:
            for p in PRIMES:
                if g == 1:
                    break
                if p * p > g:
                    while n % g == 0:
                        n //= g
                        out.append(g)
                    break
                if g % p == 0:
                    while n % p == 0:
                        n //= p
                        out.append(p)
                    g //= p
        if n > 1:
            collect(n, out)
        out.sort()
        lines.append(" ".join(map(str, out)))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write("\n".join(lines))
        if lines:
            f.write("\n")


if __name__ == "__main__":
    main()
