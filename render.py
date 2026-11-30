"""Build the original 1024px newspaper art using installed DejaVu fonts."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent
S = 3
im = Image.new('RGB', (1024*S, 1024*S), '#f5f0e5')
d = ImageDraw.Draw(im)
NAVY, RED, TEAL = '#152f42', '#b34837', '#187e7b'
INK, MUTED, GOLD = '#263a43', '#65716e', '#c18c30'
PAPER, WHITE, RULE = '#f5f0e5', '#fffdf7', '#d2cabb'
FD = Path('/usr/share/fonts/truetype/dejavu')

def fnt(size, style='sans'):
    files={'sans':'DejaVuSans.ttf','bold':'DejaVuSans-Bold.ttf',
           'serif':'DejaVuSerif.ttf','display':'DejaVuSerif-Bold.ttf'}
    if style=='italic': file='/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf'
    else: file=str(FD/files[style])
    return ImageFont.truetype(file, max(1,round(size*S)))

def rect(x,y,w,h,fill,outline=None,width=1):
    d.rectangle((round(x*S),round(y*S),round((x+w)*S),round((y+h)*S)),fill=fill,outline=outline,width=max(1,round(width*S)))

def line(points, fill=RULE, width=1):
    d.line([(round(x*S),round(y*S)) for x,y in points],fill=fill,width=max(1,round(width*S)))

def oval(x,y,w,h,fill,outline=None,width=1):
    d.ellipse((round(x*S),round(y*S),round((x+w)*S),round((y+h)*S)),fill=fill,outline=outline,width=max(1,round(width*S)))

def polygon(points,fill):
    d.polygon([(round(x*S),round(y*S)) for x,y in points],fill=fill)

def tw(s,size,style='sans'):
    return d.textlength(s,font=fnt(size,style))/S

def put(s,x,y,size=8,color=INK,style='sans',anchor=None):
    d.text((round(x*S),round(y*S)),s,font=fnt(size,style),fill=color,anchor=anchor)

def fitted(s,maxw,size,style='sans',minimum=5.0):
    while tw(s,size,style)>maxw and size>minimum: size-=.12
    return size

def wrap(s,maxw,size,style='sans'):
    lines=[]; row=''
    for word in s.split():
        test=(row+' '+word).strip()
        if row and tw(test,size,style)>maxw: lines.append(row); row=word
        else: row=test
    if row: lines.append(row)
    return lines

def paragraph(s,x,y,maxw,size=7,color=INK,style='sans',leading=None,limit=None):
    rows=wrap(s,maxw,size,style)
    if limit and len(rows)>limit: raise ValueError(f'Overflow: {s} ({len(rows)} > {limit})')
    step=leading or size*1.23
    for i,row in enumerate(rows): put(row,x,y+i*step,size,color,style)
    return len(rows)*step

def chip(label,x,y,maxw=100,confidence='CONFIRMED'):
    colors={'CONFIRMED':TEAL,'REPORTED':GOLD,'CLAIM':RED,'OFFICIAL':'#39754d'}
    size=fitted(label,maxw-8,7.0,'bold',5.0)
    w=tw(label,size,'bold')+8
    rect(x,y,w,11,colors[confidence]);put(label,x+4,y+1.4,size,WHITE,'bold')

def scene(kind,x,y,w,h):
    global im,d
    page,page_draw=im,d
    source_h=max(60,h)
    im=Image.new('RGB',(max(1,round(w*S)),round(source_h*S)),WHITE)
    d=ImageDraw.Draw(im)
    try:
        draw_scene(kind,0,0,w,source_h)
        artwork=im.resize((max(1,round(w*S)),max(1,round(h*S))),Image.Resampling.LANCZOS)
    finally:
        im,d=page,page_draw
    im.paste(artwork,(round(x*S),round(y*S)))

def draw_scene(kind,x,y,w,h):
    """Draw full-width story-specific landscape panels with layered shapes."""
    sky='#dbe9e4'; ground='#bdcdb9'; stone='#d9c6a2'; dark='#375469'
    rect(x,y,w,h,sky)
    oval(x+w*.83,y+4,14,14,'#eac178')
    rect(x,y+h-9,w,9,ground)
    if kind in ('building','government','court','school'):
        bx=x+w*.31; by=y+h-30; bw=w*.38
        rect(bx,by,bw,21,stone)
        polygon([(bx-8,by),(bx+bw/2,by-18),(bx+bw+8,by)],RED if kind=='government' else dark)
        for k in range(6): rect(bx+5+k*bw/6,by+4,5,17,WHITE)
        rect(bx-9,y+h-8,bw+18,3,dark)
        if kind=='court':
            line([(x+29,y+12),(x+29,y+38)],GOLD,2);line([(x+13,y+18),(x+45,y+18)],GOLD,2)
            for xx in (17,41):line([(x+xx,y+19),(x+xx-5,y+29),(x+xx+5,y+29),(x+xx,y+19)],GOLD,1)
    elif kind=='troops':
        for k in range(4):
            bx=x+12+k*25;rect(bx,y+20-k%2*5,17,h-30,stone)
            for j in range(2):rect(bx+4+j*7,y+24,3,5,dark)
        rect(x+w-76,y+h-25,60,13,'#75845b');rect(x+w-61,y+h-33,26,9,'#75845b')
        for xx in (x+w-63,x+w-27):oval(xx-5,y+h-18,10,10,dark)
        line([(x+w-39,y+h-30),(x+w-10,y+h-35)],dark,3)
    elif kind=='tanker':
        rect(x,y+h-18,w,18,'#75a2a6')
        polygon([(x+28,y+h-29),(x+w-20,y+h-29),(x+w-33,y+h-10),(x+38,y+h-10)],dark)
        rect(x+47,y+h-45,23,17,WHITE)
        for k in range(4):oval(x+83+k*19,y+h-37,17,12,'#ad875d')
        polygon([(x+w-54,y+h-29),(x+w-48,y+9),(x+w-40,y+23),(x+w-34,y+5),(x+w-23,y+h-29)],RED)
        polygon([(x+w-48,y+h-29),(x+w-41,y+22),(x+w-32,y+h-29)],'#efb648')
        oval(x+w-48,y-4,29,19,'#9d9c90')
        for k in range(5):line([(x+8+k*46,y+h-4),(x+29+k*46,y+h-4)],'#dfede3')
    elif kind in ('war','sudan','myanmar','gaza'):
        for k in range(6):
            bx=x+8+k*w/6;bh=17+(k%3)*5
            rect(bx,y+h-9-bh,w/8,bh,'#a6ad9a' if kind!='myanmar' else stone)
            for j in range(2):rect(bx+4+j*8,y+h-7-bh,3,5,WHITE)
            if kind=='myanmar':polygon([(bx-3,y+h-9-bh),(bx+w/16,y+h-21-bh),(bx+w/8+3,y+h-9-bh)],RED)
        cx=x+w*.69;cy=y+12
        line([(cx-20,cy),(cx+20,cy)],dark,2);line([(cx,cy-5),(cx,cy+7)],dark,2)
        for side in (-1,1):oval(cx+side*17-6,cy-4,12,5,dark)
        if kind=='gaza':
            rect(x+40,y+22,21,h-31,WHITE);rect(x+49,y+27,4,15,RED);rect(x+44,y+32,14,4,RED)
        else:polygon([(x+97,y+h-5),(x+103,y+h-22),(x+110,y+h-5)],RED)
    elif kind=='taiwan':
        rect(x+12,y+21,57,h-30,WHITE);polygon([(x+7,y+21),(x+40,y+7),(x+74,y+21)],RED)
        for k in range(4):rect(x+18+k*12,y+25,5,h-34,stone)
        rect(x+w-83,y+27,61,h-33,TEAL);line([(x+w-70,y+33),(x+w-34,y+33)],NAVY,2)
        polygon([(x+w-67,y+12),(x+w-39,y+16),(x+w-45,y+34),(x+w-72,y+28)],WHITE)
        line([(x+w-63,y+22),(x+w-57,y+27),(x+w-48,y+19)],TEAL,2)
        for k in range(4):rect(x+87+k*12,y+27-k*4,7,h-36,dark)
    elif kind=='quake':
        for k in range(6):
            bx=x+8+k*28;bh=15+(k%3)*9
            rect(bx,y+h-9-bh,21,bh,stone if k%2 else dark)
            for j in range(3):rect(bx+3+j*5,y+h-7-bh,2,4,WHITE)
        line([(x+13,y+h-3),(x+70,y+h-3),(x+82,y+h-13),(x+96,y+h-4),(x+w-7,y+h-4)],RED,2)
        px=x+w-56;line([(px-21,y+14),(px+25,y+14)],dark,3)
        polygon([(px-4,y+14),(px+9,y+5),(px+16,y+5),(px+9,y+14)],dark)
    elif kind=='crypto':
        for k in range(3):oval(x+24+k*23,y+10+k*3,37,37,GOLD,WHITE,1)
        put('$',x+55,y+14,24,WHITE,'bold')
        line([(x+127,y+12),(x+147,y+20),(x+161,y+16),(x+181,y+36),(x+210,y+44)],RED,3)
        polygon([(x+210,y+44),(x+197,y+41),(x+205,y+33)],RED)
    elif kind=='space':
        rect(x,y,w,h,'#173f5b')
        for a,b in [(12,9),(43,26),(77,12),(127,21),(178,8),(213,31)]:oval(x+a,y+b,1.5,1.5,WHITE)
        oval(x+8,y+h-14,w*.39,14,'#719da0')
        cx=x+w*.68;line([(cx,y+12),(cx-25,y-1)],GOLD,1)
        polygon([(cx-11,y+h-5),(cx-7,y+10),(cx+7,y+10),(cx+12,y+h-5)],stone)
        polygon([(cx-13,y+h-5),(cx+14,y+h-5),(cx+8,y+h),(cx-7,y+h)],RED)
        oval(cx-13,y+3,27,14,WHITE);line([(cx-11,y+11),(cx-8,y+20),(cx+8,y+20),(cx+11,y+11)],'#d8c8a3',1)
    elif kind=='health':
        rect(x+23,y+20,w-51,h-28,WHITE);polygon([(x+15,y+20),(x+36,y+7),(x+w-42,y+7),(x+w-20,y+20)],TEAL)
        rect(x+61,y+25,6,18,RED);rect(x+55,y+31,18,6,RED)
        for k in range(3):
            cx=x+113+k*27;oval(cx,y+17,11,11,'#d8c292');rect(cx-2,y+28,15,h-36,'#d5e5dc')

FACT_CHIPS={2:'1ST DEPLOYMENT',3:'3 TANKERS, IRAN SAYS',4:'1,246 CLAIMED',
            5:'OFFER REJECTED',6:'KMT 11 · DPP 10',7:'COALITION WINS',
            8:'$6.3B HACK',9:'PILOT APPROVED',10:'14 KILLED',
            11:'81 CHARGES',12:'LANDED 21:21 UTC',13:'6,025 DEAD'}

def panel(number,region,status,title,body,why,source,kind,x,y,w=242,h=148,sceneh=52):
    rect(x,y,w,h,WHITE,RULE,.7)
    scene(kind,x+1,y+1,w-2,sceneh)
    rect(x+5,y+4,20,14,NAVY);put(f'{number:02}',x+8,y+5,7.2,WHITE,'bold')
    chip(FACT_CHIPS[number],x+w-142,y+4,136,status)
    title_size=10.5
    title_rows=wrap(title,w-12,title_size,'display')
    if len(title_rows)>2:raise ValueError(f'Card title overflow: {title}')
    body_size=8.5
    body_width=w-12
    body_rows=wrap(body,body_width,body_size,'bold')
    while len(body_rows)<3 and body_width>160:
        body_width-=2
        body_rows=wrap(body,body_width,body_size,'bold')
    if len(body_rows)>3:raise ValueError(f'Card body overflow: {number}: {body}')
    why_line='Why: '+why
    why_size=6.5
    stamp='Sun 29 Nov · '+source
    stamp_size=6.5
    # Use card-local visible glyph bounds, not font-origin offsets.
    # The last group's ink ends exactly 5px above this card's border.
    groups=[([region.upper()],7.0,'bold',NAVY,0),
            (title_rows,title_size,'display',NAVY,12),
            (body_rows,body_size,'bold',NAVY,10),
            ([why_line],why_size,'bold','#872f26',0),
            ([stamp],stamp_size,'bold',NAVY,0)]
    measured=[]
    for rows,size,style,color,leading in groups:
        bounds=[d.textbbox((0,0),row,font=fnt(size,style)) for row in rows]
        top=min(b[1] for b in bounds)/S
        bottom=max(b[3] for b in bounds)/S
        height=(len(rows)-1)*leading+bottom-top
        measured.append((rows,size,style,color,leading,top,height))
    content_top=sceneh+4
    gap=(h-5-content_top-sum(group[6] for group in measured))/4
    if gap<1:raise ValueError(f'Card text groups overlap: {number}: {gap}')
    cursor=content_top
    for rows,size,style,color,leading,top,height in measured:
        for k,row in enumerate(rows):
            put(row,x+6,y+cursor-top+k*leading,size,color,style)
        cursor+=height+gap

LEADS=[
 ('Saudi Arabia · Conflict','CONFIRMED','Pakistan sends troops to Saudi Arabia','August pact’s first deployment after Houthis hit Jeddah port, Saudi gas sites. Coalition: 3 cruise missiles + drone downed.','The pact becomes active.','PBS · BBC · SCMP','troops'),
 ('Strait of Hormuz · Conflict','CLAIM',"Iran’s Guards say 3 tankers hit mines",'IRGC: 3 ships mined, unverified. CENTCOM: IRGC minelayer destroyed; routes clear.','Shipping risk rises.','IRGC claim · US CENTCOM','tanker'),
 ('Russia / Ukraine · Drone war','CLAIM','Russia claims 1,246 drones downed','Unverified. Strikes kill 10+ in Zaporizhzhia, Odesa, Kharkiv; child, 14, rescued. Zelensky ready for front-line ceasefire.','Civilian toll continues.','CBS · Euronews · The Hindu','war'),
 ('Israel · Politics','CONFIRMED','Eisenkot rejects unity offer','Rejects Netanyahu’s rotating premiership; seeks minority govt. Bloc: 48/120 seats, outside support in play.','Coalition math shifts.','Al Jazeera · Guardian · PBS','government'),
 ('Taiwan · Election results','CONFIRMED','DPP gains; KMT holds Taipei','Sunday results: Chiang holds Taipei, 53.7%; DPP wins 10 of 22. Nuclear YES: 7,434,677.','Local balance tightens.','Guardian · BBC · PBS','taiwan'),
 ('Victoria, Australia · Election results','CONFIRMED','Coalition wins; Carroll concedes','Jess Wilson set to be first woman elected premier, first millennial premier. Labor ruled since 2014.','Labor’s long rule ends.','Guardian · ABC Australia','government'),
 ('Global · Crypto / tech','REPORTED','Binance hack takes about $6.3B','~$6.3B stolen in minutes; N Korea suspected. World Liberty Financial token falls >50%; firm blames Binance.','Trust in exchanges hit.','Yonhap · CNBC','crypto'),
 ('Gaza · Conflict / diplomacy','REPORTED','Pilot stabilization force approved','Israeli caretaker govt OKs pilot International Stabilization Force. MSF: 2 staff died Fri; Israeli drones hurt 5 Palestinians Sun.','Plan meets civilian toll.','France 24 · Le Monde · UN News','gaza'),
 ('Sudan · Conflict','REPORTED','14 civilians killed in Kordofan','Kordofan Observatory reports West Kordofan drone attacks, blaming Sudanese army drones. The civilian toll is reported Sunday.','Civilians bear the war.','The Hindu','sudan'),
 ('Philippines / The Hague · Justice','REPORTED','Duterte trial opens Monday','Ex-president Rodrigo Duterte: 81 ICC crimes-against-humanity charges over drug war. Trial Mon; families hope for justice.','High-profile trial begins.','CBC · Guardian · BBC','court'),
 ('China / Pakistan · Space','CONFIRMED','Shenzhou-23 lands; Pakistan’s first in orbit','21:21 UTC: Muhammad Zeeshan Ali, Pakistan’s first in orbit, returns with Zhang Zhiyuan, Lai Ka-ying (Hong Kong’s first).','Pakistan’s first person in orbit.','Xinhua · BBC Urdu · SCMP','space'),
 ('DR Congo · Public health','OFFICIAL','Ebola: 6,025 dead; 12,254 cases','Government count spans eight provinces. A newborn survives treatment after the mother dies, as the vast health emergency continues.','A vast health emergency.','DR Congo government · Africanews','health'),
]

BRIEFS=[
 ('SpaceX denies report Iran used Starlink against US forces.','Al Jazeera / CNBC','R'),
 ('Uganda starts first African trial of mRNA Bundibugyo Ebola vaccine.','Al Jazeera','R'),
 ('Tens of thousands rally in Tbilisi, Georgia for EU path.','Tagesschau / Euronews','C'),
 ('UK DWP systems offline after cyberattack; no evidence personal data compromised.','Fox News / SCMP','R'),
 ('Nvidia Blackwell chips found at Chinese site linked to Alice Huang; Jensen Huang faces 3 hearings.','Straits Times / Japan Times','R'),
 ('OPEC+ set to hold oil output steady; 2027 quotas delayed by audit dispute.','The National','R'),
 ('Qatar LNG recovery falls short as winter gas demand rises; IEA warns of price risks.','OilPrice / BBC','R'),
 ('S&P lowers France outlook to negative; A+ rating retained.','France 24','C'),
 ('Indiana’s United Fidelity Bank seized, with $5.9B in assets.','Guardian / CNN','C'),
 ('Bangladesh clashes kill 2 before Hasina return; 120 Border Guard platoons sent.','The Hindu / Japan Times','R'),
 ('Crete: about 2,000 arrivals in 24h; 1,000+ rescued, 2 dead.','BBC / Al Jazeera','C'),
 ('China says Taiwan reunification “cannot be stopped” after DPP gains.','Al Jazeera / The Hindu','R'),
 ('Belgian court orders halt to Google AI data-center construction.','BBC','C'),
 ('Iran’s rial hits record 3 million per dollar.','BBC Persian','R'),
 ('US builds about 10% of power lines needed for AI and electrification.','OilPrice','R'),
 ('Chess: Sindarov leads Gukesh 3–2 in Geneva.','FIDE','R'),
 ('Estonia ends last Russia bus link Dec 1; queues form at border.','France 24 / CBC','R'),
 ('Swiss vote: 54.3% YES to easier arms exports; loud fireworks banned.','BBC / Guardian','C'),
 ('11 miners abducted and killed in Balochistan; no group claims it.','Al Jazeera / The Hindu','R'),
 ('Bondi hero Ahmed al Ahmed receives Australia’s top bravery honor.','BBC','C'),
 ('Cricket: NZ lead India by 243 runs.','Cricinfo','R'),
 ('Rugby: France beat South Africa 40–34 to win Nations Championship.','Reuters / Le Monde','C'),
 ('Russian flotilla turns back after Ukraine drones hit Benghazi corvette.','Africanews','R'),
 ('Hackers reach US Air Force Cloud One; military says system secured.','Euronews / Asahi','R'),
 ('OpenAI countersues Apple over trade secrets.','BBC / Euronews','R'),
 ('Mashaba elected Johannesburg mayor in an ANC deal.','Africanews','R'),
 ('Honduras bus crash kills at least 9 and injures 28.','Reuters','R'),
 ('Antonelli wins Qatar Grand Prix ahead of teammate George Russell.','CBC / Al Jazeera','C'),
 ('USGS: Kamchatka M6.7 at 01:15 UTC, 191 km deep; 260,000 felt it, no tsunami.','USGS','R'),
 ('Los Angeles: 100+ aftershocks after Saturday’s M5.0; LAX windows shatter and a Delta flight aborts.','BBC / Phys.org','C'),
 ('El Niño red alerts run to Monday as Piura rescues continue; Ecuador toll 34 since August.','Al Jazeera / SNGR','R'),
 ('Myanmar toll update: airstrikes over several days kill at least 60, up to 70 by some counts.','Al Jazeera / Guardian / The Hindu','R'),
 ('China launches 4 satellites at 03:53 UTC: 2 radar and 2 test craft.','Xinhua','R'),
 ('US storms, rain and wind hit homebound Thanksgiving crowds; 50,380+ flights.','FAA / CNN','R'),
 ('MotoGP: Fernandez wins in Valencia; Márquez 2nd in final race.','MotoGP','R'),
 ('Skiing: Shiffrin’s 100th slalom podium; Robinson wins Killington.','AP','R'),
]

def hero():
    x,y,w,h=16,154,584,150
    scene('building',x,y,200,h)
    # Parliament rises directly beneath the fixed donut.
    rect(x+25,y+95,150,47,'#d9c6a2')
    polygon([(x+16,y+96),(x+100,y+77),(x+184,y+96)],NAVY)
    for k in range(8):rect(x+34+k*18,y+99,9,42,WHITE)
    rect(x+17,y+141,166,5,NAVY)
    rect(x+7,y+7,20,15,NAVY);put('1',x+14,y+7,8,WHITE,'bold')
    chip('CONFIRMED',x+129,y+7,65,'CONFIRMED')
    cx,cy=x+105,y+46; outer,inner=31,17
    legend=[('PP',132,TEAL),('UPN',2,'#63a8a0'),('Vox',52,'#768647'),('PSOE',116,RED),('Others',48,'#a2a8a1')]
    angle=-90
    for name,count,color in legend:
        end=angle+count/350*360
        d.pieslice(((cx-outer)*S,(cy-outer)*S,(cx+outer)*S,(cy+outer)*S),angle,end,fill=color)
        angle=end
    oval(cx-inner,cy-inner,inner*2,inner*2,'#e1ebe4')
    put('186',cx,cy-6,10,NAVY,'bold','mm')
    put('RIGHT',cx,cy+5,4.6,NAVY,'bold','mm')
    rect(x+9,y+127,182,12,PAPER)
    put('186 of 350 seats · turnout 79.52%',x+17,y+129,5.2,NAVY,'bold')
    tx=x+204
    rect(tx,y,w-204,h,WHITE,RULE,.7)
    put('SPAIN · LOCAL ELECTIONS',tx+8,y+8,6.2,TEAL,'bold')
    put('Spain swings right',tx+8,y+23,19,NAVY,'display')
    put('Sánchez concedes after 8 years in power; Feijóo to form government',tx+8,y+55,7.0,NAVY,'display')
    put('PP 132 + UPN 2 · Vox 52 · PSOE 116 — right bloc 186 of 350',tx+8,y+73,fitted('PP 132 + UPN 2 · Vox 52 · PSOE 116 — right bloc 186 of 350',w-220,6.0,'bold',4.8),INK,'bold')
    put('Turnout 79.52% · Congress meets 23 Dec.',tx+8,y+90,5.8,INK)
    put('Why it matters: 186 seats clear the 176-seat majority for a right government.',tx+8,y+107,5.6,RED,'bold')
    bx,by=tx+8,y+123; total=w-228
    segments=[('PP 132',132,TEAL),('UPN 2',2,'#63a8a0'),('Vox 52',52,'#768647'),('PSOE 116',116,RED),('Others 48',48,'#a2a8a1')]
    xx=bx
    for label,count,color in segments:
        sw=total*count/350;rect(xx,by,sw,10,color)
        if label!='UPN 2':put(label,xx+sw/2,by+1.2,4.1,WHITE,'bold','ma')
        xx+=sw
    put('Sun 29 Nov · Guardian · CBS · Xinhua / Interior Ministry',tx+8,y+139,5.5,NAVY,'bold')

LAND = [
    [(31.2, 40.0), (31.9, 40.2), (29.3, 39.7), (31.2, 40.0)],
    [(90.4, 36.3), (91.2, 36.4), (91.1, 37.0), (90.4, 36.3)],
    [(98.1, 36.4), (98.1, 37.2), (96.3, 37.8), (98.1, 36.4)],
    [(98.5, 35.0), (99.6, 35.5), (98.7, 36.6), (98.0, 34.6), (98.5, 35.0)],
    [(63.9, 28.8), (63.1, 31.9), (62.2, 31.9), (62.3, 29.5), (63.9, 28.8)],
    [(89.9, 28.8), (92.5, 32.2), (91.7, 35.4), (89.1, 35.6), (88.0, 34.8), (88.3, 34.1), (87.8, 34.7), (86.5, 33.7), (82.0, 34.5), (81.7, 31.0), (83.6, 30.5), (84.9, 29.0), (86.0, 29.2), (86.8, 28.1), (87.9, 28.3), (87.6, 29.2), (88.9, 29.9), (89.6, 28.0), (89.9, 28.8)],
    [(80.2, 26.9), (82.1, 27.3), (79.3, 26.9), (80.2, 26.9)],
    [(87.3, 25.3), (87.6, 25.9), (88.4, 25.5), (90.2, 26.1), (91.9, 27.9), (90.2, 27.1), (88.2, 27.3), (88.3, 26.5), (86.3, 25.3), (87.3, 25.3)],
    [(84.8, 24.6), (83.4, 24.9), (84.3, 25.2), (84.2, 26.5), (83.6, 25.7), (83.2, 26.5), (83.3, 24.8), (84.8, 24.6)],
    [(79.4, 26.6), (76.5, 23.5), (78.8, 25.0), (79.4, 26.6)],
    [(82.7, 24.5), (82.3, 26.1), (80.3, 25.1), (82.4, 23.1), (83.1, 23.5), (82.7, 24.5)],
    [(85.1, 22.7), (84.8, 23.4), (83.9, 23.0), (85.1, 22.7)],
    [(83.7, 19.9), (84.5, 21.5), (83.4, 20.8), (83.7, 19.9)],
    [(29.8, 19.5), (31.0, 19.8), (29.3, 19.9), (29.8, 19.5)],
    [(27.9, 18.7), (29.4, 19.4), (26.4, 18.9), (27.9, 18.7)],
    [(89.2, 14.7), (87.7, 15.7), (86.4, 15.6), (86.2, 16.3), (85.9, 15.8), (89.3, 13.5), (89.2, 14.7)],
    [(90.0, 12.7), (90.4, 13.0), (88.9, 13.5), (89.4, 12.3), (90.0, 12.7)],
    [(34.4, 10.9), (35.3, 12.0), (33.5, 11.8), (34.4, 10.9)],
    [(89.9, 10.9), (89.5, 12.2), (89.5, 9.9), (89.9, 10.9)],
    [(48.1, 10.5), (47.2, 10.6), (47.3, 10.0), (48.1, 9.7), (48.1, 10.5)],
    [(49.2, 8.7), (50.4, 10.8), (48.5, 11.1), (49.2, 10.0), (48.3, 9.2), (49.2, 8.7)],
    [(26.3, 6.8), (27.7, 7.3), (25.8, 7.3), (26.3, 6.8)],
    [(46.0, 6.5), (44.8, 7.4), (43.2, 6.8), (46.0, 6.5)],
    [(1.4, 6.5), (2.8, 6.7), (0.0, 7.0), (0.0, 5.8), (1.4, 6.5)],
    [(24.8, 5.7), (27.4, 6.2), (24.1, 7.8), (23.7, 8.6), (24.4, 9.1), (27.1, 9.7), (27.8, 10.8), (28.7, 9.3), (28.3, 7.7), (29.5, 7.7), (31.2, 8.8), (32.1, 8.2), (34.5, 10.5), (30.2, 12.0), (31.9, 11.3), (32.1, 12.2), (33.4, 12.2), (31.4, 12.5), (28.9, 14.7), (28.8, 14.1), (29.0, 15.1), (27.4, 16.3), (27.7, 18.0), (26.6, 16.6), (23.2, 17.1), (23.3, 19.6), (25.8, 19.0), (25.3, 20.6), (26.8, 20.8), (27.4, 22.6), (30.1, 21.5), (30.1, 22.5), (30.6, 21.6), (32.8, 22.0), (35.7, 23.8), (36.0, 25.0), (38.9, 25.8), (40.4, 27.0), (38.6, 31.1), (36.8, 31.9), (35.1, 34.6), (33.8, 34.4), (34.2, 35.3), (31.9, 36.4), (32.4, 36.8), (31.3, 37.7), (31.7, 38.4), (30.3, 40.0), (29.2, 39.5), (29.0, 38.0), (29.8, 36.8), (29.4, 37.0), (30.5, 30.5), (27.4, 26.7), (28.6, 23.9), (28.3, 22.7), (27.5, 23.0), (25.7, 21.3), (21.2, 19.9), (18.1, 16.2), (19.6, 18.6), (18.8, 18.1), (15.4, 13.8), (15.9, 11.4), (12.8, 8.9), (9.1, 8.1), (7.9, 8.6), (8.2, 8.0), (4.2, 9.9), (6.4, 8.6), (3.9, 7.9), (5.3, 7.0), (3.3, 6.8), (5.1, 6.6), (3.7, 6.0), (6.5, 5.2), (19.8, 6.3), (23.3, 6.3), (23.6, 5.0), (24.8, 5.7)],
    [(18.3, 4.7), (20.4, 4.7), (21.9, 5.7), (18.5, 6.0), (17.4, 5.6), (18.8, 5.5), (16.8, 5.1), (18.3, 4.7)],
    [(26.0, 4.7), (29.9, 5.1), (32.8, 6.4), (31.1, 6.6), (32.0, 7.4), (30.9, 7.3), (31.6, 7.8), (28.4, 7.2), (29.7, 6.2), (25.0, 5.2), (26.0, 4.7)],
    [(22.1, 4.5), (23.1, 5.1), (21.5, 4.9), (22.1, 4.5)],
    [(24.1, 4.8), (23.3, 4.6), (24.9, 4.5), (24.1, 4.8)],
    [(16.5, 5.2), (15.0, 5.0), (15.3, 4.4), (17.9, 4.6), (16.5, 5.2)],
    [(19.9, 3.8), (20.6, 4.0), (17.3, 4.1), (19.9, 3.8)],
    [(66.0, 5.4), (64.3, 5.0), (65.5, 4.1), (69.1, 3.7), (66.2, 4.4), (65.4, 4.9), (66.0, 5.4)],
    [(23.7, 3.6), (27.8, 4.2), (23.0, 3.7), (23.7, 3.6)],
    [(79.7, 3.6), (81.7, 3.9), (80.4, 4.4), (85.3, 4.6), (86.5, 5.3), (89.0, 4.8), (98.8, 5.6), (100.0, 5.8), (100.0, 7.0), (99.3, 7.1), (99.8, 7.7), (95.4, 8.4), (95.0, 9.8), (93.6, 10.8), (93.3, 9.2), (95.7, 7.6), (93.1, 8.6), (89.5, 8.6), (87.5, 9.8), (89.3, 10.5), (88.4, 12.1), (85.4, 14.0), (85.9, 15.3), (85.1, 15.4), (84.8, 14.0), (83.6, 14.2), (83.8, 13.6), (82.8, 14.1), (84.0, 14.6), (83.1, 15.3), (83.8, 17.2), (82.2, 18.7), (79.4, 19.5), (80.4, 21.3), (79.2, 22.6), (77.8, 21.3), (77.6, 22.4), (79.0, 24.6), (77.3, 22.8), (77.0, 20.3), (76.2, 20.5), (75.4, 18.7), (72.3, 20.6), (71.5, 22.8), (70.2, 19.1), (68.4, 17.9), (65.9, 17.9), (63.3, 16.7), (64.4, 18.3), (65.7, 17.7), (66.6, 18.8), (65.4, 20.2), (62.1, 21.5), (59.7, 16.8), (59.4, 17.3), (59.0, 16.7), (61.9, 21.7), (64.2, 22.0), (60.9, 26.3), (61.3, 29.1), (59.7, 30.5), (59.9, 31.6), (58.9, 33.0), (57.2, 34.4), (55.1, 34.5), (53.3, 30.0), (53.8, 28.0), (52.4, 25.3), (52.6, 24.0), (51.2, 23.3), (47.5, 23.7), (45.4, 21.6), (45.3, 18.9), (48.4, 15.1), (52.6, 14.6), (52.9, 15.6), (55.3, 16.6), (56.0, 15.9), (59.4, 16.4), (60.0, 14.8), (57.7, 14.8), (57.3, 14.0), (61.6, 13.3), (60.2, 12.4), (60.9, 11.9), (59.4, 12.7), (58.5, 12.1), (58.0, 13.6), (56.3, 13.8), (56.2, 14.9), (53.7, 12.3), (55.1, 13.8), (54.5, 14.4), (52.5, 12.7), (50.9, 13.0), (49.4, 14.8), (47.5, 14.8), (47.4, 13.0), (49.6, 12.8), (48.7, 11.5), (52.3, 10.1), (52.4, 9.1), (52.9, 9.0), (53.0, 10.0), (55.5, 9.9), (56.7, 9.2), (56.5, 8.6), (58.1, 8.3), (55.9, 8.1), (57.1, 6.9), (56.2, 6.7), (53.6, 9.6), (52.9, 8.5), (51.6, 8.7), (51.4, 7.8), (56.8, 5.3), (61.4, 6.3), (59.2, 6.5), (60.3, 7.3), (62.2, 6.6), (62.1, 6.0), (62.9, 6.5), (66.8, 5.6), (69.0, 6.1), (68.5, 5.3), (70.2, 4.8), (70.1, 6.6), (70.8, 6.2), (70.7, 4.8), (72.6, 5.1), (72.4, 4.5), (74.2, 4.1), (79.7, 3.6)],
    [(63.6, 13.5), (63.7, 14.6), (65.0, 14.7), (65.2, 13.6), (64.0, 12.6), (64.7, 12.0), (63.0, 12.6), (63.6, 13.5)],
    [(55.1, 2.9), (56.0, 3.1), (54.4, 3.7), (52.9, 2.9), (55.1, 2.9)],
    [(57.1, 2.7), (57.6, 2.8), (54.8, 2.7), (57.1, 2.7)],
    [(31.0, 1.9), (32.8, 2.0), (27.6, 3.8), (25.1, 3.8), (26.4, 3.5), (25.6, 3.2), (26.4, 3.0), (25.9, 2.7), (27.3, 2.6), (24.6, 2.3), (31.0, 1.9)],
    [(42.5, 1.8), (44.2, 2.0), (41.1, 2.2), (46.6, 2.4), (44.4, 2.7), (45.1, 2.7), (44.9, 3.6), (44.0, 3.7), (44.6, 4.4), (43.1, 4.9), (44.0, 5.4), (42.7, 5.5), (43.8, 5.5), (38.9, 6.8), (38.0, 8.3), (35.7, 7.3), (35.0, 6.3), (35.9, 5.6), (34.8, 5.7), (35.7, 5.4), (33.7, 4.0), (29.6, 3.3), (32.6, 2.3), (42.5, 1.8)],
]

def map_panel():
    x,y,w,h=610,154,398,150
    rect(x,y,w,h,WHITE,RULE,.7)
    put('WHERE IT HAPPENED · PINS = LEAD NUMBERS',x+9,y+6,6.4,NAVY,'bold')
    gx,gy,gw,gh=x+7,y+20,w-14,104
    rect(gx,gy,gw,gh,'#eaf1f3')
    # Natural Earth 110m land: 39 simplified rings, 445 points;
    # Public domain, Antarctica omitted. Fit the occupied land extent to the box.
    def normalized(px,py):return (gx+px/100*gw,gy+(py-1.4)/40.3*gh)
    def project(lat,lon):return normalized((lon+180)/360*100,(90-lat)/180*50)
    for lon in (-120,-60,0,60,120):
        px=project(0,lon)[0]
        line([(px,gy),(px,gy+gh)],'#dce7e8',.35)
    for lat in (-30,0,30,60):
        py=project(lat,0)[1]
        line([(gx,py),(gx+gw,py)],'#dce7e8',.35)
    for ring in LAND:
        points=[normalized(px,py) for px,py in ring]
        polygon(points,'#c9b183')
        line(points,'#ad966b',.35)
    places={1:(40.42,-3.70),2:(24.71,46.68),3:(26.57,56.25),
            4:(50.45,30.52),5:(31.77,35.21),6:(25.03,121.57),
            7:(-37.81,144.96),9:(31.50,34.47),10:(12.5,28.5),
            11:(52.08,4.32),12:(41.0,100.0),13:(-2.0,23.0)}
    true_centers={number:project(*place) for number,place in places.items()}
    offsets={1:(-10,3),11:(-5,-7),4:(0,-6),5:(-8,-2),
             9:(-18,12),2:(1,13),3:(9,-1),10:(0,10),13:(-5,17)}
    centers={n:(px+offsets.get(n,(0,0))[0],py+offsets.get(n,(0,0))[1])
             for n,(px,py) in true_centers.items()}
    radius=6.75
    for n,center in centers.items():
        if center!=true_centers[n]:
            line([true_centers[n],center],NAVY,.65)
            oval(true_centers[n][0]-.8,true_centers[n][1]-.8,1.6,1.6,NAVY)
    minimum=min(math.dist(a,b) for i,a in centers.items() for j,b in centers.items() if i<j)
    if minimum<2*radius+.3:raise ValueError(f'Map pins overlap: {minimum:.2f}px')
    for number,(px,py) in centers.items():
        oval(px-radius,py-radius,2*radius,2*radius,NAVY,WHITE,.65)
        put(str(number),px,py,7.5,WHITE,'bold','mm')
    keys=['1 Spain','2 Saudi Arabia','3 Hormuz','4 Ukraine','5 Israel',
          '6 Taiwan','7 Victoria','8 Crypto — online','9 Gaza','10 Sudan',
          '11 ICC','12 China / Pakistan','13 DR Congo']
    for row,entries in enumerate((keys[:7],keys[7:])):
        widths=[tw(key,6.5,'bold') for key in entries]
        gap=(w-16-sum(widths))/(len(entries)-1)
        xx=x+8
        for key,width in zip(entries,widths):
            put(key,xx,y+127+row*11,6.5,NAVY,'bold')
            xx+=width+gap

def render():
    put('THE WORLD IN ONE DAY',16,10,11,TEAL,'bold')
    put('49 STORIES · 14 REGIONS · 32 FIELDS · 13 DRAWN SCENES',1008,12,7.2,NAVY,'bold','ra')
    put('Sunday 29 November 2026',14,27,40,NAVY,'display')
    sub='Spain swings right · Iran claims 3 tankers hit Hormuz mines · Zelensky offers a front-line ceasefire'
    put(sub,18,82,fitted(sub,988,11.5,'italic'),RED,'italic')
    put('All happened or first reported Sunday 29 November 2026 · Sunday results and toll updates are labeled · ≈ means approximate time',18,103,6.8,MUTED)
    rect(16,116,992,1,NAVY)
    put('SUNDAY IN UTC',18,121,5.8,TEAL,'bold')
    timeline='00:10 Taiwan count · 08:00 Spain polls open · 11:00 Swiss close · 14:00 Davis Cup final · 15:47 Cygnus · 16:00 Qatar GP · 19:00 Spain close · 21:21 Shenzhou lands · ≈22:00 Italy Davis Cup · 22:00 Ecuador close · 23:26 Sánchez concedes'
    put(timeline,108,121,6.5,NAVY,'bold')
    stats=[('186','seats · right bloc'),('38.7M','eligible Spanish voters'),('7,434,677','Taiwan YES votes'),('3','tankers · IRGC claim'),('6,025','Ebola deaths · govt'),('54.3%','Swiss YES · arms')]
    for i,(n,label) in enumerate(stats):
        xx=18+i*164
        put(n,xx,133,16 if i==2 else 18,NAVY,'display')
        put(label,xx+tw(n,16 if i==2 else 18,'display')+5,140,6.5,NAVY,'bold')
    hero()
    map_panel()
    for i,entry in enumerate(LEADS):
        row=i//4;col=i%4
        xx=16+col*250
        panel(i+2,*entry,xx,312+row*155,242,148,52)
    rect(16,780,992,15,TEAL)
    put('ALSO ON SUNDAY 29 NOVEMBER',23,782,6.7,WHITE,'bold')
    put('36 briefs · C confirmed · R reported · sources named',1000,782,5.7,WHITE,anchor='ra')
    brief_labels=[
        'SpaceX denies Iran used Starlink against US forces (AJ/CNBC)',
        'Uganda starts mRNA Ebola vaccine trial (Al Jazeera)',
        'Tbilisi: tens of thousands rally for EU path (DW/Euronews)',
        'UK DWP cyberattack: offline; no personal-data breach evidence (SCMP)',
        'China: Blackwell chips found; Huang faces 3 hearings (ST/JT)',
        'OPEC+: output hold; 2027 quotas delayed by audit dispute (National)',
        'Qatar LNG lags winter demand; IEA warns on prices (BBC/OilPrice)',
        'France: S&P outlook negative, A+ retained (France 24)',
        'Indiana: United Fidelity Bank seized, $5.9B assets (CNN/Guardian)',
        'Bangladesh: 2 dead; 120 Border Guard platoons (Hindu/JT)',
        'Crete: ~2,000 arrivals; 1,000+ rescued, 2 dead (BBC/AJ)',
        'China: Taiwan reunification “cannot be stopped” (AJ/Hindu)',
        'Belgium: court halts Google AI data center (BBC)',
        'Iran: rial hits record 3 million per dollar (BBC Persian)',
        'US builds ~10% of power lines needed for AI demand (OilPrice)',
        'Chess: Sindarov leads Gukesh 3–2 in Geneva (FIDE)',
        'Estonia: last Russia bus link ends Dec 1; queues (F24/CBC)',
        'Swiss: arms exports 54.3% YES; loud fireworks banned (BBC)',
        'Balochistan: 11 miners abducted, killed; no claim (AJ/Hindu)',
        'Bondi hero Ahmed al Ahmed gets top bravery honor (BBC)',
        'Cricket: NZ lead India by 243 runs (Cricinfo)',
        'Rugby: France beat South Africa 40–34 for title (Reuters/LM)',
        'Russian flotilla turns back after Benghazi drone hit (Africanews)',
        'US Air Force Cloud One hacked; system secured (Euronews/Asahi)',
        'OpenAI countersues Apple over trade secrets (BBC/Euronews)',
        'Mashaba elected Johannesburg mayor in ANC deal (Africanews)',
        'Honduras: bus crash kills 9+, injures 28 (Reuters)',
        'Qatar GP: Antonelli wins ahead of George Russell (CBC/AJ)',
        'Kamchatka: M6.7, 01:15 UTC, 191km deep; no tsunami (USGS)',
        'LA: 100+ aftershocks; LAX damage, Delta aborts landing (BBC)',
        'Piura rescues; alerts to Monday; Ecuador toll 34 since Aug (AJ/SNGR)',
        'Myanmar: Sunday toll update 60–70 after days of strikes (AJ)',
        'China: 4 satellites at 03:53 UTC, 2 radar + 2 test (Xinhua)',
        'US storms hit homebound crowds; 50,380+ flights (FAA/CNN)',
        'MotoGP: Fernandez wins Valencia; Márquez 2nd in finale (MotoGP)',
        'Skiing: Shiffrin 100th slalom podium; Robinson wins (AP)',
    ]
    for i,(story,source,confidence) in enumerate(BRIEFS):
        row=i%12;col=i//12;xx=18+col*332; yy=800+row*11.5
        tagcolor=TEAL if confidence=='C' else GOLD
        oval(xx,yy+1,5,5,tagcolor)
        n=14+i
        sentence=f'{n:02} {confidence}  '+brief_labels[i]
        size=7.5
        if tw(sentence,size,'bold')>320:raise ValueError(f'Brief overflow: {n}')
        put(sentence,xx+7,yy,size,NAVY,'bold')
    line([(16,938),(1008,938)],NAVY,.8)
    put('DATE CHECK  Sat 28 Nov exclusions: Kunar school blast, Macy’s parade, Libertadores final, Qatar GP pole, Falklands ruling. Taiwan / Victoria: Sunday results.',18,942,7,'#872f26','bold')
    put('HOW SURE  OFFICIAL = authority record · CONFIRMED = 2+ outlets · REPORTED = outlet / witnesses · CLAIM = one side, unverified.',18,953,7,NAVY,'bold')
    put('14 REGIONS: W Europe · E Europe · Russia/Ukraine · Middle East · E Asia · S Asia · SE Asia · Oceania · N Africa · E Africa · Central Africa · Southern Africa · N America · Latin America',18,964,7,NAVY,'bold')
    paragraph('32 FIELDS: politics · elections · defense · conflict · maritime security · technology · cyber · crypto/finance · banking · energy · public health · science · space · climate · weather · disaster · migration · justice · society · diplomacy · culture · transport · aviation · football · rugby · MotoGP · Formula 1 · chess · cricket · skiing · Davis Cup · athletics',18,975,988,7,NAVY,'bold',leading=9,limit=2)
    rect(0,997,1024,27,NAVY)
    put('THE WORLD IN ONE DAY · SUNDAY 29 NOVEMBER 2026 · 49 STORIES · ALL HAPPENED OR FIRST REPORTED SUNDAY',512,1005,6.5,WHITE,'bold','ma')
    im.resize((1024,1024),Image.Resampling.LANCZOS).save(ROOT/'entry.png',format='PNG',optimize=True,compress_level=9)

if __name__=='__main__':
    if len(LEADS)!=12 or len(BRIEFS)!=36:raise ValueError('coverage count mismatch')
    render()
    print('Rendered: 49 stories, 14 regions, 32 fields, 13 drawn scenes')
