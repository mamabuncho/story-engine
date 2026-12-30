# Story Engine — Modular AI Fiction Production System

ระบบผลิตนิยายแบบแยก **"เครื่องยนต์กลาง (`00_engine/`)"** ออกจาก **"ตลับข้อมูลนิยาย (`projects/`)"** ออกแบบมาสำหรับนิยายที่มีตัวละครหลักหลายคน (เช่น ปาร์ตี้ 5 คน) เพื่อแก้ปัญหาหลักของ AI 3 ข้อคือ **ลืมเนื้อเรื่องข้ามตอน, ตัวละครพูดสำนวนเดียวกันหมด, และภาษาติดกลิ่น AI Slop**

> **หมายเหตุสำหรับ AI Agent (เช่น Antigravity / Cursor / Claude / Gemini):**
> เมื่อได้รับคำสั่งให้ทำงานใน Repo นี้ ให้ตรวจสอบบทบาทที่ได้รับมอบหมายใน `00_engine/roles/` ก่อนเสมอ อ่านเฉพาะไฟล์ที่ระบุใน **Context Recipe** ของบทบาทนั้น ห้ามเขียนเนื้อหาข้ามขั้นตอน และยึด `04_final.md` กับไฟล์ใน `02_state/` เป็นความจริงสูงสุด (Single Source of Truth)

---

## 1. ผังโครงสร้างโปรเจกต์ (Repository Architecture)

```text
Story_Engine/
├── README.md                          # คู่มือใช้งานฉบับนี้
├── .gitignore                         # กันไฟล์ขยะและ API Key หลุดขึ้น Git
│
├── 00_engine/                         # [เครื่องยนต์กลาง — ตั้งค่าครั้งเดียว ใช้ซ้ำได้ทุกเรื่อง]
│   ├── roles/                         # System Prompts ประจำ 5 บทบาทในสายพานผลิต
│   │   ├── 01_director.md             # วางโครงฉาก (Beat Sheet) + ล็อก POV + ล็อกความลับ
│   │   ├── 02_table_read.md           # ซ้อมบทโต้ตอบระหว่างตัวละคร (ดึงเคมีและ Subtext)
│   │   ├── 03_drafter.md              # เขียนร่างต้นฉบับนิยายตาม Style Guide
│   │   ├── 04_de_ai_editor.md         # บรรณาธิการเฉือนคำฟุ่มเฟือยและล้างกลิ่น AI
│   │   └── 05_state_updater.md        # อัปเดตสถานะล่าสุดและตารางความลับหลังจบตอน
│   │
│   ├── styles/                        # [ลายเซ็นผู้เขียน — ใช้ข้ามเรื่องตามนามปากกา]
│   │   ├── anti_slop_blacklist.md     # บัญชีดำคำคลิเช่, สำนวนแปลทื่อ และโครงสร้างต้องห้าม
│   │   ├── pen_name_A_style.md        # DNA จังหวะภาษา (นามปากกาทั่วไป)
│   │   ├── pen_name_B_style.md        # DNA จังหวะภาษา (นามปากกาสาย 18+ / อีโรติก)
│   │   └── golden_samples/            # ฉากสั้น 2-3 ย่อหน้าที่ผู้เขียนเกลาเองเป็นต้นแบบ
│   │
│   └── templates/                     # ไฟล์ต้นแบบเปล่าสำหรับก๊อปปี้เวลาขึ้นเรื่องใหม่
│       ├── series_bible_tpl.md
│       ├── character_tpl.md
│       ├── relationships_tpl.md       # (แนะนำให้เก็บต้นฉบับไว้ด้วย)
│       ├── style_override_tpl.md      # (แนะนำให้เก็บต้นฉบับไว้ด้วย)
│       ├── current_state_tpl.md
│       └── knowledge_matrix_tpl.md
│
└── projects/                          # [แยก 1 โฟลเดอร์ ต่อ 1 เรื่อง]
    └── 01_project_slug/               # ตั้งชื่ออังกฤษตัวพิมพ์เล็ก ไม่มีเว้นวรรค
        ├── 01_bible/                  # ข้อมูลถาวร (ไม่ค่อยเปลี่ยนระหว่างเรื่อง)
        │   ├── series_bible.md        # โลก, กฎเหล็ก, ธีม, โครงเรื่องหลัก (Master Arc)
        │   ├── style_override.md      # สวิตช์เลือกนามปากกา + กฎภาษาเฉพาะเรื่องนี้
        │   ├── relationships.md       # ตารางสรรพนามข้ามคู่ + ผังแรงเสียดทาน 10 คู่
        │   └── characters/            # แยก 1 ไฟล์ ต่อ 1 ตัวละคร (กันความจำปนกัน)
        │       ├── c01_name.md
        │       ├── c02_name.md
        │       ├── c03_name.md
        │       ├── c04_name.md
        │       └── c05_name.md
        │
        ├── 02_state/                  # ข้อมูลพลวัต (อัปเดตทุกครั้งหลังจบตอน)
        │   ├── current_state.md       # พิกัดล่าสุด, บาดแผล, ไอเทม, อารมณ์ค้าง, เส้นตาย
        │   ├── knowledge_matrix.md    # ตารางความลับ (S01..) และคำโกหก (L01..)
        │   └── chapter_summaries.md   # สรุปย่อตอนละ 3-5 บรรทัด
        │
        ├── 03_chapters/               # สายพานผลิตรายตอน (1 โฟลเดอร์ = 1 ตอน)
        │   ├── ch_01/
        │   │   ├── 01_beat.md         # ผลลัพธ์จาก Role 01 (Director)
        │   │   ├── 02_table_read.md   # ผลลัพธ์จาก Role 02 (Table Read)
        │   │   ├── 03_draft.md        # ผลลัพธ์จาก Role 03 (Drafter)
        │   │   └── 04_final.md        # ผลลัพธ์จาก Role 04 (De-AI Editor — ต้นฉบับจริง)
        │   └── ch_02/
        │       └── ...
        │
        └── 04_export/                 # ไฟล์รวมเล่มพร้อมจัดหน้าและวางขาย
            ├── manuscript_full.md     # รวมทุก 04_final.md เป็นไฟล์เดียว
            ├── blurb_and_tags.md      # คำโปรยปก, คีย์เวิร์ด, แท็ก, เรตเนื้อหา
            └── release/               # ไฟล์ .epub, .pdf และภาพปก
```

