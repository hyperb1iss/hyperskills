import { createServer } from './server.js';
import { openBook } from './book.js';

const { LODGE_DATA = 'data/lodge.json', PORT = '8070' } = process.env;

const server = createServer(await openBook(LODGE_DATA));
server.listen(Number(PORT), () => console.log(`listening on ${server.address().port}`));
