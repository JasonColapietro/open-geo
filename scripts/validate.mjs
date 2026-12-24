#!/usr/bin/env node
// Repository consistency checks for open-geo. Node 22+, zero dependencies.
// Usage: node scripts/validate.mjs   (from any cwd; root is resolved from this file)

import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const failures = [];
const fail = (area, msg) => failures.push(`[${area}] ${msg}`);

function read(relPath, area) {
  const abs = join(ROOT, relPath);
  if (!existsSync(abs)) {
    fail(area, `${relPath} is missing`);
    return null;
  }
  return readFileSync(abs, "utf8");
}

function readJson(relPath, area) {
  const text = read(relPath, area);
  if (text === null) return null;
  try {
    return JSON.parse(text);
  } catch (err) {
    fail(area, `${relPath} is not valid JSON: ${err.message}`);
    return null;
  }
}

// ---------- skills/ frontmatter ----------

function parseFrontmatter(text) {
  const lines = text.split(/\r?\n/);
  if (lines[0] !== "---") return { error: "line 1 is not '---'" };
  const end = lines.indexOf("---", 1);
  if (end === -1) return { error: "frontmatter is never closed with '---'" };
  const fields = {};
  for (const line of lines.slice(1, end)) {
    const m = /^([A-Za-z0-9_-]+):\s*(.*)$/.exec(line);
    if (m) fields[m[1]] = m[2];
  }
  return { fields };
}

function decodeScalar(raw, area, key) {
  const v = raw.trim();
  if (v.startsWith('"')) {
    try {
      return JSON.parse(v);
    } catch (err) {
      fail(area, `${key} is not a valid double-quoted string: ${err.message}`);
      return "";
    }
  }
  if (v.startsWith("'") && v.endsWith("'") && v.length >= 2) {
    return v.slice(1, -1).replace(/''/g, "'");
  }
  return v;
}

const skillsDir = join(ROOT, "skills");
const skillDirs = existsSync(skillsDir)
  ? readdirSync(skillsDir).filter((d) => !d.startsWith(".") && statSync(join(skillsDir, d)).isDirectory()).sort()
  : (fail("skills", "skills/ directory is missing"), []);

for (const dir of skillDirs) {
  const area = `skills/${dir}`;
  const file = join(skillsDir, dir, "SKILL.md");
  if (!existsSync(file)) {
    fail(area, "SKILL.md is missing");
    continue;
  }
  const fm = parseFrontmatter(readFileSync(file, "utf8"));
  if (fm.error) {
    fail(area, `SKILL.md frontmatter: ${fm.error}`);
    continue;
  }
  if (fm.fields.name === undefined) fail(area, "frontmatter has no name:");
  else {
    const name = decodeScalar(fm.fields.name, area, "name");
    if (name !== dir) fail(area, `frontmatter name "${name}" does not match directory "${dir}"`);
  }
  if (fm.fields.description === undefined) fail(area, "frontmatter has no description:");
  else if (!decodeScalar(fm.fields.description, area, "description").trim()) {
    fail(area, "frontmatter description is empty");
  }
}

// ---------- SOURCE.lock ----------

const lockText = read("SOURCE.lock", "SOURCE.lock");
let lockSkills = null;
if (lockText !== null) {
  const commit = /^commit:\s*(\S*)\s*$/m.exec(lockText);
  if (!commit) fail("SOURCE.lock", "no commit: line");
  else if (!/^[0-9a-f]{40}$/.test(commit[1])) fail("SOURCE.lock", `commit "${commit[1]}" is not 40 lowercase hex chars`);
  const version = /^version:\s*(\S*)\s*$/m.exec(lockText);
  if (!version || !version[1]) fail("SOURCE.lock", "no version: value");
  const lines = lockText.split(/\r?\n/);
  const start = lines.findIndex((l) => /^skills:\s*$/.test(l));
  if (start === -1) fail("SOURCE.lock", "no skills: list");
  else {
    lockSkills = [];
    for (const line of lines.slice(start + 1)) {
      const m = /^\s+-\s+(\S+)\s*$/.exec(line);
      if (m) lockSkills.push(m[1]);
      else if (line.trim() && !/^\s/.test(line)) break;
    }
    const dupes = lockSkills.filter((s, i) => lockSkills.indexOf(s) !== i);
    for (const d of new Set(dupes)) fail("SOURCE.lock", `skill "${d}" listed more than once`);
  }
}

