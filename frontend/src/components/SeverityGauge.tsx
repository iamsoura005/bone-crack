type Props = {
  value: number;
};

export const SeverityGauge = ({ value }: Props) => {
  const normalized = Math.min(Math.max(value, 0), 1);
  const percent = (normalized * 100).toFixed(0);
  const hue = 120 - normalized * 120;

  return (
    <div className="space-y-2">
      <p className="text-xs uppercase tracking-widest text-gray-400">Severity</p>
      <div className="relative h-3 bg-white/10 rounded-full overflow-hidden">
        <div
          className="absolute inset-y-0 left-0 rounded-full"
          style={{ width: `${percent}%`, backgroundColor: `hsl(${hue}, 70%, 50%)` }}
        />
      </div>
      <p className="text-sm text-gray-300">{percent}% escalation risk</p>
    </div>
  );
};
