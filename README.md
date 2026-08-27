# LeUI Spellbook Names

Shows spell names permanently in the spellbooks of
[lefreut's Enhanced UI](https://github.com/r-e-d/LeUI) (LeUI), instead of only
on hover.

LeUI renders the mage and priest spellbooks as a 4-column icon grid — each cell
is roughly 66x62 px, which has no room for a spell name, so names are only
available as tooltips. This mod rewrites both books as a single-column list:
icon on the left (25%), spell name on the right (75%).

That layout is not invented here — LeUI already uses it in its
`MAGE_CHOOSE_CONTINGENCY` menu. This mod applies the same pattern to the
spellbooks.

Two independent components:

| # | Component |
|---|-----------|
| 0 | Mage spellbook (`bookListMage`) |
| 1 | Priest spellbook (`bookListPriest`) |

## Requirements

- An Enhanced Edition game with `UI.menu` (BG:EE, SoD, BG2:EE, EET)
- LeUI core component installed

Both are enforced by `REQUIRE_PREDICATE`.

## Install order

**Install this LAST**, after LeUI and after
[Remastered Spell Icons](https://forums.beamdog.com/discussion/88266/mod-remastered-spell-icons-v1-2)
if you use it.

This is not a preference — it is required. Remastered Spell Icons patches the
same icon lines with a regex:

```
~"bookSpells\[\(.*\)\]\.icon"~ ~"bookSpells[\1].icon" area 10 10 42 42 scaleToClip~
```

If this mod ran first, that regex would append a second, conflicting `area`
declaration onto the rewritten icon line. The search blocks below therefore
*include* Remastered Spell Icons' `scaleToClip` suffix, so installing in the
wrong order fails loudly instead of silently mangling `UI.menu`.

If you reinstall LeUI or Remastered Spell Icons, reinstall this afterwards.

## Trade-offs

- **Fewer spells per screen.** 8 rows visible instead of 6 rows x 4 columns.
  This is inherent to showing names; it is presumably why LeUI chose a grid.
- **Grid tooltips are removed.** Each book had 24 `spellTooltip` overlays
  anchored to fixed grid-cell coordinates; they would float over the name text,
  so they are dropped. Right-click still opens the full spell description via
  `showSpellDetails()`.
- Rows are 44 px (down from 62) with the icon inset trimmed from 10 px to 2 px,
  so icons stay ~full size (40 px vs 42 px) while the padding goes.

## Regenerating the tp2

`leui_spellbook_names.tp2` embeds ~9.2 KB of LeUI menu text verbatim as
`REPLACE_TEXTUALLY EXACT_MATCH` search blocks. **These are generated. Do not
edit them by hand.** Edit `tools/generate_tp2.py` and re-run it:

```sh
tools/generate_tp2.py /path/to/game/override/UI.menu
```

The input must be a `UI.menu` with LeUI and Remastered Spell Icons installed and
this mod *not* installed — i.e. the spellbooks still 4-column grids. The
generator asserts on that (24 tooltip overlays, 4 columns, a `math.ceil` grid
`table()`) and refuses rather than producing a broken tp2.

Note the tp2 uses five-tilde (`~~~~~`) string delimiters, because the embedded
menu text contains Lua's `~=` operator.

## Credits

The spellbook menus are lefreut's work; this mod is an unofficial add-on that
rewrites two of their list blocks. Thanks to lefreut for LeUI and to Pecca for
Remastered Spell Icons.