---

## 2. การเตรียมเครื่องยนต์ครั้งแรก (One-Time Setup Checklist)

ทำเพียงครั้งเดียวก่อนเริ่มเรื่องแรก หลังจากนั้นใช้ซ้ำได้ทุกโปรเจกต์:

1. **เช็กไฟล์ใน `00_engine/roles/`** ว่าครบทั้ง 5 ไฟล์ (`01_director.md` ถึง `05_state_updater.md`) และตรวจว่า `01_director.md` กับ `02_table_read.md` มีรายชื่อ `relationships.md` อยู่ในหัวข้อ `Required Inputs` แล้ว
2. **เช็กไฟล์ใน `00_engine/styles/`** ว่ามี `anti_slop_blacklist.md` และ `pen_name_A_style.md` (และสร้าง `pen_name_B_style.md` หากทำสาย 18+)
3. **สร้าง Golden Sample อย่างน้อย 1 ไฟล์** ไว้ใน `00_engine/styles/golden_samples/sample_01.md` โดยนำฉากตัวอย่าง 2–3 ย่อหน้ามา **ปรับแก้คำพูดและจังหวะเว้นวรรคด้วยมือตัวเอง 15–20%** เพื่อให้ AI มีต้นแบบลายเซ็นภาษาที่แท้จริงของคุณ

---

## 3. วิธีขึ้นโปรเจกต์นิยายเรื่องใหม่ (Step-by-Step)

ทุกครั้งที่ต้องการเริ่มเรื่องใหม่ ห้ามแก้ไฟล์ใน `00_engine/` (ยกเว้นตั้งใจอัปเกรดระบบกลาง) ให้ทำตาม 5 ขั้นนี้:

