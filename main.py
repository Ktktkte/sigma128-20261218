import os
import sys
from math import gcd, isqrt

BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def small_primes(limit=1000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * ((limit - i * i) // i + 1)
    return [i for i in range(limit + 1) if sieve[i]]


PRIMES = small_primes()


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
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


def pollard(n):
    if n % 2 == 0:
        return 2
    attempt = 0
    while True:
        y = 2 + attempt
        c = 1 + attempt
        m = 128
        g = r = q = 1
        x = ys = 0
        while g == 1 and r <= 1 << 22:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if 1 < g < n:
            return g
        attempt += 1


def fermat(n, limit=128):
    a = isqrt(n)
    if a * a == n:
        return a
    a += 1
    b2 = a * a - n
    for _ in range(limit):
        b = isqrt(b2)
        if b * b == b2 and a - b > 1:
            return a - b
        b2 += 2 * a + 1
        a += 1
    return None


def collect(n, fac):
    if n == 1:
        return
    if is_prime(n):
        fac[n] = fac.get(n, 0) + 1
        return
    s = isqrt(n)
    if s * s == n:
        collect(s, fac)
        collect(s, fac)
        return
    d = fermat(n) if n & 1 else None
    if d is None:
        d = pollard(n)
    collect(d, fac)
    collect(n // d, fac)


def sigma(x):
    n = x
    fac = {}
    for p in PRIMES:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            fac[p] = e
            if n == 1:
                break
    if n > 1:
        collect(n, fac)
    out = 1
    for p, e in fac.items():
        out *= (pow(p, e + 1) - 1) // (p - 1)
    return out


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    cache = {}
    lines = []
    for x in nums[1 : 1 + nums[0]]:
        v = cache.get(x)
        if v is None:
            v = sigma(x)
            cache[x] = v
        lines.append(str(v))
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        pass
    if not names:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        result = solve(f.read())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
