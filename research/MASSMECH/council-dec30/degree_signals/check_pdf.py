"""Verify all 36 labelled means against the public PDF. Requires PyMuPDF."""
import csv
import hashlib
import re
import sys
from pathlib import Path
import pymupdf

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != '5875c468f95795b1633bd2716af2493393c8704b56980aaceef2be51f1b7d980':
    raise ValueError('Expected the publisher version with the Maastricht cover sheet')
with open('labels.csv', newline='') as f:
    header, *data = csv.reader(f)
assert header == ['code','bachelor','master','top','average']
with pymupdf.open(source) as pdf:
    for page_number, width, start, y in [(40,3,1,546),(45,2,3,660)]:
        page = pdf[page_number-1]
        # Verify country order against the printed axis labels.
        codes = sorted((x,word) for x,top,_,_,word,*_ in page.get_text('words')
                       if abs(top-y)<3 and re.fullmatch('[A-Z]{2}',word))
        assert [code for _,code in codes] == [r[0] for r in data]
        spans = [span for block in page.get_text('dict', flags=0)['blocks']
                 for line in block['lines'] for span in line['spans']]
        labels = sorted((s['bbox'][0], s['text']) for s in spans
                        if s['color']==0xffffff and re.fullmatch(r'[0-9]+[.][0-9]',s['text']))
        assert len(labels)==width*9
        for i, row in enumerate(data):
            # The unused third bar on p.40 is the doctorate.
            assert [v for _,v in labels[i*width:i*width+2]] == row[start:start+2], row
        print('PDF page',page_number, 'verified 18 labels and nine country codes')
