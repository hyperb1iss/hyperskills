const NOMINAL = 0.5;

/** Litres through each meter since it was cleared. */
export function usage({ bays, meter }) {
  return bays
    .filter(({ id }) => meter(id))
    .map(({ id }) => {
      const { pulses, litresPerPulse } = meter(id);
      return { id, litres: Math.round(pulses * (litresPerPulse || NOMINAL)) };
    });
}
