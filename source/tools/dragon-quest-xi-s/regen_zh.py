#!/usr/bin/env python3
"""Targeted zh-Hans retargeting of DQXI companion tables.

Preserves every structural result of the official (English) tables and only
repoints text offsets / file pins at the Simplified Chinese text tables and
font in the player's own paks. Run on Ubuntu where the extracted romfs is.
"""
import re
import struct
import sys
import zlib
from pathlib import Path

SRC = Path.home() / "dqxi112/src"
MOD = SRC / "native/modules"
sys.path.insert(0, str(SRC / "tools/dragon-quest-xi-s"))
import game_files  # noqa: E402

ZSTD = "/opt/peanuts-work/peanuts-duo-fullscreen/third_party/zstd-zbic/lib"
keep, lib = game_files.temporary_library(ZSTD)
game = game_files.Game(str(Path.home() / "dqxi112/romfs"), lib)

EN = "L10N/en/DataTables/Text/"
ZH = "L10N/zh-Hans/DataTables/Text/"


class Pins:
    def __init__(self):
        self.blocks = []

    def pin(self, name, path, picture=""):
        archive, offset, _, raw_size, *_ = game.files[path]
        pak = ("pakchunk0-Switch.pak", "pakchunk1-Switch.pak").index(archive.name)
        stored, sizes, _ = game.stored(path)
        raw, first, layout = game.read(path), len(self.blocks), ""
        if not sizes:
            raise ValueError(f"{path} is not packed")
        self.blocks.extend(sizes)
        if picture:
            at = raw.index(b"PF_" + picture.encode() + b"\0")
            w, h, data = *struct.unpack_from("<ii", raw, at - 16), at + len(picture) + 4 + 36
            size = struct.unpack_from("<I", raw, data - 16)[0]
            if struct.unpack_from("<ii", raw, data + size) != (w, h):
                raise ValueError(f"{path}: not the picture's layout")
            layout = f"{w}, {h}, {at}, {data}, {size}"
        return (f'{{"{name}", {pak}, {offset}ULL, {len(stored)}u, {raw_size}u, {first}u, {len(sizes)}u, '
                f'0x{zlib.crc32(stored):08x}u, 0x{zlib.crc32(raw):08x}u, {{{layout}}}}}', len(sizes))


def wrap(values, n):
    values = list(map(str, values))
    return ["    " + ", ".join(values[i:i + n]) + "," for i in range(0, len(values), n)]


def read(name):
    return (MOD / name).read_text(encoding="utf-8")


def write(name, text):
    (MOD / name).write_text(text, encoding="utf-8", newline="\n")
    print("wrote", name)


def array_span(text, decl):
    """(start,end) of the body between = { and }; for decl."""
    i = re.search(rf"\b{decl}\b", text).start()
    j = text.index("= {", i) + 3
    k = text.index("\n};", j)
    return j, k


def replace_array(text, decl, values, per):
    j, k = array_span(text, decl)
    return text[:j] + "\n" + "\n".join(wrap(values, per)) + text[k:]


def numbers(text, decl):
    j, k = array_span(text, decl)
    return [int(x) for x in re.findall(r"\d+", text[j:k])]


def pin_line(text, decl):
    m = re.search(rf"inline constexpr PicturePin {decl} = (\{{.*\}});", text)
    return m.group(1)


def set_pin(text, decl, pin):
    return re.sub(rf"(inline constexpr PicturePin {decl} = )\{{.*\}};", rf"\g<1>{pin};", text, count=1)


PIN_RE = re.compile(r'\{"([^"]+)", (\d+), (\d+)ULL, (\d+)u, (\d+)u, (\d+)u, (\d+)u, (0x[0-9a-f]+)u, (0x[0-9a-f]+)u, \{([^}]*)\}\}')


def shift_pin(pin, delta_first):
    m = PIN_RE.fullmatch(pin)
    name, pak, off, stored, raw, first, count, cs, cr, layout = m.groups()
    return (f'{{"{name}", {pak}, {off}ULL, {stored}u, {raw}u, {int(first) + delta_first}u, {count}u, '
            f'{cs}u, {cr}u, {{{layout}}}}}')


