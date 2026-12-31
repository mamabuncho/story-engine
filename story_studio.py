# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fastapi>=0.115.0",
#   "uvicorn>=0.32.0",
#   "pydantic>=2.10.0",
# ]
# ///
"""
Story Studio v3 — Local Web App for Story Engine
Features:
  - Step 1-6 Wizard with [จำเป็น]/[เสริม] badges and (?) Help Modals
  - Beginner Guide & Searchable Glossary Tab
  - 2 Built-in Demo Projects (demo_01_glass_vault + demo_02_velvet_clause 18+)
  - Chapters Pipeline Manager, 5-Role Antigravity Prompt Generator & Manuscript Exporter
  - Dynamic Characters (1-12) with auto re-indexing & Voice DNA collision check
  - State Protection Lock, Orphan File Sync, Engine Styles Editor & Antigravity Handoff

Run with:
    uv run story_studio-v3.py
Options:
    uv run story_studio-v3.py --root . --port 8765 --no-browser
"""

import argparse
import json
import re
import shutil
import threading
import time
import webbrowser
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Built-in default template for pen_name_B_style.md (18+ / Mature Style Guide)
# ---------------------------------------------------------------------------
DEFAULT_PEN_NAME_B_STYLE = """# Style Guide: Pen Name B (Mature Romance / High-Tension Drama DNA)

ไฟล์นี้คือมาตรฐานภาษาและจังหวะการเล่าเรื่องสำหรับนามปากกาสาย **18+ / โรแมนติก-ดราม่าความสัมพันธ์เข้มข้น**
ใช้ต่อยอดจากกฎพื้นฐานใน `pen_name_A_style.md` และ `anti_slop_blacklist.md` (ห้ามละเมิดกฎละประธาน, ตัด Filter Words และห้ามประโยคสรุปท้ายฉาก)

---

## 1. หลักการแกนกลาง (Core Intimacy & Tension Philosophy)
1. **พลวัตอำนาจและอารมณ์นำทาง (Power Dynamics > Choreography):**
   - ฉากอารมณ์เข้มข้นที่น่าจดจำชนะกันที่ **"ใครกำลังคุมเกม ใครกำลังเสียอาการ และความลับหรือแรงต้านไหนที่เพิ่งแตกออก"**
   - ตัวละครต้องยังเป็นคนเดิมตามไฟล์ `characters/cXX.md` ห้ามเปลี่ยนตัวละครปากร้ายหรือเย็นชาให้กลายเป็นคนพูดหวานเลี่ยนกลางฉากเด็ดขาด
2. **จังหวะดึง-ผ่อน (Build-up -> Threshold -> Peak -> Aftermath):**
   - ใช้พื้นที่อย่างน้อย 50% ของฉากไปกับการปูแรงดึงดูด การยับยั้งชั่งใจ และ Subtext ก่อนข้ามเส้น
   - ห้ามข้ามจากบทสนทนาปกติไปสู่จุดเปลี่ยนทางอารมณ์ภายใน 2 ย่อหน้า (No Rush)
   - หลังจุดเปลี่ยน (Aftermath) ต้องมีผลกระทบต่อความสัมพันธ์หรือปมในเรื่องเสมอ (เช่น ความเงียบที่เปลี่ยนไป, ข้อตกลงใหม่, หรือรอยร้าวที่ชัดขึ้น)
3. **ประสาทสัมผัสแบบเจาะจง (Micro-Sensory Anchors):**
   - เน้นรายละเอียดที่คนอ่านนึกภาพตามได้จริง: **อุณหภูมิผิว, แรงกดของนิ้วมือ, จังหวะลมหายใจที่สะดุด, เสียงผ้าเสียดสี, กลิ่นเฉพาะตัว, ระยะห่างระหว่างตัวละคร** แทนคำนามธรรมลอยๆ

---

## 2. ระดับอุณหภูมิและโทนภาษา (Heat Calibration Tiers)
*(เลือกและระบุทับใน `projects/<slug>/01_bible/style_override.md`)*

| ระดับ | โทนการเล่าเรื่อง | แนวทางการเลือกคำศัพท์ |
| :--- | :--- | :--- |
| **Tier 1: 18+ Sensual & Tension** | เน้นแรงดึงดูด การสัมผัส จังหวะหายใจ และ Subtext ตัดฉากตรงเส้นแบ่งอารมณ์ | ภาษาพูดร่วมสมัย ละเมียดแต่ไม่เชย ไม่ลงรายละเอียดทางกายภาพตรงตัว |
| **Tier 2: 20+ Intense Drama (อารมณ์นำ)** | บรรยายฉากใกล้ชิดเข้มข้นโดยใช้อารมณ์และปฏิกิริยาของตัวละคร POV นำทาง | ใช้ภาษาตรงไปตรงมาที่เข้ากับระดับภาษาของเรื่อง เลี่ยงทั้งสำนวนน้ำเน่ายุคเก่าและศัพท์วิชาการแข็งทื่อ |
| **Tier 3: 25+ Raw & Unfiltered** | ดิบ ตรง เข้มข้น จังหวะกระชับ เน้นแรงปะทะทางอารมณ์และบทพูดตามนิสัยจริง | อนุญาตคำหยาบ/บทพูดตรงไปตรงมาเฉพาะที่ตรงกับ `Voice DNA` และตารางสรรพนามใน `relationships.md` |

---

## 3. บัญชีดำเฉพาะสายโรแมนติก-ดราม่า 18+ (Anti-Cliché Blacklist)
นอกเหนือจาก `anti_slop_blacklist.md` ห้ามใช้โครงสร้างและคำซ้ำซากต่อไปนี้:
- **ห้ามสำนวนเปรียบเปรยน้ำเน่าหรือเชยยุคเก่า** (เช่น เปรียบเทียบอารมณ์กับเปลวไฟ/พายุซ้ำซาก, ทำนบความอดกลั้นพังทลายลงอย่างสิ้นเชิง, สติสัมปชัญญะขาดผึง)
- **ห้ามสำนวนแปลทื่อจากภาษาอังกฤษ** (เช่น "ราวกับบทสวด", "ตีตราความเป็นเจ้าของ", "คลื่นความสุขซัดสาดจนขาวโพลน", "ไฟฟ้าสถิตแล่นพล่านไปทั่วร่าง")
- **ห้ามศัพท์การแพทย์แข็งทื่อ** ในบทบรรยายอารมณ์ เว้นแต่ตัวละครสายวิชาการพูดเชิงประชด
- **ห้ามวนลูปกิริยาเดิมซ้ำเกิน 3 รอบ:** ให้สลับด้วยบทสนทนาขาดห้วง การเปลี่ยนระยะห่าง หรือรายละเอียดวัตถุในฉาก

---

## 4. กฎบทสนทนาในฉากตึงเครียด/ใกล้ชิด
- **ประโยคสั้นและขาดห้วง:** ตัวละครในสถานการณ์ตึงเครียดไม่พูดประโยคความซ้อนยาวๆ ให้หั่นจังหวะด้วย `...` หรือขึ้นบรรทัดใหม่เฉพาะจุดจำเป็น
- **คุมสรรพนามตาม `relationships.md` เป๊ะๆ:** หากปกติตัวละครเรียกกันว่า `กู/มึง` หรือ `คุณ/ผม` ห้ามเปลี่ยนสรรพนามเองโดยไม่มีเหตุผลทางอารมณ์
- **บทสนทนาต้องมี Subtext:** ประโยคที่ทรงพลังที่สุดคือประโยคที่โยงกลับไปที่ความขัดแย้ง ปมในใจ หรือข้อตกลงระหว่างสองคนนั้น

---

## 5. กติกาโหมด Hybrid Cloud/Local (Scene Handoff Marker)
เมื่อโปรเจกต์เปิดใช้งานโหมด **Hybrid Marker** ใน `style_override.md`:
1. **`01_director.md`:** วางโครงสร้างฉากสำคัญด้วยภาษาเชิงอารมณ์และดุลอำนาจ (เช่น `Intimacy Beat: C01 เสียการควบคุมเป็นครั้งแรก`)
2. **`03_drafter.md` (ฝั่ง Cloud AI):** เขียนฉากปูอารมณ์ (Build-up) ให้ตึงถึงขีดสุดตรงจุดข้ามเส้น (Threshold) จากนั้นวางตัวคั่นนี้ไว้บนบรรทัดเดี่ยว:
   ```text
   [INSERT_EXPLICIT_SCENE_HERE: ระบุสั้นๆ ว่าจบลงที่อารมณ์/ผลลัพธ์ไหน และดุลอำนาจเปลี่ยนยังไง]
   ```
   แล้วข้ามไปเขียนฉาก **Aftermath** ต่อให้จบ Hard Cut เพื่อให้ผู้เขียนหรือ Local LLM เติมช่วงแกนกลางได้โดยโทนภาษาไม่สะดุด

---

## 6. กติกาความปลอดภัยและแพลตฟอร์ม (Platform Compliance Guard)
- ตัวละครทุกตัวที่เกี่ยวข้องกับเนื้อหา 18+ ต้องเป็นผู้ใหญ่ที่บรรลุนิติภาวะชัดเจนและยินยอมทุกกรณี (Consenting Adults Only)
- ตรวจสอบข้อจำกัดคำศัพท์ เรตเนื้อหา และภาพปกของแพลตฟอร์มเป้าหมาย (readAwrite, MEB, ธัญวลัย, Amazon KDP, Kobo, DLsite) ตามที่ล็อกไว้ใน `series_bible.md` เสมอ""".strip() + "\n"

KNOWLEDGE_TAGS = [
    "[ไม่รู้]",
    "[รู้จริง]",
    "[รู้บางส่วน]",
    "[เข้าใจผิด]",
    "[สงสัย]",
]

ADULT_PLATFORMS_DEFAULT = [
    "readAwrite",
    "MEB",
    "ธัญวลัย",
    "Amazon KDP",
    "Kobo",
    "DLsite",
    "Patreon",
]


# ---------------------------------------------------------------------------
# Path Resolution & Safe File I/O
# ---------------------------------------------------------------------------
def resolve_repo_root(cli_root: str | None = None) -> Path:
    if cli_root:
        return Path(cli_root).expanduser().resolve()
    cwd = Path.cwd().resolve()
    if (cwd / "00_engine").exists() or (cwd / "projects").exists():
        return cwd
    script_dir = Path(__file__).resolve().parent
    if (script_dir / "00_engine").exists() or (script_dir / "projects").exists():
        return script_dir
    return cwd


REPO_ROOT: Path = resolve_repo_root()


def safe_slug(value: str, fallback: str = "item") -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip().lower()).strip("_")
    return cleaned or fallback


def ensure_within(base: Path, target: Path) -> Path:
    resolved_base = base.resolve()
    resolved_target = target.resolve()
    try:
        resolved_target.relative_to(resolved_base)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid path outside allowed directory") from exc
    return resolved_target


