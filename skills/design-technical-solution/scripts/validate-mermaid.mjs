#!/usr/bin/env node

import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';
import { spawnSync } from 'node:child_process';

const input = process.argv[2];
if (!input) {
  console.error('Usage: node validate-mermaid.mjs <solution.md>');
  process.exit(2);
}

let markdown;
try {
  markdown = readFileSync(input, 'utf8');
} catch (error) {
  console.error(`Cannot read ${input}: ${error.message}`);
  process.exit(2);
}

const diagrams = [...markdown.matchAll(/^```mermaid\s*\r?\n([\s\S]*?)^```\s*$/gim)];
if (diagrams.length === 0) {
  console.log('No Mermaid diagrams found.');
  process.exit(0);
}

const cli = process.platform === 'win32' ? 'mmdc.cmd' : 'mmdc';
const available = spawnSync(cli, ['--version'], { encoding: 'utf8' });
if (available.error) {
  console.error(`Mermaid CLI (${cli}) is unavailable. Diagrams were not validated.`);
  console.error('Install @mermaid-js/mermaid-cli, then run this command again.');
  process.exit(2);
}

const tempDir = mkdtempSync(join(tmpdir(), 'validate-mermaid-'));
let failures = 0;
try {
  for (let index = 0; index < diagrams.length; index += 1) {
    const source = join(tempDir, `${index + 1}.mmd`);
    const output = join(tempDir, `${index + 1}.svg`);
    writeFileSync(source, diagrams[index][1], 'utf8');
    const result = spawnSync(cli, ['-i', source, '-o', output], { encoding: 'utf8' });
    if (result.status !== 0) {
      failures += 1;
      console.error(`Diagram ${index + 1} failed in ${basename(input)}.`);
      process.stderr.write(result.stderr || result.stdout || 'Mermaid CLI returned a non-zero exit code.\n');
    }
  }
} finally {
  rmSync(tempDir, { recursive: true, force: true });
}

if (failures > 0) {
  process.exit(1);
}

console.log(`Validated ${diagrams.length} Mermaid diagram(s).`);