### ขั้นที่ 1: สร้างโฟลเดอร์เรื่องใหม่และก๊อปปี้เทมเพลต
1. สร้างโฟลเดอร์ใหม่ใต้ `projects/` โดยใช้เลขลำดับ + ชื่อภาษาอังกฤษสั้นๆ (เช่น `projects/02_midnight_ledger/`) พร้อมโฟลเดอร์ย่อย `01_bible/characters/`, `02_state/`, `03_chapters/ch_01/`, `04_export/release/`
2. ก๊อปปี้ไฟล์จาก `00_engine/templates/` ไปวางในโฟลเดอร์เรื่องใหม่แล้วตัด `_tpl` ออก:
   - `series_bible_tpl.md` -> `01_bible/series_bible.md`
   - `relationships_tpl.md` -> `01_bible/relationships.md`
   - `style_override_tpl.md` -> `01_bible/style_override.md`
   - `character_tpl.md` -> ก๊อปปี้ 5 ไฟล์เป็น `01_bible/characters/c01_ชื่อ.md` ถึง `c05_ชื่อ.md` *(ถ้าเรื่องใหม่มีตัวละครหลักแค่ 2–3 ตัว ก็สร้างเท่าที่มีจริง)*
   - `current_state_tpl.md` -> `02_state/current_state.md`
   - `knowledge_matrix_tpl.md` -> `02_state/knowledge_matrix.md`
3. สร้างไฟล์ว่าง `02_state/chapter_summaries.md` (ใส่หัวข้อ `# Chapter Summaries`)

### ขั้นที่ 2: กรอกข้อมูลถาวรใน `01_bible/` (เรียงตามลำดับนี้)
1. **`series_bible.md`:** กำหนด Logline, แนวเรื่อง, เรตเนื้อหา, **Hard Rules (ข้อจำกัดของโลกที่ห้ามละเมิด)** และ Master Story Arc คร่าวๆ
2. **`characters/c01..c05`:** ใส่ความขัดแย้งในตัว, Strict Costs (จุดอ่อน/ราคาที่ต้องจ่าย), และที่สำคัญที่สุดคือ **หมวด 4: Voice & Dialogue DNA** (ห้ามให้ตัวละคร 2 ตัวมีคำลงท้ายและจังหวะพูดซ้ำกัน + ใส่ประโยคตัวอย่าง 3 ประโยคต่อตัว)
3. **`relationships.md`:** กรอก **ตารางสรรพนามข้ามคู่** ให้ครบทุกช่อง (กัน AI สลับ กู/มึง กับ ฉัน/นาย กลางเรื่อง) และใส่จุดปะทะหลักของคู่สำคัญ
4. **`style_override.md`:** ระบุไฟล์ `Base Style Guide` และ `Golden Sample` ที่จะใช้, ล็อกกติกา POV (ใครเป็น POV ได้/ใครห้ามเข้าหัว), เพดานคำหยาบ และคำศัพท์เฉพาะโลก

### ขั้นที่ 3: ตั้งค่าจุดเริ่มต้นใน `02_state/` (สถานะก่อนตอนที่ 1 = `ch_00`)
1. **`current_state.md`:** ระบุเลขตอนล่าสุดเป็น `ch_00`, วัน/เวลาและสถานที่เปิดฉากตอนที่ 1, สภาพร่างกาย/ของติดตัวเริ่มต้น และปมเส้นตายแรก
2. **`knowledge_matrix.md`:** กรอกความลับตั้งต้น (`S01`, `S02`...) และคำโกหกที่มีอยู่ก่อนเริ่มเรื่อง (`L01`...) พร้อมติดแท็ก `[รู้จริง]`, `[รู้บางส่วน]`, `[เข้าใจผิด]`, `[สงสัย]`, `[ไม่รู้]` ให้ครบทุกตัวละคร

### ขั้นที่ 4: Commit ฐานข้อมูลเรื่องใหม่ลง Git
```bash
git add projects/02_midnight_ledger/
git commit -m "bible(02_midnight_ledger): initialize series bible, characters, and ch00 state"
git push
```