def write_utf8_lf(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.endswith("\n"):
        normalized += "\n"
    path.write_text(normalized, encoding="utf-8", newline="\n")


def read_text_safe(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Pydantic v2 Data Models
# ---------------------------------------------------------------------------
class FactionItem(BaseModel):
    name: str = ""
    goal: str = ""
    resources: str = ""
    weakness: str = ""


class BibleSection(BaseModel):
    genre: str = ""
    rating: str = "15+"
    content_boundaries: str = ""
    chapter_plan: str = "20 ตอนจบ, ตอนละประมาณ 2,500–3,500 คำ"
    logline: str = ""
    central_conflict: str = ""
    theme: str = ""
    atmosphere: str = ""
    setting_era: str = ""
    base_location: str = ""
    hard_rules: list[str] = Field(default_factory=lambda: ["", ""])
    factions: list[FactionItem] = Field(default_factory=lambda: [FactionItem()])
    arc_inciting: str = ""
    arc_act1: str = ""
    arc_midpoint: str = ""
    arc_all_is_lost: str = ""
    arc_climax: str = ""
    canon_locks: list[str] = Field(default_factory=lambda: [""])
    adult_platforms: list[str] = Field(default_factory=list)
    adult_red_lines_ack: bool = True


class LexiconItem(BaseModel):
    term: str = ""
    meaning: str = ""
    users: str = "ทุกคน"


class StyleSection(BaseModel):
    base_style_file: str = "00_engine/styles/pen_name_A_style.md"
    blacklist_file: str = "00_engine/styles/anti_slop_blacklist.md"
    golden_samples: list[str] = Field(default_factory=list)
    pov_mode: str = "Close Third-Person แบบสลับ POV ได้เฉพาะตอนเปลี่ยนฉาก (No Head-Hopping)"
    allowed_pov_ids: list[str] = Field(default_factory=list)
    locked_out_pov_ids: list[str] = Field(default_factory=list)
    profanity_ceiling: str = "กลาง (ภาษาพูดร่วมสมัย สบถได้ตามนิสัยตัวละคร)"
    narrative_dialogue_ratio: str = "50 : 50"
    target_word_count: str = "2,500–3,200 คำไทย (3–4 ฉากต่อตอน)"
    heat_level: str = "ทั่วไป / 15+"
    heat_guidelines: str = ""
    adult_allowed_vocab: str = ""
    adult_banned_vocab: str = ""
    hybrid_explicit_marker: bool = True
    lexicon: list[LexiconItem] = Field(default_factory=list)
    immersion_breakers: list[str] = Field(default_factory=list)
    fmt_thoughts: str = "เขียนผสานในบทบรรยายโดยไม่ใส่เครื่องหมายคำพูด (Free Indirect Speech)"
    fmt_messages: str = "ใส่ในวงเล็บเหลี่ยม [ข้อความ] หรือใช้ Blockquote >"
    fmt_flashback: str = "คั่นด้วยเส้น --- และระบุเวลาเปิดฉากชัดเจน ไม่ใช้ตัวเอียงทั้งย่อหน้า"
    project_blacklist: list[str] = Field(default_factory=list)
    intentional_exceptions: list[str] = Field(default_factory=list)


class CharacterItem(BaseModel):
    code: str = "C01"
    file_slug: str = "char1"
    name: str = ""
    nickname: str = ""
    age_appearance: str = ""
    party_role: str = ""
    internal_contradiction: str = ""
    want: str = ""
    need: str = ""
    fatal_flaw: str = ""
    hard_line: str = ""
    skills: str = ""
    strict_costs: str = ""
    pronouns_default: str = ""
    speech_cadence: str = ""
    speech_tics: str = ""
    never_says: str = ""
    subtext_angry: str = ""
    subtext_lying: str = ""
    subtext_caring: str = ""
    voice_sample_normal: str = ""
    voice_sample_conflict: str = ""
    voice_sample_sarcastic: str = ""
    secret_refs: str = ""
    views_on_others: dict[str, str] = Field(default_factory=dict)


class PairItem(BaseModel):
    char_a: str = ""
    char_b: str = ""
    status: str = ""
    core_friction: str = ""
    leverage: str = ""
    interaction_style: str = ""


class ExternalTieItem(BaseModel):
    char_code: str = ""
    npc_or_faction: str = ""
    relation: str = ""
    who_knows: str = ""


class RelationshipsSection(BaseModel):
    official_leader: str = ""
    defacto_authority: str = ""
    emotional_glue: str = ""
    friction_catalyst: str = ""
    unspoken_rule: str = ""
    pronoun_matrix: dict[str, dict[str, str]] = Field(default_factory=dict)
    pairs: list[PairItem] = Field(default_factory=list)
    side_risky: list[str] = Field(default_factory=list)
    side_cautious: list[str] = Field(default_factory=list)
    swing_vote: str = ""
    swing_condition: str = ""
    biggest_fault_line: str = ""
    external_ties: list[ExternalTieItem] = Field(default_factory=list)


class PartyStatusItem(BaseModel):
    location: str = ""
    physical: str = "ปกติ"
    mental: str = ""
    items: str = ""


class TensionShiftItem(BaseModel):
    pair_label: str = ""
    intimacy_level: str = "1/5"
    note: str = ""


class SecretItem(BaseModel):
    id: str = "S01"
    truth: str = ""
    statuses: dict[str, str] = Field(default_factory=dict)
    reader_status: str = "[ไม่รู้]"
    blast_radius: str = ""


class LieItem(BaseModel):
    id: str = "L01"
    liar: str = ""
    targets: str = ""
    cover_story: str = ""
    weak_point: str = ""


class StateSection(BaseModel):
    last_chapter: str = "ch_00 (ก่อนเริ่มเรื่อง)"
    in_story_time: str = ""
    current_location: str = ""
    immediate_objective: str = ""
    party_status: dict[str, PartyStatusItem] = Field(default_factory=dict)
    urgent_clock: str = ""
    active_threads: list[str] = Field(default_factory=lambda: [""])
    tension_shifts: list[TensionShiftItem] = Field(default_factory=list)
    next_hook_immediate: str = ""
    next_hook_remember: str = ""
    secrets: list[SecretItem] = Field(default_factory=lambda: [SecretItem(id="S01")])
    lies: list[LieItem] = Field(default_factory=list)
    resolved_secrets: list[str] = Field(default_factory=list)


class ProjectData(BaseModel):
    slug: str
    title: str = ""
    mode_18plus: bool = False
    updated_at: str = ""
    bible: BibleSection = Field(default_factory=BibleSection)
    style: StyleSection = Field(default_factory=StyleSection)
    characters: list[CharacterItem] = Field(default_factory=list)
    relationships: RelationshipsSection = Field(default_factory=RelationshipsSection)
    state: StateSection = Field(default_factory=StateSection)


class CreateProjectRequest(BaseModel):
    slug: str
    title: str = ""
    mode_18plus: bool = False
    character_count: int = Field(default=5, ge=1, le=12)


class CreateDemoRequest(BaseModel):
    kind: str = "standard"
    overwrite: bool = False


class ChapterFileSaveRequest(BaseModel):
    rel_path: str
    content: str


class CompileRequest(BaseModel):
    data: ProjectData
    compile_bible: bool = True
    compile_state: bool = True
    force_overwrite_state: bool = False
    clean_orphans: bool = True


class EngineFileSaveRequest(BaseModel):
    rel_path: str
    content: str


class CreateGoldenSampleRequest(BaseModel):
    filename: str
    title: str = ""
    pen_name_style: str = "pen_name_A_style.md"


# ---------------------------------------------------------------------------
# Built-in Standard Demo Project (demo_01_glass_vault)
# ---------------------------------------------------------------------------
def build_demo_standard() -> ProjectData:
    golden_dir = REPO_ROOT / "00_engine/styles/golden_samples"
    samples = (
        [f"00_engine/styles/golden_samples/{p.name}" for p in sorted(golden_dir.glob("*.md"))[:1]]
        if golden_dir.exists()
        else []
    )
    return ProjectData(
        slug="demo_01_glass_vault",
        title="[DEMO โหมดปกติ] ห้องนิรภัยกระจก (The Glass Vault)",
        mode_18plus=False,
        updated_at=datetime.now().isoformat(timespec="seconds"),
        bible=BibleSection(
            genre="สืบสวน-โจรกรรม / ไซไฟร่วมสมัย (Heist Thriller)",
            rating="15+",
            content_boundaries="เน้นชิงไหวชิงพริบและแรงกดดันในทีม ไม่มีเนื้อหา 18+ หรือความรุนแรงเกินขอบเขต",
            chapter_plan="12 ตอนจบ, ตอนละ 2,500–3,000 คำ",
            logline="ทีมเก็บกู้ข้อมูลนอกระบบ 4 คนรับงานเจาะเซิร์ฟเวอร์ห้องนิรภัยใต้น้ำของบริษัทประกันยักษ์ใหญ่ภายใน 48 ชั่วโมง ก่อนหลักฐานปลอมจะส่งพวกเขาทุกคนเข้าคุกแทนผู้ว่าจ้าง",
            central_conflict="ต้องร่วมมือกันเจาะระบบให้ทันเวลา ทั้งที่รู้ดีว่ามี 1 คนในทีมแอบรับเงินจากฝั่งผู้ว่าจ้างให้ทำลายหลักฐานจริงทิ้ง",
            theme="ความไว้ใจมีราคาเท่าไหร่ เมื่อทุกคนต่างถือมีดซ่อนไว้ข้างหลัง",
            atmosphere="ฝนตกชื้นทั้งคืน แสงไฟนีออนสีขาวซีดในห้องเช่าแคบ กลิ่นกาแฟดำค้างคืนกับเสียงพัดลมเซิร์ฟเวอร์หึ่งตลอดเวลา",
            setting_era="กรุงเทพฯ ยุคอนาคตใกล้ (ปี 2032) ที่ข้อมูลชีวมิติถูกผูกกับระบบประกันสุขภาพ",
            base_location="โกดังซ่อมเครื่องใช้ไฟฟ้าเก่าชั้น 2 ย่านคลองเตย ไฟตกบ่อยและมีประตูออกทางเดียว",
            hard_rules=[
                "กุญแจชีวมิติของห้องนิรภัยต้องใช้การยืนยันพร้อมกัน 2 จุดในระยะไม่เกิน 15 วินาที (ห้ามแฮ็กจากระยะไกลคนเดียวเด็ดขาด)",
                "ทุกครั้งที่เจาะเข้าเครือข่าย 'กระจก' จะทิ้งร่องรอยความร้อนบนชิปของสายเจาะระบบ หากต่อนานเกิน 4 นาทีเครื่องจะช็อตและตัดสัญญาณทั้งทีม",
                "ห้ามใช้ปืนจริงในเขตท่าเรือชั้นในเพราะเซ็นเซอร์เสียงจะล็อกประตูน้ำทั้งหมดภายใน 30 วินาที",
            ],
            factions=[
                FactionItem(
                    name="บริษัทประกัน ออโรรา (Aurora Insure)",
                    goal="เก็บกวาดหลักฐานการปฏิเสธเคลมผู้ป่วยเรื้อรังก่อนการตรวจสอบรัฐ",
                    resources="คุมกล้องวงจรปิดท่าเรือ, ทีม รปภ. เอกชน และฐานข้อมูลประวัติของทั้ง 4 คน",
                    weakness="ระบบสำรองไฟหลักอยู่ชั้นใต้ดินที่น้ำซึม ต้องสลับวงจรทุกเที่ยงคืนเป็นเวลา 90 วินาที",
                ),
            ],
            arc_inciting="คินรับซองงานจากนายหน้าปริศนา แต่ฝ้ายตรวจเจอว่าไฟล์สัญญาแนบมามีมัลแวร์บันทึกหน้าจอที่เปิดโปงตัวตนของทั้งทีมไปแล้ว",
            arc_act1="ทั้ง 4 คนต้องจำใจเดินหน้าแผนปล้นข้อมูลเพื่อเอาหลักฐานมาต่อรองชีวิตตัวเอง ขณะเดียวกันความระแวงเริ่มก่อตัวเมื่อพบว่าซีลเคสอุปกรณ์ถูกกรีดเปิด",
            arc_midpoint="เมื่อเจาะเข้าห้องนิรภัยได้สำเร็จ พวกเขาพบว่า 'หลักฐาน' ไม่ใช่ไฟล์บัญชี แต่เป็นรายชื่อผู้ป่วยที่รวมชื่อน้องสาวของปูนไว้ด้วย และมินรู้เรื่องนี้มาตั้งแต่ต้น",
            arc_all_is_lost="ระบบตัดไฟพลาด มินหายตัวไปพร้อมไดรฟ์สำรอง ส่วนทีมที่เหลือถูกขังในโถงทางเดินที่กำลังปล่อยแก๊สสลบ",
            arc_climax="คินยอมทิ้งเงินค่าจ้างทั้งหมดเพื่อใช้แผนสำรองของฝ้ายปล่อยข้อมูลสู่สาธารณะสดๆ แลกกับการบีบให้บริษัทต้องเปิดประตูฉุกเฉิน",
            canon_locks=[
                "ห้ามทำให้ระบบแฮ็กดูเหมือนเวทมนตร์ ทุกการเจาะต้องมีอุปกรณ์จับต้องได้และมีเวลานับถอยหลัง",
                "คินเคยติดคุก 2 ปีจากความผิดพลาดของตัวเองในอดีต และยังใส่เฝือกอ่อนที่ข้อมือซ้าย",
            ],
        ),
        style=StyleSection(
            base_style_file="00_engine/styles/pen_name_A_style.md",
            blacklist_file="00_engine/styles/anti_slop_blacklist.md",
            golden_samples=samples,
            pov_mode="Close Third-Person สลับ POV ได้เฉพาะตอนเปลี่ยนฉาก (เน้น C01 คิน และ C02 ฝ้าย เป็นหลัก)",
            allowed_pov_ids=["C01", "C02", "C03"],
            locked_out_pov_ids=["C04"],
            profanity_ceiling="สูงปานกลาง (ใช้ กู/มึง ได้ในคู่ที่สนิทกัน แต่ C04 พูดสุภาพเชือดเฉือนเสมอ)",
            narrative_dialogue_ratio="45 : 55 (เน้นบทสนทนาเชือดเฉือนและจังหวะ Action Beat)",
            target_word_count="2,500–3,000 คำไทย (3 ฉากต่อตอน)",
            heat_level="ทั่วไป / 15+",
            heat_guidelines="เน้นความตึงเครียดทางจิตวิทยาและการปะทะคารม ฉากต่อสู้สั้น ดิบ จบในไม่กี่กระบวนท่า",
            lexicon=[
                LexiconItem(term="กระจก (The Glass)", meaning="ชื่อเรียกเครือข่ายห้องนิรภัยข้อมูลของ Aurora", users="ทุกคน"),
                LexiconItem(term="ชิปไหม้", meaning="อาการที่เครื่องเจาะระบบร้อนจัดจนต้องดึงสายทิ้งทันที", users="C02, C03"),
            ],
            immersion_breakers=["ห้ามใช้คำว่า 'พลังเวท' หรือสำนวนกำลังภายใน", "ห้ามให้ตัวละครอธิบายโค้ดคอมพิวเตอร์ยาวเกิน 2 บรรทัด"],
            project_blacklist=["สายตาคมกริบดุจเหยี่ยว", "เสียงคีย์บอร์ดดังรัวเป็นจังหวะดนตรี"],
            intentional_exceptions=["อนุญาตให้ C04 มิน ใช้ภาษาสุภาพเป็นทางการในบทพูดเพื่อตัดกับความดิบของอีก 3 คน"],
        ),
        characters=[
            CharacterItem(
                code="C01",
                file_slug="kin",
                name="คิน",
                nickname="เฮียคิน",
                age_appearance="34 ปี ผอมเกร็ง ข้อมือซ้ายพันผ้ายืดสีดำ มีรอยถากจางๆ ตรงคิ้วขวา",
                party_role="หัวหน้าแผนและตัวเจรจา (Mastermind)",
                internal_contradiction="พูดเสมอว่าทุกคนทำงานเพื่อเงินและทิ้งกันได้ทุกเมื่อ แต่สุดท้ายยอมเอาตัวเองไปบังหน้าให้ลูกทีม",
                want="เก็บเงินก้อนสุดท้ายให้ครบ 3 ล้านบาทแล้วล้างมือเลิกวงการ",
                need="ยอมรับว่าตัวเองไม่ได้อยู่ตัวคนเดียวอีกต่อไป และกล้าไว้ใจคนอื่นอีกครั้ง",
                fatal_flaw="ชอบเก็บข้อมูลสำคัญไว้คนเดียวเพราะคิดว่าแบกความเสี่ยงแทนคนอื่นอยู่",
                hard_line="ไม่ยอมขายเพื่อนร่วมทีมให้ตำรวจเด็ดขาด ไม่ว่าจะได้เงินเท่าไหร่",
                skills="อ่านภาษากายคน, วางแผนหลบกล้องและเวลา, เจรจาต่อรองใต้แรงกดดัน",
                strict_costs="ข้อมือซ้ายแรงตก จับของหนักหรือสู้ระยะประชิดนานเกิน 30 วินาทีไม่ได้",
                pronouns_default="กู/มึง กับคนสนิท, ผม/คุณ กับมิน",
                speech_cadence="ประโยคสั้น กระชับ ตัดบทเก่ง ชอบตั้งคำถามย้อนกลับ",
                speech_tics="วะ, เหรอ, จบนะ",
                never_says="ห้ามพูดปลอบใจซึ้งๆ ห้ามขอโทษตรงๆ และห้ามใช้คำว่า 'สู้ๆ นะทุกคน'",
                subtext_angry="เงียบลงครึ่งจังหวะ แล้วเริ่มเคาะนิ้วกับโต๊ะหรือยิ้มแห้งๆ ถามเรื่องตัวเลข",
                subtext_lying="จ้องตาอีกฝ่ายนิ่งเกินปกติแล้วโยนคำถามกลับเพื่อเปลี่ยนโฟกัส",
                subtext_caring="ด่าว่าทำงานชุ่ย แล้วโยนของกินหรือยาให้โดยไม่มองหน้า",
                voice_sample_normal="เหลือเวลาอีกยี่สิบชั่วโมง จะเถียงกันตรงนี้หรือจะลงไปดูหน้างาน",
                voice_sample_conflict="ถ้ากูจะหักหลังมึง กูไม่มานั่งรอให้มึงถือมีดจ่อคออยู่ตรงนี้หรอกวะ",
                voice_sample_sarcastic="แผนสวยดี แต่ลืมคิดไปอย่างเดียว... ว่าพวกเรายังอยากมีชีวิตรอดตอนออกไหม",
                secret_refs="S01 (สงสัยว่าซีลเคสถูกเปิด)",
                views_on_others={
                    "C02": "เก่งสุดในทีมแต่ใจร้อนและไม่ไว้ใจใครง่ายๆ",
                    "C03": "ไว้ใจได้มากสุด แต่ห่วงเรื่องน้องสาวจนอาจเสียแผน",
                    "C04": "อันตรายสุด พูดสุภาพแต่ไม่เคยเปิดไพ่หมดมือ",
                },
            ),
            CharacterItem(
                code="C02",
                file_slug="fai",
                name="ฝ้าย",
                nickname="ฝ้าย",
                age_appearance="26 ปี ผมสั้นประบ่ามัดลวกๆ เหน็บมีดพับเซรามิกไว้ที่ขอบกางเกง ใส่เสื้อฮู้ดสีเทาหม่น",
                party_role="สายเจาะระบบและแกะรอยดิจิทัล (Hacker)",
                internal_contradiction="ทำตัวเหมือนไม่แคร์ชีวิตใครและปากร้ายใส่ทุกคน แต่แอบเขียนสคริปต์สำรองช่วยชีวิตทีมไว้เงียบๆ",
                want="ได้ค่าจ้างแล้วหนีไปตั้งตัวที่ต่างจังหวัด ห่างจากคดีเก่าของตัวเอง",
                need="หยุดมองว่าทุกความสัมพันธ์คือผลประโยชน์ชั่วคราว",
                fatal_flaw="ระแวงเกินเหตุจนมักลงมือแอบตรวจค้นของเพื่อนร่วมทีมก่อนถาม",
                hard_line="ไม่ยอมให้ข้อมูลผู้บริสุทธิ์ถูกใช้ทำร้ายเด็กหรือคนป่วย",
                skills="เจาะเครือข่ายปิด, แกะรอยมัลแวร์, ประกอบอุปกรณ์รบกวนสัญญาณ",
                strict_costs="ต้องต่อสายตรงใกล้จุดเป้าหมายและมีเวลาจำกัด 4 นาทีก่อนชิปไหม้; แพ้ควันและที่แคบมืดสนิท",
                pronouns_default="กู/มึง กับคิน, ฉัน/นาย กับปูน, ฉัน/คุณ กับมิน",
                speech_cadence="พูดเร็ว แทรกศัพท์เทคนิคสั้นๆ ชอบพูดประชดตัดหน้า",
                speech_tics="ปะ, ดิ, ซากอะไร",
                never_says="ห้ามพูดคะ/ขา ห้ามแสดงความอ่อนแอตรงๆ ห้ามพูดคำสุภาพฟุ่มเฟือย",
                subtext_angry="ไถหน้าจอมือถือหรือกระแทกคีย์บอร์ดแรงขึ้นแล้วตอบแบบกวนประสาท",
                subtext_lying="ก้มหน้าเช็กสายไฟหรืออุปกรณ์ ไม่เงยหน้าสบตา",
                subtext_caring="บ่นว่าอีกฝ่ายโง่แล้วรีบแก้ปัญหาให้โดยไม่รอคำขอบคุณ",
                voice_sample_normal="ไฟร์วอลล์มันไม่ได้หนาขนาดนั้น ที่หนาคือความช้าของพวกมึงนี่แหละ",
                voice_sample_conflict="อย่ามาทำเสียงเข้มใส่กู คิน มึงเองก็ไม่ได้เล่าทุกอย่างเหมือนกันปะ",
                voice_sample_sarcastic="อ๋อ เชื่อใจกันจังเลยนะ งั้นคราวหน้ามึงถือเคสไปส่งเองดิ",
                secret_refs="S01 (แอบกรีดซีลเคสอุปกรณ์เพื่อสแกนเครื่องดักฟังเอง)",
                views_on_others={
                    "C01": "หัวแหลมแต่ชอบอมข้อมูล น่าหมั่นไส้แต่พึ่งพาได้ตอนฉุกเฉิน",
                    "C03": "คนดีเกินไปสำหรับงานนี้ กลัวจะซวยเพราะใจอ่อน",
                    "C04": "ไม่เชื่อแม้แต่คำสวัสดีของหมอนี่",
                },
            ),
            CharacterItem(
                code="C03",
                file_slug="poon",
                name="ปูน",
                nickname="ช่างปูน",
                age_appearance="31 ปี ไหล่กว้าง มือเปื้อนคราบน้ำมันเครื่องจางๆ ใส่แจ็กเก็ตยีนส์เก่า",
                party_role="ช่างภาคสนามและคนคุมทางหนี (Hardware & Extraction)",
                internal_contradiction="ดูเป็นคนใจเย็นและเป็นกาวเชื่อมทีม แต่ถ้าเรื่องแตะถึงน้องสาวจะกลายเป็นคนมุทะลุที่สุด",
                want="หาเงินจ่ายค่ารักษาพยาบาลเร่งด่วนให้น้องสาว",
                need="รู้ว่าตัวเองไม่ต้องแบกรับความผิดของโลกไว้คนเดียว",
                fatal_flaw="ใจอ่อนและยอมเสียเปรียบเพื่อไม่ให้ทีมทะเลาะกัน จนบางครั้งไม่กล้าขัดคำสั่งที่ผิด",
                hard_line="ห้ามทำให้เจ้าหน้าที่ชั้นผู้น้อยหรือคนไม่เกี่ยวข้องบาดเจ็บหนัก",
                skills="ตัดวงจรไฟฟ้า, ขับรถหลบหนี, งัดแงะประตูนิรภัยเชิงกล",
                strict_costs="ต้องใช้อุปกรณ์หนัก เคลื่อนตัวช้ากว่าคนอื่น และแพ้ทางเวลาโดนจี้จุดเรื่องครอบครัว",
                pronouns_default="ผม/พี่ กับคิน, ผม/คุณ กับมิน, เรา/เธอ กับฝ้าย",
                speech_cadence="พูดช้า นุ่ม ตรงไปตรงมา ชอบสรุปทางเลือกที่ทำได้จริง",
                speech_tics="ครับ, นะ, เอาไงดี",
                never_says="ห้ามพูดจาดูถูกคนอื่น ห้ามสบถหยาบคายใส่เพื่อนร่วมทีม",
                subtext_angry="หยุดยิ้ม เก็บเครื่องมือลงกล่องช้าๆ แล้วเงียบไปเลย",
                subtext_lying="ลูบท้ายทอยแล้วเปลี่ยนเรื่องไปถามเรื่องอุปกรณ์หรือเวลา",
                subtext_caring="ชงกาแฟร้อนมาวางให้เงียบๆ หรือเช็กอุปกรณ์ให้ทุกคนก่อนออกงาน",
                voice_sample_normal="ถ้าตัดไฟตอนเที่ยงคืน เรามีเวลาเก้าสิบวินาทีพอดีครับ ไม่ขาดไม่เกิน",
                voice_sample_conflict="พี่คิน ฝ้าย หยุดเถียงกันก่อนได้ไหมครับ ถ้าไม่ตกลงกันตอนนี้พรุ่งนี้พังแน่",
                voice_sample_sarcastic="ผมก็แค่ช่างไฟนะครับ ถ้าแผนมันเกินมือผมก็คงต้องบอกตรงๆ",
                secret_refs="S02 (ยังไม่รู้ว่าชื่อน้องสาวอยู่ในไฟล์เป้าหมาย)",
                views_on_others={
                    "C01": "เคารพในฐานะคนพาเข้าวงการ แม้หลังๆ จะดูปิดบังเยอะขึ้น",
                    "C02": "ปากร้ายแต่จริงใจกว่าที่แสดงออก",
                    "C04": "รู้สึกอึดอัดทุกครั้งที่อยู่ใกล้ เหมือนโดนประเมินราคาตลอดเวลา",
                },
            ),
            CharacterItem(
                code="C04",
                file_slug="min",
                name="มิน",
                nickname="คุณมิน",
                age_appearance="38 ปี ใส่เสื้อเชิ้ตสีเข้มรีดเรียบกริบ แว่นไร้กรอบ ไม่มีเหงื่อแม้ในโกดังร้อน",
                party_role="นายหน้าข่าวกรองและคนถือทุน (Fixer / Broker)",
                internal_contradiction="แสดงตัวเป็นแค่นายหน้าคนกลางที่ไร้ความรู้สึก แต่จริงๆ กำลังใช้ทีมนี้ล้างแค้นผู้บริหาร Aurora ที่หักหลังตัวเอง",
                want="ได้ไดรฟ์ข้อมูลจริงจากห้องนิรภัยมาใช้ต่อรองยึดอำนาจคืน",
                need="ยอมรับว่าตัวเองกำลังทำลายชีวิตคนอื่นเหมือนที่เคยโดนทำ",
                fatal_flaw="ประเมินค่าความผูกพันของมนุษย์ต่ำเกินไป คิดว่าเงินซื้อได้ทุกการตัดสินใจ",
                hard_line="ไม่ลงมือทำร้ายใครด้วยมือตัวเอง (แต่ปล่อยให้คนอื่นซวยแทนได้)",
                skills="แผนผังตึก, บัตรผ่านปลอม, ข้อมูลวงในบริษัท Aurora",
                strict_costs="สู้ไม่เป็นเลย หากถูกต้อนจนมุมต้องพึ่งการต่อรองหรือใช้คนอื่นเป็นโล่",
                pronouns_default="ผม/คุณ กับทุกคน (สุภาพแต่เย็นชา)",
                speech_cadence="ประโยคยาวเรียบร้อย ใช้คำทางการนิดๆ เว้นจังหวะเหมือนกำลังอ่านสัญญา",
                speech_tics="นะครับ, พอดีเลย, ตามตกลง",
                never_says="ห้ามใช้คำหยาบ ห้ามตะโกนโวยวาย ห้ามยอมรับว่าตัวเองพลาด",
                subtext_angry="ขยับแว่นขึ้นเล็กน้อยแล้วยิ้มสุภาพพร้อมลดข้อเสนอทางการเงินลง",
                subtext_lying="พูดความจริงครึ่งเดียวด้วยน้ำเสียงนิ่งเรียบและยกตัวเลขมาอ้าง",
                subtext_caring="ไม่แสดงออกตรงๆ อย่างมากแค่เตือนความเสี่ยงในเชิง 'ปกป้องการลงทุน'",
                voice_sample_normal="ตามตกลงนะครับ ผมจ่ายครึ่งหนึ่งก่อนเข้าตึก ส่วนที่เหลือขึ้นอยู่กับสภาพไฟล์",
                voice_sample_conflict="คุณฝ้ายครับ ผมว่าเราคุยเรื่องเนื้องานดีกว่าเรื่องความรู้สึกส่วนตัวนะครับ",
                voice_sample_sarcastic="น่าชื่นชมนะครับ ที่คุณยังกังวลเรื่องศีลธรรมในอาชีพนี้",
                secret_refs="S02 (รู้จริงทั้งหมดและจงใจเลือกปูนเข้าทีม)",
                views_on_others={
                    "C01": "หมากตัวสำคัญที่ฉลาดพอจะทำงานยากได้ แต่ต้องคุมให้อยู่ในกรอบ",
                    "C02": "ตัวแปรที่คุมยากสุด ต้องจับตาดูเป็นพิเศษ",
                    "C03": "จุดอ่อนของทีมที่ใช้บีบให้ทุกคนยอมเดินหน้าต่อได้",
                },
            ),
        ],
        relationships=RelationshipsSection(
            official_leader="C01",
            defacto_authority="C04",
            emotional_glue="C03",
            friction_catalyst="C02",
            unspoken_rule="ห้ามถามชื่อจริงและที่อยู่บ้านของกันและกัน แบ่งเงิน 4 ส่วนเท่ากันแต่คินเป็นคนตรวจยอด",
            pronoun_matrix={
                "C01": {"C02": "กู/มึง (ฝ้าย)", "C03": "กู/มึง (ปูน)", "C04": "ผม/คุณ (คุณมิน)"},
                "C02": {"C01": "กู/มึง (คิน)", "C03": "ฉัน/นาย (ปูน)", "C04": "ฉัน/คุณ (คุณมิน)"},
                "C03": {"C01": "ผม/พี่ (พี่คิน)", "C02": "เรา/เธอ (ฝ้าย)", "C04": "ผม/คุณ (คุณมิน)"},
                "C04": {"C01": "ผม/คุณ (คุณคิน)", "C02": "ผม/คุณ (คุณฝ้าย)", "C03": "ผม/คุณ (คุณปูน)"},
            },
            pairs=[
                PairItem(
                    char_a="C01", char_b="C02", status="3/5 ระแวงแต่เข้าขาเวลาหน้างาน",
                    core_friction="คินชอบกั๊กข้อมูล ฝ้ายเลยแอบเช็กของคินลับหลัง",
                    leverage="ต่างคนต่างรู้คดีเก่าของอีกฝ่าย และขาดทักษะกันไม่ได้",
                    interaction_style="จิกกัดกันห้วนๆ แต่รับมุกกันไวเวลาเจอวิกฤต",
                ),
                PairItem(
                    char_a="C01", char_b="C04", status="2/5 ผลประโยชน์ล้วนๆ",
                    core_friction="แย่งสิทธิ์การสั่งการทีมและไม่เชื่อเจตนาที่แท้จริงของกันและกัน",
                    leverage="มินถือเงินและบัตรผ่าน ส่วนคินคุมลูกทีมอีก 2 คน",
                    interaction_style="คุยสุภาพเชือดเฉือน หยั่งเชิงกันทุกประโยค",
                ),
                PairItem(
                    char_a="C03", char_b="C04", status="2/5 อึดอัดและไม่ไว้ใจ",
                    core_friction="ปูนรู้สึกว่ามินมองคนเป็นเครื่องมือใช้แล้วทิ้ง",
                    leverage="มินแอบกุมความจริงเรื่องรายชื่อน้องสาวปูนไว้เป็นไพ่ตาย",
                    interaction_style="ปูนถามตรงๆ แต่มินเลี่ยงตอบด้วยคำพูดเชิงธุรกิจ",
                ),
            ],
            side_risky=["C01", "C04"],
            side_cautious=["C02", "C03"],
            swing_vote="C02",
            swing_condition="จะย้ายมาฝั่งลุยทันทีถ้ามั่นใจว่ามีทางหนีสำรองและไม่โดนมินหลอกใช้",
            biggest_fault_line="หากปูนรู้ว่ามินจงใจดึงเขาเข้างานนี้เพราะเรื่องน้องสาว และคินรู้ว่ามินกั๊กข้อมูลเรื่องผู้ว่าจ้าง",
            external_ties=[
                ExternalTieItem(char_code="C04", npc_or_faction="อดีตผู้บริหาร Aurora", relation="เคยเป็นมือขวาแต่ถูกหักหลัง", who_knows="ไม่มีใครในทีมรู้ (S02)"),
            ],
        ),
        state=StateSection(
            last_chapter="ch_00 (ก่อนเริ่มเรื่อง)",
            in_story_time="วันที่ 1 — 22:15 น. ฝนตกหนัก",
            current_location="ชั้น 2 โกดังคลองเตย ทุกคนมารวมตัวตรวจอุปกรณ์ก่อนเริ่มแผนพรุ่งนี้",
            immediate_objective="ตรวจเคสอุปกรณ์ที่มินส่งมาและสรุปเส้นทางเข้าตึกก่อนเที่ยงคืน",
            party_status={
                "C01": PartyStatusItem(location="โต๊ะกลางโกดัง", physical="ข้อมือซ้ายปวดตึงเล็กน้อย", mental="ระแวงรอยกรีดบนซีลเคส", items="แผนผังตึกกระดาษ, นาฬิกาจับเวลา"),
                "C02": PartyStatusItem(location="มุมโต๊ะคอมพ์", physical="ปกติ (อดนอน)", mental="หงุดหงิด เตรียมรับมือถ้าคินจับได้", items="มีดพับเซรามิก, โน้ตบุ๊กเจาะระบบ"),
                "C03": PartyStatusItem(location="หน้าต่างฝั่งซอย", physical="ปกติ", mental="กังวลค่ารักษาน้องสาว", items="กล่องเครื่องมือตัดวงจร, กุญแจรถตู้"),
                "C04": PartyStatusItem(location="กำลังขึ้นบันไดมาถึงหน้าประตู", physical="ปกติ", mental="นิ่ง คุมเกม", items="ซองเงินมัดจำ, บัตรผ่านปลอม 3 ใบ"),
            },
            urgent_clock="เหลือเวลา 25 ชั่วโมง 45 นาที ก่อนรอบสลับไฟสำรองเที่ยงคืนวันพรุ่งนี้ (พลาดรอบนี้ต้องรออีก 1 เดือน)",
            active_threads=[
                "ซีลสีแดงบนเคสอุปกรณ์ถูกกรีดขาดเป็นแนวตรง — คินกำลังจะจี้ถามฝ้าย",
                "มัลแวร์บันทึกหน้าจอในไฟล์สัญญาของมินที่ฝ้ายเพิ่งเจอเมื่อชั่วโมงก่อน",
            ],
            tension_shifts=[],
            next_hook_immediate="เปิดฉากตอนที่ 1 ตรงจังหวะที่คินเลื่อนเคสอะลูมิเนียมที่มีรอยกรีดไปตรงหน้าฝ้าย ก่อนมินจะเดินเข้ามาในห้อง",
            next_hook_remember="ห้ามลืมว่าข้อมือซ้ายคินเจ็บอยู่ และ C04 มิน ห้ามถูกใช้เป็น POV",
            secrets=[
                SecretItem(
                    id="S01",
                    truth="ฝ้ายเป็นคนแอบใช้มีดเซรามิกกรีดซีลเคสอุปกรณ์ก่อนเวลานัด และเจอเครื่องติดตามขนาดจิ๋วซ่อนอยู่ในโฟมกันกระแทก",
                    statuses={"C01": "[สงสัย]", "C02": "[รู้จริง]", "C03": "[ไม่รู้]", "C04": "[ไม่รู้]"},
                    reader_status="[รู้บางส่วน]",
                    blast_radius="ถ้าฝ้ายเฉลยต่อหน้ามิน มินจะรู้ว่าแผนดักฟังแตกแล้วและอาจยกเลิกเงินมัดจำ",
                ),
                SecretItem(
                    id="S02",
                    truth="รายชื่อผู้ป่วยที่ถูก Aurora ลบสิทธิ์เคลมในห้องนิรภัยมีชื่อน้องสาวของปูนอยู่ด้วย และมินจงใจเลือกปูนเข้าทีมเพราะเรื่องนี้",
                    statuses={"C01": "[ไม่รู้]", "C02": "[ไม่รู้]", "C03": "[ไม่รู้]", "C04": "[รู้จริง]"},
                    reader_status="[ไม่รู้]",
                    blast_radius="ปูนจะระเบิดอารมณ์และอาจยอมพังแผนทั้งหมดเพื่อแลกไฟล์นั้น",
                ),
            ],
            lies=[
                LieItem(
                    id="L01",
                    liar="C02 (ฝ้าย)",
                    targets="C01 (คิน), C03 (ปูน)",
                    cover_story="อ้างว่าคนส่งของทำเคสกระแทกจนซีลฉีกเองระหว่างขนย้าย",
                    weak_point="รอยตัดเรียบตรงเกินกว่าจะเป็นรอยฉีก และใบมีดเซรามิกเหน็บอยู่ที่เอวฝ้าย",
                ),
            ],
            resolved_secrets=[],
        ),
    )



def build_demo_adult() -> ProjectData:
    golden_dir = REPO_ROOT / "00_engine/styles/golden_samples"
    samples = (
        [f"00_engine/styles/golden_samples/{p.name}" for p in sorted(golden_dir.glob("*.md"))[:1]]
        if golden_dir.exists()
        else []
    )
    return ProjectData(
        slug="demo_02_velvet_clause",
        title="[DEMO โหมด 18+] สัญญาใต้เงากำมะหยี่ (The Velvet Clause)",
        mode_18plus=True,
        updated_at=datetime.now().isoformat(timespec="seconds"),
        bible=BibleSection(
            genre="โรแมนติก-ดราม่าเข้มข้น / เกมอำนาจและถ่านไฟเก่า (Mature Romance Thriller)",
            rating="20+",
            content_boundaries="ตัวละครทุกตัวอายุ 30–36 ปี ยินยอมทุกกรณี (Consenting Adults) เน้นแรงดึงดูด ดุลอำนาจ และ Subtext",
            chapter_plan="15 ตอนจบ, ตอนละ 2,500–3,200 คำ",
            logline="เจ้าของแกลเลอรีศิลปะที่กำลังจะถูกยึดทรัพย์ต้องยอมเปิดห้องเก็บงานลับให้ผู้ตรวจประเมินจากฝั่งเจ้าหนี้เข้าตรวจตลอด 7 คืน โดยไม่รู้ว่าผู้ตรวจคนนั้นคืออดีตคนรักที่เขาเคยเดินหนีทิ้งไว้กลางงานประมูลเมื่อสามปีก่อน",
            central_conflict="นนท์ต้องประคองแกลเลอรีและซ่อนความลับเรื่องภาพชิ้นเอกที่ถูกสลับออก ขณะที่ลินใช้สิทธิ์ผู้ตรวจประเมินไล่ต้อนทั้งเรื่องบัญชีและแรงดึงดูดเก่าที่ทั้งคู่ยังไม่เคยจบกันจริง",
            theme="เมื่อความปรารถนากลายเป็นแต้มต่อ ใครกันแน่ที่เป็นคนถือสัญญาเหนืออีกฝ่าย?",
            atmosphere="แกลเลอรีปิดไฟหลังสามทุ่ม แสงสปอตไลต์สีอุ่นส่องกระทบเฟรมผ้าใบ กลิ่นสีน้ำมันผสมไวน์แดง และฝนกระทบกระจกบานใหญ่",
            setting_era="กรุงเทพฯ ปัจจุบัน ย่านเจริญกรุง–สาทร แวดวงนักสะสมศิลปะและกองทุนเอกชน",
            base_location="แกลเลอรี 'Vesper' ตึกเก่า 3 ชั้น ชั้นบนเป็นห้องสตูดิโอพักส่วนตัวและห้องเก็บภาพคุมความชื้นที่ล็อกด้วยคีย์การ์ด",
            hard_rules=[
                "สัญญาประนอมหนี้มีเวลาตรวจสอบ 7 วันเต็ม หากนนท์ปิดบังเอกสารหรือผิดเงื่อนไข กองทุนมีสิทธิ์ยึดทรัพย์ทันทีในเช้าวันที่ 8",
                "ลินต้องส่งรายงานประเมินจริงให้บอร์ดทุกคืนวันศุกร์ หากบิดเบือนตัวเลขโดยไม่มีหลักฐาน เธอจะถูกถอดใบอนุญาตวิชาชีพทันที",
                "ทุกการใกล้ชิดและการข้ามเส้นต้องมีแรงจูงใจจากเกมอำนาจในฉาก และต้องส่งผลเปลี่ยนดุลความสัมพันธ์ในวันถัดไปเสมอ",
            ],
            factions=[
                FactionItem(
                    name="กองทุนเอกชน เมอริเดียน (Meridian Capital)",
                    goal="บีบยึดตึกแกลเลอรีและคอลเลกชันหายากในราคาต่ำกว่าตลาด",
                    resources="ถือสัญญากู้ยืมและอำนาจแต่งตั้งผู้ตรวจประเมิน",
                    weakness="ไม่รู้ว่าก้องแอบเจรจาลับเพื่อฮุบภาพชิ้นเอกไปขายต่อเอง",
                ),
            ],
            arc_inciting="คืนแรกของการตรวจบัญชี ลินเดินเข้ามาในฐานะตัวแทนเจ้าหนี้และสั่งเปิดห้องเก็บภาพส่วนตัวทันทีหลังร้านปิด",
            arc_act1="การตรวจงาน 3 คืนแรกกลายเป็นเกมหยั่งเชิงที่ระยะห่างแคบลงเรื่อยๆ ลินจับพิรุธเอกสารได้แต่ยังไม่ส่งรายงาน แลกกับการให้นนท์อยู่ร่วมตรวจงานตัวต่อตัวทุกคืน",
            arc_midpoint="คืนที่ 4 ความตึงเครียดเรื่องอดีตปะทุจนทั้งคู่ข้ามเส้น แต่เช้าวันถัดมาก้องโผล่มาพร้อมหลักฐานภาพจำลองเพื่อบีบให้นนท์ยอมขายตึก",
            arc_all_is_lost="ลินเข้าใจผิดว่านนท์ยอมใกล้ชิดเธอเพื่อหลอกถ่วงเวลารายงานประเมิน เธอจึงเตรียมส่งรายงานสั่งยึดทรัพย์ในคืนที่ 6",
            arc_climax="นนท์เปิดความจริงเรื่องการถูกบีบขายภาพเมื่อสามปีก่อน และยอมสละสิทธิ์ตึกเก่าเพื่อกันลินออกจากกับดักของก้อง ก่อนเริ่มต้นใหม่ในฐานะคนที่เท่าเทียมกัน",
            canon_locks=[
                "ตัวละครทุกตัวอายุ 30–36 ปี บรรลุนิติภาวะชัดเจน",
                "ห้ามเปลี่ยนลินให้กลายเป็นคนอ่อนแอยอมตามนนท์ง่ายๆ เธอต้องคุมเกมได้สูสีตลอดเรื่อง",
            ],
            adult_platforms=["readAwrite", "MEB", "Kobo"],
            adult_red_lines_ack=True,
        ),
        style=StyleSection(
            base_style_file="00_engine/styles/pen_name_B_style.md",
            blacklist_file="00_engine/styles/anti_slop_blacklist.md",
            golden_samples=samples,
            pov_mode="Close Third-Person สลับ POV ระหว่าง C01 นนท์ กับ C02 ลิน ข้ามฉากเท่านั้น (ห้ามสลับกลางฉาก)",
            allowed_pov_ids=["C01", "C02"],
            locked_out_pov_ids=["C03"],
            profanity_ceiling="ต่ำ–กลาง (สุภาพเชือดเฉือนในเวลางาน ดิบตรงขึ้นเมื่ออยู่สองคน)",
            narrative_dialogue_ratio="55 : 45 (เน้นบรรยากาศ ประสาทสัมผัส และจังหวะหยุดหายใจ)",
            target_word_count="2,500–3,200 คำไทย (3 ฉากต่อตอน)",
            heat_level="20+ Intense Drama อารมณ์นำ (Tier 2)",
            heat_guidelines="ใช้พื้นที่อย่างน้อย 50% ปูแรงดึงดูดและเกมอำนาจ (Build-up) เน้นอุณหภูมิผิว แรงกด จังหวะลมหายใจ และบทพูดขาดห้วง หลังจุดเปลี่ยนต้องมี Aftermath ที่เปลี่ยนความสัมพันธ์",
            adult_allowed_vocab="คำพูดร่วมสมัยตรงไปตรงมา เน้นรายละเอียดสัมผัสจริง (อุณหภูมิผิว, แรงกดข้อมือ, จังหวะลมหายใจ, ระยะห่าง)",
            adult_banned_vocab="ห้ามคำเปรียบเปรยน้ำเน่ายุคเก่า ห้ามศัพท์การแพทย์แข็งทื่อ และห้ามประโยคแนว 'หัวใจละลายกลายเป็นน้ำผึ้ง'",
            hybrid_explicit_marker=True,
            lexicon=[
                LexiconItem(term="ใบรับรองแท้ (Provenance)", meaning="เอกสารยืนยันที่มาของภาพวาดที่มีมูลค่าหลายสิบล้าน", users="ทุกคน"),
                LexiconItem(term="ห้องมืดชั้นสอง", meaning="ห้องคุมความชื้นเก็บงานศิลปะที่ล็อกด้วยคีย์การ์ด", users="C01, C02"),
            ],
            immersion_breakers=["ห้ามใช้สำนวนนิยายรักน้ำเน่ายุคเก่า", "ห้ามให้ตัวละครลืมความขัดแย้งเรื่องหนี้ระหว่างอยู่ด้วยกัน"],
            project_blacklist=["หัวใจละลายกลายเป็นน้ำผึ้ง", "เขามองเธอราวกับราชสีห์จ้องเหยื่อ"],
            intentional_exceptions=["ในฉากระดับความใกล้ชิด 4/5 ขึ้นไป อนุญาตให้นนท์หลุดเรียก 'เธอ' แทน 'คุณ' เฉพาะตอนเสียการควบคุม"],
        ),
        characters=[
            CharacterItem(
                code="C01",
                file_slug="non",
                name="นนท์",
                nickname="นนท์",
                age_appearance="33 ปี เชิ้ตดำพับแขน นาฬิกาสายหนังเก่า กลิ่นกาแฟเอสเปรสโซ",
                party_role="เจ้าของแกลเลอรี (ผู้ถูกล่าที่พยายามรักษาท่าทีคุมเกม)",
                internal_contradiction="ภายนอกนิ่งสุขุมเหมือนไม่สะทกสะท้านต่อแรงกดดัน แต่แพ้ทางทุกครั้งที่ลินยื่นคำขาดด้วยน้ำเสียงเรียบเฉย",
                want="รักษาแกลเลอรีให้ผ่านการตรวจประเมิน 7 วัน",
                need="หยุดใช้ความเงียบผลักคนที่รักออก และกล้าอธิบายความจริงเมื่อสามปีก่อน",
                fatal_flaw="ศักดิ์ศรีค้ำคอ ยอมเจ็บเองแต่ไม่ยอมอธิบายความจริงเพราะกลัวดูเหมือนข้อแก้ตัว",
                hard_line="ไม่ยอมใช้เรื่องส่วนตัวมาแบล็กเมล์หรือทำลายหน้าที่การงานของลิน",
                skills="สายตาแยกภาพแท้–จำลอง, คุมบรรยากาศเจรจากับนักสะสม, อ่านจังหวะอารมณ์คนเก่ง",
                strict_costs="ติดกับดักหนี้และกุมความลับภาพจำลองที่เสี่ยงคดีอาญา",
                pronouns_default="ผม/คุณ กับลิน (หลุดเป็น 'ฉัน/เธอ' เฉพาะตอนอารมณ์พุ่ง), ผม/คุณ กับก้อง",
                speech_cadence="พูดช้า ชัด โทนเสียงต่ำ เว้นจังหวะมองอีกฝ่ายก่อนตอบ",
                speech_tics="ครับ, งั้นเหรอ, ลองดูสิ",
                never_says="ห้ามพูดอ้อนวอนฟูมฟาย ห้ามพูดคำหวานเลี่ยนสำเร็จรูป",
                subtext_angry="วางแก้วช้าๆ ลดเสียงต่ำลงกว่าเดิม หรือปลดกระดุมข้อมือเสื้อเงียบๆ",
                subtext_lying="เลี่ยงไปอธิบายรายละเอียดเทคนิคของภาพวาดแทนการตอบคำถามตรงๆ",
                subtext_caring="จำรายละเอียดเล็กๆ ของอีกฝ่ายได้ (เช่น อุณหภูมิแอร์หรือชาไม่ใส่น้ำตาล) แล้วเตรียมไว้ให้เงียบๆ",
                voice_sample_normal="ห้องเก็บงานคุมอุณหภูมิสิบแปดองศาครับ ถ้าคุณจะตรวจนาน เอาสูทผมคลุมไว้ก่อนก็ได้",
                voice_sample_conflict="ถ้าคุณอยากเซ็นยึดตึกคืนนี้ก็เซ็นได้เลยครับ ไม่ต้องเสียเวลามาไล่ต้อนผมทีละหน้า",
                voice_sample_sarcastic="สามปีผ่านไป คุณก็ยังชอบขีดเส้นใต้ตรงจุดที่คนอื่นไม่อยากให้แตะเหมือนเดิมนะครับ",
                secret_refs="S01 (รู้จริงเรื่องภาพชิ้นเอกในห้องมืดถูกสลับออก)",
                views_on_others={
                    "C02": "คนเดียวที่ทำให้เขารู้สึกผิดและเสียการควบคุมได้พร้อมกัน",
                    "C03": "คู่แข่งที่ยิ้มให้ต่อหน้าแต่รอเสียบข้างหลังตลอดเวลา",
                },
            ),
            CharacterItem(
                code="C02",
                file_slug="lin",
                name="ลิน",
                nickname="ลิน",
                age_appearance="30 ปี สูทเทาเข้ม รวบผมตึง น้ำหอมกลิ่นไม้ซีดาร์จางๆ",
                party_role="ผู้ตรวจประเมินฝั่งเจ้าหนี้ (คนถือสัญญาและคุมเกม)",
                internal_contradiction="ยืนกรานว่าทุกอย่างคือหน้าที่และตัวเลข แต่จัดคิวตรวจงานไว้หลังร้านปิดเพื่ออยู่กับนนท์สองต่อสอง",
                want="ปิดเคสประเมินอย่างมืออาชีพและพิสูจน์ว่าอดีตทำอะไรเธอไม่ได้",
                need="ได้คำตอบที่แท้จริงจากนนท์เรื่องเมื่อสามปีก่อนเพื่อปลดล็อกใจตัวเอง",
                fatal_flaw="ใช้กฎและความเย็นชาเป็นเกราะ จนต้อนอีกฝ่ายแรงเกินไป",
                hard_line="ไม่ยอมปลอมแปลงตัวเลขรายงานประเมินเพื่อใครทั้งนั้น",
                skills="ตรวจสอบเอกสารการเงินและที่มาทรัพย์สิน, คุมจังหวะซักถามให้คู่สนทนาหลุดพิรุธ",
                strict_costs="หากบอร์ดรู้เรื่องอดีตกับนนท์ จะถูกปลดและฟ้องผิดจรรยาบรรณทันที",
                pronouns_default="ฉัน/คุณ กับนนท์ (เปลี่ยนเป็น 'ดิฉัน' เมื่อโกรธ), ฉัน/คุณ กับก้อง",
                speech_cadence="คม ชัด มีเหตุผล ชอบตบประเด็นด้วยประโยคสั้นท้ายย่อหน้า",
                speech_tics="นะคะ, แน่ใจเหรอ, ตรงเวลาดี",
                never_says="ห้ามพูดจาอ่อนหวานประจบ ห้ามแสดงอาการโวยวายเสียอาการ",
                subtext_angry="ปิดแฟ้มเสียงเรียบ ลุกขึ้นรักษาระยะห่างแล้วเปลี่ยนสรรพนามเป็น 'ดิฉัน'",
                subtext_lying="ยกตัวเลขและเลขข้อสัญญาอ้างอิงเพื่อกลบอารมณ์จริง",
                subtext_caring="ยืดเส้นตายให้โดยอ้างเหตุผลทางเอกสาร เช่น 'เอกสารยังไม่ครบ ขอตรวจซ้ำพรุ่งนี้'",
                voice_sample_normal="ตามสัญญาข้อสี่ คุณต้องเปิดห้องเก็บงานชั้นสองให้ฉันตรวจภายในคืนนี้ค่ะ",
                voice_sample_conflict="อย่าคิดว่าฉันยืดเวลาให้เพราะเรื่องเมื่อสามปีก่อนนะคะ ฉันแค่ยังไม่อยากส่งรายงานที่ข้อมูลไม่ครบ",
                voice_sample_sarcastic="ถ้าคุณเก่งเรื่องเก็บความลับเท่าเรื่องชงกาแฟ แกลเลอรีนี้คงไม่ติดหนี้หรอกค่ะ",
                secret_refs="S02 (ยังไม่แจ้งบอร์ดว่าเคยคบกับนนท์ — เสี่ยงผิดจรรยาบรรณ)",
                views_on_others={
                    "C01": "ทั้งโกรธที่เขายังปากแข็ง และปฏิเสธไม่ได้ว่าแรงดึงดูดไม่เคยลดลง",
                    "C03": "รู้ทันว่าหมอนี่มีวาระซ่อนเร้น จึงเก็บข้อมูลไว้ไม่ไว้ใจ",
                },
            ),
            CharacterItem(
                code="C03",
                file_slug="kong",
                name="ก้อง",
                nickname="คุณก้อง",
                age_appearance="36 ปี ที่ปรึกษาประมูล ยิ้มง่าย แต่งตัวเนี้ยบเกินจำเป็น",
                party_role="คู่แข่งเก่าและตัวปั่นเกม (Antagonist)",
                internal_contradiction="แสดงตัวเป็นเพื่อนเก่าที่หวังดีจะช่วยซื้อหนี้ให้นนท์ แต่เป็นคนวางแผนต้อนให้นนท์ต้องขายภาพชิ้นเอก",
                want="ฮุบภาพชิ้นเอกและเอาชนะนนท์ในวงการ",
                need="พิสูจน์ว่าตัวเองเหนือกว่านนท์ในทุกด้าน",
                fatal_flaw="หลงตัวเองและประมาทความฉลาดของลิน",
                hard_line="ต้องรักษาภาพลักษณ์ผู้ดีในวงการศิลปะ ห้ามทำเรื่องให้เป็นข่าวอื้อฉาว",
                skills="เส้นสายในบอร์ดกองทุน, ปั่นข่าวลือในวงการนักสะสม",
                strict_costs="ยังไม่มีหลักฐานภาพจำลองจนกว่าจะได้เข้าห้องมืด",
                pronouns_default="เรา/นาย กับนนท์, ผม/คุณ กับลิน",
                speech_cadence="นุ่มลื่น แทรกคำชมที่ซ่อนหนามไว้ข้างใน",
                speech_tics="ครับผม, น่าเสียดายนะ, กันเอง",
                never_says="ห้ามพูดหยาบหรือหลุดโวยวายต่อหน้าคนอื่น",
                subtext_angry="ยิ้มกว้างขึ้นแล้วอ้างชื่อผู้ใหญ่ในบอร์ดกองทุนเพื่อข่ม",
                subtext_lying="วางมือบนบ่าอีกฝ่ายอย่างสนิทสนมแล้วเสนอตัวช่วย",
                subtext_caring="ไม่มีจริง ทุกความหวังดีมีเงื่อนไขแลกเปลี่ยน",
                voice_sample_normal="ถ้าติดขัดเรื่องสภาพคล่องบอกเราได้ตลอดนะนนท์ กันเองทั้งนั้น",
                voice_sample_conflict="น่าเสียดายนะ ถ้าบอร์ดรู้ว่าผู้ตรวจประเมินเคยมีความสัมพันธ์พิเศษกับเจ้าของตึก",
                voice_sample_sarcastic="แกลเลอรีสวยขนาดนี้ ปล่อยให้กองทุนมายึดไปคงเสียของแย่เลยครับผม",
                secret_refs="S02 (รู้เรื่องอดีตของนนท์กับลินและเก็บไว้ใช้เป็นไพ่ต่อรอง)",
                views_on_others={
                    "C01": "คู่แข่งเก่าที่กำลังจนตรอกและใกล้จะยอมจำนน",
                    "C02": "ผู้หญิงเก่งที่อยากเอาชนะทั้งในโต๊ะเจรจาและนอกเวลางาน",
                },
            ),
        ],
        relationships=RelationshipsSection(
            official_leader="C02",
            defacto_authority="C02",
            emotional_glue="",
            friction_catalyst="C03",
            unspoken_rule="ต่อหน้าคนนอก นนท์กับลินต้องทำเหมือนเพิ่งเคยเจอกันครั้งแรกในชีวิต",
            pronoun_matrix={
                "C01": {"C02": "ผม/คุณ (หลุดเป็น ฉัน/เธอ ตอนตึงจัด)", "C03": "ผม/คุณ (ก้อง)"},
                "C02": {"C01": "ฉัน/คุณ (เปลี่ยนเป็น ดิฉัน เมื่อโกรธ)", "C03": "ฉัน/คุณ (คุณก้อง)"},
                "C03": {"C01": "เรา/นาย (นนท์)", "C02": "ผม/คุณ (คุณลิน)"},
            },
            pairs=[
                PairItem(
                    char_a="C01", char_b="C02", status="2/5 ตึงเครียดสูง + แรงดึงดูดเก่าค้างคา",
                    core_friction="ปมทิ้งงานประมูลเมื่อ 3 ปีก่อน + สถานะเจ้าหนี้–ลูกหนี้ในปัจจุบัน",
                    leverage="ลินคุมชะตาตึก ส่วนนนท์กุมเหตุผลที่ทิ้งเธอไป",
                    interaction_style="เชือดเฉือนสุภาพ เต็มไปด้วย Subtext และการขยับระยะห่างทีละนิด",
                ),
                PairItem(
                    char_a="C01", char_b="C03", status="1/5 คู่แข่งซ่อนมีด",
                    core_friction="ก้องต้องการฮุบภาพชิ้นเอกและคอยปั่นหัวเรื่องลิน",
                    leverage="ก้องมีเส้นสายในบอร์ดกองทุนที่เร่งคิวตรวจหนี้ได้",
                    interaction_style="ยิ้มให้กันแต่พูดแทงใจดำทุกประโยค",
                ),
                PairItem(
                    char_a="C02", char_b="C03", status="2/5 ระวังตัว",
                    core_friction="ก้องใช้เรื่องอดีตบีบให้ลินเร่งเซ็นยึดทรัพย์",
                    leverage="ก้องรู้ความลับ S02 ที่อาจทำให้ลินเสียใบอนุญาต",
                    interaction_style="ก้องหว่านล้อมแบบผู้ดี ลินตัดบทด้วยข้อสัญญา",
                ),
            ],
            side_risky=["C01"],
            side_cautious=["C02"],
            swing_vote="C02",
            swing_condition="จะยอมเสี่ยงช่วยนนท์นอกกรอบเมื่อจับได้ว่าก้องเป็นคนวางยาเรื่องภาพจำลอง",
            biggest_fault_line="หากก้องส่งหลักฐานความสัมพันธ์ในอดีตของนนท์กับลินให้บอร์ดกองทุนก่อนครบ 7 วัน",
            external_ties=[
                ExternalTieItem(char_code="C02", npc_or_faction="บอร์ดกองทุน Meridian", relation="นายจ้างที่สั่งห้ามมี Conflict of Interest", who_knows="C01, C02 และ C03 แอบรู้ (S02)"),
            ],
        ),
        state=StateSection(
            last_chapter="ch_00 (ก่อนเริ่มเรื่อง)",
            in_story_time="คืนที่ 1 — 21:40 น. หลังปิดแกลเลอรี ฝนตกพรำ",
            current_location="โถงชั้น 1 แกลเลอรี Vesper เหลือแค่นนท์กับลินสองคน",
            immediate_objective="ลินสั่งเปิดห้องมืดชั้นสองเพื่อตรวจภาพชิ้นเอกคืนนี้ทันที แต่นนท์ต้องถ่วงเวลาไม่ให้เห็นรอยซ่อมกรอบภาพ",
            party_status={
                "C01": PartyStatusItem(location="หน้าเคาน์เตอร์รับแขก", physical="ปกติ (เหนื่อยสะสม)", mental="คุมสติไม่ให้เสียอาการหลังเพิ่งเห็นว่าเป็นลิน", items="คีย์การ์ดห้องมืดชั้นสอง, แฟ้มบัญชี"),
                "C02": PartyStatusItem(location="ยืนถือแฟ้มประเมินกลางโถง", physical="ปกติ (ปลายนิ้วเย็นจากฝน)", mental="นิ่งและตึง เตรียมกดดันนนท์ให้เปิดห้องมืด", items="หนังสือแต่งตั้งผู้ตรวจ, แท็บเล็ตเช็กรายการ"),
                "C03": PartyStatusItem(location="บาร์โรงแรมฝั่งตรงข้าม", physical="ปกติ", mental="รอฟังข่าวคืนแรก", items="รูปถ่ายเก่าเมื่อสามปีก่อน"),
            },
            urgent_clock="เหลือเวลา 7 วันก่อนครบกำหนดส่งรายงาน — คืนนี้ลินจะตรวจห้องมืดชั้นสองให้ได้ก่อนห้าทุ่ม",
            active_threads=[
                "ภาพชิ้นเอกในห้องมืดชั้นสองมีร่องรอยการเปลี่ยนกรอบที่อาจเปิดโปง S01",
                "ก้องกำลังจับตาดูว่าลินจะเปิดเผยเรื่องอดีตกับนนท์ต่อบอร์ดหรือไม่",
            ],
            tension_shifts=[
                TensionShiftItem(pair_label="C01 <-> C02", intimacy_level="2/5", note="เพิ่งกลับมาเจอกันครั้งแรกในรอบ 3 ปี — ระยะห่างทางการแต่บรรยากาศตึงและมีแรงดึงดูดสูง"),
            ],
            next_hook_immediate="เปิดฉากตอนที่ 1 ตรงวินาทีที่ลินวางหนังสือแต่งตั้งผู้ตรวจลงบนเคาน์เตอร์ แล้วทวงคีย์การ์ดห้องมืดชั้นสองจากมือนนท์โดยตรง",
            next_hook_remember="ตอนที่ 1 เน้น Build-up และเกมอำนาจ (ระดับ 2/5) ยังไม่ข้ามเส้น และคุม Hybrid Marker ตาม style_override.md",
            secrets=[
                SecretItem(
                    id="S01",
                    truth="ภาพชิ้นเอกในห้องมืดถูกนนท์เอาของจริงไปจำนำนอกระบบ และวางภาพจำลองไว้แทนชั่วคราว",
                    statuses={"C01": "[รู้จริง]", "C02": "[ไม่รู้]", "C03": "[สงสัย]"},
                    reader_status="[รู้บางส่วน]",
                    blast_radius="ลินต้องรายงานฉ้อโกง นนท์ถูกฟ้องอาญาทันที",
                ),
                SecretItem(
                    id="S02",
                    truth="นนท์กับลินเคยเป็นคนรักกันเมื่อ 3 ปีก่อน แต่ลินไม่ได้แจ้ง Conflict of Interest ต่อบอร์ด",
                    statuses={"C01": "[รู้จริง]", "C02": "[รู้จริง]", "C03": "[รู้จริง]"},
                    reader_status="[รู้จริง]",
                    blast_radius="ก้องใช้บีบลินให้เสียใบอนุญาตได้ทุกเมื่อ",
                ),
            ],
            lies=[
                LieItem(
                    id="L01",
                    liar="C01 (นนท์)",
                    targets="C02 (ลิน)",
                    cover_story="อ้างว่าระบบคุมความชื้นห้องมืดขัดข้อง ต้องรอช่างพรุ่งนี้เช้าถึงเปิดได้",
                    weak_point="ไฟหน้าจออุณหภูมิข้างประตูห้องมืดยังขึ้นสีเขียวปกติ",
                ),
            ],
            resolved_secrets=[],
        ),
    )


# ---------------------------------------------------------------------------
# Helpers: Project Inspection, Defaults, Voice Collision
# ---------------------------------------------------------------------------
def default_project_data(
    slug: str,
    title: str = "",
    mode_18plus: bool = False,
    character_count: int = 5,
) -> ProjectData:
    chars: list[CharacterItem] = []
    for i in range(1, max(1, min(character_count, 12)) + 1):
        code = f"C{i:02d}"
        chars.append(CharacterItem(code=code, file_slug=f"char{i:02d}", name=f"ตัวละคร {i}"))

    golden_dir = REPO_ROOT / "00_engine" / "styles" / "golden_samples"
    default_samples: list[str] = []
    if golden_dir.exists():
        for p in sorted(golden_dir.glob("*.md")):
            default_samples.append(f"00_engine/styles/golden_samples/{p.name}")

    style = StyleSection(
        base_style_file="00_engine/styles/pen_name_B_style.md" if mode_18plus else "00_engine/styles/pen_name_A_style.md",
        golden_samples=default_samples[:1],
        allowed_pov_ids=[c.code for c in chars],
        heat_level="18+ เน้นแรงดึงดูดและสัมผัส (Tier 1)" if mode_18plus else "ทั่วไป / 15+",
        hybrid_explicit_marker=mode_18plus,
    )
    bible = BibleSection(
        rating="18+" if mode_18plus else "15+",
        adult_platforms=["readAwrite", "MEB"] if mode_18plus else [],
    )
    party_status = {c.code: PartyStatusItem() for c in chars}
    s01 = SecretItem(
        id="S01",
        statuses={c.code: "[ไม่รู้]" for c in chars},
        reader_status="[ไม่รู้]",
    )
    state = StateSection(
        party_status=party_status,
        secrets=[s01],
        tension_shifts=[TensionShiftItem(pair_label="C01 <-> C02", intimacy_level="1/5")] if mode_18plus and len(chars) >= 2 else [],
    )
    return ProjectData(
        slug=slug,
        title=title or slug,
        mode_18plus=mode_18plus,
        updated_at=datetime.now().isoformat(timespec="seconds"),
        bible=bible,
        style=style,
        characters=chars,
        state=state,
    )


def ensure_project_dirs(project_dir: Path) -> None:
    for sub in [
        "01_bible/characters",
        "02_state",
        "03_chapters/ch_01",
        "04_export/release",
    ]:
        (project_dir / sub).mkdir(parents=True, exist_ok=True)
    gitkeep = project_dir / "04_export/release/.gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text("", encoding="utf-8")
    for ch_file in ["01_beat.md", "02_table_read.md", "03_draft.md", "04_final.md"]:
        p = project_dir / "03_chapters/ch_01" / ch_file
        if not p.exists():
            write_utf8_lf(p, f"# {p.stem}")
    for exp_file in ["manuscript_full.md", "blurb_and_tags.md"]:
        p = project_dir / "04_export" / exp_file
        if not p.exists():
            write_utf8_lf(p, f"# {p.stem}")
    summaries = project_dir / "02_state/chapter_summaries.md"
    if not summaries.exists():
        write_utf8_lf(summaries, "# Chapter Summaries")


def check_state_lock(project_dir: Path) -> dict[str, Any]:
    chapters_dir = project_dir / "03_chapters"
    finalized: list[str] = []
    if chapters_dir.exists():
        for ch_dir in sorted(chapters_dir.iterdir()):
            if ch_dir.is_dir():
                final_file = ch_dir / "04_final.md"
                if final_file.exists() and final_file.stat().st_size > 80:
                    finalized.append(ch_dir.name)
    return {
        "locked": len(finalized) > 0,
        "finalized_chapters": finalized,
    }


def list_orphan_character_files(project_dir: Path, characters: list[CharacterItem]) -> list[str]:
    char_dir = project_dir / "01_bible/characters"
    if not char_dir.exists():
        return []
    expected = {f"{c.code.lower()}_{safe_slug(c.file_slug or c.name, c.code.lower())}.md" for c in characters}
    orphans: list[str] = []
    for f in sorted(char_dir.glob("*.md")):
        if f.name not in expected:
            orphans.append(f.name)
    return orphans


def detect_voice_collisions(characters: list[CharacterItem]) -> list[dict[str, Any]]:
    tic_map: dict[str, list[str]] = {}
    for c in characters:
        raw = c.speech_tics.strip()
        if not raw:
            continue
        tokens = [t.strip().lower() for t in re.split(r"[,/|\s]+", raw) if len(t.strip()) >= 2]
        for tok in set(tokens):
            tic_map.setdefault(tok, []).append(f"{c.code} ({c.name or c.code})")
    collisions: list[dict[str, Any]] = []
    for tok, owners in tic_map.items():
        if len(owners) > 1:
            collisions.append({"token": tok, "characters": owners})
    return collisions


def inspect_engine_styles() -> dict[str, Any]:
    styles_dir = REPO_ROOT / "00_engine/styles"
    golden_dir = styles_dir / "golden_samples"
    style_files: list[dict[str, Any]] = []
    golden_files: list[dict[str, Any]] = []

    if styles_dir.exists():
        for p in sorted(styles_dir.glob("*.md")):
            size = p.stat().st_size
            style_files.append({
                "name": p.name,
                "rel_path": f"00_engine/styles/{p.name}",
                "size": size,
                "is_empty": size <= 50,
            })
    if golden_dir.exists():
        for p in sorted(golden_dir.glob("*.md")):
            size = p.stat().st_size
            golden_files.append({
                "name": p.name,
                "rel_path": f"00_engine/styles/golden_samples/{p.name}",
                "size": size,
                "is_empty": size <= 50,
            })
    return {"style_files": style_files, "golden_files": golden_files}


# ---------------------------------------------------------------------------
# Markdown Compilers (Strict alignment with 00_engine/templates/)
# ---------------------------------------------------------------------------
def md_cell(val: str, default: str = "—") -> str:
    cleaned = (val or "").strip().replace("\n", "<br>").replace("|", "\\|")
    return cleaned if cleaned else default


def compile_series_bible(data: ProjectData) -> str:
    b = data.bible
    title = data.title.strip() or data.slug
    lines: list[str] = [
        f"# Series Bible: {title}",
        "",
        "> ไฟล์นี้คือ \"กฎเหล็กและแกนเรื่องถาวร\" สำหรับส่งให้ `01_director.md` และ `05_state_updater.md` อ่าน",
        "> ห้ามละเมิดเงื่อนไขในหมวด Hard Rules และ Canon Locks โดยไม่ได้รับการแก้ไขในไฟล์นี้ก่อน",
        "",
        "---",
        "",
        "## 1. ข้อมูลพื้นฐาน (Metadata)",
        f"- **Project Slug:** `{data.slug}`",
        f"- **โหมดโปรเจกต์:** `{'18+ / Mature Mode' if data.mode_18plus else 'Standard Mode'}`",
        f"- **แนวเรื่อง (Genre / Sub-genre):** {b.genre or '-'}",
        f"- **เรตเนื้อหาและขอบเขต (Rating & Content Boundaries):** {b.rating or '-'} — {b.content_boundaries or '-'}",
        f"- **Style Guide ที่ใช้:** `{data.style.base_style_file}` + `projects/{data.slug}/01_bible/style_override.md`",
        f"- **โครงสร้างตอนที่วางไว้:** {b.chapter_plan or '-'}",
        f"- **จำนวนตัวละครหลัก:** {len(data.characters)} ตัวละคร",
        "",
        "---",
        "",
        "## 2. แก่นเรื่อง (Core Premise)",
        f"- **Logline:** {b.logline or '-'}",
        f"- **ความขัดแย้งหลัก (Central Conflict):** {b.central_conflict or '-'}",
        f"- **ธีม/คำถามของเรื่อง (Theme):** {b.theme or '-'}",
        f"- **บรรยากาศหลัก (Atmosphere & Visual Palette):** {b.atmosphere or '-'}",
        "",
        "---",
        "",
        "## 3. โลก ฉากหลัง และกฎเหล็ก (World & Hard Rules)",
        "",
        "### 3.1 ฉากหลังและฐานที่มั่นหลัก",
        f"- **ยุคสมัย / สถานที่หลัก:** {b.setting_era or '-'}",
        f"- **ฐานหลัก / พื้นที่รวมตัวของกลุ่ม:** {b.base_location or '-'}",
        "",
        "### 3.2 กฎเหล็กของโลก (Hard Rules & Limitations)",
    ]
    non_empty_rules = [r.strip() for r in b.hard_rules if r.strip()]
    if non_empty_rules:
        for idx, rule in enumerate(non_empty_rules, start=1):
            lines.append(f"{idx}. {rule}")
    else:
        lines.append("1. (ยังไม่ได้ระบุ)")

    lines += [
        "",
        "### 3.3 ฝ่ายตรงข้าม / ขั้วอำนาจ (Factions & Antagonists)",
        "| ฝ่าย / ตัวร้าย | เป้าหมายจริง | ทรัพยากร/ความได้เปรียบ | จุดอ่อนหรือข้อจำกัด |",
        "| :--- | :--- | :--- | :--- |",
    ]
    non_empty_factions = [f for f in b.factions if any([f.name.strip(), f.goal.strip(), f.resources.strip(), f.weakness.strip()])]
    if non_empty_factions:
        for f in non_empty_factions:
            lines.append(f"| {md_cell(f.name)} | {md_cell(f.goal)} | {md_cell(f.resources)} | {md_cell(f.weakness)} |")
    else:
        lines.append("| — | — | — | — |")

    lines += [
        "",
        "---",
        "",
        "## 4. โครงเรื่องหลัก (Master Story Arc)",
        f"- **จุดเปิดเรื่อง (Inciting Incident):** {b.arc_inciting or '-'}",
        f"- **องก์ 1 (Setup):** {b.arc_act1 or '-'}",
        f"- **จุดพลิกผันกลางเรื่อง (Midpoint Twist):** {b.arc_midpoint or '-'}",
        f"- **จุดตกต่ำสุด (All Is Lost):** {b.arc_all_is_lost or '-'}",
        f"- **ไคลแมกซ์และบทสรุป (Climax & Resolution):** {b.arc_climax or '-'}",
        "",
        "---",
        "",
        "## 5. Canon Locks (ข้อเท็จจริงห้ามเปลี่ยนกลางทาง)",
    ]
    non_empty_locks = [c.strip() for c in b.canon_locks if c.strip()]
    if non_empty_locks:
        for lock in non_empty_locks:
            lines.append(f"- {lock}")
    else:
        lines.append("- (ยังไม่ได้ระบุ)")

    if data.mode_18plus:
        platforms = ", ".join(b.adult_platforms) if b.adult_platforms else "ยังไม่ระบุ"
        lines += [
            "",
            "---",
            "",
            "## 6. กติกาและขอบเขตโหมด 18+ (18+ Platform & Compliance Guard)",
            f"- **แพลตฟอร์มเป้าหมาย:** {platforms}",
            "- **เงื่อนไขหลัก:** ตัวละครทุกตัวต้องบรรลุนิติภาวะและยินยอมทุกกรณี (Consenting Adults Only) ปฏิบัติตามข้อกำหนดเนื้อหาและภาพปกของแพลตฟอร์มเป้าหมายอย่างเคร่งครัด",
            "- **หมายเหตุการเผยแพร่:** ติดเรตให้ตรงแพลตฟอร์ม และหากเผยแพร่บน Amazon KDP ต้องแจ้งข้อมูลการใช้ AI ตามความเป็นจริง",
        ]

    return "\n".join(lines) + "\n"


def compile_style_override(data: ProjectData) -> str:
    s = data.style
    title = data.title.strip() or data.slug
    code_to_label = {c.code: f"{c.code} ({c.name})" if c.name else c.code for c in data.characters}
    allowed_str = ", ".join(code_to_label.get(x, x) for x in s.allowed_pov_ids) or "ทั้งหมด"
    locked_str = ", ".join(code_to_label.get(x, x) for x in s.locked_out_pov_ids) or "ไม่มี"

    lines: list[str] = [
        f"# Style Override: {title}",
        "",
        "> กฎในไฟล์นี้มีศักดิ์ **เหนือกว่า** ไฟล์สไตล์กลางใน `00_engine/styles/` เฉพาะหัวข้อที่ระบุทับไว้",
        "> หัวข้อใดที่ไม่ระบุในไฟล์นี้ ให้ยึดตาม Base Style Guide และ Anti-Slop Blacklist เป็นค่าตั้งต้น",
        "",
        "---",
        "",
        "## 1. การเชื่อมโยงไฟล์สไตล์กลาง (Engine Links)",
        f"- **Base Style Guide:** `{s.base_style_file}`",
        f"- **Blacklist หลัก:** `{s.blacklist_file}`",
        "- **Golden Samples ที่บังคับอ้างอิง:**",
    ]
    if s.golden_samples:
        for g in s.golden_samples:
            lines.append(f"  - `{g}`")
    else:
        lines.append("  - (ยังไม่ได้เลือก)")

    lines += [
        "",
        "---",
        "",
        "## 2. การปรับจูนค่าตั้งต้นเฉพาะเรื่อง (Project Dials Override)",
        "",
        "### ก. กติกา POV (Point of View)",
        f"- **รูปแบบ POV:** {s.pov_mode or '-'}",
        f"- **ตัวละครที่อนุญาตให้เป็น POV ได้:** {allowed_str}",
        f"- **ตัวละครที่ห้ามเข้าหัวเด็ดขาด (Locked-Out POV):** {locked_str}",
        "",
        "### ข. ระดับภาษาและอุณหภูมิอารมณ์",
        f"- **ระดับความดิบ/คำหยาบ (Profanity Ceiling):** {s.profanity_ceiling or '-'}",
        f"- **สัดส่วน บรรยาย : บทสนทนา (Target Ratio):** {s.narrative_dialogue_ratio or '-'}",
        f"- **ความยาวเป้าหมายต่อตอน:** {s.target_word_count or '-'}",
        f"- **เพดานเรตเนื้อหา (Rating & Heat Calibration):** {s.heat_level or '-'}",
        f"- **แนวทางการบรรยายฉากสำคัญ/อารมณ์เข้มข้น:** {s.heat_guidelines or '-'}",
    ]

    if data.mode_18plus:
        lines += [
            "",
            "### ค. กติกาเฉพาะโหมด 18+ (18+ Calibration & Hybrid Marker)",
            f"- **คำศัพท์/สไตล์ที่อนุญาตในฉากใกล้ชิด:** {s.adult_allowed_vocab or 'ตามมาตรฐานใน pen_name_B_style.md'}",
            f"- **คำศัพท์ที่แบนเพิ่มในฉาก 18+:** {s.adult_banned_vocab or 'ยึดตามบัญชีดำใน pen_name_B_style.md'}",
            f"- **โหมด Hybrid Cloud/Local Scene Marker:** `{'ENABLED' if s.hybrid_explicit_marker else 'DISABLED'}`",
        ]
        if s.hybrid_explicit_marker:
            lines.append(
                "  - *คำสั่งสำหรับ `03_drafter.md`:* ให้เขียนฉากปูอารมณ์ (Build-up) จนถึงจุดข้ามเส้น แล้ววางตัวคั่น `[INSERT_EXPLICIT_SCENE_HERE: สรุปผลลัพธ์ทางอารมณ์/ดุลอำนาจที่ต้องส่งต่อ]` จากนั้นเขียนฉาก Aftermath ต่อจนถึง Hard Cut"
            )

    lines += [
        "",
        "---",
        "",
        "## 3. คลังคำศัพท์และสำนวนเฉพาะโลก (World Lexicon & Immersion Guard)",
        "",
        "### ก. ศัพท์เฉพาะ / คำสแลงที่ใช้ประจำในเรื่อง (Use These)",
        "| คำ/ศัพท์เฉพาะ | ความหมายหรือบริบทที่ใช้ | ตัวละครที่มักใช้คำนี้ |",
        "| :--- | :--- | :--- |",
    ]
    non_empty_lex = [x for x in s.lexicon if x.term.strip() or x.meaning.strip()]
    if non_empty_lex:
        for item in non_empty_lex:
            lines.append(f"| {md_cell(item.term)} | {md_cell(item.meaning)} | {md_cell(item.users)} |")
    else:
        lines.append("| — | — | — |")

    lines += [
        "",
        "### ข. คำที่ห้ามใช้เพราะหลุดยุคหรือหลุดโทนเรื่อง (Immersion Breakers)",
    ]
    non_empty_breakers = [x.strip() for x in s.immersion_breakers if x.strip()]
    if non_empty_breakers:
        for x in non_empty_breakers:
            lines.append(f"- {x}")
    else:
        lines.append("- (ไม่มีเพิ่มเติม)")

    lines += [
        "",
        "---",
        "",
        "## 4. มาตรฐานการจัดรูปแบบพิเศษในต้นฉบับ (Formatting Conventions)",
        f"- **ความคิดในใจตัวละคร POV:** {s.fmt_thoughts or '-'}",
        f"- **ข้อความแชท / วิทยุสื่อสาร / ระบบแจ้งเตือน:** {s.fmt_messages or '-'}",
        f"- **ฉากย้อนอดีต (Flashback):** {s.fmt_flashback or '-'}",
        "- **การคั่นฉาก:** ใช้ `---` เสมอ",
        "",
        "---",
        "",
        "## 5. บัญชีดำเพิ่มเติมเฉพาะเรื่อง (Project-Specific Blacklist)",
    ]
    non_empty_bl = [x.strip() for x in s.project_blacklist if x.strip()]
    if non_empty_bl:
        for x in non_empty_bl:
            lines.append(f"- {x}")
    else:
        lines.append("- (ยึดตาม `anti_slop_blacklist.md` หลัก)")

    lines += [
        "",
        "---",
        "",
        "## 6. ข้อยกเว้นจากไฟล์สไตล์กลาง (Intentional Exceptions)",
    ]
    non_empty_exc = [x.strip() for x in s.intentional_exceptions if x.strip()]
    if non_empty_exc:
        for x in non_empty_exc:
            lines.append(f"- {x}")
    else:
        lines.append("- (ไม่มี)")

    return "\n".join(lines) + "\n"


def compile_character(char: CharacterItem, all_chars: list[CharacterItem]) -> str:
    display_name = char.name.strip() or char.code
    lines: list[str] = [
        f"# Character Sheet: {char.code} — {display_name}",
        "",
        "> แยก 1 ไฟล์ต่อ 1 ตัวละคร เพื่อป้อนเข้า `02_table_read.md` และ `03_drafter.md` เฉพาะฉากที่ตัวละครนี้ปรากฏตัว",
        "",
        "---",
        "",
        "## 1. ข้อมูลพื้นฐานและบทบาทในกลุ่ม",
        f"- **ชื่อ / ชื่อเล่น / ฉายา:** {display_name}" + (f" ({char.nickname.strip()})" if char.nickname.strip() else ""),
        f"- **อายุ / ลักษณะภายนอกเด่น:** {char.age_appearance or '-'}",
        f"- **บทบาทในกลุ่ม (Party Role):** {char.party_role or '-'}",
        f"- **ความขัดแย้งในตัวเอง (Internal Contradiction):** {char.internal_contradiction or '-'}",
        "",
        "---",
        "",
        "## 2. จิตวิทยาและแรงจูงใจ (Core Psychology)",
        f"- **เป้าหมายภายนอก (Want):** {char.want or '-'}",
        f"- **ความต้องการลึกๆ (Need):** {char.need or '-'}",
        f"- **ข้อเสียหลัก (Fatal Flaw):** {char.fatal_flaw or '-'}",
        f"- **เส้นแดงส่วนตัว (Hard Line):** {char.hard_line or '-'}",
        "",
        "---",
        "",
        "## 3. ความสามารถและข้อจำกัด (Capabilities & Strict Costs)",
        f"- **ความถนัด / อาวุธ / ทักษะเด่น:** {char.skills or '-'}",
        f"- **ข้อจำกัด / ผลข้างเคียง / จุดอ่อน (Drawbacks):** {char.strict_costs or '-'}",
        "",
        "---",
        "",
        "## 4. DNA น้ำเสียงและการพูด (Voice & Dialogue DNA)",
        f"- **สรรพนามตั้งต้น (ดูรายคู่ละเอียดใน `relationships.md`):** {char.pronouns_default or '-'}",
        f"- **จังหวะและความยาวประโยค:** {char.speech_cadence or '-'}",
        f"- **คำลงท้าย / คำติดปาก (Speech Tics):** {char.speech_tics or '-'}",
        f"- **สิ่งที่ตัวละครนี้ \"จะไม่มีวันพูด\":** {char.never_says or '-'}",
        "- **พฤติกรรม Subtext (แสดงออกแทนการพูดความรู้สึกตรงๆ):**",
        f"  - *เวลาโกรธ/ไม่พอใจ:* {char.subtext_angry or '-'}",
        f"  - *เวลาโกหก/ปิดบัง:* {char.subtext_lying or '-'}",
        f"  - *เวลาเป็นห่วง/อ่อนไหว:* {char.subtext_caring or '-'}",
        "",
        "### ตัวอย่างประโยคพูดต้นแบบ (Voice Anchors)",
        f"1. *สถานการณ์ปกติ:* \"{char.voice_sample_normal or '-'}\"",
        f"2. *สถานการณ์กดดัน/ทะเลาะ:* \"{char.voice_sample_conflict or '-'}\"",
        f"3. *สถานการณ์ปัดป้อง/ประชด:* \"{char.voice_sample_sarcastic or '-'}\"",
        "",
        "---",
        "",
        "## 5. ความลับและมุมมองต่อเพื่อนร่วมทีม",
        f"- **ความลับที่ปิดบังอยู่:** {char.secret_refs or '-'}",
        "- **มุมมองต่อคนอื่นในกลุ่ม (ณ ปัจจุบัน):**",
    ]
    others = [o for o in all_chars if o.code != char.code]
    if others:
        for o in others:
            view = char.views_on_others.get(o.code, "").strip() or "-"
            o_label = f"{o.code} ({o.name})" if o.name else o.code
            lines.append(f"  - ต่อ `{o_label}`: {view}")
    else:
        lines.append("  - (ตัวละครเดี่ยว)")

    return "\n".join(lines) + "\n"


def compile_relationships(data: ProjectData) -> str:
    r = data.relationships
    chars = data.characters
    title = data.title.strip() or data.slug
    code_to_label = {c.code: f"{c.code} ({c.name})" if c.name else c.code for c in chars}

    lines: list[str] = [
        f"# Party Relationships & Friction Map: {title}",
        "",
        "> ข้อมูลในไฟล์นี้คือ **ความสัมพันธ์ตั้งต้น (Baseline)**",
        "> หากความสัมพันธ์ของคู่ใดเปลี่ยนแปลงระหว่างเรื่อง ให้บันทึกการขยับลงใน `02_state/current_state.md` โดยไม่ต้องมาแก้ประวัติตั้งต้นในไฟล์นี้",
        "",
        "---",
        "",
        "## 1. โครงสร้างอำนาจและพลวัตกลุ่ม (Group Dynamics)",
        f"- **ผู้นำตามตำแหน่ง (Official Leader):** {code_to_label.get(r.official_leader, r.official_leader) or '-'}",
        f"- **ผู้คุมอำนาจจริง (De Facto Authority):** {code_to_label.get(r.defacto_authority, r.defacto_authority) or '-'}",
        f"- **กาวเชื่อมทีม (Emotional Glue):** {code_to_label.get(r.emotional_glue, r.emotional_glue) or '-'}",
        f"- **ตัวจุดชนวน (Friction Catalyst):** {code_to_label.get(r.friction_catalyst, r.friction_catalyst) or '-'}",
        f"- **กติกาที่ไม่พูดออกมา (Unspoken Group Rule):** {r.unspoken_rule or '-'}",
        "",
        "---",
        "",
        "## 2. ตารางสรรพนามและคำเรียกชื่อ (Address & Pronoun Matrix)",
        "*อ่านตารางจาก **แถว (คนพูด)** ไปหา **คอลัมน์ (คนฟัง)***",
        "",
    ]

    if chars:
        header = "| คนพูด \\ เรียกคนฟัง | " + " | ".join(f"ถึง {c.code}" for c in chars) + " |"
        sep = "| :--- | " + " | ".join(":---" for _ in chars) + " |"
        lines.extend([header, sep])
        for row_c in chars:
            row_cells: list[str] = []
            row_dict = r.pronoun_matrix.get(row_c.code, {})
            for col_c in chars:
                if row_c.code == col_c.code:
                    row_cells.append("—")
                else:
                    row_cells.append(md_cell(row_dict.get(col_c.code, ""), "—"))
            row_label = f"**{row_c.code}** ({row_c.name})" if row_c.name else f"**{row_c.code}**"
            lines.append(f"| {row_label} | " + " | ".join(row_cells) + " |")
    else:
        lines.append("*(ยังไม่มีตัวละคร)*")

    lines += [
        "",
        "---",
        "",
        "## 3. ผังแรงเสียดทานรายคู่ (Core Pairs)",
        "| คู่ตัวละคร | สถานะตั้งต้น (1–5) | จุดปะทะหลัก (Core Friction) | แต้มต่อ / จุดผูกมัด (Bond or Leverage) | รูปแบบการโต้ตอบเวลาอยู่ด้วยกัน |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    non_empty_pairs = [p for p in r.pairs if p.char_a or p.char_b]
    if non_empty_pairs:
        for p in non_empty_pairs:
            pair_name = f"**{p.char_a} — {p.char_b}**"
            lines.append(
                f"| {pair_name} | {md_cell(p.status)} | {md_cell(p.core_friction)} | {md_cell(p.leverage)} | {md_cell(p.interaction_style)} |"
            )
    else:
        lines.append("| — | — | — | — | — |")

    risky_str = ", ".join(code_to_label.get(x, x) for x in r.side_risky) or "-"
    cautious_str = ", ".join(code_to_label.get(x, x) for x in r.side_cautious) or "-"
    swing_str = code_to_label.get(r.swing_vote, r.swing_vote) or "-"
    if r.swing_condition.strip():
        swing_str += f" — {r.swing_condition.strip()}"

    lines += [
        "",
        "---",
        "",
        "## 4. ขั้วข้างและการโหวตเมื่อเกิดวิกฤต (Sub-Alliances & Fault Lines)",
        "- **เมื่อต้องเลือกระหว่าง \"ปลอดภัย\" กับ \"เสี่ยงเพื่อกำไร/ภารกิจ\":**",
        f"  - *ฝั่งลุย:* {risky_str}",
        f"  - *ฝั่งระวัง:* {cautious_str}",
        f"  - *ตัวแปรชี้ขาด (Swing Vote):* {swing_str}",
        f"- **รอยร้าวใหญ่สุดที่พร้อมทำให้ทีมแตก:** {r.biggest_fault_line or '-'}",
        "",
        "---",
        "",
        "## 5. ความสัมพันธ์กับตัวละครนอกกลุ่ม (Key External Ties)",
        "| ตัวละครในกลุ่ม | บุคคล/ฝ่ายนอกกลุ่ม | ความสัมพันธ์จริง | ใครในกลุ่มรู้เรื่องนี้บ้าง |",
        "| :--- | :--- | :--- | :--- |",
    ]
    non_empty_ext = [e for e in r.external_ties if any([e.char_code.strip(), e.npc_or_faction.strip(), e.relation.strip()])]
    if non_empty_ext:
        for e in non_empty_ext:
            lines.append(
                f"| {md_cell(code_to_label.get(e.char_code, e.char_code))} | {md_cell(e.npc_or_faction)} | {md_cell(e.relation)} | {md_cell(e.who_knows)} |"
            )
    else:
        lines.append("| — | — | — | — |")

    return "\n".join(lines) + "\n"


def compile_current_state(data: ProjectData) -> str:
    st = data.state
    chars = data.characters
    lines: list[str] = [
        "# Current Story State (สถานะล่าสุดของเรื่อง)",
        "",
        "> อัปเดตไฟล์นี้ทุกครั้งหลังจบตอนโดย `05_state_updater.md`",
        "> เขียนให้กระชับเป็นข้อเท็จจริง (Fact-only) เพื่อให้ `01_director.md` โหลดบริบทได้แม่นยำโดยไม่เปลือง Context",
        "",
        "---",
        "",
        "## 1. พิกัดเวลาและสถานที่ (Timeline & Location)",
        f"- **ตอนล่าสุดที่เสร็จสมบูรณ์:** `{st.last_chapter or 'ch_00 (ก่อนเริ่มเรื่อง)'}`",
        f"- **วัน/เวลาในเรื่อง:** {st.in_story_time or '-'}",
        f"- **สถานที่ปัจจุบันของกลุ่ม:** {st.current_location or '-'}",
        f"- **เป้าหมายเฉพาะหน้า (Immediate Objective):** {st.immediate_objective or '-'}",
        "",
        "---",
        "",
        "## 2. สถานะรายบุคคล (Party Status)",
        "| ตัวละคร | ตำแหน่งปัจจุบัน | สภาพร่างกาย / พลังงาน | สภาพจิตใจ / อารมณ์ค้างจากตอนล่าสุด | ไอเทม / ทรัพยากรสำคัญที่ถืออยู่ |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for c in chars:
        ps = st.party_status.get(c.code, PartyStatusItem())
        label = f"**{c.code} {c.name}**" if c.name else f"**{c.code}**"
        lines.append(
            f"| {label} | {md_cell(ps.location)} | {md_cell(ps.physical, 'ปกติ')} | {md_cell(ps.mental)} | {md_cell(ps.items)} |"
        )

    lines += [
        "",
        "---",
        "",
        "## 3. ปมค้างคาและเส้นตาย (Active Threads & Ticking Clocks)",
        f"- **[URGENT / เส้นตาย]:** {st.urgent_clock or '-'}",
    ]
    non_empty_threads = [t.strip() for t in st.active_threads if t.strip()]
    if non_empty_threads:
        for idx, t in enumerate(non_empty_threads, start=1):
            lines.append(f"- **[ปมค้าง {idx}]:** {t}")
    else:
        lines.append("- **[ปมค้าง 1]:** -")

    lines += [
        "",
        "---",
        "",
        "## 4. มิเตอร์ความสัมพันธ์และความตึงเครียด (Relationship & Tension Shifts)",
    ]
    non_empty_shifts = [x for x in st.tension_shifts if x.pair_label.strip() or x.note.strip()]
    if non_empty_shifts:
        for sh in non_empty_shifts:
            lvl = f" [ระดับ: {sh.intimacy_level}]" if sh.intimacy_level.strip() else ""
            lines.append(f"- **`{sh.pair_label or '-'}`{lvl}:** {sh.note or '-'}")
    else:
        lines.append("- (ยังไม่มีการเปลี่ยนแปลงจาก Baseline ใน `relationships.md`)")

    lines += [
        "",
        "---",
        "",
        "## 5. เงื่อนไขส่งต่อตอนถัดไป (Next Chapter Hooks)",
        f"- **ต้องสานต่อทันที:** {st.next_hook_immediate or '-'}",
        f"- **ห้ามลืม:** {st.next_hook_remember or '-'}",
    ]
    return "\n".join(lines) + "\n"


def compile_knowledge_matrix(data: ProjectData) -> str:
    st = data.state
    chars = data.characters
    lines: list[str] = [
        "# Knowledge & Secrets Matrix (ตารางความไม่เท่าเทียมของข้อมูล)",
        "",
        "> กฎเหล็กสำหรับ `02_table_read.md` และ `03_drafter.md`:",
        "> **ตัวละครที่มีสถานะ `[ไม่รู้]` หรือ `[เข้าใจผิด]` ห้ามแสดงอาการรู้ทัน ห้ามพาดพิง และห้ามตัดสินใจบนฐานข้อมูลนั้นเด็ดขาด**",
        "",
        "---",
        "",
        "## คู่มือรหัสสถานะ (Knowledge Tags)",
        "- **`[รู้จริง]`** — รู้ข้อเท็จจริงครบถ้วน",
        "- **`[รู้บางส่วน]`** — รู้แค่ชิ้นส่วน ยังปะติดปะต่อไม่ครบ",
        "- **`[เข้าใจผิด]`** — เชื่อข้อมูลปลอมหรือถูกหลอกอยู่",
        "- **`[สงสัย]`** — ยังไม่มีหลักฐาน แต่เริ่มเอะใจ",
        "- **`[ไม่รู้]`** — ไม่มีความรู้นี้เลย (Zero Knowledge)",
        "",
        "---",
        "",
        "## 1. ตารางความลับที่ยังทำงานอยู่ (Active Secrets)",
        "",
    ]

    char_headers = " | ".join(c.code for c in chars)
    char_seps = " | ".join(":---" for _ in chars)
    if chars:
        lines.append(f"| ID | ความจริง / ข้อมูลสำคัญ | {char_headers} | คนอ่าน | เงื่อนไข/แรงระเบิดถ้าความลับแตก |")
        lines.append(f"| :--- | :--- | {char_seps} | :--- | :--- |")
    else:
        lines.append("| ID | ความจริง / ข้อมูลสำคัญ | คนอ่าน | เงื่อนไข/แรงระเบิดถ้าความลับแตก |")
        lines.append("| :--- | :--- | :--- | :--- |")

    non_empty_secrets = [s for s in st.secrets if s.id.strip() or s.truth.strip()]
    if non_empty_secrets:
        for s in non_empty_secrets:
            c_cells = " | ".join(md_cell(s.statuses.get(c.code, "[ไม่รู้]"), "[ไม่รู้]") for c in chars)
            if chars:
                lines.append(
                    f"| **{md_cell(s.id, 'S01')}** | {md_cell(s.truth)} | {c_cells} | {md_cell(s.reader_status, '[ไม่รู้]')} | {md_cell(s.blast_radius)} |"
                )
            else:
                lines.append(
                    f"| **{md_cell(s.id, 'S01')}** | {md_cell(s.truth)} | {md_cell(s.reader_status, '[ไม่รู้]')} | {md_cell(s.blast_radius)} |"
                )
    else:
        empty_c = " | ".join("—" for _ in chars)
        if chars:
            lines.append(f"| — | — | {empty_c} | — | — |")
        else:
            lines.append("| — | — | — | — |")

    lines += [
        "",
        "---",
        "",
        "## 2. คำโกหกและการปกปิดที่กำลังดำเนินอยู่ (Active Lies & Cover Stories)",
        "| ID | คนโกหก | เป้าหมายที่ถูกหลอก | เรื่องที่แต่งขึ้น (Cover Story) | จุดโหว่ / หลักฐานที่จะจับโป๊ะได้ |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    non_empty_lies = [x for x in st.lies if x.liar.strip() or x.cover_story.strip()]
    if non_empty_lies:
        for x in non_empty_lies:
            lines.append(
                f"| **{md_cell(x.id, 'L01')}** | {md_cell(x.liar)} | {md_cell(x.targets)} | {md_cell(x.cover_story)} | {md_cell(x.weak_point)} |"
            )
    else:
        lines.append("| — | — | — | — | — |")

    lines += [
        "",
        "---",
        "",
        "## 3. คลังความลับที่เปิดเผยแล้ว (Resolved Secrets Archive)",
    ]
    non_empty_res = [x.strip() for x in st.resolved_secrets if x.strip()]
    if non_empty_res:
        for x in non_empty_res:
            lines.append(f"- {x}")
    else:
        lines.append("- (ยังไม่มีความลับที่เปิดเผย)")

    return "\n".join(lines) + "\n"


def execute_compile(req: CompileRequest) -> dict[str, Any]:
    data = req.data
    slug = safe_slug(data.slug, "project")
    data.slug = slug
    data.updated_at = datetime.now().isoformat(timespec="seconds")

    for idx, c in enumerate(data.characters, start=1):
        c.code = f"C{idx:02d}"
        if not c.file_slug.strip():
            c.file_slug = safe_slug(c.name, f"char{idx:02d}")

    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    ensure_project_dirs(project_dir)

    lock_info = check_state_lock(project_dir)
    written_files: list[str] = []
    deleted_orphans: list[str] = []
    skipped_state = False

    json_path = project_dir / "project_data.json"
    write_utf8_lf(json_path, json.dumps(data.model_dump(), ensure_ascii=False, indent=2))
    written_files.append(f"projects/{slug}/project_data.json")

    if req.compile_bible:
        bible_dir = project_dir / "01_bible"
        write_utf8_lf(bible_dir / "series_bible.md", compile_series_bible(data))
        written_files.append(f"projects/{slug}/01_bible/series_bible.md")

        write_utf8_lf(bible_dir / "style_override.md", compile_style_override(data))
        written_files.append(f"projects/{slug}/01_bible/style_override.md")

        write_utf8_lf(bible_dir / "relationships.md", compile_relationships(data))
        written_files.append(f"projects/{slug}/01_bible/relationships.md")

        char_dir = bible_dir / "characters"
        expected_names: set[str] = set()
        for c in data.characters:
            fname = f"{c.code.lower()}_{safe_slug(c.file_slug or c.name, c.code.lower())}.md"
            expected_names.add(fname)
            write_utf8_lf(char_dir / fname, compile_character(c, data.characters))
            written_files.append(f"projects/{slug}/01_bible/characters/{fname}")

        if req.clean_orphans and char_dir.exists():
            for existing in sorted(char_dir.glob("*.md")):
                if existing.name not in expected_names:
                    existing.unlink()
                    deleted_orphans.append(f"projects/{slug}/01_bible/characters/{existing.name}")

    if req.compile_state:
        if lock_info["locked"] and not req.force_overwrite_state:
            skipped_state = True
        else:
            state_dir = project_dir / "02_state"
            write_utf8_lf(state_dir / "current_state.md", compile_current_state(data))
            written_files.append(f"projects/{slug}/02_state/current_state.md")

            write_utf8_lf(state_dir / "knowledge_matrix.md", compile_knowledge_matrix(data))
            written_files.append(f"projects/{slug}/02_state/knowledge_matrix.md")

    base_style_path = ensure_within(REPO_ROOT, REPO_ROOT / data.style.base_style_file)
    style_warning = ""
    if not base_style_path.exists() or base_style_path.stat().st_size <= 50:
        style_warning = f"ไฟล์สไตล์ `{data.style.base_style_file}` ยังว่างหรือยังไม่มีเนื้อหา — แนะนำไปที่แท็บ Engine Styles เพื่อเติมเนื้อหาก่อนรัน Antigravity"

    voice_warnings = detect_voice_collisions(data.characters)

    commit_prompt = (
        f"ช่วยตรวจสอบความสมบูรณ์ของไฟล์ทั้งหมดใน `projects/{slug}/` ตามโครงสร้างใน `README.md` "
        f"(เช็ก `01_bible/`, `02_state/` และเชื่อมโยงกับ `{data.style.base_style_file}`) "
        f"หากเรียบร้อยแล้วช่วย `git add projects/{slug}/` และ commit ด้วยข้อความ "
        f"`bible({slug}): initialize/update bible and ch00 state` แล้ว push ขึ้น GitHub ให้หน่อย"
    )

    extra_18 = (
        " (โปรเจกต์นี้เปิดโหมด 18+ ยึดกติกาใน `style_override.md` และวางโครงฉากสำคัญเชิงดุลอำนาจ/อารมณ์ตาม Hybrid Marker)"
        if data.mode_18plus
        else ""
    )
    director_prompt = (
        f"รับบทตาม `00_engine/roles/01_director.md`\n"
        f"อ่านไฟล์ตาม Context Recipe ของโปรเจกต์ `projects/{slug}/` ได้แก่ "
        f"`01_bible/series_bible.md`, `01_bible/relationships.md`, `02_state/current_state.md`, "
        f"`02_state/knowledge_matrix.md` และ `02_state/chapter_summaries.md`\n"
        f"ช่วยวาง Beat Sheet สำหรับตอนที่ 01 แล้วบันทึกผลลัพธ์ลงใน `projects/{slug}/03_chapters/ch_01/01_beat.md`{extra_18}"
    )

    return {
        "ok": True,
        "slug": slug,
        "written_files": written_files,
        "deleted_orphans": deleted_orphans,
        "skipped_state_due_to_lock": skipped_state,
        "state_lock": lock_info,
        "style_warning": style_warning,
        "voice_warnings": voice_warnings,
        "handoff_prompts": {
            "commit_and_verify": commit_prompt,
            "start_ch01_director": director_prompt,
        },
    }


# ---------------------------------------------------------------------------
# FastAPI Application
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(_app: FastAPI):
    (REPO_ROOT / "projects").mkdir(parents=True, exist_ok=True)
    (REPO_ROOT / "00_engine/styles/golden_samples").mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="Story Studio v3", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    return HTMLResponse(content=FRONTEND_HTML)


@app.get("/api/meta")
async def get_meta() -> dict[str, Any]:
    projects_dir = REPO_ROOT / "projects"
    projects: list[dict[str, Any]] = []
    if projects_dir.exists():
        for p in sorted(projects_dir.iterdir()):
            if p.is_dir() and not p.name.startswith("."):
                jpath = p / "project_data.json"
                title = p.name
                mode_18plus = False
                char_count = 0
                has_json = jpath.exists()
                if has_json:
                    try:
                        raw = json.loads(jpath.read_text(encoding="utf-8"))
                        title = raw.get("title") or p.name
                        mode_18plus = bool(raw.get("mode_18plus", False))
                        char_count = len(raw.get("characters", []))
                    except Exception:
                        pass
                else:
                    cdir = p / "01_bible/characters"
                    if cdir.exists():
                        char_count = len(list(cdir.glob("*.md")))
                projects.append({
                    "slug": p.name,
                    "title": title,
                    "mode_18plus": mode_18plus,
                    "character_count": char_count,
                    "has_json": has_json,
                    "is_demo": p.name.startswith("demo_"),
                    "state_lock": check_state_lock(p),
                })

    return {
        "repo_root": str(REPO_ROOT),
        "projects": projects,
        "engine_styles": inspect_engine_styles(),
        "knowledge_tags": KNOWLEDGE_TAGS,
        "adult_platforms": ADULT_PLATFORMS_DEFAULT,
    }


@app.post("/api/projects")
async def create_project(req: CreateProjectRequest) -> dict[str, Any]:
    slug = safe_slug(req.slug, "")
    if not slug:
        raise HTTPException(status_code=400, detail="กรุณาระบุชื่อ Project Slug เป็นภาษาอังกฤษ/ตัวเลข")
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if project_dir.exists() and (project_dir / "project_data.json").exists():
        raise HTTPException(status_code=409, detail=f"มีโปรเจกต์ '{slug}' อยู่แล้ว")

    ensure_project_dirs(project_dir)
    data = default_project_data(
        slug=slug,
        title=req.title.strip() or slug,
        mode_18plus=req.mode_18plus,
        character_count=req.character_count,
    )
    write_utf8_lf(
        project_dir / "project_data.json",
        json.dumps(data.model_dump(), ensure_ascii=False, indent=2),
    )
    return {
        "data": data.model_dump(),
        "state_lock": check_state_lock(project_dir),
        "orphans": list_orphan_character_files(project_dir, data.characters),
    }


@app.post("/api/projects/create-demo")
async def create_demo_project(req: CreateDemoRequest) -> dict[str, Any]:
    if req.kind == "standard":
        demo_data = build_demo_standard()
    elif req.kind == "adult":
        demo_data = build_demo_adult()
    else:
        raise HTTPException(status_code=400, detail="kind must be 'standard' or 'adult'")
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / demo_data.slug)
    already_exists = (project_dir / "project_data.json").exists()

    if already_exists and not req.overwrite:
        raw = json.loads((project_dir / "project_data.json").read_text(encoding="utf-8"))
        loaded = ProjectData.model_validate(raw)
        return {
            "created": False,
            "data": loaded.model_dump(),
            "state_lock": check_state_lock(project_dir),
            "orphans": list_orphan_character_files(project_dir, loaded.characters),
            "written_files": [],
        }

    compile_res = execute_compile(
        CompileRequest(
            data=demo_data,
            compile_bible=True,
            compile_state=True,
            force_overwrite_state=True,
            clean_orphans=True,
        )
    )
    return {
        "created": True,
        "data": demo_data.model_dump(),
        "state_lock": check_state_lock(project_dir),
        "orphans": [],
        "written_files": compile_res["written_files"],
    }


@app.delete("/api/projects/demo/{slug}")
async def delete_demo_project(slug: str) -> dict[str, Any]:
    if not slug.startswith("demo_"):
        raise HTTPException(status_code=403, detail="ลบผ่านปุ่มนี้ได้เฉพาะโปรเจกต์ตัวอย่างที่ขึ้นต้นด้วย demo_ เท่านั้น")
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail=f"ไม่พบโปรเจกต์ตัวอย่าง '{slug}'")
    shutil.rmtree(project_dir)
    return {"ok": True, "deleted": slug}


@app.get("/api/projects/{slug}")
async def load_project(slug: str) -> dict[str, Any]:
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail=f"ไม่พบโปรเจกต์ '{slug}'")
    jpath = project_dir / "project_data.json"
    if jpath.exists():
        raw = json.loads(jpath.read_text(encoding="utf-8"))
        data = ProjectData.model_validate(raw)
    else:
        cdir = project_dir / "01_bible/characters"
        existing_chars = sorted(cdir.glob("*.md")) if cdir.exists() else []
        data = default_project_data(slug=slug, title=slug, character_count=max(1, len(existing_chars) or 5))
        if existing_chars:
            data.characters = []
            for idx, cf in enumerate(existing_chars, start=1):
                code = f"C{idx:02d}"
                fslug = re.sub(r"^c\d+_", "", cf.stem, flags=re.IGNORECASE) or f"char{idx:02d}"
                data.characters.append(CharacterItem(code=code, file_slug=fslug, name=fslug))
            data.style.allowed_pov_ids = [c.code for c in data.characters]
            data.state.party_status = {c.code: PartyStatusItem() for c in data.characters}
            if data.state.secrets:
                data.state.secrets[0].statuses = {c.code: "[ไม่รู้]" for c in data.characters}
    return {
        "data": data.model_dump(),
        "state_lock": check_state_lock(project_dir),
        "orphans": list_orphan_character_files(project_dir, data.characters),
    }


@app.post("/api/projects/{slug}/save-draft")
async def save_draft(slug: str, data: ProjectData) -> dict[str, Any]:
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    ensure_project_dirs(project_dir)
    data.slug = slug
    data.updated_at = datetime.now().isoformat(timespec="seconds")
    write_utf8_lf(
        project_dir / "project_data.json",
        json.dumps(data.model_dump(), ensure_ascii=False, indent=2),
    )
    return {
        "ok": True,
        "updated_at": data.updated_at,
        "orphans": list_orphan_character_files(project_dir, data.characters),
        "voice_warnings": detect_voice_collisions(data.characters),
    }


@app.post("/api/projects/{slug}/compile")
async def compile_project(slug: str, req: CompileRequest) -> dict[str, Any]:
    req.data.slug = slug
    return execute_compile(req)


@app.get("/api/engine/file")
async def read_engine_file(rel_path: str) -> dict[str, Any]:
    target = ensure_within(REPO_ROOT / "00_engine/styles", REPO_ROOT / rel_path)
    content = read_text_safe(target)
    return {
        "rel_path": rel_path,
        "exists": target.exists(),
        "size": target.stat().st_size if target.exists() else 0,
        "content": content,
    }


@app.post("/api/engine/file")
async def save_engine_file(req: EngineFileSaveRequest) -> dict[str, Any]:
    target = ensure_within(REPO_ROOT / "00_engine/styles", REPO_ROOT / req.rel_path)
    write_utf8_lf(target, req.content)
    return {
        "ok": True,
        "rel_path": req.rel_path,
        "size": target.stat().st_size,
        "engine_styles": inspect_engine_styles(),
    }


@app.get("/api/engine/default-pen-name-b")
async def get_default_pen_name_b() -> dict[str, str]:
    return {"content": DEFAULT_PEN_NAME_B_STYLE}


@app.post("/api/engine/golden-samples")
async def create_golden_sample(req: CreateGoldenSampleRequest) -> dict[str, Any]:
    stem = safe_slug(req.filename.replace(".md", ""), "sample_new")
    fname = f"{stem}.md"
    target = ensure_within(
        REPO_ROOT / "00_engine/styles/golden_samples",
        REPO_ROOT / "00_engine/styles/golden_samples" / fname,
    )
    if target.exists():
        raise HTTPException(status_code=409, detail=f"มีไฟล์ '{fname}' อยู่แล้ว")
    title = req.title.strip() or stem
    tpl = (
        f"# Golden Sample: {title}\n\n"
        f"- **ใช้สำหรับนามปากกา:** `{req.pen_name_style}`\n"
        "- **จุดที่ต้องการให้ AI เลียนแบบ:**\n"
        "  - ความยาวประโยคและการสลับย่อหน้าสั้น-ยาว\n"
        "  - ระดับความหยาบ/สุภาพ และการใช้คำลงท้ายของตัวละคร\n"
        "  - การใช้ Action Beat คั่นบทพูดแทนคำว่า \"พูด/ตอบ/ถาม\"\n"
        "  - การตัดจบฉากแบบ Hard Cut\n"
        "- **ข้อห้าม:** ห้ามก๊อปปี้วลีหรือเหตุการณ์ในตัวอย่างนี้ไปใช้ซ้ำในนิยายจริง ให้ลอกเฉพาะจังหวะและโครงสร้างภาษาเท่านั้น\n\n"
        "---\n\n"
        "## ตัวอย่างต้นแบบ (Reference Excerpt)\n\n"
        "[วางฉากตัวอย่าง 2–3 ย่อหน้าที่ปรับเกลาด้วยมือตัวเองตรงนี้]\n"
    )
    write_utf8_lf(target, tpl)
    return {
        "ok": True,
        "rel_path": f"00_engine/styles/golden_samples/{fname}",
        "content": tpl,
        "engine_styles": inspect_engine_styles(),
    }




# ---------------------------------------------------------------------------
# Chapters Pipeline & Manuscript Export Endpoints
# ---------------------------------------------------------------------------
CHAPTER_STAGE_FILES = ["01_beat.md", "02_table_read.md", "03_draft.md", "04_final.md"]


def _inspect_chapters(project_dir: Path) -> dict[str, Any]:
    chapters_dir = project_dir / "03_chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    chapters: list[dict[str, Any]] = []
    for ch_dir in sorted(chapters_dir.iterdir()):
        if not ch_dir.is_dir() or ch_dir.name.startswith("."):
            continue
        stages: dict[str, dict[str, Any]] = {}
        for fname in CHAPTER_STAGE_FILES:
            fpath = ch_dir / fname
            if fpath.exists():
                txt = read_text_safe(fpath)
                size = fpath.stat().st_size
                stripped = txt.strip()
                non_stub = size > 60 and len(stripped.splitlines()) > 1
                char_len = len(re.sub(r"\s+", "", stripped))
                has_marker = "[INSERT_EXPLICIT_SCENE_HERE" in txt
                stages[fname] = {
                    "exists": True,
                    "size": size,
                    "filled": non_stub,
                    "char_count": char_len,
                    "has_explicit_marker": has_marker,
                    "rel_path": f"03_chapters/{ch_dir.name}/{fname}",
                }
            else:
                stages[fname] = {
                    "exists": False,
                    "size": 0,
                    "filled": False,
                    "char_count": 0,
                    "has_explicit_marker": False,
                    "rel_path": f"03_chapters/{ch_dir.name}/{fname}",
                }
        chapters.append({"name": ch_dir.name, "stages": stages})

    export_dir = project_dir / "04_export"
    export_dir.mkdir(parents=True, exist_ok=True)
    exports: list[dict[str, Any]] = []
    for ename in ["manuscript_full.md", "blurb_and_tags.md"]:
        ep = export_dir / ename
        txt = read_text_safe(ep)
        exports.append({
            "name": ename,
            "rel_path": f"04_export/{ename}",
            "size": ep.stat().st_size if ep.exists() else 0,
            "char_count": len(re.sub(r"\s+", "", txt)),
            "has_explicit_marker": "[INSERT_EXPLICIT_SCENE_HERE" in txt,
        })

    return {
        "chapters": chapters,
        "exports": exports,
        "state_lock": check_state_lock(project_dir),
    }


@app.get("/api/projects/{slug}/chapters")
async def list_chapters(slug: str) -> dict[str, Any]:
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail=f"ไม่พบโปรเจกต์ '{slug}'")
    return _inspect_chapters(project_dir)


@app.post("/api/projects/{slug}/chapters/next")
async def create_next_chapter(slug: str) -> dict[str, Any]:
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail=f"ไม่พบโปรเจกต์ '{slug}'")
    chapters_dir = project_dir / "03_chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    max_num = 0
    for d in chapters_dir.iterdir():
        if d.is_dir():
            m = re.match(r"^ch_(\d+)$", d.name)
            if m:
                max_num = max(max_num, int(m.group(1)))
    next_name = f"ch_{max_num + 1:02d}"
    next_dir = ensure_within(chapters_dir, chapters_dir / next_name)
    next_dir.mkdir(parents=True, exist_ok=True)
    for fname in CHAPTER_STAGE_FILES:
        p = next_dir / fname
        if not p.exists():
            write_utf8_lf(p, f"# {p.stem}")
    info = _inspect_chapters(project_dir)
    info["created_chapter"] = next_name
    return info


