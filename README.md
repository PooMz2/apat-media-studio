# apat-media-studio: ชุดอุปกรณ์ทำคลิป APAT สไตล์ v3

repo นี้มีทุกอย่างที่ต้องใช้ทำคลิปอบรม APAT ให้ออกมาหน้าตาและน้ำเสียงเหมือนชุด v3 ที่ทีมงานอนุมัติแล้ว ใช้คู่กับชุดคำสั่ง [apat-media](https://github.com/PooMz2/apat-media)

> **ลิขสิทธิ์ของ APAT** repo นี้เปิดเป็น public ให้ดาวน์โหลดได้ แต่โลโก้ ตัวละคร และบทอบรมเป็นของ APAT ห้ามนำไปใช้ที่อื่นโดยไม่ได้รับอนุญาต

## ข้างในมีอะไร

| โฟลเดอร์ | สิ่งที่อยู่ข้างใน |
|---|---|
| `video/public/assets/char_v3/` | ตัวละคร 4 คน ได้แก่ นนท์ พี่ต้น พี่ฟ้า และเมย์ มีครบ 11 ท่า ทุกระดับหมวกที่ใช้อยู่ ทั้งปากขยับ กะพริบตา เดิน และหันตัว |
| `video/public/assets/bg/` | ฉากหลังที่วาดในสไตล์เดียวกัน ได้แก่ ไลน์ CNC โต๊ะช่าง ห้อง QC ห้องอบรม สำนักงาน ห้องประชุม และหน้าโรงงาน |
| `video/public/assets/{growth,kaizen,leader,upskill}/` | ของประกอบฉาก |
| `video/public/assets/brand/`, `assets/brand/` | โลโก้บริษัทของจริง |
| `video/public/fonts/` | ฟอนต์ Kanit ใช้ได้โดยไม่ต้องต่ออินเทอร์เน็ต |
| `video/public/audio/v3/` | เสียงพากย์ของคลิป 5 เรื่องที่อนุมัติแล้ว สร้างคลิปเดิมซ้ำได้โดยไม่เสียค่าเสียง |
| `audio_v3/music/` | เพลงประกอบ |
| `video/src/` | ระบบสร้างคลิป (Remotion) ซึ่งกำหนดการจัดฉาก กล้อง การขยับ และความดังเพลงตามสไตล์ v3 |
| `tools/` | เครื่องมือทำเสียง วาดและประกอบท่าทาง ตรวจงาน สร้างคลิป และส่งไฟล์ |
| `assets/*.json` | ระดับตัวละครแต่ละเรื่อง (`cast_v3.json`) รายชื่อคลิป (`clips_v3.json`) คำอ่านชื่อเฉพาะ (`pronounce.json`) และเสียงประจำตัวละคร (`voices.json`) |
| `scripts_v3/` | บทของคลิป 5 เรื่องไว้ใช้เป็นตัวอย่าง และกฎการเขียนบทกับการจัดฉาก (`BRIEF.md`, `LIVELY_BRIEF.md`, `EAR_BRIEF.md`, `STAGE_BRIEF.md`) |
| `docs/STYLE.md` | **สไตล์คลิปทั้งหมดสรุปไว้ที่นี่** |
| `docs/manual/` | คู่มือทำคลิปสำหรับทีม (PDF) |

ไม่มีในนี้:
- รหัส key ทุกชนิด
- ไฟล์คลิปที่สร้างเสร็จแล้ว
- ไฟล์ของชุด V2
- ภาพดิบก่อนตัดพื้นหลัง

## ติดตั้ง

วิธีปกติคือติดตั้งชุดคำสั่ง [apat-media](https://github.com/PooMz2/apat-media) แล้วพิมพ์ `/setup-apat-media` ถ้าเครื่องยังไม่มีชุดอุปกรณ์ setup จะดาวน์โหลด repo นี้และติดตั้งโปรแกรมที่ต้องใช้ให้

ถ้าจะติดตั้งเอง ใช้ได้ทั้ง Windows และ Linux โดยเครื่องต้องมี git, Python 3.11 ขึ้นไป, Node.js 20 ขึ้นไป และ Google Chrome บน Windows ให้พิมพ์คำสั่งใน Git Bash

```bash
git clone https://github.com/PooMz2/apat-media-studio.git ~/Documents/KAIZEN
cd ~/Documents/KAIZEN
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt          # Linux
py -3 -m venv .venv && .venv/Scripts/pip install -r requirements.txt        # Windows
cd video && npm ci
```

เรียก Python ของโปรเจกต์ผ่าน `tools/py` เสมอ เช่น `tools/py tools/check_v3.py` คำสั่งนี้เลือก Python ที่ถูกตัวให้เองทั้งบน Windows และ Linux

จากนั้นทำต่อให้ครบ:
- สร้างไฟล์ `.env` แล้วใส่ `ELEVENLABS_API_KEY=...` เอง (ใช้ทำเสียงพากย์)
- ล็อกอิน Codex ด้วยบัญชี ChatGPT ด้วยคำสั่ง `codex login` (ใช้วาดภาพ)

## ที่มาของไฟล์และการอัปเดต

- **ต้นฉบับ:** ไฟล์ในนี้ส่งออกจากโปรเจกต์ KAIZEN บนเครื่องทำคลิปหลัก ด้วยคำสั่ง `tools/publish_studio.sh`
- **อัปเดตเครื่องอื่น:** เครื่องอื่นรับรุ่นใหม่ได้ด้วย `git pull`
- **ถ้าแก้หรือเพิ่มบนเครื่องอื่น:** เช่น วาดท่าใหม่หรือทำคลิปเรื่องใหม่ ให้ commit แล้วแจ้งเจ้าของเครื่องหลัก เพื่อให้ไฟล์ทุกเครื่องตรงกัน