# ---- texts, both languages -------------------------------------------------
def texts(lang_texts, table, pattern):
    return game.texts(lang_texts + table, pattern)


en_items = {k.split("ID_", 1)[1]: v for k, v in texts(EN, "DT_TextPackItem", r"\+Item\+ItemNameID_").items()}
zh_items = {k.split("ID_", 1)[1]: v for k, v in texts(ZH, "DT_TextPackItem", r"\+Item\+ItemNameID_").items()}
zh_abouts = {k.split("ID_", 1)[1]: v[0] for k, v in texts(ZH, "DT_TextPackItem", r"\+Item\+DescriptionID_").items() if v[1] != "-"}
en_quest = texts(EN, "DT_TextPackUI", r"\+Quest\+")
zh_quest = texts(ZH, "DT_TextPackUI", r"\+Quest\+")
en_titles = texts(EN, "DT_TextDataGame", "Game_LN")
zh_titles = texts(ZH, "DT_TextDataGame", "Game_LN")
words = r"\+(ZukanDisplayName\+Name|ZukanMemo\+)"
en_book = texts(EN, "DT_TextPackCommon", words)
zh_book = texts(ZH, "DT_TextPackCommon", words)


def hints(lang):
    out = {}
    for k, v in game.texts(f"L10N/{lang}/Scenario/DT_TextPackScenario", r".*BoukenGuide\+").items():
        out.setdefault(k.split("+")[1].replace("_GuideText", ""), v)
    return out


zh_hints = hints("zh-Hans")
print("items", len(en_items), len(zh_items), "quests", len(zh_quest), "titles", len(zh_titles),
      "book", len(en_book), len(zh_book), "hints", len(zh_hints))

# ---- dq11_items.inc ---------------------------------------------------------
text = read("dq11_items.inc")
entries = re.findall(r'\{"([^"]+)", (\d+)u, (\d+)u, (\d+)\}', text)
assert entries, "no items"
side = []
for item_id, name_at, about_at, ui in entries:
    assert item_id in zh_items, item_id
    side.append('{"%s", %du, %du, %d}' % (item_id, zh_items[item_id][0], zh_abouts.get(item_id, 0), int(ui)))
lines = ["    " + " ".join(e + "," for e in side[i:i + 4]) for i in range(0, len(side), 4)]
j, k = array_span(text, "kItems")
text = text[:j] + "\n" + "\n".join(lines) + text[k:]
write("dq11_items.inc", text)
en_offset_to_item = {v[0]: k for k, v in en_items.items()}

# ---- dq11_pickups.inc -------------------------------------------------------
text = read("dq11_pickups.inc")
old_name_at = numbers(text, "kItemNameAt")
new_name_at = []
for off in old_name_at:
    item_id = en_offset_to_item[off]
    new_name_at.append(zh_items[item_id][0])
text = replace_array(text, "kItemNameAt", new_name_at, 12)
text = text.replace("decoded English item text", "decoded Simplified Chinese item text")
pins = Pins()
pin, _ = pins.pin("DT_TextPackItem", f"JackGame/Content/{ZH}DT_TextPackItem.uexp")
text = replace_array(text, "kItemTextBlocks", pins.blocks, 12)
text = set_pin(text, "kItemText", pin)
# quest name offsets
def quest_name(m):
    q = m.group(1)
    return '    {"%s", %du},' % (q, zh_quest["+Quest+Title_" + q][0])
text, n = re.subn(r'    \{"(Q_\d+)", \d+u\},', quest_name, text)
print("quest names", n)
write("dq11_pickups.inc", text)

# ---- dq11_quests.inc --------------------------------------------------------
text = read("dq11_quests.inc")
def quest_info(m):
    q = m.group(2)
    at = []
    for part in ("Start", "Progress", "Complete", "End"):
        key = f"+Quest+{part}Description_{q}"
        if key not in zh_quest or "※" in zh_quest[key][1]:
            key = key.replace("Complete", "Progress")
        at.append(f"{zh_quest[key][0]}u")
    words_at = zh_quest.get(f"+Quest+Reward[0].PowerUpText_{q}", (0,))[0]
    return "    {{" + ", ".join(at) + "}, " + m.group(1) + f", {words_at}u, " + m.group(3) + f"}}, // {q}"