---

## 4. สายพานผลิตนิยายทีละตอน (5-Step Chapter Pipeline)

> **กฎทองของการป้อนบริบท (Context Discipline):**
> 1. **ห้ามโยนทุกไฟล์ในโปรเจกต์ให้ AI อ่านพร้อมกันในรอบเดียว** ให้หยิบเฉพาะไฟล์ตามตาราง Context Recipe
> 2. **ควรเปิดแชท/Session ใหม่ในแต่ละขั้น โดยเฉพาะขั้นที่ 4 (De-AI Editor)** เพื่อให้บรรณาธิการมองงานด้วยสายตาสดใหม่และกล้าเฉือนคำฟุ่มเฟือย

### ตารางสูตรการหยิบไฟล์ (Context Recipe Quick Reference)

| ขั้นตอน | บทบาท (System Prompt) | ไฟล์ที่ต้องส่งให้ AI อ่านเพิ่ม | ไฟล์ผลลัพธ์ (Save As) |
| :--- | :--- | :--- | :--- |
| **1. วางโครงฉาก** | `00_engine/roles/01_director.md` | `series_bible.md` + `relationships.md` + `current_state.md` + `knowledge_matrix.md` + `chapter_summaries.md` | `ch_XX/01_beat.md` |
| **2. ซ้อมบท** *(เฉพาะฉาก YES)* | `00_engine/roles/02_table_read.md` | `ch_XX/01_beat.md` + `relationships.md` + `knowledge_matrix.md` + ไฟล์ `characters/` เฉพาะตัวที่เข้าฉาก | `ch_XX/02_table_read.md` |
| **3. เขียนร่าง** | `00_engine/roles/03_drafter.md` | `ch_XX/01_beat.md` + `ch_XX/02_table_read.md` + `characters/` (ตัวในฉาก) + `Base Style` + `style_override.md` + `anti_slop_blacklist.md` + `golden_samples/` | `ch_XX/03_draft.md` |
| **4. เฉือนกลิ่น AI** | `00_engine/roles/04_de_ai_editor.md` | `ch_XX/03_draft.md` + `anti_slop_blacklist.md` + `Base Style` + `style_override.md` + `golden_samples/` + `knowledge_matrix.md` | `ch_XX/04_final.md` |
| **5. อัปเดตความจำ** | `00_engine/roles/05_state_updater.md` | `ch_XX/04_final.md` + `current_state.md` + `knowledge_matrix.md` + `chapter_summaries.md` + `series_bible.md` | อัปเดต 3 ไฟล์ใน `02_state/` |

---

### ขั้นตอนการทำงานจริงทีละสเต็ป (พร้อมชุดคำสั่งใช้งาน)

#### Step 1: วางโครงฉาก (Director -> `ch_XX/01_beat.md`)
1. สร้างโฟลเดอร์ `projects/<slug>/03_chapters/ch_XX/` (เช่น `ch_01`)
2. ป้อนไฟล์ตามตารางแถวที่ 1 แล้วสั่ง:
   ```text
   รับบทตาม 00_engine/roles/01_director.md
   ช่วยวาง Beat Sheet สำหรับตอนที่ [XX] ของโปรเจกต์ [slug]
   ทิศทางที่ต้องการในตอนนี้: [ระบุโจทย์สั้นๆ เช่น ต้องการให้กลุ่มทะเลาะกันเรื่องของหายและเปิดปม S01 เล็กน้อย แต่ยังไม่เฉลย]
   ```
3. **จุดตรวจของคนเขียน:** อ่าน `01_beat.md` เพื่อเช็กว่าจังหวะเข้าฉาก-ออกฉากคมไหม, POV ไม่กระโดด, และไม่มีการเฉลยความลับเร็วเกินไป (แก้ที่ Beat Sheet ง่ายกว่าไปรื้อตอนเขียนเสร็จแล้ว) จากนั้นเซฟลง `ch_XX/01_beat.md`

