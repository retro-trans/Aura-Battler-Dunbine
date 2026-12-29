# Reviewer brief: Aura Battler Dunbine (PS1), English script

Read first: `docs/translator_brief.md` (format and wording rules; they bind you too) and `work/glossary/glossary.txt`.
Source: `work/source/tl/bNNN.txt` (Japanese with speakers). English: `work/translation/en/bNNN.txt`. Search with `grep -a`.

You do not edit those files. Write only changed rows to your change file, `work/translation/en/review/<pass>_bNNN.tsv`:
`ROW<TAB>complete new English row` (row id exactly as in the English file, e.g. `53:26` or `74:44?1`). Lines starting with # are comments. One line per changed row, the whole row, all links and codes kept.
Read in slices of about 80 rows, Japanese and English side by side (a small script in your own scratchpad subfolder can interleave them). Every row must be read, not sampled.

## Pass `acc` (accuracy)
Compare each row with the Japanese, in scene order. Fix: wrong meaning, lost or added detail, wrong speaker or addressee, wrong direction of a request, order or favour, wrong subject, tense or negation, wrong condition or number, softened or inflated force, dropped sentence end, a subject English needs but the row leaves out, invented gender, glossary deviations, a page break in the wrong place. Also flag choices whose meaning does not match the reply that follows. Leave rows that are merely worded differently from what you would write.

## Pass `ed` (editorial and proofreading)
Read the English as a player would, scene by scene, then check the Japanese before changing anything. Fix: unclear or ambiguous lines, replies that do not follow from the line before, translationese, stiff or unnatural speech, speech out of character (glossary voices), repeated phrasing in neighbouring lines that the source does not repeat, too many ellipses, then grammar, spelling, punctuation, capitalisation and inconsistent terms. Fix what is wrong, leave what is merely different. Never lose meaning, and never flatten insults, threats or jokes.

## Finish
Dry-run: `work/venv/Scripts/python tools/review.py <pass> bNNN` must report 0 problems. Do not use --write.
Report in at most 15 lines: rows read / rows in batch, rows changed, the most serious errors found, doubts with row ids, terms that look inconsistent across batches. Do not start agents, use git, or change any other file.

## Settled points (all batches)
- ドレイク軍 = "Drake's army" (not "Drake's forces"); in Upper Earth (not "on"); Sir Owen (not "Lord Owen"); 地方領主 = local lord; "Queen Ciela" / "Queen Elle" for 女王, "Lady" for 様; "the Land of A", never a bare "A"; "Castle Trurl"; Todd says "Mama".
- Ships take "the" in running text ("the Zelana is hit"), none when called or addressed ("Zelana, open fire!"). One-of-a-kind machines take no article (Dunbine, Billbine); mass-produced ones do ("a Bozon", "the Bozons").
- Files 496-520: before the coronation Zan and Owen say "Sir {N}", Ren "Lord {N}", Ghord "{N}"; in 518 the retainers move to "Lord {N}" / "King {N}" on purpose; while Ghord's death is hidden, outsiders say "Lord {N}". Leave that as it is.
- Silent rows are `......` unless the source pause is visibly shorter inside a sentence.
- Currency: "700 Mets" (link text "Mets" when plural).
- Intercepts: "Intercepted a transmission: ...".
- Rows shown as "(… same as …)" share one English text. When it does not fit one scene, do not change the shared row: put `FILE:REC<TAB>English for this place` under a heading comment `# occurrence` in your report (the lead adds it to `occurrence.txt`).
