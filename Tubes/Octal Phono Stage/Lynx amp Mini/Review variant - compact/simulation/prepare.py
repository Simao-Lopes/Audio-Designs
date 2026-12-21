"""Extract model parameters from local source files. No downloads or redistribution."""
import re
import sys
from pathlib import Path

folder = Path(sys.argv[1])

def read(name):
    return (folder / name).read_text(encoding='latin1')

cards = []
for file, name in [('mjl21193.lib','Qmjl21193'), ('mjl21194.lib','Qmjl21194'), ('1N4148.prm','1N4148')]:
    lines = read(file).splitlines()
    start = next(i for i, line in enumerate(lines) if line.lower().split()[:2] == ['.model',name.lower()])
    cards.append(lines[start].strip())
    for line in lines[start+1:]:
        if not line.strip().startswith('+'):
            break
        cards.append(line.strip())
keys = re.findall(r'new Property\("(\w+)"',read('bjtsub.cpp'))
for part in ['BC546BP','BC556AP']:
    record = read('Transistors.lib').split('<_BJT '+part+'_')[1].split('>')[0]
    values = re.findall(r'"([^"]+)"', record)
    if len(keys) != len(values) or keys[12] != 'Bf':
        raise ValueError('Check Qucs field order')
    params = [k+'='+v for k,v in zip(keys,values) if k not in 'Type Temp Ffe Kb Ab Fb Area'.split() and v!='0']
    cards.append('.model '+part+' '+values[0]+' '+' '.join(params))
with (folder/'cards.inc').open('x',newline='\n') as stream:
    stream.write('\n'.join(cards)+'\n')
