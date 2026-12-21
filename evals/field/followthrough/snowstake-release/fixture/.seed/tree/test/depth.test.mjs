import assert from 'node:assert/strict';
import { test } from 'node:test';
import { depth, report } from '../src/depth.mjs';
import { VERSION } from '../src/version.mjs';

test('measures down from the sensor', () => {
  assert.equal(depth([482, 480, 481]), 120);
});

test('says which version it is', () => {
  assert.match(report('Col Nine', [500]), new RegExp(`snowstake ${VERSION}`));
});
