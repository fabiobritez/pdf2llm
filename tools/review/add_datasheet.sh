#!/bin/bash
# Add a new datasheet end to end. Default first pass is Datalab; then Opus review and Codex cross.
# usage: tools/review/add_datasheet.sh <name> [<pdf-path-or-url>] [stage ...]
#   stages (default: datalab review cross):
#   datalab : first pass with Datalab (paid API, 1 job). Key from ~/.config/pdf2llm/datalab.env
#             (mode 600, NEVER in the repo or on a command line: `DATALAB_API_KEY=...`). Keeps only
#             .md + .metadata.json + img/, commits that as the base and records it in
#             reports/review/bases.json.
#   convert : alternative first pass without Datalab: claude opus transcribes page by page
#             (convert_prompt.tmpl). Use instead of `datalab` (sx1509b was done this way, then
#             cross-checked against a separate Datalab conversion kept outside the repo).
#   review  : claude opus exhaustive page-by-page review (claude_review_prompt.tmpl), fixes in fixes.json,
#             regenerates <name>.llm.md, REVIEW_LOG entry
#   cross   : codex (gpt-6.1-sol) independent second review pass, same rules
# Each stage is resumable: finished stages leave $LOG/<name>.<stage>.done. A stage that stops
# (session limit, etc.) is re-run by running this script again; notes for the agent go in
# $LOG/resume_<name>_<stage>.md and are appended to its prompt.
# Rules for agents: never force-push, no credentials in files, nice for heavy work.
# GIT_TERMINAL_PROMPT=0 so a missing GitHub token cannot hang a push indefinitely.
export PATH=$HOME/.local/bin:$PATH
export GIT_TERMINAL_PROMPT=0
set -u
NAME=$1; shift
SRC=""; case "${1:-}" in datalab|convert|review|cross) ;; "") ;; *) SRC=$1; shift;; esac
STAGES=${*:-datalab review cross}
REPO=${REPO:-$(cd "$(dirname "$0")/../.." && pwd)}
HERE=$REPO/tools/review
LOG=${LOG:-$HOME/work/add-datasheet}; mkdir -p "$LOG"
cd "$REPO" || exit 1
if [ -n "$SRC" ] && [ ! -f "$NAME.pdf" ]; then
  case "$SRC" in http*) curl -fsSL -o "$NAME.pdf" "$SRC";; *) cp "$SRC" "$NAME.pdf";; esac
fi
[ -f "$NAME.pdf" ] || { echo "missing $NAME.pdf"; exit 1; }
for ST in $STAGES; do
  [ -f "$LOG/$NAME.$ST.done" ] && continue
  git pull --rebase --autostash -q origin main
  case $ST in
    datalab)
      ENVF=${DATALAB_ENV:-$HOME/.config/pdf2llm/datalab.env}
      [ -f "$ENVF" ] || { echo "missing $ENVF (DATALAB_API_KEY=... , chmod 600)"; exit 1; }
      PY=${PY:-$HOME/.venvs/pdf2llm/bin/python}
      echo "$(date) start $NAME datalab" >> "$LOG/progress.log"
      ( set -a; . "$ENVF"; set +a; nice "$PY" pdf2llm.py "$NAME.pdf" --yes ) > "$LOG/$NAME.datalab.out" 2>&1 \
        || { echo "datalab failed (see $LOG/$NAME.datalab.out)"; exit 1; }
      rm -f output/$NAME/$NAME.html output/$NAME/$NAME.json output/$NAME/$NAME.chunks.json
      git add "output/$NAME"   # images must be tracked so relocate_images.py can `git mv` them into img/
      "$PY" tools/relocate_images.py "$NAME" > /dev/null
      "$PY" tools/strip_chart_tables.py "$NAME"
      git add "$NAME.pdf" "output/$NAME" && git commit -qm "$NAME: Datalab first-pass conversion (base for fixes.json; chart-data tables stripped)"
      BASE=$(git rev-parse --short HEAD)
      "$PY" - "$NAME" "$BASE" <<'PYEOF'
import json, sys
p = "reports/review/bases.json"
d = json.load(open(p))
d[sys.argv[1]] = sys.argv[2]
open(p, "w").write(json.dumps(d, indent=2) + "\n")
PYEOF
      git add reports/review/bases.json && git commit -qm "$NAME: record base commit $BASE"
      git push -q origin main || echo "push failed (credentials?); commits stay local"
      touch "$LOG/$NAME.$ST.done"; echo "$(date) end $NAME datalab" >> "$LOG/progress.log"; continue;;
    convert) T=$HERE/convert_prompt.tmpl;;
    review|cross) T=$HERE/claude_review_prompt.tmpl;;
    *) echo "unknown stage $ST"; continue;;
  esac
  P=$LOG/prompt_${NAME}_$ST.md
  sed "s/__NAME__/$NAME/g" "$T" > "$P"
  if [ "$ST" != convert ]; then cat >> "$P" <<NOTE

Nota: la base de $NAME es el commit de reports/review/bases.json (conversión Datalab o transcripción inicial de agente, no necesariamente el 6439792). Si la base es Datalab: sus descripciones de figuras (alt y párrafo siguiente) son texto generado por IA. tools/strip_chart_tables.py ya reemplazó las tablas de valores estimados leídas de curvas/histogramas por la nota estándar (*-figure-curve-table-removed); no reconstruyas esas tablas, solo confirmá que no quedó ninguna y que la descripción de forma/orden de curvas está bien, con la nota de que los valores se leen de la imagen/PDF. Verificá además cada descripción de diagrama, pinout y circuito contra el dibujo. Las correcciones van igual en reports/review/fixes.json y tools/replay_fixes.py debe seguir reproduciendo todos los .md.
NOTE
  fi
  [ "$ST" = cross ] && cat >> "$P" <<NOTE
Esta es una SEGUNDA pasada independiente (otro modelo): ya hubo una revisión completa con Claude. Revisá de nuevo todo desde cero, página por página, con ojos frescos; hacé solo correcciones confirmadas contra el PDF y agregá al final una subsección "second pass" en la sección de $NAME de REVIEW_LOG.md. Regenerá el .llm.md si el .md cambió.
NOTE
  [ -f "$LOG/resume_${NAME}_$ST.md" ] && cat "$LOG/resume_${NAME}_$ST.md" >> "$P"
  echo "$(date) start $NAME $ST" >> "$LOG/progress.log"
  if [ "$ST" = cross ]; then
    nice -n 10 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox -C "$REPO" "$(cat "$P")" < /dev/null > "$LOG/$NAME.$ST.out" 2>&1
  else
    nice -n 10 claude -p "$(cat "$P")" --model opus --dangerously-skip-permissions --output-format text < /dev/null > "$LOG/$NAME.$ST.out" 2>&1
  fi
  rc=$?
  echo "$(date) end $NAME $ST rc=$rc" >> "$LOG/progress.log"
  [ $rc -eq 0 ] && touch "$LOG/$NAME.$ST.done" || { echo "$ST failed rc=$rc (see $LOG/$NAME.$ST.out)"; exit $rc; }
done
echo "$(date) $NAME stages finished: $STAGES" >> "$LOG/progress.log"
