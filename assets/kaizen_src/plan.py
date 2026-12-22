# Kaizen video plan: shots (narration chunks = captions) and beats (visuals).
# A beat starts on caption chunk `c` of its shot. Times come from the transcript in build.py.
from PIL import Image
A = '/home/administrator/Documents/KAIZEN/video/public/assets/'
_ratio = {}
def ratio(src):
    if src not in _ratio:
        try:
            im = Image.open(A + src); _ratio[src] = im.height / im.width
        except Exception:
            _ratio[src] = 2.7
    return _ratio[src]

def C(name, x, y=1080, h=860, **kw):
    """Character image sized by height so every pose has the same body scale."""
    src = f'kaizen/{name}.png'
    w = round(h / ratio(src))
    d = {'type': 'img', 'src': src, 'x': x, 'y': y, 'w': w, 'idle': kw.pop('idle', 'bob')}
    d.update(kw); return d
def P(name, x, y, w, **kw):
    d = {'type': 'img', 'src': f'kaizen/{name}.png', 'x': x, 'y': y, 'w': w}; d.update(kw); return d
def B(text, x, tail, y=590, tone='light', at=0.8, **kw):
    d = {'type': 'bubble', 'text': text, 'x': x, 'y': y, 'tail': tail, 'tone': tone, 'at': at}; d.update(kw); return d
def S(lines, x, y, rot=-3, at=0.5, **kw):
    d = {'type': 'sign', 'lines': lines, 'x': x, 'y': y, 'rotate': rot, 'at': at}; d.update(kw); return d
def CO(title, text=None, at=0.6, **kw):
    d = {'type': 'callout', 'title': title, 'at': at}
    if text: d['text'] = text
    d.update(kw); return d
def CK(title, items, x=660, y=928, w=696, **kw):
    d = {'type': 'checklist', 'title': title, 'x': x, 'y': y, 'w': w, 'items': items}; d.update(kw); return d
def it(label, show, check=None, icon=None):
    d = {'label': label, 'showAt': show}
    if check is not None: d['checkAt'] = check
    if icon: d['icon'] = f'kaizen/{icon}.png'
    return d
def chips(items, x, y, direction='row', **kw):
    d = {'type': 'chips', 'x': x, 'y': y, 'direction': direction,
         'items': [{'label': l} if s is None else {'label': l, 'showAt': s} for l, s in items]}
    d.update(kw); return d
def BARS(bars, x=540, y=880, w=680, h=597, **kw):
    d = {'type': 'bars', 'x': x, 'y': y, 'w': w, 'h': h,
         'bars': [{'label': l, 'value': v, 'ratio': r, 'tone': t} for l, v, r, t in bars]}; d.update(kw); return d
CHECK = lambda x, y, size=120, at=1.5: {'type': 'check', 'x': x, 'y': y, 'size': size, 'at': at}
RING = lambda x, y, r=150, at=0.5: {'type': 'ring', 'x': x, 'y': y, 'r': r, 'at': at}
STAT = lambda t, x, y, size=None, at=0.6: dict({'type': 'stat', 'text': t, 'x': x, 'y': y, 'at': at}, **({'size': size} if size else {}))
L, R = 280, 800          # single character beside a prop
L2, R2 = 290, 800        # two characters facing each other

def scene(c, accent, bg, heading, sub=None, layers=(), **kw):
    d = {'c': c, 'kind': 'scene', 'accent': accent, 'bg': bg, 'heading': heading, 'layers': list(layers)}
    if sub: d['sub'] = sub
    d.update(kw); return d
def card(c, accent, eyebrow, heading, hero=None, note=None, layers=(), **kw):
    d = {'c': c, 'kind': 'card', 'accent': accent, 'eyebrow': eyebrow, 'heading': heading, 'layers': list(layers)}
    if hero: d['hero'] = f'kaizen/{hero}.png'
    if note: d['note'] = note
    d.update(kw); return d

KZ = 'kaizen/'
BREAK, STORE = 'workbench.jpg', 'cnc_line.jpg'
CNC, BENCH, TRAIN, OFFICE, MEET, QC, EXT = 'cnc_line.jpg', 'workbench.jpg', 'training_room.jpg', 'office.jpg', 'meeting_room.jpg', 'qc_room.jpg', 'exterior.jpg'