@app.get("/api/projects/{slug}/chapters/file")
async def read_chapter_file(slug: str, rel_path: str) -> dict[str, Any]:
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if not (rel_path.startswith("03_chapters/") or rel_path.startswith("04_export/") or rel_path.startswith("02_state/")):
        raise HTTPException(status_code=400, detail="อนุญาตให้อ่านเฉพาะไฟล์ใน 03_chapters/, 04_export/, หรือ 02_state/")
    target = ensure_within(project_dir, project_dir / rel_path)
    content = read_text_safe(target)
    return {
        "rel_path": rel_path,
        "exists": target.exists(),
        "size": target.stat().st_size if target.exists() else 0,
        "char_count": len(re.sub(r"\s+", "", content)),
        "has_explicit_marker": "[INSERT_EXPLICIT_SCENE_HERE" in content,
        "content": content,
    }


@app.post("/api/projects/{slug}/chapters/file")
async def save_chapter_file(slug: str, req: ChapterFileSaveRequest) -> dict[str, Any]:
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if not (req.rel_path.startswith("03_chapters/") or req.rel_path.startswith("04_export/") or req.rel_path.startswith("02_state/")):
        raise HTTPException(status_code=400, detail="อนุญาตให้บันทึกเฉพาะไฟล์ใน 03_chapters/, 04_export/, หรือ 02_state/")
    target = ensure_within(project_dir, project_dir / req.rel_path)
    write_utf8_lf(target, req.content)
    info = _inspect_chapters(project_dir)
    info["saved_rel_path"] = req.rel_path
    info["size"] = target.stat().st_size
    info["has_explicit_marker"] = "[INSERT_EXPLICIT_SCENE_HERE" in req.content
    return info