text, n = re.subn(r"    \{\{[^}]+\}, (\{\{.*\}\}), \d+u, (\d+)\}, // (Q_\d+)", lambda m: quest_info(type("M", (), {"group": lambda s, i, m=m: (m.group(1), m.group(3), m.group(2))[i - 1]})()), text)
print("quest info", n)
write("dq11_quests.inc", text)

# ---- dq11_goal.inc ----------------------------------------------------------
text = read("dq11_goal.inc")
def goal(m):
    key = m.group(1)
    assert key in zh_hints, key
    return '    {"%s", %du,%s' % (key, zh_hints[key][0], m.group(2))
text, n = re.subn(r'    \{"([ASBC][^"]+)", \d+u,(.*)', goal, text)
print("goals", n)
write("dq11_goal.inc", text)

# ---- dq11_bestiary.inc ------------------------------------------------------
text = read("dq11_bestiary.inc")
en_book_by_offset = {v[0]: k for k, v in en_book.items()}
en_title_by_offset = {v[0]: k for k, v in en_titles.items()}
old_places = numbers(text, "kPlaceTitleAt")
new_places = [zh_titles[en_title_by_offset[o]][0] for o in old_places]
text = replace_array(text, "kPlaceTitleAt", new_places, 12)
pins = Pins()
pin, _ = pins.pin("DT_TextPackCommon", f"JackGame/Content/{ZH}DT_TextPackCommon.uexp")
old_first = int(PIN_RE.fullmatch(pin_line(text, "kMonsterTable")).group(6))
delta = len(pins.blocks) - old_first
# monster/drop pins keep content, first_block shifts by delta
for decl in ("kMonsterTable", "kDropTable"):
    text = set_pin(text, decl, shift_pin(pin_line(text, decl), delta))
# their blocks follow the book blocks in kBookBlocks: rebuild = new book blocks + old tail
old_blocks = numbers(text, "kBookBlocks")
text = replace_array(text, "kBookBlocks", pins.blocks + old_blocks[old_first:], 12)
text = set_pin(text, "kBookText", pin)
def monster(m):
    mid, name_at, about_at, rest = m.groups()
    name_key = f"+ZukanDisplayName+Name_{mid}"
    memo_key = en_book_by_offset[int(about_at)]
    assert zh_book[name_key][0] and memo_key in zh_book, (mid, memo_key)
    return '    {"%s", %du, %du, %s},' % (mid, zh_book[name_key][0], zh_book[memo_key][0], rest)
text, n = re.subn(r'    \{"(M\d+_E\d+\w*)", (\d+)u, (\d+)u, (.*)\},', monster, text)
print("monsters", n, "book block delta", delta)
write("dq11_bestiary.inc", text)

# ---- dq11_ui.inc + dq11_party.inc -------------------------------------------
# Order pins were appended: kUi pictures, level tables, font, quest, guide, title.
# Pictures: all unchanged except "quest" icon -> zh-Hans equivalent if present.
text = read("dq11_ui.inc")
party = read("dq11_party.inc")
old_blocks = numbers(text, "kUiBlocks")
ui_pins = [m.group(0) for m in PIN_RE.finditer(text[array_span(text, "kUi")[0]:array_span(text, "kUi")[1]])]
level_pins = [m.group(0) for m in PIN_RE.finditer(party)]
font_old = pin_line(text, "kFont")
quest_old_first = int(PIN_RE.fullmatch(pin_line(text, "kQuestText")).group(6))
# blocks before font = pictures + levels; font first tells us where they end
font_first = int(PIN_RE.fullmatch(font_old).group(6))
head_blocks = old_blocks[:font_first]

zh_quest_icon = "JackGame/Content/L10N/zh-Hans/UIs_common/Texture/Icon/T_Hud_Icon_Npc_Quest_000_Jp.uexp"
print("zh quest icon present:", zh_quest_icon in game.files)

