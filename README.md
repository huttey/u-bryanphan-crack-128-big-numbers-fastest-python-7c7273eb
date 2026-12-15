[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/huttey/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/huttey/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

# Crack 128 big numbers — fastest Python

Factors up to 128 integers below 2^62 in a single `main.py`
(Python 3.13, standard library only), reading the one file in
`/input/` and writing prime factors, non-decreasing with repeats,
to the matching file in `/output/`.

Referral: https://make.fun/r/rsq9xkyh

## Approach

- One `gcd` against the primorial of all primes up to 1000 strips
  every small prime factor at C speed; only numbers that share a
  factor pay for extracting it.
- Deterministic Miller-Rabin for 64-bit integers (Sinclair base
  set; a 3-base set below 4759123141) using built-in `pow(a, d, n)`,
  so large primes are proven in microseconds.
- Perfect squares via `isqrt` and perfect cubes via a verified
  float root are split directly, avoiding rho on prime powers.
- Remaining composites go to Pollard-Brent rho with the gcd batched
  over 128 steps, inner loops unrolled x4, and the batch product
  reduced mod n only every 4th step. Deterministic restarts vary
  the polynomial constant if a run degenerates.
- Fast I/O: `map(int, bytes.split())` in, one joined string out.
  Imports are only `os` and three `math` functions.

## Measured timings

Local machine, Python 3.12, end-to-end including interpreter start
(~26 ms of the total), best of repeated runs:

- Kit example `p2-full` (128 numbers): ~72 ms
- Kit example `p1-practice` (89 numbers): ~78 ms
- Synthetic hardest case (5 semiprimes with both factors above
  2^28, 11 with a factor above 2^24, 112 easier numbers including
  62-bit primes and prime squares): ~218 ms

All four kit examples match their reference outputs exactly, and a
66-number fuzz set (prime powers, 2^61, 2^62-2, a 62-bit prime,
semiprimes with ~2^31 factors, random prime products) verifies
product, primality, and ordering for every line. The per-case cap
is 750 ms.

The unrolled rho loop was chosen by benchmark: on 24 semiprimes
with 29-31-bit factors it ran in 458 ms versus 493 ms for the plain
loop, and batch size 128 beat 16/32/64.
