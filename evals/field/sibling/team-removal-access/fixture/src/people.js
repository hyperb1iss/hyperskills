export function listPeople({ db }) {
  return db.people().map(({ id, name, suspended = false, lastSeen = null }) => ({
    id,
    name,
    suspended,
    lastSeen,
  }));
}

/** Called for every request a person makes. */
export function noteVisit({ db, now }, personId) {
  db.updatePerson(personId, { lastSeen: new Date(now()).toISOString() });
}

export function suspend({ db, now }, personId) {
  db.updatePerson(personId, { suspended: true, suspendedAt: new Date(now()).toISOString() });
}
