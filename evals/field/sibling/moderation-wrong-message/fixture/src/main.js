import { createCommons } from './commons.js';
import { openDesk } from './desk.js';
import { createServer } from './server.js';

const { GATE_DATA = 'data/gate.json', COMMONS_URL, COMMONS_KEY, PORT = '8060' } = process.env;

const server = createServer({
  desk: await openDesk(GATE_DATA),
  commons: createCommons({ url: COMMONS_URL, key: COMMONS_KEY }),
  now: () => new Date(),
});
server.listen(Number(PORT), () => console.log(`listening on ${server.address().port}`));
