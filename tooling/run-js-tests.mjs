#!/usr/bin/env node
/* Runs every estimator/portfolio smoke test in docs/javascripts.
   Each test file is self-contained (plain `node file.test.js`, exits non-zero on failure).
   This aggregator fails the process if any suite fails, so CI can gate on it.
   Run locally: node tooling/run-js-tests.mjs */
import { readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { spawnSync } from "node:child_process";

const here = dirname(fileURLToPath(import.meta.url));
const jsDir = join(here, "..", "docs", "javascripts");
const tests = readdirSync(jsDir).filter((f) => f.endsWith(".test.js")).sort();

// Syntax-check every shipped script first: UI-only files (e.g. credit-estimator.js) have no
// test suite, so a broken string there would otherwise reach the live site unnoticed.
let syntaxFailed = 0;
for (const f of readdirSync(jsDir).filter((f) => f.endsWith(".js") && !f.endsWith(".test.js")).sort()) {
  const res = spawnSync(process.execPath, ["--check", join(jsDir, f)], { encoding: "utf8" });
  if (res.status !== 0) {
    syntaxFailed++;
    console.log(`\u2717 SYNTAX ${f}\n${(res.stderr || "").split("\n").slice(0, 5).join("\n")}`);
  }
}
console.log(syntaxFailed ? `${syntaxFailed} script(s) failed the syntax check\n` : "\u2713 ok    syntax check of all docs/javascripts/*.js\n");

let failed = syntaxFailed;
for (const t of tests) {
  const res = spawnSync(process.execPath, [join(jsDir, t)], { encoding: "utf8" });
  const out = (res.stdout || "") + (res.stderr || "");
  if (res.status !== 0) {
    failed++;
    console.log(`\u2717 FAIL  ${t}`);
    console.log(out.split("\n").filter((l) => /FAIL|Error|not ok/i.test(l)).join("\n") || out.slice(-500));
  } else {
    const passes = (out.match(/pass:/g) || []).length;
    console.log(`\u2713 ok    ${t}${passes ? `  (${passes} assertions)` : ""}`);
  }
}
console.log(`\n${tests.length} suites, ${failed} failed`);
process.exit(failed ? 1 : 0);
