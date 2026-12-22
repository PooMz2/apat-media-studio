# Beat plan for the `leader` video, written against what the narration actually says (inputs/audio/leader.json).
# Each beat lists the captions it carries, in narration order. build.py aligns every caption to the
# transcript and starts each beat on its first caption.
A = 'leader/'

def img(src, x, y, w, **k):
    d = {'type': 'img', 'src': A + src + '.png', 'x': x, 'y': y, 'w': w}
    d.update(k)
    return d

def bubble(text, x, y, tail, tone='light', at=0.8):
    return {'type': 'bubble', 'text': text, 'x': x, 'y': y, 'tail': tail, 'tone': tone, 'at': at}

def checklist(title, labels, shows, checks, x=660, y=930, w=696, enter='none', icons=None):
    items = []
    for i, lab in enumerate(labels):
        it = {'label': lab, 'showAt': shows[i]}
        if checks[i] is not None:
            it['checkAt'] = checks[i]
        if icons and icons[i]:
            it['icon'] = A + icons[i] + '.png'
        items.append(it)
    return {'type': 'checklist', 'title': title, 'x': x, 'y': y, 'w': w, 'enter': enter, 'items': items}

LEFT1 = dict(x=290, y=1050, w=360)
PAIR_L = dict(x=290, y=1110, w=400)
PAIR_R = dict(x=800, y=1110, w=400)
CLOSE_L = dict(x=330, y=1050, w=660)
BOARD_LEAD = dict(x=230, y=1080, w=330)

MISSION = ['2 Kaizen', '2 Upskill', 'พี่เลี้ยง 1–3 คน']
MISSION_ICONS = ['hero_bolt', 'hero_ai', 'hero_team']
CAUSE = ['ค้นหาสาเหตุ', 'เก็บข้อมูล', 'กำหนดวิธีป้องกัน']
PROC = ['ปัญหาที่มีผลกระทบ', 'มีข้อมูลสนับสนุน', 'สาเหตุที่แท้จริง', 'วัดผลได้ชัดเจน']
MENTOR = ['เลือกหัวข้อ Kaizen', 'แนวทางปรับปรุงงาน', 'ทักษะใหม่', 'ติดตามความก้าวหน้า']

