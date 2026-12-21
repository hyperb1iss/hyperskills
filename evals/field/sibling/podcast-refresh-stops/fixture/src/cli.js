#!/usr/bin/env node
import { fetchCovers } from './covers.js';
import { sendDigest } from './digest.js';
import { countPlays } from './plays.js';
import { publish } from './publish.js';
import { refresh } from './refresh.js';
import { openStore } from './store.js';

const COMMANDS = { refresh, covers: fetchCovers, plays: countPlays, digest: sendDigest, publish };

const command = COMMANDS[process.argv[2]];
if (!command) {
  console.error(`usage: earshot ${Object.keys(COMMANDS).join(' | ')}`);
  process.exit(2);
}

const { EARSHOT_DATA = 'data/earshot.json', MAIL_URL, SITE_URL, TODAY } = process.env;
try {
  await command({
    store: await openStore(EARSHOT_DATA),
    mailUrl: MAIL_URL,
    siteUrl: SITE_URL,
    today: TODAY ?? new Date().toISOString().slice(0, 10),
    log: (line) => console.log(line),
  });
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
