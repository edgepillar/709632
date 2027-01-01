#!/usr/bin/env node
/* Which language was the code editor set to when the picture of 15 November 2021 was taken?

The picture has two greens, one for words and one for the rest (tools/official_picture.py). Before the green tint they
were #9CDCFE and #D4D4D4: what the dark theme of Visual Studio Code gives to variables and to plain text. This script
colours the 19 rows with the editor's own rules for every language it comes with, as they were that month, and counts the
letters that differ from the picture. In versions up to 1.58 (July 2021) C# fits as well. Run it in an empty directory:

  git clone --depth 1 --branch 1.62.3 --filter=blob:none --sparse https://github.com/microsoft/vscode
  git -C vscode sparse-checkout set extensions
  npm install vscode-textmate@5.4.1 vscode-oniguruma@1.5.1
  node path/to/709632/tools/editor_language.mjs
*/
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";

const need = createRequire(join(process.cwd(), "here.js"));
const { INITIAL, Registry, parseRawGrammar } = need("vscode-textmate");
const { OnigScanner, OnigString, loadWASM } = need("vscode-oniguruma");
const EXTENSIONS = join(process.argv[2] || "vscode", "extensions");
const { rows, greens } = JSON.parse(readFileSync(new URL("../data/data.json", import.meta.url), "utf8"));
const WORD = "#9CDCFE", REST = "#D4D4D4";
const BEFORE = ["", "(", "[", "{", "import {", "import"];              // what stands on the line before the first row

/* JSON with comments and trailing commas, as the editor's files have them */
function read(file) {
  const text = readFileSync(file, "utf8").replace(/("(?:\\.|[^"\\])*")|\/\/[^\n]*|\/\*[^]*?\*\//g, (_, string) => string || "");
  return JSON.parse(text.replace(/("(?:\\.|[^"\\])*")|,(?=\s*[}\]])/g, (_, string) => string || ""));
}

function theme(file) {
  const { include, tokenColors = [] } = read(file);
  return [...(include ? theme(join(dirname(file), include)) : []), ...tokenColors];
}

const paths = {}, injections = {}, languages = [];
for (const name of readdirSync(EXTENSIONS)) {
  const manifest = join(EXTENSIONS, name, "package.json");
  if (!existsSync(manifest)) continue;
  for (const { language, scopeName, path, injectTo = [] } of read(manifest).contributes?.grammars || []) {
    paths[scopeName] = join(EXTENSIONS, name, path);
    for (const target of injectTo) (injections[target] ||= []).push(scopeName);
    if (language) languages.push([language, scopeName]);
  }
}

await loadWASM(readFileSync(need.resolve("vscode-oniguruma").replace("main.js", "onig.wasm")).buffer);
const registry = new Registry({
  onigLib: Promise.resolve({ createOnigScanner: s => new OnigScanner(s), createOnigString: s => new OnigString(s) }),
  theme: { settings: [{ settings: { foreground: REST, background: "#000000" } },
    ...theme(join(EXTENSIONS, "theme-defaults", "themes", "dark_plus.json"))] },
  loadGrammar: async scope => paths[scope] ? parseRawGrammar(readFileSync(paths[scope], "utf8"), paths[scope]) : null,
  getInjections: scope => injections[scope],
});

/* how many of the 370 letters get another colour than in the picture */
function differ(grammar, before) {
  const colours = registry.getColorMap();
  let state = before ? grammar.tokenizeLine2(before, INITIAL).ruleStack : INITIAL, wrong = 0;
  rows.forEach((row, r) => {
    const line = grammar.tokenizeLine2(row, state), colour = [];
    state = line.ruleStack;
    for (let i = 0; i < line.tokens.length; i += 2)          // pairs: where a token starts, and its style
      for (let c = line.tokens[i]; c < (line.tokens[i + 2] ?? row.length); c++) colour[c] = colours[(line.tokens[i + 1] >>> 14) & 511];
    [...greens[r]].forEach((green, c) => {
      if (green !== " " && colour[c + 6].toUpperCase() !== (green === "w" ? WORD : REST)) wrong++;
    });
  });
  return wrong;
}

const scores = new Map();                                     // two languages have two sets of rules each: the better one counts
for (const [language, scope] of languages) {
  const grammar = await registry.loadGrammar(scope);
  if (!grammar) continue;
  const wrong = BEFORE.map(before => differ(grammar, before));
  scores.set(language, (scores.get(language) || wrong).map((n, i) => Math.min(n, wrong[i])));
}
const table = [...scores].map(([language, wrong]) => [language, ...wrong]);
table.sort((a, b) => Math.min(...a.slice(1)) - Math.min(...b.slice(1)) || a[1] - b[1]);
console.log(`${table.length} languages; letters out of 370 that differ from the picture\n`);
const heads = BEFORE.map(b => (b ? `  after ${b}` : "alone").padStart(9));
console.log(["language".padEnd(18), ...heads].join(""));
for (const [language, ...wrong] of table) console.log([language.padEnd(18), ...wrong.map((n, i) => String(n).padStart(heads[i].length))].join(""));
const all = table.filter(row => row.includes(0)).map(row => row[0]);
console.log(`\nAll 370 as in the picture: ${all.join(", ") || "none"}`);