#### Step 2: ซ้อมบทตัวละคร (Table Read -> `ch_XX/02_table_read.md`)
*ข้ามขั้นตอนนี้ได้หากทุกฉากใน `01_beat.md` ติดแท็ก `[NEEDS_TABLE_READ: NO]`*
1. เปิด Session ใหม่ ป้อนไฟล์ตามตารางแถวที่ 2 (**โหลดเฉพาะไฟล์ตัวละครที่อยู่ในฉากนั้น**) แล้วสั่ง:
   ```text
   รับบทตาม 00_engine/roles/02_table_read.md
   ช่วยจำลองซ้อมบทสำหรับฉากที่ติดแท็ก [NEEDS_TABLE_READ: YES] ใน ch_XX/01_beat.md
   คุมสรรพนามตาม relationships.md และห้ามตัวละครหลุดข้อมูลเกิน knowledge_matrix.md เด็ดขาด
   ```
2. **จุดตรวจของคนเขียน:** อ่านดูว่าตัวละครมีเคมีและเถียงกันสมจริงไหม ถ้าประโยคไหนทื่อหรือดูเป็นคนดีเกินไป ให้สั่งซ้อมใหม่เฉพาะฉากนั้นหรือแก้คำพูดเองตรงๆ แล้วเซฟลง `ch_XX/02_table_read.md`

#### Step 3: เขียนร่างต้นฉบับ (Drafter -> `ch_XX/03_draft.md`)
1. เปิด Session ใหม่ ป้อนไฟล์ตามตารางแถวที่ 3 แล้วสั่ง:
   ```text
   รับบทตาม 00_engine/roles/03_drafter.md
   เขียนร่างตอนที่ [XX] ฉบับเต็มตาม ch_XX/01_beat.md โดยถักทอประโยคเด็ดและ Subtext จาก ch_XX/02_table_read.md
   ยึดจังหวะภาษาตาม Style Guide, style_override.md และ golden_samples
   ส่งออกเฉพาะเนื้อหานิยายล้วนๆ
   ```
2. เซฟลง `ch_XX/03_draft.md` *(ยังไม่ต้องเสียเวลาเกลาภาษาเองในขั้นนี้ ให้ปล่อยเป็นหน้าที่ของ Step 4 ก่อน)*

#### Step 4: ผ่าตัดสำนวนและล้างกลิ่น AI (De-AI Editor -> `ch_XX/04_final.md`)
1. **ต้องเปิด Session ใหม่ที่สะอาด (Fresh Context)** ป้อนไฟล์ตามตารางแถวที่ 4 แล้วสั่ง:
   ```text
   รับบทตาม 00_engine/roles/04_de_ai_editor.md
   ทำการผ่าตัด 5 รอบกับไฟล์ ch_XX/03_draft.md เพื่อล้างคำใน anti_slop_blacklist.md ตัดคำฟุ่มเฟือย 15-20% และจูนจังหวะภาษาให้ตรงกับ Golden Sample
   ส่งออกแยกส่วนเนื้อหา 04_final.md และ Editor Audit Report ชัดเจน
   ```
2. **จุดตรวจของคนเขียน (Human Final Polish):**
   - ตรวจเช็ก `Editor Audit Report` ทั้ง 6 ข้อว่าผ่านทั้งหมด
   - อ่านออกเสียงในใจ 1 รอบ แล้ว **เกลาด้วยมือตัวเองอีก 5–10%** ตรงประโยคเด็ดหรือจุดหักมุม เพื่อให้ได้ลายเซ็นมนุษย์แท้ๆ
   - เซฟเฉพาะเนื้อหานิยายล้วนๆ ลง `ch_XX/04_final.md`

#### Step 5: อัปเดตคลังความจำและเช็ก Continuity (State Updater -> `02_state/`)
1. ป้อนไฟล์ตามตารางแถวที่ 5 แล้วสั่ง:
   ```text
   รับบทตาม 00_engine/roles/05_state_updater.md
   อ่าน ch_XX/04_final.md แล้วตรวจ Continuity พร้อมอัปเดต current_state.md, knowledge_matrix.md และสรุปย่อสำหรับต่อท้าย chapter_summaries.md
   ```