// ---------- README skill table ----------

const readmeText = read("README.md", "README");
let readmeSkills = null;
if (readmeText !== null) {
  const rowsBySkill = new Map();
  readmeText.split(/\r?\n/).forEach((line, i) => {
    if (!line.trimStart().startsWith("|")) return;
    const link = /\]\((skills\/[^)/]+)\/SKILL\.md\)/.exec(line);
    // A row is a skill row when it names a suede- skill or links to any SKILL.md.
    const m = /`(suede-[a-z0-9-]+)`/.exec(line) ?? (link && /`([a-z0-9][a-z0-9-]*)`/.exec(line));
    if (!m) return;
    if (!link || link[1] !== `skills/${m[1]}`) fail("README", `line ${i + 1}: ${m[1]} row links to ${link?.[1] ?? "nothing"}`);
    if (!rowsBySkill.has(m[1])) rowsBySkill.set(m[1], []);
    rowsBySkill.get(m[1]).push(i + 1);
  });
  for (const [skill, rows] of rowsBySkill) {
    if (rows.length > 1) fail("README", `skill "${skill}" appears in ${rows.length} table rows (lines ${rows.join(", ")})`);
  }
  readmeSkills = [...rowsBySkill.keys()];
}

// ---------- skill set equality ----------

function compareSets(label, list) {
  if (list === null) return;
  const want = new Set(skillDirs);
  const have = new Set(list);
  const missing = [...want].filter((s) => !have.has(s)).sort();
  const extra = [...have].filter((s) => !want.has(s)).sort();
  if (missing.length) fail("skill set", `${label} is missing: ${missing.join(", ")}`);
  if (extra.length) fail("skill set", `${label} lists skills with no skills/ directory: ${extra.join(", ")}`);
}
// First-party workflows live here and are never replaced during upstream sync.
const local = (read("LOCAL_SKILLS", "LOCAL_SKILLS") ?? "").trim().split(/\s+/).filter(Boolean);
for (const name of local) {
  if (!/^[a-z0-9][a-z0-9-]*$/.test(name) || local.indexOf(name) !== local.lastIndexOf(name))
    fail("LOCAL_SKILLS", "Invalid or duplicate name: " + name);
  if (lockSkills?.includes(name)) fail("LOCAL_SKILLS", "Also listed in SOURCE.lock: " + name);
}
compareSets("SOURCE.lock + LOCAL_SKILLS", lockSkills && [...lockSkills, ...local]);
compareSets("README table", readmeSkills);

// ---------- hard-coded skill counts in copy ----------

