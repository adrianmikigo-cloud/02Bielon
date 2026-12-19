import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile, access } from 'node:fs/promises';
const source = await readFile(new URL('../src/main.ts', import.meta.url), 'utf8');
const content = await readFile(new URL('../src/content.ts', import.meta.url), 'utf8');
const css = await readFile(new URL('../src/style.css', import.meta.url), 'utf8');

test('six navigation destinations exist', () => {
  for (const section of ['home','about','services','projects','gallery','contact']) assert.match(source, new RegExp(`id="${section}"`));
});
test('eight distinct layouts and themes are declared and styled', () => {
  for (const layout of ['cinematic','editorial','immersive','minimal','studio','parallax','corporate','future']) {
    assert.ok(content.includes(`['${layout}',`));
    if (layout !== 'cinematic') assert.ok(css.includes(`data-layout=${layout}`));
  }
  for (const theme of ['obsidian','midnight','white','graphite','forest','purple','steel','sand']) {
    assert.ok(content.includes(`['${theme}',`));
    assert.ok(css.includes(`data-theme=${theme}`));
  }
});
test('local company images referenced in source exist', async () => {
  for (const match of source.matchAll(/from '(\.\.\/\.\.\/rekos-assets\/[^']+)'/g)) await access(new URL(`../src/${match[1]}`, import.meta.url));
});
test('accessibility and privacy features remain present', () => {
  for (const text of ['prefers-reduced-motion', 'localStorage', 'aria-label', 'mailto:', 'data-reset']) assert.ok(source.includes(text));
  assert.ok(css.includes('text-transform:uppercase'));
});