2. หาก `Continuity Alert` แจ้งเตือนข้อขัดแย้ง ให้กลับไปแก้ใน `04_final.md` ก่อน
3. นำข้อมูลใหม่ไปวางทับ `current_state.md`, `knowledge_matrix.md` และต่อท้าย `chapter_summaries.md`

#### Step 6: Commit งานจบตอนลง Git (ทำทุกตอน)
Commit ต้นฉบับและ State ไปด้วยกันเสมอ เพื่อให้ย้อนเวลากลับมาได้ทั้งเรื่องและความจำ:
```bash
git add projects/<slug>/03_chapters/ch_XX/ projects/<slug>/02_state/
git commit -m "feat(<slug>/ch_XX): finalize chapter and sync story state"
git push
```

---

## 5. คู่มือปรับระบบสำหรับนิยายแนว 18+ / อีโรติก (18+ Playbook)

โครงสร้าง `Story_Engine` รองรับแนว 18+ ได้เต็มรูปแบบ แต่ต้องปรับจูนเพิ่ม 4 จุดสำคัญทั้งด้านเนื้อหา เครื่องมือ และกติกาแพลตฟอร์มขายจริง:

### 5.1 แยกนามปากกาและ Style Guide ให้ขาด
- ใช้ไฟล์ **`00_engine/styles/pen_name_B_style.md`** เป็นฐานสำหรับงาน 18+ แยกจากนามปากกาทั่วไป (`pen_name_A_style.md`)
- ใน `projects/<slug>/01_bible/style_override.md` ต้องระบุหมวด **Rating & Heat Calibration** ให้ชัด:
  - ระดับความโจ่งแจ้งที่ต้องการ (เช่น 18+ เน้นแรงดึงดูดและสัมผัสแบบมีชั้นเชิง / 20+ Explicit เต็มรูปแบบ)
  - บัญชีคำศัพท์ที่อนุญาตและ **คำต้องห้ามเฉพาะแนว 18+ สไตล์ AI** (เช่น คำเปรียบเทียบแข็งทื่อ, คำเรียกอวัยวะที่หลุดโทนเรื่อง, หรือบทสนทนาซ้ำซากสไตล์แปลภาษาอังกฤษ)

### 5.2 เพิ่มมิเตอร์คุมจังหวะความตึงเครียด (Tension & Intimacy Pacing)
นิยาย 18+ ที่ขายดีและคนอ่านติด ไม่ได้เร่งเข้าฉากอย่างเดียว แต่ชนะกันที่ **จังหวะดึง-ผ่อน (Build-up & Subtext)**:
- ใช้หมวด `Relationship & Tension Shifts` ใน `current_state.md` ระบุระดับความใกล้ชิด (เช่น 1/5 ถึง 5/5) และอุปสรรคที่ขวางไว้ในแต่ละตอน
- ใช้ `02_table_read.md` ซ้อมบทจังหวะหยั่งเชิง ประชด หรือความลับระหว่างตัวละครก่อนเข้าฉากสำคัญ เพื่อไม่ให้ฉาก 18+ ดูโผล่มาลอยๆ ขาดแรงจูงใจ

### 5.3 การรับมือข้อจำกัดตัวกรองของ AI (Hybrid Cloud + Local / Human Workflow)
โมเดล AI บนคลาวด์ทั่วไปมักบล็อกการเขียนฉาก Explicit 18+ โดยตรง ให้แบ่งสายพานในตอนที่มีฉากเรตสูงดังนี้:
1. **ใช้ Cloud AI (หรือ Antigravity)** รัน `01_director.md` (วางโครงฉาก) และ `02_table_read.md` (ซ้อมบทสนทนา/อารมณ์ก่อนเข้าฉาก) ได้ตามปกติ โดยเขียนคำอธิบายฉากเรตสูงใน `01_beat.md` ด้วยภาษาเชิงโครงสร้างอารมณ์ (เช่น `[Scene 3: Intimacy Beat — เปลี่ยนดุลอำนาจระหว่าง C01 กับ C02]`)
2. **ช่วง `03_drafter.md`:**
   - ฉากเนื้อเรื่องทั่วไปและฉากปูอารมณ์ -> ให้ Cloud AI เขียนตามปกติ แล้วใส่ตัวคั่น `[INSERT_EXPLICIT_SCENE_HERE]` ไว้
   - ฉาก Explicit 18+ -> **เขียนด้วยมือตัวเอง** (คุมจังหวะและอารมณ์ได้ดีที่สุด) หรือใช้ **Local LLM** ที่รันบนเครื่องตัวเองช่วยร่างแล้วค่อยเกลาด้วยมือ
