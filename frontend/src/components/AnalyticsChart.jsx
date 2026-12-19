export default function AnalyticsChart({ points }) {
  const width = 680;
  const height = 220;
  const padding = 24;
  const max = Math.max(...points.map((point) => point.clicks), 1);
  const step = (width - padding * 2) / Math.max(points.length - 1, 1);
  const coords = points.map((point, index) => {
    const x = padding + index * step;
    const y = height - padding - (point.clicks / max) * (height - padding * 2);
    return [x, y];
  });
  const line = coords.map(([x, y], index) => `${index ? "L" : "M"} ${x} ${y}`).join(" ");
  const area = coords.length
    ? `${line} L ${coords.at(-1)[0]} ${height - padding} L ${coords[0][0]} ${height - padding} Z`
    : "";

  return (
    <div className="chart" role="img" aria-label="Clicks over the last 30 days">
      {points.every((point) => point.clicks === 0) ? (
        <div className="chart-empty">No clicks recorded in the last 30 days</div>
      ) : (
        <svg viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none">
          <defs>
            <linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#1d5a91" stopOpacity=".28" />
              <stop offset="100%" stopColor="#1d5a91" stopOpacity=".02" />
            </linearGradient>
          </defs>
          <path d={area} fill="url(#areaFill)" />
          <path d={line} fill="none" stroke="#143d6b" strokeWidth="3" strokeLinejoin="round" />
          {coords.map(([x, y], index) => (
            <circle key={index} cx={x} cy={y} r="3" fill="#143d6b" />
          ))}
        </svg>
      )}
    </div>
  );
}
