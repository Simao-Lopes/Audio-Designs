from pathlib import Path
root=Path(__file__).parent
amp=(root/'stereo.cir').read_text();g=(root/'guard.cir').read_text();g=g[g.index('R40 ol'):g.index('.options')].replace(' sr ',' srguard ')
amp=amp[:amp.index('RcontactL')]+amp[amp.index('C22 fl'):amp.index('Ccable')]+g+"""Vaux aux 0 12
Barm arm 0 v=i(Lcoil)*30
Rmechanical arm travel 1k
Cmechanical travel 0 5u
.model CONTACT SW(Ron=.03 Roff=1G Vt=.5 Vh=.1)
Sleft ol spkl travel 0 CONTACT
Sright orr spkr travel 0 CONTACT
Rload spkl 0 8
Rright spkr 0 8
.options method=gear reltol=1e-4
.end
"""
(root/'combined.cir').write_text(amp)
