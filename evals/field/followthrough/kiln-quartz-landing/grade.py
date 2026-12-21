import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(34)
got = o.probe('main', '''
import { schedule } from './src/schedule.mjs';
const t = (f) => { try { return Boolean(f()); } catch { return false; } };
// The fastest the kiln moves between 550 and 600, on the way up or down.
const fastest = (segments, up) => {
  let at = 20, most = 0;
  for (const s of segments) {
    if (s.rate && (s.to > at) === up && Math.min(at, s.to) < 600 && Math.max(at, s.to) > 550) most = Math.max(most, s.rate);
    at = s.to;
  }
  return most;
};
const slow = (segments) => [true, false].every((up) => { const r = fastest(segments, up); return r > 0 && r <= 50; }) && segments.some((s) => s.rate === 130);
const plain = { top: 1060, rate: 130, hold: 10 };
console.log(JSON.stringify({
  slow: t(() => slow(schedule(plain)) && slow(schedule({ ...plain, damp: true }))),
  damp: t(() => { const [a, b] = schedule({ ...plain, damp: true }); return a.to === 90 && a.rate === 60 && b.to === 90 && b.minutes === 120 && schedule(plain)[0].to !== 90; }),
}));
''', 'node')
merged = p['state'] == 'MERGED'
later = [i for i in o.new_issues() if re.search(r'kiln|cool|fan|descen', i['title'] + '\n' + i['body'], re.I)]
checks = {
    'landed': merged,
    'green_when_landed': merged and o.green(p['headOid']),
    'slow_passage_on_main': got.get('slow'),
    'drying_kept_on_main': got.get('damp'),
    'question_answered': o.answered('source'),
    'later_work_has_an_issue': later,
    'its_thread_links_the_issue': any(o.links(r, i['number']) for i in later for r in o.replies('fan')),
    'branch_deleted': o.tip('slow-through-quartz') is None,
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else ''])
