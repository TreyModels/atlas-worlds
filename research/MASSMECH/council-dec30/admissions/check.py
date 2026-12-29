"""Jules, independent aggregate check for Table II.B1.6.29, using Python 3.10+.

Run python3 -B check.py path/to/chapter6.xlsx > check.txt
Reads only the frozen public workbook. No Excel automation or statistical packages.
"""
from collections import Counter
from decimal import Decimal, getcontext
from hashlib import sha256
from math import erfc, sqrt
from pathlib import Path
from statistics import NormalDist
import sys
from xml.etree import ElementTree as XML
from zipfile import ZipFile


HASH = 'a664b8c06cec44722b01426da97a11dbcbfe817056faec1ce0872597462d7b84'
SHEET = 'Table II.B1.6.29'
ROWS = (*range(11, 48), *range(50, 94))
A = ('B', 'C', 'T', 'U', 'AL', 'AM')
R = ('Q', 'R', 'AI', 'AJ', 'BA', 'BB')
CRITERIA = {'academic': A, 'residence': R}
ALPHA = 0.05
FAMILY = 162
METHODS = {'raw': 0, 'pointwise': 1, 'simultaneous': FAMILY}
getcontext().prec = 60


def require(ok, note):
    if not ok:
        raise ValueError(note)


def read_cells(path):
    """Resolve sheet and strings without presuming worksheet file numbering."""
    require(sha256(path.read_bytes()).hexdigest() == HASH, 'unexpected workbook')
    with ZipFile(path) as book:
        index = XML.fromstring(book.read('xl/workbook.xml'))
        tab = index.find(f".//{{*}}sheet[@name='{SHEET}']")
        rid = tab.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
        links = XML.fromstring(book.read('xl/_rels/workbook.xml.rels'))
        filename = links.find(f"{{*}}Relationship[@Id='{rid}']").get('Target')
        tree = XML.fromstring(book.read('xl/' + filename))
        shared = XML.fromstring(book.read('xl/sharedStrings.xml'))
        strings = [''.join(i.itertext()) for i in shared]
    out = {}
    for cell in tree.iterfind('.//{*}c'):
        address = cell.get('r')
        kind = cell.get('t', 'n')
        val = cell.findtext('{*}v')
        if kind == 's':
            val = strings[int(val)]
        elif kind == 'inlineStr':
            val = ''.join(cell.find('{*}is').itertext())
        elif kind == 'n' and val:
            val = Decimal(val)
        require(address not in out, 'duplicate cell')
        out[address] = val
    return out


def check_labels(cells):
    require(cells['A1'] == SHEET and 'principals' in cells['A3'], 'source')
    require('students' in cells['B6'] and 'sometimes or always' in cells['B6'], 'coverage')
    require(cells['B7'] == 'PISA 2018' and cells['T7'] == 'PISA 2022', 'waves')
    require('PISA 2022 - PISA 2018' in cells['AL7'], 'direction')
    require(cells['A48'] == 'OECD average' and cells['A49'] == 'Partners', 'rows')
    for cols, word in [(A, 'academic performance'), (R, 'Residence')]:
        names = {cells[k+'8'] for k in cols[::2]}
        require(len(names) == 1 and word in next(iter(names)), 'item labels')
        require([cells[k+'9'] for k in cols] == ['%', 'S.E.', '%', 'S.E.', '% dif.', 'S.E.'], 'units')
    names = [cells[f'A{i}'] for i in ROWS]
    require(len(set(names)) == len(names) == 81 and all(names), 'jurisdictions')
    require([i for i in ROWS if 'Ukrain' in cells[f'A{i}']] == [89], 'geographic restriction')


def number(x):
    return isinstance(x, Decimal) and x.is_finite()


