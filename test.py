"""Independent decimal sums, SIMD boundaries, overflow and parallel splits."""
import os
import random
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
binary = root / 'out' / 'cleversum'
rng = random.Random(241212)
tests = 0


def check(body, expected, *flags):
    global tests
    (folder / 'input').write_bytes(body)
    p = subprocess.run([binary, 'input', *map(str, flags)], cwd=folder,
                       env=dict(os.environ, CLEVER_ROOT=str(folder)), capture_output=True)
    if expected is None:
        assert p.returncode == 2 and not p.stdout, (body[:80], p)
    else:
        assert p.returncode == 0 and p.stdout == f'{expected}\n'.encode(), (body[:80], p, expected)
    tests += 1


def compare(body, sep, col, jobs):
    total = sum(int((line.split(sep) + [b''] * col)[col - 1] or b'0')
                for line in body.splitlines())
    check(body, total, col, sep.decode(), jobs)


with TemporaryDirectory() as tmp:
    folder = Path(tmp).resolve()
    check(b'', 0)
    check(b',,17,\nfoo,bar,3\nfoo\n,,2', 22)
    check(b',,\r\n,,001\r\n,,00002', 3)
    check(b',,18446744073709551615', 2**64 - 1)
    check(b',,18446744073709551616', None)
    check(b',,18446744073709551615\n,,1', None)
    check(b'a,b,1q23,d', None)
    for n in range(64):
        check(b'x' * n + b',hello,23456,m\nfoo,bar,17,' + b't' * 111, 23473)
    for sep in [b',', b'\t', b'|']:
        for col in [1, 2, 3, 7]:
            rows = []
            for _ in range(2000):
                cells = [str(rng.randrange(100000000)).encode() if j == col
                         else b'a' * rng.randrange(40) for j in range(1, rng.randrange(1, 11))]
                rows.append(sep.join(cells))
            compare(b'\r\n'.join(rows), sep, col, 1)
    long = b'fld,desc,12,hello\n' * 80000 + b'long,' + b'x' * 2000000 + b',3,x\n,,55'
    for jobs in [1, 2, 3, 4, 8, 16, 32, 64]:
        compare(long, b',', 3, jobs)
    check(long + b'x', None)
    check(long + b'\n,,18446744073709551615', None)

print(tests, 'tests passed')
