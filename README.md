# LeUI Spellbook Names

Shows spell names permanently in the mage and priest spellbooks of
[lefreut's Enhanced UI](https://github.com/r-e-d/LeUI), instead of only on hover.

LeUI draws both books as a 4-column icon grid with ~66x62 px cells — no room for
a name, so names live in tooltips. This rewrites them as a single-column list:
icon left (25%), name right (75%). That layout is LeUI's own; it already uses it
in `MAGE_CHOOSE_CONTINGENCY`.

| # | Component |
|---|-----------|
| 0 | Mage spellbook (`bookListMage`) |
| 1 | Priest spellbook (`bookListPriest`) |

## Install

Copy the `leui_spellbook_names` folder and a WeiDU binary named
`setup-leui_spellbook_names` into your game folder (the one with `chitin.key`),
then run it.

Requires an EE game with `UI.menu` and LeUI's core component — both enforced by
`REQUIRE_PREDICATE`.

**Install last** — after LeUI, and after
[Remastered Spell Icons](https://forums.beamdog.com/discussion/88266/mod-remastered-spell-icons-v1-2)
if you use it. That mod patches the same icon lines, and running out of order
would stack a second conflicting `area` declaration. The search blocks include
its `scaleToClip` suffix, so a wrong order fails loudly rather than corrupting
`UI.menu`. Reinstall this after reinstalling either of those.

## Trade-offs

- 8 rows visible instead of 6x4 — inherent to showing names.
- Each book's 24 `spellTooltip` overlays are dropped; they were pinned to grid
  cell coordinates and would sit over the name text. Right-click still opens the
  full description.

## Regenerating the tp2

The tp2 embeds ~9.2 KB of LeUI menu text as `EXACT_MATCH` search blocks. **They
are generated — don't hand-edit them.** Change `tools/generate_tp2.py` and re-run:

```sh
tools/generate_tp2.py /path/to/game/override/UI.menu
```

Input must have LeUI and Remastered Spell Icons installed and this mod removed
(spellbooks still grids); the generator asserts on that and refuses otherwise.
The tp2 uses five-tilde delimiters because the menu text contains Lua's `~=`.

## Credits

The spellbook menus are lefreut's work — this is an unofficial add-on that
rewrites two list blocks. Thanks to lefreut for LeUI and Pecca for Remastered
Spell Icons.
