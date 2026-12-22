DEFS='''<defs>
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF3B0"/><stop offset=".35" stop-color="#FFC93C"/><stop offset=".75" stop-color="#E08A12"/><stop offset="1" stop-color="#9A5208"/></linearGradient>
<linearGradient id="goldv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF0A0"/><stop offset=".45" stop-color="#FFC233"/><stop offset="1" stop-color="#B8650A"/></linearGradient>
<linearGradient id="golddark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C77A10"/><stop offset="1" stop-color="#7A3E05"/></linearGradient>
<linearGradient id="teal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7FF2E0"/><stop offset=".45" stop-color="#18A99A"/><stop offset="1" stop-color="#0B5E61"/></linearGradient>
<linearGradient id="tealv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FD8C8"/><stop offset="1" stop-color="#0C5F63"/></linearGradient>
<linearGradient id="navy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2F4D86"/><stop offset="1" stop-color="#15264A"/></linearGradient>
<linearGradient id="cream" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFBEF"/><stop offset="1" stop-color="#EFE3C8"/></linearGradient>
<linearGradient id="steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8E9AAB"/><stop offset=".5" stop-color="#E4EAF2"/><stop offset="1" stop-color="#7C889A"/></linearGradient>
<radialGradient id="glow" cx=".42" cy=".38" r=".7"><stop offset="0" stop-color="#FFFBE0"/><stop offset=".3" stop-color="#FFE066"/><stop offset=".75" stop-color="#FFC531"/><stop offset="1" stop-color="#E6900F"/></radialGradient>
<radialGradient id="red" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#FF8A7A"/><stop offset=".6" stop-color="#E5392C"/><stop offset="1" stop-color="#9E1A14"/></radialGradient>
<radialGradient id="white" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#D9DEE8"/></radialGradient>
<radialGradient id="globe" cx=".38" cy=".33" r=".8"><stop offset="0" stop-color="#9CF6EA"/><stop offset=".5" stop-color="#1BB0A1"/><stop offset="1" stop-color="#0A4F57"/></radialGradient>
<radialGradient id="glass" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".85"/><stop offset="1" stop-color="#BFE9F2" stop-opacity=".55"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#2a1030" flood-opacity=".35"/></filter>
</defs>'''
def svg(body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" viewBox="0 0 1000 1000">{DEFS}{body}</svg>'
HL='<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" opacity=".55" transform="rotate({r} {x} {y})"/>'
S={}
S['icon_bulb']=svg('''<g filter="url(#sh)">
<g stroke="#FFD95A" stroke-width="22" stroke-linecap="round" opacity=".9">
<line x1="500" y1="70" x2="500" y2="130"/><line x1="230" y1="170" x2="270" y2="215"/><line x1="770" y1="170" x2="730" y2="215"/>
<line x1="130" y1="420" x2="190" y2="420"/><line x1="870" y1="420" x2="810" y2="420"/></g>
<path d="M500 160 C 340 160 240 280 240 420 C 240 520 300 580 345 640 C 375 680 380 715 380 745 L 620 745 C 620 715 625 680 655 640 C 700 580 760 520 760 420 C 760 280 660 160 500 160 Z" fill="url(#glow)" stroke="#C97A0E" stroke-width="10"/>
<path d="M440 745 L 440 600 Q 440 540 470 540 Q 500 540 500 590 Q 500 540 530 540 Q 560 540 560 600 L 560 745" fill="none" stroke="#E08A12" stroke-width="14" stroke-linejoin="round"/>
<rect x="370" y="745" width="260" height="56" rx="26" fill="url(#tealv)"/><rect x="380" y="805" width="240" height="52" rx="24" fill="url(#tealv)"/>
<rect x="400" y="860" width="200" height="50" rx="24" fill="url(#tealv)"/><path d="M445 912 L 555 912 Q 545 960 500 960 Q 455 960 445 912Z" fill="#0B4F55"/>
<rect x="390" y="755" width="220" height="12" rx="6" fill="#fff" opacity=".35"/>
'''+HL.format(x=400,y=300,rx=70,ry=120,r=30)+'</g>')
S['icon_question']=svg('''<g filter="url(#sh)">
<g transform="translate(14,22)"><path d="M300 360 C 300 210 400 120 520 120 C 660 120 740 210 740 330 C 740 430 680 480 610 530 C 560 565 545 590 545 650 L 545 690 L 430 690 L 430 630 C 430 545 470 505 530 460 C 590 415 615 390 615 335 C 615 275 575 235 515 235 C 455 235 420 280 420 360 Z" fill="url(#golddark)"/>
<circle cx="488" cy="830" r="78" fill="url(#golddark)"/></g>
<path d="M300 360 C 300 210 400 120 520 120 C 660 120 740 210 740 330 C 740 430 680 480 610 530 C 560 565 545 590 545 650 L 545 690 L 430 690 L 430 630 C 430 545 470 505 530 460 C 590 415 615 390 615 335 C 615 275 575 235 515 235 C 455 235 420 280 420 360 Z" fill="url(#gold)" stroke="#FFE68A" stroke-width="6"/>
<circle cx="488" cy="830" r="78" fill="url(#gold)" stroke="#FFE68A" stroke-width="6"/>
'''+HL.format(x=400,y=230,rx=36,ry=90,r=40)+HL.format(x=460,y=800,rx=22,ry=34,r=30)+'</g>')
S['icon_target']=svg('''<g filter="url(#sh)">
<circle cx="470" cy="540" r="380" fill="url(#red)"/><circle cx="470" cy="540" r="300" fill="url(#white)"/>
<circle cx="470" cy="540" r="220" fill="url(#red)"/><circle cx="470" cy="540" r="140" fill="url(#white)"/><circle cx="470" cy="540" r="66" fill="url(#red)"/>
'''+HL.format(x=330,y=330,rx=60,ry=140,r=45)+'''
<line x1="480" y1="530" x2="840" y2="170" stroke="url(#goldv)" stroke-width="30" stroke-linecap="round"/>
<path d="M480 530 L 545 445 L 565 510 Z" fill="#B8650A"/>
<path d="M840 170 L 800 90 L 770 200 Z M 840 170 L 920 210 L 810 240 Z" fill="url(#teal)"/>
<path d="M790 220 L 740 140 L 715 250 Z M 790 220 L 870 260 L 760 290 Z" fill="url(#teal)"/></g>''')
S['icon_shield']=svg('''<g filter="url(#sh)">
<path d="M500 80 L 840 200 C 840 520 720 780 500 920 C 280 780 160 520 160 200 Z" fill="url(#gold)"/>
<path d="M500 130 L 790 233 C 785 510 680 735 500 860 C 320 735 215 510 210 233 Z" fill="url(#teal)"/>
<path d="M340 500 L 460 620 L 680 380" fill="none" stroke="#7A3E05" stroke-width="80" stroke-linecap="round" stroke-linejoin="round" transform="translate(6,14)" opacity=".5"/>
<path d="M340 500 L 460 620 L 680 380" fill="none" stroke="url(#goldv)" stroke-width="80" stroke-linecap="round" stroke-linejoin="round"/>
'''+HL.format(x=330,y=320,rx=40,ry=130,r=20)+'</g>')
nodes=[(150,250),(840,200),(120,700),(880,720),(500,80),(500,930)]
lines=''.join(f'<line x1="500" y1="500" x2="{x}" y2="{y}" stroke="#FFC93C" stroke-width="14" opacity=".9"/>' for x,y in nodes)
lines+='<polyline points="150,250 500,80 840,200 880,720 500,930 120,700 150,250" fill="none" stroke="#FFC93C" stroke-width="10" opacity=".7"/>'
nd=''.join(f'<circle cx="{x}" cy="{y}" r="58" fill="url(#gold)" stroke="#FFF1A8" stroke-width="6"/>'+HL.format(x=x-14,y=y-18,rx=14,ry=22,r=30) for x,y in nodes)
S['icon_network']=svg(f'''<g filter="url(#sh)">{lines}
<circle cx="500" cy="500" r="270" fill="url(#globe)"/>
<g fill="none" stroke="#C9FFF6" stroke-width="10" opacity=".7"><ellipse cx="500" cy="500" rx="120" ry="270"/><ellipse cx="500" cy="500" rx="270" ry="95"/><line x1="230" y1="500" x2="770" y2="500"/><line x1="500" y1="230" x2="500" y2="770"/></g>
<path d="M380 330 Q 450 300 520 360 Q 560 420 500 450 Q 430 470 400 420 Z M 560 560 Q 650 540 690 600 Q 660 690 590 680 Q 540 640 560 560Z" fill="#7DE36A" opacity=".85"/>
{HL.format(x=400,y=360,rx=50,ry=100,r=40)}{nd}</g>''')
S['icon_hourglass']=svg('''<g filter="url(#sh)">
<path d="M330 170 L 670 170 C 670 330 560 420 530 500 C 560 580 670 670 670 830 L 330 830 C 330 670 440 580 470 500 C 440 420 330 330 330 170 Z" fill="url(#glass)" stroke="#E6F7FB" stroke-width="8"/>
<path d="M375 300 L 625 300 C 610 380 540 430 515 490 L 485 490 C 460 430 390 380 375 300 Z" fill="url(#teal)"/>
<rect x="490" y="490" width="20" height="230" fill="#18A99A"/>
<path d="M360 800 C 380 720 450 700 500 700 C 550 700 620 720 640 800 Z" fill="url(#teal)"/>
<rect x="250" y="100" width="500" height="80" rx="30" fill="url(#gold)"/><rect x="250" y="820" width="500" height="80" rx="30" fill="url(#gold)"/>
<rect x="270" y="170" width="40" height="660" rx="18" fill="url(#goldv)"/><rect x="690" y="170" width="40" height="660" rx="18" fill="url(#goldv)"/>
'''+HL.format(x=400,y=260,rx=20,ry=70,r=20)+HL.format(x=400,y=740,rx=18,ry=50,r=-20)+'</g>')
def clipboard(inner):
    return svg(f'''<g filter="url(#sh)"><rect x="200" y="110" width="600" height="820" rx="50" fill="url(#navy)"/>
<rect x="250" y="180" width="500" height="710" rx="20" fill="url(#cream)"/>
<rect x="390" y="80" width="220" height="110" rx="34" fill="url(#goldv)"/><rect x="440" y="100" width="120" height="30" rx="15" fill="#7A3E05" opacity=".5"/>
{inner}</g>''')
form_inner=''.join(f'<rect x="300" y="{y}" width="130" height="22" rx="11" fill="#9FB3C8"/><rect x="450" y="{y-6}" width="250" height="36" rx="10" fill="none" stroke="#B9C6D6" stroke-width="6"/>' for y in (260,350,440))
form_inner+='<rect x="300" y="530" width="400" height="200" rx="16" fill="none" stroke="#B9C6D6" stroke-width="6"/>'
form_inner+='<g transform="rotate(-38 640 760)"><rect x="420" y="735" width="380" height="50" rx="10" fill="#FFC933"/><rect x="420" y="735" width="380" height="16" rx="8" fill="#FFE27A"/><rect x="380" y="735" width="50" height="50" rx="10" fill="#F08A8A"/><rect x="420" y="735" width="26" height="50" fill="#AAB4C0"/><path d="M800 735 L 860 760 L 800 785 Z" fill="#F2D7A8"/><path d="M842 752 L 860 760 L 842 768Z" fill="#333"/></g>'
S['form']=clipboard(form_inner)
grid='<g stroke="#B9C6D6" stroke-width="5">'+''.join(f'<line x1="300" y1="{y}" x2="700" y2="{y}"/>' for y in range(260,861,100))+''.join(f'<line x1="{x}" y1="260" x2="{x}" y2="860"/>' for x in (300,420,700))+'</g>'
tally=''
import random; random.seed(3)
for r in range(6):
    y=275+r*100; n=random.randint(2,7)
    for k in range(min(n,4)): tally+=f'<line x1="{450+k*28}" y1="{y+10}" x2="{450+k*28}" y2="{y+70}" stroke="#1F6F8B" stroke-width="9" stroke-linecap="round"/>'
    if n>4: tally+=f'<line x1="438" y1="{y+60}" x2="{450+3*28+14}" y2="{y+20}" stroke="#E5392C" stroke-width="9" stroke-linecap="round"/>'
    for k in range(n-5 if n>5 else 0): tally+=f'<line x1="{600+k*28}" y1="{y+10}" x2="{600+k*28}" y2="{y+70}" stroke="#1F6F8B" stroke-width="9" stroke-linecap="round"/>'
    tally+=f'<rect x="320" y="{y+28}" width="80" height="18" rx="9" fill="#9FB3C8"/>'
S['checksheet']=clipboard(grid+tally)
S['counter']=svg('''<g filter="url(#sh)">
<rect x="430" y="700" width="140" height="200" fill="url(#steel)"/><rect x="300" y="880" width="400" height="50" rx="20" fill="url(#steel)"/>
<rect x="150" y="260" width="700" height="460" rx="60" fill="url(#tealv)"/><rect x="175" y="285" width="650" height="60" rx="30" fill="#fff" opacity=".18"/>
<rect x="220" y="360" width="560" height="220" rx="24" fill="#0A1A20"/>
<text x="500" y="525" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-weight="bold" font-size="170" fill="#4CFF7A" letter-spacing="14">0000</text>
<circle cx="270" cy="645" r="34" fill="#FFC93C"/><circle cx="370" cy="645" r="34" fill="#E5392C"/>
<rect x="560" y="625" width="220" height="40" rx="20" fill="#0B4F55"/>
<rect x="455" y="170" width="90" height="100" rx="14" fill="#555F6E"/><circle cx="500" cy="150" r="70" fill="url(#red)"/>'''+HL.format(x=480,y=125,rx=18,ry=28,r=30)+'</g>')
S['wi_book']=svg('''<g filter="url(#sh)">
<rect x="230" y="90" width="540" height="820" rx="40" fill="url(#navy)"/>
<rect x="280" y="90" width="490" height="820" rx="34" fill="#2563B8"/><rect x="280" y="90" width="490" height="820" rx="34" fill="url(#teal)" opacity=".0"/>
<rect x="230" y="90" width="90" height="820" rx="30" fill="#163E7A"/>
<rect x="250" y="200" width="50" height="24" rx="12" fill="url(#steel)"/><rect x="250" y="490" width="50" height="24" rx="12" fill="url(#steel)"/><rect x="250" y="780" width="50" height="24" rx="12" fill="url(#steel)"/>
<rect x="380" y="250" width="320" height="260" rx="30" fill="#fff" opacity=".12"/>
<text x="540" y="450" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-weight="bold" font-size="210" fill="#fff">WI</text>
<rect x="380" y="600" width="320" height="26" rx="13" fill="#9CC3F5"/><rect x="380" y="660" width="240" height="26" rx="13" fill="#9CC3F5"/>
<rect x="340" y="110" width="30" height="780" rx="15" fill="#fff" opacity=".15"/></g>''')
notes=[(240,230,'#FFE066',-6),(430,250,'#7FE3D2',4),(620,220,'#FFB066',-3),(270,470,'#FFFFFF',5),(470,480,'#FFE066',-4),(660,450,'#7FE3D2',6),(330,690,'#FFB066',3),(560,700,'#FFFFFF',-5),(740,660,'#FFE066',2)]
nt=''.join(f'<g transform="rotate({r} {x+80} {y+80})"><rect x="{x}" y="{y}" width="160" height="160" rx="8" fill="{c}"/><rect x="{x+22}" y="{y+50}" width="110" height="14" rx="7" fill="#000" opacity=".12"/><rect x="{x+22}" y="{y+85}" width="80" height="14" rx="7" fill="#000" opacity=".12"/><circle cx="{x+80}" cy="{y+18}" r="16" fill="#E5392C"/></g>' for x,y,c,r in notes)
S['board']=svg(f'''<g filter="url(#sh)"><rect x="110" y="140" width="820" height="720" rx="36" fill="#9A5B2E"/>
<rect x="150" y="180" width="740" height="640" rx="18" fill="#D9A066"/><rect x="150" y="180" width="740" height="640" rx="18" fill="#C98B4E" opacity=".35"/>
<line x1="520" y1="200" x2="520" y2="800" stroke="#fff" stroke-width="8" stroke-dasharray="26 18" opacity=".6"/><line x1="170" y1="500" x2="870" y2="500" stroke="#fff" stroke-width="8" stroke-dasharray="26 18" opacity=".6"/>
{nt}</g>''')
S['material_cart']=svg('''<g filter="url(#sh)">
<rect x="180" y="300" width="40" height="560" rx="18" fill="url(#steel)"/>
<rect x="150" y="620" width="700" height="44" rx="16" fill="url(#steel)"/><rect x="150" y="800" width="700" height="44" rx="16" fill="url(#steel)"/>
<rect x="780" y="620" width="34" height="220" fill="url(#steel)"/><rect x="190" y="620" width="34" height="220" fill="url(#steel)"/>
<path d="M300 420 L 760 420 L 730 620 L 330 620 Z" fill="#2E6FD0"/><path d="M300 420 L 760 420 L 752 470 L 308 470 Z" fill="#5C94E8"/>
<rect x="430" y="500" width="200" height="60" rx="14" fill="#fff" opacity=".85"/>
<circle cx="250" cy="900" r="46" fill="#2B3240"/><circle cx="250" cy="900" r="18" fill="#9AA4B4"/><circle cx="760" cy="900" r="46" fill="#2B3240"/><circle cx="760" cy="900" r="18" fill="#9AA4B4"/>
</g>''')
for k,v in S.items(): open(k+'.svg','w').write(v)
print(list(S))