BEATS = [
  # ---------------- intro ----------------
  dict(kind='title', accent='lime', bg='exterior.jpg', heading=['SMART', 'LEADER'],
       sub='บทบาทพี่ ๆ ในการทำ Kaizen และ Upskill',
       chapters=[{'label': '2 Kaizen', 'accent': 'energy'}, {'label': '2 Upskill', 'accent': 'upskill'}, {'label': 'Mentor', 'accent': 'process'}],
       layers=[img('worker_walk', 290, 1220, 240, at=0.6, enter='walkInLeft'),
               img('lead_walk', 800, 1210, 250, at=1.2, enter='pop')],
       caps=[]),
  dict(kind='scene', accent='lime', bg='cnc_line.jpg', transitionIn='wipe', heading=['ประสบการณ์เพิ่มขึ้น'], sub='ความรู้ ทักษะ และประสบการณ์',
       layers=[img('lead_walk', 300, 1060, 360, enter='walkInLeft', at=0.2),
               checklist('GROWTH', ['ความรู้', 'ทักษะ', 'ประสบการณ์'], [0.9, 1.5, 2.2], [1.3, 1.9, 2.6], x=780, y=900, w=440, enter='fade')],
       caps=['เมื่อเรามีความรู้ ทักษะ\nและประสบการณ์ในการทำงานเพิ่มขึ้น']),
  dict(kind='scene', accent='lime', bg='workbench.jpg', heading=['บทบาทเพิ่มขึ้น'], sub='ความรับผิดชอบก็เพิ่มขึ้น',
       layers=[img('lead_clipboard', **LEFT1, idle='bob'), img('chart_up', 790, 960, 340, at=0.5)],
       caps=['บทบาทและความรับผิดชอบของเรา\nก็เพิ่มขึ้นเช่นกัน']),
  dict(kind='card', accent='lime', eyebrow='SMART LEADER', heading=['พี่ ๆ ระดับ', 'L6–L8'], note='ระดับสูงขึ้น บทบาทเพิ่มขึ้น',
       layers=[{'type': 'steps', 'x': 540, 'y': 845, 'w': 708, 'h': 591, 'count': 3, 'at': 0.3}],
       caps=['สำหรับพี่ ๆ ระดับ L6–L8']),
  dict(kind='scene', accent='lime', bg='training_room.jpg', heading=['พัฒนางาน', 'และพัฒนาตนเอง'],
       layers=[img('lead_point', **LEFT1),
               {'type': 'sign', 'lines': ['ภารกิจ', 'พัฒนางาน'], 'x': 790, 'y': 820, 'rotate': 3, 'at': 0.4},
               {'type': 'sign', 'lines': ['ภารกิจ', 'พัฒนาตนเอง'], 'x': 790, 'y': 1060, 'rotate': -3, 'at': 1.3}],
       caps=['นอกจากการพัฒนางาน\nและพัฒนาตนเองแล้ว']),
  dict(kind='scene', accent='lime', bg='training_room.jpg', heading=['อีกหนึ่งบทบาท'], sub='ที่สำคัญของพี่ ๆ',
       layers=[img('lead_close_think', **CLOSE_L), bubble('?', 840, 650, 'left', tone='accent', at=0.6)],
       caps=['เรายังมีอีกหนึ่งบทบาทสำคัญ']),
  dict(kind='scene', accent='lime', bg='training_room.jpg', heading=['การเป็นพี่เลี้ยง'], sub='สนับสนุนการพัฒนาน้อง ๆ',
       layers=[img('lead_explain', **PAIR_L), img('worker_listen', **PAIR_R, at=0.3),
               bubble('มาเรียนรู้ด้วยกัน', 330, 600, 'right', tone='accent', at=1.0)],
       caps=['คือการเป็นพี่เลี้ยง\nที่ช่วยสนับสนุนการพัฒนาน้อง ๆ']),
  # ---------------- mission ----------------
  dict(kind='card', accent='lime', eyebrow='SMART LEADER', heading=['ภารกิจ', 'ของพี่ ๆ'], note='2 KAIZEN + 2 UPSKILL',
       layers=[img('hero_bolt', 300, 880, 230, at=0.3, glow=True), {'type': 'stat', 'text': '+', 'x': 540, 'y': 880, 'at': 0.6},
               img('hero_ai', 780, 880, 290, at=0.9, glow=True)],
       caps=['พี่ ๆ L6–L8 มีภารกิจในการพัฒนางาน\nผ่าน Kaizen 2 เรื่อง']),
  dict(kind='scene', accent='upskill', bg='meeting_room.jpg', heading=['2 Kaizen', '+ 2 Upskill'], sub='เหมือนน้อง L3–L5',
       layers=[img('lead_point', **BOARD_LEAD), checklist('SMART LEADER', MISSION, [0.3, 1.0, 99], [0.7, 1.6, None], icons=MISSION_ICONS, enter='fade')],
       caps=['และพัฒนาทักษะผ่าน Upskill\nอีก 2 เรื่อง เช่นเดียวกับน้อง L3–L5']),
  dict(kind='scene', accent='lime', bg='cnc_line.jpg', heading=['ประสบการณ์สูงขึ้น'], sub='ความรู้มากขึ้น',
       layers=[img('lead_close_smile', **CLOSE_L)],
       caps=['แต่ด้วยระดับความรู้และประสบการณ์\nที่สูงขึ้น']),
  dict(kind='card', accent='lime', eyebrow='SMART LEADER', heading=['เลือกเรื่อง', 'ที่ยกระดับได้'], note='ยกระดับงานและความสามารถ',
       layers=[{'type': 'steps', 'x': 540, 'y': 845, 'w': 708, 'h': 591, 'count': 5, 'at': 0.3}],
       caps=['พี่ ๆ จึงควรเลือกเรื่องที่สามารถ\nยกระดับงานและความสามารถได้มากขึ้น']),
  dict(kind='scene', accent='process', progressAccent='process', bg='meeting_room.jpg', heading=['พร้อมบทบาท'], sub='การเป็นพี่เลี้ยง',
       layers=[img('lead_point', **BOARD_LEAD, enter='none'), checklist('SMART LEADER', MISSION, [-5, -5, 0.2], [-5, -5, 0.8], icons=MISSION_ICONS)],
       caps=['พร้อมกับบทบาทการเป็นพี่เลี้ยง']),
  # ---------------- energy kaizen ----------------
  dict(kind='card', accent='energy', transitionIn='wipe', eyebrow='ENERGY KAIZEN', heading=['Kaizen เรื่องแรก', 'พลังงาน'], hero='hero_bolt', note='ENERGY & RESOURCE SAVING',
       caps=['Kaizen เรื่องแรก\nคือการลดความสูญเปล่า', 'ด้านพลังงานและทรัพยากร\nในพื้นที่ปฏิบัติงานของตนเอง']),
  dict(kind='scene', accent='energy', bg='cnc_line.jpg', heading=['เริ่มจากสำรวจ'], sub='จุดไหนลดพลังงานได้บ้าง?',
       layers=[img('lead_think', **LEFT1, idle='bob'), bubble('ลองมองดู', 620, 610, 'left', tone='accent', at=0.8)],
       caps=['เริ่มจากการสำรวจว่ามีจุดไหน\nที่เราสามารถลดการใช้พลังงานได้บ้าง']),
  dict(kind='scene', accent='energy', bg='workbench.jpg', heading=['ปิดน้ำ ปิดไฟ'], sub='เมื่อไม่ใช้งาน',
       layers=[img('tap', 290, 960, 420), img('lamp', 790, 760, 330, at=0.6, idle='sway'), {'type': 'ring', 'x': 790, 'y': 800, 'r': 190, 'at': 1.0}],
       caps=['ไม่ว่าจะเป็นการปิดน้ำ ปิดไฟ']),
  dict(kind='scene', accent='energy', bg='workbench.jpg', heading=['ปิดพัดลม'], sub='เมื่อไม่มีคนใช้',
       layers=[img('fan', 720, 990, 380), img('clock', 260, 720, 200, at=0.3), {'type': 'check', 'x': 890, 'y': 1130, 'size': 130, 'at': 1.2}],
       caps=['ปิดพัดลมเมื่อไม่ใช้งาน']),
  dict(kind='scene', accent='energy', bg='workbench.jpg', heading=['จุดลมอัดรั่ว'], sub='ลดการสูญเสียลมอัด',
       layers=[img('air_pipe', 540, 920, 820), {'type': 'ring', 'x': 560, 'y': 1040, 'r': 150, 'at': 0.5}],
       caps=['การลดการสูญเสียลมอัด']),
  dict(kind='scene', accent='energy', bg='workbench.jpg', heading=['ใช้เท่าที่จำเป็น'], sub='ทรัพยากรทุกอย่างมีค่า',
       layers=[img('lead_point', **LEFT1), {'type': 'sign', 'lines': ['เมื่อไม่ใช้งาน', 'ปิดตามมาตรฐาน'], 'x': 780, 'y': 920, 'rotate': 4, 'at': 0.5}],
       caps=['หรือการลดการใช้ทรัพยากร\nที่เกินความจำเป็น']),
  dict(kind='scene', accent='energy', bg='cnc_line.jpg', heading=['ไม่หยุดแค่', 'แก้เฉพาะหน้า'], sub='สำหรับพี่ ๆ L6–L8',
       layers=[img('lead_explain', **LEFT1), bubble('ไปให้ไกลกว่านี้', 640, 610, 'left', tone='accent', at=1.0)],
       caps=['สำหรับพี่ ๆ การลดความสูญเปล่า\nไม่ควรหยุดอยู่เพียงการแก้ไขเฉพาะหน้า']),
  dict(kind='scene', accent='energy', bg='workbench.jpg', heading=['ค้นหาสาเหตุ'], sub='เก็บข้อมูลจริง',
       layers=[img('lead_clipboard', **BOARD_LEAD), checklist('ENERGY KAIZEN', CAUSE, [0.4, 1.6, 99], [1.0, 2.2, None], enter='fade')],
       caps=['แต่ควรต่อยอดไปสู่การค้นหาสาเหตุ\nเก็บข้อมูล']),
  dict(kind='scene', accent='energy', bg='workbench.jpg', heading=['ป้องกันอย่างเป็นระบบ'], sub='ไม่ให้เกิดซ้ำ',
       layers=[img('lead_clipboard', **BOARD_LEAD, enter='none'), checklist('ENERGY KAIZEN', CAUSE, [-5, -5, 0.3], [-5, -5, 1.0])],
       caps=['และกำหนดวิธีป้องกัน\nไม่ให้เกิดความสูญเปล่าซ้ำ']),
  dict(kind='card', accent='energy', eyebrow='ENERGY KAIZEN', heading=['ประหยัดต่อเนื่อง', 'อย่างปลอดภัย'],
       layers=[{'type': 'bars', 'x': 540, 'y': 880, 'w': 680, 'h': 597, 'bars': [{'label': 'ก่อน', 'value': '100%', 'ratio': 1, 'tone': 'warm'}, {'label': 'หลัง', 'value': '60%', 'ratio': 0.6, 'tone': 'accent'}]},
               {'type': 'callout', 'title': 'ปิดเฉพาะอุปกรณ์ที่ได้รับอนุญาต', 'text': 'ไม่กระทบการผลิต คุณภาพ และความปลอดภัย', 'at': 2.1}],
       caps=['เพื่อให้เกิดการประหยัดอย่างต่อเนื่อง', 'โดยไม่กระทบต่อกระบวนการผลิต\nคุณภาพ และความปลอดภัย']),
  # ---------------- process kaizen ----------------
  dict(kind='card', accent='process', transitionIn='wipe', eyebrow='PROCESS KAIZEN', heading=['Kaizen เรื่องที่ 2', 'กระบวนการ'], hero='hero_target', note='PROCESS IMPROVEMENT',
       caps=['Kaizen เรื่องที่ 2 คือการปรับปรุง\nกระบวนการทำงานเพื่อยกระดับคุณภาพ']),
  dict(kind='scene', accent='process', bg='cnc_line.jpg', heading=['ลดต้นทุน', 'เพิ่มประสิทธิภาพ'],
       layers=[img('cnc_machine', 640, 980, 600), img('stopwatch', 230, 820, 220, at=0.6, idle='pulse')],
       caps=['ลดต้นทุน เพิ่มประสิทธิภาพการส่งมอบ\nและเพิ่มผลิตภาพในการทำงาน']),
  dict(kind='scene', accent='process', bg='office.jpg', heading=['ฝ่ายผลิต หรือ Office'], sub='ปรับปรุงได้ทุกงาน',
       layers=[img('scrap_bin', 280, 1010, 340), img('paper_stack', 780, 990, 340, at=0.5)],
       caps=['ไม่ว่าจะเป็นงานฝ่ายผลิตหรือออฟฟิศ']),
  dict(kind='scene', accent='process', bg='workbench.jpg', heading=['เลือกปัญหา'], sub='ที่มีผลกระทบต่องาน',
       layers=[img('lead_think', **LEFT1), img('scrap_bin', 790, 1010, 340, at=0.3), {'type': 'ring', 'x': 790, 'y': 990, 'r': 200, 'at': 1.0}],
       caps=['พี่ ๆ ควรเลือกปัญหา\nที่สร้างผลกระทบต่อการทำงาน']),
  dict(kind='scene', accent='process', bg='meeting_room.jpg', heading=['ใช้ข้อมูลจริง'], sub='วิเคราะห์สาเหตุที่แท้จริง',
       layers=[img('lead_point', **BOARD_LEAD), checklist('PROCESS KAIZEN', PROC, [-5, 0.2, 1.2, 99], [-5, 0.7, 1.8, None], enter='fade')],
       caps=['มีข้อมูลสนับสนุน\nวิเคราะห์สาเหตุที่แท้จริง']),
  dict(kind='scene', accent='process', bg='meeting_room.jpg', heading=['วัดผลได้ชัดเจน'], sub='เห็นผลการปรับปรุง',
       layers=[img('lead_point', **BOARD_LEAD, enter='none'), checklist('PROCESS KAIZEN', PROC, [-5, -5, -5, 0.3], [-5, -5, -5, 1.0])],
       caps=['และสามารถวัดผลการปรับปรุง\nได้อย่างชัดเจน']),
  # ---------------- upskill AI ----------------
  dict(kind='scene', accent='upskill', transitionIn='wipe', bg='training_room.jpg', heading=['พัฒนาทักษะ'], sub='ของตนเอง',
       layers=[img('lead_close_think', **CLOSE_L)],
       caps=['นอกจากการปรับปรุงงานแล้ว\nพี่ ๆ ยังต้องพัฒนาทักษะของตนเอง']),
  dict(kind='card', accent='upskill', eyebrow='UPSKILL', heading=['Upskill เรื่องแรก', 'ใช้ AI ในงาน'], hero='hero_ai', note='AI APPLICATION',
       caps=['Upskill เรื่องแรก\nคือทักษะการใช้ AI', 'เพื่อสนับสนุนและเพิ่มประสิทธิภาพ\nการปฏิบัติงาน']),
  dict(kind='scene', accent='upskill', bg='office.jpg', heading=['ไม่ใช่แค่ถามตอบ'], sub='AI ทำได้มากกว่านั้น',
       layers=[img('tablet_ai', 790, 930, 400),
               checklist('ใช้งานทั่วไป', ['ถามตอบ', 'แปลภาษา', 'เขียนข้อความ'], [0.2, 0.7, 1.2], [None, None, None], x=300, y=900, w=480, enter='fade')],
       caps=['โดยไม่หยุดอยู่เพียงการถามตอบ\nหรือการใช้งานทั่วไป']),
  dict(kind='scene', accent='upskill', bg='workbench.jpg', heading=['AI ช่วยวิเคราะห์'], sub='ข้อมูลของเสียหน้างาน',
       layers=[img('lead_tablet', **LEFT1), img('scrap_bin', 800, 1030, 320, at=0.4), bubble('สาเหตุหลักคือ?', 640, 620, 'left', at=1.0)],
       caps=['แต่สามารถนำ AI\nมาช่วยวิเคราะห์ข้อมูล']),
  dict(kind='scene', accent='upskill', bg='office.jpg', heading=['พัฒนาเครื่องมือ'], sub='Dashboard หรือ Web App',
       layers=[img('laptop_dash', 330, 960, 460), img('may_laptop', 820, 1060, 340, at=0.3)],
       caps=['แก้ไขปัญหา พัฒนาเครื่องมือ', 'และปรับปรุงวิธีการทำงานให้ดีขึ้น']),
  dict(kind='scene', accent='upskill', bg='office.jpg', heading=['ตรวจสอบก่อนใช้'], sub='รักษาข้อมูลของบริษัท',
       layers=[img('lead_tablet', **LEFT1), img('magnifier', 790, 880, 300, at=0.4, idle='float'), {'type': 'check', 'x': 870, 'y': 1120, 'size': 130, 'at': 1.4}],
       caps=['พร้อมตรวจสอบความถูกต้อง\nและรักษาข้อมูลของบริษัท']),
  # ---------------- upskill new skill ----------------
  dict(kind='card', accent='upskill', eyebrow='UPSKILL', heading=['Upskill เรื่องที่ 2', 'New Skills'], hero='hero_book', note='ทักษะใหม่ที่ใช้ในงาน',
       caps=['Upskill เรื่องที่ 2 คือการเรียนรู้\nทักษะใหม่ หรือ New Skills', 'ที่เป็นประโยชน์ต่อการทำงานของตนเอง']),
  dict(kind='scene', accent='upskill', bg='training_room.jpg', heading=['ต่อยอด', 'ความสามารถเดิม'], sub='สำหรับพี่ที่มีประสบการณ์สูง',
       layers=[img('lead_close_smile', **CLOSE_L)],
       caps=['สำหรับพี่ ๆ ที่มีความรู้\nและประสบการณ์สูงแล้ว', 'ควรเลือกทักษะที่ต่อยอด\nจากความสามารถเดิม']),
  dict(kind='scene', accent='upskill', bg='training_room.jpg', heading=['อ่าน Drawing', 'สู่ GD&T'],
       layers=[img('drawing_basic', 280, 930, 380), img('drawing_gdt', 790, 930, 420, at=0.8),
               {'type': 'sign', 'lines': ['จาก', 'พื้นฐาน'], 'x': 280, 'y': 1180, 'rotate': -3, 'at': 0.3},
               {'type': 'sign', 'lines': ['สู่', 'ขั้นสูง'], 'x': 790, 'y': 1180, 'rotate': 3, 'at': 1.1}],
       caps=['ไม่ใช่เพียงทักษะพื้นฐาน\nที่ทำได้อยู่แล้ว']),
  dict(kind='scene', accent='upskill', bg='office.jpg', heading=['Excel พื้นฐาน', 'สู่ Power Query'],
       layers=[img('sheet_basic', 280, 930, 380), img('sheet_query', 790, 930, 440, at=0.8),
               {'type': 'sign', 'lines': ['จาก', 'พื้นฐาน'], 'x': 280, 'y': 1180, 'rotate': -3, 'at': 0.3},
               {'type': 'sign', 'lines': ['สู่', 'ขั้นสูง'], 'x': 790, 'y': 1180, 'rotate': 3, 'at': 1.1}],
       caps=['แต่เป็นความรู้หรือความสามารถใหม่\nที่จะช่วยให้เราวิเคราะห์']),
  dict(kind='card', accent='upskill', eyebrow='NEW SKILLS', heading=['ยกระดับ', 'การทำงาน'], note='วิเคราะห์ แก้ปัญหา ได้มากขึ้น',
       layers=[{'type': 'steps', 'x': 540, 'y': 845, 'w': 708, 'h': 591, 'count': 5, 'at': 0.3}],
       caps=['แก้ไขปัญหา\nและยกระดับการทำงานได้มากขึ้น']),
  dict(kind='scene', accent='upskill', bg='training_room.jpg', heading=['เรียนรู้ได้หลายแบบ'], sub='เลือกทางที่เหมาะกับเรา',
       layers=[img('lead_think', **LEFT1), img('books', 790, 1010, 340, at=0.4)],
       caps=['ทักษะใหม่เรียนรู้ได้หลายแบบ']),
  dict(kind='scene', accent='upskill', bg='qc_room.jpg', heading=['พี่เลี้ยง ผู้เชี่ยวชาญ'], sub='หรือศึกษาด้วยตนเอง',
       layers=[img('lead_listen', **PAIR_L), img('fa_explain', **PAIR_R, at=0.2), bubble('ลองแบบนี้ดูนะ', 750, 600, 'left', at=0.8)],
       caps=['ทั้งจากพี่เลี้ยง ผู้เชี่ยวชาญ\nหรือศึกษาด้วยตนเอง']),
  dict(kind='scene', accent='upskill', bg='workbench.jpg', heading=['ใช้กับงานจริง'], sub='ให้เราเก่งขึ้น',
       layers=[img('lead_tablet', **LEFT1), img('online_learn', 790, 960, 400, at=0.3), {'type': 'check', 'x': 900, 'y': 1150, 'size': 120, 'at': 1.6}],
       caps=['สิ่งสำคัญคือนำมาใช้กับงานจริง\nให้เราเก่งขึ้น']),
  # ---------------- mentor ----------------
  dict(kind='scene', accent='lime', transitionIn='wipe', bg='exterior.jpg', heading=['สิ่งที่เพิ่มขึ้น'], sub='สำหรับพี่ L6–L8',
       layers=[img('lead_wave', 540, 1120, 380, enter='fade')],
       caps=['สิ่งที่เพิ่มขึ้นสำหรับพี่ L6–L8']),
  dict(kind='card', accent='lime', eyebrow='MENTOR', heading=['บทบาท', 'พี่เลี้ยง'], hero='hero_team', note='ด้าน Kaizen และ Upskill',
       caps=['คือบทบาทการเป็นพี่เลี้ยง\nด้าน Kaizen และ Upskill']),
  dict(kind='scene', accent='lime', bg='training_room.jpg', heading=['ดูแลน้อง 1–3 คน'], sub='พี่แต่ละคน',
       layers=[img('lead_explain', 240, 1110, 380), img('worker_listen', 600, 1130, 330, at=0.3), img('may_listen', 880, 1140, 300, at=0.6)],
       caps=['โดยพี่แต่ละคน\nจะมีน้องที่ต้องดูแล 1–3 คน']),
  dict(kind='scene', accent='lime', bg='cnc_line.jpg', heading=['ช่วยเลือกหัวข้อ'], sub='ให้คำปรึกษาเรื่อง Kaizen',
       layers=[img('lead_point', **PAIR_L), img('worker_ask', **PAIR_R, at=0.2), bubble('เลือกเรื่องไหนดีครับ?', 740, 600, 'left', at=0.6)],
       caps=['พี่จะช่วยให้คำปรึกษา\nในการเลือกหัวข้อ Kaizen']),
  dict(kind='scene', accent='lime', bg='workbench.jpg', heading=['แนะนำแนวทาง'], sub='ถ่ายทอดความรู้',
       layers=[img('lead_explain', **PAIR_L), img('worker_listen', **PAIR_R), bubble('ลองเริ่มจากจุดนี้', 330, 600, 'right', tone='accent', at=0.7)],
       caps=['แนะนำแนวทางการปรับปรุงงาน\nถ่ายทอดความรู้']),
  dict(kind='scene', accent='lime', bg='office.jpg', heading=['สนับสนุนทักษะใหม่'], sub='เรียนรู้ไปด้วยกัน',
       layers=[img('lead_explain', **PAIR_L), img('may_laptop', **PAIR_R), bubble('ลองใช้ Power Query', 330, 600, 'right', tone='accent', at=0.6)],
       caps=['สนับสนุนการเรียนรู้ทักษะใหม่']),
  dict(kind='scene', accent='lime', bg='meeting_room.jpg', heading=['ติดตามความก้าวหน้า'], sub='ของน้องแต่ละคน',
       layers=[img('lead_clipboard', **BOARD_LEAD), checklist('MENTOR', MENTOR, [-5, -5, -5, 0.2], [-5, -5, -5, 0.8], enter='fade')],
       caps=['และติดตามความก้าวหน้าของน้อง']),
  # ---------------- learner ----------------
  dict(kind='scene', accent='lime', bg='meeting_room.jpg', heading=['ไม่ต้องรู้ทุกเรื่อง'], sub='พี่เลี้ยงก็เรียนรู้ได้',
       layers=[img('lead_close_think', **CLOSE_L), bubble('?', 840, 640, 'left', tone='accent', at=0.8)],
       caps=['การเป็นพี่เลี้ยงไม่ได้หมายความว่า\nเราต้องรู้ทุกเรื่อง']),
  dict(kind='scene', accent='lime', bg='qc_room.jpg', heading=['พี่ก็มีพี่เลี้ยง'], sub='คอยให้คำแนะนำ',
       layers=[img('lead_listen', **PAIR_L), img('fa_explain', **PAIR_R), bubble('ลองมุมนี้ดูนะ', 750, 600, 'left', at=0.7)],
       caps=['พี่ L6 บางคนอาจมีพี่เลี้ยง\nคอยให้คำแนะนำ', 'และสนับสนุนการพัฒนาของตนเองด้วย']),
  dict(kind='card', accent='lime', eyebrow='MENTOR & LEARNER', heading=['ผู้เรียนรู้', 'และผู้ถ่ายทอด'], hero='hero_bulb', note='ได้ในเวลาเดียวกัน',
       caps=['เพราะเราสามารถเป็นทั้งผู้เรียนรู้\nและผู้ถ่ายทอดความรู้', 'ได้ในเวลาเดียวกัน']),
  # ---------------- don't do it for them ----------------
  dict(kind='scene', accent='lime', bg='workbench.jpg', heading=['พี่ไม่ทำแทน'], sub='ให้น้องลงมือเอง',
       layers=[img('lead_explain', **PAIR_L), img('worker_think', **PAIR_R), bubble('ลองคิดดูก่อนนะ', 330, 600, 'right', tone='accent', at=0.7)],
       caps=['บทบาทของพี่เลี้ยง\nไม่ใช่การทำภารกิจแทนน้อง']),
  dict(kind='scene', accent='lime', bg='workbench.jpg', heading=['ทำให้น้องทำได้'], sub='ด้วยตนเอง',
       layers=[img('worker_caliper', 290, 1060, 380),
               checklist('น้องทำได้', ['คิดเป็น', 'วิเคราะห์เป็น', 'ลงมือทำเอง'], [0.3, 1.0, 99], [0.8, 1.5, None], x=740, y=930, w=520, enter='fade')],
       caps=['แต่เป็นการช่วยให้น้อง\nคิดเป็น วิเคราะห์เป็น']),
  dict(kind='scene', accent='lime', bg='workbench.jpg', heading=['ลงมือทำเอง'], sub='น้องเก่งขึ้นจริง',
       layers=[img('worker_caliper', 290, 1060, 380, enter='none'),
               checklist('น้องทำได้', ['คิดเป็น', 'วิเคราะห์เป็น', 'ลงมือทำเอง'], [-5, -5, 0.2], [-5, -5, 0.8], x=740, y=930, w=520)],
       caps=['และลงมือทำได้ด้วยตนเอง']),
  dict(kind='scene', accent='lime', bg='workbench.jpg', heading=['พี่คอยสนับสนุน'], sub='และช่วยตรวจสอบผล',
       layers=[img('lead_clipboard', **PAIR_L), img('worker_happy', **PAIR_R, at=0.3), bubble('ทำได้แล้วครับ!', 760, 600, 'left', tone='accent', at=1.2)],
       caps=['โดยมีพี่คอยให้คำแนะนำ สนับสนุน\nและช่วยตรวจสอบผลการพัฒนา']),
  # ---------------- recap ----------------
  dict(kind='scene', accent='energy', transitionIn='wipe', bg='meeting_room.jpg', heading=['2 Kaizen'], sub='ยกระดับ QCD และ Productivity',
       layers=[img('lead_point', **BOARD_LEAD), checklist('SMART LEADER', MISSION, [0.3, 99, 99], [0.9, None, None], icons=MISSION_ICONS, enter='fade')],
       caps=['สอง Kaizen\nเพื่อลดความสูญเปล่า', 'และยกระดับ QCD\nและ Productivity']),
  dict(kind='scene', accent='upskill', bg='meeting_room.jpg', heading=['2 Upskill'], sub='AI และทักษะใหม่',
       layers=[img('lead_point', **BOARD_LEAD, enter='none'), checklist('SMART LEADER', MISSION, [-5, 0.2, 99], [-5, 0.8, None], icons=MISSION_ICONS)],
       caps=['สอง Upskill เพื่อเพิ่มประสิทธิภาพ\nการทำงานด้วย AI', 'และเรียนรู้ทักษะใหม่']),
  dict(kind='scene', accent='process', progressAccent='process', bg='meeting_room.jpg', heading=['บทบาทพี่เลี้ยง'], sub='ให้น้องเติบโตไปด้วยกัน',
       layers=[img('lead_point', **BOARD_LEAD, enter='none'), checklist('SMART LEADER', MISSION, [-5, -5, 0.2], [-5, -5, 0.8], icons=MISSION_ICONS)],
       caps=['พร้อมกับบทบาทพี่เลี้ยง\nที่ช่วยให้น้องเติบโตไปด้วยกัน']),
  dict(kind='scene', accent='lime', bg='exterior.jpg', heading=['เก่งขึ้น', 'ไปด้วยกัน'], sub='พี่เก่งขึ้น น้องเก่งขึ้น องค์กรเก่งขึ้น',
       layers=[img('lead_wave', 540, 1150, 360, enter='fade'), img('worker_wave', 230, 1180, 320, at=0.4), img('may_wave', 860, 1190, 300, at=0.8)],
       caps=['เพราะเมื่อพี่เก่งขึ้น น้องเก่งขึ้น', 'องค์กรของเราก็จะเก่งขึ้นไปด้วยกัน']),
  dict(kind='outro', accent='lime', bg='exterior.jpg', heading=['APAT', 'SMART LEADER'], sub='เก่งขึ้นไปด้วยกัน',
       layers=[img('worker_wave', 290, 1210, 240, enter='fade', idle='bob'), img('lead_wave', 800, 1200, 260, enter='fade', idle='bob')],
       caps=[]),
]