3. **นำมาประกอบลง `04_final.md`:** เมื่อประกอบฉากครบแล้ว หากต้องการให้ `05_state_updater.md` บน Cloud AI อัปเดต State โดยไม่ติดตัวกรอง สามารถส่งเฉพาะส่วนเนื้อเรื่องหลัก + สรุปผลลัพธ์เชิงความสัมพันธ์ของฉากนั้น 2–3 บรรทัดให้ตัวอัปเดต State บันทึกแทนได้

### 5.4 เช็กลิสต์กติกาแพลตฟอร์มและเส้นแดงก่อนวางขาย
ตรวจสอบเงื่อนไขเหล่านี้ใน `series_bible.md` ตั้งแต่ก่อนเริ่มเขียน เพื่อไม่ให้โดนลบเล่มหรือแบนบัญชีรับเงิน:
- **เส้นแดงที่ทุกแพลตฟอร์มแบนถาวร:** ห้ามเกี่ยวข้องกับผู้เยาว์ (หรือตัวละครที่รูปลักษณ์คล้ายผู้เยาว์), ห้ามการไม่ยินยอม/ข่มขืน (Non-consent), ห้ามร่วมประเวณีในสายเลือด (Incest) และสัตว์
- **ตลาดไทย (readAwrite / MEB / ธัญวลัย):** คุมหน้าปกให้ไม่โป๊เปลือยโจ่งแจ้ง ติดเรต (18+/20+/25+) ให้ตรงเกณฑ์เว็บ และระวังคำต้องห้ามเฉพาะเว็บหากลงรายตอนก่อนรวมเล่ม
- **ตลาดต่างประเทศ (Amazon KDP / Kobo / DLsite):**
  - **Amazon KDP:** บังคับติ๊กแจ้งความจริงหากเป็น `AI-generated` ห้ามปกปิด และห้ามยิง Amazon Ads
  - **ห้ามใช้ช่องทางที่แบน 18+:** ห้ามลง Gumroad, ห้ามขายตรงผ่าน Stripe/PayPal ส่วนตัว, และห้ามลง pixivFANBOX หากเป็นงานสร้างจาก AI

---

## 6. การรวมเล่มและส่งออก E-book (`04_export/`)

เมื่อเขียนครบทุกตอนและผ่าน `04_final.md` ทั้งหมดแล้ว:
1. **รวมต้นฉบับ:** นำไฟล์ `03_chapters/ch_01/04_final.md` ถึงตอนสุดท้ายมาต่อกันตามลำดับลงใน `04_export/manuscript_full.md` (ตรวจเครื่องหมายคั่นฉาก `---`, ชื่อบท `# บทที่ XX` และความสม่ำเสมอของสัญลักษณ์ให้ตรงกับ `style_override.md`)
2. **ทำข้อมูลหน้าร้าน (`04_export/blurb_and_tags.md`):** เตรียมชื่อเรื่อง, ชื่อรอง, คำโปรยปก (Blurb), คำเตือนเนื้อหา (Content Warnings), หมวดหมู่, แท็ก/คีย์เวิร์ด และสถานะการแจ้ง AI ตามกติกาแต่ละแพลตฟอร์ม
3. **แปลงไฟล์ส่งออกลง `04_export/release/`:**
   - **EPUB:** แนะนำสำหรับนิยายตัวหนังสือล้วนบน Amazon KDP, Kobo, MEB (สามารถใช้ Pandoc หรือ Calibre แปลงจาก `manuscript_full.md` ได้โดยตรง)
   - **PDF:** เหมาะสำหรับ E-book ที่มีภาพประกอบจัดหน้าตายตัว หรือไฟล์ขายบน MEB / DLsite (ตรวจขนาดไฟล์และขอบกระดาษสำหรับอ่านบนมือถือ)

