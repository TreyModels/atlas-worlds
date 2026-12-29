"""Jules, independent audit of the four decisions in OECD INES, 2016–17.

Run python3 -B check.py path/to/962018021P1T121.XLSX with openpyxl installed.
Only the original public workbook is read. All tabulations go to standard output.
"""
from collections import Counter, namedtuple
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import openpyxl


DIGEST = '1cab45d1d2e97ed826de16281fa0df5ce1f521a43433a8141e57d2a38445132f'
VERSION = 'Version 2 - Last updated: 05-Sep-2018'
SCHOOL = 'School'
MULTI = 'Multiple levels'
FULL = 'In full autonomy'
LEVELS = ('Central', 'State', 'Regional', 'Sub-regional', 'Local', SCHOOL, MULTI)
MODES = (FULL, 'After consultation', 'Within framework', 'Other')
NAMES = ('hire', 'pay', 'allocate', 'use')
SINGLE_OTHER = set(LEVELS) - {MULTI, SCHOOL}
Decision = namedtuple('Decision', ['level', 'mode', 'detail'])


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_table(sheet, headers, row_offset, columns):
    check(sheet['A3'].value == VERSION, 'version')
    for address, label in headers.items():
        check(sheet[address].value == label, address)
    for col in columns:
        check(sheet[col[0]+str(11-row_offset)].value == 'Level of decision', col)
        check(sheet[col[1]+str(11-row_offset)].value == 'Mode of decision', col)
    rows = {}
    for r0 in [*range(15, 48), *range(50, 54), *range(56, 67)]:
        n = r0 - row_offset
        name = sheet[f'A{n}'].value.strip()
        check(name and name not in rows and not sheet.row_dimensions[n].hidden, name)

        def field(column):
            cell = sheet[f'{column}{n}']
            check(cell.data_type != 'f', cell.coordinate)
            return (cell.value or '').strip()

        entries = []
        for triple in columns:
            d = Decision(*(field(col) for col in triple))
            check(d.level in (*LEVELS, 'm', ''), name+' level')
            check(d.mode in (*MODES, 'm', ''), name+' mode')
            entries.append(d)
        rows[name] = tuple(entries)
    return rows


def read(path):
    data = Path(path).read_bytes()
    check(sha256(data).hexdigest() == DIGEST, 'Unexpected workbook')
    wb = openpyxl.load_workbook(BytesIO(data), data_only=False)
    personnel = read_table(wb['Table D6.6a (web only)'],
                           {'C10': 'Hiring', 'O10': 'Fixing of salary levels'},
                           0, ('CDE', 'OPQ'))
    resources = read_table(wb['Table D6.8 (web only)'],
                           {'C8': 'Allocation of resources to the school',
                            'L8': 'Use of resources in the school',
                            'C9': 'for teaching staff', 'L9': 'for staff'},
                           1, ('CDE', 'LMN'))
    check(list(personnel) == list(resources) and len(personnel) == 48, 'alignment')
    print(VERSION, 'SHA256', DIGEST, 'openpyxl', openpyxl.__version__)
    return {j: personnel[j] + resources[j] for j in personnel}


def histogram(values, categories):
    counts = Counter(values)
    return [counts[x] for x in categories]


def compare(rows, k):
    tab = Counter((v[0].level, v[k].level) for v in rows.values())
    print('hire x', NAMES[k], 'row/column order', LEVELS)
    for row in LEVELS:
        print(row, [tab[row, col] for col in LEVELS])
    same = sum(tab[l, l] for l in LEVELS if l != MULTI)
    unresolved = sum(n for pair, n in tab.items() if MULTI in pair)
    split = len(rows) - same - unresolved
    school_other = sum(tab[SCHOOL, l] for l in SINGLE_OTHER)
    other_school = sum(tab[l, SCHOOL] for l in SINGLE_OTHER)
    print('same, distinct, multiple', same, split, unresolved)
    print('school to other single, other single to school', school_other, other_school)


def group(rows, i, j, full=False):
    group_rows = {name: v for name, v in rows.items()
                  if v[i].level == SCHOOL and (not full or v[i].mode == FULL)}
    print('school', NAMES[i], 'full only', full, 'n', len(group_rows))
    print('other item', NAMES[j], 'by level', histogram((v[j].level for v in group_rows.values()), LEVELS))
    print('own mode', histogram((v[i].mode for v in group_rows.values()), MODES))
    for mode in MODES:
        print(mode, histogram((v[j].level for v in group_rows.values() if v[i].mode == mode), LEVELS))


def audit(all_rows):
    print('all labels', len(all_rows))
    rows = {name: v for name, v in all_rows.items()
            if all(d.level in LEVELS and d.mode in MODES for d in v)}
    print('eligible', len(rows), 'excluded', len(all_rows)-len(rows))
    print('level order', LEVELS, 'mode order', MODES)
    for k, item in enumerate(NAMES):
        print(item, 'missing level/mode',
              sum(v[k].level not in LEVELS for v in all_rows.values()),
              sum(v[k].mode not in MODES for v in all_rows.values()))
        print(item, 'eligible levels', histogram((v[k].level for v in rows.values()), LEVELS))
        print(item, 'eligible modes', histogram((v[k].mode for v in rows.values()), MODES))
        for name, v in rows.items():
            d = v[k]
            if d.mode in ('After consultation', 'Within framework') and d.detail in ('', 'm', '(m)'):
                print('unspecified other body', name, item, d.mode, repr(d.detail))
    for k in (1, 2, 3):
        compare(rows, k)
    for i, j in ((0, 1), (1, 0)):
        group(rows, i, j)
        group(rows, i, j, full=True)
    triple = [name for name, v in rows.items()
              if v[0].level == SCHOOL and v[1].level in SINGLE_OTHER and v[2].level in SINGLE_OTHER]
    four = [name for name, v in rows.items() if all(d.level == SCHOOL for d in v)]
    full = [name for name in four if all(d.mode == FULL for d in rows[name])]
    for title, group_names in [('school hire, pay and allocation elsewhere', triple),
                               ('school all four', four), ('school fully autonomous all four', full)]:
        print(title, len(group_names), group_names)
    print('Jurisdictions without a complete classification', [k for k in all_rows if k not in rows])


if __name__ == '__main__':
    audit(read(sys.argv[1]))
