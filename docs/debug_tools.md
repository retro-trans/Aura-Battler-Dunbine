# Debug tools
Run from the project folder with `work/venv/Scripts/python` and `PYTHONUTF8=1`. Each file starts with its usage.

| Task | Command |
|---|---|
| Build a test image | `tools/build.py` (work/build/test.bin) or `tools/build.py 0.1.0` (work/output) |
| Check an image independently | `tools/verify.py IMAGE.bin` |
| Drive the emulator: keys, shots, states, memory | `tools/emu.py` |
| Play step by step from the start, with contact sheets | `tools/play.py FROM TO CMDS` (usage in the file); `weak` sets enemy DP to 1 |
| Archive a playtest screenshot | `. tools/shotlog.sh`, then `g SHOT stage screen route` |
| Play any script file | `tools/scene.py N [SHOTS]` (needs state c0 from the same build) |
| Call a screen function directly | `tools/force.py FUNC CHAPTER NAME` |
| Show a record / round trip | `tools/script.py show FILE [REC]`, `tools/script.py check` |
| Find the source of a line on screen | search it in work/translation/en/b*.txt; the row id is FILE:REC |
| Check translation rows, coverage | `tools/tl.py check b000 ..`, `tools/tl.py status` |
| Interface strings | `tools/ui.py` |
| Disassemble, find references | `tools/exe.py` |
| Movies | `tools/movie.py check`, `tools/movie.py preview` |
| UI screenshots with coordinates | `tools/ui_map.py` |
| Copies without Japanese for git | `tools/strip_jp.py` |
| Working text files from those copies (after a clone) | `tools/from_json.py`, needs the extracted disc |

Builds reuse unchanged steps from `work/build/cache_*.pkl` (`tools/bcache.py`), about 3 s instead of 25 s. `--fresh` ignores the cache; use it for a numbered build.

One interface string can differ by place: `text#offset=English` in ui.en.txt (offset in hex inside the overlay).

A save state keeps loaded code and text, so after a rebuild start from a fresh boot and an ordinary memory card save.

## RAM
| Address | Content |
|---|---|
| 0x80110d30 | story flags, 256 bits (set 0x8001a610, clear 0x8001a65c, test 0x8001a6ac) |
| 0x80112670 | script variables |
| 0x8006da1c | chapter |
| 0x8010e150 | funds |
| 0x80110d50 | own units, 70 bytes each (current DP +8, maximum +0xa) |
| 0x801120c0 | enemy units, same layout; byte +2 is 0xff in an empty entry. Computer-controlled allies are not in it |
| 0x8013f47c | attack direction in the forecast: 0x10 front, 0x40 side, 0x20 rear |
| 0x80110ca0 | production state, 2 bits per unit |
| 0x801126d0 | recipe bytes |
| 0x80112768 | machine list, 20 bytes of bits |
| 0x80179170 | glossary list bits |
| 0x80112668 | battle id; win conditions 0x8006becc, 10 bytes each |

## Screen functions
Chapter card 0x8002a5e0, narration 0x8002a8f0, objective 0x80032114, credits 0x8015a2f8 (world map loaded), repair 0x80160aa4, resupply 0x80162bf4, develop 0x801636e8, produce 0x801648c0.

Jumping straight into files 199 and 371 hangs at one line on the original disc too; it is caused by the jump.
