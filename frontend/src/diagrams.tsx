export function ModuleDiagram({
  kind,
  title,
  color = "#b7ef84",
}: {
  kind: string;
  title: string;
  color?: string;
}) {
  const box = {
    fill: "#13202a",
    stroke: color,
    strokeWidth: 1.5,
  };
  const dimBox = {
    fill: "#0e1720",
    stroke: "rgba(255,255,255,0.22)",
    strokeWidth: 1.2,
  };
  const text = {
    fill: "#eaf5df",
    fontSize: 12,
    fontWeight: 600,
    fontFamily: "system-ui, sans-serif",
  };
  const sub = {
    fill: "#9fb3c4",
    fontSize: 10,
    fontFamily: "system-ui, sans-serif",
  };

  return (
    <div className="mod-diagram" aria-label={`Visual diagram for ${title}`}>
      <svg viewBox="0 0 680 150" width="100%" role="img">
        <defs>
          <marker
            id="cv-arrow"
            markerWidth="8"
            markerHeight="8"
            refX="7"
            refY="4"
            orient="auto"
          >
            <path d="M0,0 L8,4 L0,8 Z" fill={color} />
          </marker>
        </defs>

        {kind === "timeline" ? (
          <>
            <text x="24" y="24" {...sub}>LANGUAGE TIMELINE — EVOLUTION FROM IDEA TO MODERN STANDARD</text>
            <line x1="60" y1="80" x2="620" y2="80" stroke={color} strokeWidth="2.5" />
            {[
              ["1989", "Idea created", 80],
              ["1991", "First release", 240],
              ["2000", "v2.0 growth", 400],
              ["2008+", "v3.x modern", 580],
            ].map(([yr, lbl, x], i) => (
              <g key={String(yr)}>
                <circle cx={Number(x)} cy="80" r="10" fill={i === 3 ? color : "#13202a"} stroke={color} strokeWidth="2" />
                <text x={Number(x)} y="58" textAnchor="middle" fill={color} fontSize="13" fontWeight="700">{yr}</text>
                <text x={Number(x)} y="112" textAnchor="middle" {...text}>{lbl}</text>
              </g>
            ))}
          </>
        ) : kind === "steps" ? (
          <>
            <text x="24" y="24" {...sub}>SETUP CHECKLIST — STEP-BY-STEP INSTALLATION FLOW</text>
            {[
              ["1. Download", "python.org", 24],
              ["2. Add PATH", "Check box", 190],
              ["3. Install", "Finish wizard", 356],
              ["4. Verify", "python --version", 522],
            ].map(([h, s, x], i) => (
              <g key={String(h)}>
                <rect x={Number(x)} y="48" width="136" height="72" rx="12" {...(i === 3 ? box : dimBox)} />
                <text x={Number(x) + 68} y="78" textAnchor="middle" fill={i === 3 ? color : "#eaf5df"} fontSize="13" fontWeight="700">{h}</text>
                <text x={Number(x) + 68} y="98" textAnchor="middle" {...sub}>{s}</text>
                {i < 3 && (
                  <line x1={Number(x) + 136} y1="84" x2={Number(x) + 162} y2="84" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
                )}
              </g>
            ))}
          </>
        ) : kind === "repl" ? (
          <>
            <text x="24" y="24" {...sub}>REPL LOOP — READ · EVAL · PRINT · LOOP</text>
            {[
              ["READ", ">>> 2 + 3", 28],
              ["EVAL", "calculate 5", 194],
              ["PRINT", "show 5", 360],
              ["LOOP", "next >>>", 526],
            ].map(([h, s, x], i) => (
              <g key={String(h)}>
                <rect x={Number(x)} y="44" width="132" height="62" rx="12" {...(i === 2 ? box : dimBox)} />
                <text x={Number(x) + 66} y="71" textAnchor="middle" fill={color} fontSize="13" fontWeight="700">{h}</text>
                <text x={Number(x) + 66} y="91" textAnchor="middle" {...text}>{s}</text>
                {i < 3 && (
                  <line x1={Number(x) + 132} y1="75" x2={Number(x) + 160} y2="75" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
                )}
              </g>
            ))}
            <path d="M592,106 L592,130 L94,130 L94,110" fill="none" stroke={color} strokeWidth="1.8" strokeDasharray="5,4" markerEnd="url(#cv-arrow)" />
          </>
        ) : kind === "ide" ? (
          <>
            <text x="24" y="24" {...sub}>IDE WORKSPACE — FILES · EDITOR · RUN &amp; CONSOLE</text>
            <rect x="24" y="38" width="632" height="98" rx="10" {...dimBox} />
            <rect x="24" y="38" width="130" height="98" rx="10" fill="rgba(255,255,255,0.03)" />
            <text x="40" y="62" {...sub}>FILES</text>
            <text x="40" y="84" fill={color} fontSize="11" fontWeight="600">▸ main.py</text>
            <text x="40" y="102" {...sub}>▸ notes.md</text>
            <line x1="154" y1="38" x2="154" y2="136" stroke="rgba(255,255,255,0.14)" />
            <text x="176" y="62" {...sub}>EDITOR (colors + line numbers + autocomplete)</text>
            <text x="176" y="86" fill="#eaf5df" fontSize="12" fontFamily="monospace">1  print(&quot;Hello, CodeVerse!&quot;)</text>
            <rect x="548" y="48" width="90" height="26" rx="6" {...box} />
            <text x="593" y="65" textAnchor="middle" fill={color} fontSize="11" fontWeight="700">▶ Run</text>
            <rect x="176" y="102" width="462" height="24" rx="6" fill="rgba(0,0,0,0.35)" />
            <text x="188" y="118" fill={color} fontSize="11" fontFamily="monospace">Output: Hello, CodeVerse!</text>
          </>
        ) : kind === "console" ? (
          <>
            <text x="24" y="24" {...sub}>YOUR FIRST PROGRAM — CODE → CONSOLE OUTPUT</text>
            <rect x="28" y="46" width="276" height="78" rx="12" {...dimBox} />
            <text x="48" y="70" {...sub}>CODE</text>
            <text x="48" y="98" fill="#eaf5df" fontSize="13" fontFamily="monospace">print(&quot;Hello, World!&quot;)</text>
            <line x1="304" y1="85" x2="366" y2="85" stroke={color} strokeWidth="2.5" markerEnd="url(#cv-arrow)" />
            <rect x="372" y="46" width="276" height="78" rx="12" {...box} />
            <text x="392" y="70" {...sub}>SCREEN OUTPUT</text>
            <text x="392" y="98" fill={color} fontSize="15" fontWeight="700" fontFamily="monospace">Hello, World!</text>
          </>
        ) : kind === "memory" ? (
          <>
            <text x="24" y="24" {...sub}>MEMORY BOX MODEL — HOW VARIABLES STORE VALUES</text>
            {[
              ["coins", "0", 30],
              ["coins = coins + 5", "5", 240],
              ['name = "Pip"', '"Pip"', 450],
            ].map(([label, val, x]) => (
              <g key={String(label)}>
                <rect x={Number(x)} y="44" width="190" height="84" rx="12" {...box} />
                <text x={Number(x) + 95} y="68" textAnchor="middle" {...sub}>{label}</text>
                <rect x={Number(x) + 24} y="80" width="142" height="34" rx="8" {...dimBox} />
                <text x={Number(x) + 95} y="102" textAnchor="middle" fill={color} fontSize="15" fontWeight="700">{val}</text>
              </g>
            ))}
            <line x1="220" y1="86" x2="238" y2="86" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
          </>
        ) : kind === "branch" ? (
          <>
            <text x="24" y="24" {...sub}>DECISION FLOW — HOW CONDITIONS CHOOSE A PATH</text>
            <rect x="20" y="54" width="140" height="48" rx="10" {...dimBox} />
            <text x="90" y="83" textAnchor="middle" {...text}>Input / State</text>
            <line x1="160" y1="78" x2="205" y2="78" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <polygon points="285,36 365,78 285,120 205,78" {...box} />
            <text x="285" y="75" textAnchor="middle" {...text}>Condition</text>
            <text x="285" y="91" textAnchor="middle" {...sub}>True / False?</text>
            <line x1="365" y1="62" x2="455" y2="48" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <line x1="365" y1="94" x2="455" y2="108" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <rect x="460" y="28" width="190" height="40" rx="10" {...box} />
            <text x="555" y="53" textAnchor="middle" {...text}>TRUE → Run if block</text>
            <rect x="460" y="88" width="190" height="40" rx="10" {...dimBox} />
            <text x="555" y="113" textAnchor="middle" {...text}>FALSE → Run else block</text>
          </>
        ) : kind === "loop" ? (
          <>
            <text x="24" y="24" {...sub}>LOOP CYCLE — REPEAT UNTIL CONDITION STOPS</text>
            <rect x="24" y="52" width="130" height="48" rx="10" {...dimBox} />
            <text x="89" y="80" textAnchor="middle" {...text}>1. Start</text>
            <line x1="154" y1="76" x2="194" y2="76" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <rect x="198" y="52" width="140" height="48" rx="10" {...box} />
            <text x="268" y="80" textAnchor="middle" {...text}>2. Check rule</text>
            <line x1="338" y1="76" x2="378" y2="76" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <rect x="382" y="52" width="140" height="48" rx="10" {...box} />
            <text x="452" y="80" textAnchor="middle" {...text}>3. Run body</text>
            <path d="M452,100 L452,126 L268,126 L268,104" fill="none" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <text x="360" y="140" textAnchor="middle" {...sub}>repeat while True</text>
            <line x1="522" y1="76" x2="558" y2="76" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <rect x="562" y="52" width="96" height="48" rx="10" {...dimBox} />
            <text x="610" y="80" textAnchor="middle" {...text}>4. Done</text>
          </>
        ) : kind === "database" ? (
          <>
            <text x="24" y="24" {...sub}>RELATIONAL TABLE — ROWS, COLUMNS & QUERY RESULT</text>
            <rect x="24" y="38" width="632" height="94" rx="10" {...dimBox} />
            <rect x="24" y="38" width="632" height="28" rx="10" fill="rgba(146,185,255,0.16)" />
            {["id", "courier", "sector", "parcels"].map((h, i) => (
              <text key={h} x={90 + i * 155} y="57" textAnchor="middle" fill={color} fontSize="12" fontWeight="700">{h}</text>
            ))}
            {[
              ["1", "Ari", "dock", "4"],
              ["2", "Mira", "vault", "7"],
            ].map((row, r) =>
              row.map((cell, i) => (
                <text key={`${r}-${i}`} x={90 + i * 155} y={88 + r * 26} textAnchor="middle" {...text}>{cell}</text>
              )),
            )}
          </>
        ) : kind === "collection" || kind === "dsa" ? (
          <>
            <text x="24" y="24" {...sub}>INDEXED STRUCTURE — ORDERED DATA &amp; FAST LOOKUP</text>
            {["0", "1", "2", "3", "4"].map((idx, i) => (
              <g key={idx}>
                <text x={80 + i * 124} y="50" textAnchor="middle" {...sub}>index {idx}</text>
                <rect x={30 + i * 124} y="58" width="100" height="54" rx="10" {...(i === 2 ? box : dimBox)} />
                <text x={80 + i * 124} y="90" textAnchor="middle" fill={i === 2 ? color : "#eaf5df"} fontSize="15" fontWeight="700">
                  {[2, 5, 8, 12, 16][i]}
                </text>
              </g>
            ))}
            <text x="340" y="135" textAnchor="middle" {...sub}>Highlight: midpoint / selected element for O(log n) search &amp; traversal</text>
          </>
        ) : kind === "function" ? (
          <>
            <text x="24" y="24" {...sub}>FUNCTION MACHINE — INPUT → PROCESS → RETURN</text>
            <rect x="28" y="52" width="145" height="54" rx="10" {...dimBox} />
            <text x="100" y="76" textAnchor="middle" {...text}>Arguments</text>
            <text x="100" y="93" textAnchor="middle" {...sub}>inputs passed in</text>
            <line x1="173" y1="79" x2="225" y2="79" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <rect x="230" y="42" width="215" height="74" rx="12" {...box} />
            <text x="337" y="73" textAnchor="middle" fill={color} fontSize="14" fontWeight="700">Function / Class</text>
            <text x="337" y="94" textAnchor="middle" {...sub}>reusable logic block</text>
            <line x1="445" y1="79" x2="497" y2="79" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
            <rect x="502" y="52" width="148" height="54" rx="10" {...dimBox} />
            <text x="576" y="76" textAnchor="middle" {...text}>Return Value</text>
            <text x="576" y="93" textAnchor="middle" {...sub}>result sent back</text>
          </>
        ) : (
          <>
            <text x="24" y="24" {...sub}>HOW CODE RUNS — FROM YOUR IDEA TO VISIBLE OUTPUT</text>
            {[
              ["1. Write Code", "Human instructions", 24],
              ["2. Translate", "Compiler / Interpreter", 240],
              ["3. Run & Output", "Game / Console result", 456],
            ].map(([h, s, x], i) => (
              <g key={String(h)}>
                <rect x={Number(x)} y="46" width="196" height="72" rx="12" {...(i === 1 ? box : dimBox)} />
                <text x={Number(x) + 98} y="78" textAnchor="middle" fill={i === 1 ? color : "#eaf5df"} fontSize="14" fontWeight="700">{h}</text>
                <text x={Number(x) + 98} y="98" textAnchor="middle" {...sub}>{s}</text>
                {i < 2 && (
                  <line x1={Number(x) + 196} y1="82" x2={Number(x) + 214} y2="82" stroke={color} strokeWidth="2" markerEnd="url(#cv-arrow)" />
                )}
              </g>
            ))}
          </>
        )}
      </svg>
    </div>
  );
}