# Rebuild picture pins only if quest icon changes: its blocks sit inside head.
# Simpler and safe: recompute every picture pin from its current file path is
# impossible (paths not stored), so keep picture pins/blocks as-is unless the
# zh icon exists AND has identical block layout; then swap pin fields keeping
# first/count. Check that.
if zh_quest_icon in game.files:
    probe = Pins()
    new_icon, cnt = probe.pin("quest", zh_quest_icon, "BC7")
    for i, p in enumerate(ui_pins):
        if PIN_RE.fullmatch(p).group(1) == "quest":
            old = PIN_RE.fullmatch(p)
            print("quest icon old count", old.group(7), "new count", cnt,
                  "old blocks", old_blocks[int(old.group(6)):int(old.group(6)) + int(old.group(7))],
                  "new blocks", probe.blocks)
            if cnt == int(old.group(7)):
                head_blocks[int(old.group(6)):int(old.group(6)) + cnt] = probe.blocks
                ui_pins[i] = shift_pin(new_icon, int(old.group(6)))
                print("quest icon swapped to zh-Hans")
            else:
                print("quest icon kept (block layout differs)")
            break

pins = Pins()
pins.blocks = list(head_blocks)
font_pin, _ = pins.pin("FONTF_arudjingxiheie1g30",
                       "JackGame/Content/L10N/zh-Hans/Fonts/FONTF_arudjingxiheie1g30.ufont")
quest_pin, _ = pins.pin("DT_TextPackUI", f"JackGame/Content/{ZH}DT_TextPackUI.uexp")
guide_pin, _ = pins.pin("DT_TextPackScenario", "JackGame/Content/L10N/zh-Hans/Scenario/DT_TextPackScenario.uexp")
title_pin, _ = pins.pin("DT_TextDataGame", f"JackGame/Content/{ZH}DT_TextDataGame.uexp")
text = replace_array(text, "kUiBlocks", pins.blocks, 12)
# rewrite kUi array (quest icon may have changed)
j, k = array_span(text, "kUi")
text = text[:j] + "\n" + "\n".join("    " + p + "," for p in ui_pins) + text[k:]
text = set_pin(text, "kFont", font_pin)
text = set_pin(text, "kTitleText", title_pin)
text = set_pin(text, "kQuestText", quest_pin)
text = set_pin(text, "kGuideText", guide_pin)
text = text.replace("its English font", "its Simplified Chinese font")
old_rows = numbers(text, "kRowTitleAt")
new_rows = [zh_titles[en_title_by_offset[o]][0] for o in old_rows]
text = replace_array(text, "kRowTitleAt", new_rows, 12)
write("dq11_ui.inc", text)
print("ui blocks", len(old_blocks), "->", len(pins.blocks), "font pin", font_pin)

# ---- charset ----------------------------------------------------------------
# Every character the module may draw from game text + our static strings
# (static strings are added by translate.py into charset_static.txt).
chars = set()
def add(s):
    chars.update(s)
for v in zh_items.values(): add(v[1])
for k, v in texts(ZH, "DT_TextPackItem", r"\+Item\+DescriptionID_").items(): add(v[1])
for v in zh_quest.values(): add(v[1])
for v in zh_titles.values(): add(v[1])
for v in zh_book.values(): add(v[1])
for v in zh_hints.values(): add(v[1])
static = Path("/tmp/dqxi112/charset_static.txt")
if static.exists():
    add(static.read_text(encoding="utf-8"))
chars = {c for c in chars if ord(c) >= 0xA0}
print("charset size", len(chars), "max cp", hex(max(map(ord, chars))))
rows = []
cps = sorted(map(ord, chars))
for i in range(0, len(cps), 16):
    rows.append("    " + ", ".join(f"0x{c:04X}" for c in cps[i:i + 16]) + ",")
out = ["// Generated by tools/dragon-quest-xi-s/regen_zh.py: every character the Simplified Chinese",
       "// texts of the game use in what the companion shows, plus the companion's own words.",
       "// The glyphs are drawn at run time from the player's own Chinese font; no text is shipped.",
       "inline constexpr u32 kCjkCharset[] = {", *rows, "};", ""]
(MOD / "dq11_charset.inc").write_text("\n".join(out), encoding="utf-8", newline="\n")
print("wrote dq11_charset.inc")
