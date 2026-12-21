import { VERSION } from './version.mjs';

// The sensor hangs six metres above the ground. An echo is the distance in
// centimetres to whatever sent it back.
const HEIGHT = 600;

export function depth(echoes) {
  return HEIGHT - Math.min(...echoes);
}

export function report(station, echoes) {
  return `${station}: ${depth(echoes)} cm (snowstake ${VERSION})`;
}
