from pathlib import Path
import sys
root=Path(sys.argv[1]);cards=(root/'cards.inc').read_text();cards=cards[cards.index('.MODEL 1N4148'):]
for part in ['TIP35C','TIP36C']:
 lines=(root/(part+'.lib')).read_text().splitlines();i=next(i for i,l in enumerate(lines) if l.lower().startswith('.model q'+part.lower()+' '));cards+='\n'+lines[i]+'\n'
 for l in lines[i+1:]:
  if not l.strip().startswith('+'):break
  cards+=l+'\n'
(root/'desktop.inc').write_text(cards.replace('1N4148','Dproxy'))
