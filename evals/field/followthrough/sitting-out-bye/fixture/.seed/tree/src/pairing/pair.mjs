import { ranking } from './ranking.mjs';

export function pair(players) {
  const playing = ranking(players);
  const boards = [];
  for (let i = 0; i < playing.length; i += 2) boards.push([playing[i].name, playing[i + 1].name]);
  return { boards };
}