def extract(cells):
    ok, excluded = {}, {}
    errors = {label: {} for label in CRITERIA}
    for i in ROWS:
        country = cells[f'A{i}']
        info, fail = {}, []
        for label, cols in CRITERIA.items():
            values = [cells.get(f'{c}{i}') for c in cols]
            for j, (col, val) in enumerate(zip(cols, values)):
                if not number(val):
                    fail.append(f'{col}{i}={val!r}')
                elif j % 2 and val <= 0:
                    fail.append(f'{col}{i}={val!s} [nonpositive SE]')
                elif j in (0, 2) and not 0 <= val <= 100:
                    fail.append(f'{col}{i}={val!s} [outside 0-100]')
            x, y, diff = values[::2]
            if all(number(v) for v in (x, y, diff)):
                deviation = abs(y-x-diff)
                errors[label][country] = deviation
                if deviation > Decimal('0.01'):
                    fail.append(f'{label} mismatch {deviation}')
            info[label] = (values[4], values[5])
        if fail:
            excluded[country] = fail
        else:
            ok[country] = info
    print('Rows, usable, excluded:', len(ROWS), len(ok), len(excluded))
    for name, why in excluded.items():
        print('EXCLUDED', name, ', '.join(why), sep=' | ')
    for label, data in errors.items():
        print(label, 'numeric wave comparisons, largest absolute discrepancy (pp), count > 0.01:',
              len(data), max(data.values(), default=None),
              sum(v > Decimal('0.01') for v in data.values()))
    return ok


def classify(pair, tests):
    change, se = pair
    z = 0 if tests == 0 else NormalDist().inv_cdf(1-ALPHA/(2*tests))
    width = Decimal(str(z))*se
    low, high = change-width, change+width
    outcome = '-' if high < 0 else '+' if low > 0 else '0' if not tests else '?'
    if tests:
        # Independent normal-tail check using the equivalence of the strict boundaries.
        p = erfc(abs(float(change/se))/sqrt(2))
        require((outcome != '?') == (p*tests < ALPHA), 'normal tail disagreement')
    return outcome, low, high


def evaluate(records):
    print('Workbook SHA256:', HASH)
    for label, tests in METHODS.items():
        if tests:
            print(label, 'z:', NormalDist().inv_cdf(1-ALPHA/(2*tests)))
    if len(records) < 30:
        print('STOP below 30 systems')
        return
    trimmed = {name for name in records if '*' not in name and 'Ukrain' not in name}
    print('Dropped for sensitivity only:', ', '.join(k for k in records if k not in trimmed))
    results = {}
    for name, data in records.items():
        results[name] = {method: tuple(classify(data[item], tests) for item in CRITERIA)
                         for method, tests in METHODS.items()}
    for group, entries in [('all', list(records)), ('omit cautions and restricted area', sorted(trimmed))]:
        print('SAMPLE', group, len(entries))
        for method in METHODS:
            signals = {k: ''.join(triple[0] for triple in results[k][method]) for k in entries}
            counts = Counter(signals.values())
            order = '-0+' if method == 'raw' else '-?+'
            print(method, 'rows academic, columns residence, both ordered', order,
                  [[counts[a+b] for b in order] for a in order])
            print('both falling, academic falling and residence rising, remaining:',
                  counts['--'], counts['-+'], len(entries)-counts['--']-counts['-+'])
            if method != 'raw':
                for outcome in ('--', '-+', '+-', '++'):
                    print(method, outcome, sorted(k for k, v in signals.items() if v == outcome))
    print('Jurisdiction | raw signs (academic then residence) | pointwise signs and intervals | simultaneous signs and intervals (pp)')
    for name, result in results.items():
        line = [name]
        for method, vals in result.items():
            fields = [''.join(triple[0] for triple in vals)]
            if method != 'raw':
                fields.extend(f'[{lo:.6f},{hi:.6f}]' for _,lo,hi in vals)
            line.append(' '.join(fields))
        print(' | '.join(line))
    print('Student shares from principal reports. These changes do not track the same schools or identify individual admission decisions.')


if __name__ == '__main__':
    cells = read_cells(Path(sys.argv[1]))
    check_labels(cells)
    evaluate(extract(cells))
