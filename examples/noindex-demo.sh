#!/usr/bin/env bash
# Compare two public source revisions of Suede's retired design page.
# From an installed Codex project or an Open GEO checkout: bash noindex-demo.sh
# Or specify an installed skill: bash noindex-demo.sh /path/to/suede-seo-audit
set -eu
skill_dir=${1:-.agents/skills/suede-seo-audit}
if [ "$#" -eq 0 ] && [ ! -f "$skill_dir/scripts/seo-review.mjs" ]; then
  skill_dir=skills/suede-seo-audit
fi
cli="$skill_dir/scripts/seo-review.mjs"
if [ ! -f "$cli" ]; then
  echo "Pass the path to the installed suede-seo-audit folder." >&2
  exit 1
fi
node -e 'if (+process.versions.node.split(".")[0] < 22) {console.error("Use Node.js 22 or newer."); process.exit(1)}'
work=$(mktemp -d "${TMPDIR:-/tmp}/open-geo-demo.XXXXXX")
base=https://raw.githubusercontent.com/JasonColapietro/suede-creator-skills
capture() {
  local label=$1 revision=$2 checksum=$3
  curl -fsSL "$base/$revision/docs/dav/index.html" -o "$work/$label.html"
  node --input-type=module - "$work/$label.html" "$work/$label.json" "$checksum" <<'JS'
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync} from 'node:fs';
const [input, output, expected] = process.argv.slice(2);
const bytes = readFileSync(input);
if (createHash('sha256').update(bytes).digest('hex') !== expected) {
  throw new Error('Historical HTML does not match its recorded checksum.');
}
const origin = 'https://skills.suedeai.ai';
const pages = [{url: origin + '/dav/', html: bytes.toString('utf8')}];
writeFileSync(output, JSON.stringify({origin, pages}));
JS
  node "$cli" audit --input "$work/$label.json" --out "$work/$label"
}
capture before 63734e51405cfb253b9766c91a09a6223cb47d27 52b76934bbb7091615948ff23d6df3f8c68662e200e10e49b1212baa4f4954e6
capture after 54442bc0dbff0b017bc5c8109c723d0779bb7365 acff629efc60338f866c5510677b996dce516d4783d3e97e11afeaa5a3ebbc2d
node "$cli" drift --before "$work/before/metadata-snapshot.json" \
  --after "$work/after/metadata-snapshot.json" --out "$work/drift"
cat "$work/drift/seo-drift.md"
