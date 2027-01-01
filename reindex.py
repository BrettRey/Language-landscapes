"""Rebuild page lists from this edition's own XeLaTeX output."""
import re,json,collections,subprocess,sys
from pathlib import Path
def clean(s):return ' '.join(s.split())
def plain(t):return re.sub(r'\\textit\s*\{([^{}]*)\}',r'\1',t).replace('``','“').replace("''","”").strip()
def read(p):
 r={};stack=[]
 for line in re.split(r'\n\s*\\(?=(?:sub)*item )',p.read_text())[1:]:
  line=clean(line.split(r'\indexspace')[0].split(r'\end{theindex}')[0])
  a,t=line.split(' ',1);i=a.count('sub')
  m=re.search(r', (?=(?:[0-9]+|[ivxlcdm]+)(?:--\w+)?(?:, |$)|\\see)',t)
  label=t[:m.start()] if m else t
  post=t[m.end():] if m else ''
  stack=stack[:i]+[label];k='!'.join(stack)
  assert k not in r,k
  r[k]=post
 return r
def produce(mode):
 lines=Path(mode+'.idx').read_text().splitlines()
 pending={};repaired=[]
 def point(i):
  repaired.append(i+1)
  lines[i]=re.sub(r'\|[()]\}\{',r'}{',lines[i])
 for i,line in enumerate(lines):
  m=re.fullmatch(r'\\indexentry\{(.+)\|([()])\}\{([^}]+)\}',line)
  if not m:continue
  k,op,p=m.groups()
  if op=='(':
   if k in pending:point(i)
   else:pending[k]=i
  elif k in pending:pending.pop(k)
  else:point(i)
 for i in pending.values():point(i)
 name='book-'+mode
 Path(name+'.idx').write_text('\n'.join(lines)+'\n')
 subprocess.run(['makeindex','-q',name+'.idx'],check=True)
 assert '0 rejected' in Path(name+'.ilg').read_text()
 print(mode,len(lines),'marks, unpaired or duplicate range markers treated as single-page references on lines',repaired)
 return read(Path(name+'.ind'))
def section(title,keys,mode,local):
 r=compiled[mode]
 assert set(keys)==set(r),(mode,set(keys)^set(r))
 body=[r'\cleardoublepage\ohead{'+title+r'}\addchap{'+title+r'}',
 r'\begingroup\small\setlength{\columnsep}{14pt}\setlength{\parindent}{0pt}\setlength{\parskip}{0pt}\raggedright\emergencystretch=2em\begin{multicols}{2}']
 def ref(m):return lex['refs'][m[2]][0 if local else 1][m[1]=='seealso']
 for k in keys:
  level=k.count('!')
  a=lex[mode][k][0 if local else 1]
  v=re.sub(r'\\(see(?:also)?) *\{([^{}]+)\}\{[^{}]*\}',ref,r[k])
  if level==0:body.append(r'\par\addvspace{1.7pt}')
  if level==0 and not v:body.append(r'\nopagebreak[4]')
  body.append(r'\noindent\hangindent='+str(.9+level*.82)+r'em\hangafter=1\hspace*{'+str(level*.82)+r'em}'+a+(', '+v if v else '')+(r'\par' if v else r'\par\nopagebreak[4]'))
 body.append(r'\end{multicols}\endgroup\clearpage')
 return '\n'.join(body)
lex=json.loads(Path('lexicon.json').read_text())
compiled={mode:produce(mode) for mode in ['lan','sbj']}
s='\n'.join(section(lex['titles'][i],lex[mode] if local else compiled[mode],mode,local) for i,(mode,local) in enumerate([('lan',False),('sbj',False)]))+'\n'
Path('book-indexes.tex').write_text(s)
