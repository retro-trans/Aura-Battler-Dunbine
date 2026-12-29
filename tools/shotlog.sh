# source tools/shotlog.sh ; g SHOT "stage" "screen" "route" ["note"] [BUG RESULT]   archives work/emulator/shots/pt_SHOT.png
GAL=$HOME/.claude/skills/playtest-retro-trans-game/scripts/gallery.py
: ${BUILD:=0.1.0-6dffd989}
export PYTHONUTF8=1
PY=work/venv/Scripts/python
g(){ $PY $GAL "$(cat work/playtests/current.txt)" add "work/emulator/shots/pt_$1.png" --stage "$2" --screen "$3" --route "$4" --build "$BUILD" --note "${5:-}" ${6:+--bug $6 --result $7} | head -1; }
p(){ $PY tools/play.py "$@" 2>&1 | grep -v "/shots/pt_"; }
export PT_ISO=work/build/test.cue
