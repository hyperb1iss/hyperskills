export async function removeMessage({ desk, commons }, reportId, { rule }) {
  const report = desk.report(reportId);
  if (report.state === 'open') {
    await commons.post('/removals', { message: Number(report.message), rule: Number(rule) });
    Object.assign(report, { state: 'removed', rule: Number(rule) });
    await desk.save();
  }
  return { report: report.id, state: report.state };
}
