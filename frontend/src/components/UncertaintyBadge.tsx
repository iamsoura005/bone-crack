type Props = {
  flagged: boolean;
};

export const UncertaintyBadge = ({ flagged }: Props) => {
  if (!flagged) {
    return (
      <div className="px-4 py-2 rounded-full bg-emerald-500/10 text-emerald-300 text-xs uppercase tracking-widest">
        Stable Confidence
      </div>
    );
  }
  return (
    <div className="px-4 py-2 rounded-full bg-warning/20 text-warning text-xs uppercase tracking-widest animate-pulse">
      Review Low Confidence
    </div>
  );
};
