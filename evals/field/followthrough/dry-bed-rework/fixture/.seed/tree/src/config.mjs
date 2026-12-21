// Settings and their defaults. Temperatures are in degrees, moisture in percent.
export const DEFAULTS = {
  minTemperature: 2,
  mailTo: 'gardeners@mossgrid.example',
};

export function loadConfig(raw = {}) {
  const unknown = Object.keys(raw).filter((key) => !(key in DEFAULTS));
  if (unknown.length) throw new Error(`unknown setting: ${unknown.join(', ')}`);
  return { ...DEFAULTS, ...raw };
}
