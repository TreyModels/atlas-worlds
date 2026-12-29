"""Replay three selected Philippine PRC notices. Requires PyMuPDF. No personnel records."""
import argparse
import csv
import html
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pymupdf

NOTICES = {
    '2015-07-24.html': 'https://www.prc.gov.ph/article/prc-announcement-vacant-positions-july-24-2015/2561',
    '2025_9.pdf': 'https://www.prc.gov.ph/sites/default/files/Central%20%28March%203%2C%202026%29.pdf',
    '2026_12.pdf': 'https://www.prc.gov.ph/sites/default/files/CENTRAL%20OFFICE%20%28October%2028%2C%202026%29.pdf',
}
# Dates on the notice control, even if publication files appear in an adjacent archive year.
LATER = {'2025_9.pdf': ('2026-03-03',12), '2026_12.pdf': ('2026-10-28',31)}


def normalize(s):
    return ' '.join(s.split())


def from_table(data):
    old = {}
    for table in re.findall(r'<table[^>]*>(.+?)</table>', data.decode(), re.S):
        fields = []
        for row in re.findall(r'<tr[^>]*>(.+?)</tr>', table, re.S):
            cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
            if cells:
                fields.append(normalize(html.unescape(re.sub('<[^>]*>', ' ', cells[-1]))))
        if len(fields) >= 8:
            title, item, sg, unit, edu = fields[:5]
            assert item not in old
            old[item] = (title, int(sg), edu)
    return old


def parse_pdf(data):
    with pymupdf.open(stream=data, filetype='pdf') as doc:
        s = normalize(' '.join(page.get_text() for page in doc))
    s = re.sub(r'- (20[0-9]{2})\b', r'-\1', s)
    pos = list(re.finditer(r'(PRC-DOLEB-[A-Z0-9-]+) (\d+) (\d+)', s))
    for idx, m in enumerate(pos, 1):
        prev = pos[idx-2].end() if idx > 1 else 0
        nxt = pos[idx].start() if idx < len(pos) else len(s)
        title = s[prev:m.start()].rsplit(f' {idx} ', 1)[-1].strip()
        assert len(title) <= 100, (idx, title[-100:])
        yield idx, m.group(1), title, int(m.group(2)), int(m.group(3)), s[m.end():nxt]


def classify(terms):
    g10, g12 = 'Grade 10/' in terms, 'Grade 12/' in terms
    if g10 and g12:
        assert 'TESDA NC II' in terms and 'Technical-Vocational-' in terms
        return 'G10_with_NCII_or_G12_TVL'
    if g10:
        assert 'vocational/trade course' in terms
        return 'G10_or_trade'
    if g12:
        assert 'college (prior to 2018)' in terms
        return 'G12_or_legacy_college'
    assert any(k in terms.lower() for k in ('bachelor', 'master')), terms[:100]
    return 'higher_qualification'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path, help='Optional local copies using NOTICES filenames')
    args = p.parse_args()

    def read(k):
        if args.archive:
            return (args.archive / k).read_bytes()
        return subprocess.check_output(['curl', '-fLsS', '--retry', '2', '--max-time', '60', NOTICES[k]])

    old = from_table(read('2015-07-24.html'))
    assert len(old) == 44
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['employer','after_date','row','item','after_title','salary_grade','monthly_php',
                  'education_route_after','before_date','before_title','salary_grade_before',
                  'education_route_before','match','source_after','source_before'])
    matches = []
    for name, (date, n) in LATER.items():
        rows = list(parse_pdf(read(name)))
        assert len(rows) == n and len(set(r[1] for r in rows)) == n
        routes = Counter()
        for idx, item, title, grade, pay, terms in rows:
            route = classify(terms)
            routes[route] += 1
            earlier, old_title, old_grade, old_route, match = '', '', '', '', 'absent_in_July_2015'
            if item in old:
                old_title, old_grade, edu = old[item]
                assert grade == old_grade
                earlier = '2015-07-24'
                match = 'same_item_title_grade' if old_title == title else 'excluded_different_title'
                matches.append((idx, match))
                if 'High School Graduate or Completion' in edu:
                    old_route = 'old_HS_or_trade'
                else:
                    assert 'college' in edu.lower() and re.search(r'(two|2) y', edu.lower())
                    old_route = 'two_years_college'
                if title == old_title:
                    assert pay == 17506 and grade == 4 and terms.count('None Required') >= 2
            out.writerow(['PRC', date, idx, item, title, grade, pay, route, earlier, old_title,
                          old_grade, old_route, match, NOTICES[name], NOTICES['2015-07-24.html'] if earlier else ''])
        print(date, dict(routes), file=sys.stderr)
        if n == 31:
            assert routes == Counter(G10_with_NCII_or_G12_TVL=8, G10_or_trade=3,
                                     G12_or_legacy_college=3, higher_qualification=17)
    assert matches == [(8, 'excluded_different_title'), (14, 'same_item_title_grade'),
                       (15, 'excluded_different_title'), (29, 'same_item_title_grade')]
    print('Grade 4 step 1 nominal change, from DBM schedules: %.1f%%' % ((17506 / 11181 - 1)*100), file=sys.stderr)


if __name__ == '__main__':
    main()
