import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { getCraftImage } from '../src/data/craftImages.js';
const root = new URL('../', import.meta.url);
const crafts = JSON.parse(readFileSync(new URL('data/crafts/crafts_index.json', root), 'utf8')).crafts;
test('every indexed craft has a distinct local image and alt text', () => {
  const files = new Set();
  for (const craft of crafts) {
    const {image, imageAlt} = getCraftImage(craft.craft_id);
    assert.equal(image, `/crafts/${craft.craft_id}.svg`);
    assert.ok(imageAlt.length > 20);
    const file = new URL(`public${image}`, root);
    assert.ok(existsSync(fileURLToPath(file)), image);
    assert.match(readFileSync(file, 'utf8'), /<svg[\s>]/);
    files.add(image);
  }
  assert.equal(files.size, crafts.length);
});
test('craft assets respect a Vite deployment base path', () => {
  assert.equal(getCraftImage('thanjavur_doll', '/Back-to-traditional-/').image, '/Back-to-traditional-/crafts/thanjavur_doll.svg');
  assert.equal(getCraftImage('thanjavur_veenai', '/demo').image, '/demo/crafts/thanjavur_veenai.svg');
});
test('unknown or unsafe craft identifiers use the packaged fallback', () => {
  for (const id of ['unknown', '__proto__', '../secret', null]) {
    assert.equal(getCraftImage(id).image, '/crafts/_fallback.svg');
  }
});
test('all three craft views use the centralized image mapping', () => {
  const service = readFileSync(new URL('src/services/craftService.js', root), 'utf8');
  assert.match(service, /craftImage\(craft\.craft_id\)/);
  assert.match(service, /craftImage\(id\)/);
  assert.doesNotMatch(service, /genericImage|hero\.png/);
  for (const [file, prop] of [['src/components/CraftCard.jsx', 'craft'], ['src/pages/CraftDetail.jsx', 'craft'], ['src/pages/Lesson.jsx', 'lesson']]) {
    const view = readFileSync(new URL(file, root), 'utf8');
    assert.ok(view.includes(`src={${prop}.image}`), file);
    assert.ok(view.includes(`alt={${prop}.imageAlt}`), file);
  }
});
