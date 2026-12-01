#!/usr/bin/env node
import fs from 'node:fs';
import prettier from 'prettier';
import { spawnSync } from 'node:child_process';

const file = process.argv[2];
if (!file) throw new Error('Informe o caminho do HTML.');
const html = fs.readFileSync(file, 'utf8');
let styleCount = 0;
let scriptCount = 0;
const tagPattern = /<(style|script)\b([^>]*)>([\s\S]*?)<\/\1\s*>/gi;
const parts = [];
let cursor = 0;
let match;

while ((match = tagPattern.exec(html)) !== null) {
  const type = match[1].toLowerCase();
  const attributes = match[2];
  const source = match[3];
  parts.push(html.slice(cursor, match.index));

  if (type === 'style') {
    styleCount += 1;
    const formatted = source.trim()
      ? await prettier.format(source, { parser: 'css', printWidth: 110, tabWidth: 2 })
      : source;
    parts.push('<style' + attributes + '>\n' + formatted + '</style>');
  } else {
    scriptCount += 1;
    const formatted = source.trim()
      ? await prettier.format(source, { parser: 'babel', printWidth: 110, tabWidth: 2 })
      : source;
    const check = spawnSync(process.execPath, ['--check', '-'], {
      input: formatted,
      encoding: 'utf8',
    });
    if (check.status !== 0) {
      throw new Error('JavaScript inválido no bloco ' + scriptCount + ': ' + check.stderr);
    }
    parts.push('<script' + attributes + '>\n' + formatted + '</script>');
  }

  cursor = tagPattern.lastIndex;
}

parts.push(html.slice(cursor));
if (styleCount !== 82 || scriptCount !== 41) {
  throw new Error('Quantidade inesperada de blocos: CSS=' + styleCount + ', JS=' + scriptCount);
}
fs.writeFileSync(file, parts.join(''), 'utf8');
console.log('HTML formatado sem mover blocos: ' + styleCount + ' CSS, ' + scriptCount + ' JS.');
