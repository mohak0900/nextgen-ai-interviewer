const ROWS = [
  {
    key: "overall_score",
    label: "Overall",
  },
  {
    key: "technical_score",
    label: "Technical",
  },
  {
    key: "behavioral_score",
    label: "Behavioral",
  },
  {
    key: "grammar_communication_score",
    label: "Grammar & communication",
  },
];

export default function ScoreBreakdown({ scores }) {
  return (
    <div className="space-y-4">
      {ROWS.map((row) => {
        const value = scores[row.key] ?? 0;
        return (
          <div key={row.key} className="flex items-center gap-4">
            <span className="w-48 text-sm text-ink-600 shrink-0">{row.label}</span>
            <div className="flex-1 h-2 bg-ink-800 rounded-full overflow-hidden">
              <div
                className="h-full bg-signal rounded-full"
                style={{ width: `${(value / 10) * 100}%` }}
              />
            </div>
            <span className="font-mono text-sm w-10 text-right text-paper">{value.toFixed(1)}</span>
          </div>
        );
      })}
    </div>
  );
}
