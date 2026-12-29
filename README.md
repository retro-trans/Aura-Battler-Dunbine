# Aura Battler Dunbine: Seisenshi Densetsu — translation project

An English translation of **Aura Battler Dunbine: Seisenshi Densetsu** ("Legend of the Holy Warriors", PlayStation, Bandai, 2000), and the
tools it is built with. It supports the Japanese release **SLPS-02390, Rev 1**.

## Contribute

The whole game is translated, but no human has proofread it yet, and only the first four battles have been played through in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

**Download: [version 0.8.0](https://github.com/retro-trans/Aura-Battler-Dunbine/releases/tag/v0.8.0)**, the first public release.

Version 0.8.0 covers:

- All dialogue, choices, lexicon articles and machine descriptions: 13,073 different texts, 16,668 records on the disc.
- Menus, prompts, battle text and name entry.
- Text in pictures: title, chapter cards, narration pages, battle objectives, buttons and credits.
- The prologue text and the opening logo, both inside movies.
- A proportional English font with automatic line breaks.

The voices stay in Japanese and have no subtitles. The TV series logo in Opening 2 and Opening 3 is original footage and stays in Japanese.

### Apply

The easiest way is [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest): click **Refresh catalog**, select
**Automatic**, choose your Japanese `.bin` or `.chd`, and click **Patch**.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation | Japan, SLPS-02390, Rev 1 | Japanese disc as one raw `.bin` (2352 bytes per sector) | `Aura-Battler-Dunbine-English-v0.8.0.xdelta` |

Other pressings have not been checked. The patch refuses a disc that does not match.

Your `.bin` must match these values:

| | |
| --- | --- |
| Size | 651,388,752 bytes |
| CRC32 | `5ad0f8e8` |
| MD5 | `ad67901e5fabc3b3edba0ad221d929d6` |
| SHA-1 | `56d2ce2d817407a863056f4b6b95176897b35aa3` |
| SHA-256 | `692c5db369cd9650754750d2b8913cb2d279ae8c870badb03a74465733fb4608` |

To patch by hand, use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Aura Battler Dunbine - Seisenshi Densetsu (Japan) (Rev 1).bin" Aura-Battler-Dunbine-English-v0.8.0.xdelta "Aura Battler Dunbine (English v0.8.0).bin"

The result must have the SHA-256 `bf30d25983c8a1b08dad9643245a7f99ed7210670415eb38b330b0365bf74d93`. Unzip
`Aura-Battler-Dunbine-CUE-v0.8.0.zip` from the same release next to it, and open the `.cue` in your emulator.

**Start the patched game from a cold boot** and load a normal memory card save. Emulator save states from another version keep the old text in
memory. A save made with the English version also loads on the Japanese disc. Loading a Japanese save in the English version has not been tested.

## Check the translation

With your own disc extracted (the first three commands [below](#translate-it)), the Japanese and the English lie side by side in two folders,
with the same number at the start of each line:

- `work/source/tl/b000.txt` to `b031.txt`: Japanese, with the speaker
- `work/translation/en/b000.txt` to `b031.txt`: English

The Japanese script is not in this repository. These files are made from your disc.

## Translate it

Read [docs/translator_brief.md](docs/translator_brief.md) for the line format and style rules. You need the tools listed under
[Using these tools](#using-these-tools). Put your `.bin` in `work/source`, named `Aura Battler Dunbine - Seisenshi Densetsu (Japan) (Rev 1).bin`, then:

```sh
mkdir -p work/source/disc work/output
python tools/psxdisc.py x "work/source/Aura Battler Dunbine - Seisenshi Densetsu (Japan) (Rev 1).bin" work/source/disc   # extract the disc
python tools/tl.py export         # write the Japanese text
python tools/from_json.py         # write the English text files
#   edit work/translation/en/b000.txt to b031.txt, and ui.en.txt for menus
python tools/tl.py check b000     # check the file you changed
python tools/build.py 0.8.0       # build the disc in work/output
python tools/verify.py "work/output/Aura Battler Dunbine - Seisenshi Densetsu (English) v0.8.0.bin"   # read it back and check it
python tools/strip_jp.py          # write your changes back to the .en.json files for git
```

Without any changes this rebuilds the exact 0.8.0 disc above.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translator_brief.md](docs/translator_brief.md) | **start here**: line format, style rules, settled wording |
| [docs/reviewer_brief.md](docs/reviewer_brief.md) | how accuracy and editing passes work |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, and shortcuts for testing scenes |
| [docs/technical_notes.md](docs/technical_notes.md) | how the disc, scripts, font, pictures and movies work |
| [docs/coverage.md](docs/coverage.md) | what is translated and what has been seen in game |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | every version and what changed |
| [tools/](tools) | extraction, build, checking and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names, terms and character voices |
| [work/ui/screens/](work/ui/screens) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

The build has been tested on Windows with Python 3.11 only. You need:

- Python packages: `pip install numpy pillow capstone`
- [armips](https://github.com/Kingcom/armips/releases) 0.11.0, as `work/emulator/armips/armips.exe`
- The Windows fonts Arial, Georgia and Palatino Linotype, for text in pictures

Set the environment variable `PYTHONUTF8=1` first. The tools read the original image and never change it. The playtest tools (`emu.py`, `play.py`,
`scene.py`, `force.py`) also need [PCSX-Redux](https://github.com/grumpycoders/pcsx-redux), but you do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Bandai, Sotsu and Sunrise. This repository has no disc image and no Japanese script.
You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools, reverse engineering and test play were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

Names follow the English and Japanese Wikipedia articles on *Aura Battler Dunbine* where they list them.

Built with [armips](https://github.com/Kingcom/armips) by Kingcom and tested in [PCSX-Redux](https://github.com/grumpycoders/pcsx-redux).

## Status

| | |
| --- | --- |
| Translation | 13,073 of 13,073 texts, all menus found, all text in pictures and movies except the TV logo |
| Human proofreading | not started. The script has had machine passes for accuracy, editing and proofreading |
| Playtesting | partial, in PCSX-Redux only, by Claude |

**Played in English:** chapter 1 and the start of chapter 2, four battles in all, with several story choices, saving and loading, and every
menu that is open by then. Enemy health was lowered in memory to save time, so difficulty was not tested.

**Not played yet:** everything after Mt. Caswell in chapter 2, the endings in their place in the story, buying, finished developments,
equipping items, battleship menus, and anything on a real console.

**Uncertain:** the readings of five names in the credits, listed in [docs/technical_notes.md](docs/technical_notes.md).

[docs/CHANGELOG.md](docs/CHANGELOG.md) lists every version.