# Each shot: storyboard id, caption chunks (exact spoken wording, cut at phrase boundaries), beats.
SHOTS = [
 # ---------------- SCENE 01 : ทำ Kaizen เรื่องอะไรดี? ----------------
 ('1.1', ['เดือนนี้จะทำ Kaizen เรื่องอะไรดีนะ?'], []),  # spoken over the title (bubble)
 ('1.2', ['ต้องคิดสิ่งประดิษฐ์ใหม่ ๆ หรือเปล่า?'], [
   scene(0, 'lime', BREAK, ['ต้องเป็นเรื่องใหญ่?'], 'สิ่งประดิษฐ์ที่ซับซ้อน', [
     C('worker_think', L, enter='none'), P('invention', 770, 880, 420, at=0.4, glow=True, idle='float'),
     B('สิ่งประดิษฐ์ใหม่ ๆ?', 500, 'left', y=600, at=1.0)]),
 ]),
 ('1.3', ['เปลี่ยนสีป้ายสักเรื่องดีไหม\nจะได้ครบเป้า'], [
   scene(0, 'lime', BREAK, ['แค่ให้ครบเป้า?'], 'เปลี่ยนสีป้ายสักเรื่องดีไหม', [
     C('worker_surprised', L), P('oldsign', 770, 900, 400, at=0.4, rotate=-3),
     B('จะได้ครบเป้า', 500, 'left', y=600, at=1.4)]),
 ]),
 ('1.4', ['ลองมองหาปัญหาในงานของเราก่อนสิ'], [
   scene(0, 'lime', BREAK, ['มองหาปัญหาก่อน'], 'ในงานของเราเอง', [
     C('worker_think', L2, y=1110), C('lead_point', R2 - 40, y=1110, at=0.2, enter='walkInRight'),
     B('ลองมองหาปัญหาก่อนสิ', 660, 'right', y=600, tone='accent', at=0.9),
     CO('ทำเพื่อครบจำนวน', 'หรือเพื่อให้งานดีขึ้น?', at=2.2)]),
 ]),
 # ---------------- SCENE 02 : Kaizen เริ่มจากปัญหาจริง ----------------
 ('2.1', ['งานของเรามีอะไร\nที่ทำให้เสียเวลาบ้าง?'], [
   scene(0, 'process', CNC, ['อะไรทำให้เสียเวลา?'], 'เดินหยิบเครื่องมือหลายรอบ', [
     C('worker_walk', 330, enter='walkInLeft'), S(['เดินหยิบเครื่องมือ', 'วันละหลายรอบ'], 790, 900, rot=3, at=1.2)],
     transitionIn='wipe'),
 ]),
 ('2.2', ['การรอคอยทำให้งานไปต่อไม่ได้'], [
   scene(0, 'process', STORE, ['รอวัตถุดิบ'], 'งานไปต่อไม่ได้', [
     C('worker_think', L), P('material_cart', 780, 1000, 400, at=0.4),
     P('icon_hourglass', 900, 680, 130, at=1.2, idle='float')]),
 ]),
 ('2.3', ['งานเสียและงานแก้ไขซ้ำ\nเป็นโอกาสปรับปรุง'], [
   scene(0, 'process', QC, ['งานเสีย งานแก้ซ้ำ'], 'QC ตรวจพบชิ้นงานเสีย', [
     C('fa_inspect', R), P('ng_part', 300, 900, 320, at=0.5), RING(300, 900, 190, at=1.0)]),
 ]),
 ('2.4', ['Kaizen ไม่จำเป็นต้องใหญ่', 'แต่ต้องทำให้งานดีขึ้นจริง'], [
   card(0, 'process', 'SMART KAIZEN', ['ไม่ต้องใหญ่', 'แต่ดีขึ้นจริง'], 'icon_bulb', 'ปัญหาจริง = โอกาสปรับปรุง'),
 ]),
 # ---------------- SCENE 03 : Gemba ----------------
 ('3.1', ['Gemba คือการไปดูสถานที่ทำงานจริง'], [
   scene(0, 'process', CNC, ['Gemba'], 'ไปดูสถานที่ทำงานจริง', [
     C('lead_walk', 320, y=1110, enter='walkInLeft'), C('worker_walk', 720, y=1120, h=820, at=0.4, enter='walkInLeft'),
     chips([('เตรียมวัตถุดิบ', 1.0), ('ผลิต', 1.6), ('ตรวจสอบ', 2.2), ('ส่งต่อ', 2.8)], 540, 600)]),
 ]),
 ('3.2', ['ดูว่าขั้นตอนไหนติดขัด'], [
   scene(0, 'process', CNC, ['สังเกต'], 'ขั้นตอนไหนติดขัด?', [
     C('worker_notebook', L), RING(700, 760, 150, at=0.5),
     S(['ยืนสังเกต', 'จากจุดปลอดภัย'], 790, 1060, rot=3, at=1.0)]),
 ]),
 ('3.3', ['งานขั้นตอนไหน\nมีปัญหาบ่อยที่สุดครับ?'], [
   scene(0, 'process', CNC, ['สอบถาม'], 'ปัญหาไหนเกิดบ่อยที่สุด?', [
     C('worker_ask', L2, y=1110), C('lead_clipboard', R2, y=1110),
     B('ขั้นตอนไหน\nมีปัญหาบ่อยครับ?', 470, 'left', y=600, at=0.6)]),
 ]),
 ('3.4', ['เห็นอะไรให้จดไว้', 'อย่าเพิ่งรีบคิดวิธีแก้'], [
   scene(0, 'process', CNC, ['บันทึก'], 'จดไว้ก่อน อย่าเพิ่งรีบหาวิธีแก้', [
     C('worker_notebook', 220, h=820),
     CK('สิ่งที่พบ', [it('เดินหยิบบ่อย', 0.4), it('รอวัตถุดิบ', 0.9), it('งานเสียซ้ำ', 1.4)], x=700, y=900, w=600),
     CO('ไปดูจริง • สังเกต • สอบถาม • บันทึก', at='@1')]),
 ]),
 # ---------------- SCENE 04 : 9 คำถาม ----------------
 ('4.1', ['งานอะไรทำซ้ำ ใช้เวลานาน\nหรือต้องเดินบ่อย?'], [
   scene(0, 'process', CNC, ['งานไหนทำซ้ำ?'], '9 คำถามค้นหาปัญหา', [
     C('worker_think', 200, h=820),
     CK('9 คำถาม  1–3', [it('ทำซ้ำ?', 0.5), it('ใช้เวลานาน?', 1.5), it('เดินบ่อย?', 2.6, icon=None)])],
     transitionIn='wipe'),
 ]),
 ('4.2', ['งานอะไรต้องรอ ผิดพลาด\nหรือเกิดของเสีย?'], [
   scene(0, 'process', OFFICE, ['งานไหนต้องรอ?'], 'ผิดพลาด หรือเกิดของเสีย', [
     C('may_think', 200, h=820),
     CK('9 คำถาม  4–6', [it('ต้องรอ?', 0.5), it('ผิดพลาด?', 1.6), it('เกิดของเสีย?', 2.6)])]),
 ]),
 ('4.3', ['งานอะไรสิ้นเปลือง เหนื่อย เสี่ยง', 'หรือมีขั้นตอนมาก?'], [
   scene(0, 'process', BENCH, ['งานไหนสิ้นเปลือง?'], 'เหนื่อยหรือเสี่ยงไหม', [
     C('worker_bend', 230, y=1180, h=560),
     CK('9 คำถาม  7–9', [it('สิ้นเปลือง?', 0.5), it('เหนื่อย เสี่ยง?', 1.6), it('ขั้นตอนมาก?', 99)])]),
   scene(1, 'process', BENCH, ['ขั้นตอนมากไป?'], 'ลดขั้นตอนที่ไม่จำเป็น', [
     C('worker_bend', 230, y=1180, h=560, enter='none'),
     CK('9 คำถาม  7–9', [it('สิ้นเปลือง?', -5), it('เหนื่อย เสี่ยง?', -5), it('ขั้นตอนมาก?', 0.3)], enter='none')], transitionIn='cut'),
 ]),
 ('4.4', ['ทุกคำถาม\nคือจุดเริ่มต้นของการค้นหา Kaizen'], [
   card(0, 'process', '9 คำถามค้นหาปัญหา', ['ทุกคำถาม', 'คือจุดเริ่มต้น'], 'icon_question', 'ของการค้นหา Kaizen'),
 ]),
 # ---------------- SCENE 05 : DOWNTIME ----------------
]