@app.post("/api/projects/{slug}/export/manuscript")
async def compile_manuscript(slug: str) -> dict[str, Any]:
    project_dir = ensure_within(REPO_ROOT / "projects", REPO_ROOT / "projects" / slug)
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail=f"ไม่พบโปรเจกต์ '{slug}'")
    title = slug
    jpath = project_dir / "project_data.json"
    if jpath.exists():
        try:
            title = json.loads(jpath.read_text(encoding="utf-8")).get("title") or slug
        except Exception:
            pass

    chapters_dir = project_dir / "03_chapters"
    merged_parts: list[str] = [f"# {title}", ""]
    included: list[str] = []
    marker_chapters: list[str] = []
    total_chars = 0

    if chapters_dir.exists():
        for ch_dir in sorted(chapters_dir.iterdir()):
            if not ch_dir.is_dir():
                continue
            final_file = ch_dir / "04_final.md"
            if not final_file.exists():
                continue
            txt = read_text_safe(final_file).strip()
            if final_file.stat().st_size <= 60 or len(txt.splitlines()) <= 1:
                continue
            if "[INSERT_EXPLICIT_SCENE_HERE" in txt:
                marker_chapters.append(ch_dir.name)
            included.append(ch_dir.name)
            total_chars += len(re.sub(r"\s+", "", txt))
            merged_parts.append(txt)
            merged_parts.append("\n---\n")

    if not included:
        raise HTTPException(
            status_code=400,
            detail="ยังไม่พบไฟล์ 04_final.md ที่มีเนื้อหาจริงใน 03_chapters/ (กรุณาเขียน/บันทึกอย่างน้อย 1 ตอนก่อนรวมเล่ม)",
        )

    # Trim trailing separator
    if merged_parts and merged_parts[-1] == "\n---\n":
        merged_parts.pop()
    full_text = "\n".join(merged_parts).strip() + "\n"
    out_file = project_dir / "04_export/manuscript_full.md"
    write_utf8_lf(out_file, full_text)

    info = _inspect_chapters(project_dir)
    info.update({
        "ok": True,
        "included_chapters": included,
        "marker_chapters": marker_chapters,
        "total_chars": total_chars,
        "output_path": f"projects/{slug}/04_export/manuscript_full.md",
        "content": full_text,
    })
    return info


