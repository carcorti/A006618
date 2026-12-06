#!/usr/bin/env python3
"""Reconstruct and check the A006618 data from the retained exact inputs."""

import csv
import hashlib
from itertools import combinations
import os
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
MANIFEST = 'SHA256.txt'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_inventory():
    expected = {}
    for line in (ROOT / MANIFEST).read_text(encoding='ascii').splitlines():
        digest, name = line.split('  ', 1)
        require(re.fullmatch(r'[0-9a-f]{64}', digest) and name not in expected,
                f'invalid manifest record: {name}')
        expected[name] = digest

    directories = {parent for name in expected for parent in Path(name).parents
                   if parent != Path('.')}
    actual = {}
    seen_directories = set()
    for location, dirnames, filenames in os.walk(ROOT):
        directory = Path(location)
        if directory == ROOT and '.git' in dirnames:
            git = ROOT / '.git'
            require(not git.is_symlink() and (git / 'HEAD').is_file()
                    and (git / 'objects').is_dir() and (git / 'refs').is_dir(),
                    'invalid clone metadata')
            dirnames.remove('.git')
        for name in dirnames + filenames:
            path = directory / name
            require(not path.is_symlink(), f'symlink in payload: {path.name}')
            relative = path.relative_to(ROOT)
            if path.is_dir():
                seen_directories.add(relative)
            elif relative.as_posix() != MANIFEST:
                require(path.is_file(), f'nonregular payload file: {relative}')
                actual[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()

    require(seen_directories == directories, 'payload directory mismatch')
    require(actual.keys() == expected.keys(),
            f'payload paths differ: {sorted(actual.keys() ^ expected.keys())}')
    for name in expected:
        require(actual[name] == expected[name], f'checksum mismatch: {name}')


def read_inputs():
    with (ROOT / 'data/inputs.tsv').open(encoding='ascii', newline='') as stream:
        reader = csv.reader(stream, delimiter='\t')
        require(next(reader, None) == ['source', 'rows', 'columns', 'quantity', 'value'],
                'source table header')
        values = {}
        for source, rows, columns, quantity, value in reader:
            key = (source, int(rows), int(columns), quantity)
            require(key not in values, f'duplicate source record: {key}')
            values[key] = int(value)

    historical = {('OEIS-A006618', n, n + 1, 'threshold') for n in range(3, 11)}
    diagonal = {('Kay-A.3', n, n + 1, 'maximum') for n in range(4, 15)}
    parent_cell = ('A006619-v1.0.1', 14, 16, 'maximum')
    auxiliary = ('Kay-A.3', 13, 16, 'maximum')
    require(values.keys() == historical | diagonal | {parent_cell, auxiliary},
            'source table coverage')
    require(values[auxiliary] == 93, 'documented auxiliary bound')
    prefix = {n: values['OEIS-A006618', n, n + 1, 'threshold'] for n in range(3, 11)}
    maxima = {n: values['Kay-A.3', n, n + 1, 'maximum'] for n in range(4, 15)}
    require(all(prefix[n] == maxima[n] + 1 for n in range(4, 11)), 'Kay/OEIS overlap')
    return prefix, maxima, values[parent_cell]


def reconstruct():
    terms, maxima, parent_maximum = read_inputs()
    terms.update({n: maxima[n] + 1 for n in range(11, 15)})
    rows = [
        ''.join(str(int((v & h).bit_count() % 2 == 0)) for h in range(1, 16))
        + str(int(v == 1))
        for v in range(1, 16)
    ]
    supports = [{i for i, bit in enumerate(row) if bit == '1'} for row in rows]
    require(all(len(row) == 16 for row in rows) and len(rows) == 15, 'witness dimensions')
    require(all(len(left & right) == 3 for left, right in combinations(supports, 2)),
            'witness row-pair intersections')
    weight = sum(map(len, supports))
    upper = 15 * parent_maximum // 14
    require(parent_maximum == 99 and weight == upper == 106, 'witness and deletion bound')
    terms[15] = weight + 1

    bfile = ''.join(f'{n} {terms[n]}\n' for n in range(3, 16)) + '\n'
    afile = (
        '# A006618 documentary witness for n = 15.\n'
        '# Header columns are n, a(n), and witness weight.\n'
        '# The next n rows each contain n+1 binary entries.\n'
        '# The matrix avoids an all-one block on two rows and four columns.\n'
        f'15 {terms[15]} {weight}\n' + '\n'.join(rows) + '\n\n'
    )
    return bfile, afile, maxima, rows


def main():
    verify_inventory()
    bfile, afile, maxima, rows = reconstruct()
    require((ROOT / 'data/b006618.txt').read_bytes() == bfile.encode('ascii'), 'b-file differs')
    require((ROOT / 'data/a006618.txt').read_bytes() == afile.encode('ascii'), 'a-file differs')
    paper = (ROOT / 'paper/A006618_v1.tex').read_text(encoding='utf-8')
    for n in range(11, 15):
        row = fr'{n} & ${n}\times{n+1}$ & {maxima[n]} & {maxima[n]+1} ' + r'\\'
        require(row in paper.splitlines(), f'manuscript table at n={n}')
    witness = '\\begin{verbatim}\n' + '\n'.join(rows) + '\n\\end{verbatim}'
    require(witness in paper, 'manuscript witness differs')
    require(r'\boxed{a(15)=107}' in paper, 'manuscript threshold differs')
    print('PASS: 13 terms, a(11..15) = 68, 77, 87, 99, 107; 106 ones; 105 row pairs')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, UnicodeError) as error:
        raise SystemExit(f'FAIL: {error}') from error