# DOWNTIME: one short beat per waste, a letter strip on top, factory and office example below.
WASTES = [
 ('D', 'ของเสีย', 'Defects', ['ฝ่ายผลิต', 'ชิ้นงาน NG'], ['Office', 'กรอกข้อมูลผิด'], 'ng_part'),
 ('O', 'ผลิตเกิน', 'Overproduction', ['ฝ่ายผลิต', 'ผลิตเกินความต้องการ'], ['Office', 'รายงานไม่มีผู้ใช้'], 'papers'),
 ('W', 'รอคอย', 'Waiting', ['ฝ่ายผลิต', 'รอวัตถุดิบ'], ['Office', 'รออนุมัติ'], 'icon_hourglass'),
 ('N', 'ไม่ใช้ศักยภาพคน', 'Non-utilized Talent', ['ฝ่ายผลิต', 'ไม่รับฟังข้อเสนอ'], ['Office', 'ไม่ใช้ทักษะ'], 'icon_bulb'),
 ('T', 'ขนย้ายไม่จำเป็น', 'Transportation', ['ฝ่ายผลิต', 'ขนย้ายหลายรอบ'], ['Office', 'ส่งเอกสารหลายต่อ'], 'material_cart'),
 ('I', 'ของคงค้าง', 'Inventory', ['ฝ่ายผลิต', 'WIP ค้าง'], ['Office', 'เอกสารค้าง'], 'papers'),
 ('M', 'เคลื่อนไหวเกิน', 'Motion', ['ฝ่ายผลิต', 'เดินหยิบเครื่องมือ'], ['Office', 'ค้นหาแฟ้ม'], 'worker_bend'),
 ('E', 'ขั้นตอนเกินจำเป็น', 'Extra-processing', ['ฝ่ายผลิต', 'ตรวจซ้ำ'], ['Office', 'กรอกข้อมูลซ้ำ'], 'checksheet'),
]
def waste_pair(i, first=False):
    """Two wastes per spoken line: the left column pops with the line, the right one on its second phrase."""
    (l1, t1, e1, p1, o1, im1), (l2, t2, e2, p2, o2, im2) = WASTES[i], WASTES[i + 1]
    strip = chips([(w[0], -5 if j < i else (0.2 if j == i else ('@1' if j == i + 1 else None))) for j, w in enumerate(WASTES)],
                  540, 600, enter='none')
    def col(x, img, prod, off, at):
        w = round(min(250, 250 / ratio(f'kaizen/{img}.png')))  # fit a 250 x 250 box under the letter strip
        return [P(img, x, 800, w, at=at, idle='float' if img.startswith('icon') else 'none'),
                S(prod, x, 1010, rot=-3, at=at), S(off, x, 1165, rot=3, at=at)]
    lay = [strip] + col(275, im1, p1, o1, 0.3) + col(805, im2, p2, o2, '@1')
    kw = {'transitionIn': 'wipe'} if first else {}
    return card(0, 'process', 'DOWNTIME – 8 WASTES', [f'{l1} · {t1}', f'{l2} · {t2}'], layers=lay, **kw)

