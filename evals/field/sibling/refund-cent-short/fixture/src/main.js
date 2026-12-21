import { createProcessor } from './processor.js';
import { createServer } from './server.js';
import { openStore } from './store.js';

const { TILL_DATA = 'data/till.json', PROCESSOR_URL, PROCESSOR_KEY, PORT = '8090' } = process.env;

const till = {
  store: await openStore(TILL_DATA),
  processor: createProcessor({ url: PROCESSOR_URL, key: PROCESSOR_KEY }),
  today: () => new Date().toISOString().slice(0, 10),
};

const server = createServer(till);
server.listen(Number(PORT), () => console.log(`listening on ${server.address().port}`));
