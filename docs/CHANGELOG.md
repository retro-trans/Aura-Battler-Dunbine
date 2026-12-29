# Changelog

## 0.1.0 - 2026-12-28
- Project initialized from retro-trans/Elminage-II guides: BASE_RULES.md, AGENTS.md, debug_tools_guide.md.
- Source image: Aura Battler Dunbine - Seisenshi Densetsu (Japan) (Rev 1) [SLPS-02390].
- Verified BIN: size 651,388,752 bytes, CRC32 5ad0f8e8 (matches Redump entry).
- Files placed in work/output/ as .bin/.cue pair.


### Build 0.1.0, first English build
- All dialogue, choices, encyclopedia, machine descriptions, menus, battle text and name entry in English.
- Proportional font in the game's text renderer, automatic word wrap.
- Title, chapter cards, narration pages, objective cards, buttons and credits redrawn.
- Prologue movie text and opening logo subtitle re-encoded in English.
- Memory card title in full-width letters.
- Fixed while testing: jumps lost in four choices, 16 px lost from narration pages, credit labels running into names, turn counter overrunning its frame.
- Tools: see debug_tools.md. Coverage: see coverage.md.

## 0.1.1 - 2026-12-29
Fixes from a playtest of the first four battles (report in work/playtests).
- Options screen: black block in the lower right corner removed; MOVIE label same size and position as the others.
- "Opening 1" in the movie list, the first glossary entry (IBN) and the machine Grimmrie were still in Japanese.
- Battle results: "Ships" and "Funds" labels no longer shrunk.
- Combat quotes with an odd number of letters lost their last letter (114 quotes).
- Attack forecast: "Front" no longer touches the hit rate.
- Menu messages built from shared fragments read as whole sentences again: equip, unequip, switch, board, resupply, scrap, full stock.
- "Organize" button is now "Roster", because it filled its frame. "Shot type" is now "Shot Type".
- Real hardware: two instructions changed (label position in the forecast). No timing, loading or memory use changed.
- Tools: play.py, shotlog.sh, bcache.py; build cache.

## 0.1.2 - 2026-12-29
Second look at every playtest screenshot.
- Button labels that touched or ran past their frames: Machine, Lexicon (was Glossary), Repair (was Recover), Supply (was Resupply), Morph (was Transform), Forward / Reverse (was Advance / Fall Back), Cannon (was A. Cannon), M. Lnchr, A. Lnchr. Other long labels are spaced closer.
- Menu messages with bad line breaks, and "No units need repairs / supplies right now!" instead of "it".
- "In work" is now "In progress".
- Attack forecast: ammunition count moved 4 px left, off the frame.
- Save and load screen: "Save" / "Load" and the page counter no longer touch.
- MOVIE label drawn as heavy as the labels around it.
- Lexicon titles match their articles (capitals, Land of Ku / Na / Mi / Rau, Commons).
- Credits: Burne Bannings and Jeryll Coochibie, as in the script.
- Real hardware: three more position values changed; no timing, loading or memory use changed.

## Repository - 2026-12-29
- README, licenses and social preview added. The game build is unchanged.
- `tools/from_json.py` rebuilds the working text files from the committed copies, so a clean clone can build the patch. Checked: it gives the exact 0.1.2 image.

## 0.8.0 - 2026-12-29
- First public release. The disc image is byte for byte the same as test build 0.1.2; only the version number is new.
- The patch works in Retro Trans Automatic, with a raw BIN or a CHD.
