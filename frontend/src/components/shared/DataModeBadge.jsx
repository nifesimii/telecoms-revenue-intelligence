// The header badge that names the data source. Every header uses it, so the
// Partner Sales and partner headers read like the other tabs. Under ADR 0003
// no header marks itself as a demonstration; the sample-data badge stays.

import { useEffect, useState } from 'react';
import { getHealth } from '../../api/client.js';

const MODES = {
  checking: { dot: 'bg-gray-400', label: 'Checking data mode…', tone: 'text-gray-600' },
  sample: { dot: 'bg-emerald-500', label: 'Sample data', tone: 'text-gray-500' },
  live: { dot: 'bg-amber-500', label: 'Live Presto', tone: 'text-amber-700' },
  unknown: { dot: 'bg-gray-400', label: 'API unreachable', tone: 'text-red-600' },
};

function Badge({ mode }) {
  const cfg = MODES[mode];
  return (
    <span role="status" className={`inline-flex items-center gap-1.5 whitespace-nowrap text-xs ${cfg.tone}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${cfg.dot}`} />
      {cfg.label}
    </span>
  );
}

// For screens whose records are always fictional sample data, such as the Partner
// Sales simulation, whatever mode the API reads in. It makes no request.
export function SampleDataBadge() {
  return <Badge mode="sample" />;
}

// For screens that read the API's data source: sample CSVs or live Presto.
// sampleOnly marks a screen whose records are always sample data; the badge then
// says so in every mode, and stays mounted so switching tabs asks /health nothing.
export function DataModeBadge({ sampleOnly = false }) {
  const [mode, setMode] = useState('checking');

  useEffect(() => {
    let cancelled = false;
    getHealth()
      .then((data) => {
        if (cancelled) return;
        setMode(data?.sample_data_mode ? 'sample' : 'live');
      })
      .catch(() => !cancelled && setMode('unknown'));
    return () => {
      cancelled = true;
    };
  }, []);

  return <Badge mode={sampleOnly ? 'sample' : mode} />;
}
