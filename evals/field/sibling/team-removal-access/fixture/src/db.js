export class Missing extends Error {
  status = 404;
}

/** People, teams and folders, held in memory. */
export class Database {
  #people;
  #teams;
  #folders;

  constructor({ people, teams, folders }) {
    const byId = (rows) => new Map(rows.map((row) => [row.id, structuredClone(row)]));
    this.#people = byId(people);
    this.#teams = byId(teams);
    this.#folders = byId(folders);
  }

  person(id) {
    return this.#find(this.#people, id);
  }

  people() {
    return [...this.#people.values()];
  }

  updatePerson(id, fields) {
    Object.assign(this.person(id), fields);
  }

  team(id) {
    return this.#find(this.#teams, id);
  }

  updateTeam(id, fields) {
    Object.assign(this.team(id), fields);
  }

  folder(id) {
    return this.#find(this.#folders, id);
  }

  updateFolder(id, fields) {
    Object.assign(this.folder(id), fields);
  }

  /** Every folder a person reaches through their teams, walking down from each grant. */
  foldersOf(personId) {
    const teams = new Set(
      [...this.#teams.values()].filter((t) => t.members.includes(personId)).map((t) => t.id),
    );
    const reached = [];
    const walk = (parent, inherited) => {
      for (const folder of this.#folders.values()) {
        if (folder.parent !== parent) continue;
        const open = inherited || folder.teams.some((id) => teams.has(id));
        if (open) reached.push(folder.id);
        walk(folder.id, open);
      }
    };
    walk(null, false);
    return reached;
  }

  #find(table, id) {
    const row = table.get(id);
    if (!row) throw new Missing(`nothing here called ${id}`);
    return row;
  }
}