# ---------------------------------------------------------------------------
# Embedded Dark/Muted Low-Glare Frontend (Offline, Zero-CDN)
# ---------------------------------------------------------------------------
FRONTEND_HTML = r"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Story Studio v3 — Story Engine Workspace</title>
<style>
  :root {
    --bg: #111317;
    --surface: #181b21;
    --card: #1f232b;
    --input: #14171c;
    --border: #2c323e;
    --border-focus: #5e81ac;
    --text: #e2e6ee;
    --muted: #8b94a6;
    --accent: #6c8ebf;
    --accent-hover: #7ea1d4;
    --success: #5d9c7c;
    --warn: #c9984c;
    --danger: #b85c6a;
    --adult: #b4556a;
    --adult-bg: rgba(180, 85, 106, 0.12);
    --radius: 8px;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100%;
    background: var(--bg); color: var(--text);
    font-family: 'Noto Sans Thai', 'Sarabun', 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: 14px; line-height: 1.55;
  }
  .layout { display: grid; grid-template-columns: 276px 1fr; height: 100vh; overflow: hidden; }
  .sidebar {
    background: var(--surface); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; padding: 16px; gap: 12px; overflow-y: auto;
  }
  .brand { display: flex; align-items: center; justify-content: space-between; }
  .brand h1 { font-size: 16px; margin: 0; font-weight: 700; letter-spacing: 0.3px; }
  .badge {
    font-size: 11px; padding: 2px 8px; border-radius: 999px;
    background: #262b36; color: var(--muted); border: 1px solid var(--border);
  }
  .badge.adult { background: var(--adult-bg); color: #e295a5; border-color: var(--adult); }
  .badge.warn { background: rgba(201,152,76,0.14); color: #e3b973; border-color: var(--warn); }
  .badge.ok { background: rgba(93,156,124,0.14); color: #8cd1ae; border-color: var(--success); }

  .project-box {
    background: var(--card); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 10px; display: flex; flex-direction: column; gap: 8px;
  }
  .nav-group { display: flex; flex-direction: column; gap: 4px; }
  .nav-label { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.6px; margin: 6px 4px 2px; }
  .nav-btn {
    background: transparent; color: var(--text); border: 1px solid transparent;
    border-radius: var(--radius); padding: 8px 10px; text-align: left; cursor: pointer;
    display: flex; align-items: center; justify-content: space-between; font-size: 13px;
    transition: background 0.15s, border-color 0.15s;
  }
  .nav-btn:hover { background: var(--card); }
  .nav-btn.active { background: #232936; border-color: var(--accent); color: #ffffff; font-weight: 600; }
  .nav-btn.adult-active { background: var(--adult-bg); border-color: var(--adult); color: #f5c6cf; }

  .sidebar-footer { margin-top: auto; display: flex; flex-direction: column; gap: 8px; padding-top: 12px; border-top: 1px solid var(--border); }

  .main { display: flex; flex-direction: column; height: 100vh; overflow: hidden; }
  .topbar {
    background: var(--surface); border-bottom: 1px solid var(--border);
    padding: 12px 24px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
  }
  .topbar-title { font-size: 15px; font-weight: 600; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .topbar-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

  .content { flex: 1; overflow-y: auto; padding: 22px 26px 80px; }
  .container { max-width: 1060px; margin: 0 auto; display: flex; flex-direction: column; gap: 18px; }

  .card {
    background: var(--card); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 18px; display: flex; flex-direction: column; gap: 14px;
  }
  .card.adult-card { border-color: rgba(180, 85, 106, 0.55); background: linear-gradient(180deg, rgba(180,85,106,0.06), var(--card) 90px); }
  .card-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; border-bottom: 1px solid var(--border); padding-bottom: 10px; flex-wrap: wrap; }
  .card-head h2 { font-size: 15px; margin: 0; font-weight: 600; display: flex; align-items: center; gap: 8px; }
  .card-sub { font-size: 12.5px; color: var(--muted); margin: 0; }

  .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
  @media (max-width: 900px) {
    .layout { grid-template-columns: 1fr; }
    .sidebar { display: none; }
    .grid-2, .grid-3 { grid-template-columns: 1fr; }
  }

  .field { display: flex; flex-direction: column; gap: 5px; }
  .field label { font-size: 12.5px; color: #b8c0cf; font-weight: 500; }
  .label-row { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .label-left { display: inline-flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .req-tag {
    font-size: 10px; padding: 1px 6px; border-radius: 4px; font-weight: 600; letter-spacing: 0.2px;
  }
  .req-tag.req { background: rgba(108,142,191,0.18); color: #9fc0ee; border: 1px solid rgba(108,142,191,0.45); }
  .req-tag.opt { background: rgba(139,148,166,0.12); color: #8b94a6; border: 1px solid rgba(139,148,166,0.28); }
  .help-btn {
    width: 20px; height: 20px; border-radius: 50%; flex-shrink: 0;
    border: 1px solid var(--border); background: #262c38; color: #b7c4dc;
    font-size: 11.5px; font-weight: 700; cursor: pointer; display: inline-flex;
    align-items: center; justify-content: center; padding: 0; line-height: 1;
    transition: background 0.15s, border-color 0.15s, color 0.15s;
  }
  .help-btn:hover { background: var(--accent); border-color: var(--accent); color: #0e1116; }

  input[type="text"], input[type="number"], input[type="search"], select, textarea {
    width: 100%; background: var(--input); color: var(--text);
    border: 1px solid var(--border); border-radius: 6px; padding: 8px 10px;
    font-family: inherit; font-size: 13.5px; outline: none; transition: border-color 0.15s;
  }
  input::placeholder, textarea::placeholder { color: #5b6475; }
  input:focus, select:focus, textarea:focus { border-color: var(--border-focus); }
  textarea { resize: vertical; min-height: 70px; }
  textarea.code-editor { font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 13px; min-height: 460px; line-height: 1.6; }

  .btn {
    background: #282e3a; color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 7px 12px; font-size: 13px; cursor: pointer;
    font-family: inherit; font-weight: 500; transition: background 0.15s, border-color 0.15s;
  }
  .btn:hover { background: #323947; }
  .btn-primary { background: var(--accent); border-color: var(--accent); color: #0e1116; font-weight: 600; }
  .btn-primary:hover { background: var(--accent-hover); }
  .btn-success { background: var(--success); border-color: var(--success); color: #0e1116; font-weight: 600; }
  .btn-danger { background: transparent; border-color: rgba(184,92,106,0.5); color: #e295a5; }
  .btn-danger:hover { background: rgba(184,92,106,0.16); }
  .btn-adult { background: var(--adult); border-color: var(--adult); color: #fff; font-weight: 600; }
  .btn-sm { padding: 4px 9px; font-size: 12px; }

  .banner {
    padding: 10px 14px; border-radius: var(--radius); font-size: 13px;
    border: 1px solid var(--border); background: #222731; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .banner.warn { border-color: var(--warn); background: rgba(201,152,76,0.1); color: #ebd09d; }
  .banner.adult { border-color: var(--adult); background: var(--adult-bg); color: #f1c4cd; }
  .banner.ok { border-color: var(--success); background: rgba(93,156,124,0.1); color: #a7dfc1; }

  .switch-row {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    background: var(--input); border: 1px solid var(--border); border-radius: 6px; padding: 8px 12px;
  }
  .checkbox-group { display: flex; flex-wrap: wrap; gap: 8px; }
  .chip {
    display: inline-flex; align-items: center; gap: 6px; padding: 5px 10px;
    border-radius: 6px; border: 1px solid var(--border); background: var(--input);
    cursor: pointer; font-size: 12.5px; user-select: none;
  }
  .chip input { margin: 0; accent-color: var(--accent); }

  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { border: 1px solid var(--border); padding: 7px 8px; text-align: left; vertical-align: top; }
  th { background: #171a20; color: var(--muted); font-weight: 600; font-size: 12px; }
  .table-wrap { overflow-x: auto; }

  .row-item { display: flex; gap: 8px; align-items: center; }
  .row-item > input { flex: 1; }

  .char-tabs { display: flex; flex-wrap: wrap; gap: 6px; }
  .char-tab {
    padding: 6px 12px; border-radius: 6px; background: var(--input);
    border: 1px solid var(--border); color: var(--text); cursor: pointer; font-size: 13px;
  }
  .char-tab.active { border-color: var(--accent); background: #242c3b; font-weight: 600; }

  .step-nav { display: flex; justify-content: space-between; margin-top: 6px; }

  .toast {
    position: fixed; bottom: 20px; right: 24px; background: #252b37; color: var(--text);
    border: 1px solid var(--accent); padding: 10px 16px; border-radius: 8px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.45); opacity: 0; pointer-events: none;
    transition: opacity 0.2s; z-index: 1000; max-width: 440px;
  }
  .toast.show { opacity: 1; }

  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(0,0,0,0.68);
    display: none; align-items: center; justify-content: center; z-index: 900; padding: 20px;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
    width: 100%; max-width: 720px; max-height: 88vh; overflow-y: auto; padding: 20px;
    display: flex; flex-direction: column; gap: 14px;
  }
  pre.prompt-box {
    background: var(--input); border: 1px solid var(--border); border-radius: 6px;
    padding: 12px; white-space: pre-wrap; word-break: break-word; font-family: inherit;
    font-size: 13px; margin: 0; color: #dbe2f0;
  }
  .help-box-section {
    background: var(--input); border: 1px solid var(--border); border-radius: 6px;
    padding: 10px 12px; display: flex; flex-direction: column; gap: 4px;
  }
  .help-box-label { font-size: 11px; color: var(--accent); font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; }
  .glossary-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  @media (max-width: 900px) { .glossary-grid { grid-template-columns: 1fr; } }
  .glossary-item {
    background: var(--input); border: 1px solid var(--border); border-radius: 8px;
    padding: 12px; display: flex; flex-direction: column; gap: 6px;
  }
  .glossary-item h4 { margin: 0; font-size: 13.5px; color: #ffffff; display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .glossary-ex { font-size: 12px; color: #a7dfc1; background: rgba(93,156,124,0.08); border-left: 2px solid var(--success); padding: 6px 8px; border-radius: 4px; }
  .workflow-steps { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
  @media (max-width: 900px) { .workflow-steps { grid-template-columns: 1fr; } }
  .wf-card { background: var(--input); border: 1px solid var(--border); border-radius: 8px; padding: 12px; display: flex; flex-direction: column; gap: 6px; }
  .wf-num { font-size: 11px; font-weight: 700; color: var(--accent); }
  .readiness-list { display: flex; flex-wrap: wrap; gap: 8px; }
  .readiness-pill {
    font-size: 12px; padding: 4px 10px; border-radius: 6px; cursor: pointer;
    border: 1px solid var(--border); background: var(--input); color: var(--text);
  }
  .readiness-pill.done { border-color: rgba(93,156,124,0.5); color: #8cd1ae; }
  .readiness-pill.todo { border-color: rgba(201,152,76,0.55); color: #e3b973; }
  .dot-row { display: inline-flex; gap: 3px; margin-left: 6px; vertical-align: middle; }
  .dot { width: 7px; height: 7px; border-radius: 50%; background: #363d4d; display: inline-block; }
  .dot.on { background: var(--success); }
  .dot.warn { background: var(--warn); }
  .muted { color: var(--muted); font-size: 12px; }
</style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    <div class="brand">
      <h1>Story Studio v3</h1>
      <span id="modeBadge" class="badge">Standard</span>
    </div>

    <div class="project-box">
      <div class="field">
        <label>โปรเจกต์ปัจจุบัน</label>
        <select id="projectSelect" onchange="onSelectProject(this.value)"></select>
      </div>
      <div style="display:flex; gap:6px;">
        <button class="btn btn-sm" style="flex:1;" onclick="openNewProjectModal()">+ เรื่องใหม่</button>
        <button class="btn btn-sm" style="flex:1;" onclick="switchTab('guide')">ดู Demo / คู่มือ</button>
      </div>
    </div>

    <div class="nav-group">
      <div class="nav-label">ขั้นตอนเตรียมข้อมูลโปรเจกต์</div>
      <button class="nav-btn active" data-tab="step1" onclick="switchTab('step1')"><span>1. โปรเจกต์ & โหมด</span></button>
      <button class="nav-btn" data-tab="step2" onclick="switchTab('step2')"><span>2. Series Bible</span></button>
      <button class="nav-btn" data-tab="step3" onclick="switchTab('step3')"><span>3. Style & 18+</span></button>
      <button class="nav-btn" data-tab="step4" onclick="switchTab('step4')"><span>4. ตัวละคร</span><span id="charCountBadge" class="badge">0</span></button>
      <button class="nav-btn" data-tab="step5" onclick="switchTab('step5')"><span>5. ความสัมพันธ์ & สรรพนาม</span></button>
      <button class="nav-btn" data-tab="step6" onclick="switchTab('step6')"><span>6. สถานะ ch_00 & ความลับ</span></button>
    </div>

    <div class="nav-group">
      <div class="nav-label">สายพานผลิตตอน & ส่งออก</div>
      <button class="nav-btn" data-tab="chapters" onclick="switchTab('chapters')"><span>จัดการตอน & รวมเล่ม</span><span id="chapterCountBadge" class="badge">0</span></button>
    </div>

    <div class="nav-group">
      <div class="nav-label">เครื่องยนต์ & คู่มือ</div>
      <button class="nav-btn" data-tab="engine" onclick="switchTab('engine')"><span>Engine Styles & Samples</span></button>
      <button class="nav-btn" data-tab="guide" onclick="switchTab('guide')"><span>คู่มือ & คำศัพท์มือใหม่</span><span class="badge ok">?</span></button>
    </div>

    <div class="sidebar-footer">
      <button class="btn" onclick="saveDraft()">บันทึก Draft (Ctrl+S)</button>
      <button class="btn btn-primary" onclick="openCompileModal()">Compile เป็นไฟล์ .md</button>
      <div class="muted" id="repoRootLabel" style="word-break: break-all;"></div>
    </div>
  </aside>

  <main class="main">
    <header class="topbar">
      <div class="topbar-title">
        <span id="headerTitle">Story Studio v3</span>
        <span id="lockBadge" class="badge warn" style="display:none;">State Locked</span>
        <span id="dirtyBadge" class="badge warn" style="display:none;">ยังไม่บันทึก</span>
      </div>
      <div class="topbar-actions">
        <button class="btn btn-sm" onclick="switchTab('guide')">? คู่มือ & ตัวอย่าง</button>
        <button class="btn btn-sm" onclick="saveDraft()">บันทึก JSON</button>
        <button class="btn btn-primary btn-sm" onclick="openCompileModal()">Compile & ส่งต่อ Antigravity</button>
      </div>
    </header>

    <div class="content">
      <div id="appContent" class="container"></div>
    </div>
  </main>
</div>

<!-- Field Help Modal -->
<div id="helpModal" class="modal-backdrop" onclick="if(event.target===this) closeModal('helpModal')">
  <div class="modal" style="max-width: 560px;">
    <div class="card-head">
      <h2 id="helpModalTitle">คำอธิบายช่องกรอก</h2>
      <button class="btn btn-sm" onclick="closeModal('helpModal')">ปิด (Esc)</button>
    </div>
    <div id="helpModalBody" style="display:flex; flex-direction:column; gap:10px;"></div>
  </div>
</div>

<!-- New Project Modal -->
<div id="newProjectModal" class="modal-backdrop" onclick="if(event.target===this) closeModal('newProjectModal')">
  <div class="modal" style="max-width: 480px;">
    <div class="card-head">
      <h2>สร้างโปรเจกต์นิยายใหม่</h2>
      <button class="btn btn-sm" onclick="closeModal('newProjectModal')">ปิด</button>
    </div>
    <div class="field">
      <label>Project Slug (ภาษาอังกฤษ ไม่มีเว้นวรรค เช่น 02_neon_debt)</label>
      <input type="text" id="npSlug" placeholder="02_neon_debt" />
    </div>
    <div class="field">
      <label>ชื่อเรื่อง (ไทยหรืออังกฤษ)</label>
      <input type="text" id="npTitle" placeholder="ชื่อนิยายเรื่องใหม่" />
    </div>
    <div class="grid-2">
      <div class="field">
        <label>จำนวนตัวละครหลักเริ่มต้น (1–12)</label>
        <input type="number" id="npCharCount" min="1" max="12" value="5" />
      </div>
      <div class="field">
        <label>โหมดเนื้อหา</label>
        <label class="chip" style="height: 36px;">
          <input type="checkbox" id="np18" /> เปิดโหมด 18+ / ดราม่าเข้มข้น
        </label>
      </div>
    </div>
    <div style="display:flex; justify-content:flex-end; gap:8px;">
      <button class="btn" onclick="closeModal('newProjectModal')">ยกเลิก</button>
      <button class="btn btn-primary" onclick="submitNewProject()">สร้างโปรเจกต์</button>
    </div>
  </div>
</div>

<!-- Compile & Handoff Modal -->
<div id="compileModal" class="modal-backdrop" onclick="if(event.target===this) closeModal('compileModal')">
  <div class="modal">
    <div class="card-head">
      <h2>Compile ไฟล์ .md และส่งต่อให้ Antigravity</h2>
      <button class="btn btn-sm" onclick="closeModal('compileModal')">ปิด</button>
    </div>
    <div id="compileWarnings"></div>
    <div class="grid-2">
      <label class="chip"><input type="checkbox" id="cmpBible" checked /> Compile โฟลเดอร์ <code>01_bible/</code> (Bible, Style, Relationships, Characters)</label>
      <label class="chip"><input type="checkbox" id="cmpState" checked /> Compile โฟลเดอร์ <code>02_state/</code> (<code>current_state.md</code>, <code>knowledge_matrix.md</code>)</label>
    </div>
    <label class="chip"><input type="checkbox" id="cmpOrphans" checked /> ลบไฟล์ตัวละครเก่าที่ไม่ได้ใช้งานแล้วอัตโนมัติ (<span id="orphanPreview">0 ไฟล์</span>)</label>
    <div id="forceStateWrap" style="display:none;">
      <div class="banner warn">
        <span>พบตอนที่เขียนจบแล้วใน <code>03_chapters/</code> ระบบจึงล็อก <code>02_state/</code> ไว้เพื่อกันเขียนทับข้อมูลล่าสุดจาก Antigravity</span>
        <label class="chip"><input type="checkbox" id="cmpForceState" /> ปลดล็อกเพื่อทับ <code>02_state/</code></label>
      </div>
    </div>
    <div style="display:flex; justify-content:flex-end; gap:8px;">
      <button class="btn" onclick="closeModal('compileModal')">ยกเลิก</button>
      <button class="btn btn-primary" onclick="runCompile()">เริ่ม Compile ไฟล์ทั้งหมด</button>
    </div>
    <div id="compileResultBox" style="display:none; flex-direction:column; gap:12px;"></div>
  </div>
</div>

<!-- New Golden Sample Modal -->
<div id="newSampleModal" class="modal-backdrop" onclick="if(event.target===this) closeModal('newSampleModal')">
  <div class="modal" style="max-width: 460px;">
    <div class="card-head">
      <h2>สร้างไฟล์ Golden Sample ใหม่</h2>
      <button class="btn btn-sm" onclick="closeModal('newSampleModal')">ปิด</button>
    </div>
    <div class="field">
      <label>ชื่อไฟล์ (ภาษาอังกฤษ เช่น sample_02)</label>
      <input type="text" id="gsFilename" placeholder="sample_02" />
    </div>
    <div class="field">
      <label>หัวข้อ / โทนของตัวอย่าง</label>
      <input type="text" id="gsTitle" placeholder="Quiet Tension / Gritty Dialogue" />
    </div>
    <div class="field">
      <label>ใช้สำหรับไฟล์สไตล์</label>
      <select id="gsPenStyle">
        <option value="pen_name_A_style.md">pen_name_A_style.md</option>
        <option value="pen_name_B_style.md">pen_name_B_style.md (18+)</option>
      </select>
    </div>
    <div style="display:flex; justify-content:flex-end; gap:8px;">
      <button class="btn" onclick="closeModal('newSampleModal')">ยกเลิก</button>
      <button class="btn btn-primary" onclick="submitNewSample()">สร้างไฟล์</button>
    </div>
  </div>
</div>

<div id="toast" class="toast"></div>

<script>
// ---------------------------------------------------------------------------
// Comprehensive Help Dictionary (? Button & Glossary)
// ---------------------------------------------------------------------------
const FIELD_HELP = {
  slug: {
    cat: 'โครงเรื่อง',
    title: 'Project Slug (รหัสชื่อโฟลเดอร์)',
    meaning: 'ชื่อโฟลเดอร์ภาษาอังกฤษตัวพิมพ์เล็ก ไม่มีเว้นวรรค เพื่อใช้เป็นพาธเก็บไฟล์ใน Git และให้ Antigravity อ้างอิงได้แม่นยำ',
    tip: 'ใส่เลขลำดับนำหน้าเพื่อให้เรียงสวยงาม เช่น 01_, 02_',
    example: '01_glass_vault, 02_neon_debt',
  },
  mode_18plus: {
    cat: 'โหมด 18+',
    title: 'โหมดนิยาย 18+ / ดราม่าความสัมพันธ์เข้มข้น',
    meaning: 'สวิตช์เปิดชุดเครื่องมือเสริม ได้แก่ สลับสไตล์หลักไป pen_name_B_style.md, เลือกระดับความเข้มข้น (Heat Tier), กติกาแพลตฟอร์มเป้าหมาย, ตัวคั่น Hybrid Marker และมิเตอร์ความใกล้ชิด',
    tip: 'สามารถเปิด-ปิดได้ตลอดเวลา และแยกนามปากกาให้ชัดระหว่างงานทั่วไปกับงานเรตสูง',
    example: 'เปิดใช้งานเมื่อเขียนแนวโรแมนติก-ดราม่าเข้มข้นหรือนิยายติดเรต 18+/20+/25+',
  },
  logline: {
    cat: 'โครงเรื่อง',
    title: 'Logline (คำโปรยแก่นเรื่อง 1–2 ประโยค)',
    meaning: 'สรุปหัวใจของทั้งเรื่องให้จบใน 1–2 ประโยค ด้วยสูตร: [ตัวเอกเป็นใคร] + [เจอวิกฤตอะไร] + [ต้องทำอะไร] + [เดิมพันถ้าพลาดคืออะไร]',
    tip: 'ยิ่งชัด AI ยิ่งไม่พาเนื้อเรื่องออกทะเล หลีกเลี่ยงคำกว้างๆ อย่าง "การผจญภัยสุดตื่นเต้น"',
    example: 'ทีมเก็บกู้ข้อมูล 4 คนต้องเจาะห้องนิรภัยใต้น้ำภายใน 48 ชม. ก่อนหลักฐานปลอมจะส่งพวกเขาเข้าคุกแทนผู้ว่าจ้าง',
  },
  central_conflict: {
    cat: 'โครงเรื่อง',
    title: 'Central Conflict (ความขัดแย้งหลัก)',
    meaning: 'แรงต้านที่ทำให้ตัวเอกทำเป้าหมายสำเร็จง่ายๆ ไม่ได้ มักเป็นความขัดแย้งระหว่างเป้าหมายกลุ่มกับอุปสรรคใหญ่หรือคนกันเอง',
    tip: 'นิยายที่สนุกต้องมีแรงต้านทั้ง "ข้างนอก" (ศัตรู/เวลา) และ "ข้างใน" (ความระแวงกันเอง)',
    example: 'ต้องร่วมมือกันเจาะระบบให้ทันเวลา ทั้งที่รู้ว่ามี 1 คนในทีมแอบรับเงินจากศัตรู',
  },
  theme: {
    cat: 'โครงเรื่อง',
    title: 'Theme (ธีม / คำถามหลักของเรื่อง)',
    meaning: 'คำถามเชิงอารมณ์หรือศีลธรรมที่เรื่องนี้ชวนคนอ่านคิด (ไม่ใช่คำสอนตรงๆ แบบนิทานอีสป)',
    tip: 'เขียนเป็นประโยคคำถามจะช่วยให้ AI ไม่เผลอเขียนเทศนาสั่งสอนท้ายตอน',
    example: 'ความไว้ใจมีราคาเท่าไหร่ เมื่อทุกคนต่างถือมีดซ่อนไว้ข้างหลัง?',
  },
  atmosphere: {
    cat: 'โครงเรื่อง',
    title: 'Atmosphere & Visual Palette (บรรยากาศและโทนภาพ)',
    meaning: 'ภาพจำ แสง สี กลิ่น และเสียงประจำโลกเรื่องนี้ เพื่อให้บทบรรยายทุกตอนมีอารมณ์เป็นเอกภาพ',
    tip: 'ระบุรายละเอียดจับต้องได้ 3–4 อย่าง แทนการเขียนแค่คำว่า "มืดมน" หรือ "โรแมนติก"',
    example: 'ฝนตกชื้น แสงนีออนขาวซีด กลิ่นกาแฟดำค้างคืน เสียงพัดลมเซิร์ฟเวอร์หึ่งตลอดเวลา',
  },
  hard_rules: {
    cat: 'โครงเรื่อง',
    title: 'Hard Rules & Limitations (กฎเหล็กของโลก)',
    meaning: 'ข้อจำกัดที่ "ทำไม่ได้เด็ดขาด" หรือ "ราคาที่ต้องจ่าย" เพื่อกัน AI เสกพลังพิเศษหรือทางออกลอยๆ มาช่วยตัวเอกง่ายเกินไป',
    tip: 'ใส่ตัวเลขหรือเงื่อนไขชัดๆ เช่น จำกัดเวลา จำกัดจำนวนครั้ง หรือผลข้างเคียง',
    example: 'เจาะเครือข่ายได้นานสุด 4 นาที ถ้าเกินเครื่องจะช็อตและตัดสัญญาณทั้งทีม',
  },
  factions: {
    cat: 'โครงเรื่อง',
    title: 'Factions & Antagonists (ฝ่ายตรงข้าม / ขั้วอำนาจ)',
    meaning: 'กลุ่มอิทธิพลหรือตัวร้ายที่มีเป้าหมายขัดกับตัวเอก พร้อมระบุจุดแข็งและจุดอ่อนเพื่อให้ตัวเอกเอาชนะได้อย่างมีเหตุผล',
    tip: 'ตัวร้ายที่ดีต้องมี "เหตุผลในมุมของตัวเอง" และมี "จุดอ่อนจริง" ไม่ใช่เก่งไร้เทียมทาน',
    example: 'บริษัท Aurora — คุมกล้องท่าเรือทั้งหมด แต่ระบบไฟสำรองต้องสลับวงจรทุกเที่ยงคืน 90 วินาที',
  },
  master_arc: {
    cat: 'โครงเรื่อง',
    title: 'Master Story Arc (โครงเรื่องหลัก 5 จุด)',
    meaning: 'หมุดหมายสำคัญตั้งแต่ต้นจนจบ: (1) Inciting Incident เหตุการณ์บังคับเริ่มเรื่อง, (2) Act 1 ปูแรงปะทะ, (3) Midpoint จุดพลิกเกมกลางเรื่อง, (4) All Is Lost จุดตกต่ำสุดที่เหมือนจะแพ้, (5) Climax การตัดสินใจครั้งสุดท้าย',
    tip: 'มือใหม่ไม่ต้องเขียนละเอียดทุกตอน เขียนแค่ 1–2 ประโยคต่อหมุดหมายก็พอให้ Director วางแผนได้แล้ว',
    example: 'Midpoint: เจาะเข้าห้องนิรภัยได้แต่พบว่ารายชื่อเหยื่อมีน้องสาวของคนในทีมอยู่ด้วย',
  },
  canon_locks: {
    cat: 'โครงเรื่อง',
    title: 'Canon Locks (ข้อเท็จจริงห้ามเปลี่ยนกลางทาง)',
    meaning: 'เงื่อนไขถาวรที่ห้าม AI แอบแก้ย้อนหลัง (Retcon) ไม่ว่าจะเขียนไปกี่สิบตอนแล้วก็ตาม',
    tip: 'ใส่จุดสำคัญที่ AI มักลืม เช่น บาดแผลถาวร อายุตัวละคร หรือกติกาการจบเรื่อง',
    example: 'คินข้อมือซ้ายบาดเจ็บถาวร จับของหนักไม่ได้ / ห้ามทำให้ระบบแฮ็กดูเหมือนเวทมนตร์',
  },
  adult_platforms: {
    cat: 'โหมด 18+',
    title: '18+ Platform & Compliance Guard',
    meaning: 'ล็อกแพลตฟอร์มเป้าหมาย (เช่น readAwrite, MEB, KDP, Kobo, DLsite) และเงื่อนไขความปลอดภัยลงใน Bible เพื่อให้ AI คุมระดับภาษาและไม่ผิดกฎเว็บขาย',
    tip: 'หลีกเลี่ยงช่องทางที่แบนงานเรต 18+ (เช่น Gumroad หรือ PayPal ส่วนตัว) และตรวจกฎเรต/หน้าปกของแต่ละเว็บก่อนลงขาย',
    example: 'เลือก readAwrite + MEB สำหรับนิยายไทย หรือ KDP + Kobo สำหรับภาษาอังกฤษ',
  },
  base_style: {
    cat: 'คุมภาษา & Anti-Slop',
    title: 'Base Style Guide & Golden Samples',
    meaning: 'ไฟล์กฎหลักที่คุมจังหวะภาษาไทย (เช่น สลับประโยคสั้น-ยาว, ละประธาน, ตัดคำคลิเช่) และ Golden Sample คือฉากสั้นๆ ที่คุณเกลาเองเพื่อให้ AI เลียนแบบจังหวะ',
    tip: 'โหมดปกติใช้ pen_name_A_style.md โหมด 18+ ใช้ pen_name_B_style.md และควรมี Golden Sample อย่างน้อย 1 ไฟล์',
    example: 'เลือก pen_name_A_style.md + ติ๊ก sample_01.md',
  },
  pov_rules: {
    cat: 'คุมภาษา & Anti-Slop',
    title: 'POV & Locked-Out POV (มุมมองเล่าเรื่อง)',
    meaning: 'POV คือสายตาที่คนอ่านใช้มองฉากนั้น (เช่น เห็นเฉพาะความคิดของ C01 ห้ามกระโดดเข้าหัว C02 กลางฉาก) ส่วน Locked-Out POV คือตัวละครที่ "ห้ามเข้าหัวเด็ดขาด" เพื่อเก็บความลับให้คนอ่านลุ้น',
    tip: 'การล็อกตัวร้ายหรือตัวละครลึกลับไว้ใน Locked-Out POV จะทำให้เรื่องน่าติดตามขึ้นมาก',
    example: 'อนุญาต POV: C01, C02 / ห้ามเข้าหัว (Locked-Out): C04 เพื่อไม่ให้คนอ่านรู้แผนลับของมัน',
  },
  heat_tier: {
    cat: 'โหมด 18+',
    title: 'Heat Tier (ระดับอุณหภูมิฉาก)',
    meaning: 'ตัวกำหนดเพดานความเข้มข้น: Tier 1 เน้นแรงดึงดูดและสัมผัสตัดฉากตรงเส้นแบ่ง, Tier 2 เข้มข้นโดยใช้อารมณ์นำ, Tier 3 ดิบตรงกระชับตามนิสัยจริง',
    tip: 'เลือกให้ตรงกับเรตที่ตั้งใจลงขาย (เช่น readAwrite 18+ เหมาะกับ Tier 1, เรตสูงกว่าเหมาะกับ Tier 2–3)',
    example: 'Tier 1: 18+ เน้นแรงดึงดูด การสัมผัส จังหวะหายใจ และ Subtext',
  },
  hybrid_marker: {
    cat: 'โหมด 18+',
    title: 'Hybrid Cloud/Local Scene Marker',
    meaning: 'ตัวช่วยสำหรับงานที่ต้องใช้ Cloud AI ร่วมกับผู้เขียน/Local LLM เมื่อเปิดไว้ `03_drafter.md` จะเขียนฉากปูอารมณ์จนตึงสุดแล้ววางป้าย `[INSERT_EXPLICIT_SCENE_HERE]` ข้ามไปเขียน Aftermath ต่อ เพื่อให้คุณเติมช่วงแกนกลางได้โดยโทนไม่สะดุด',
    tip: 'แนะนำให้เปิดไว้เสมอถ้าใช้ Cloud AI ช่วยเขียนนิยายสายเรตสูง',
    example: '[INSERT_EXPLICIT_SCENE_HERE: จบที่ C01 ยอมเปิดเผยความลับแรกหลังความตึงเครียดแตกออก]',
  },
  world_lexicon: {
    cat: 'คุมภาษา & Anti-Slop',
    title: 'World Lexicon & Immersion Breakers',
    meaning: 'Lexicon คือศัพท์เฉพาะ/คำสแลงที่คนในโลกเรื่องนี้ใช้จริง ส่วน Immersion Breakers คือคำที่ห้ามหลุดออกมาเพราะจะทำให้คนอ่านหลุดอารมณ์ (เช่น ศัพท์ยุคใหม่ในเรื่องย้อนยุค)',
    tip: 'ใส่แค่คำที่ใช้บ่อย 2–6 คำก็พอ ไม่ต้องทำพจนานุกรมยาวเหยียด',
    example: 'ใช้คำว่า "กระจก" แทนเซิร์ฟเวอร์ / ห้ามใช้คำว่า "พลังเวท" ในเรื่องไซไฟ',
  },
  formatting_conv: {
    cat: 'คุมภาษา & Anti-Slop',
    title: 'Formatting Conventions (มาตรฐานสัญลักษณ์)',
    meaning: 'ตกลงรูปแบบการเขียนความคิดในใจ ข้อความแชท และฉากย้อนอดีตให้เหมือนกันทุกตอน จะได้ไม่เสียเวลาจัดหน้าใหม่ตอนรวมเล่ม E-book',
    tip: 'แนะนำให้ความคิดในใจผสานไปกับบทบรรยาย (Free Indirect Speech) อ่านลื่นกว่าใส่ตัวเอียงเยอะๆ',
    example: 'แชท/วิทยุใช้ [ข้อความ] และคั่นฉากด้วย --- เสมอ',
  },
  project_blacklist: {
    cat: 'คุมภาษา & Anti-Slop',
    title: 'Project-Specific Blacklist (บัญชีดำเฉพาะเรื่อง)',
    meaning: 'คำซ้ำซากประจำแนวเรื่องนี้ที่อยากสั่งแบนเพิ่ม นอกเหนือจากไฟล์ anti_slop_blacklist.md กลาง',
    tip: 'ถ้าลองรันตอนที่ 1 แล้วเห็น AI ชอบใช้คำไหนซ้ำๆ ให้กลับมาเติมใส่ช่องนี้ทันที',
    example: 'สายตาคมกริบดุจเหยี่ยว / เสียงคีย์บอร์ดดังรัวเป็นจังหวะดนตรี',
  },
  char_contradiction: {
    cat: 'ตัวละคร',
    title: 'Internal Contradiction (ความขัดแย้งในตัวเอง)',
    meaning: 'นิสัย 2 ด้านที่ย้อนแย้งกันในตัวละครเดียว เป็นเคล็ดลับอันดับ 1 ที่ทำให้ตัวละครดูเหมือนคนจริง ไม่แบนเหมือนหุ่นยนต์',
    tip: 'ใช้สูตร "ภายนอกดูเป็น X ... แต่ลึกๆ กลับทำ Y"',
    example: 'ปากร้ายไม่แคร์ใคร แต่แอบเขียนสคริปต์สำรองช่วยชีวิตเพื่อนไว้เงียบๆ',
  },
  want_vs_need: {
    cat: 'ตัวละคร',
    title: 'Want (เป้าหมายภายนอก) vs Need (ความต้องการลึกๆ)',
    meaning: 'Want คือสิ่งที่ตัวละครคิดและพูดว่าตัวเองอยากได้ (เช่น เงิน 3 ล้าน) ส่วน Need คือปมในใจที่เจ้าตัวไม่รู้ตัวว่าต้องการจริงๆ เพื่อให้ชีวิตดีขึ้น (เช่น กล้าไว้ใจคนอื่นอีกครั้ง)',
    tip: 'ความสนุกของนิยายเกิดตอนที่ตัวละครต้องเลือกระหว่าง Want กับ Need ในช่วงท้ายเรื่อง',
    example: 'Want: ได้เงินก้อนสุดท้ายแล้วเลิกวงการ / Need: ยอมรับว่าตัวเองไม่ได้อยู่คนเดียวอีกแล้ว',
  },
  flaw_hardline: {
    cat: 'ตัวละคร',
    title: 'Fatal Flaw (ข้อเสียหลัก) & Hard Line (เส้นแดง)',
    meaning: 'Fatal Flaw คือนิสัยเสียที่ทำให้ตัวละครหรือทีมซวยจริงในเรื่อง ส่วน Hard Line คือสิ่งเดียวที่ต่อให้จนตรอกแค่ไหนตัวละครนี้ก็จะไม่ยอมทำเด็ดขาด',
    tip: 'AI ชอบเขียนตัวเอกให้สมบูรณ์แบบ การกรอก Fatal Flaw ที่ชัดจะบังคับให้เกิดดราม่าธรรมชาติ',
    example: 'Flaw: ชอบกั๊กข้อมูลไว้คนเดียว / Hard Line: ไม่ขายเพื่อนร่วมทีมให้ตำรวจเด็ดขาด',
  },
  strict_costs: {
    cat: 'ตัวละคร',
    title: 'Strict Costs (ข้อจำกัดและราคาที่ต้องจ่าย)',
    meaning: 'จุดอ่อนหรือเงื่อนไขที่มากับความเก่งของตัวละคร เพื่อไม่ให้ตัวละครเก่งเวอร์ (Overpowered) แก้ปัญหาได้ง่ายเกินไป',
    tip: 'ทุกความสามารถเด่นควรมี 1 ข้อจำกัดคู่กันเสมอ',
    example: 'เจาะระบบเก่งมาก แต่ต้องต่อสายใกล้เป้าหมายและแพ้ที่แคบมืดสนิท',
  },
  voice_dna: {
    cat: 'ตัวละคร',
    title: 'Voice & Dialogue DNA (ลายเซ็นการพูด)',
    meaning: 'ตัวกำหนดวิธีพูดเฉพาะตัว (จังหวะประโยค + คำลงท้าย + สิ่งที่ไม่มีวันพูด) เพื่อให้คนอ่านปิดชื่อคนพูดก็ยังแยกออกว่าใครกำลังพูดอยู่',
    tip: 'ห้ามให้ตัวละคร 2 ตัวใช้คำลงท้าย (Speech Tics) ซ้ำกัน แอปจะขึ้นเตือนอัตโนมัติถ้าเผลอใส่ซ้ำ',
    example: 'C01: สั้นห้วนลงท้าย "วะ, จบนะ" / C04: ยาวสุภาพลงท้าย "นะครับ, ตามตกลง"',
  },
  subtext: {
    cat: 'ตัวละคร',
    title: 'Subtext (การแสดงอารมณ์โดยไม่พูดตรงๆ)',
    meaning: 'คนจริงเวลาโกรธ โกหก หรือเป็นห่วง มักไม่พูดออกมาตรงๆ ว่า "ฉันโกรธ" แต่แสดงออกผ่านกิริยา การเงียบ หรือการพูดประชดเรื่องอื่นแทน',
    tip: 'ช่องนี้ช่วยฆ่าอาการ Therapy-Speak ของ AI ได้ดีที่สุด ยิ่งใส่กิริยาเล็กๆ ชัดๆ บทจะยิ่งเหมือนคนจริง',
    example: 'เวลาเป็นห่วง: ด่าว่าอีกฝ่ายทำงานชุ่ย แล้วโยนกล่องยาให้โดยไม่มองหน้า',
  },
  voice_anchors: {
    cat: 'ตัวละคร',
    title: 'Voice Anchors (ประโยคพูดต้นแบบ 3 สถานการณ์)',
    meaning: 'ประโยคตัวอย่างจริงๆ ที่ตัวละครนี้จะพูด เพื่อให้ AI จับโทน หางเสียง และความหยาบ/สุภาพได้แม่นกว่าการอธิบายด้วยคำคุณศัพท์',
    tip: 'ลองพูดออกเสียงดูว่า "คนนิสัยแบบนี้จะพูดประโยคนี้จริงๆ ไหม" ไม่ต้องเขียนให้สวยแบบภาษาหนังสือ',
    example: '"ถ้ากูจะหักหลังมึง กูไม่มานั่งรอให้มึงถือมีดจ่อคออยู่ตรงนี้หรอกวะ"',
  },
  group_dynamics: {
    cat: 'ความสัมพันธ์',
    title: 'Group Dynamics (โครงสร้างอำนาจกลุ่ม)',
    meaning: 'แบ่งบทบาทจริงในกลุ่ม: ผู้นำตามตำแหน่ง, คนที่ทีมฟังจริง (อาจเป็นคนละคนกัน!), กาวเชื่อมทีม, ตัวจุดชนวนทะเลาะ และกติกาที่ไม่พูดออกมา',
    tip: 'ถ้า "ผู้นำตามตำแหน่ง" กับ "ผู้คุมอำนาจจริง" เป็นคนละคนกัน จะเกิดแรงเสียดทานที่เขียนสนุกมาก',
    example: 'ผู้นำตามตำแหน่ง: C01 / ผู้คุมอำนาจจริง: C04 (เพราะถือเงิน) / ตัวจุดชนวน: C02',
  },
  pronoun_matrix: {
    cat: 'ความสัมพันธ์',
    title: 'Pronoun Matrix (ตารางสรรพนาม N x N)',
    meaning: 'ล็อกคำแทนตัวเองและคำเรียกอีกฝ่ายของทุกคู่ตัวละคร ป้องกันปัญหาคลาสสิกของ AI ภาษาไทยที่เดี๋ยวเรียก "กู/มึง" เดี๋ยวเปลี่ยนเป็น "ฉัน/นาย" ข้ามตอน',
    tip: 'อ่านจากแถว (คนพูด) ไปหาคอลัมน์ (คนฟัง) — ใส่ทั้งสรรพนามและชื่อเรียก เช่น "ผม/พี่ (พี่คิน)"',
    example: 'C03 พูดกับ C01 = "ผม/พี่ (พี่คิน)" แต่ C01 พูดกับ C03 = "กู/มึง (ปูน)"',
  },
  core_pairs: {
    cat: 'ความสัมพันธ์',
    title: 'Core Pairs (ผังแรงเสียดทานรายคู่)',
    meaning: 'ระบุว่าแต่ละคู่ทะเลาะกันเรื่องอะไร (Core Friction) และทำไมยังตัดกันไม่ขาด (Leverage/แต้มต่อ) เพื่อป้อนให้ Director และ Table Read',
    tip: 'ถ้าตัวละครเยอะ (6–12 ตัว) ไม่ต้องกรอกทุกคู่ ใช้ปุ่ม "+ เพิ่มเฉพาะคู่สำคัญ" ก็พอ',
    example: 'C01 — C02: ขัดกันเพราะคินชอบกั๊กข้อมูล แต่ขาดทักษะเจาะระบบของฝ้ายไม่ได้',
  },
  sub_alliances: {
    cat: 'ความสัมพันธ์',
    title: 'Sub-Alliances & Swing Vote (ขั้วโหวตในวิกฤต)',
    meaning: 'เวลาทีมต้องตัดสินใจเรื่องเสี่ยง ใครมักอยู่ฝั่งลุย ใครอยู่ฝั่งระวัง และใครคือตัวแปรชี้ขาด (Swing Vote) ทำให้ฉากถกเถียงมีมิติ ไม่เห็นตรงกันหมด',
    tip: 'ระบุเงื่อนไขที่ทำให้ Swing Vote ย้ายข้าง จะช่วยสร้างจุดหักมุมในฉากประชุมทีมได้ดี',
    example: 'ฝั่งลุย: C01, C04 / ฝั่งระวัง: C02, C03 / Swing Vote: C02 (ย้ายข้างถ้ามีแผนหนีสำรอง)',
  },
  ch00_state: {
    cat: 'โครงเรื่อง',
    title: 'Initial State ch_00 (สถานะเริ่มต้นก่อนตอนที่ 1)',
    meaning: 'จุดสตาร์ทของตอนที่ 1: วันเวลา, สถานที่, สภาพตัวละครและของติดตัว รวมถึงเส้นตายแรก (Ticking Clock) เพื่อให้ Director เปิดฉากตอนที่ 1 ได้ตรงจุดทันที',
    tip: 'หลัง Antigravity เขียนจบตอนที่ 1 แล้ว ระบบจะล็อกส่วนนี้ไว้เพื่อไม่ให้คุณเผลอทับความจำตอนหลังๆ',
    example: 'วันที่ 1 เวลา 22:15 น. ฝนตก ทุกคนอยู่ที่โกดังคลองเตย เหลือเวลา 25 ชม. ก่อนไฟสำรองสลับวงจร',
  },
  ticking_clock: {
    cat: 'โครงเรื่อง',
    title: 'Ticking Clock (เส้นตายเร่งด่วน)',
    meaning: 'เวลานับถอยหลังที่บังคับให้ตัวละครต้องรีบลงมือทำ หยุดเถียงกันไม่ได้ เพราะถ้าช้าจะเกิดหายนะแน่นอน',
    tip: 'การมีเส้นตายชัดเจน (เช่น เหลือ 7 วัน หรือ 48 ชั่วโมง) ช่วยคุมจังหวะนิยายไม่ให้ยืดเยื้อได้ดีที่สุด',
    example: 'เหลือเวลา 25 ชั่วโมง 45 นาที ก่อนรอบสลับไฟสำรองเที่ยงคืนวันพรุ่งนี้',
  },
  tension_meter: {
    cat: 'โหมด 18+',
    title: 'Tension & Intimacy Meter (มิเตอร์ความตึงเครียด 1–5)',
    meaning: 'มาตรวัดระดับความตึงเครียด/ความใกล้ชิดระหว่างคู่หลัก (1/5 ห่างเหิน -> 2/5 หยั่งเชิงตึงเครียด -> 3/5 ใกล้ข้ามเส้น -> 4/5 ข้ามเส้น -> 5/5 ปลดล็อก/ผลลัพธ์หลังข้ามเส้น)',
    tip: 'คุมให้ขยับทีละขั้นตามตอน เพื่อไม่ให้ AI เร่งจังหวะเร็วเกินไปตั้งแต่ตอนแรก',
    example: 'C01 <-> C02 [2/5]: ระยะห่างทางการแต่บรรยากาศตึงและมีปมเก่าค้างคา',
  },
  next_hooks: {
    cat: 'โครงเรื่อง',
    title: 'Next Chapter Hooks (จุดเปิดฉากตอนที่ 1)',
    meaning: 'ระบุตรงๆ เลยว่าอยากให้ตอนที่ 1 เปิดฉากตรงวินาทีไหน (Enter Late) โดยไม่ต้องเกริ่นประวัติชีวิตยาวๆ',
    tip: 'เปิดฉากตรงวินาทีที่เริ่มมีปัญหาหรือคำถามแทงใจดำทันที คนอ่านจะติดตั้งแต่หน้าแรก',
    example: 'เปิดฉากตรงจังหวะที่คินเลื่อนเคสที่มีรอยกรีดไปตรงหน้าฝ้าย ก่อนมินจะเดินเข้ามา',
  },
  knowledge_matrix: {
    cat: 'โครงเรื่อง',
    title: 'Knowledge & Secrets Matrix (ตารางความลับ)',
    meaning: 'ตารางคุมความไม่เท่าเทียมของข้อมูล (Information Asymmetry) เพื่อล็อกว่าใคร `[รู้จริง]` ใคร `[สงสัย]` และใคร `[ไม่รู้]` ป้องกัน AI เผลอให้ตัวละครเดาใจกันได้หมด',
    tip: 'คอลัมน์ "คนอ่าน" มีไว้คุมความลุ้น (ถ้าคนอ่านรู้แต่ตัวเอกไม่รู้ จะเกิดความระทึกแบบ Dramatic Irony)',
    example: 'S01: ฝ้ายแอบเปิดเคสเอง -> C02 [รู้จริง], C01 [สงสัย], C03 [ไม่รู้], C04 [ไม่รู้]',
  },
  active_lies: {
    cat: 'โครงเรื่อง',
    title: 'Active Lies & Cover Stories (คำโกหกและจุดโหว่)',
    meaning: 'บันทึกเรื่องแต่งที่ตัวละครใช้โกหกเพื่อนไว้ พร้อม "จุดโหว่" ที่จะทำให้โดนจับโป๊ะได้ในอนาคต เพื่อกัน AI ลืมว่าตัวละครเคยอ้างอะไรไว้',
    tip: 'ใส่จุดโหว่ที่เป็นวัตถุจับต้องได้ จะช่วยให้ฉากจับโป๊ะคมและสะใจมาก',
    example: 'อ้างว่าซีลขาดตอนขนส่ง — จุดโหว่: รอยตัดเรียบตรงเกินไปและมีดเซรามิกเหน็บอยู่ที่เอว',
  },
};

const STATE = {
  meta: null,
  currentSlug: null,
  data: null,
  stateLock: { locked: false, finalized_chapters: [] },
  orphans: [],
  activeTab: 'step1',
  activeCharIdx: 0,
  dirty: false,
  engineFileRel: null,
  engineFileContent: '',
  glossarySearch: '',
  glossaryCat: 'ทั้งหมด',
  chaptersInfo: null,
  selectedChapter: 'ch_01',
  chapterFileRel: null,
  chapterFileContent: '',
  chapterFileHasMarker: false,
  sceneCharCodes: [],
  chapterNote: '',
  activePromptRole: 'director',
};

function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

function fieldLabel(text, helpKey = '', reqLevel = '') {
  const tagHtml = reqLevel === 'req'
    ? '<span class="req-tag req">จำเป็น</span>'
    : (reqLevel === 'opt' ? '<span class="req-tag opt">เสริม</span>' : '');
  const btnHtml = helpKey
    ? `<button type="button" class="help-btn" onclick="openHelpModal('${esc(helpKey)}')" title="ดูความหมายและตัวอย่างการกรอก">?</button>`
    : '';
  return `<div class="label-row"><span class="label-left"><label>${text}</label>${tagHtml}</span>${btnHtml}</div>`;
}

function openHelpModal(key) {
  const info = FIELD_HELP[key];
  if (!info) return;
  document.getElementById('helpModalTitle').textContent = info.title;
  document.getElementById('helpModalBody').innerHTML = `
    <div class="help-box-section">
      <div class="help-box-label">ความหมาย</div>
      <div>${esc(info.meaning)}</div>
    </div>
    <div class="help-box-section">
      <div class="help-box-label">เคล็ดลับการกรอกให้ AI เขียนดี</div>
      <div>${esc(info.tip)}</div>
    </div>
    <div class="help-box-section" style="border-color: rgba(93,156,124,0.45);">
      <div class="help-box-label" style="color:#8cd1ae;">ตัวอย่างจริง</div>
      <div>${esc(info.example)}</div>
    </div>
  `;
  openModal('helpModal');
}

function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.remove('show'), 3400);
}

function markDirty() {
  STATE.dirty = true;
  document.getElementById('dirtyBadge').style.display = 'inline-block';
}

function clearDirty() {
  STATE.dirty = false;
  document.getElementById('dirtyBadge').style.display = 'none';
}

function openModal(id) { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }

async function api(url, opts = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.detail || `HTTP ${res.status}`);
  return body;
}

async function initApp() {
  try {
    STATE.meta = await api('/api/meta');
    document.getElementById('repoRootLabel').textContent = `Root: ${STATE.meta.repo_root}`;
    renderProjectSelect();
    if (STATE.meta.projects.length > 0) {
      await loadProject(STATE.meta.projects[0].slug);
    } else {
      switchTab('guide');
    }
  } catch (e) {
    toast('โหลดข้อมูลไม่สำเร็จ: ' + e.message);
  }
}

function renderProjectSelect() {
  const sel = document.getElementById('projectSelect');
  sel.innerHTML = '';
  if (!STATE.meta.projects.length) {
    sel.innerHTML = '<option value="">(ยังไม่มีโปรเจกต์)</option>';
    return;
  }
  for (const p of STATE.meta.projects) {
    const opt = document.createElement('option');
    opt.value = p.slug;
    const prefix = p.is_demo ? '[DEMO] ' : '';
    const suffix = p.mode_18plus ? ' [18+]' : '';
    opt.textContent = `${prefix}${p.slug}${suffix}`;
    if (p.slug === STATE.currentSlug) opt.selected = true;
    sel.appendChild(opt);
  }
}

async function onSelectProject(slug) {
  if (!slug) return;
  if (STATE.dirty && !confirm('มีการแก้ไขที่ยังไม่ได้บันทึก ต้องการสลับโปรเจกต์หรือไม่?')) {
    renderProjectSelect();
    return;
  }
  await loadProject(slug);
}

async function loadProject(slug) {
  const res = await api(`/api/projects/${encodeURIComponent(slug)}`);
  STATE.currentSlug = slug;
  STATE.data = res.data;
  STATE.stateLock = res.state_lock;
  STATE.orphans = res.orphans || [];
  STATE.activeCharIdx = 0;
  STATE.sceneCharCodes = (STATE.data.characters || []).map(c => c.code);
  STATE.chapterFileRel = null;
  STATE.chapterFileContent = '';
  STATE.chapterFileHasMarker = false;
  STATE.chaptersInfo = await api(`/api/projects/${encodeURIComponent(slug)}/chapters`).catch(() => null);
  STATE.selectedChapter = (STATE.chaptersInfo?.chapters?.[0]?.name) || 'ch_01';
  clearDirty();
  updateChrome();
  renderProjectSelect();
  renderCurrentTab();
}

function updateChrome() {
  const d = STATE.data;
  const badge = document.getElementById('modeBadge');
  if (d && d.mode_18plus) {
    badge.textContent = '18+ Mode';
    badge.className = 'badge adult';
  } else {
    badge.textContent = 'Standard';
    badge.className = 'badge';
  }
  document.getElementById('headerTitle').textContent = d ? `${d.title || d.slug} (${d.slug})` : 'Story Studio v3';
  document.getElementById('charCountBadge').textContent = d ? d.characters.length : 0;
  const chBadge = document.getElementById('chapterCountBadge');
  if (chBadge) chBadge.textContent = STATE.chaptersInfo?.chapters?.length || 0;
  document.getElementById('lockBadge').style.display = STATE.stateLock.locked ? 'inline-block' : 'none';
}

function switchTab(tab) {
  STATE.activeTab = tab;
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.classList.remove('active', 'adult-active');
    if (btn.dataset.tab === tab) {
      btn.classList.add(STATE.data && STATE.data.mode_18plus && tab !== 'engine' && tab !== 'guide' ? 'adult-active' : 'active');
    }
  });
  renderCurrentTab();
}

function getVoiceCollisions() {
  if (!STATE.data) return [];
  const map = {};
  for (const c of STATE.data.characters) {
    const raw = (c.speech_tics || '').trim();
    if (!raw) continue;
    const tokens = [...new Set(raw.split(/[,/|\s]+/).map(t => t.trim().toLowerCase()).filter(t => t.length >= 2))];
    for (const tok of tokens) {
      if (!map[tok]) map[tok] = [];
      map[tok].push(`${c.code} (${c.name || c.code})`);
    }
  }
  return Object.entries(map).filter(([, arr]) => arr.length > 1).map(([token, characters]) => ({ token, characters }));
}

function computeReadiness(d) {
  if (!d) return [];
  const hasPronouns = d.characters.length <= 1 || Object.values(d.relationships.pronoun_matrix || {}).some(row => Object.values(row || {}).some(v => (v || '').trim()));
  const charsNamed = d.characters.length > 0 && d.characters.every(c => (c.name || '').trim() && !/^ตัวละคร \d+$/.test(c.name.trim()));
  const charsVoice = d.characters.length > 0 && d.characters.every(c => (c.speech_cadence || '').trim() || (c.speech_tics || '').trim() || (c.voice_sample_normal || '').trim());
  return [
    { label: 'Logline (Step 2)', done: !!(d.bible.logline || '').trim(), tab: 'step2' },
    { label: 'กฎเหล็กอย่างน้อย 1 ข้อ (Step 2)', done: (d.bible.hard_rules || []).some(r => (r || '').trim()), tab: 'step2' },
    { label: 'สไตล์ & POV (Step 3)', done: !!(d.style.base_style_file || '').trim() && !!(d.style.pov_mode || '').trim(), tab: 'step3' },
    { label: 'ชื่อตัวละครครบ (Step 4)', done: charsNamed, tab: 'step4' },
    { label: 'น้ำเสียงพูดตัวละคร (Step 4)', done: charsVoice, tab: 'step4' },
    { label: 'ตารางสรรพนาม (Step 5)', done: hasPronouns, tab: 'step5' },
    { label: 'จุดเปิดฉากตอนที่ 1 (Step 6)', done: !!(d.state.next_hook_immediate || '').trim() || !!(d.state.current_location || '').trim(), tab: 'step6' },
  ];
}

function renderCurrentTab() {
  const root = document.getElementById('appContent');
  if (STATE.activeTab === 'engine') {
    renderEngineTab(root);
    return;
  }
  if (STATE.activeTab === 'guide') {
    renderGuideTab(root);
    return;
  }
  if (!STATE.data) {
    root.innerHTML = `
      <div class="card">
        <h2>ยังไม่มีโปรเจกต์ที่เปิดอยู่</h2>
        <p class="card-sub">เริ่มสร้างเรื่องใหม่ หรือโหลดโปรเจกต์ตัวอย่าง (Demo โหมดปกติ / โหมด 18+) เพื่อดูวิธีกรอกจริงครบทั้ง 6 ขั้นตอนได้เลย</p>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <button class="btn btn-primary" onclick="openNewProjectModal()">+ สร้างโปรเจกต์ใหม่</button>
          <button class="btn" onclick="createOrOpenDemo('standard', false)">+ โหลด Demo 1: โหมดปกติ</button>
          <button class="btn btn-adult" onclick="createOrOpenDemo('adult', false)">+ โหลด Demo 2: โหมด 18+</button>
        </div>
      </div>`;
    return;
  }
  if (STATE.activeTab === 'chapters') {
    renderChaptersTab(root);
    return;
  }
  if (STATE.activeTab === 'step1') renderStep1(root);
  else if (STATE.activeTab === 'step2') renderStep2(root);
  else if (STATE.activeTab === 'step3') renderStep3(root);
  else if (STATE.activeTab === 'step4') renderStep4(root);
  else if (STATE.activeTab === 'step5') renderStep5(root);
  else if (STATE.activeTab === 'step6') renderStep6(root);
}

// ---------------- STEP 1 ----------------
function renderStep1(root) {
  const d = STATE.data;
  const styleFiles = STATE.meta.engine_styles.style_files || [];
  const penB = styleFiles.find(f => f.name === 'pen_name_B_style.md');
  const penBEmpty = !penB || penB.is_empty;
  const checks = computeReadiness(d);
  const doneCount = checks.filter(x => x.done).length;

  root.innerHTML = `
    <div class="card ${d.mode_18plus ? 'adult-card' : ''}">
      <div class="card-head">
        <h2>Step 1: ตั้งค่าโปรเจกต์และโหมดเนื้อหา</h2>
        <span class="badge ${d.mode_18plus ? 'adult' : ''}">${d.mode_18plus ? '18+ Active' : 'Standard'}</span>
      </div>
      <div class="grid-2">
        <div class="field">
          ${fieldLabel('Project Slug (ชื่อโฟลเดอร์ใต้ projects/)', 'slug', 'req')}
          <input type="text" value="${esc(d.slug)}" disabled />
        </div>
        <div class="field">
          ${fieldLabel('ชื่อเรื่อง', '', 'req')}
          <input type="text" value="${esc(d.title)}" placeholder="เช่น ห้องนิรภัยกระจก" oninput="STATE.data.title=this.value; markDirty(); updateChrome();" />
        </div>
      </div>

      <div class="switch-row">
        <div>
          <div style="display:flex; align-items:center; gap:6px;">
            <strong>โหมดนิยายแนว 18+ / ดราม่าความสัมพันธ์เข้มข้น (18+ Mode)</strong>
            <button type="button" class="help-btn" onclick="openHelpModal('mode_18plus')">?</button>
          </div>
          <div class="muted">ปลดล็อกช่องตั้งค่าเรต, แพลตฟอร์มเป้าหมาย, สวิตช์ Hybrid Marker และมิเตอร์ความตึงเครียด</div>
        </div>
        <label class="chip">
          <input type="checkbox" ${d.mode_18plus ? 'checked' : ''} onchange="toggle18Mode(this.checked)" />
          ${d.mode_18plus ? 'เปิดใช้งาน' : 'ปิดอยู่'}
        </label>
      </div>

      ${d.mode_18plus && penBEmpty ? `
        <div class="banner warn">
          <span>ไฟล์ <code>00_engine/styles/pen_name_B_style.md</code> ยังว่างอยู่ — กดปุ่มนี้เพื่อเติมเทมเพลตมาตรฐานได้เลย</span>
          <button class="btn btn-sm" onclick="openPenBQuickFill()">ไปเติม pen_name_B_style.md</button>
        </div>
      ` : ''}

      ${STATE.stateLock.locked ? `
        <div class="banner warn">
          <span>โปรเจกต์นี้มีตอนที่เขียนจบแล้ว (${esc(STATE.stateLock.finalized_chapters.join(', '))}) — ระบบเปิด State Protection Lock อัตโนมัติเพื่อไม่ให้ทับไฟล์ใน <code>02_state/</code></span>
        </div>
      ` : ''}

      <div class="grid-3">
        <div class="field">
          <label>จำนวนตัวละครหลักปัจจุบัน</label>
          <input type="text" value="${d.characters.length} ตัวละคร (เพิ่ม/ลดได้ใน Step 4)" disabled />
        </div>
        <div class="field">
          <label>Base Style Guide</label>
          <input type="text" value="${esc(d.style.base_style_file)}" disabled />
        </div>
        <div class="field">
          <label>อัปเดตล่าสุด</label>
          <input type="text" value="${esc(d.updated_at || 'ยังไม่เคยบันทึก')}" disabled />
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>เช็กลิสต์ช่อง [จำเป็น] ก่อนส่งให้ Antigravity (${doneCount}/${checks.length})</h2>
        <span class="muted">คลิกแต่ละป้ายเพื่อกระโดดไปกรอกได้ทันที — ช่อง [เสริม] ค่อยมาเติมทีหลังได้</span>
      </div>
      <div class="readiness-list">
        ${checks.map(c => `
          <button type="button" class="readiness-pill ${c.done ? 'done' : 'todo'}" onclick="switchTab('${c.tab}')">
            ${c.done ? '✓' : '○'} ${esc(c.label)}
          </button>
        `).join('')}
      </div>
    </div>

    <div class="step-nav">
      <button class="btn" onclick="switchTab('guide')">? เปิดคู่มือ / ดูโปรเจกต์ตัวอย่าง</button>
      <button class="btn btn-primary" onclick="switchTab('step2')">ถัดไป: Series Bible &rarr;</button>
    </div>
  `;
}

function toggle18Mode(enabled) {
  STATE.data.mode_18plus = enabled;
  if (enabled) {
    STATE.data.style.base_style_file = '00_engine/styles/pen_name_B_style.md';
    if (!STATE.data.bible.rating || STATE.data.bible.rating === '15+') STATE.data.bible.rating = '18+';
    if (!STATE.data.style.heat_level || STATE.data.style.heat_level.includes('15+')) {
      STATE.data.style.heat_level = '18+ เน้นแรงดึงดูดและสัมผัส (Tier 1)';
    }
    STATE.data.style.hybrid_explicit_marker = true;
  } else {
    STATE.data.style.base_style_file = '00_engine/styles/pen_name_A_style.md';
  }
  markDirty();
  updateChrome();
  renderCurrentTab();
}

// ---------------- STEP 2: SERIES BIBLE ----------------
function renderStep2(root) {
  const b = STATE.data.bible;
  const d = STATE.data;
  const platforms = STATE.meta.adult_platforms || [];

  root.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h2>Step 2: Series Bible (โลก กฎเหล็ก และโครงเรื่องหลัก)</h2>
        <span class="muted">ส่งออกเป็น 01_bible/series_bible.md — กด ? ข้างชื่อช่องเพื่อดูความหมายและตัวอย่าง</span>
      </div>
      <div class="grid-3">
        <div class="field">
          ${fieldLabel('แนวเรื่อง (Genre / Sub-genre)', '', 'req')}
          <input type="text" value="${esc(b.genre)}" placeholder="เช่น ไซไฟ-สืบสวน / โรแมนติก-ดราม่า / แฟนตาซี" oninput="STATE.data.bible.genre=this.value; markDirty();" />
        </div>
        <div class="field">
          ${fieldLabel('เรตเนื้อหา', '', 'req')}
          <input type="text" value="${esc(b.rating)}" placeholder="15+ / 18+ / 20+" oninput="STATE.data.bible.rating=this.value; markDirty();" />
        </div>
        <div class="field">
          ${fieldLabel('โครงสร้างตอนที่วางไว้', '', 'opt')}
          <input type="text" value="${esc(b.chapter_plan)}" placeholder="เช่น 15 ตอนจบ ตอนละ 2,500–3,000 คำ" oninput="STATE.data.bible.chapter_plan=this.value; markDirty();" />
        </div>
      </div>
      <div class="field">
        ${fieldLabel('ขอบเขตเนื้อหาและเส้นแดงที่ห้ามเขียน', '', 'opt')}
        <input type="text" value="${esc(b.content_boundaries)}" placeholder="ระบุสิ่งที่ห้ามเขียน หรือกรอบโทนความเข้มข้นของเรื่อง" oninput="STATE.data.bible.content_boundaries=this.value; markDirty();" />
      </div>
      <div class="field">
        ${fieldLabel('Logline (แก่นเรื่อง 1–2 ประโยค)', 'logline', 'req')}
        <textarea placeholder="ใคร + เจอวิกฤตอะไร + ต้องทำอะไร + เดิมพันถ้าพลาดคืออะไร" oninput="STATE.data.bible.logline=this.value; markDirty();">${esc(b.logline)}</textarea>
      </div>
      <div class="grid-2">
        <div class="field">
          ${fieldLabel('ความขัดแย้งหลัก (Central Conflict)', 'central_conflict', 'req')}
          <textarea placeholder="อุปสรรคใหญ่หรือแรงต้านที่ทำให้ตัวเอกทำเป้าหมายสำเร็จง่ายๆ ไม่ได้" oninput="STATE.data.bible.central_conflict=this.value; markDirty();">${esc(b.central_conflict)}</textarea>
        </div>
        <div class="field">
          ${fieldLabel('ธีม / คำถามหลักของเรื่อง (Theme)', 'theme', 'opt')}
          <textarea placeholder="เขียนเป็นคำถามปลายเปิด เช่น ความไว้ใจมีราคาเท่าไหร่?" oninput="STATE.data.bible.theme=this.value; markDirty();">${esc(b.theme)}</textarea>
        </div>
      </div>
      <div class="grid-3">
        <div class="field">
          ${fieldLabel('บรรยากาศหลัก (แสง สี กลิ่น เสียง)', 'atmosphere', 'opt')}
          <textarea placeholder="เช่น ฝนตกชื้น ไฟนีออนขาว กลิ่นกาแฟดำค้างคืน" oninput="STATE.data.bible.atmosphere=this.value; markDirty();">${esc(b.atmosphere)}</textarea>
        </div>
        <div class="field">
          ${fieldLabel('ยุคสมัย / สถานที่หลัก', '', 'req')}
          <textarea placeholder="เช่น กรุงเทพฯ ยุคปัจจุบัน หรือเมืองท่าอนาคตปี 2032" oninput="STATE.data.bible.setting_era=this.value; markDirty();">${esc(b.setting_era)}</textarea>
        </div>
        <div class="field">
          ${fieldLabel('ฐานที่มั่นหลัก / พื้นที่รวมกลุ่ม', '', 'opt')}
          <textarea placeholder="สถานที่ที่ตัวละครมาเจอกันบ่อยๆ พร้อมข้อจำกัดของสถานที่นั้น" oninput="STATE.data.bible.base_location=this.value; markDirty();">${esc(b.base_location)}</textarea>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>กฎเหล็กของโลก (Hard Rules) <span class="req-tag req">จำเป็น</span> <button type="button" class="help-btn" onclick="openHelpModal('hard_rules')">?</button></h2>
        <button class="btn btn-sm" onclick="STATE.data.bible.hard_rules.push(''); markDirty(); renderCurrentTab();">+ เพิ่มกฎ</button>
      </div>
      <p class="card-sub">ระบุสิ่งที่ "ทำไม่ได้" หรือ "ราคาที่ต้องจ่าย" อย่างน้อย 1–2 ข้อ เพื่อกัน AI เสกทางออกลอยๆ กลางเรื่อง</p>
      ${b.hard_rules.map((r, i) => `
        <div class="row-item">
          <span class="muted">${i + 1}.</span>
          <input type="text" value="${esc(r)}" placeholder="เช่น เจาะระบบได้นานสุด 4 นาที ถ้าเกินเครื่องช็อตทันที" oninput="STATE.data.bible.hard_rules[${i}]=this.value; markDirty();" />
          <button class="btn btn-danger btn-sm" onclick="STATE.data.bible.hard_rules.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button>
        </div>
      `).join('')}
    </div>

    <div class="card">
      <div class="card-head">
        <h2>ฝ่ายตรงข้าม / ขั้วอำนาจ (Factions) <span class="req-tag opt">เสริม</span> <button type="button" class="help-btn" onclick="openHelpModal('factions')">?</button></h2>
        <button class="btn btn-sm" onclick="STATE.data.bible.factions.push({name:'',goal:'',resources:'',weakness:''}); markDirty(); renderCurrentTab();">+ เพิ่มฝ่าย</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>ฝ่าย / ตัวร้าย</th><th>เป้าหมายจริง</th><th>ทรัพยากร/ความได้เปรียบ</th><th>จุดอ่อน/ข้อจำกัด</th><th style="width:50px;"></th></tr></thead>
          <tbody>
            ${b.factions.map((f, i) => `
              <tr>
                <td><input type="text" value="${esc(f.name)}" placeholder="ชื่อบริษัท/องค์กร/ตัวร้าย" oninput="STATE.data.bible.factions[${i}].name=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(f.goal)}" placeholder="อยากได้อะไรจริงๆ" oninput="STATE.data.bible.factions[${i}].goal=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(f.resources)}" placeholder="ถือไพ่เหนือกว่าตรงไหน" oninput="STATE.data.bible.factions[${i}].resources=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(f.weakness)}" placeholder="ช่องโหว่ที่ตัวเอกเจาะได้" oninput="STATE.data.bible.factions[${i}].weakness=this.value; markDirty();" /></td>
                <td><button class="btn btn-danger btn-sm" onclick="STATE.data.bible.factions.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>โครงเรื่องหลัก (Master Story Arc) & Canon Locks <span class="req-tag opt">เสริม</span> <button type="button" class="help-btn" onclick="openHelpModal('master_arc')">?</button></h2>
      </div>
      <div class="grid-2">
        <div class="field"><label>จุดเปิดเรื่อง (Inciting Incident)</label><textarea placeholder="เหตุการณ์ที่บังคับให้ตัวละครต้องเริ่มลงมือทำ" oninput="STATE.data.bible.arc_inciting=this.value; markDirty();">${esc(b.arc_inciting)}</textarea></div>
        <div class="field"><label>องก์ 1 (Setup)</label><textarea placeholder="ช่วงแรกของการลุยงานและเริ่มเกิดแรงเสียดทานในกลุ่ม" oninput="STATE.data.bible.arc_act1=this.value; markDirty();">${esc(b.arc_act1)}</textarea></div>
        <div class="field"><label>จุดพลิกผันกลางเรื่อง (Midpoint Twist)</label><textarea placeholder="ความจริงที่เปลี่ยนเกมหรือทำให้เป้าหมายเดิมพัง" oninput="STATE.data.bible.arc_midpoint=this.value; markDirty();">${esc(b.arc_midpoint)}</textarea></div>
        <div class="field"><label>จุดตกต่ำสุด (All Is Lost)</label><textarea placeholder="ช่วงที่เหมือนจะแพ้ ทีมแตก หรือความลับระเบิดออก" oninput="STATE.data.bible.arc_all_is_lost=this.value; markDirty();">${esc(b.arc_all_is_lost)}</textarea></div>
      </div>
      <div class="field"><label>ไคลแมกซ์และบทสรุป (Climax & Resolution)</label><textarea placeholder="การตัดสินใจครั้งสุดท้ายและผลลัพธ์ที่ตั้งใจไว้" oninput="STATE.data.bible.arc_climax=this.value; markDirty();">${esc(b.arc_climax)}</textarea></div>
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span class="label-left"><label class="muted">Canon Locks (ข้อเท็จจริงห้ามเปลี่ยนกลางเรื่อง)</label><button type="button" class="help-btn" onclick="openHelpModal('canon_locks')">?</button></span>
        <button class="btn btn-sm" onclick="STATE.data.bible.canon_locks.push(''); markDirty(); renderCurrentTab();">+ เพิ่ม Canon Lock</button>
      </div>
      ${b.canon_locks.map((c, i) => `
        <div class="row-item">
          <input type="text" value="${esc(c)}" placeholder="เช่น ตัวละคร C01 ข้อมือซ้ายเจ็บถาวร ห้ามเขียนเหมือนหายเอง" oninput="STATE.data.bible.canon_locks[${i}]=this.value; markDirty();" />
          <button class="btn btn-danger btn-sm" onclick="STATE.data.bible.canon_locks.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button>
        </div>
      `).join('')}
    </div>

    ${d.mode_18plus ? `
      <div class="card adult-card">
        <div class="card-head">
          <h2>18+ Platform & Compliance Guard <button type="button" class="help-btn" onclick="openHelpModal('adult_platforms')">?</button></h2>
          <span class="badge adult">โหมด 18+</span>
        </div>
        <div class="field">
          <label>แพลตฟอร์มเป้าหมาย (จะถูกบันทึกใน series_bible.md เพื่อให้ AI คุมกฎให้ตรง)</label>
          <div class="checkbox-group">
            ${platforms.map(p => `
              <label class="chip">
                <input type="checkbox" ${b.adult_platforms.includes(p) ? 'checked' : ''} onchange="toggleArrayItem(STATE.data.bible.adult_platforms, '${esc(p)}', this.checked)" />
                ${esc(p)}
              </label>
            `).join('')}
          </div>
        </div>
        <div class="banner adult">
          <span>เงื่อนไขแพลตฟอร์มมาตรฐาน (Consenting Adults Only + การติดเรตและข้อกำหนดภาพปก) จะถูกฝังลงใน <code>series_bible.md</code> อัตโนมัติเมื่อ Compile</span>
        </div>
      </div>
    ` : ''}

    <div class="step-nav">
      <button class="btn" onclick="switchTab('step1')">&larr; Step 1</button>
      <button class="btn btn-primary" onclick="switchTab('step3')">ถัดไป: Style & 18+ &rarr;</button>
    </div>
  `;
}

// ---------------- STEP 3: STYLE OVERRIDE ----------------
function renderStep3(root) {
  const s = STATE.data.style;
  const d = STATE.data;
  const styleFiles = STATE.meta.engine_styles.style_files || [];
  const goldenFiles = STATE.meta.engine_styles.golden_files || [];
  const selectedStyleMeta = styleFiles.find(f => f.rel_path === s.base_style_file);

  root.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h2>Step 3: Style Override & การคุมภาษา</h2>
        <span class="muted">ส่งออกเป็น 01_bible/style_override.md</span>
      </div>
      <div class="grid-2">
        <div class="field">
          ${fieldLabel('Base Style Guide (จาก 00_engine/styles/)', 'base_style', 'req')}
          <select onchange="STATE.data.style.base_style_file=this.value; markDirty(); renderCurrentTab();">
            ${(() => {
              const opts = styleFiles.filter(f => !f.name.includes('blacklist'));
              if (s.base_style_file && !opts.some(f => f.rel_path === s.base_style_file)) {
                opts.push({ name: s.base_style_file.split('/').pop(), rel_path: s.base_style_file, size: 0, is_empty: true });
              }
              return opts.map(f => `
                <option value="${esc(f.rel_path)}" ${s.base_style_file === f.rel_path ? 'selected' : ''}>
                  ${esc(f.name)} ${f.is_empty ? '(ว่าง!)' : `(${(f.size/1024).toFixed(1)} KB)`}
                </option>
              `).join('');
            })()}
          </select>
        </div>
        <div class="field">
          ${fieldLabel('Blacklist หลัก', '', 'opt')}
          <input type="text" value="${esc(s.blacklist_file)}" oninput="STATE.data.style.blacklist_file=this.value; markDirty();" />
        </div>
      </div>

      ${selectedStyleMeta && selectedStyleMeta.is_empty ? `
        <div class="banner warn">
          <span>ไฟล์ <code>${esc(selectedStyleMeta.name)}</code> ที่เลือกไว้ยังไม่มีเนื้อหา</span>
          <button class="btn btn-sm" onclick="openEngineFile('${esc(selectedStyleMeta.rel_path)}')">เปิดแก้ไขไฟล์นี้</button>
        </div>
      ` : ''}

      <div class="field">
        ${fieldLabel('Golden Samples ที่บังคับอ้างอิง', 'base_style', 'opt')}
        <div class="checkbox-group">
          ${goldenFiles.length ? goldenFiles.map(g => `
            <label class="chip">
              <input type="checkbox" ${s.golden_samples.includes(g.rel_path) ? 'checked' : ''} onchange="toggleArrayItem(STATE.data.style.golden_samples, '${esc(g.rel_path)}', this.checked)" />
              ${esc(g.name)} (${(g.size/1024).toFixed(1)} KB)
            </label>
          `).join('') : '<span class="muted">ยังไม่มีไฟล์ใน golden_samples/</span>'}
        </div>
      </div>

      <div class="field">
        ${fieldLabel('รูปแบบ POV (มุมมองเล่าเรื่อง)', 'pov_rules', 'req')}
        <input type="text" value="${esc(s.pov_mode)}" placeholder="เช่น Close Third-Person สลับ POV ได้เฉพาะตอนเปลี่ยนฉาก" oninput="STATE.data.style.pov_mode=this.value; markDirty();" />
      </div>

      <div class="grid-2">
        <div class="field">
          ${fieldLabel('ตัวละครที่อนุญาตให้เป็น POV ได้', 'pov_rules', 'opt')}
          <div class="checkbox-group">
            ${d.characters.map(c => `
              <label class="chip">
                <input type="checkbox" ${s.allowed_pov_ids.includes(c.code) ? 'checked' : ''} onchange="toggleArrayItem(STATE.data.style.allowed_pov_ids, '${c.code}', this.checked)" />
                ${esc(c.code)} (${esc(c.name || c.code)})
              </label>
            `).join('')}
          </div>
        </div>
        <div class="field">
          ${fieldLabel('ตัวละครที่ห้ามเข้าหัวเด็ดขาด (Locked-Out POV)', 'pov_rules', 'opt')}
          <div class="checkbox-group">
            ${d.characters.map(c => `
              <label class="chip">
                <input type="checkbox" ${s.locked_out_pov_ids.includes(c.code) ? 'checked' : ''} onchange="toggleArrayItem(STATE.data.style.locked_out_pov_ids, '${c.code}', this.checked)" />
                ${esc(c.code)} (${esc(c.name || c.code)})
              </label>
            `).join('')}
          </div>
        </div>
      </div>

      <div class="grid-3">
        <div class="field">${fieldLabel('ระดับความดิบ/คำหยาบ', '', 'opt')}<input type="text" value="${esc(s.profanity_ceiling)}" placeholder="เช่น กลาง (ใช้ กู/มึง ได้ในคู่สนิท)" oninput="STATE.data.style.profanity_ceiling=this.value; markDirty();" /></div>
        <div class="field">${fieldLabel('สัดส่วน บรรยาย : บทสนทนา', '', 'opt')}<input type="text" value="${esc(s.narrative_dialogue_ratio)}" placeholder="เช่น 50 : 50 หรือ 40 : 60" oninput="STATE.data.style.narrative_dialogue_ratio=this.value; markDirty();" /></div>
        <div class="field">${fieldLabel('ความยาวเป้าหมายต่อตอน', '', 'opt')}<input type="text" value="${esc(s.target_word_count)}" placeholder="เช่น 2,500–3,200 คำไทย" oninput="STATE.data.style.target_word_count=this.value; markDirty();" /></div>
      </div>
      <div class="field">${fieldLabel('แนวทางการบรรยายฉากรุนแรง/อารมณ์เข้มข้น', '', 'opt')}<textarea placeholder="เช่น เน้นแรงกดดันจิตวิทยา ฉากปะทะสั้นกระชับไม่เยิ่นเย้อ" oninput="STATE.data.style.heat_guidelines=this.value; markDirty();">${esc(s.heat_guidelines)}</textarea></div>
    </div>

    ${d.mode_18plus ? `
      <div class="card adult-card">
        <div class="card-head">
          <h2>18+ Heat Calibration & Hybrid Workflow</h2>
          <span class="badge adult">โหมด 18+</span>
        </div>
        <div class="grid-2">
          <div class="field">
            ${fieldLabel('ระดับอุณหภูมิ (Heat Tier)', 'heat_tier', 'req')}
            <select onchange="STATE.data.style.heat_level=this.value; markDirty();">
              ${[
                '18+ เน้นแรงดึงดูดและสัมผัส (Tier 1)',
                '20+ Intense Drama อารมณ์นำ (Tier 2)',
                '25+ Raw & Unfiltered ดิบกระชับ (Tier 3)',
              ].map(opt => `<option value="${esc(opt)}" ${s.heat_level === opt ? 'selected' : ''}>${esc(opt)}</option>`).join('')}
            </select>
          </div>
          <div class="field">
            ${fieldLabel('โหมด Hybrid Cloud/Local Marker', 'hybrid_marker', 'req')}
            <label class="chip" style="height:36px;">
              <input type="checkbox" ${s.hybrid_explicit_marker ? 'checked' : ''} onchange="STATE.data.style.hybrid_explicit_marker=this.checked; markDirty();" />
              ให้ Cloud AI วางตัวคั่น [INSERT_EXPLICIT_SCENE_HERE]
            </label>
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            ${fieldLabel('โทนคำศัพท์ที่อนุญาตในฉากใกล้ชิด', 'heat_tier', 'opt')}
            <textarea placeholder="เช่น เน้นสัมผัสอุณหภูมิ ลมหายใจ แรงกด บทพูดตามนิสัย" oninput="STATE.data.style.adult_allowed_vocab=this.value; markDirty();">${esc(s.adult_allowed_vocab)}</textarea>
          </div>
          <div class="field">
            ${fieldLabel('คำศัพท์ที่แบนเพิ่มในฉาก 18+', 'project_blacklist', 'opt')}
            <textarea placeholder="เช่น สำนวนเปรียบเปรยน้ำเน่า หรือศัพท์วิชาการแข็งทื่อ" oninput="STATE.data.style.adult_banned_vocab=this.value; markDirty();">${esc(s.adult_banned_vocab)}</textarea>
          </div>
        </div>
      </div>
    ` : ''}

    <div class="card">
      <div class="card-head">
        <h2>คลังคำศัพท์เฉพาะโลก (World Lexicon) & กฎพิเศษ <span class="req-tag opt">เสริม</span> <button type="button" class="help-btn" onclick="openHelpModal('world_lexicon')">?</button></h2>
        <button class="btn btn-sm" onclick="STATE.data.style.lexicon.push({term:'',meaning:'',users:'ทุกคน'}); markDirty(); renderCurrentTab();">+ เพิ่มศัพท์</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>คำ / ศัพท์เฉพาะ</th><th>ความหมาย / บริบท</th><th>ตัวละครที่ใช้</th><th style="width:50px;"></th></tr></thead>
          <tbody>
            ${s.lexicon.length ? s.lexicon.map((l, i) => `
              <tr>
                <td><input type="text" value="${esc(l.term)}" placeholder="เช่น ชิปไหม้" oninput="STATE.data.style.lexicon[${i}].term=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(l.meaning)}" placeholder="ความหมายในโลกเรื่องนี้" oninput="STATE.data.style.lexicon[${i}].meaning=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(l.users)}" placeholder="ทุกคน / C02" oninput="STATE.data.style.lexicon[${i}].users=this.value; markDirty();" /></td>
                <td><button class="btn btn-danger btn-sm" onclick="STATE.data.style.lexicon.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button></td>
              </tr>
            `).join('') : '<tr><td colspan="4" class="muted">ยังไม่มีศัพท์เฉพาะ (ถ้าเป็นเรื่องโลกปัจจุบัน ไม่ต้องใส่ก็ได้)</td></tr>'}
          </tbody>
        </table>
      </div>

      <div class="grid-3">
        <div class="field">${fieldLabel('รูปแบบความคิดในใจ POV', 'formatting_conv', 'opt')}<input type="text" value="${esc(s.fmt_thoughts)}" oninput="STATE.data.style.fmt_thoughts=this.value; markDirty();" /></div>
        <div class="field">${fieldLabel('รูปแบบแชท / วิทยุ / ระบบ', 'formatting_conv', 'opt')}<input type="text" value="${esc(s.fmt_messages)}" oninput="STATE.data.style.fmt_messages=this.value; markDirty();" /></div>
        <div class="field">${fieldLabel('รูปแบบฉากย้อนอดีต (Flashback)', 'formatting_conv', 'opt')}<input type="text" value="${esc(s.fmt_flashback)}" oninput="STATE.data.style.fmt_flashback=this.value; markDirty();" /></div>
      </div>

      <div class="grid-2">
        <div class="field">
          ${fieldLabel('บัญชีดำเพิ่มเติมเฉพาะเรื่อง (บรรทัดละ 1 รายการ)', 'project_blacklist', 'opt')}
          <textarea placeholder="คำซ้ำซากของแนวเรื่องนี้ที่อยากแบนเพิ่ม" oninput="STATE.data.style.project_blacklist=this.value.split('\\n'); markDirty();">${esc((s.project_blacklist || []).join('\n'))}</textarea>
        </div>
        <div class="field">
          ${fieldLabel('คำที่หลุดยุค / Immersion Breakers', 'world_lexicon', 'opt')}
          <textarea placeholder="คำที่ห้ามหลุดเข้ามาในโลกเรื่องนี้ (บรรทัดละ 1 ข้อ)" oninput="STATE.data.style.immersion_breakers=this.value.split('\\n'); markDirty();">${esc((s.immersion_breakers || []).join('\n'))}</textarea>
        </div>
      </div>
      <div class="field">
        ${fieldLabel('ข้อยกเว้นจากไฟล์สไตล์กลาง (บรรทัดละ 1 รายการ)', '', 'opt')}
        <textarea placeholder="เช่น อนุญาตให้ C04 ใช้ภาษาทางการในบทพูดได้" oninput="STATE.data.style.intentional_exceptions=this.value.split('\\n'); markDirty();">${esc((s.intentional_exceptions || []).join('\n'))}</textarea>
      </div>
    </div>

    <div class="step-nav">
      <button class="btn" onclick="switchTab('step2')">&larr; Step 2</button>
      <button class="btn btn-primary" onclick="switchTab('step4')">ถัดไป: ตัวละคร (${d.characters.length}) &rarr;</button>
    </div>
  `;
}

// ---------------- STEP 4: DYNAMIC CHARACTERS ----------------
function renderStep4(root) {
  const chars = STATE.data.characters;
  if (STATE.activeCharIdx >= chars.length) STATE.activeCharIdx = Math.max(0, chars.length - 1);
  const c = chars[STATE.activeCharIdx];
  const collisions = getVoiceCollisions();

  root.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h2>Step 4: ตัวละครหลัก (เพิ่ม/ลดอิสระ 1–12 ตัว)</h2>
        <div style="display:flex; gap:8px;">
          <button class="btn btn-sm" onclick="addCharacter()">+ เพิ่มตัวละคร</button>
          ${chars.length > 1 ? `<button class="btn btn-danger btn-sm" onclick="removeCharacter(${STATE.activeCharIdx})">ลบ ${esc(c.code)}</button>` : ''}
        </div>
      </div>

      ${collisions.length ? `
        <div class="banner warn">
          <span><strong>Voice DNA Collision Warning:</strong> พบคำลงท้าย/คำติดปากซ้ำกัน — ${collisions.map(x => `<code>${esc(x.token)}</code> (${esc(x.characters.join(', '))})`).join(' | ')}</span>
        </div>
      ` : ''}

      <div class="char-tabs">
        ${chars.map((item, idx) => `
          <button class="char-tab ${idx === STATE.activeCharIdx ? 'active' : ''}" onclick="STATE.activeCharIdx=${idx}; renderCurrentTab();">
            ${esc(item.code)}: ${esc(item.name || item.file_slug)}
          </button>
        `).join('')}
      </div>
    </div>

    ${c ? `
      <div class="card">
        <div class="card-head">
          <h2>${esc(c.code)} — ข้อมูลพื้นฐานและจิตวิทยา</h2>
          <span class="muted">ไฟล์: 01_bible/characters/${esc(c.code.toLowerCase())}_${esc((c.file_slug || 'char').toLowerCase())}.md</span>
        </div>
        <div class="grid-3">
          <div class="field">${fieldLabel('ชื่อตัวละคร', '', 'req')}<input type="text" value="${esc(c.name)}" placeholder="เช่น คิน" oninput="STATE.data.characters[${STATE.activeCharIdx}].name=this.value; markDirty(); updateCharTabLabel();" /></div>
          <div class="field">${fieldLabel('ชื่อเล่น / ฉายา', '', 'opt')}<input type="text" value="${esc(c.nickname)}" placeholder="เช่น เฮียคิน" oninput="STATE.data.characters[${STATE.activeCharIdx}].nickname=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('ชื่อไฟล์อังกฤษ (file_slug)', 'slug', 'req')}<input type="text" value="${esc(c.file_slug)}" placeholder="เช่น kin, fai" oninput="STATE.data.characters[${STATE.activeCharIdx}].file_slug=this.value; markDirty();" /></div>
        </div>
        <div class="grid-2">
          <div class="field">${fieldLabel('อายุ / ลักษณะภายนอกเด่น (2–3 จุดจำ)', '', 'req')}<input type="text" value="${esc(c.age_appearance)}" placeholder="เช่น 34 ปี พันผ้ายืดข้อมือซ้าย มีรอยแผลตรงคิ้ว" oninput="STATE.data.characters[${STATE.activeCharIdx}].age_appearance=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('บทบาทในกลุ่ม (Party Role)', '', 'req')}<input type="text" value="${esc(c.party_role)}" placeholder="เช่น หัวหน้าแผน / สายเทคนิค / ตัวเชื่อมทีม" oninput="STATE.data.characters[${STATE.activeCharIdx}].party_role=this.value; markDirty();" /></div>
        </div>
        <div class="field">${fieldLabel('ความขัดแย้งในตัวเอง (Internal Contradiction)', 'char_contradiction', 'opt')}<input type="text" value="${esc(c.internal_contradiction)}" placeholder="เช่น ปากร้ายไม่แคร์ใคร แต่ยอมเสี่ยงตายเพื่อรักษาคำสัญญา" oninput="STATE.data.characters[${STATE.activeCharIdx}].internal_contradiction=this.value; markDirty();" /></div>
        <div class="grid-2">
          <div class="field">${fieldLabel('เป้าหมายภายนอก (Want)', 'want_vs_need', 'req')}<textarea placeholder="สิ่งที่ตัวละครพูดและตั้งใจว่าจะเอาให้ได้" oninput="STATE.data.characters[${STATE.activeCharIdx}].want=this.value; markDirty();">${esc(c.want)}</textarea></div>
          <div class="field">${fieldLabel('ความต้องการลึกๆ (Need)', 'want_vs_need', 'opt')}<textarea placeholder="ปมในใจที่เจ้าตัวไม่กล้ายอมรับว่าต้องการจริงๆ" oninput="STATE.data.characters[${STATE.activeCharIdx}].need=this.value; markDirty();">${esc(c.need)}</textarea></div>
          <div class="field">${fieldLabel('ข้อเสียหลัก (Fatal Flaw)', 'flaw_hardline', 'req')}<input type="text" value="${esc(c.fatal_flaw)}" placeholder="นิสัยเสียที่มักทำให้ตัวเองหรือทีมซวยจริงในเรื่อง" oninput="STATE.data.characters[${STATE.activeCharIdx}].fatal_flaw=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('เส้นแดงส่วนตัว (Hard Line)', 'flaw_hardline', 'opt')}<input type="text" value="${esc(c.hard_line)}" placeholder="สิ่งเดียวที่ไม่มีวันยอมทำแม้จะแลกด้วยชัยชนะ" oninput="STATE.data.characters[${STATE.activeCharIdx}].hard_line=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('ความถนัด / อาวุธ / ทักษะเด่น', '', 'opt')}<textarea placeholder="เก่งเรื่องอะไรเป็นพิเศษ" oninput="STATE.data.characters[${STATE.activeCharIdx}].skills=this.value; markDirty();">${esc(c.skills)}</textarea></div>
          <div class="field">${fieldLabel('ข้อจำกัด / ราคาที่ต้องจ่าย (Strict Costs)', 'strict_costs', 'req')}<textarea placeholder="จุดอ่อนหรือเงื่อนไขที่ทำให้แก้ปัญหาง่ายๆ ไม่ได้" oninput="STATE.data.characters[${STATE.activeCharIdx}].strict_costs=this.value; markDirty();">${esc(c.strict_costs)}</textarea></div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <h2>DNA น้ำเสียงและการพูด (Voice & Dialogue DNA) <button type="button" class="help-btn" onclick="openHelpModal('voice_dna')">?</button></h2>
          <span class="muted">หัวใจสำคัญในการแยกเสียงตัวละครไม่ให้ซ้ำกัน</span>
        </div>
        <div class="grid-2">
          <div class="field">${fieldLabel('สรรพนามตั้งต้น', '', 'req')}<input type="text" value="${esc(c.pronouns_default)}" placeholder="เช่น กู/มึง กับคนสนิท หรือ ผม/คุณ" oninput="STATE.data.characters[${STATE.activeCharIdx}].pronouns_default=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('จังหวะและความยาวประโยค', 'voice_dna', 'req')}<input type="text" value="${esc(c.speech_cadence)}" placeholder="เช่น สั้นห้วนตัดบท / พูดช้าสุภาพเชิงคำถาม" oninput="STATE.data.characters[${STATE.activeCharIdx}].speech_cadence=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('คำลงท้าย / คำติดปาก (Speech Tics)', 'voice_dna', 'req')}<input type="text" value="${esc(c.speech_tics)}" placeholder="เช่น วะ, เหรอ, จบนะ (คั่นด้วยจุลภาค ห้ามซ้ำกับตัวอื่น)" oninput="STATE.data.characters[${STATE.activeCharIdx}].speech_tics=this.value; markDirty();" onblur="renderCurrentTab();" /></div>
          <div class="field">${fieldLabel('สิ่งที่ตัวละครนี้ "จะไม่มีวันพูด"', 'voice_dna', 'opt')}<input type="text" value="${esc(c.never_says)}" placeholder="เช่น ห้ามปลอบใจซึ้งๆ, ห้ามสบถหยาบ" oninput="STATE.data.characters[${STATE.activeCharIdx}].never_says=this.value; markDirty();" /></div>
        </div>
        <div class="grid-3">
          <div class="field">${fieldLabel('Subtext เวลาโกรธ/ไม่พอใจ', 'subtext', 'opt')}<input type="text" value="${esc(c.subtext_angry)}" placeholder="เช่น เงียบลงแล้วเริ่มเคาะโต๊ะ" oninput="STATE.data.characters[${STATE.activeCharIdx}].subtext_angry=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('Subtext เวลาโกหก/ปิดบัง', 'subtext', 'opt')}<input type="text" value="${esc(c.subtext_lying)}" placeholder="เช่น ก้มหน้าเช็กอุปกรณ์ไม่สบตา" oninput="STATE.data.characters[${STATE.activeCharIdx}].subtext_lying=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('Subtext เวลาเป็นห่วง/อ่อนไหว', 'subtext', 'opt')}<input type="text" value="${esc(c.subtext_caring)}" placeholder="เช่น ด่ากลบเกลื่อนแล้วโยนของให้" oninput="STATE.data.characters[${STATE.activeCharIdx}].subtext_caring=this.value; markDirty();" /></div>
        </div>
        <div class="grid-3">
          <div class="field">${fieldLabel('ประโยคตัวอย่าง 1 (ปกติ)', 'voice_anchors', 'req')}<input type="text" value="${esc(c.voice_sample_normal)}" placeholder="ลองพิมพ์ประโยคที่ตัวละครนี้จะพูดจริง" oninput="STATE.data.characters[${STATE.activeCharIdx}].voice_sample_normal=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('ประโยคตัวอย่าง 2 (ทะเลาะ/กดดัน)', 'voice_anchors', 'opt')}<input type="text" value="${esc(c.voice_sample_conflict)}" placeholder="ประโยคตอนโดนต้อนหรือเถียงกัน" oninput="STATE.data.characters[${STATE.activeCharIdx}].voice_sample_conflict=this.value; markDirty();" /></div>
          <div class="field">${fieldLabel('ประโยคตัวอย่าง 3 (ประชด/ปัดป้อง)', 'voice_anchors', 'opt')}<input type="text" value="${esc(c.voice_sample_sarcastic)}" placeholder="ประโยคตอนเฉไฉหรือกัดจิก" oninput="STATE.data.characters[${STATE.activeCharIdx}].voice_sample_sarcastic=this.value; markDirty();" /></div>
        </div>
        <div class="field">${fieldLabel('ความลับที่ปิดบังอยู่ (อ้างอิง Secret ID)', 'knowledge_matrix', 'opt')}<input type="text" value="${esc(c.secret_refs)}" placeholder="เช่น S01 (แอบเปิดเคสอุปกรณ์)" oninput="STATE.data.characters[${STATE.activeCharIdx}].secret_refs=this.value; markDirty();" /></div>

        ${chars.length > 1 ? `
          <div class="field">
            ${fieldLabel(`มุมมองของ ${esc(c.code)} ที่มีต่อเพื่อนร่วมทีม`, '', 'opt')}
            <div class="grid-2">
              ${chars.filter(o => o.code !== c.code).map(o => `
                <div class="field">
                  <label>ต่อ ${esc(o.code)} (${esc(o.name || o.code)})</label>
                  <input type="text" placeholder="มองยังไง / ไว้ใจแค่ไหน" value="${esc((c.views_on_others || {})[o.code] || '')}" oninput="setCharView(${STATE.activeCharIdx}, '${o.code}', this.value)" />
                </div>
              `).join('')}
            </div>
          </div>
        ` : ''}
      </div>
    ` : ''}

    <div class="step-nav">
      <button class="btn" onclick="switchTab('step3')">&larr; Step 3</button>
      <button class="btn btn-primary" onclick="switchTab('step5')">ถัดไป: ความสัมพันธ์ & สรรพนาม &rarr;</button>
    </div>
  `;
}

function updateCharTabLabel() {
  const tabs = document.querySelectorAll('.char-tab');
  const c = STATE.data.characters[STATE.activeCharIdx];
  if (tabs[STATE.activeCharIdx] && c) {
    tabs[STATE.activeCharIdx].textContent = `${c.code}: ${c.name || c.file_slug}`;
  }
}

function setCharView(idx, targetCode, val) {
  if (!STATE.data.characters[idx].views_on_others) STATE.data.characters[idx].views_on_others = {};
  STATE.data.characters[idx].views_on_others[targetCode] = val;
  markDirty();
}

function addCharacter() {
  const chars = STATE.data.characters;
  if (chars.length >= 12) { toast('รองรับสูงสุด 12 ตัวละครหลัก'); return; }
  const nextNum = chars.length + 1;
  const code = `C${String(nextNum).padStart(2, '0')}`;
  chars.push({
    code, file_slug: `char${String(nextNum).padStart(2, '0')}`, name: `ตัวละคร ${nextNum}`,
    nickname: '', age_appearance: '', party_role: '', internal_contradiction: '',
    want: '', need: '', fatal_flaw: '', hard_line: '', skills: '', strict_costs: '',
    pronouns_default: '', speech_cadence: '', speech_tics: '', never_says: '',
    subtext_angry: '', subtext_lying: '', subtext_caring: '',
    voice_sample_normal: '', voice_sample_conflict: '', voice_sample_sarcastic: '',
    secret_refs: '', views_on_others: {}
  });
  STATE.data.style.allowed_pov_ids.push(code);
  STATE.data.state.party_status[code] = { location: '', physical: 'ปกติ', mental: '', items: '' };
  for (const s of STATE.data.state.secrets) {
    if (!s.statuses) s.statuses = {};
    s.statuses[code] = '[ไม่รู้]';
  }
  STATE.activeCharIdx = chars.length - 1;
  markDirty();
  updateChrome();
  renderCurrentTab();
}

function removeCharacter(idx) {
  const chars = STATE.data.characters;
  if (chars.length <= 1) return;
  const target = chars[idx];
  if (!confirm(`ต้องการลบ ${target.code} (${target.name}) ออกจากโปรเจกต์หรือไม่? (รหัสตัวละครที่เหลือจะเรียงใหม่ C01..CN)`)) return;
  chars.splice(idx, 1);
  const oldToNew = {};
  chars.forEach((c, i) => {
    const newCode = `C${String(i + 1).padStart(2, '0')}`;
    oldToNew[c.code] = newCode;
    c.code = newCode;
  });
  STATE.data.style.allowed_pov_ids = STATE.data.style.allowed_pov_ids.map(k => oldToNew[k]).filter(Boolean);
  STATE.data.style.locked_out_pov_ids = STATE.data.style.locked_out_pov_ids.map(k => oldToNew[k]).filter(Boolean);
  const oldStatus = STATE.data.state.party_status || {};
  const newStatus = {};
  for (const [oldCode, newCode] of Object.entries(oldToNew)) {
    newStatus[newCode] = oldStatus[oldCode] || { location: '', physical: 'ปกติ', mental: '', items: '' };
  }
  STATE.data.state.party_status = newStatus;

  for (const c of chars) {
    const oldViews = c.views_on_others || {};
    const newViews = {};
    for (const [oldCode, newCode] of Object.entries(oldToNew)) {
      if (newCode !== c.code && oldViews[oldCode]) newViews[newCode] = oldViews[oldCode];
    }
    c.views_on_others = newViews;
  }

  const rel = STATE.data.relationships;
  for (const field of ['official_leader', 'defacto_authority', 'emotional_glue', 'friction_catalyst', 'swing_vote']) {
    rel[field] = oldToNew[rel[field]] || '';
  }
  rel.side_risky = (rel.side_risky || []).map(k => oldToNew[k]).filter(Boolean);
  rel.side_cautious = (rel.side_cautious || []).map(k => oldToNew[k]).filter(Boolean);
  const oldPM = rel.pronoun_matrix || {};
  const newPM = {};
  for (const [oFrom, nFrom] of Object.entries(oldToNew)) {
    newPM[nFrom] = {};
    for (const [oTo, nTo] of Object.entries(oldToNew)) {
      if (oldPM[oFrom] && oldPM[oFrom][oTo]) newPM[nFrom][nTo] = oldPM[oFrom][oTo];
    }
  }
  rel.pronoun_matrix = newPM;
  rel.pairs = (rel.pairs || [])
    .map(p => ({ ...p, char_a: oldToNew[p.char_a] || '', char_b: oldToNew[p.char_b] || '' }))
    .filter(p => p.char_a && p.char_b && p.char_a !== p.char_b);
  rel.external_ties = (rel.external_ties || []).map(e => ({ ...e, char_code: oldToNew[e.char_code] || '' }));

  for (const s of STATE.data.state.secrets || []) {
    const oldSt = s.statuses || {};
    const newSt = {};
    for (const [oldCode, newCode] of Object.entries(oldToNew)) {
      newSt[newCode] = oldSt[oldCode] || '[ไม่รู้]';
    }
    s.statuses = newSt;
  }
  STATE.activeCharIdx = Math.max(0, idx - 1);
  markDirty();
  updateChrome();
  renderCurrentTab();
}

// ---------------- STEP 5: RELATIONSHIPS & PRONOUNS ----------------
function renderStep5(root) {
  const r = STATE.data.relationships;
  const chars = STATE.data.characters;
  const charOpts = (selected) => `<option value="">-- ไม่ระบุ --</option>` + chars.map(c =>
    `<option value="${c.code}" ${selected === c.code ? 'selected' : ''}>${esc(c.code)} (${esc(c.name || c.code)})</option>`
  ).join('');

  root.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h2>Step 5: โครงสร้างอำนาจและตารางสรรพนาม (${chars.length} x ${chars.length}) <button type="button" class="help-btn" onclick="openHelpModal('group_dynamics')">?</button></h2>
        <span class="muted">ส่งออกเป็น 01_bible/relationships.md</span>
      </div>
      <div class="grid-2">
        <div class="field">${fieldLabel('ผู้นำตามตำแหน่ง (Official Leader)', 'group_dynamics', 'opt')}<select onchange="STATE.data.relationships.official_leader=this.value; markDirty();">${charOpts(r.official_leader)}</select></div>
        <div class="field">${fieldLabel('ผู้คุมอำนาจจริง (De Facto Authority)', 'group_dynamics', 'opt')}<select onchange="STATE.data.relationships.defacto_authority=this.value; markDirty();">${charOpts(r.defacto_authority)}</select></div>
        <div class="field">${fieldLabel('กาวเชื่อมทีม (Emotional Glue)', 'group_dynamics', 'opt')}<select onchange="STATE.data.relationships.emotional_glue=this.value; markDirty();">${charOpts(r.emotional_glue)}</select></div>
        <div class="field">${fieldLabel('ตัวจุดชนวน (Friction Catalyst)', 'group_dynamics', 'opt')}<select onchange="STATE.data.relationships.friction_catalyst=this.value; markDirty();">${charOpts(r.friction_catalyst)}</select></div>
      </div>
      <div class="field">${fieldLabel('กติกาที่ไม่พูดออกมา (Unspoken Group Rule)', 'group_dynamics', 'opt')}<input type="text" value="${esc(r.unspoken_rule)}" placeholder="เช่น ห้ามถามเรื่องอดีตของกันและกัน / ต่อหน้าคนนอกห้ามแสดงว่ารู้จักกัน" oninput="STATE.data.relationships.unspoken_rule=this.value; markDirty();" /></div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>ตารางสรรพนามและคำเรียกชื่อ (Pronoun Matrix) <span class="req-tag req">จำเป็น</span> <button type="button" class="help-btn" onclick="openHelpModal('pronoun_matrix')">?</button></h2>
        <span class="muted">แถว = คนพูด / คอลัมน์ = คนฟัง</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>คนพูด \\ เรียกคนฟัง</th>${chars.map(c => `<th>ถึง ${esc(c.code)} (${esc(c.name || c.code)})</th>`).join('')}</tr>
          </thead>
          <tbody>
            ${chars.map(rc => `
              <tr>
                <td><strong>${esc(rc.code)}</strong><div class="muted">${esc(rc.name)}</div></td>
                ${chars.map(cc => rc.code === cc.code
                  ? '<td style="text-align:center; color:var(--muted);">—</td>'
                  : `<td><input type="text" placeholder="เช่น กู/มึง (${esc(cc.name || cc.code)})" value="${esc(((r.pronoun_matrix || {})[rc.code] || {})[cc.code] || '')}" oninput="setPronoun('${rc.code}','${cc.code}',this.value)" /></td>`
                ).join('')}
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>ผังแรงเสียดทานรายคู่ (Core Pairs) <span class="req-tag opt">เสริม</span> <button type="button" class="help-btn" onclick="openHelpModal('core_pairs')">?</button></h2>
        <div style="display:flex; gap:8px;">
          <button class="btn btn-sm" onclick="generateAllPairs()">สร้างทุกคู่อัตโนมัติ</button>
          <button class="btn btn-sm" onclick="addPair()">+ เพิ่มเฉพาะคู่สำคัญ</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th style="width:160px;">คู่ตัวละคร</th><th>สถานะ (1–5)</th><th>จุดปะทะหลัก</th><th>แต้มต่อ/จุดผูกมัด</th><th>สไตล์โต้ตอบ</th><th style="width:50px;"></th></tr></thead>
          <tbody>
            ${r.pairs.length ? r.pairs.map((p, i) => `
              <tr>
                <td>
                  <div style="display:flex; gap:4px;">
                    <select onchange="STATE.data.relationships.pairs[${i}].char_a=this.value; markDirty();">${charOpts(p.char_a)}</select>
                    <select onchange="STATE.data.relationships.pairs[${i}].char_b=this.value; markDirty();">${charOpts(p.char_b)}</select>
                  </div>
                </td>
                <td><input type="text" value="${esc(p.status)}" placeholder="เช่น 3/5 ระแวง" oninput="STATE.data.relationships.pairs[${i}].status=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(p.core_friction)}" placeholder="ขัดกันเรื่องอะไร" oninput="STATE.data.relationships.pairs[${i}].core_friction=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(p.leverage)}" placeholder="ทำไมยังตัดกันไม่ขาด" oninput="STATE.data.relationships.pairs[${i}].leverage=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(p.interaction_style)}" placeholder="เวลาอยู่ด้วยกันคุยยังไง" oninput="STATE.data.relationships.pairs[${i}].interaction_style=this.value; markDirty();" /></td>
                <td><button class="btn btn-danger btn-sm" onclick="STATE.data.relationships.pairs.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button></td>
              </tr>
            `).join('') : '<tr><td colspan="6" class="muted">ยังไม่มีคู่ความสัมพันธ์ — กด "สร้างทุกคู่อัตโนมัติ" หรือ "+ เพิ่มเฉพาะคู่สำคัญ"</td></tr>'}
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>ขั้วโหวตในวิกฤต & ความสัมพันธ์นอกกลุ่ม <span class="req-tag opt">เสริม</span> <button type="button" class="help-btn" onclick="openHelpModal('sub_alliances')">?</button></h2>
      </div>
      <div class="grid-2">
        <div class="field">
          <label>ฝั่งลุย (ยอมเสี่ยงเพื่อภารกิจ/กำไร)</label>
          <div class="checkbox-group">
            ${chars.map(c => `<label class="chip"><input type="checkbox" ${r.side_risky.includes(c.code) ? 'checked' : ''} onchange="toggleArrayItem(STATE.data.relationships.side_risky, '${c.code}', this.checked)" />${esc(c.code)} ${esc(c.name)}</label>`).join('')}
          </div>
        </div>
        <div class="field">
          <label>ฝั่งระวัง (เน้นปลอดภัย)</label>
          <div class="checkbox-group">
            ${chars.map(c => `<label class="chip"><input type="checkbox" ${r.side_cautious.includes(c.code) ? 'checked' : ''} onchange="toggleArrayItem(STATE.data.relationships.side_cautious, '${c.code}', this.checked)" />${esc(c.code)} ${esc(c.name)}</label>`).join('')}
          </div>
        </div>
      </div>
      <div class="grid-2">
        <div class="field"><label>ตัวแปรชี้ขาด (Swing Vote)</label><select onchange="STATE.data.relationships.swing_vote=this.value; markDirty();">${charOpts(r.swing_vote)}</select></div>
        <div class="field"><label>เงื่อนไขที่ทำให้ Swing Vote เลือกข้าง</label><input type="text" value="${esc(r.swing_condition)}" placeholder="เช่น จะเลือกฝั่งลุยก็ต่อเมื่อมีทางหนีสำรอง" oninput="STATE.data.relationships.swing_condition=this.value; markDirty();" /></div>
      </div>
      <div class="field"><label>รอยร้าวใหญ่สุดที่พร้อมทำให้ทีมแตก</label><input type="text" value="${esc(r.biggest_fault_line)}" placeholder="ความลับหรือเรื่องต้องห้ามที่ถ้าแตกออกทีมจะพังทันที" oninput="STATE.data.relationships.biggest_fault_line=this.value; markDirty();" /></div>

      <div style="display:flex; justify-content:space-between; align-items:center; margin-top:6px;">
        <label class="muted">ความสัมพันธ์กับตัวละคร/ฝ่ายนอกกลุ่ม</label>
        <button class="btn btn-sm" onclick="STATE.data.relationships.external_ties.push({char_code:'',npc_or_faction:'',relation:'',who_knows:''}); markDirty(); renderCurrentTab();">+ เพิ่มความสัมพันธ์นอกกลุ่ม</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>ตัวละครในกลุ่ม</th><th>บุคคล/ฝ่ายนอกกลุ่ม</th><th>ความสัมพันธ์จริง</th><th>ใครในกลุ่มรู้บ้าง</th><th style="width:50px;"></th></tr></thead>
          <tbody>
            ${r.external_ties.length ? r.external_ties.map((e, i) => `
              <tr>
                <td><select onchange="STATE.data.relationships.external_ties[${i}].char_code=this.value; markDirty();">${charOpts(e.char_code)}</select></td>
                <td><input type="text" value="${esc(e.npc_or_faction)}" placeholder="ชื่อ NPC / องค์กร" oninput="STATE.data.relationships.external_ties[${i}].npc_or_faction=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(e.relation)}" placeholder="เช่น เจ้าหนี้ / อดีตหัวหน้า" oninput="STATE.data.relationships.external_ties[${i}].relation=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(e.who_knows)}" placeholder="เช่น ไม่มีใครรู้ (S02)" oninput="STATE.data.relationships.external_ties[${i}].who_knows=this.value; markDirty();" /></td>
                <td><button class="btn btn-danger btn-sm" onclick="STATE.data.relationships.external_ties.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button></td>
              </tr>
            `).join('') : '<tr><td colspan="5" class="muted">ยังไม่มีรายการ</td></tr>'}
          </tbody>
        </table>
      </div>
    </div>

    <div class="step-nav">
      <button class="btn" onclick="switchTab('step4')">&larr; Step 4</button>
      <button class="btn btn-primary" onclick="switchTab('step6')">ถัดไป: สถานะ ch_00 & ความลับ &rarr;</button>
    </div>
  `;
}

function setPronoun(fromCode, toCode, val) {
  if (!STATE.data.relationships.pronoun_matrix) STATE.data.relationships.pronoun_matrix = {};
  if (!STATE.data.relationships.pronoun_matrix[fromCode]) STATE.data.relationships.pronoun_matrix[fromCode] = {};
  STATE.data.relationships.pronoun_matrix[fromCode][toCode] = val;
  markDirty();
}

function addPair() {
  const chars = STATE.data.characters;
  STATE.data.relationships.pairs.push({
    char_a: chars[0]?.code || '',
    char_b: chars[1]?.code || '',
    status: '', core_friction: '', leverage: '', interaction_style: ''
  });
  markDirty();
  renderCurrentTab();
}

function generateAllPairs() {
  const chars = STATE.data.characters;
  const existingKeys = new Set(STATE.data.relationships.pairs.map(p => [p.char_a, p.char_b].sort().join('-')));
  let added = 0;
  for (let i = 0; i < chars.length; i++) {
    for (let j = i + 1; j < chars.length; j++) {
      const key = [chars[i].code, chars[j].code].sort().join('-');
      if (!existingKeys.has(key)) {
        STATE.data.relationships.pairs.push({
          char_a: chars[i].code, char_b: chars[j].code,
          status: '', core_friction: '', leverage: '', interaction_style: ''
        });
        added++;
      }
    }
  }
  markDirty();
  renderCurrentTab();
  toast(added ? `เพิ่มคู่อัตโนมัติ ${added} คู่แล้ว` : 'มีคู่ตัวละครครบทุกคู่แล้ว');
}

// ---------------- STEP 6: INITIAL STATE & SECRETS ----------------
function renderStep6(root) {
  const st = STATE.data.state;
  const chars = STATE.data.characters;
  const tags = STATE.meta.knowledge_tags || ['[ไม่รู้]', '[รู้จริง]', '[รู้บางส่วน]', '[เข้าใจผิด]', '[สงสัย]'];
  const tagOpts = (val) => tags.map(t => `<option value="${esc(t)}" ${val === t ? 'selected' : ''}>${esc(t)}</option>`).join('');

  root.innerHTML = `
    ${STATE.stateLock.locked ? `
      <div class="banner warn">
        <span><strong>State Protection Lock ทำงานอยู่:</strong> พบไฟล์ <code>04_final.md</code> ใน ${esc(STATE.stateLock.finalized_chapters.join(', '))} — ตอนกด Compile ระบบจะข้าม <code>02_state/</code> โดยอัตโนมัติ (เพื่อไม่ทับข้อมูลที่ Antigravity อัปเดตไว้)</span>
      </div>
    ` : ''}

    <div class="card">
      <div class="card-head">
        <h2>Step 6: สถานะเริ่มต้นก่อนตอนที่ 1 (ch_00) <button type="button" class="help-btn" onclick="openHelpModal('ch00_state')">?</button></h2>
        <span class="muted">ส่งออกเป็น 02_state/current_state.md</span>
      </div>
      <div class="grid-2">
        <div class="field">${fieldLabel('วัน/เวลาเริ่มต้นในเรื่อง', 'ch00_state', 'req')}<input type="text" value="${esc(st.in_story_time)}" placeholder="เช่น วันที่ 1 — 22:15 น. ฝนตกหนัก" oninput="STATE.data.state.in_story_time=this.value; markDirty();" /></div>
        <div class="field">${fieldLabel('สถานที่เริ่มต้นของกลุ่ม', 'ch00_state', 'req')}<input type="text" value="${esc(st.current_location)}" placeholder="เช่น โกดังคลองเตย ทุกคนมารวมตัวตรวจอุปกรณ์" oninput="STATE.data.state.current_location=this.value; markDirty();" /></div>
      </div>
      <div class="field">${fieldLabel('เป้าหมายเฉพาะหน้า (Immediate Objective)', 'ch00_state', 'req')}<input type="text" value="${esc(st.immediate_objective)}" placeholder="สิ่งที่ตัวละครต้องทำให้เสร็จภายในตอนที่ 1–2" oninput="STATE.data.state.immediate_objective=this.value; markDirty();" /></div>

      <div class="table-wrap">
        <table>
          <thead><tr><th>ตัวละคร</th><th>ตำแหน่งเริ่มต้น</th><th>สภาพร่างกาย/พลังงาน</th><th>สภาพจิตใจ/อารมณ์ค้าง</th><th>ไอเทม/ทรัพยากรที่ถือ</th></tr></thead>
          <tbody>
            ${chars.map(c => {
              const ps = (st.party_status || {})[c.code] || { location: '', physical: 'ปกติ', mental: '', items: '' };
              return `
                <tr>
                  <td><strong>${esc(c.code)}</strong><div class="muted">${esc(c.name)}</div></td>
                  <td><input type="text" placeholder="จุดยืนในฉาก" value="${esc(ps.location)}" oninput="setPartyStatus('${c.code}','location',this.value)" /></td>
                  <td><input type="text" placeholder="ปกติ / เจ็บตรงไหน" value="${esc(ps.physical)}" oninput="setPartyStatus('${c.code}','physical',this.value)" /></td>
                  <td><input type="text" placeholder="กำลังคิดหรือระแวงอะไร" value="${esc(ps.mental)}" oninput="setPartyStatus('${c.code}','mental',this.value)" /></td>
                  <td><input type="text" placeholder="ของติดตัวสำคัญ" value="${esc(ps.items)}" oninput="setPartyStatus('${c.code}','items',this.value)" /></td>
                </tr>
              `;
            }).join('')}
          </tbody>
        </table>
      </div>

      <div class="grid-2">
        <div class="field">${fieldLabel('[URGENT] เส้นตายแรก (Ticking Clock)', 'ticking_clock', 'opt')}<input type="text" value="${esc(st.urgent_clock)}" placeholder="เช่น เหลือเวลา 48 ชั่วโมงก่อนระบบล็อก" oninput="STATE.data.state.urgent_clock=this.value; markDirty();" /></div>
        <div class="field">${fieldLabel('ปมค้างคาเริ่มต้น (บรรทัดละ 1 ปม)', '', 'opt')}<textarea placeholder="เรื่องที่ค้างอยู่ก่อนตอนที่ 1 เริ่ม" oninput="STATE.data.state.active_threads=this.value.split('\\n'); markDirty();">${esc((st.active_threads || []).join('\n'))}</textarea></div>
      </div>

      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span class="label-left">
          <label class="muted">${STATE.data.mode_18plus ? 'มิเตอร์ความตึงเครียดและความใกล้ชิดเริ่มต้น (Tension & Intimacy Meter — 18+)' : 'มิเตอร์ความสัมพันธ์/ความตึงเครียดเริ่มต้น (ถ้ามี)'}</label>
          <button type="button" class="help-btn" onclick="openHelpModal('tension_meter')">?</button>
        </span>
        <button class="btn btn-sm" onclick="STATE.data.state.tension_shifts.push({pair_label:'C01 <-> C02',intimacy_level:'1/5',note:''}); markDirty(); renderCurrentTab();">+ เพิ่มคู่</button>
      </div>
      ${st.tension_shifts.map((sh, i) => `
        <div class="row-item">
          <input style="max-width:160px;" type="text" value="${esc(sh.pair_label)}" placeholder="C01 <-> C02" oninput="STATE.data.state.tension_shifts[${i}].pair_label=this.value; markDirty();" />
          <input style="max-width:90px;" type="text" value="${esc(sh.intimacy_level)}" placeholder="1/5" oninput="STATE.data.state.tension_shifts[${i}].intimacy_level=this.value; markDirty();" />
          <input type="text" value="${esc(sh.note)}" placeholder="สถานะแรงดึงดูด/ความตึงเครียดปัจจุบัน" oninput="STATE.data.state.tension_shifts[${i}].note=this.value; markDirty();" />
          <button class="btn btn-danger btn-sm" onclick="STATE.data.state.tension_shifts.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button>
        </div>
      `).join('')}

      <div class="grid-2">
        <div class="field">${fieldLabel('Next Chapter Hook — จุดเปิดฉากตอนที่ 1 ทันที', 'next_hooks', 'req')}<input type="text" value="${esc(st.next_hook_immediate)}" placeholder="วินาทีเปิดฉากตอนที่ 1 แบบเข้าเรื่องเลยไม่ต้องเกริ่น" oninput="STATE.data.state.next_hook_immediate=this.value; markDirty();" /></div>
        <div class="field">${fieldLabel('ห้ามลืมในตอนที่ 1', 'next_hooks', 'opt')}<input type="text" value="${esc(st.next_hook_remember)}" placeholder="รายละเอียดเล็กๆ ที่ต้องคงไว้ในตอนที่ 1" oninput="STATE.data.state.next_hook_remember=this.value; markDirty();" /></div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>ตารางความลับ (Knowledge & Secrets Matrix) <span class="req-tag opt">เสริม</span> <button type="button" class="help-btn" onclick="openHelpModal('knowledge_matrix')">?</button></h2>
        <button class="btn btn-sm" onclick="addSecret()">+ เพิ่มความลับ</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th style="width:70px;">ID</th>
              <th style="min-width:180px;">ความจริง / ข้อมูลสำคัญ</th>
              ${chars.map(c => `<th style="min-width:110px;">${esc(c.code)}</th>`).join('')}
              <th style="min-width:110px;">คนอ่าน</th>
              <th style="min-width:150px;">แรงระเบิดถ้าแตก</th>
              <th style="width:50px;"></th>
            </tr>
          </thead>
          <tbody>
            ${st.secrets.map((s, i) => `
              <tr>
                <td><input type="text" value="${esc(s.id)}" oninput="STATE.data.state.secrets[${i}].id=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(s.truth)}" placeholder="ความจริงที่ซ่อนอยู่" oninput="STATE.data.state.secrets[${i}].truth=this.value; markDirty();" /></td>
                ${chars.map(c => `<td><select onchange="setSecretStatus(${i},'${c.code}',this.value)">${tagOpts((s.statuses || {})[c.code] || '[ไม่รู้]')}</select></td>`).join('')}
                <td><select onchange="STATE.data.state.secrets[${i}].reader_status=this.value; markDirty();">${tagOpts(s.reader_status || '[ไม่รู้]')}</select></td>
                <td><input type="text" value="${esc(s.blast_radius)}" placeholder="จะเกิดอะไรถ้าความลับแตก" oninput="STATE.data.state.secrets[${i}].blast_radius=this.value; markDirty();" /></td>
                <td><button class="btn btn-danger btn-sm" onclick="STATE.data.state.secrets.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>

      <div style="display:flex; justify-content:space-between; align-items:center; margin-top:8px;">
        <span class="label-left">
          <label class="muted">คำโกหกและการปกปิดที่กำลังดำเนินอยู่ (Active Lies)</label>
          <button type="button" class="help-btn" onclick="openHelpModal('active_lies')">?</button>
        </span>
        <button class="btn btn-sm" onclick="addLie()">+ เพิ่มคำโกหก</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th style="width:70px;">ID</th><th>คนโกหก</th><th>เป้าหมายที่ถูกหลอก</th><th>เรื่องที่แต่งขึ้น (Cover Story)</th><th>จุดโหว่ที่จะจับโป๊ะได้</th><th style="width:50px;"></th></tr></thead>
          <tbody>
            ${st.lies.length ? st.lies.map((l, i) => `
              <tr>
                <td><input type="text" value="${esc(l.id)}" oninput="STATE.data.state.lies[${i}].id=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(l.liar)}" placeholder="เช่น C01" oninput="STATE.data.state.lies[${i}].liar=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(l.targets)}" placeholder="เช่น C02, C04" oninput="STATE.data.state.lies[${i}].targets=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(l.cover_story)}" placeholder="ข้ออ้างที่บอกคนอื่นไว้" oninput="STATE.data.state.lies[${i}].cover_story=this.value; markDirty();" /></td>
                <td><input type="text" value="${esc(l.weak_point)}" placeholder="หลักฐานที่จะทำให้จับโป๊ะ" oninput="STATE.data.state.lies[${i}].weak_point=this.value; markDirty();" /></td>
                <td><button class="btn btn-danger btn-sm" onclick="STATE.data.state.lies.splice(${i},1); markDirty(); renderCurrentTab();">ลบ</button></td>
              </tr>
            `).join('') : '<tr><td colspan="6" class="muted">ยังไม่มีคำโกหกตั้งต้น</td></tr>'}
          </tbody>
        </table>
      </div>
    </div>

    <div class="step-nav">
      <button class="btn" onclick="switchTab('step5')">&larr; Step 5</button>
      <button class="btn btn-primary" onclick="openCompileModal()">Compile ไฟล์ .md & ส่งต่อ Antigravity</button>
    </div>
  `;
}

function setPartyStatus(code, field, val) {
  if (!STATE.data.state.party_status[code]) STATE.data.state.party_status[code] = { location: '', physical: 'ปกติ', mental: '', items: '' };
  STATE.data.state.party_status[code][field] = val;
  markDirty();
}

function setSecretStatus(idx, code, val) {
  if (!STATE.data.state.secrets[idx].statuses) STATE.data.state.secrets[idx].statuses = {};
  STATE.data.state.secrets[idx].statuses[code] = val;
  markDirty();
}

function addSecret() {
  const next = STATE.data.state.secrets.length + 1;
  const statuses = {};
  for (const c of STATE.data.characters) statuses[c.code] = '[ไม่รู้]';
  STATE.data.state.secrets.push({
    id: `S${String(next).padStart(2, '0')}`, truth: '', statuses, reader_status: '[ไม่รู้]', blast_radius: ''
  });
  markDirty();
  renderCurrentTab();
}

function addLie() {
  const next = STATE.data.state.lies.length + 1;
  STATE.data.state.lies.push({
    id: `L${String(next).padStart(2, '0')}`, liar: '', targets: '', cover_story: '', weak_point: ''
  });
  markDirty();
  renderCurrentTab();
}

// ---------------- ENGINE STYLES & GOLDEN SAMPLES TAB ----------------
function renderEngineTab(root) {
  const es = STATE.meta.engine_styles;
  const allFiles = [
    ...(es.style_files || []).map(f => ({ ...f, group: 'Style Guides & Blacklist' })),
    ...(es.golden_files || []).map(f => ({ ...f, group: 'Golden Samples' })),
  ];
  if (!STATE.engineFileRel && allFiles.length) {
    openEngineFile(allFiles[0].rel_path);
    return;
  }

  const isPenB = STATE.engineFileRel && STATE.engineFileRel.endsWith('pen_name_B_style.md');

  root.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h2>จัดการไฟล์ 00_engine/styles/ & Golden Samples</h2>
        <button class="btn btn-sm" onclick="openModal('newSampleModal')">+ สร้าง Golden Sample ใหม่</button>
      </div>
      <div class="char-tabs">
        ${allFiles.map(f => `
          <button class="char-tab ${STATE.engineFileRel === f.rel_path ? 'active' : ''}" onclick="openEngineFile('${esc(f.rel_path)}')">
            ${esc(f.name)} ${f.is_empty ? '<span style="color:#e3b973;">(ว่าง)</span>' : ''}
          </button>
        `).join('')}
      </div>
    </div>

    ${STATE.engineFileRel ? `
      <div class="card">
        <div class="card-head">
          <h2>กำลังแก้ไข: <code>${esc(STATE.engineFileRel)}</code></h2>
          <div style="display:flex; gap:8px;">
            ${isPenB ? `<button class="btn btn-adult btn-sm" onclick="loadDefaultPenNameB()">เติมเทมเพลตมาตรฐาน</button>` : ''}
            <button class="btn btn-primary btn-sm" onclick="saveEngineFile()">บันทึกไฟล์นี้</button>
          </div>
        </div>
        <textarea id="engineEditor" class="code-editor" oninput="STATE.engineFileContent=this.value;">${esc(STATE.engineFileContent)}</textarea>
      </div>
    ` : ''}
  `;
}

// ---------------- GUIDE, GLOSSARY & STANDARD DEMO LAUNCHER TAB ----------------
function renderGuideTab(root) {
  const projects = STATE.meta?.projects || [];
  const hasDemo1 = projects.some(p => p.slug === 'demo_01_glass_vault');
  const hasDemo2 = projects.some(p => p.slug === 'demo_02_velvet_clause');
  const cats = ['ทั้งหมด', 'โครงเรื่อง', 'ตัวละคร', 'ความสัมพันธ์', 'คุมภาษา & Anti-Slop', 'โหมด 18+'];
  const q = (STATE.glossarySearch || '').trim().toLowerCase();

  const entries = Object.entries(FIELD_HELP).filter(([, item]) => {
    if (STATE.glossaryCat !== 'ทั้งหมด' && item.cat !== STATE.glossaryCat) return false;
    if (!q) return true;
    return [item.title, item.meaning, item.tip, item.example, item.cat].join(' ').toLowerCase().includes(q);
  });

  root.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h2>โปรเจกต์ตัวอย่างพร้อมกรอกครบทุกช่อง (2 เรื่อง: โหมดปกติ + โหมด 18+)</h2>
        <span class="muted">สร้างเป็นโฟลเดอร์ <code>demo_</code> แยกต่างหาก ไม่ทับงานจริง และลบทิ้งเมื่อไหร่ก็ได้</span>
      </div>
      <div class="grid-2">
        <div class="card" style="background: var(--input); padding: 14px;">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
            <strong>Demo 1: ห้องนิรภัยกระจก (โหมดปกติ 15+)</strong>
            <span class="badge ok">4 ตัวละคร · ไซไฟ-สืบสวน</span>
          </div>
          <p class="card-sub">
            ตัวอย่างการกรอก Logline, Hard Rules, Voice DNA 4 สไตล์ไม่ซ้ำกัน, ตารางสรรพนาม 4x4, คู่ปะทะ, สถานะเริ่มต้น ch_00, ความลับ S01–S02 และคำโกหก L01
          </p>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn btn-primary btn-sm" onclick="createOrOpenDemo('standard', false)">${hasDemo1 ? 'เปิดดู Demo 1' : '+ สร้าง & เปิด Demo 1'}</button>
            ${hasDemo1 ? `<button class="btn btn-sm" onclick="createOrOpenDemo('standard', true)">รีเซ็ต</button>` : ''}
            ${hasDemo1 ? `<button class="btn btn-danger btn-sm" onclick="deleteDemo('demo_01_glass_vault')">ลบ Demo 1</button>` : ''}
          </div>
        </div>

        <div class="card adult-card" style="padding: 14px;">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
            <strong>Demo 2: สัญญาใต้เงากำมะหยี่ (โหมด 18+)</strong>
            <span class="badge adult">3 ตัวละคร · 20+ ดราม่าเกมอำนาจ</span>
          </div>
          <p class="card-sub">
            ตัวอย่างการเปิดโหมด 18+, ล็อกแพลตฟอร์มเป้าหมาย (readAwrite/MEB/Kobo), Heat Tier 2, Hybrid Explicit Marker, มิเตอร์ความตึงเครียด 2/5 และตารางสรรพนามเปลี่ยนตามอารมณ์
          </p>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn btn-adult btn-sm" onclick="createOrOpenDemo('adult', false)">${hasDemo2 ? 'เปิดดู Demo 2 (18+)' : '+ สร้าง & เปิด Demo 2 (18+)'}</button>
            ${hasDemo2 ? `<button class="btn btn-sm" onclick="createOrOpenDemo('adult', true)">รีเซ็ต</button>` : ''}
            ${hasDemo2 ? `<button class="btn btn-danger btn-sm" onclick="deleteDemo('demo_02_velvet_clause')">ลบ Demo 2</button>` : ''}
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>แผนที่การทำงานสำหรับมือใหม่ (4 ขั้นตั้งแต่ต้นจนจบตอน)</h2>
        <span class="muted">กรอกแค่ช่องป้าย [จำเป็น] ก่อนก็เริ่มตอนที่ 1 ได้เลย</span>
      </div>
      <div class="workflow-steps">
        <div class="wf-card">
          <div class="wf-num">STEP A · เตรียมข้อมูลในแอปนี้</div>
          <strong>กรอก Step 1–6 (เน้นป้าย [จำเป็น])</strong>
          <div class="muted">ตั้งชื่อเรื่อง, Logline, กฎเหล็ก 1–2 ข้อ, สร้างตัวละคร + น้ำเสียงพูด, กรอกตารางสรรพนาม และจุดเปิดตอนที่ 1</div>
        </div>
        <div class="wf-card">
          <div class="wf-num">STEP B · แปลงไฟล์อัตโนมัติ</div>
          <strong>กด Compile เป็นไฟล์ .md</strong>
          <div class="muted">แอปจะสร้างไฟล์มาตรฐานใน <code>01_bible/</code> และ <code>02_state/</code> พร้อมชุดคำสั่งส่งต่อให้ Antigravity</div>
        </div>
        <div class="wf-card">
          <div class="wf-num">STEP C · ผลิตตอนบน Antigravity</div>
          <strong>รันสายพาน 5 บทบาท</strong>
          <div class="muted">1. Director (วาง Beat) → 2. Table Read (ซ้อมบท) → 3. Drafter (เขียนร่าง) → 4. De-AI Editor (เฉือนกลิ่น AI) → 5. State Updater</div>
        </div>
        <div class="wf-card">
          <div class="wf-num">STEP D · เก็บเวอร์ชัน & ขยาย</div>
          <strong>ให้ Antigravity Commit ลง Git</strong>
          <div class="muted">หลังจบตอนที่ 1 แอปจะล็อก <code>02_state/</code> อัตโนมัติ (State Lock) คุณยังกลับมาแก้ <code>01_bible/</code> เพิ่มได้โดยไม่ทับความจำตอนล่าสุด</div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>เทียบตัวอย่าง: กรอกแบบกว้าง (AI จะเขียนมั่ว) vs กรอกแบบคม (AI เขียนดี)</h2>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th style="width:150px;">หัวข้อ</th><th>กรอกแบบกว้าง (หลีกเลี่ยง)</th><th>กรอกแบบคม (AI เขียนลื่นและมีมิติ)</th></tr></thead>
          <tbody>
            <tr>
              <td><strong>Logline</strong></td>
              <td style="color:#e295a5;">กลุ่มเพื่อน 4 คนต้องไปผจญภัยและไขปริศนาอันตรายด้วยกัน</td>
              <td style="color:#a7dfc1;">ทีมเก็บกู้ข้อมูล 4 คนต้องเจาะห้องนิรภัยใต้น้ำภายใน 48 ชม. ก่อนหลักฐานปลอมจะส่งพวกเขาเข้าคุก</td>
            </tr>
            <tr>
              <td><strong>Hard Rules</strong></td>
              <td style="color:#e295a5;">โลกนี้มีเทคโนโลยีล้ำสมัยมาก แต่ก็อันตราย</td>
              <td style="color:#a7dfc1;">เจาะระบบได้นานสุด 4 นาที ถ้าเกินชิปจะไหม้และตัดสัญญาณทั้งทีมทันที</td>
            </tr>
            <tr>
              <td><strong>Voice DNA</strong></td>
              <td style="color:#e295a5;">เป็นคนพูดจาดี ฉลาด และบางทีก็ขี้เล่น</td>
              <td style="color:#a7dfc1;">พูดสั้นห้วนตัดบท ลงท้าย "วะ, จบนะ" ห้ามพูดปลอบใจซึ้งๆ หรือขอโทษตรงๆ</td>
            </tr>
            <tr>
              <td><strong>Subtext</strong></td>
              <td style="color:#e295a5;">เวลาโกรธจะโมโหมาก เวลาเป็นห่วงจะดูแลเพื่อน</td>
              <td style="color:#a7dfc1;">เวลาโกรธจะเงียบแล้วเคาะโต๊ะ เวลาเป็นห่วงจะด่าว่าโง่แล้วโยนกล่องยาให้โดยไม่มองหน้า</td>
            </tr>
            <tr>
              <td><strong>จุดเปิดตอนที่ 1</strong></td>
              <td style="color:#e295a5;">เริ่มจากแนะนำตัวละครทั้ง 4 คนว่าเจอกันได้ยังไง</td>
              <td style="color:#a7dfc1;">เปิดฉากตรงวินาทีที่คินเลื่อนเคสที่มีรอยกรีดไปตรงหน้าฝ้าย ก่อนมินจะเดินเข้ามา</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>พจนานุกรมคำศัพท์นิยาย & ระบบ Story Engine (${entries.length} คำ)</h2>
        <input type="search" style="max-width:280px;" placeholder="พิมพ์ค้นหาคำศัพท์ เช่น POV, Subtext, Logline..." value="${esc(STATE.glossarySearch)}" oninput="STATE.glossarySearch=this.value; renderCurrentTab();" />
      </div>
      <div class="char-tabs">
        ${cats.map(cat => `
          <button class="char-tab ${STATE.glossaryCat === cat ? 'active' : ''}" onclick="STATE.glossaryCat='${esc(cat)}'; renderCurrentTab();">${esc(cat)}</button>
        `).join('')}
      </div>
      <div class="glossary-grid">
        ${entries.length ? entries.map(([, item]) => `
          <div class="glossary-item">
            <h4><span>${esc(item.title)}</span><span class="badge">${esc(item.cat)}</span></h4>
            <div>${esc(item.meaning)}</div>
            <div class="muted"><strong>เคล็ดลับ:</strong> ${esc(item.tip)}</div>
            <div class="glossary-ex"><strong>ตัวอย่าง:</strong> ${esc(item.example)}</div>
          </div>
        `).join('') : '<div class="muted">ไม่พบคำศัพท์ที่ตรงกับคำค้นหา</div>'}
      </div>
    </div>
  `;
}

async function createOrOpenDemo(kind, overwrite) {
  try {
    if (overwrite && !confirm('ต้องการรีเซ็ตโปรเจกต์ตัวอย่างกลับเป็นค่าเริ่มต้นทั้งหมดหรือไม่?')) return;
    const res = await api('/api/projects/create-demo', {
      method: 'POST',
      body: JSON.stringify({ kind, overwrite }),
    });
    STATE.meta = await api('/api/meta');
    STATE.currentSlug = res.data.slug;
    STATE.data = res.data;
    STATE.stateLock = res.state_lock;
    STATE.orphans = res.orphans || [];
    STATE.sceneCharCodes = (STATE.data.characters || []).map(c => c.code);
    STATE.chaptersInfo = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/chapters`).catch(() => null);
    STATE.selectedChapter = (STATE.chaptersInfo?.chapters?.[0]?.name) || 'ch_01';
    clearDirty();
    updateChrome();
    renderProjectSelect();
    switchTab('step1');
    toast(res.created
      ? `สร้างและ Compile โปรเจกต์ตัวอย่าง ${res.data.slug} เรียบร้อย (${res.written_files.length} ไฟล์)`
      : `เปิดโปรเจกต์ตัวอย่าง ${res.data.slug} แล้ว`);
  } catch (e) {
    toast('โหลด Demo ไม่สำเร็จ: ' + e.message);
  }
}

async function deleteDemo(slug) {
  if (!confirm(`ต้องการลบโฟลเดอร์โปรเจกต์ตัวอย่าง "${slug}" ออกจากเครื่องหรือไม่?`)) return;
  try {
    await api(`/api/projects/demo/${encodeURIComponent(slug)}`, { method: 'DELETE' });
    STATE.meta = await api('/api/meta');
    if (STATE.currentSlug === slug) {
      STATE.currentSlug = null;
      STATE.data = null;
      if (STATE.meta.projects.length > 0) {
        await loadProject(STATE.meta.projects[0].slug);
      }
    }
    updateChrome();
    renderProjectSelect();
    renderCurrentTab();
    toast(`ลบโปรเจกต์ตัวอย่าง ${slug} เรียบร้อย`);
  } catch (e) {
    toast('ลบไม่สำเร็จ: ' + e.message);
  }
}

async function openEngineFile(relPath) {
  try {
    const res = await api(`/api/engine/file?rel_path=${encodeURIComponent(relPath)}`);
    STATE.engineFileRel = relPath;
    STATE.engineFileContent = res.content || '';
    if (STATE.activeTab !== 'engine') switchTab('engine');
    else renderCurrentTab();
  } catch (e) {
    toast('เปิดไฟล์ไม่สำเร็จ: ' + e.message);
  }
}

async function openPenBQuickFill() {
  await openEngineFile('00_engine/styles/pen_name_B_style.md');
  await loadDefaultPenNameB();
}

async function loadDefaultPenNameB() {
  const res = await api('/api/engine/default-pen-name-b');
  STATE.engineFileContent = res.content;
  const ed = document.getElementById('engineEditor');
  if (ed) ed.value = res.content;
  toast('โหลดเทมเพลต pen_name_B_style.md แล้ว — กด "บันทึกไฟล์นี้" เพื่อเซฟลงดิสก์');
}

async function saveEngineFile() {
  if (!STATE.engineFileRel) return;
  try {
    const res = await api('/api/engine/file', {
      method: 'POST',
      body: JSON.stringify({ rel_path: STATE.engineFileRel, content: STATE.engineFileContent }),
    });
    STATE.meta.engine_styles = res.engine_styles;
    toast(`บันทึก ${STATE.engineFileRel} สำเร็จ (${res.size} bytes)`);
    renderCurrentTab();
  } catch (e) {
    toast('บันทึกไม่สำเร็จ: ' + e.message);
  }
}

async function submitNewSample() {
  const filename = document.getElementById('gsFilename').value.trim();
  const title = document.getElementById('gsTitle').value.trim();
  const pen_name_style = document.getElementById('gsPenStyle').value;
  if (!filename) { toast('กรุณาระบุชื่อไฟล์'); return; }
  try {
    const res = await api('/api/engine/golden-samples', {
      method: 'POST',
      body: JSON.stringify({ filename, title, pen_name_style }),
    });
    STATE.meta.engine_styles = res.engine_styles;
    STATE.engineFileRel = res.rel_path;
    STATE.engineFileContent = res.content;
    closeModal('newSampleModal');
    toast(`สร้าง ${res.rel_path} แล้ว`);
    renderCurrentTab();
  } catch (e) {
    toast('สร้างไฟล์ไม่สำเร็จ: ' + e.message);
  }
}


// ---------------- CHAPTERS PIPELINE, 5-ROLE PROMPTS & EXPORT TAB ----------------
function buildChapterRolePrompt(roleKey) {
  const d = STATE.data;
  const slug = STATE.currentSlug;
  const ch = STATE.selectedChapter || 'ch_01';
  const chNum = ch.replace(/^ch_/, '');
  const selectedCodes = STATE.sceneCharCodes.length ? STATE.sceneCharCodes : d.characters.map(c => c.code);
  const charFileList = d.characters
    .filter(c => selectedCodes.includes(c.code))
    .map(c => `\`projects/${slug}/01_bible/characters/${c.code.toLowerCase()}_${(c.file_slug || c.code).toLowerCase()}.md\``)
    .join(', ');
  const goldenList = (d.style.golden_samples || []).length
    ? d.style.golden_samples.map(g => `\`${g}\``).join(', ')
    : '`00_engine/styles/golden_samples/` (ถ้ามี)';
  const noteLine = STATE.chapterNote.trim()
    ? `\nทิศทาง/โจทย์เพิ่มเติมจากผู้เขียน: ${STATE.chapterNote.trim()}`
    : '';
  const hybridLine = (d.mode_18plus && d.style.hybrid_explicit_marker)
    ? '\n(โหมด 18+ Hybrid Marker: เขียนฉากปูอารมณ์ถึงจุดข้ามเส้นแล้ววาง `[INSERT_EXPLICIT_SCENE_HERE: สรุปผลลัพธ์ทางอารมณ์/ดุลอำนาจ]` จากนั้นเขียน Aftermath ต่อจนถึง Hard Cut)'
    : '';

  if (roleKey === 'director') {
    return (
      `รับบทตาม \`00_engine/roles/01_director.md\`\n` +
      `อ่านไฟล์ตาม Context Recipe ของโปรเจกต์ \`projects/${slug}/\` ได้แก่:\n` +
      `- \`projects/${slug}/01_bible/series_bible.md\`\n` +
      `- \`projects/${slug}/01_bible/relationships.md\`\n` +
      `- \`projects/${slug}/02_state/current_state.md\`\n` +
      `- \`projects/${slug}/02_state/knowledge_matrix.md\`\n` +
      `- \`projects/${slug}/02_state/chapter_summaries.md\`\n\n` +
      `ช่วยวาง Beat Sheet สำหรับตอนที่ ${chNum} แล้วบันทึกผลลัพธ์ลงใน \`projects/${slug}/03_chapters/${ch}/01_beat.md\`${noteLine}`
    );
  }
  if (roleKey === 'table_read') {
    return (
      `รับบทตาม \`00_engine/roles/02_table_read.md\`\n` +
      `อ่านไฟล์ตาม Context Recipe (โหลดเฉพาะตัวละครที่เข้าฉาก):\n` +
      `- \`projects/${slug}/03_chapters/${ch}/01_beat.md\`\n` +
      `- \`projects/${slug}/01_bible/relationships.md\`\n` +
      `- \`projects/${slug}/02_state/knowledge_matrix.md\`\n` +
      `- ไฟล์ตัวละครที่เข้าฉาก: ${charFileList || '(ยังไม่ได้เลือกตัวละคร)'}\n\n` +
      `ช่วยจำลองการซ้อมบทเฉพาะฉากที่ติดแท็ก [NEEDS_TABLE_READ: YES] คุมสรรพนามและห้ามหลุดความลับเกิน knowledge_matrix.md แล้วบันทึกลง \`projects/${slug}/03_chapters/${ch}/02_table_read.md\`${noteLine}`
    );
  }
  if (roleKey === 'drafter') {
    return (
      `รับบทตาม \`00_engine/roles/03_drafter.md\`\n` +
      `อ่านไฟล์ตาม Context Recipe:\n` +
      `- \`projects/${slug}/03_chapters/${ch}/01_beat.md\`\n` +
      `- \`projects/${slug}/03_chapters/${ch}/02_table_read.md\` (ถ้ามี)\n` +
      `- ไฟล์ตัวละครในฉาก: ${charFileList || '(ทั้งหมด)'}\n` +
      `- \`${d.style.base_style_file}\` + \`projects/${slug}/01_bible/style_override.md\`\n` +
      `- \`${d.style.blacklist_file}\` + ${goldenList}\n\n` +
      `เขียนร่างตอนที่ ${chNum} ฉบับเต็มเป็นภาษาไทยที่ลื่นไหล บันทึกเฉพาะเนื้อหานิยายล้วนๆ ลงใน \`projects/${slug}/03_chapters/${ch}/03_draft.md\`${hybridLine}${noteLine}`
    );
  }
  if (roleKey === 'editor') {
    return (
      `[แนะนำ: เปิดแชท/Session ใหม่ที่สะอาดก่อนรันคำสั่งนี้]\n` +
      `รับบทตาม \`00_engine/roles/04_de_ai_editor.md\`\n` +
      `อ่านไฟล์ตาม Context Recipe:\n` +
      `- \`projects/${slug}/03_chapters/${ch}/03_draft.md\`\n` +
      `- \`${d.style.blacklist_file}\`\n` +
      `- \`${d.style.base_style_file}\` + \`projects/${slug}/01_bible/style_override.md\`\n` +
      `- ${goldenList}\n` +
      `- \`projects/${slug}/02_state/knowledge_matrix.md\`\n\n` +
      `ทำการผ่าตัด 5 รอบเพื่อล้างกลิ่น AI ตัดคำฟุ่มเฟือย 15-20% และจูนจังหวะภาษาให้ตรง Golden Sample บันทึกเฉพาะเนื้อหานิยายสมบูรณ์ลง \`projects/${slug}/03_chapters/${ch}/04_final.md\` และแสดง Editor Audit Report แยกไว้ในแชท`
    );
  }
  return (
    `รับบทตาม \`00_engine/roles/05_state_updater.md\`\n` +
    `อ่าน \`projects/${slug}/03_chapters/${ch}/04_final.md\` เทียบกับ \`01_bible/series_bible.md\` และไฟล์เดิมใน \`projects/${slug}/02_state/\`\n` +
    `1. ตรวจ Continuity Alert\n` +
    `2. อัปเดต \`projects/${slug}/02_state/current_state.md\`, \`knowledge_matrix.md\` และต่อท้าย \`chapter_summaries.md\`\n` +
    `3. เมื่อเรียบร้อยแล้วช่วย \`git add projects/${slug}/03_chapters/${ch}/ projects/${slug}/02_state/\` แล้ว commit ด้วยข้อความ \`feat(${slug}/${ch}): finalize chapter and sync story state\` และ push ขึ้น GitHub`
  );
}

async function refreshChapters(keepSelection = true) {
  if (!STATE.currentSlug) return;
  const info = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/chapters`);
  STATE.chaptersInfo = info;
  STATE.stateLock = info.state_lock;
  if (!keepSelection || !info.chapters.some(c => c.name === STATE.selectedChapter)) {
    STATE.selectedChapter = info.chapters[0]?.name || 'ch_01';
  }
  updateChrome();
  renderCurrentTab();
}

async function createNextChapter() {
  if (!STATE.currentSlug) return;
  try {
    const res = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/chapters/next`, { method: 'POST' });
    STATE.chaptersInfo = res;
    STATE.selectedChapter = res.created_chapter;
    STATE.chapterFileRel = null;
    updateChrome();
    renderCurrentTab();
    toast(`สร้างโฟลเดอร์ตอนใหม่ ${res.created_chapter} แล้ว`);
  } catch (e) {
    toast('สร้างตอนใหม่ไม่สำเร็จ: ' + e.message);
  }
}

async function openChapterFile(relPath) {
  if (!STATE.currentSlug) return;
  try {
    const res = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/chapters/file?rel_path=${encodeURIComponent(relPath)}`);
    STATE.chapterFileRel = relPath;
    STATE.chapterFileContent = res.content || '';
    STATE.chapterFileHasMarker = !!res.has_explicit_marker;
    renderCurrentTab();
  } catch (e) {
    toast('เปิดไฟล์ไม่สำเร็จ: ' + e.message);
  }
}

async function saveChapterFile() {
  if (!STATE.currentSlug || !STATE.chapterFileRel) return;
  try {
    const res = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/chapters/file`, {
      method: 'POST',
      body: JSON.stringify({ rel_path: STATE.chapterFileRel, content: STATE.chapterFileContent }),
    });
    STATE.chaptersInfo = res;
    STATE.stateLock = res.state_lock;
    STATE.chapterFileHasMarker = !!res.has_explicit_marker;
    updateChrome();
    renderCurrentTab();
    toast(`บันทึก ${STATE.chapterFileRel} สำเร็จ (${res.size} bytes)`);
  } catch (e) {
    toast('บันทึกไฟล์ตอนไม่สำเร็จ: ' + e.message);
  }
}

async function runCompileManuscript() {
  if (!STATE.currentSlug) return;
  try {
    const res = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/export/manuscript`, { method: 'POST' });
    STATE.chaptersInfo = res;
    STATE.chapterFileRel = '04_export/manuscript_full.md';
    STATE.chapterFileContent = res.content || '';
    STATE.chapterFileHasMarker = (res.marker_chapters || []).length > 0;
    renderCurrentTab();
    const warnTxt = res.marker_chapters.length
      ? ` (คำเตือน: พบ [INSERT_EXPLICIT_SCENE_HERE] ค้างใน ${res.marker_chapters.join(', ')})`
      : '';
    toast(`รวมเล่มสำเร็จ ${res.included_chapters.length} ตอน (${res.total_chars.toLocaleString()} ตัวอักษร)${warnTxt}`);
  } catch (e) {
    toast('รวมเล่มไม่สำเร็จ: ' + e.message);
  }
}

function renderChaptersTab(root) {
  const info = STATE.chaptersInfo;
  if (!info) {
    refreshChapters(true);
    root.innerHTML = '<div class="card"><div class="muted">กำลังโหลดรายการตอน...</div></div>';
    return;
  }
  const chapters = info.chapters || [];
  const curChObj = chapters.find(c => c.name === STATE.selectedChapter) || chapters[0];
  if (curChObj) STATE.selectedChapter = curChObj.name;
  const stages = curChObj?.stages || {};
  const promptText = buildChapterRolePrompt(STATE.activePromptRole);
  const rolesMeta = [
    { key: 'director', label: '1. Director (Beat)' },
    { key: 'table_read', label: '2. Table Read (ซ้อมบท)' },
    { key: 'drafter', label: '3. Drafter (เขียนร่าง)' },
    { key: 'editor', label: '4. De-AI Editor (เฉือน)' },
    { key: 'updater', label: '5. State Updater + Git' },
  ];

  root.innerHTML = `
    <div class="card">
      <div class="card-head">
        <h2>จัดการตอนและสายพานการผลิต (03_chapters/)</h2>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <button class="btn btn-sm" onclick="refreshChapters(true)">รีเฟรชไฟล์จากดิสก์</button>
          <button class="btn btn-sm" onclick="createNextChapter()">+ สร้างตอนถัดไป</button>
          <button class="btn btn-success btn-sm" onclick="runCompileManuscript()">รวมเล่ม manuscript_full.md</button>
        </div>
      </div>

      <div class="char-tabs">
        ${chapters.map(ch => {
          const st = ch.stages || {};
          const dots = ['01_beat.md', '02_table_read.md', '03_draft.md', '04_final.md'].map(f => {
            const cls = st[f]?.has_explicit_marker ? 'dot warn' : (st[f]?.filled ? 'dot on' : 'dot');
            return `<span class="${cls}" title="${f}"></span>`;
          }).join('');
          return `
            <button class="char-tab ${ch.name === STATE.selectedChapter ? 'active' : ''}" onclick="STATE.selectedChapter='${esc(ch.name)}'; STATE.chapterFileRel=null; renderCurrentTab();">
              ${esc(ch.name)}<span class="dot-row">${dots}</span>
            </button>
          `;
        }).join('')}
      </div>
      <div class="muted">จุดสีเขียว = มีเนื้อหาแล้ว (Beat / Table Read / Draft / Final) · จุดสีเหลือง = ยังมีป้าย <code>[INSERT_EXPLICIT_SCENE_HERE]</code> รอเติม</div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>ตัวสร้างคำสั่ง 5 บทบาทสำหรับ Antigravity — ตอน <code>${esc(STATE.selectedChapter)}</code></h2>
        <span class="muted">เลือกบทบาทแล้วกดคัดลอกไปวางใน Antigravity ได้เลย ไม่ต้องจำสูตร Context Recipe เอง</span>
      </div>

      <div class="grid-2">
        <div class="field">
          <label>ตัวละครที่เข้าฉากในตอนนี้ (ใช้กับ Table Read & Drafter)</label>
          <div class="checkbox-group">
            ${STATE.data.characters.map(c => `
              <label class="chip">
                <input type="checkbox" ${STATE.sceneCharCodes.includes(c.code) ? 'checked' : ''} onchange="toggleArrayItem(STATE.sceneCharCodes, '${c.code}', this.checked); renderCurrentTab();" />
                ${esc(c.code)} (${esc(c.name || c.code)})
              </label>
            `).join('')}
          </div>
        </div>
        <div class="field">
          <label>โจทย์/โน้ตเพิ่มเติมสำหรับตอนนี้ (ถ้ามี)</label>
          <input type="text" value="${esc(STATE.chapterNote)}" placeholder="เช่น ตอนนี้ให้เน้นฉากเถียงเรื่องซีลเคส และยังไม่เฉลย S02" oninput="STATE.chapterNote=this.value; document.getElementById('chapterRolePromptBox').textContent=buildChapterRolePrompt(STATE.activePromptRole);" />
        </div>
      </div>

      <div class="char-tabs">
        ${rolesMeta.map(r => `
          <button class="char-tab ${STATE.activePromptRole === r.key ? 'active' : ''}" onclick="STATE.activePromptRole='${r.key}'; renderCurrentTab();">${esc(r.label)}</button>
        `).join('')}
      </div>

      <pre class="prompt-box" id="chapterRolePromptBox">${esc(promptText)}</pre>
      <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
        <button class="btn btn-primary btn-sm" onclick="copyBox('chapterRolePromptBox')">คัดลอกคำสั่งนี้ไปวางใน Antigravity</button>
        <span class="muted">${STATE.activePromptRole === 'editor' ? 'สำคัญ: เปิดแชทใหม่บน Antigravity ก่อนวางคำสั่ง De-AI Editor เพื่อให้เฉือนคำได้คมที่สุด' : ''}</span>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <h2>เปิดอ่าน / เกลาภาษา / เติมฉากในไฟล์โดยตรง</h2>
        <span class="muted">ใช้สำหรับ Human Final Polish หรือเติมฉากตรงป้าย [INSERT_EXPLICIT_SCENE_HERE]</span>
      </div>

      <div class="char-tabs">
        ${['01_beat.md', '02_table_read.md', '03_draft.md', '04_final.md'].map(fname => {
          const meta = stages[fname] || {};
          const rel = `03_chapters/${STATE.selectedChapter}/${fname}`;
          const tag = meta.has_explicit_marker ? ' [รอเติมฉาก]' : (meta.filled ? ` (${meta.char_count.toLocaleString()} ตัว)` : ' (ว่าง)');
          return `<button class="char-tab ${STATE.chapterFileRel === rel ? 'active' : ''}" onclick="openChapterFile('${esc(rel)}')">${esc(fname)}${tag}</button>`;
        }).join('')}
        <button class="char-tab ${STATE.chapterFileRel === '02_state/current_state.md' ? 'active' : ''}" onclick="openChapterFile('02_state/current_state.md')">current_state.md</button>
        <button class="char-tab ${STATE.chapterFileRel === '04_export/blurb_and_tags.md' ? 'active' : ''}" onclick="openChapterFile('04_export/blurb_and_tags.md')">blurb_and_tags.md</button>
        <button class="char-tab ${STATE.chapterFileRel === '04_export/manuscript_full.md' ? 'active' : ''}" onclick="openChapterFile('04_export/manuscript_full.md')">manuscript_full.md</button>
      </div>

      ${STATE.chapterFileRel ? `
        ${STATE.chapterFileHasMarker ? `
          <div class="banner warn">
            <span>พบป้าย <code>[INSERT_EXPLICIT_SCENE_HERE]</code> ในไฟล์นี้ — เติมเนื้อหาช่วงนั้นด้วยมือตัวเองหรือ Local LLM แล้วกดบันทึกก่อนรวมเล่ม</span>
          </div>
        ` : ''}
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
          <span class="muted">กำลังเปิด: <code>projects/${esc(STATE.currentSlug)}/${esc(STATE.chapterFileRel)}</code></span>
          <button class="btn btn-primary btn-sm" onclick="saveChapterFile()">บันทึกไฟล์นี้ (Ctrl+S)</button>
        </div>
        <textarea class="code-editor" oninput="STATE.chapterFileContent=this.value; STATE.chapterFileHasMarker=this.value.includes('[INSERT_EXPLICIT_SCENE_HERE');">${esc(STATE.chapterFileContent)}</textarea>
      ` : '<div class="muted">คลิกเลือกไฟล์ด้านบนเพื่อเปิดอ่านหรือแก้ไขเนื้อหา</div>'}
    </div>
  `;
}

// ---------------- MODALS & ACTIONS ----------------
function toggleArrayItem(arr, val, checked) {
  const idx = arr.indexOf(val);
  if (checked && idx === -1) arr.push(val);
  if (!checked && idx !== -1) arr.splice(idx, 1);
  markDirty();
}

function openNewProjectModal() {
  document.getElementById('npSlug').value = '';
  document.getElementById('npTitle').value = '';
  document.getElementById('npCharCount').value = 5;
  document.getElementById('np18').checked = false;
  openModal('newProjectModal');
}

async function submitNewProject() {
  const slug = document.getElementById('npSlug').value.trim();
  const title = document.getElementById('npTitle').value.trim();
  const character_count = parseInt(document.getElementById('npCharCount').value, 10) || 5;
  const mode_18plus = document.getElementById('np18').checked;
  if (!slug) { toast('กรุณาระบุ Project Slug'); return; }
  try {
    const res = await api('/api/projects', {
      method: 'POST',
      body: JSON.stringify({ slug, title, character_count, mode_18plus }),
    });
    STATE.meta = await api('/api/meta');
    STATE.currentSlug = res.data.slug;
    STATE.data = res.data;
    STATE.stateLock = res.state_lock;
    STATE.orphans = res.orphans || [];
    clearDirty();
    closeModal('newProjectModal');
    updateChrome();
    renderProjectSelect();
    switchTab('step1');
    toast(`สร้างโปรเจกต์ ${res.data.slug} สำเร็จ`);
  } catch (e) {
    toast('สร้างโปรเจกต์ไม่สำเร็จ: ' + e.message);
  }
}

async function saveDraft() {
  if (!STATE.data || !STATE.currentSlug) return;
  try {
    const res = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/save-draft`, {
      method: 'POST',
      body: JSON.stringify(STATE.data),
    });
    STATE.data.updated_at = res.updated_at;
    STATE.orphans = res.orphans || [];
    clearDirty();
    toast('บันทึก project_data.json เรียบร้อย');
  } catch (e) {
    toast('บันทึกไม่สำเร็จ: ' + e.message);
  }
}

async function openCompileModal() {
  if (!STATE.data || !STATE.currentSlug) { toast('กรุณาเลือกหรือสร้างโปรเจกต์ก่อน'); return; }
  await saveDraft();
  document.getElementById('compileResultBox').style.display = 'none';
  document.getElementById('compileResultBox').innerHTML = '';
  document.getElementById('orphanPreview').textContent = STATE.orphans.length
    ? `${STATE.orphans.length} ไฟล์: ${STATE.orphans.join(', ')}`
    : '0 ไฟล์';

  const forceWrap = document.getElementById('forceStateWrap');
  document.getElementById('cmpForceState').checked = false;
  if (STATE.stateLock.locked) {
    forceWrap.style.display = 'block';
    document.getElementById('cmpState').checked = false;
  } else {
    forceWrap.style.display = 'none';
    document.getElementById('cmpState').checked = true;
  }

  const warnings = [];
  const collisions = getVoiceCollisions();
  if (collisions.length) {
    warnings.push(`<div class="banner warn"><span>พบคำลงท้ายตัวละครซ้ำกัน: ${collisions.map(x => esc(x.token)).join(', ')}</span></div>`);
  }
  const styleMeta = (STATE.meta.engine_styles.style_files || []).find(f => f.rel_path === STATE.data.style.base_style_file);
  if (styleMeta && styleMeta.is_empty) {
    warnings.push(`<div class="banner warn"><span>ไฟล์สไตล์ <code>${esc(styleMeta.name)}</code> ยังว่างอยู่ — แนะนำเติมเนื้อหาในแท็บ Engine Styles ก่อนรัน Antigravity</span></div>`);
  }
  document.getElementById('compileWarnings').innerHTML = warnings.join('');
  openModal('compileModal');
}

async function runCompile() {
  try {
    const res = await api(`/api/projects/${encodeURIComponent(STATE.currentSlug)}/compile`, {
      method: 'POST',
      body: JSON.stringify({
        data: STATE.data,
        compile_bible: document.getElementById('cmpBible').checked,
        compile_state: document.getElementById('cmpState').checked || document.getElementById('cmpForceState').checked,
        force_overwrite_state: document.getElementById('cmpForceState').checked,
        clean_orphans: document.getElementById('cmpOrphans').checked,
      }),
    });
    STATE.orphans = [];
    clearDirty();
    const box = document.getElementById('compileResultBox');
    box.style.display = 'flex';
    box.innerHTML = `
      <div class="banner ok">
        <span>Compile สำเร็จ: เขียน ${res.written_files.length} ไฟล์${res.deleted_orphans.length ? `, ลบไฟล์เก่า ${res.deleted_orphans.length} ไฟล์` : ''}${res.skipped_state_due_to_lock ? ' (ข้าม 02_state/ ตาม State Lock)' : ''}</span>
      </div>
      ${res.style_warning ? `<div class="banner warn"><span>${esc(res.style_warning)}</span></div>` : ''}
      <div class="field">
        <label>คำสั่งที่ 1 สำหรับ Antigravity — ตรวจไฟล์ + Git Commit & Push</label>
        <pre class="prompt-box" id="handoffCommit">${esc(res.handoff_prompts.commit_and_verify)}</pre>
        <button class="btn btn-sm" style="align-self:flex-start;" onclick="copyBox('handoffCommit')">คัดลอกคำสั่ง Git Commit</button>
      </div>
      <div class="field">
        <label>คำสั่งที่ 2 สำหรับ Antigravity — เริ่มวาง Beat Sheet ตอนที่ 1 (Role 01 Director)</label>
        <pre class="prompt-box" id="handoffDirector">${esc(res.handoff_prompts.start_ch01_director)}</pre>
        <button class="btn btn-sm" style="align-self:flex-start;" onclick="copyBox('handoffDirector')">คัดลอกคำสั่งเริ่มตอนที่ 1</button>
      </div>
    `;
    toast('Compile ไฟล์ .md ครบทั้งหมดแล้ว');
  } catch (e) {
    toast('Compile ไม่สำเร็จ: ' + e.message);
  }
}

async function copyBox(id) {
  const txt = document.getElementById(id).textContent;
  await navigator.clipboard.writeText(txt);
  toast('คัดลอกคำสั่งลง Clipboard แล้ว พร้อมวางใน Antigravity');
}

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal-backdrop.open').forEach(m => m.classList.remove('open'));
  }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
    e.preventDefault();
    if (STATE.activeTab === 'engine') saveEngineFile();
    else if (STATE.activeTab === 'chapters') saveChapterFile();
    else if (STATE.activeTab !== 'guide') saveDraft();
  }
});

initApp();
</script>
</body>
</html>
"""


def main() -> None:
    global REPO_ROOT
    parser = argparse.ArgumentParser(description="Story Studio v3 — Local Web UI for Story Engine")
    parser.add_argument("--root", default=None, help="Path to Story_Engine repo root (default: auto-detect)")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
    args = parser.parse_args()

    REPO_ROOT = resolve_repo_root(args.root)
    url = f"http://{args.host}:{args.port}"
    print(f"Story Studio v3 running at {url}")
    print(f"Repository root: {REPO_ROOT}")

    if not args.no_browser:
        def _open_browser() -> None:
            time.sleep(0.8)
            webbrowser.open(url)
        threading.Thread(target=_open_browser, daemon=True).start()

    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
