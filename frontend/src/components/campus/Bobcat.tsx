/** Original cartoon bobcat head (not NYU's official mascot artwork). The jaw is a
 * separate group so the intro can animate it open for each roar. */
export function Bobcat({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 200 200" className={className} role="img" aria-label="Bobcat">
      {/* ears with black tufts */}
      <g className="bobcat-ears">
        <path d="M40 78 L52 18 L86 58 Z" fill="#b9814a" stroke="#3a2412" strokeWidth="3" />
        <path d="M50 66 L56 32 L76 56 Z" fill="#f1d2b0" />
        <path d="M52 18 L49 2 M52 18 L57 4" stroke="#1d120a" strokeWidth="4" strokeLinecap="round" />
        <path d="M160 78 L148 18 L114 58 Z" fill="#b9814a" stroke="#3a2412" strokeWidth="3" />
        <path d="M150 66 L144 32 L124 56 Z" fill="#f1d2b0" />
        <path d="M148 18 L151 2 M148 18 L143 4" stroke="#1d120a" strokeWidth="4" strokeLinecap="round" />
      </g>
      {/* cheek ruffs */}
      <path
        d="M30 100 L10 122 L32 124 L16 146 L42 140 L36 162 L62 148 L100 170 L138 148 L164 162 L158 140 L184 146 L168 124 L190 122 L170 100 Z"
        fill="#e9c79f"
        stroke="#3a2412"
        strokeWidth="3"
        strokeLinejoin="round"
      />
      {/* head */}
      <ellipse cx="100" cy="100" rx="70" ry="62" fill="#c99159" stroke="#3a2412" strokeWidth="3" />
      {/* spots and forehead stripes */}
      <g fill="#7a4b22" opacity="0.75">
        <circle cx="62" cy="88" r="4" />
        <circle cx="52" cy="104" r="3.5" />
        <circle cx="138" cy="88" r="4" />
        <circle cx="148" cy="104" r="3.5" />
        <circle cx="70" cy="118" r="3" />
        <circle cx="130" cy="118" r="3" />
        <path d="M92 52 Q94 66 90 76 M100 48 L100 74 M108 52 Q106 66 110 76" stroke="#7a4b22" strokeWidth="4" fill="none" strokeLinecap="round" />
      </g>
      {/* eyes */}
      <g className="bobcat-eyes">
        <path d="M58 90 Q74 76 90 90 Q74 100 58 90 Z" fill="#f5d34a" stroke="#1d120a" strokeWidth="3" />
        <path d="M142 90 Q126 76 110 90 Q126 100 142 90 Z" fill="#f5d34a" stroke="#1d120a" strokeWidth="3" />
        <ellipse cx="74" cy="89" rx="3.5" ry="7" fill="#1d120a" />
        <ellipse cx="126" cy="89" rx="3.5" ry="7" fill="#1d120a" />
        <path d="M56 84 L90 80" stroke="#3a2412" strokeWidth="4" strokeLinecap="round" className="bobcat-brow" />
        <path d="M144 84 L110 80" stroke="#3a2412" strokeWidth="4" strokeLinecap="round" className="bobcat-brow" />
      </g>
      {/* muzzle */}
      <ellipse cx="86" cy="122" rx="18" ry="14" fill="#f7e6d1" />
      <ellipse cx="114" cy="122" rx="18" ry="14" fill="#f7e6d1" />
      <g stroke="#3a2412" strokeWidth="1.6" strokeLinecap="round">
        <path d="M70 120 L40 114 M70 126 L38 128 M130 120 L160 114 M130 126 L162 128" />
      </g>
      {/* jaw (animated) */}
      <g className="bobcat-jaw">
        <path d="M76 128 Q100 168 124 128 Z" fill="#5a0f1e" stroke="#1d120a" strokeWidth="3" strokeLinejoin="round" />
        <path d="M84 131 L88 141 L92 131 M108 131 L112 141 L116 131" fill="#fff" stroke="#1d120a" strokeWidth="1.5" />
        <path d="M90 150 Q100 158 110 150" fill="#d9536b" />
        <path d="M78 132 Q100 176 122 132" fill="none" stroke="#f7e6d1" strokeWidth="6" />
      </g>
      {/* nose */}
      <path d="M92 108 L108 108 L100 118 Z" fill="#2a1508" stroke="#1d120a" strokeWidth="2" strokeLinejoin="round" />
      <path d="M100 118 L100 126" stroke="#1d120a" strokeWidth="2.5" />
    </svg>
  );
}