---

## 7. มาตรฐานการ Commit บน Git (Commit Conventions)

ใช้คำนำหน้าต่อไปนี้เพื่อให้ย้อนดูประวัติและทำ `git diff` ตรวจงานง่าย:

| Prefix | ใช้เมื่อไหร่ | ตัวอย่าง |
| :--- | :--- | :--- |
| `chore:` | ตั้งค่าโฟลเดอร์, `.gitignore`, สคริปต์ | `chore: initialize story engine structure` |
| `engine:` | ปรับจูนไฟล์ใน `00_engine/roles/` หรือ `templates/` | `engine: add relationships.md to director inputs` |
| `style:` | อัปเดต Style Guide, Blacklist, Golden Samples | `style: add golden sample 01 for pen name A` |
| `bible:` | สร้างหรือแก้ไขข้อมูลโลก/ตัวละครใน `01_bible/` | `bible(01_slug): lock character voice DNA for c01-c05` |
| `feat:` | ปิดงานแต่ละตอนพร้อมซิงก์ `02_state/` | `feat(01_slug/ch_01): finalize chapter and sync state` |
| `fix:` | แก้ Continuity ย้อนหลังหรือเกลาสำนวนเพิ่ม | `fix(01_slug/ch_02): fix pronoun mismatch between c01 and c03` |
| `release:` | รวมเล่มใน `04_export/` พร้อมอัปโหลดขาย | `release(01_slug): compile v1.0 manuscript and blurb` |

*(เคล็ดลับ: หากอยากลองแยกเส้นเรื่องเป็น 2 ทางเพื่อดูว่าทางไหนสนุกกว่า ให้แตก Git Branch เช่น `git checkout -b exp/ch05-alt-ending` ก่อนรันสายพาน ถ้าไม่ชอบแค่สลับกลับ `main` ได้ทันที)*

---

## 8. ตารางแก้ปัญหาด่วน (Troubleshooting)

| อาการที่พบในต้นฉบับ | สาเหตุหลัก | จุดที่ต้องเข้าไปแก้ |
| :--- | :--- | :--- |
| ตัวละคร 5 คนพูดน้ำเสียงเหมือนกันหมด | ข้าม Table Read หรือ `Voice DNA` กว้างเกินไป | เติมคำลงท้าย + ประโยคตัวอย่าง 3 ประโยคใน `characters/cXX.md` และตารางสรรพนามใน `relationships.md` |
| ตัวละครเผลอรู้ความลับที่ยังไม่ควรรู้ | ไม่ได้แนบ `knowledge_matrix.md` หรือไม่ได้อัปเดตตอนก่อน | ตรวจแท็กใน `02_state/knowledge_matrix.md` และย้ำข้อจำกัดใน `01_beat.md` |
| ภาษาอ่านแล้วติดกลิ่น AI / จบฉากเชยๆ | รัน Drafter กับ Editor ในแชทเดียวกัน หรือยังไม่มี Golden Sample | เปิด Session ใหม่รัน `04_de_ai_editor.md` แยกขาด และเพิ่มฉากเกลาเองลง `golden_samples/` |
| เนื้อเรื่องเดินช้า คุยกันวนอยู่กับที่ | Table Read ยาวเกิน Beat หรือเข้าฉากเร็วเกินไป | คุม `Entry Point` / `Exit Point (Hard Cut)` ใน `01_beat.md` ให้แน่นขึ้นก่อนส่งเขียนร่าง |
| ลืมแผล ลืมไอเทม หรือสลับเวลาข้ามตอน | ข้าม Step 5 หรือแก้ `04_final.md` ทีหลังแล้วลืมซิงก์ State | รัน `05_state_updater.md` ซ้ำโดยยึด `04_final.md` ล่าสุดเป็นตัวตั้งเสมอ |
