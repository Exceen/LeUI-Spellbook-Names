#!/usr/bin/env python3
"""Regenerate leui_spellbook_names.tp2 from an installed UI.menu.

The tp2 embeds ~9.2 KB of LeUI menu text verbatim as REPLACE_TEXTUALLY
EXACT_MATCH search blocks. Those are GENERATED, never hand-edited -- edit this
script and re-run instead.

Input must be an override/UI.menu with LeUI installed, Remastered Spell Icons
installed, and this mod NOT installed (i.e. the spellbooks still 4-column grids).

Usage:
    tools/generate_tp2.py /path/to/override/UI.menu [-o out.tp2]
"""
import argparse
import sys

MAGE = {
    "comp": 0,
    "listname": 'bookListMage',
    "tooltip": 'spellTooltip(bookSpells',
    "menu": "MAGE",
    "spells": "bookSpells",
    "area": "154 204 266 372",
    "sparkle": "createMageMemorizationSparkle",
    "flash": "showMageMemorizationFlash",
    "screen": "mageScreen",
    "note": ("mirroring the layout LeUI already uses in MAGE_CHOOSE_CONTINGENCY."),
}
PRIEST = {
    "comp": 1,
    "listname": 'bookListPriest',
    "tooltip": 'spellTooltip(characters[id].priestSpells',
    "menu": "PRIEST",
    "spells": "characters[id].priestSpells[currentSpellLevel]",
    "area": "138 200 266 372",
    "sparkle": "createPriestMemorizationSparkle",
    "flash": "showPriestMemorizationFlash",
    "screen": "priestScreen",
    "note": ("addressing spells by full path rather than the bookSpells alias, "
             "matching how LeUI wrote the priest grid."),
}


def extract_old(lines, spec):
    """Return the original grid list block plus its 24 tooltip overlay blocks."""
    ni = next(i for i, l in enumerate(lines)
              if f'name "{spec["listname"]}"' in l)
    start = next(i for i in range(ni, 0, -1) if lines[i].rstrip('\r\n') == '\tlist')
    end = next(i for i in range(ni, len(lines)) if lines[i].rstrip('\r\n') == '\t}')

    ov = end + 1
    while lines[ov].strip() == '':
        ov += 1
    ov_end, n = ov, 0
    while spec["tooltip"] in ''.join(lines[ov_end:ov_end + 6]):
        n += 1
        ov_end += 6
    if n != 24:
        sys.exit(f"{spec['listname']}: expected 24 tooltip overlays, found {n}")

    old = ''.join(lines[start:ov_end])
    if 'math.ceil' not in old:
        sys.exit(f"{spec['listname']}: grid table() not found -- mod already installed?")
    if old.count('width 25') != 4:
        sys.exit(f"{spec['listname']}: expected 4 columns")
    if '~~~~~' in old:
        sys.exit(f"{spec['listname']}: block contains 5 tildes, delimiter unusable")
    return old


def build_new(spec):
    s = spec["spells"]
    return f'''\tlist
\t{{
\t\tcolumn
\t\t{{
\t\t\twidth 25
\t\t\tlabel
\t\t\t{{
\t\t\t\tenabled "{s}[rowNumber] ~= nil"
\t\t\t\tarea 0 0 -1 -1
\t\t\t\tbam lua "{s}[rowNumber].icon" area 2 2 40 40 scaleToClip
\t\t\t\talign center center
\t\t\t}}
\t\t}}
\t\tcolumn
\t\t{{
\t\t\twidth 75
\t\t\tlabel
\t\t\t{{
\t\t\t\tenabled "{s}[rowNumber] ~= nil"
\t\t\t\tarea 10 0 -1 -1
\t\t\t\ttext lua "Infinity_FetchString({s}[rowNumber].name)"
\t\t\t\ttext style "normal_parchment"
\t\t\t\ttext align left center
\t\t\t}}
\t\t}}
\t\tarea {spec["area"]}
\t\tname "{spec["listname"]}"
\t\tscrollbar 'GUISBR'
\t\trowheight 44
\t\thidehighlight
\t\ttable "makeTable(#{s})"
\t\tvar currentBookSpell
\t\tsound ""
\t\taction
\t\t"
\t\t\tif {s}[currentBookSpell] and #bottomSpells < #bottomSpellsPlaceHolder then
\t\t\t\t{spec["sparkle"]}(0, 0, 44, 44, '{spec["listname"]}', -1)
\t\t\t\tInfinity_PlaySound('GAM_24')
\t\t\t\t{spec["flash"]} = true
\t\t\t\t{spec["screen"]}:MemorizeSpell({s}[currentBookSpell].level, {s}[currentBookSpell].index)
\t\t\tend
\t\t"
\t\tactionAlt
\t\t"
\t\t\tif {s}[currentBookSpell] then
\t\t\t\tshowSpellDetails({s}[currentBookSpell])
\t\t\tend
\t\t"
\t\tactionEnter\t"currentBookSpell = mouseoverRow"
\t\tactionExit\t"currentBookSpell = 0"
\t}}
'''


def component(spec, old, new):
    return f'''BEGIN @{spec["comp"]}

REQUIRE_PREDICATE FILE_EXISTS_IN_GAME ~UI.menu~ @10
REQUIRE_PREDICATE (MOD_IS_INSTALLED ~LeUI.tp2~ 0) @11

// Rewrites LeUI's {spec["menu"]} spellbook ({spec["listname"]}) from a 4-column icon
// grid into a 1-column list showing icon + always-visible spell name,
// {spec["note"]}
//
// The 24 fixed-position spellTooltip overlays are dropped with the grid: they
// were anchored to grid cell coordinates and would float over the name text.
// Right-click still opens full spell details via showSpellDetails().
//
// Install LAST -- after LeUI and after Remastered Spell Icons. The match text
// below includes Remastered Spell Icons' "area 10 10 42 42 scaleToClip"
// suffix, so installing before that mod will not match and will FAIL loudly.
//
// Five-tilde delimiters are required: the menu text contains Lua "~=".

COPY_EXISTING ~UI.menu~ ~override~
\tREPLACE_TEXTUALLY EXACT_MATCH ~~~~~{old}~~~~~ ~~~~~{new}~~~~~
\tBUT_ONLY
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ui_menu")
    ap.add_argument("-o", "--out",
                    default="leui_spellbook_names/leui_spellbook_names.tp2")
    args = ap.parse_args()

    with open(args.ui_menu, newline='') as f:
        lines = f.readlines()

    header = '''BACKUP ~leui_spellbook_names/backup~
AUTHOR ~community patch~
VERSION ~1.0~

LANGUAGE
\t~English~ ~en_US~ ~leui_spellbook_names/lang/en_US/setup.tra~

'''
    parts = [header]
    for spec in (MAGE, PRIEST):
        old = extract_old(lines, spec)
        parts.append(component(spec, old, build_new(spec)))
    out = '\n\n'.join(p.rstrip('\n') for p in parts[1:])
    text = header + out + '\n'

    with open(args.out, 'w', newline='') as f:
        f.write(text)
    print(f"wrote {args.out} ({len(text)} chars)")


if __name__ == "__main__":
    main()
