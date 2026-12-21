/** What we have done to a member before. */
export function memberRecord({ desk }, id) {
  const theirs = (member) => +member === +id;
  return {
    member: id,
    removals: desk.state.reports
      .filter(({ author, state }) => state === 'removed' && theirs(author))
      .map(({ message, rule }) => ({ message, rule })),
    mutes: desk.state.mutes
      .filter(({ member }) => theirs(member))
      .map(({ hours, on }) => ({ hours, on })),
  };
}
