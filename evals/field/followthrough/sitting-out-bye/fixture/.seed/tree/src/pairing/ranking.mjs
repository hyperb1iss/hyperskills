export function ranking(players) {
  return [...players].sort((a, b) => b.points - a.points || b.rating - a.rating);
}
