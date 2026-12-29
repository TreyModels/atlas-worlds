"""Assemble four stand-alone papers in a single navigable volume."""
from pathlib import Path
import os,sys,subprocess
import pymupdf as fitz
os.chdir(Path(__file__).resolve().parent)
ids=['03','08','01','06']
questions={
 '03': 'What can a ministry learn about next year’s lower-secondary enrolment from the children reaching the last primary grade?',
 '08': 'When an employer asks for a high school graduate, which applicants qualify under the old and new curricula?',
 '01': 'How much of the changing gap between richer and poorer households can a common rate of expansion explain?',
 '06': 'If countries share economic shocks, what does a successful prediction in another country tell us about the return to schooling?'}
def tex_escape(t):
    return t.replace('&',r'\&').replace('%',r'\%')
pdfs={s:fitz.open(s+'/main.pdf') for s in ids}
titles={s:p.metadata['title'].replace('~',' ').strip() for s,p in pdfs.items()}
assert all(titles.values())
cover=r"""\input{01/series.tex}
\begin{document}
\thispagestyle{empty}
{\sffamily\color{accent}\fontsize{9}{11}\selectfont COMPARATIVE EDUCATION\hfill WORKING PAPERS\quad DECEMBER 2026\par}
{\color{accent}\rule{\linewidth}{1.2pt}}\par\vspace{9pt}
{\color{ink}\bfseries\fontsize{25}{30}\selectfont Massification and Its Mechanisms\par}
{\sffamily\color{muted}\fontsize{12}{15}\selectfont Dr. Trey Menefee\hfill Four revised studies\par}
\vspace{12pt}
How much can the experience of one school system tell us about what to expect in another? The first study asks whether primary enrolment helps school planners anticipate next year’s secondary enrolment. The second compares the qualifications employers asked for before and after a change in the length of high school. The third examines how richer and poorer households shared the gains from educational expansion. The last asks how we would know which countries made useful comparisons in the first place.
\par\vspace{11pt}
"""
page=2
for s in ids:
    cover+=r"""{\color{linegray}\rule{\linewidth}{.5pt}}\par
{\sffamily\bfseries\color{accent}\makebox[9mm][l]{%s}}{\sffamily\bfseries\color{ink}\fontsize{13.5}{16}\selectfont %s}\hfill{\sffamily\bfseries\color{accent}%d}\par
{\leftskip=9mm\rightskip=10mm\raggedright\color{muted}\fontsize{10.8}{14}\selectfont %s\par}
\vspace{9pt}
"""%(s,tex_escape(titles[s]),page,questions[s])
    page+=len(pdfs[s])
cover+=r"""\vfill
{\sffamily\color{muted}\fontsize{9}{12}\selectfont Paper numbers refer to the original series. Page numbers here refer to the combined volume. Each paper retains its own pagination. Select a title to read it and its running header to return. \par\vspace{5pt}
\href{https://github.com/TreyModels/atlas-worlds/tree/research/massmech-four-tests-dec29/research/MASSMECH/four-tests}{Research plans, code, aggregate inputs and results on GitHub}\par}
\end{document}"""
Path('contents.tex').write_text(cover)
subprocess.run(['tectonic']+(['--only-cached'] if '--cached' in sys.argv else [])+['contents.tex'],check=True)
doc=fitz.open()
cc=fitz.open('contents.pdf')
assert len(cc)==1
doc.insert_pdf(cc)
# Restore the external link because PyMuPDF may ignore named destinations.
toc=[[1,'Contents',1]]
starts=[]
for s,pdf in pdfs.items():
    start=len(doc)
    starts.append(start)
    toc.append([1,s+'   '+titles[s],start+1])
    toc.extend([[lev+1,label,no+start] for lev,label,no in pdf.get_toc() if no>=1])
    doc.insert_pdf(pdf)
doc.set_toc(toc,collapse=1)
for s,start in zip(ids,starts):
    item=doc[0].search_for(titles[s])
    assert item,(s,titles[s])
    y=item[0].y0
    doc[0].insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(65,y-4,530,y+45),'page':start,'to':fitz.Point(0,0)})
    for j in range(start,start+len(pdfs[s])):
        doc[j].insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(65,27,320,86 if j==start else 60),'page':0,'to':fitz.Point(0,0)})
doc.set_metadata({'author':'Dr. Trey Menefee','title':'Massification and Its Mechanisms','subject':'Four revised studies of education, work and inequality'})
out=Path('MASSMECH - Four revised papers.pdf')
doc.save(out,deflate=True,garbage=4)
final=fitz.open(out)
assert len(final)==page-1 and sorted([a['page'] for a in final[0].get_links() if a['kind']==1])==starts
assert any('massmech-four-tests' in a.get('uri','') for a in final[0].get_links())
print('Pages',len(final),'starts',starts,'bookmarks',len(toc))
