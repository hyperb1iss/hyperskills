// Loads config/example.json the way the service does.
import { readFileSync } from 'node:fs';
import { loadConfig } from '../src/config.mjs';

loadConfig(JSON.parse(readFileSync(new URL('../config/example.json', import.meta.url), 'utf8')));
