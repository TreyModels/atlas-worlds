"""Render the checkpoint in PDF. Run from the repository root."""
from pathlib import Path
import re
from urllib.parse import quote
import markdown,pymupdf as pdf
out=Path('research/frontier-atlas/checkpoint')
doc=(out/'PAPER.md').read_text()
def link(m):
    name,url=m.groups()
    if '://' not in url:
        rel=(out/url).resolve().relative_to(Path.cwd())
        url='https://github.com/TreyModels/atlas-worlds/blob/research/frontier-recurrence-checkpoint/'+quote(str(rel))
    return f'[{name}]({url})'
html=markdown.markdown(re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,doc))
story=pdf.Story(html=html,user_css='body {font-family:serif;font-size:11pt;line-height:1.27;} h1 {font-size:24pt;} h2 {font-size:15pt;} a {color:#205662;}')
page=pdf.paper_rect('a4')
def area(number,used): return page,page+(48,45,-48,-48),None
pdfdoc=story.write_with_links(area)
for i,p in enumerate(pdfdoc):p.insert_text((page.width-62,page.height-24),str(i+1),fontsize=9)
pdfdoc.save(out/'PAPER.pdf',deflate=True)
print('Rendered',len(pdfdoc),'pages')
