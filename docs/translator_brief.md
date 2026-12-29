# Translator brief: Aura Battler Dunbine - Seisenshi Densetsu (PS1), Japanese to English

You translate whole batches of game script. Read first: `work/glossary/glossary.txt` (names, genders, voices, terms). Batches: `work/source/tl/bNNN.txt`, output `work/translation/en/bNNN.txt`.

Story: Shunji Izawa ({N}), pulled from Earth into Byston Well, inherits the small kingdom of Ri from King Ghord and must choose between Lord Drake Luft and the resistance of House Givun. File numbers are scene files; neighbouring files are often alternative versions of one scene for different routes. Files 231-240 are encyclopedia articles, 556 machine descriptions.

## Format
Input row: `FILE:REC [Speaker] text`. Output row: `FILE:REC<TAB>English` (a real tab, no speaker, no quotes around it). Choices: `FILE:REC?1<TAB>English`. Rows in parentheses "(… same as …)" are repeats shown for context: do not output them. One row in, one row out, every row, same order. Lines starting with # are ignored.
- `<3b|ドレイク>` encyclopedia link: write `<3b|Drake>`. Same id, exactly once each, English display name inside, placed where English grammar wants it. Keep possessive 's outside.
- `{N}` / `{F}` player's short / full name: keep. `{#0}` opaque code: keep once, at about the same point.
- ` // ` page break. The box holds 4 lines of about 40 characters (about 150 characters per page); wrapping and extra pages are automatic. Keep a ` // ` where it is a pause or beat; drop it where the English runs on naturally. Do not add line breaks.
- Only ASCII characters. `...` is one narrow glyph, `--` is an em dash. Sho, never Shō.
- Choices: one line, about 40 characters.
- Encyclopedia/machine rows: `Title = article`. Keep `|` where it marks a new paragraph. "その２" in a title becomes " 2" (e.g. `Ghord Trurl 2`). Articles are encyclopedic, concise, complete; no more than about 1.8 English characters per Japanese character.

## Rules
1. Read the rows before and after before deciding who speaks to whom. Restore subjects and verbs that Japanese drops when the scene settles them ("I'm counting on you", not "Count on you"). Keep the direction of requests. Where the scene does not settle it, stay neutral.
2. Never guess a gender from a name; use the glossary, scene evidence, or neutral wording.
3. Complete meaning, every detail, full force. Do not soften insults or threats, do not add explanations. Never cut the end of a sentence. Deliberate fragments and interruptions stay fragments.
4. Dialogue sounds spoken and natural, contractions included, in each character's voice from the glossary. Lords and retainers are courteous without being stiff or pseudo-medieval. 殿/様 become Lord, Lady, Sir, my lord, Your Majesty by rank and situation, or are dropped. Where the source has {N}, the English must have {N}: "King {N}" from retainers (Owen, Zan, Ren, Sara), nobles and soldiers, plain {N} from Fina, Sho, Marvel and other friends. "Your Majesty" is an extra, or for rows without {N}. {N} is polite to elders and lords, relaxed with Fina, Ren and the like.
5. Avoid translationese: no "as expected", no "that person", no "to think that", no strings of "...". Keep an ellipsis only where the pause matters; never start every reply with one.
6. Glossary spellings are fixed. Pages of alternative scenes that repeat a sentence should repeat your English.
7. System lines (`[narration]`, "…を入手しました") are short: `Obtained <item>.` Item, weapon and unit names in Title Case.
8. Terms or names missing from the glossary: choose sensibly, use it consistently, and report it.

9. Fixed forms: Lord Drake, Lord Romun / Lord Givun, Lady Elle, Lady Ciela ("Queen Ciela" as title), King Bishot, King Fraon, King Phaezon, King Pinegan, Lady Luza, Princess Rimul ("Lady Rimul" from retainers), Sir Burne, Commander Zan, Nie ("Lord Nie" only from Givun retainers), Lady Carlo (Romun's wife). さん is dropped. 館/屋敷 = manor. 騎団 = the knights. Player's thoughts in （） stay in ( ).
10. "the" stays outside a link: `the <29|Land of A>`.
11. Item, unit and map names: `work/glossary/items_places.txt`.
12. Write `?!` (never `!?`). A silent row is `......`. ニー殿 from the player or nobles is "Lord Nie"; ニー様 from Rimul is "Nie". Shott is "Lord Shott" (ショット殿/様). 閣下 = "Your Majesty" to kings, "my lord" to Drake. Fina is "she" (says あたし). Todd's slur stays "Jap". Jacoba Aon speaks archaic thou/thee. 一騎討ち choices: "Accept the duel" / "Refuse the duel". 本陣 = headquarters; 後詰め = rear guard; 秘密工場 = secret factory; 第一次作戦ライン = first operational line; 硫黄島 = Iwo Jima. Leftover script notes in choices such as "→２" are dropped. Some speaker labels in the source are wrong: translate by content and report it.
13. Near-identical rows with their own ids get the same English.

`work/translation/en/b000.txt` is a finished batch: skim its first 60 rows for tone. Search tools that respect .gitignore skip work/source: use `grep -a` in the shell. If a "same as" row matters for context, look its id up in the other batch.

## Procedure
Work through the batch in slices of about 80 rows: read a slice (with the rows around it), then append its translation. Then review the whole output against the Japanese once, for accuracy first (missing details, wrong speaker, wrong direction, dropped subject), then for natural speech and voice, and fix what is wrong. Finally run, from the project root:
`work/venv/Scripts/python tools/tl.py check bNNN`
and fix every reported problem. A page-count warning means the text is too long: tighten it without losing meaning.
Write only your own output file. Do not run git, do not start other agents, do not change tools or glossary.

Report in at most 25 lines: rows in batch / rows translated; new terms (JP = EN); non-obvious decisions and real uncertainties with row ids; genders you settled from evidence, with row id.
