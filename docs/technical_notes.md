# Technical notes (SLPS-02390 Rev 1)

Source image SHA-1 `56d2ce2d817407a863056f4b6b95176897b35aa3`, MODE2/2352, one track.
LBA: SYSTEM.CNF 23, SLPS_023.90 24 (load 0x80010000; RAM = file offset + 0x8000f800), DATA.BIN 674, DMY.BIN 261231 (31.9 MB padding, content is not all zero).

## Archive
Table of `(u32 sector, u32 size)` at 0x80080de0, sectors relative to DATA.BIN. Script n (0..556) is EXE file offset 0x72308+8n.

| Overlay entry (EXE offset) | DATA.BIN offset | Size | Content |
|---|---|---|---|
| 0x722d0 | 0x133fc000 | 0x49970 | battle, ~257 strings |
| 0x722d8 | 0x13446000 | 0x425c0 | ~26 strings |
| 0x722e0 | 0x13488800 | 0x24fc2 | name entry, encyclopedia term names, ~492 strings |
| 0x722e8 | 0x134ad800 | 0x1d7a8 | world map and ending credits, 4 strings |
| 0x722f0 | 0x134cb000 | 0x26a30 | model/sound viewer, 23 strings, own drawing code |

EXE text: pointer-table strings 0x800101f4-0x80011068; direct strings 0x80011208-0x800118d8; characters 0x8006891c (99 x 80 bytes: short name 16 bytes, full name at +0x10); weapon categories 0x8006b534 (stride 0x28); places 0x8008909c (stride 0x44). Player character is id 0x4e.

## Scripts
See `tools/script.py` for the container and control codes, `tools/text.py` for the translator markup.
557 files, 25,637 records, 13,161 unique, about 393,000 Japanese characters. Files 231-240 encyclopedia per chapter (237 = 82,950-byte master copy, never loaded; the build warning about its size is harmless), 556 mech descriptions, others scenes.
Pages are 4 lines. An empty line ends the page, so interior blank lines need a space slot. Branch targets are record numbers.
Buffers: scene script 0x8012c678 (max 0x5C40), encyclopedia 0x801322b8 (max 0xA000).
Interpreter 0x80023b08, line buffer 0x80127388 (4 x 0x78 bytes, 30 slots each), dialogue renderer 0x80022d10.

## Proportional font
`tools/asm/vwf.asm` replaces the three draw routines in place. One u16 slot = one Shift-JIS character or two ASCII bytes (second byte 0x01 = filler). Colour changes and links start on a slot boundary. Dialogue line: 228 px, 4 lines, max 60 characters. `^` is the ellipsis, `_` the em dash. Font data overwrites the unused Greek/Cyrillic/box glyphs at 0x8006fc8c.
Verified in PCSX-Redux: Japanese lines unchanged, English lines, links, colours, forced page break, both name codes, typewriter, location banner, name entry.

## Script codes that must survive
Code 01 is a jump to a record number, 12 starts a choice list whose entries each end with a jump. `tools/verify.py` requires every code except 00 (colour), 06 (link) and 13 (name) to be identical and in the original order.
Four choice records (23:11, 332:40, 332:60, 332:64) carry leftover developer notes after the jump; the notes are dropped, the jumps kept.
Kept from the original: in file 332 "Don't develop a giant battleship" jumps to record 0, so the scene starts again. In 23:11 both jump targets lie beyond the end of the file (14 records).

## Images and screens
- `tools/tm22.py` unpacks and packs the TM20/TM22 image archives, `tools/gfx.py` redraws every image with text: title, chapter cards, narration pages, objective cards, command buttons, lands, credits.
- The narration text band is split over two texture pages at x = 240. Credits: 118 sprite rectangles of 16 bytes at 0x80170a98 (world map overlay), rebuilt by `gfx.credits()`.
- Never loaded by the code, left untouched: 0x78878 (other chapter 1 card), 0x789d8 (mock-ups), 0x72288 (promotional image).
- Name entry: letter grid replaced (`tools/asm/name_entry.asm`). Combat panels: `tools/asm/combat.asm`.
- Number templates are filled in at run time at fixed byte positions, so their labels keep the original byte length (0x01 is a zero-width filler).

## Movies
`tools/movie.py`: STR version 2, 320x224, 15 frames/s, 8 or 9 sectors per frame, audio interleaved. Edited frames keep the quantiser, sector count and subheaders; blocks away from the text keep their original coefficients. No frame exceeds the largest code count of the original movie.
Edited: movie 0 (prologue, LBA 2292-11441, frames 63-536) and movie 1 (opening logo, LBA 11444-25242, frames 103-170). Movies 2-17 were checked on contact sheets: 16 and 17 show the TV series logo, kept as original footage; the others have no text.

## Save title
The title in the memory card header uses full-width letters in the same 32 slots. The player's name inside it is single-byte text.

## Disc layout
Scripts are packed into their original area; 31 sectors of overflow go to DMY.BIN (LBA 261231 on), a padding file the game never opens. All other files keep address and size. Image size is unchanged.

## Real hardware: untested, points to watch
- Reading script data from DMY.BIN near the end of the disc: longer seeks than the original.
- Single-byte player name in the memory card title: the console's card screen may show it differently.
- The text routine draws up to twice as many characters per line; no slowdown seen in the emulator.
- PCSX-Redux with its free BIOS was the only test system.

## Source oddities
- Source rows 231:67, 74, 78, 95 and 104 are garbled on the disc; their English gives the intended meaning.
- Contradictions kept: border of Mt. Mirabro, speeds of Gedo and Bull-Beggar. Corrected: the sea around Britain (Atlantic).
- Some records carry the wrong speaker number; the box shows the original speaker.
- The glossary list in the game keeps the Japanese kana order.
- Credit names with uncertain readings: Yugen Katagiri, Takeyoshi Suzuki, Minoru Nihei, Buyu, Masanori Shino.
