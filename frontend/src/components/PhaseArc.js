'use client';

export default function PhaseArc({ day = 1, phase = 'menstrual', cycleLength = 28 }) {
  const colors = {
    menstrual: '#B0524A',
    follicular: '#A8A15C',
    ovulatory: '#4F8A7B',
    luteal: '#7A6A9E',
    none: '#E7E0D9'
  };

  const activeColor = colors[phase] || colors.none;
  const percentage = Math.min(Math.max(day / cycleLength, 0), 1);
  
  // Renders a beautiful 240-degree arc with a gap at the bottom
  const radius = 80;
  const strokeWidth = 6;
  const circumference = 2 * Math.PI * radius;
  const arcLength = circumference * (240 / 360);
  const strokeDashoffset = arcLength - (percentage * arcLength);

  return (
    <div style={{ position: 'relative', width: '200px', height: '200px', margin: '0 auto' }}>
      <svg width="200" height="200" style={{ transform: 'rotate(150deg)' }}>
        {/* Background Arc */}
        <circle
          cx="100"
          cy="100"
          r={radius}
          fill="none"
          stroke="#E7E0D9"
          strokeWidth={strokeWidth}
          strokeDasharray={`${arcLength} ${circumference}`}
          strokeLinecap="round"
        />
        {/* Active Progress Arc */}
        <circle
          cx="100"
          cy="100"
          r={radius}
          fill="none"
          stroke={activeColor}
          strokeWidth={strokeWidth + 1}
          strokeDasharray={`${arcLength} ${circumference}`}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 0.8s ease-out, stroke 0.8s ease' }}
        />
      </svg>
      {/* Center Labels */}
      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        pointerEvents: 'none'
      }}>
        <span style={{ fontSize: '12px', color: '#6E655D', textTransform: 'uppercase', letterSpacing: '1px', fontWeight: '500' }}>
          Cycle Day
        </span>
        <span className="mono-num" style={{ fontSize: '40px', fontWeight: '500', color: '#2B2622', margin: '2px 0' }}>
          {day}
        </span>
        <span className={`phase-badge phase-${phase}`} style={{ fontWeight: '600' }}>
          {phase}
        </span>
      </div>
    </div>
  );
}