SHOTS += [
 ('5.1', ['ของเสีย', 'และการผลิตเกินความต้องการ'], [waste_pair(0)]),
 ('5.2', ['การรอคอย', 'และการไม่ใช้ศักยภาพของคน'], [waste_pair(2)]),
 ('5.3', ['การขนย้ายไม่จำเป็น', 'และของคงค้างเกินไป'], [waste_pair(4)]),
 ('5.4', ['การเคลื่อนไหว', 'และขั้นตอนเกินความจำเป็น'], [waste_pair(6)]),
 # ---------------- SCENE 06 : ค้นหา Kaizen ฝ่ายผลิต ----------------
 ('6.1', ['งานเสียเกิดซ้ำ\nเราน่าจะหาสาเหตุได้'], [
   scene(0, 'process', QC, ['NG เกิดซ้ำ'], 'หัวข้อ: ลดอัตราของเสีย', [
     C('worker_notebook', L2, y=1110), C('fa_explain', R2, y=1110),
     B('งานเสียเกิดซ้ำ\nน่าจะหาสาเหตุได้', 640, 'right', y=600, tone='accent', at=0.5)]),
 ]),
 ('6.2', ['ทำไมเปลี่ยนรุ่นผลิต\nถึงใช้เวลานานจัง?'], [
   scene(0, 'process', CNC, ['เปลี่ยนรุ่นนาน'], 'หัวข้อ: ลดเวลา Set-up', [
     C('worker_ask', L), P('icon_hourglass', 780, 900, 220, at=0.8, idle='float'),
     B('ทำไมเปลี่ยนรุ่นนานจัง?', 560, 'left', y=600, at=0.4)]),
 ]),
 ('6.3', ['ลองวัดระยะทางเดิน\nและเวลาที่ต้องรอดูสิ'], [
   scene(0, 'process', STORE, ['เดินและรอ'], 'หัวข้อ: ลดระยะทางและเวลารอ', [
     C('worker_notebook', L2, y=1110), C('lead_explain', R2, y=1110),
     B('ลองวัดระยะทาง\nและเวลารอดูสิ', 660, 'right', y=600, tone='accent', at=0.5)]),
 ]),
 ('6.4', ['เปลี่ยนปัญหาที่พบ\nให้เป็นหัวข้อที่ต้องการปรับปรุง'], [
   scene(0, 'process', MEET, ['ปัญหา → หัวข้อ'], 'เปลี่ยนสิ่งที่พบให้วัดผลได้', [
     C('worker_idea', 200, h=820),
     CK('หัวข้อ KAIZEN', [it('ลด NG', 0.3, 1.0), it('ลดเวลา Set-up', 0.9, 1.6), it('ลดการเดินและรอ', 1.5, 2.2), it('ลด Rework', 2.1, 2.8)], x=680, y=900, w=640)]),
 ]),
 # ---------------- SCENE 07 : ต้นทุน พลังงาน ความปลอดภัย ----------------
 ('7.1', ['วัสดุที่ใช้มากเกินไป', 'เป็นต้นทุนที่สูญเสีย'], [
   scene(0, 'energy', BENCH, ['วัสดุสิ้นเปลือง'], 'ใช้เกินจำเป็น = ต้นทุนสูญเสีย', [
     C('worker_think', L), P('consumables', 770, 940, 380, at=0.4), RING(770, 900, 210, at=1.2)], transitionIn='wipe'),
 ]),
 ('7.2', ['ลมรั่ว', 'คือพลังงานที่สูญเสียโดยไม่ได้สร้างงาน'], [
   scene(0, 'energy', BENCH, ['ลมรั่ว'], 'พลังงานที่สูญเสียไปเปล่า ๆ', [
     C('worker_notebook', L), P('air_leak', 770, 860, 420, at=0.3),
     CO('พบแล้ว แจ้ง Maintenance', 'ไม่แก้ไขอุปกรณ์เอง หากไม่ได้รับอนุญาต', at=1.5)]),
 ]),
 ('7.3', ['อุปกรณ์ที่ไม่จำเป็นต้องเปิด', 'ควรทบทวนวิธีควบคุม'], [
   scene(0, 'energy', BREAK, ['เปิดทิ้งไว้'], 'ควรทบทวนวิธีควบคุม', [
     P('fan', 760, 920, 360, at=0.2, idle='sway'), RING(760, 820, 200, at=0.6),
     C('lead_explain', 300, at='@1', enter='walkInLeft')]),
 ]),
 ('7.4', ['งานที่ทำให้เหนื่อยหรือเสี่ยง', 'ก็ควรปรับปรุง'], [
   scene(0, 'energy', BENCH, ['งานเหนื่อย งานเสี่ยง'], 'ก้มและเอื้อมหยิบบ่อย', [
     C('worker_bend', 330, y=1170, h=600), C('lead_explain', 840, h=820, at=0.6),
     CO('ลดต้นทุน • ลดพลังงาน • ลดความเสี่ยง', at=2.0)]),
 ]),
 # ---------------- SCENE 08 : Office ----------------
 ('8.1', ['ต้องรวบรวมข้อมูลจากหลายที่ทุกวัน'], [
   scene(0, 'upskill', OFFICE, ['Office ก็ทำได้'], 'งานวางแผนผลิตของเมย์', [
     C('may_laptop', L), P('monitor', 790, 900, 380, at=0.4),
     B('ต้องรวบรวมข้อมูล\nจากหลายที่ทุกวัน', 560, 'left', y=600, at=1.0)], transitionIn='wipe'),
 ]),
 ('8.2', ['ข้อมูลไม่พร้อม', 'ทำให้ต้องรอและติดตามซ้ำ'], [
   scene(0, 'upskill', OFFICE, ['รอข้อมูล'], 'โทรตามข้อมูลจากหลายหน่วยงาน', [
     C('may_phone', L),
     chips([('Stock', 0.5), ('WIP', 1.0), ('สถานะเครื่องจักร', 1.5)], 770, 900, 'column')]),
 ]),
 ('8.3', ['แผนเสร็จแล้ว แต่ต้องกลับมาแก้อีก'], [
   scene(0, 'upskill', OFFICE, ['แก้แผนซ้ำ'], 'ข้อมูลไม่ตรงกัน', [
     C('may_frustrated', L), P('papers', 780, 960, 380, at=0.4, rotate=-4),
     B('ต้องกลับมาแก้อีก', 540, 'left', y=600, at=1.0)]),
 ]),
 ('8.4', ['ลองหาว่าขั้นตอนไหนทำให้เสียเวลาสิ'], [
   scene(0, 'upskill', OFFICE, ['ขั้นตอนไหนเสียเวลา?'], 'เขียนขั้นตอน จดเวลาที่เสียไป', [
     C('may_think', L2, y=1110), C('lead_explain', R2, y=1110),
     B('ขั้นตอนไหน\nทำให้เสียเวลา?', 660, 'right', y=600, tone='accent', at=0.4),
     CO('ลดเวลารอ • ลดงานซ้ำ • ลดการแก้แผน', at=2.0)]),
 ]),
 # ---------------- SCENE 09 : Impact ----------------
 ('9.1', ['แม้เป็นเรื่องเล็ก', 'ก็สร้างผลกระทบได้หากแก้ปัญหาจริง'], [
   card(0, 'lime', 'IMPACT', ['เรื่องเล็ก', 'ก็สร้างผลกระทบได้'], layers=[
     S(['ผลกระทบต่ำ', 'เปลี่ยนสีป้าย'], 290, 760, rot=-4, at=0.4), S(['ผลกระทบสูง', 'จัดเก็บลดเวลาค้นหา'], 790, 760, rot=3, at=1.2),
     P('oldsign', 290, 1080, 300, at=0.6), CHECK(790, 1060, 150, at=2.0)], transitionIn='wipe'),
 ]),
 ('9.2', ['เลือกวิธีแก้ที่ตรงสาเหตุ\nและสร้างผลกระทบ'], [
   card(0, 'lime', 'IMPACT', ['เลือกวิธีแก้', 'ที่ตรงสาเหตุ'], layers=[
     S(['ไม่แก้สาเหตุ', 'ซื้ออุปกรณ์ใหม่'], 290, 760, rot=-4, at=0.3), S(['ตรงสาเหตุ', 'ควบคุม Tool Life'], 790, 760, rot=3, at=1.0),
     P('ng_part', 290, 1070, 240, at=0.5), P('counter', 790, 1080, 260, at=1.4)], transitionIn='cut'),
 ]),
 ('9.3', ['พิจารณาประโยชน์ทั้งกระบวนการ', 'ไม่ใช่เฉพาะงานเรา'], [
   scene(0, 'lime', MEET, ['มองทั้งกระบวนการ'], 'ไม่ใช่เฉพาะงานของเรา', [
     C('may_explain', L2, y=1110), C('lead_explain', R2, y=1110),
     B('ลดงานซ้ำ\nทั้งกระบวนการ', 440, 'left', y=600, tone='accent', at=0.6),
     S(['ไม่โยนภาระ', 'ไม่เพิ่มเอกสาร'], 820, 600, rot=3, at=1.6)]),
 ]),
 ('9.4', ['เลือกโจทย์ที่สร้างผลกระทบสูง\nและวัดผลได้'], [
   card(0, 'lime', 'IMPACT', ['เลือกโจทย์ที่ใช่', 'วัดผลได้'], note='มี Data ยืนยันผล', layers=[
     BARS([('ไม่แก้ปัญหา', 'ต่ำ', 0.25, 'warm'), ('แก้ตรงปัญหา', 'สูง', 1.0, 'accent')], at=0.3)]),
 ]),
 # ---------------- SCENE 10 : เลือกหัวข้อ ----------------
 ('10.1', ['เป็นปัญหาจริงหรือไม่', 'เกิดบ่อยหรือไม่ หรือกระทบมากแค่ไหน?'], [
   scene(0, 'lime', MEET, ['5 คำถามก่อนเลือก'], 'ปัญหาจริงไหม เกิดบ่อยไหม', [
     C('worker_think', 200, h=820),
     CK('5 คำถาม', [it('เป็นปัญหาจริง?', 0.5), it('เกิดบ่อยไหม?', 2.0), it('กระทบมากแค่ไหน?', 2.8)])]),
 ]),
 ('10.2', ['แก้แล้วได้อะไร วัดผลได้ไหม\nและปลอดภัยหรือไม่?'], [
   scene(0, 'lime', MEET, ['ได้อะไร วัดได้ไหม?'], 'และปลอดภัยหรือไม่', [
     C('may_think', 200, h=820),
     CK('5 คำถาม', [it('ได้ประโยชน์อะไร?', 0.4), it('วัดผลได้ไหม?', 1.4), it('ปลอดภัยไหม?', 2.4)])]),
 ]),
 ('10.3', ['เลือกเรื่องประโยชน์สูงและทำได้ก่อน'], [
   scene(0, 'lime', MEET, ['ประโยชน์สูง ทำได้'], 'Impact & Effort Matrix', [
     P('board', 540, 790, 560, at=0.2), C('worker_point', 210, y=1180, h=720, at=0.5),
     C('fa_explain', 880, y=1180, h=720, at=0.8),
     CO('นนท์: ลดของเสีย CNC', 'เมย์: ลดเวลาวางแผนและการแก้แผนซ้ำ', at=1.6)]),
 ]),
 ('10.4', ['ปัญหาความปลอดภัยหรือคุณภาพรุนแรง', 'ต้องรีบจัดการทันที'], [
   scene(0, 'lime', CNC, ['ปลอดภัย คุณภาพ'], 'ปัญหารุนแรง ห้ามรอ', [C('lead_stop', R), P('icon_shield', 300, 900, 300, at=0.5, glow=True)]),
   card(1, 'lime', 'SAFETY & QUALITY', ['ปัญหารุนแรง', 'จัดการทันที'], 'icon_shield', 'ไม่ต้องรอเป็นหัวข้อ Kaizen'),
 ]),
 # ---------------- SCENE 11 : กำหนดปัญหาและเก็บข้อมูล ----------------
 ('11.1', ['ระบุให้ได้ว่าเกิดอะไร ที่ไหน\nและเท่าไร'], [
   scene(0, 'process', BENCH, ['ระบุปัญหาให้ชัด'], 'เกิดอะไร ที่ไหน และเท่าไร', [
     C('worker_holdpart', L), B('งานเสียเยอะ...', 480, 'left', y=600, at=0.5),
     S(['ชัดเจนกว่า', 'ขนาดเกิน Spec 5%'], 780, 880, rot=3, at=1.5), CHECK(900, 1060, 120, at=2.4)],
     transitionIn='wipe'),
 ]),
 ('11.2', ['กำหนดตัวชี้วัดให้ตรงกับปัญหา'], [
   scene(0, 'process', QC, ['กำหนด KPI'], 'ให้ตรงกับปัญหา', [
     C('fa_tablet', R), chips([('NG', 0.4), ('เวลา', 0.9), ('ระยะทาง', 1.4), ('พลังงาน', 1.9)], 300, 900, 'column')]),
 ]),
 ('11.3', ['เก็บข้อมูลก่อนปรับปรุง\nอย่างน้อย 2 สัปดาห์'], [
   scene(0, 'process', QC, ['เก็บข้อมูล 2 สัปดาห์'], 'ตามวันและกะทำงานจริง', [
     C('worker_notebook', L), P('calendar', 780, 880, 400, at=0.4), CHECK(900, 1080, 110, at=2.0)]),
 ]),
 ('11.4', ['หรือใช้รอบงานที่เป็นตัวแทนของปัญหา'], [
   card(0, 'process', 'BEFORE DATA', ['ข้อมูลก่อน', 'ปรับปรุง'], note='Baseline NG 5% (ข้อมูลสมมติ)', layers=[
     BARS([('สัปดาห์ 1', '5%', 1.0, 'warm'), ('สัปดาห์ 2', '5%', 1.0, 'warm')], at=0.3)]),
 ]),
 # ---------------- SCENE 12 : 5 Why ----------------
 ('12.1', ['ก่อนแก้ไข', 'เราต้องรู้ก่อนว่าปัญหาเกิดจากอะไร'], [
   scene(0, 'process', QC, ['รู้สาเหตุก่อนแก้'], 'ชิ้นงานขนาดเกิน Spec', [
     C('worker_holdpart', L2, y=1110), C('fa_inspect', R2, y=1110),
     B('เปลี่ยน Tool เลยไหม?', 450, 'left', y=600, at=0.4, until=2.1), B('รู้สาเหตุก่อนนะ', 700, 'right', y=600, tone='accent', at=2.2)]),
 ]),
 ('12.2', ['ถามว่าทำไมต่อเนื่อง', 'จนเข้าถึงรากของปัญหา'], [
   card(0, 'process', '5 WHY', ['ถามทำไม', 'จนถึงรากปัญหา'], layers=[
     chips([('ขนาดเกิน Spec', 0.2), ('Tool สึก', 0.8), ('เปลี่ยนไม่ทัน', 1.4), ('ไม่ทราบจำนวนสะสม', 2.0),
            ('ไม่มีวิธีติดตาม', 2.6), ('ขาดมาตรฐาน Tool Life', 3.4)], 540, 900, 'column')]),
 ]),
 ('12.3', ['ใช้ข้อมูลตรวจสอบ\nและยืนยันสาเหตุที่แท้จริง'], [
   scene(0, 'process', QC, ['ยืนยันด้วยข้อมูล'], 'ตรวจประวัติ Tool Life', [
     C('fa_tablet', R), P('endmill', 300, 880, 340, at=0.4), RING(300, 880, 180, at=1.2)]),
 ]),
 ('12.4', ['แก้ไขให้ตรงสาเหตุ', 'เพื่อป้องกันปัญหาเกิดซ้ำ'], [
   card(0, 'process', 'ROOT CAUSE', ['แก้ตรงสาเหตุ', 'ป้องกันเกิดซ้ำ'], 'icon_target', 'ควบคุม Tool Life → มาตรฐาน'),
 ]),
 # ---------------- SCENE 13 : เป้าหมายและทดลอง ----------------
 ('13.1', ['ตั้งเป้าหมายให้ชัด\nว่าต้องการลดอะไรและเท่าไร'], [
   card(0, 'process', 'TARGET', ['ตั้งเป้าหมาย', 'NG ไม่เกิน 2%'], note='ตัวอย่างสมมติ', layers=[
     BARS([('ปัจจุบัน', '5%', 1.0, 'warm'), ('เป้าหมาย', '≤ 2%', 0.4, 'accent')], at=0.3)]),
 ]),
 ('13.2', ['เลือกวิธีแก้ที่ตรงกับสาเหตุ'], [
   scene(0, 'process', MEET, ['เลือกวิธีแก้'], 'ให้ตรงกับสาเหตุ', [
     C('worker_present', L2, y=1110), C('fa_explain', R2, y=1110),
     B('ติดตามจำนวนชิ้นสะสม', 520, 'left', y=600, at=0.5)]),
 ]),
 ('13.3', ['ประเมินความเสี่ยง\nและขออนุมัติก่อนทดลอง'], [
   scene(0, 'process', MEET, ['ขออนุมัติก่อน'], 'ประเมินคุณภาพและความปลอดภัย', [
     C('worker_present', L2, y=1110), C('lead_clipboard', R2, y=1110), CHECK(800, 620, 130, at=2.4)]),
 ]),
 ('13.4', ['ทดลองในขอบเขตที่ควบคุมได้', 'พร้อมบันทึกผล'], [
   scene(0, 'process', CNC, ['ทดลองแบบควบคุม'], 'พร้อมบันทึกผล', [
     C('worker_notebook', L), P('counter', 780, 900, 320, at=0.4, glow=True),
     CO('Target & Approved Trial', 'ทดลองเมื่อได้รับอนุมัติเท่านั้น', at=1.6)]),
 ]),
 # ---------------- SCENE 14 : CNC case ----------------
 ('14.1', ['ตัวอย่างสมมติ', 'ก่อนปรับปรุงมีงานเสีย 5%'], [
   scene(0, 'process', QC, ['กรณีศึกษา CNC'], 'ลดของเสีย (ข้อมูลสมมติ)', [
     P('ng_part', 270, 900, 300, at=0.3), STAT('5%', 790, 860, at=1.2), S(['ก่อนปรับปรุง', 'NG 500 / 10,000'], 780, 1130, rot=3, at=1.6)],
     transitionIn='wipe'),
 ]),
 ('14.2', ['แก้ที่สาเหตุ\nโดยมาตรฐานควบคุมอายุ Tool'], [
   scene(0, 'process', CNC, ['ควบคุมอายุ Tool'], 'ติดตามจำนวนชิ้นสะสม', [
     C('worker_point', 260), P('counter', 800, 880, 340, at=0.4, glow=True)]),
 ]),
 ('14.3', ['เก็บข้อมูลภายใต้เงื่อนไข\nที่เทียบเคียงกัน'], [
   scene(0, 'process', QC, ['เก็บผลอีก 2 สัปดาห์'], 'เงื่อนไขเทียบเคียงกัน', [
     C('worker_notebook', L2, y=1110), C('fa_tablet', R2, y=1110)]),
 ]),
 ('14.4', ['งานเสียเหลือ 1.5%', 'ลดลง 70%'], [
   card(0, 'process', 'CNC KAIZEN', ['NG ลดลง', '70%'], note='5% → 1.5% (ข้อมูลสมมติ)', layers=[
     BARS([('ก่อน', '5%', 1.0, 'warm'), ('หลัง', '1.5%', 0.3, 'accent')], at=0.3)]),
 ]),
 # ---------------- SCENE 15 : Office case ----------------
 ('15.1', ['ตัวอย่างสมมติ', 'วางแผนและแก้แผนวันละ 3 ชั่วโมง'], [
   scene(0, 'upskill', OFFICE, ['กรณีศึกษา Office'], 'เวลาวางแผนผลิต (ข้อมูลสมมติ)', [
     C('may_phone', L), P('calendar', 790, 820, 330, at=0.3), STAT('180 นาที', 790, 1080, size=110, at=1.4)],
     transitionIn='wipe'),
 ]),
 ('15.2', ['ข้อมูลไม่เป็นปัจจุบัน', 'ทำให้แก้แผนซ้ำ'], [
   scene(0, 'upskill', OFFICE, ['หาสาเหตุ'], 'จากบันทึกการแก้แผน', [
     C('may_think', 230),
     chips([('ข้อมูลไม่เป็นปัจจุบัน', 0.3), ('ไม่มีรอบอัปเดตชัดเจน', 1.0), ('แก้แผนซ้ำ', 2.2)], 720, 900, 'column')]),
 ]),
 ('15.3', ['ข้อมูลกลาง ผู้รับผิดชอบ\nและเวลาอัปเดต'], [
   scene(0, 'upskill', OFFICE, ['ทดลองข้อมูลกลาง'], 'หลังได้รับอนุมัติ', [
     C('may_happy', 200, h=820),
     CK('ข้อมูลกลาง', [it('รวม Stock และ WIP', 0.3, 1.0), it('ผู้รับผิดชอบ', 0.9, 1.8), it('รอบเวลาอัปเดต', 1.5, 2.6)])]),
 ]),
 ('15.4', ['เหลือหนึ่งชั่วโมงต่อวัน', 'และแก้แผนซ้ำน้อยลง'], [
   card(0, 'upskill', 'OFFICE KAIZEN', ['เวลาวางแผน', 'ลดลง 66.7%'], note='แก้แผนซ้ำ 6 → 2 ครั้ง/สัปดาห์', layers=[
     BARS([('ก่อน', '180 นาที', 1.0, 'warm'), ('หลัง', '60 นาที', 0.333, 'accent')], at=0.3)]),
 ]),
 # ---------------- SCENE 16 : มาตรฐาน ติดตาม ขยายผล ----------------
 ('16.1', ['ตรวจสอบว่าดีขึ้นจริง\nและไม่สร้างปัญหาใหม่'], [
   scene(0, 'energy', MEET, ['ดีขึ้นจริงไหม?'], 'และไม่สร้างปัญหาใหม่', [
     C('worker_present', L2, y=1110), C('fa_happy', R2, y=1110), CHECK(540, 640, 120, at=2.2)],
     transitionIn='wipe'),
 ]),
 ('16.2', ['เมื่อได้วิธีที่ดีขึ้น', 'ให้จัดทำเป็นมาตรฐาน'], [
   scene(0, 'energy', TRAIN, ['สร้างมาตรฐาน'], 'ปรับปรุง WI ให้เป็นวิธีใหม่', [
     C('worker_point', 250), P('wi_book', 800, 900, 300, at=0.4, glow=True), CHECK(920, 1080, 110, at=2.2)]),
 ]),
 ('16.3', ['สอนงานให้ทุกคนเข้าใจ', 'และติดตามผลต่อเนื่อง'], [
   scene(0, 'energy', TRAIN, ['สอนงาน ติดตามผล'], 'ติดตาม KPI ต่อเนื่อง', [
     C('worker_notebook', L2, y=1110), C('lead_explain', R2, y=1110),
     B('ทำแบบนี้ทุกกะนะ', 660, 'right', y=600, tone='accent', at=0.6)]),
 ]),
 ('16.4', ['นำความสำเร็จ\nไปประยุกต์ใช้กับหน่วยงานอื่น'], [
   card(0, 'energy', 'SMART KAIZEN', ['ขยายผล', 'สู่หน่วยงานอื่น'], 'icon_network', 'วัดผล • มาตรฐาน • ติดตาม • ขยายผล'),
 ]),
 # ---------------- SCENE 17 : ทุกคนปรับปรุงได้ ทุกวัน ----------------
 ('17.1', ['Kaizen ที่ดี', 'ไม่ได้เริ่มจากการคิดว่าจะทำอะไร'], [
   scene(0, 'lime', CNC, ['Kaizen ที่ดี'], 'ไม่ได้เริ่มจากการคิดว่าจะทำอะไร', [
     C('worker_walk', 420, enter='walkInLeft')], transitionIn='wipe'),
 ]),
 ('17.2', ['แต่เริ่มจากการมองเห็นว่า', 'งานของเรามีอะไรที่ควรทำให้ดีขึ้น'], [
   scene(0, 'lime', OFFICE, ['เริ่มจากมองเห็น'], 'งานของเราควรดีขึ้นตรงไหน', [
     C('may_think', L2, y=1110), C('lead_proud', R2, y=1110, at='@1')]),
 ]),
 ('17.3', ['มองเห็นปัญหา เก็บข้อมูล วิเคราะห์\nปรับปรุง และวัดผล'], [
   card(0, 'lime', 'SMART KAIZEN', ['5 ขั้นตอน', 'Kaizen'], note='ทุกคนทำได้ ทุกวัน', layers=[
     {'type': 'steps', 'x': 540, 'y': 820, 'w': 708, 'h': 520, 'count': 5, 'at': 0.3},
     chips([('มองเห็น', 0.3), ('เก็บข้อมูล', 0.9), ('วิเคราะห์', 1.6), ('ปรับปรุง', 2.4), ('วัดผล', 3.0)], 540, 1150)],
     progressAccent='process'),
 ]),
 ('17.4', ['APAT SMART KAIZEN', 'ทุกคนปรับปรุงได้ ทุกวัน'], [
   {'c': 0, 'kind': 'outro', 'accent': 'lime', 'bg': EXT, 'heading': ['APAT', 'SMART KAIZEN'], 'sub': 'ทุกคนปรับปรุงได้ ทุกวัน', 'layers': [
     {'type': 'img', 'src': 'kaizen/may_happy.png', 'x': 120, 'y': 1200, 'w': 0, 'enter': 'fade', 'idle': 'bob', '_h': 520},
     {'type': 'img', 'src': 'kaizen/worker_thumbs.png', 'x': 310, 'y': 1200, 'w': 0, 'enter': 'fade', 'idle': 'bob', '_h': 530},
     {'type': 'img', 'src': 'kaizen/lead_thumbs.png', 'x': 770, 'y': 1195, 'w': 0, 'enter': 'fade', 'idle': 'bob', '_h': 545},
     {'type': 'img', 'src': 'kaizen/fa_happy.png', 'x': 960, 'y': 1200, 'w': 0, 'enter': 'fade', 'idle': 'bob', '_h': 530}]},
 ]),
]

TITLE = {'kind': 'title', 'accent': 'lime', 'bg': EXT, 'bgMotion': 'zoomIn', 'heading': ['SMART', 'KAIZEN'],
         'sub': 'การทำ Kaizen ที่มีประสิทธิภาพ',
         'chapters': [{'label': 'ค้นหาปัญหา', 'accent': 'process'}, {'label': 'เลือกหัวข้อ', 'accent': 'lime'}, {'label': 'ปรับปรุงและวัดผล', 'accent': 'energy'}],
         'layers': [{'type': 'img', 'src': 'kaizen/worker_walk.png', 'x': 300, 'y': 1200, 'w': 0, '_h': 560, 'at': 0.1, 'enter': 'walkInLeft'},
                    {'type': 'img', 'src': 'kaizen/lead_walk.png', 'x': 760, 'y': 1210, 'w': 0, '_h': 580, 'at': 1.6, 'enter': 'walkInLeft'},
                    {'type': 'bubble', 'text': 'เดือนนี้จะทำ Kaizen\nเรื่องอะไรดีนะ?', 'x': 470, 'y': 860, 'tail': 'left', 'tone': 'light', 'at': 0.5}]}
