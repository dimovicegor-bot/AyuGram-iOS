"""Conservative three-way line merge for adjacent, disjoint edits.

No conflict is decided by preferring one branch. Two independent Git diff
algorithms must produce the same result and both input patches must round-trip.
Conflicts over the same base line or the same insertion point remain for review.
"""
from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
import tempfile


@dataclass(frozen=True)
class Edit:
    start: int
    end: int
    lines: tuple


def split_lines(data):
    chunks = data.split(b'\n')
    return [chunk + b'\n' for chunk in chunks[:-1]] + ([chunks[-1]] if chunks[-1] else [])


def apply_edits(base, edits):
    result = []
    pos = 0
    for edit in sorted(edits, key=lambda x: (x.start, x.end)):
        if edit.start < pos or edit.end < edit.start or edit.end > len(base):
            raise ValueError('Overlapping or invalid edit')
        result.extend(base[pos:edit.start])
        result.extend(edit.lines)
        pos = edit.end
    result.extend(base[pos:])
    return b''.join(result)


def extract_edits(base_path, other_path, base, other, algorithm):
    process = subprocess.run(
        ['git', 'diff', '--no-index', '--no-ext-diff', '--no-color', '--unified=0',
         '--no-indent-heuristic', '--diff-algorithm=' + algorithm,
         '--', str(base_path), str(other_path)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if process.returncode not in (0, 1):
        raise ValueError('git diff failed: ' + process.stderr.decode(errors='replace'))
    edits = []
    for line in process.stdout.split(b'\n'):
        m = re.match(rb'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', line)
        if not m:
            continue
        a, ac, b, bc = m.groups()
        a, ac = int(a), int(ac or 1)
        b, bc = int(b), int(bc or 1)
        start = a if ac == 0 else a - 1
        new_start = b if bc == 0 else b - 1
        edits.append(Edit(start, start + ac, tuple(other[new_start:new_start + bc])))
    if apply_edits(base, edits) != b''.join(other):
        raise ValueError('Input patch does not round-trip')
    return edits


def overlaps(a, b):
    # Both inserting at a boundary, or an insertion on either boundary of
    # another replacement, is intentionally considered ambiguous.
    if a.start == a.end:
        return b.start <= a.start <= b.end
    if b.start == b.end:
        return a.start <= b.start <= a.end
    return a.start < b.end and b.start < a.end


def combine(base, left, right):
    merged = list(left)
    for r in right:
        if r in left:
            continue
        if any(overlaps(l, r) for l in left):
            return None
        merged.append(r)
    return apply_edits(base, merged)


def merge(base_data, local_data, upstream_data):
    if any(b'\0' in data for data in (base_data, local_data, upstream_data)):
        return None
    if local_data == upstream_data:
        return local_data
    if local_data == base_data:
        return upstream_data
    if upstream_data == base_data:
        return local_data
    base, local, upstream = map(split_lines, (base_data, local_data, upstream_data))
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        a, b, c = [Path(tmp) / s for s in ('base', 'local', 'upstream')]
        for p, data in zip((a, b, c), (base_data, local_data, upstream_data)):
            p.write_bytes(data)
        for algorithm in ('myers', 'histogram'):
            l = extract_edits(a, b, base, local, algorithm)
            r = extract_edits(a, c, base, upstream, algorithm)
            result = combine(base, l, r)
            if result is None:
                return None
            results.append(result)
    if results[0] != results[1]:
        return None
    if re.search(rb'^(<<<<<<< |=======\s*$|>>>>>>> )', results[0], re.M):
        return None
    return results[0]
