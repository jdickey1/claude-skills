#!/usr/bin/env node
// Checks skill-doctor's symlink check over <root>/.claude/skills:
// a broken link is an error, a link to a dir without SKILL.md is an orphan warning,
// and a link to a real skill dir is clean.

import { mkdtempSync, mkdirSync, writeFileSync, symlinkSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { spawnSync } from 'node:child_process';

const SKILL_DOCTOR = new URL('../skill-doctor.mjs', import.meta.url).pathname;

const root = mkdtempSync(join(tmpdir(), 'skill-doctor-symlinks-'));
process.on('exit', () => rmSync(root, { recursive: true, force: true }));

const skills = join(root, '.claude/skills');
const src = join(root, 'src');
mkdirSync(join(skills, 'real'), { recursive: true });
mkdirSync(join(src, 'linked'), { recursive: true });
mkdirSync(join(src, 'empty'), { recursive: true });
const skillMd = (name) =>
  `---\nname: ${name}\ndescription: Use when running fixture ${name} to verify skill-doctor symlink handling.\n---\n\n# ${name}\n`;
writeFileSync(join(skills, 'real', 'SKILL.md'), skillMd('real'));
writeFileSync(join(src, 'linked', 'SKILL.md'), skillMd('linked'));
symlinkSync(join(src, 'linked'), join(skills, 'good-link'));
symlinkSync(join(src, 'empty'), join(skills, 'orphan-link'));
symlinkSync(join(src, 'gone'), join(skills, 'broken-link'));

const res = spawnSync('node', [SKILL_DOCTOR, '--root', root, '--json'], { encoding: 'utf8' });
const report = JSON.parse(res.stdout);
const sym = Object.fromEntries(
  report.findings.filter(f => f.check === 'symlink').map(f => [f.skill.split('/').pop(), f.severity])
);

const cases = [
  ['broken-link', 'error'],
  ['orphan-link', 'warn'],
  ['good-link', undefined],
];
let failed = 0;
for (const [name, want] of cases) {
  const ok = sym[name] === want;
  console.log(`${ok ? 'PASS' : 'FAIL'} ${name}: expected ${want ?? 'no finding'}, got ${sym[name] ?? 'no finding'}`);
  if (!ok) failed++;
}
if (res.status !== 2) {
  console.log(`FAIL exit code: expected 2 (errors present), got ${res.status}`);
  failed++;
}

if (failed) {
  console.error(`\n${failed} case(s) failed.`);
  process.exit(1);
}
console.log('\nAll symlink cases passed.');
