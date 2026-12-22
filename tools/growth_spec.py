"""Build video/src/specs/growth.json from the growth transcript and the beat plan below.
Times come from inputs/audio/growth.json: each caption names a snippet of the Whisper text and starts on its first character.
usage: .venv/bin/python tools/growth_spec.py"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'video/public/assets'
segs = json.load(open(ROOT / 'inputs/audio/growth.json'))

# Character stream of the transcript with a start time per character (spaces dropped).
chars, times = [], []
for s in segs:
    for w in s['words']:
        txt = w['w'].replace(' ', '')
        for k, ch in enumerate(txt):
            chars.append(ch)
            times.append(w['s'] if k == 0 else w['s'] + (w['e'] - w['s']) * k / len(txt))
stream = ''.join(chars)
_cursor = [0]


def T(snippet):
    """Start time of the next occurrence of snippet after the previous lookup."""
    key = snippet.replace(' ', '')
    i = stream.find(key, _cursor[0])
    if i < 0:
        raise SystemExit(f'snippet not found after cursor: {snippet}')
    _cursor[0] = i + len(key)
    return round(times[i], 2)


# Captions in narration order: (whisper snippet or absolute time, caption text as spoken, spelled correctly).
# 168.7-177.2 is missing from the Whisper file; its times come from a re-transcription of that clip (see report).
CAP = [
    ('ในแต่ละวัน', 'ในแต่ละวัน พวกเราทุกคน'),
    ('แต่มีหน้าที่', 'ต่างมีหน้าที่และความรับผิดชอบ\nที่แตกต่างกัน'),
    ('ไม่ว่าจะทำงาน', 'ไม่ว่าจะทำงานในไลน์การผลิต'),
    ('หรือทำงานในออฟฟิศ', 'หรือทำงานใน Office'),
    ('แต่สิ่งนึง', 'แต่สิ่งหนึ่งที่พวกเราทุกคน\nสามารถทำได้เหมือนกัน'),
    ('ก็คือการพัฒนางาน', 'ก็คือการพัฒนางานที่เราทำอยู่'),
    ('และพัฒนาตัวเอง', 'และพัฒนาตัวเองให้เก่งขึ้นกว่าเดิม'),
    ('สำหรับน้อง', 'สำหรับน้อง ๆ ระดับ L3 ถึง L5'),
    ('พวกเรามีบทบาท', 'พวกเรามีบทบาทสำคัญ\nในการพัฒนางานและพัฒนาตนเอง'),
    ('ผ่านภารกิจ', 'ผ่านภารกิจทั้งหมดสี่เรื่อง'),
    ('ประกอบด้วย', 'ประกอบด้วย Kaizen สองเรื่อง'),
    ('เพื่อให้งานของเรา', 'เพื่อให้งานของเราดีขึ้น'),
    ('และUpskill', 'และ Upskill อีกสองเรื่อง'),
    ('เพื่อเพิ่มความสามารถ', 'เพื่อเพิ่มความสามารถ\nให้กับตัวเราเอง'),
    ('มาเริ่มกันที่', 'มาเริ่มกันที่ Kaizen เรื่องแรก'),
    ('การลดความสูญเปล่า', 'การลดความสูญเปล่า\nของพลังงานและทรัพยากร'),
    ('ลองสังเกตไฟ', 'ลองสังเกตไฟ พัดลม น้ำ'),
    ('และลมอัด', 'และลมอัดที่สูญเปล่า'),
    ('ปิดน้ำ', 'ปิดน้ำ ปิดไฟ ปิดพัดลม\nเมื่อไม่ใช้งาน'),
    ('สำหรับเครื่องจักร', 'สำหรับเครื่องจักร ให้สังเกตป้าย'),
    ('ว่าเครื่องไหน', 'ว่าเครื่องไหน\nเปิด–ปิดได้ตามมาตรฐาน'),
    ('และเครื่องไหน', 'และเครื่องไหน\nเปิด–ปิดแล้วเกิดปัญหา'),
    ('หากพบปัญหา', 'หากพบปัญหา ให้บันทึกข้อมูล'),
    ('และปรึกษา', 'และปรึกษาพี่เลี้ยงหรือซ่อมบำรุง'),
    ('ไม่ทดลอง', 'ไม่ทดลองปิดเองโดยพลการ'),
    ('แล้วร่วมกัน', 'แล้วร่วมกันหาวิธีลดความสูญเปล่า'),
    ('และป้องกัน', 'และป้องกันปัญหาเกิดซ้ำ\nอย่างปลอดภัย'),
    ('สำหรับKaizen', 'สำหรับ Kaizen เรื่องที่สอง'),
    ('คือการปรับปรุง', 'คือการปรับปรุงกระบวนการทำงาน\nของตัวเราเอง'),
    ('น้องๆฝ่ายผลิต', 'น้อง ๆ ฝ่ายผลิต\nอาจเลือกเรื่องลดงานเสีย'),
    ('ลดเวลาSetup', 'ลดเวลา Set-up'),
    ('ลดเวลาBreakdown', 'ลดเวลา Breakdown\nเครื่องจักรหยุดเสีย'),
    ('เครื่องจักรหยุดเสีย', None),
    ('ลดการเดือน', 'ลดการเดินหยิบเครื่องมือ'),
    ('หรือลดเวลารอคอย', 'หรือลดเวลารอคอย'),
    ('ส่วนงานออฟฟิศ', 'ส่วนงาน Office อาจจะเป็น\nการลดการกรอกข้อมูลซ้ำ'),
    ('ลดเวลาทำรายงาน', 'ลดเวลาทำรายงาน'),
    ('หรือการลดเวลาวางแผน', 'หรือการลดเวลาวางแผนผลิต\nและแก้แผนซ้ำ'),
    ('ให้เลือกปัญหาจริง', 'ให้เลือกปัญหาจริง'),
    ('มีข้อมูลสนับสนุน', 'มีข้อมูลสนับสนุน'),
    ('แก้ไขตรงสาเหตุ', 'แก้ไขตรงสาเหตุ'),
    ('และทำให้งาน', 'และทำให้งานของเราดีขึ้น\nอย่างวัดผลได้'),
    ('นอกจากการทำ', 'นอกจากการทำ Kaizen แล้ว'),
    ('น้องๆยังมี', 'น้อง ๆ ยังมีอีกหนึ่งบทบาทสำคัญ'),
    ('คือการพัฒนาทักษะ', 'คือการพัฒนาทักษะของตัวเอง'),
    ('อัพสกิลเรื่องแรก', 'Upskill เรื่องแรก'),
    ('คือการเรียนรู้และนำ', 'คือการเรียนรู้และนำ AI มาประยุกต์ใช้\nกับงานที่เรารับผิดชอบ'),
    ('ฝ่ายผลิตอาจใช้', 'ฝ่ายผลิตอาจใช้ AI\nช่วยวิเคราะห์ข้อมูลของเสีย'),
    ('คิดแนวทาง', 'คิดแนวทาง Kaizen\nหรือจัดทำ Checklist'),
    ('ส่วนออฟฟิศ', 'ส่วน Office อาจใช้ช่วยสรุปรายงาน'),
    ('วิเคราะห์ข้อมูลแนะนำ', 'วิเคราะห์ข้อมูล แนะนำสูตร Excel'),
    ('หรือจัดทำเอกสาร', 'หรือจัดทำเอกสาร'),
    ('ไม่ใช่เพียง', 'ไม่ใช่เพียงรู้จัก AI'),
    ('แต่ต้องนำมาใช้', 'แต่ต้องนำมาใช้กับงานจริง'),
    ('ตรวจสอบความถูกต้อง', 'ตรวจสอบความถูกต้อง'),
    ('และรักษาข้อมูล', 'และรักษาข้อมูลของบริษัทด้วย'),
    ('สำหรับอัพสกิล', 'สำหรับ Upskill เรื่องที่สอง'),
    ('น้องๆสามารถเลือก', 'น้อง ๆ สามารถเลือกพัฒนาทักษะอื่น ๆ'),
    ('ที่เกี่ยวข้อง', 'ที่เกี่ยวข้องกับงานของตัวเองได้'),
    ('อย่างน้อง', 'อย่างน้องฝ่ายผลิต\nอาจเป็นการอ่าน Drawing'),
    ('การใช้เครื่องมือวัด', 'การใช้เครื่องมือวัด'),
    ('การตรวจสอบคุณภาพ', 'การตรวจสอบคุณภาพ'),
    ('หรือการSetup', 'หรือการ Set-up เครื่องจักร'),
    ('ส่วนน้องออฟฟิศ', 'ส่วนน้อง Office\nอาจเลือกเรียนรู้ Excel'),
    ('การใช้ระบบ', 'การใช้ระบบ ERP'),
    ('การวิเคราะห์ข้อมูล', 'การวิเคราะห์ข้อมูล\nหรือทักษะการทำงานอื่น ๆ'),
    ('หรือทักษะการทำงาน', None),
    ('ที่จะช่วยให้', 'ที่จะช่วยให้เราทำงานได้ดีขึ้น'),
    ('การพัฒนาทักษะของน้อง', 'การพัฒนาทักษะของน้อง ๆ'),
    ('สามารถทำได้2', 'สามารถทำได้สองรูปแบบ'),
    (169.0, 'รูปแบบแรก คือเรียนรู้จากพี่เลี้ยง'),
    (171.4, 'โดยให้พี่ช่วยถ่ายทอดความรู้'),
    (173.85, 'สาธิต และแนะนำวิธีปฏิบัติ'),
    (175.75, 'อีกรูปแบบหนึ่ง\nคือการศึกษาค้นคว้าด้วยตัวเอง'),
    ('จากคู่มือ', 'จากคู่มือ บทเรียนออนไลน์'),
    ('AIหรือแหล่ง', 'AI หรือแหล่งความรู้อื่น ๆ'),
    ('ไม่ว่าจะเลือก', 'ไม่ว่าจะเลือกเรียนรู้แบบไหน'),
    ('สิ่งสำคัญคือ', 'สิ่งสำคัญคือเราต้องสามารถ\nนำความรู้ไปใช้ได้จริง'),
    ('และน้องๆไม่ต้อง', 'และน้อง ๆ ไม่ต้องกังวลว่า'),
    ('จะต้องทำทุกอย่าง', 'จะต้องทำทุกอย่าง\nด้วยตัวเองเพียงลำพัง'),
    ('เพราะน้อง', 'เพราะน้อง L3 ถึง L5 ทุกคน'),
    ('จะมีพี่เลี้ยง', 'จะมีพี่เลี้ยงคอยช่วยเหลือ\nและสนับสนุน'),
    ('พี่เลี้ยงจะช่วยให้', 'พี่เลี้ยงจะช่วยให้คำปรึกษา\nในการเลือกหัวข้อ Kaizen'),
    ('แนะนำแนวทาง', 'แนะนำแนวทางการปรับปรุงงาน'),
    ('ช่วยถ่ายทอด', 'ช่วยถ่ายทอดความรู้\nและสนับสนุนการพัฒนาทักษะ'),
    ('และสนับสนุนการพัฒนา', None),
    ('พี่เลี้ยงจะคอยเดิน', 'พี่เลี้ยงจะคอยเดินไปด้วยกัน'),
    ('แต่ผู้ที่ลงมือ', 'แต่ผู้ที่ลงมือทำ\nและเป็นเจ้าของการปรับปรุง'),
    ('ก็คือตัวน้อง', 'ก็คือตัวน้องเอง'),
    ('ลองเริ่มต้น', 'ลองเริ่มต้นจากการมองงานของตัวเอง'),
    ('แล้วเลือกว่า', 'แล้วเลือกว่ามีเรื่องพลังงานอะไร\nที่เราลดได้'),
    ('มีกระบวนการ', 'มีกระบวนการอะไรที่เราปรับปรุงได้'),
    ('มีงานอะไร', 'มีงานอะไรที่ AI จะเข้ามาช่วยได้'),
    ('และมีทักษะ', 'และมีทักษะอะไรที่เรา\nอยากเรียนรู้เพิ่มเติม'),
    ('จากนั้นนำ', 'จากนั้นนำสิ่งที่สนใจ\nไปพูดคุยกับพี่เลี้ยง'),
    ('เพื่อวางแนวทาง', 'เพื่อวางแนวทางการพัฒนาไปด้วยกัน'),
    ('2.ไขเซน', 'สอง Kaizen\nเพื่อให้งานของเราดีขึ้น'),
    ('2.Upskill', 'สอง Upskill\nเพื่อให้ตัวเราเก่งขึ้น'),
    ('มีพี่เลี้ยงคอย', 'มีพี่เลี้ยงคอยสนับสนุน'),
    ('และมีตัวเรา', 'และมีตัวเราเป็นเจ้าของการพัฒนา'),
    ('A-PAD', 'END'),  # "APAT SMART GROWTH พัฒนางาน พัฒนาตนเอง เติบโตไปด้วยกัน": shown as the outro title and tagline.
]
captions = []
for anchor, text in CAP:
    at = anchor if isinstance(anchor, float) else T(anchor)
    captions.append({'at': at, 'text': text})
END = 255.2
# c(i) = start time of caption i. The outro starts on the spoken project name (last CAP entry).
c = [x['at'] for x in captions]
captions = [x for x in captions if x['text'] and x['text'] != 'END']


def png(src):
    return src if src.endswith('.png') else src + '.png'


def size(src):
    return Image.open(ASSETS / png(src)).size


def fig(src, x, h=1000, top=560, **kw):
    """A character PNG scaled to body height h with its top at y=top (so feet run under the caption band)."""
    iw, ih = size(src)
    return {'type': 'img', 'src': src, 'x': x, 'y': round(top + h / 2), 'w': round(h * iw / ih), **kw}


def prop(src, x, y, w, **kw):
    return {'type': 'img', 'src': src, 'x': x, 'y': y, 'w': w, **kw}


G = 'growth/'
# Two characters facing each other: body height 1000, top 600.
def pair(left, right, flip_left=False, flip_right=False, at=(0.2, 0.5)):
    return [fig(G + left, 290, top=600, at=at[0], **({'flip': True} if flip_left else {})),
            fig(G + right, 800, top=600, at=at[1], **({'flip': True} if flip_right else {}))]


SAFETY = {'type': 'callout', 'title': 'ปิดเฉพาะอุปกรณ์ที่ได้รับอนุญาต', 'text': 'ไม่กระทบการผลิต การระบายอากาศ และความปลอดภัย'}


def b(i, j, kind, accent, heading, sub=None, bg=None, layers=None, **kw):
    """Beat from caption i up to caption j (or an absolute time)."""
    start = c[i] if isinstance(i, int) else i
    end = c[j] if isinstance(j, int) else j
    beat = {'start': start, 'end': end, 'kind': kind, 'accent': accent}
    if bg:
        beat['bg'] = bg
    beat['heading'] = heading
    if sub:
        beat['sub'] = sub
    beat.update(kw)
    beat['layers'] = layers or []
    return beat


def rel(i, beat_start):
    return round(c[i] - beat_start, 2)


beats = []
add = beats.append

# 1. Everyone can grow
add(b(0.0, 0, 'title', 'lime', ['SMART', 'GROWTH'], 'บทบาทของน้อง L3–L5 ในการทำ Kaizen และ Upskill', 'exterior.jpg',
      chapters=[{'label': '2 Kaizen', 'accent': 'energy'}, {'label': '2 Upskill', 'accent': 'upskill'}, {'label': 'พี่เลี้ยง', 'accent': 'process'}],
      layers=[fig(G + 'worker_wave', 300, h=500, top=950, at=0.6, enter='walkInLeft'),
              fig(G + 'lead_wave', 790, h=520, top=935, at=1.1, enter='walkInRight')]))
add(b(0, 2, 'scene', 'lime', ['ทุกวันที่ APAT'], 'ทุกคนมีหน้าที่ของตัวเอง', 'exterior.jpg',
      layers=pair('worker_thumbs', 'may_think')))
add(b(2, 3, 'scene', 'lime', ['ไลน์การผลิต'], 'งานประจำของน้องฝ่ายผลิต', 'cnc_line.jpg', transitionIn='wipe',
      layers=[fig(G + 'worker_clipboard', 300, enter='none')]))
add(b(3, 4, 'scene', 'lime', ['งาน Office'], 'วางแผน รายงาน ข้อมูล', 'office.jpg',
      layers=[fig(G + 'may_close_laptop', 720, h=780, top=640, at=0.2)]))
add(b(4, 5, 'card', 'lime', ['สิ่งที่ทุกคน', 'ทำได้เหมือนกัน'], eyebrow='SMART GROWTH', hero=G + 'hero_bulb', note='ทุกคนสามารถพัฒนาได้'))
add(b(5, 6, 'scene', 'lime', ['พัฒนางาน'], 'งานที่เราทำอยู่ ทำให้ดีขึ้นได้', 'workbench.jpg',
      layers=[fig(G + 'worker_close_idea', 360, h=780, top=640, at=0.1),
              {'type': 'bubble', 'text': 'ทำให้ดีขึ้นได้!', 'x': 800, 'y': 640, 'tail': 'left', 'tone': 'accent', 'at': 0.6}]))
add(b(6, 7, 'card', 'lime', ['พัฒนาตัวเอง', 'ให้เก่งขึ้น'], eyebrow='SMART GROWTH', note='เก่งขึ้นกว่าเดิม',
      layers=[{'type': 'steps', 'x': 540, 'y': 845, 'w': 708, 'h': 591, 'count': 4, 'at': 0.3}]))

# 2. Role of L3-L5
s = c[7]
add(b(7, 8, 'scene', 'lime', ['น้อง L3–L5'], 'บทบาทของพวกเรา', 'training_room.jpg', transitionIn='wipe',
      layers=[fig(G + 'worker_point', 300, top=600), {'type': 'stat', 'text': 'L3–L5', 'x': 770, 'y': 700, 'at': 0.5}]))
s = c[8]
add(b(8, 9, 'scene', 'lime', ['บทบาทสำคัญ'], 'พัฒนางาน และพัฒนาตนเอง', 'meeting_room.jpg',
      layers=pair('worker_think', 'lead_explain') + [
          {'type': 'bubble', 'text': 'พัฒนางาน + ตนเอง', 'x': 700, 'y': 560, 'tail': 'right', 'tone': 'accent', 'at': 0.8}]))
s = c[9]
MISS = [('Kaizen พลังงาน', G + 'hero_leaf'), ('Kaizen ปรับปรุงงาน', G + 'hero_gear'), ('Upskill ใช้ AI', G + 'hero_ai'), ('Upskill ทักษะอื่น', G + 'hero_book')]
add(b(9, 12, 'scene', 'lime', ['ภารกิจ 4 เรื่อง'], '2 KAIZEN + 2 UPSKILL', 'meeting_room.jpg',
      layers=[{'type': 'checklist', 'title': 'SMART GROWTH', 'x': 540, 'y': 880, 'w': 740, 'at': 0.2,
               'items': [{'label': MISS[0][0], 'icon': MISS[0][1], 'showAt': rel(10, s) + 0.4, 'checkAt': rel(11, s)},
                         {'label': MISS[1][0], 'icon': MISS[1][1], 'showAt': rel(10, s) + 1.2, 'checkAt': rel(11, s) + 0.6},
                         {'label': MISS[2][0], 'icon': MISS[2][1], 'showAt': 99},
                         {'label': MISS[3][0], 'icon': MISS[3][1], 'showAt': 99}]}]))
s = c[12]
add(b(12, 13, 'scene', 'upskill', ['และ 2 Upskill'], 'เพิ่มความสามารถให้ตัวเรา', 'meeting_room.jpg', progressAccent='energy',
      layers=[{'type': 'checklist', 'title': 'SMART GROWTH', 'x': 540, 'y': 880, 'w': 740, 'enter': 'none',
               'items': [{'label': MISS[0][0], 'icon': MISS[0][1], 'showAt': -5, 'checkAt': -5},
                         {'label': MISS[1][0], 'icon': MISS[1][1], 'showAt': -5, 'checkAt': -5},
                         {'label': MISS[2][0], 'icon': MISS[2][1], 'showAt': 0.3, 'checkAt': rel(13, s) - 0.3},
                         {'label': MISS[3][0], 'icon': MISS[3][1], 'showAt': 1.0, 'checkAt': rel(13, s) + 0.2}]}]))
add(b(13, 14, 'card', 'lime', ['2 KAIZEN', '+ 2 UPSKILL'], eyebrow='SMART GROWTH', hero=G + 'hero_four', note='งานดีขึ้น ตัวเราเก่งขึ้น'))

# 3. Energy Kaizen
add(b(14, 16, 'card', 'energy', ['Kaizen เรื่องแรก', 'พลังงาน'], eyebrow='KAIZEN 1', hero=G + 'hero_leaf', note='ลดพลังงานและทรัพยากรที่สูญเปล่า', transitionIn='wipe'))
s = c[16]
add(b(16, 17, 'scene', 'energy', ['ลองสังเกตรอบตัว'], 'ไฟ พัดลม น้ำ ลมอัด', 'workbench.jpg',
      layers=[fig(G + 'worker_think', 260, top=600),
              prop(G + 'bulb', 820, 640, 170, at=0.3, idle='pulse'),
              prop(G + 'fan', 700, 950, 300, at=0.9),
              prop(G + 'tap', 930, 1010, 200, at=1.6)]))
s = c[17]
add(b(17, 18, 'scene', 'energy', ['จุดลมอัดรั่ว'], 'สูญเปล่าโดยไม่รู้ตัว', 'cnc_line.jpg',
      layers=[prop(G + 'air_leak', 540, 880, 760, at=0.2), {'type': 'ring', 'x': 740, 'y': 1160, 'r': 110, 'at': 0.6}]))
s = c[18]
t_light = rel(18, s) + 0.9
add(b(18, 19, 'scene', 'energy', ['ไม่ใช้ ให้ปิด'], 'ปิดน้ำ • ปิดไฟ • ปิดพัดลม', 'workbench.jpg',
      layers=[prop(G + 'tap', 210, 960, 250, at=0.2), prop(G + 'bulb', 540, 940, 220, at=0.8), prop(G + 'fan', 860, 960, 290, at=1.4),
              {'type': 'check', 'x': 290, 'y': 1120, 'size': 110, 'at': 0.6},
              {'type': 'check', 'x': 620, 'y': 1120, 'size': 110, 'at': 1.2},
              {'type': 'check', 'x': 940, 'y': 1120, 'size': 110, 'at': 1.9},
              dict(SAFETY, at=2.2)]))
s = c[19]
add(b(19, 21, 'scene', 'energy', ['ดูป้ายก่อนเปิด–ปิด'], 'เครื่องไหนปิดได้ตามมาตรฐาน', 'cnc_line.jpg',
      layers=[fig(G + 'worker_think', 230, top=600),
              prop(G + 'cnc', 720, 960, 560, at=0.2),
              {'type': 'sign', 'lines': ['เปิด–ปิดได้', 'ตามมาตรฐาน'], 'x': 690, 'y': 760, 'rotate': -3, 'at': rel(20, s)},
              {'type': 'check', 'x': 900, 'y': 700, 'size': 110, 'at': rel(20, s) + 0.8}]))
s = c[21]
add(b(21, 22, 'scene', 'energy', ['บางเครื่องมีปัญหา'], 'เปิด–ปิดแล้วเกิดปัญหา', 'cnc_line.jpg',
      layers=[prop(G + 'cnc', 520, 960, 600, enter='none'),
              prop(G + 'warning', 850, 1080, 300, at=0.3),
              {'type': 'sign', 'lines': ['เปิด–ปิดแล้ว', 'มีปัญหา'], 'x': 470, 'y': 760, 'rotate': 3, 'at': 0.6}]))
s = c[22]
add(b(22, 23, 'scene', 'energy', ['บันทึกข้อมูล'], 'จดสิ่งที่พบไว้ก่อน', 'cnc_line.jpg',
      layers=[fig(G + 'worker_close_note', 380, h=800, top=620, at=0.1)]))
add(b(23, 24, 'scene', 'energy', ['ปรึกษาพี่เลี้ยง'], 'หรือแจ้งซ่อมบำรุง', 'cnc_line.jpg',
      layers=pair('worker_clipboard', 'lead_explain', at=(0, 0.1)) + [
          {'type': 'bubble', 'text': 'แจ้งซ่อมบำรุงกัน', 'x': 760, 'y': 560, 'tail': 'right', 'tone': 'accent', 'at': 0.4}]))
s = c[24]
add(b(24, 25, 'scene', 'energy', ['ไม่ปิดเองโดยพลการ'], 'ความปลอดภัยมาก่อน', 'cnc_line.jpg',
      layers=[fig(G + 'worker_stop', 280, top=600), prop(G + 'cnc', 760, 940, 480, at=0.2), dict(SAFETY, at=0.4)]))
s = c[25]
add(b(25, 27, 'scene', 'energy', ['ร่วมกันหาวิธี'], 'ลดความสูญเปล่า ป้องกันเกิดซ้ำ', 'meeting_room.jpg',
      layers=pair('worker_clipboard', 'lead_thumbs') + [{'type': 'check', 'x': 540, 'y': 700, 'size': 130, 'at': rel(26, s) + 0.5}]))

# 4. Process Kaizen
add(b(27, 29, 'card', 'process', ['Kaizen เรื่องที่สอง', 'ปรับปรุงกระบวนการ'], eyebrow='KAIZEN 2', hero=G + 'hero_gear', note='ปรับปรุงงานของตัวเราเอง', transitionIn='wipe'))
s = c[29]
add(b(29, 30, 'scene', 'process', ['ลดงานเสีย'], 'ตัวอย่างงานฝ่ายผลิต', 'cnc_line.jpg',
      layers=[fig(G + 'worker_think', 260, top=600), prop(G + 'ng_bin', 760, 1000, 420, at=0.6)]))
s = c[30]
add(b(30, 33, 'scene', 'process', ['ลดเวลา Set-up'], 'และ Breakdown เครื่องจักรหยุดเสีย', 'workbench.jpg',
      layers=[prop(G + 'stopwatch', 320, 900, 360, at=0.2, idle='pulse'),
              prop(G + 'warning', 770, 920, 380, at=rel(31, s)),
              {'type': 'sign', 'lines': ['ลดเวลา', 'Set-up'], 'x': 300, 'y': 640, 'rotate': -4, 'at': 0.5},
              {'type': 'sign', 'lines': ['เครื่องหยุดเสีย', 'Breakdown'], 'x': 770, 'y': 650, 'rotate': 3, 'at': rel(31, s) + 0.3}]))
s = c[33]
add(b(33, 35, 'scene', 'process', ['ลดการเดิน ลดการรอ'], 'หยิบเครื่องมือ • รอคอย', 'cnc_line.jpg',
      layers=[fig(G + 'worker_think', 280, top=600),
              {'type': 'bubble', 'text': 'เครื่องมืออยู่ไกลจัง', 'x': 720, 'y': 640, 'tail': 'left', 'tone': 'light', 'at': 0.5},
              prop(G + 'stopwatch', 780, 1000, 280, at=rel(34, s))]))
s = c[35]
add(b(35, 36, 'scene', 'process', ['งาน Office'], 'ลดการกรอกข้อมูลซ้ำ', 'office.jpg',
      layers=[prop(G + 'docs', 300, 960, 400, at=0.3), fig(G + 'may_think', 790, top=600, enter='none')]))
s = c[36]
add(b(36, 38, 'scene', 'process', ['ลดเวลารายงาน'], 'วางแผนผลิต ไม่ต้องแก้ซ้ำ', 'office.jpg',
      layers=[prop(G + 'laptop', 300, 860, 400, at=0.2), prop(G + 'plan_board', 330, 1090, 380, at=rel(37, s)),
              fig(G + 'may_laptop', 790, top=600, at=0.1)]))
s = c[38]
RULES = ['ปัญหาจริง', 'มีข้อมูลสนับสนุน', 'แก้ตรงสาเหตุ', 'วัดผลได้']
add(b(38, 41, 'scene', 'process', ['เลือกเรื่องให้ถูก'], 'หลักการทำ Process Kaizen', 'meeting_room.jpg',
      layers=[{'type': 'checklist', 'title': 'PROCESS KAIZEN', 'x': 540, 'y': 880, 'w': 740, 'at': 0.1,
               'items': [{'label': RULES[0], 'showAt': 0.4, 'checkAt': 1.6},
                         {'label': RULES[1], 'showAt': rel(39, s), 'checkAt': rel(39, s) + 1.0},
                         {'label': RULES[2], 'showAt': 99},
                         {'label': RULES[3], 'showAt': 99}]}]))
s = c[41]
add(b(41, 42, 'scene', 'process', ['แก้ตรงจุด วัดผลได้'], 'งานของเราดีขึ้นจริง', 'meeting_room.jpg',
      layers=[{'type': 'checklist', 'title': 'PROCESS KAIZEN', 'x': 540, 'y': 880, 'w': 740, 'enter': 'none',
               'items': [{'label': RULES[0], 'showAt': -5, 'checkAt': -5},
                         {'label': RULES[1], 'showAt': -5, 'checkAt': -5},
                         {'label': RULES[2], 'showAt': rel(40, s) if c[40] > s else 0.2, 'checkAt': 0.8},
                         {'label': RULES[3], 'showAt': 1.4, 'checkAt': 2.4}]}]))
beats[-2]['end'] = c[40]
beats[-1]['start'] = c[40]
beats[-1]['layers'][0]['items'][2].update(showAt=0.2, checkAt=0.9)
beats[-1]['layers'][0]['items'][3].update(showAt=rel(41, c[40]), checkAt=rel(41, c[40]) + 1.2)
add(b(41, 42, 'card', 'process', ['เทียบผล', 'ก่อนและหลัง'], eyebrow='PROCESS KAIZEN', note='ตัวอย่างเวลา Set-up',
      layers=[{'type': 'bars', 'x': 540, 'y': 880, 'w': 680, 'h': 597, 'at': 0.3,
               'bars': [{'label': 'ก่อน', 'value': '40 นาที', 'ratio': 1, 'tone': 'warm'}, {'label': 'หลัง', 'value': '15 นาที', 'ratio': 0.38, 'tone': 'accent'}]}]))
beats[-2]['end'] = c[41]

# 5. Upskill AI
add(b(42, 45, 'scene', 'upskill', ['Upskill'], 'อีกหนึ่งบทบาท พัฒนาทักษะตัวเอง', 'training_room.jpg', transitionIn='wipe',
      layers=pair('worker_point', 'lead_thumbs')))
add(b(45, 47, 'card', 'upskill', ['Upskill เรื่องแรก', 'ใช้ AI ในงาน'], eyebrow='UPSKILL 1', hero=G + 'hero_ai', note='เรียนรู้และนำไปใช้จริง'))
s = c[47]
add(b(47, 49, 'scene', 'upskill', ['AI ช่วยฝ่ายผลิต'], 'ตัวอย่างการใช้ AI ในไลน์', 'cnc_line.jpg',
      layers=[fig(G + 'worker_tablet', 260, top=600),
              {'type': 'checklist', 'title': 'AI ฝ่ายผลิต', 'x': 690, 'y': 880, 'w': 600, 'at': 0.3,
               'items': [{'label': 'วิเคราะห์ของเสีย', 'showAt': 0.8, 'checkAt': 2.0}, {'label': 'แนวทาง Kaizen', 'showAt': rel(48, s), 'checkAt': rel(48, s) + 0.9},
                         {'label': 'ทำ Checklist', 'showAt': rel(48, s) + 1.4, 'checkAt': rel(48, s) + 2.3}]}]))
s = c[49]
add(b(49, 52, 'scene', 'upskill', ['AI ช่วยงาน Office'], 'สรุป วิเคราะห์ แนะนำ จัดทำ', 'office.jpg',
      layers=[fig(G + 'may_laptop', 800, top=600),
              {'type': 'checklist', 'title': 'AI งาน OFFICE', 'x': 390, 'y': 880, 'w': 600, 'at': 0.3,
               'items': [{'label': 'สรุปรายงาน', 'showAt': 0.8, 'checkAt': 1.8}, {'label': 'วิเคราะห์ข้อมูล', 'showAt': rel(50, s), 'checkAt': rel(50, s) + 0.8},
                         {'label': 'สูตร Excel', 'showAt': rel(50, s) + 1.4, 'checkAt': rel(50, s) + 2.0}, {'label': 'จัดทำเอกสาร', 'showAt': rel(51, s), 'checkAt': rel(51, s) + 0.8}]}]))
s = c[52]
add(b(52, 54, 'scene', 'upskill', ['ใช้กับงานจริง'], 'ไม่ใช่แค่รู้จัก AI', 'workbench.jpg',
      layers=[fig(G + 'worker_thumbs', 280, top=600, at=0.1), prop(G + 'laptop', 760, 930, 400, at=0.4),
              {'type': 'check', 'x': 900, 'y': 760, 'size': 120, 'at': rel(53, s) + 0.4}]))
s = c[54]
add(b(54, 56, 'scene', 'upskill', ['ใช้อย่างรอบคอบ'], 'ตรวจคำตอบ รักษาข้อมูลลับ', 'office.jpg',
      layers=[{'type': 'checklist', 'title': 'AI UPSKILL', 'x': 540, 'y': 860, 'w': 820, 'at': 0.1,
               'items': [{'label': 'ตรวจคำตอบ', 'icon': G + 'hero_ai', 'showAt': 0.3, 'checkAt': 1.6},
                         {'label': 'รักษาข้อมูลลับ', 'icon': G + 'hero_shield', 'showAt': rel(55, s), 'checkAt': rel(55, s) + 1.2}]}]))

# 6. Upskill other skills
add(b(56, 59, 'card', 'upskill', ['Upskill เรื่องที่สอง', 'ทักษะอื่น ๆ'], eyebrow='UPSKILL 2', hero=G + 'hero_book', note='เลือกทักษะที่อยากพัฒนา', transitionIn='wipe'))
add(b(59, 60, 'scene', 'upskill', ['อ่าน Drawing'], 'ทักษะของน้องฝ่ายผลิต', 'training_room.jpg',
      layers=[fig(G + 'worker_think', 230, top=600), prop(G + 'drawing', 700, 960, 560, at=0.3)]))
add(b(60, 61, 'scene', 'upskill', ['ใช้เครื่องมือวัด'], None, 'qc_room.jpg',
      layers=[fig(G + 'worker_caliper', 330, h=1040, top=560, enter='none')]))
add(b(61, 62, 'scene', 'upskill', ['ตรวจสอบคุณภาพ'], 'เรียนรู้จากพี่ QC', 'qc_room.jpg', transitionIn='cut',
      layers=[fig(G + 'worker_caliper', 330, h=1040, top=560, enter='none'), fig(G + 'fa_inspect', 790, top=600, at=0.1)]))
add(b(62, 63, 'scene', 'upskill', ['Set-up เครื่องจักร'], None, 'cnc_line.jpg',
      layers=[fig(G + 'worker_point', 300, top=600, enter='none'), prop(G + 'cnc', 760, 980, 460, at=0.2)]))
s = c[63]
add(b(63, 65, 'scene', 'upskill', ['Excel และ ERP'], 'ทักษะของน้อง Office', 'office.jpg',
      layers=[prop(G + 'books', 320, 960, 460, at=0.3), fig(G + 'may_point', 800, top=600, at=0.1)]))
add(b(65, 68, 'card', 'upskill', ['ทักษะเพิ่ม', 'งานดีขึ้น'], eyebrow='UPSKILL', note='ทำงานได้ดีขึ้นกว่าเดิม',
      layers=[{'type': 'steps', 'x': 540, 'y': 845, 'w': 708, 'h': 591, 'count': 5, 'at': 0.3}]))

# 7. Two ways to learn
add(b(68, 70, 'scene', 'upskill', ['เรียนรู้ได้ 2 แบบ'], 'เลือกแบบที่เหมาะกับเรา', 'training_room.jpg', transitionIn='wipe',
      layers=[prop(G + 'signpost', 540, 960, 560, at=0.2),
              {'type': 'sign', 'lines': ['เรียนรู้', 'จากพี่เลี้ยง'], 'x': 250, 'y': 680, 'rotate': -4, 'at': 1.0},
              {'type': 'sign', 'lines': ['เรียนรู้', 'ด้วยตัวเอง'], 'x': 830, 'y': 680, 'rotate': 4, 'at': 1.8}]))
s = c[70]
add(b(70, 73, 'scene', 'upskill', ['เรียนจากพี่เลี้ยง'], 'ถ่ายทอด สาธิต แนะนำ', 'training_room.jpg',
      layers=pair('worker_think', 'lead_teach') + [
          {'type': 'bubble', 'text': 'ดูวิธีวัดนะ', 'x': 760, 'y': 560, 'tail': 'right', 'tone': 'accent', 'at': rel(71, s)}]))
s = c[73]
add(b(73, 74, 'scene', 'upskill', ['เรียนรู้ด้วยตัวเอง'], 'ศึกษาค้นคว้าได้ทุกเวลา', 'workbench.jpg',
      layers=[fig(G + 'worker_book', 300, top=600, at=0.1), prop(G + 'books', 780, 1000, 380, at=0.6)]))
s = c[74]
add(b(74, 76, 'scene', 'upskill', ['หลายแหล่งความรู้'], 'เลือกสื่อที่สนใจ', 'office.jpg',
      layers=[fig(G + 'worker_tablet', 230, top=600),
              {'type': 'checklist', 'title': 'แหล่งความรู้', 'x': 690, 'y': 880, 'w': 600, 'at': 0.2,
               'items': [{'label': 'คู่มือ', 'showAt': 0.3, 'checkAt': 1.0}, {'label': 'บทเรียนออนไลน์', 'showAt': 1.2, 'checkAt': 1.9},
                         {'label': 'AI แหล่งอื่น ๆ', 'showAt': rel(75, s), 'checkAt': rel(75, s) + 0.8}]}]))
s = c[76]
add(b(76, 78, 'scene', 'upskill', ['นำไปใช้ได้จริง'], 'ไม่ว่าจะเรียนแบบไหน', 'qc_room.jpg',
      layers=[fig(G + 'worker_caliper', 300, h=1040, top=560, at=0.1), {'type': 'check', 'x': 800, 'y': 800, 'size': 150, 'at': rel(77, s) + 0.8}]))

# 8. Everyone has a mentor
s = c[78]
add(b(78, 80, 'scene', 'lime', ['ไม่ต้องกังวล'], 'ไม่ได้ทำคนเดียว', 'workbench.jpg', transitionIn='wipe',
      layers=[fig(G + 'worker_think', 300, top=600),
              {'type': 'bubble', 'text': 'ต้องทำคนเดียวเหรอ?', 'x': 740, 'y': 640, 'tail': 'left', 'tone': 'light', 'at': 0.6}]))
add(b(80, 82, 'card', 'lime', ['น้องทุกคน', 'มีพี่เลี้ยง'], eyebrow='MENTOR', hero=G + 'hero_team', note='คอยช่วยเหลือและสนับสนุน'))
s = c[82]
MENT = ['ปรึกษาหัวข้อ', 'แนะนำแนวทาง', 'ถ่ายทอดความรู้', 'สนับสนุนทักษะ']
add(b(82, 84, 'scene', 'lime', ['พี่เลี้ยงช่วยอะไร?'], 'อยู่เคียงข้างทุกขั้นตอน', 'meeting_room.jpg',
      layers=[{'type': 'checklist', 'title': 'MENTOR', 'x': 540, 'y': 880, 'w': 740, 'at': 0.1,
               'items': [{'label': MENT[0], 'showAt': 0.4, 'checkAt': 1.6},
                         {'label': MENT[1], 'showAt': rel(83, s), 'checkAt': rel(83, s) + 1.0},
                         {'label': MENT[2], 'showAt': 99}, {'label': MENT[3], 'showAt': 99}]}]))
s = c[84]
add(b(84, 86, 'scene', 'lime', ['ถ่ายทอดและสนับสนุน'], 'ช่วยให้น้องเติบโต', 'meeting_room.jpg',
      layers=[{'type': 'checklist', 'title': 'MENTOR', 'x': 540, 'y': 880, 'w': 740, 'enter': 'none',
               'items': [{'label': MENT[0], 'showAt': -5, 'checkAt': -5}, {'label': MENT[1], 'showAt': -5, 'checkAt': -5},
                         {'label': MENT[2], 'showAt': 0.2, 'checkAt': 0.9},
                         {'label': MENT[3], 'showAt': rel(85, s), 'checkAt': rel(85, s) + 1.0}]}]))
add(b(86, 87, 'scene', 'lime', ['เดินไปด้วยกัน'], 'พี่เลี้ยงอยู่เคียงข้าง', 'cnc_line.jpg',
      layers=[fig(G + 'mentor_walk', 540, h=900, top=620, enter='slideLeft')]))
add(b(87, 89, 'scene', 'lime', ['เจ้าของการพัฒนา'], 'คือตัวน้องเอง', 'workbench.jpg',
      layers=[fig(G + 'worker_trophy', 320, h=1040, top=560, at=0.1, glow=True), fig(G + 'lead_thumbs', 800, top=640, at=1.0)]))

# 9. How to start
s = c[89]
add(b(89, 90, 'scene', 'lime', ['เริ่มจากงานของเรา'], 'ลองถามตัวเอง 4 ข้อ', 'workbench.jpg', transitionIn='wipe',
      layers=[fig(G + 'worker_close_idea', 360, h=780, top=640),
              {'type': 'bubble', 'text': '?', 'x': 820, 'y': 680, 'tail': 'left', 'tone': 'accent', 'at': 0.8}]))
s = c[90]
Q = [('ลดพลังงานอะไร?', G + 'hero_leaf'), ('ปรับปรุงอะไร?', G + 'hero_gear'), ('AI ช่วยงานไหน?', G + 'hero_ai'), ('อยากเรียนอะไร?', G + 'hero_book')]
add(b(90, 92, 'scene', 'energy', ['4 คำถาม'], 'พลังงาน • กระบวนการ', 'meeting_room.jpg', progressAccent='process',
      layers=[{'type': 'checklist', 'title': 'START HERE', 'x': 540, 'y': 880, 'w': 740, 'at': 0.1,
               'items': [{'label': Q[0][0], 'icon': Q[0][1], 'showAt': 0.4, 'checkAt': 2.0},
                         {'label': Q[1][0], 'icon': Q[1][1], 'showAt': rel(91, s), 'checkAt': rel(91, s) + 1.4},
                         {'label': Q[2][0], 'icon': Q[2][1], 'showAt': 99}, {'label': Q[3][0], 'icon': Q[3][1], 'showAt': 99}]}]))
s = c[92]
add(b(92, 94, 'scene', 'upskill', ['ถามตัวเองต่อ'], 'AI • ทักษะที่อยากเรียน', 'meeting_room.jpg',
      layers=[{'type': 'checklist', 'title': 'START HERE', 'x': 540, 'y': 880, 'w': 740, 'enter': 'none',
               'items': [{'label': Q[0][0], 'icon': Q[0][1], 'showAt': -5, 'checkAt': -5}, {'label': Q[1][0], 'icon': Q[1][1], 'showAt': -5, 'checkAt': -5},
                         {'label': Q[2][0], 'icon': Q[2][1], 'showAt': 0.2, 'checkAt': 1.6},
                         {'label': Q[3][0], 'icon': Q[3][1], 'showAt': rel(93, s), 'checkAt': rel(93, s) + 1.4}]}]))
s = c[94]
add(b(94, 96, 'scene', 'lime', ['คุยกับพี่เลี้ยง'], 'วางแนวทางการพัฒนาไปด้วยกัน', 'meeting_room.jpg',
      layers=pair('worker_clipboard', 'lead_explain') + [
          {'type': 'bubble', 'text': 'ผมสนใจเรื่องนี้ครับ', 'x': 330, 'y': 560, 'tail': 'left', 'tone': 'light', 'at': 0.6, 'until': rel(95, s) + 0.2},
          {'type': 'bubble', 'text': 'มาวางแผนด้วยกัน', 'x': 760, 'y': 560, 'tail': 'right', 'tone': 'accent', 'at': rel(95, s)}]))

# 10. Growing together
add(b(96, 97, 'card', 'process', ['สอง Kaizen', 'งานดีขึ้น'], eyebrow='2 KAIZEN', hero=G + 'hero_gear', note='พลังงาน • กระบวนการ', transitionIn='wipe'))
add(b(97, 98, 'card', 'upskill', ['สอง Upskill', 'ตัวเราเก่งขึ้น'], eyebrow='2 UPSKILL', hero=G + 'hero_book', note='AI • ทักษะอื่น ๆ'))
add(b(98, 100, 'scene', 'lime', ['มีพี่เลี้ยงสนับสนุน'], 'น้องเป็นเจ้าของการพัฒนา', 'exterior.jpg',
      layers=[fig(G + 'worker_trophy', 300, top=600, at=0.1), fig(G + 'lead_thumbs', 800, top=640, at=0.6)]))
add(b(100, END, 'outro', 'lime', ['APAT', 'SMART GROWTH'], 'พัฒนางาน พัฒนาตนเอง เติบโตไปด้วยกัน', 'exterior.jpg',
      layers=[fig(G + 'team', 540, h=470, top=900, enter='fade', idle='bob')]))

def fix(o):
    if isinstance(o, dict):
        return {k: (png(v) if k in ('src', 'hero', 'icon') else fix(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [fix(v) for v in o]
    return o


beats = fix(beats)
for a, z in zip(beats, beats[1:]):
    assert abs(a['end'] - z['start']) < 1e-6, (a['heading'], a['end'], z['start'])
    assert z['end'] > z['start'], z['heading']

spec = {'id': 'growth', 'project': 'APAT   SMART GROWTH', 'level': 'L3–L5', 'audio': 'growth.wav', 'duration': END,
        'captions': captions, 'beats': beats}
out = ROOT / 'video/src/specs/growth.json'
json.dump(spec, open(out, 'w'), ensure_ascii=False, indent=1)
print(out, len(beats), 'beats', len(captions), 'captions')
for bt in beats:
    print(f"{bt['start']:7.2f} {bt['end'] - bt['start']:5.2f} {bt['kind']:6} {' / '.join(bt['heading'])}")
