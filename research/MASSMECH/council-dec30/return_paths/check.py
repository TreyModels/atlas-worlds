"""Independent coverage check for offsets -3, 0, 3, 6 and 9 only.

Run python3 -B check.py /path/to/OPRI.zip > check.txt
Counts are reduced to presence indicators. No change directions or path tests.
"""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
START, END = 2000, 2025
# A bit at position i means that the corresponding year is available.
LENGTH = 13
OFFSETS = (-3, 0, 3, 6, 9)
REQUIRED = tuple(range(0, LENGTH, 3))
STAGES = {
    'primary': ('20062', '20162', 'SAP.1', '299905', '299932'),
    'lower': ('20064', '20164', 'SAP.2', '999975', '999976'),
    'upper': ('20070', '20170', 'SAP.3', '999977', '999978'),
    'tertiary': ('25053', '25003', 'SAP.5T8'),
}
NONAMES = {'', 'NA', 'NIL', 'N/A', 'UNKNOWN', 'NOT AVAILABLE', 'NOT APPLICABLE', '-'}
COUNTS = {item for fields in STAGES.values() for item in fields[:3]}
STRUCTURE = {item for fields in STAGES.values() for item in fields[3:]}
AGES = {fields[2] for fields in STAGES.values()}


def valid_source(series, label):
    if label.strip().upper() in NONAMES:
        return False
    if series in AGES:
        pieces = label.split('POPULATION DATA:', 1)
        return len(pieces) == 2 and pieces[1].strip().upper() not in NONAMES
    return True


def availability(z, systems):
    # Separate year masks for each distinct reporting regime in each series.
    masks = defaultdict(lambda: defaultdict(int))
    accepted = {}
    with z.open('OPRI_DATA_NATIONAL.csv') as raw:
        reader = csv.reader(TextIOWrapper(raw, encoding='utf-8-sig', newline=''))
        next(reader)
        for item, area, year, value, magnitude, flag in reader:
            if item not in COUNTS and item not in STRUCTURE:
                continue
            if area not in systems or magnitude or not value:
                continue
            if flag and (item not in AGES or flag != 'NAT_EST'):
                continue
            t = int(year)
            if not START <= t <= END or Decimal(value) <= 0:
                continue
            if item in STRUCTURE:
                masks[area, item][Decimal(value)] |= 1 << (t - START)
            else:
                assert (item, area, year) not in accepted
                accepted[item, area, year] = flag

    sources = {}
    with z.open('OPRI_METADATA.csv') as raw:
        reader = csv.reader(TextIOWrapper(raw, encoding='utf-8-sig', newline=''))
        next(reader)
        for item, area, year, kind, label in reader:
            if kind != 'Source:Data sources':
                continue
            key = item, area, year
            if key in accepted and sources.setdefault(key, label) != label:
                sources[key] = None
    for (item, area, year), label in sources.items():
        if label is not None and valid_source(item, label):
            regime = label, accepted[item, area, year]
            masks[area, item][regime] |= 1 << (int(year) - START)
    return masks


def starts(regimes, offsets):
    # Intersect the required years within a regime before combining regimes.
    output = 0
    for mask in regimes.values():
        possible = mask
        for k in offsets:
            possible &= mask >> k
        output |= possible
    return output


def main(archive):
    frame = ROOT.parent / 'guarantees' / 'systems.txt'
    assert sha256(frame.read_bytes()).hexdigest() == 'a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718'
    assert sha256(archive.read_bytes()).hexdigest() == 'eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac'
    systems = set(frame.read_text().split())
    assert len(systems) == 217
    with ZipFile(archive) as z:
        masks = availability(z, systems)

    # Two non-overlapping 13-year spans fill the full observation range.
    assert END - START + 1 == 2 * LENGTH
    complete = (1 << (LENGTH + 1)) - 1
    disjoint = 1 | (1 << LENGTH)
    lines = []
    for stage, fields in STAGES.items():
        history_masks = []
        for area in systems:
            allowed = complete
            for item in fields:
                required = REQUIRED if item in COUNTS else range(LENGTH)
                allowed &= starts(masks.get((area, item), {}), required)
            history_masks.append(allowed)
        periods = sum(bin(bits).count('1') for bits in history_masks)
        represented = sum(bits != 0 for bits in history_masks)
        separate = sum(bits & disjoint == disjoint for bits in history_masks)
        lines.append(f'{stage} {OFFSETS} {periods} {represented} {separate}')

    # Consult the prior inventory only after the independent counts are complete.
    reference = (ROOT / 'inventory.txt').read_text().splitlines()
    assert lines == [line for line in reference if str(OFFSETS) in line]
    print('November 2026 OPRI national aggregates. Coverage only.')
    print('Level / offsets / complete periods / systems / systems with disjoint periods')
    print(*lines, sep='\n')
    print('All four rows agree with inventory.txt.')
    print('Disjoint spans require 2000-2012 and 2013-2025. The last column is an upper bound before classifying paths.')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