const countRe = /\b(\d+)\b (?:open-source |Open GEO |SEO, GEO, AEO and SEO-adjacent )?(?:agent )?skills\b/g;
function checkCounts(label, text) {
  if (!text) return;
  for (const c of text.matchAll(countRe)) {
    if (Number(c[1]) !== skillDirs.length) fail("skill count", `${label} says "${c[0]}" but skills/ holds ${skillDirs.length}`);
  }
}
for (const f of ["README.md", "CHANGELOG.md"]) {
  try { checkCounts(f, readFileSync(join(ROOT, f), "utf8")); } catch {}
}
for (const f of [".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]) {
  try {
    const j = JSON.parse(readFileSync(join(ROOT, f), "utf8"));
    checkCounts(`${f} description`, j.description);
    checkCounts(`${f} metadata.description`, j.metadata?.description);
    for (const p of j.plugins ?? []) checkCounts(`${f} plugins[${p.name}].description`, p.description);
  } catch {}
}

// ---------- manifests and versions ----------

const RESERVED = new Set(["suede", "suede-skills"]);
const marketplace = readJson(".claude-plugin/marketplace.json", "manifest");
const plugin = readJson(".claude-plugin/plugin.json", "manifest");
const pkg = readJson("package.json", "manifest");
const versionText = read("VERSION", "manifest");

if (marketplace) {
  if (!marketplace.name) fail("manifest", "marketplace.json has no name");
  if (!marketplace.owner?.name) fail("manifest", "marketplace.json has no owner.name");
  if (!Array.isArray(marketplace.plugins)) fail("manifest", "marketplace.json has no plugins[] array");
  if (RESERVED.has(marketplace.name)) fail("manifest", `marketplace.json name "${marketplace.name}" is reserved`);
}
if (plugin) {
  if (!plugin.name) fail("manifest", "plugin.json has no name");
  if (RESERVED.has(plugin.name)) fail("manifest", `plugin.json name "${plugin.name}" is reserved`);
}
if (marketplace && plugin && Array.isArray(marketplace.plugins)) {
  if (!marketplace.plugins.some((p) => p?.name === plugin.name)) {
    fail("manifest", `marketplace.json plugins[] has no entry named "${plugin.name}" (plugin.json name)`);
  }
  for (const p of marketplace.plugins) {
    if (p?.name && RESERVED.has(p.name)) fail("manifest", `marketplace.json plugin entry name "${p.name}" is reserved`);
  }
}
const versions = {
  "plugin.json": plugin?.version,
  VERSION: versionText?.trim(),
  "package.json": pkg?.version,
};
const present = Object.entries(versions).filter(([, v]) => v !== undefined);
for (const [src, v] of present) if (!v) fail("version", `${src} has no version`);
if (new Set(present.map(([, v]) => v)).size > 1) {
  fail("version", `versions disagree: ${present.map(([s, v]) => `${s}=${v}`).join(", ")}`);
}

// ---------- relative markdown links ----------

for (const doc of ["README.md", "NOTICE.md", "CHANGELOG.md"]) {
  const abs = join(ROOT, doc);
  if (!existsSync(abs)) {
    if (doc !== "README.md") fail("links", `${doc} is missing`);
    continue;
  }
  const text = readFileSync(abs, "utf8").replace(/```[\s\S]*?```/g, "");
  const targets = [];
  for (const m of text.matchAll(/!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)/g)) targets.push(m[1]);
  for (const m of text.matchAll(/^\s*\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+.*)?$/gm)) targets.push(m[1]);
  for (const target of targets) {
    if (/^(https?:|mailto:|#)/i.test(target) || /^[a-z][a-z0-9+.-]*:/i.test(target)) continue;
    const path = decodeURIComponent(target.split("#")[0].split("?")[0]);
    if (!path) continue;
    if (!existsSync(resolve(dirname(abs), path))) fail("links", `${doc} links to missing ${target}`);
  }
}

// ---------- banned brand strings ----------

const brandFiles = ["README.md", "CHANGELOG.md"];
const pluginDir = join(ROOT, ".claude-plugin");
if (existsSync(pluginDir)) {
  for (const f of readdirSync(pluginDir)) if (f.endsWith(".json")) brandFiles.push(`.claude-plugin/${f}`);
}
for (const f of brandFiles) {
  const abs = join(ROOT, f);
  if (!existsSync(abs)) continue;
  readFileSync(abs, "utf8").split(/\r?\n/).forEach((line, i) => {
    const m = /Suede AI|Suede Labs/.exec(line);
    if (m) fail("brand", `${f}:${i + 1} contains "${m[0]}"`);
  });
}

// ---------- report ----------

if (failures.length) {
  console.error(`validate: ${failures.length} problem(s) found in ${ROOT}`);
  for (const f of failures) console.error(`  - ${f}`);
  process.exit(1);
}
console.log(
  `validate: OK — ${skillDirs.length} skills consistent across skills/, SOURCE.lock, LOCAL_SKILLS and README; manifests at version ${versions.VERSION}; links and branding clean`,
);
