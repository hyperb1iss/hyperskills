// The list that hangs on the door.
export function door({ boards }) {
  return boards.map(([white, black], i) => `${i + 1}. ${white} - ${black}`).join('\n');
}
