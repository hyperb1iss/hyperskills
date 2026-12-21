const TEN_MINUTES = 10 * 60 * 1000;

/** Which folders each person can open, remembered for a while. */
export function createAccess({ db, now = Date.now, keepFor = TEN_MINUTES }) {
  const remembered = new Map();

  function foldersFor(personId) {
    const known = remembered.get(personId);
    if (known && known.until > now()) return known.folders;
    const folders = new Set(db.person(personId).suspended ? [] : db.foldersOf(personId));
    remembered.set(personId, { folders, until: now() + keepFor });
    return folders;
  }

  return {
    foldersFor,
    canOpen: (personId, folderId) => foldersFor(personId).has(folderId),
    forget: (personId) => remembered.delete(personId),
  };
}
