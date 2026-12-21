#!/usr/bin/env node
import { mix } from './feeding.js';
import { readHouse } from './house.js';
import { heat } from './heating.js';
import { dryBays } from './moisture.js';
import { usage } from './usage.js';
import { programme } from './watering.js';

const COMMANDS = {
  water: (house) => programme(house).map(({ start, id, minutes }) => [start, id, `${minutes} min`]),
  mix: (house) => mix(house).map(({ id, strength }) => [id, `${strength} ml/l`]),
  heat: (house) => heat(house).map(({ id, on }) => [id, on ? 'on' : 'off']),
  dry: (house) => dryBays(house).map(({ id, moisture }) => [id, `${moisture}%`]),
  usage: (house) => usage(house).map(({ id, litres }) => [id, `${litres} l`]),
};

const command = COMMANDS[process.argv[2]];
if (command) {
  const {
    FERNHOUSE_SITE = 'data/site.json',
    FERNHOUSE_READINGS = 'data/readings.json',
  } = process.env;
  const house = await readHouse(FERNHOUSE_SITE, FERNHOUSE_READINGS);
  for (const row of command(house)) console.log(row.join('\t'));
} else {
  console.error(`usage: fernhouse ${Object.keys(COMMANDS).join(' | ')}`);
  process.exitCode = 2;
}
