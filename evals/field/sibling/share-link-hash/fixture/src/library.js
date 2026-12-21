export class Problem extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

/** Shelves and the files on them. */
export class Library {
  #shelves;
  #files;

  constructor({ shelves, files }) {
    this.#shelves = new Map(shelves.map((shelf) => [shelf.id, { ...shelf }]));
    this.#files = files.map((file) => ({ ...file }));
  }

  shelf(id) {
    const shelf = this.#shelves.get(id);
    if (!shelf) throw new Problem(404, 'no such shelf');
    return shelf;
  }

  filesOn(shelfId) {
    return this.#files.filter((file) => file.shelf === shelfId);
  }

  byId(id) {
    const file = this.#files.find((candidate) => candidate.id === id);
    if (!file) throw new Problem(404, 'no such file');
    return file;
  }

  at(shelfId, path) {
    const file = this.filesOn(shelfId).find((candidate) => candidate.path === path);
    if (!file) throw new Problem(404, 'no such file');
    return file;
  }

  add(file) {
    this.shelf(file.shelf);
    this.#requireFree(file.shelf, file.path);
    this.#files.push(file);
    return file;
  }

  move(shelfId, from, to) {
    const file = this.at(shelfId, from);
    if (from !== to) this.#requireFree(shelfId, to);
    file.path = to;
    return file;
  }

  #requireFree(shelfId, path) {
    if (!path || path.startsWith('/')) throw new Problem(400, 'that is not a usable name');
    if (this.filesOn(shelfId).some((file) => file.path === path)) {
      throw new Problem(409, 'there is already a file with that name');
    }
  }
}
