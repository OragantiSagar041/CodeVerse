import {
  ArrowRight,
  Check,
  Coins,
  ExternalLink,
  Keyboard,
  Play,
  RotateCcw,
  Sparkles,
  Youtube,
} from "lucide-react";
import { useEffect, useState } from "react";

type Topic = {
  id: string;
  title: string;
  method: string;
  explanation: string;
  analogy: string;
  example: string;
  query: string;
  demo?: "robot" | "coins" | "symbols" | "translate";
};

const LEVEL_ZERO_TOPICS: Topic[] = [
  {
    id: "lz-1",
    title: "What is a computer?",
    method: "Explore an interactive virtual computer",
    explanation:
      "A computer is a very fast helper that follows instructions. It takes input, remembers things in memory, thinks using the CPU, and shows output.",
    analogy:
      "Like a kitchen: you (input) give a recipe, the counter (memory) holds ingredients, the chef (CPU) cooks, and the plated meal is output.",
    example: "Input (keyboard) -> CPU (thinks) -> Output (screen)",
    query: "how computers work for absolute beginners",
  },
  {
    id: "lz-2",
    title: "What is programming?",
    method: "Give instructions to a robot",
    explanation:
      "Programming simply means writing clear, step-by-step instructions so a computer knows exactly what to do.",
    analogy:
      "Like giving walking directions to a friend who follows every single word literally.",
    example: 'print("Move forward")',
    query: "what is programming for absolute beginners",
    demo: "robot",
  },
  {
    id: "lz-3",
    title: "What is a programming language?",
    method: "Communicate with different game characters",
    explanation:
      "Computers don't understand messy everyday English. A programming language is a strict, simple language both humans and computers can agree on.",
    analogy:
      "Different jobs use different languages: Python for robots & AI, C for memory, C++ for games/speed, Java for big cities/apps, JS for websites, SQL for databases.",
    example: 'Python: print("Hi")   |   JS: console.log("Hi")',
    query: "what is a programming language explained simply",
  },
  {
    id: "lz-4",
    title: "What is code?",
    method: "Convert human instructions into computer instructions",
    explanation:
      "Code is the written text of your instructions. Each line tells the computer one small action to perform.",
    analogy:
      "Code is the recipe written on paper; running the program is cooking the meal.",
    example: 'coins = 0\ncoins = coins + 1\nprint(coins)',
    query: "what is coding explained simply",
    demo: "coins",
  },
  {
    id: "lz-5",
    title: "What is an algorithm?",
    method: "Arrange steps to complete a task",
    explanation:
      "An algorithm is a clear recipe of steps to solve a problem from start to finish.",
    analogy:
      "Brushing your teeth: 1. Wet brush, 2. Add paste, 3. Scrub, 4. Rinse. Do step 4 first and it won't work!",
    example: "1. Read goal -> 2. Pick direction -> 3. Move -> 4. Repeat",
    query: "what is an algorithm explained for beginners",
  },
  {
    id: "lz-6",
    title: "Sequential execution",
    method: "Move a robot in the correct order",
    explanation:
      "Unless told otherwise, a computer runs instructions strictly from top to bottom, one line after another.",
    analogy: "Reading a story from the first sentence to the last.",
    example: 'print("EAST")\nprint("EAST")\nprint("SOUTH")',
    query: "sequential execution programming beginner",
  },
  {
    id: "lz-7",
    title: "Logical thinking",
    method: "Solve interactive puzzles",
    explanation:
      "Logical thinking means making decisions using simple true/false rules like 'if there is a wall ahead, turn right'.",
    analogy: "If it is raining, take an umbrella. Otherwise, wear sunglasses.",
    example: "if raining:\n    take_umbrella()",
    query: "logical thinking for programming beginners",
  },
  {
    id: "lz-8",
    title: "Problem decomposition",
    method: "Divide a large mission into smaller tasks",
    explanation:
      "Big problems look scary until you chop them into tiny, easy steps you can solve one at a time.",
    analogy: "Cleaning a whole house by doing one room (and one shelf) at a time.",
    example: "Goal: Beat level -> (1) Move, (2) Collect crystal, (3) Reach flag",
    query: "problem decomposition computational thinking",
  },
  {
    id: "lz-9",
    title: "Pattern recognition",
    method: "Identify repeating movements",
    explanation:
      "When you spot the same step happening again and again, you can tell the computer to repeat it using a loop.",
    analogy: "Instead of writing 'step, step, step, step', say 'take 4 steps'.",
    example: "for step in range(4):\n    move_forward()",
    query: "pattern recognition in programming loops",
  },
  {
    id: "lz-10",
    title: "What is syntax?",
    method: "Arrange programming commands correctly",
    explanation:
      "Syntax is the grammar and spelling of a programming language. A missing quote or bracket confuses the computer.",
    analogy:
      "In English we write 'Hello, world!'. In Python we write print(\"Hello, world!\").",
    example: 'Right: print("EAST")   |   Wrong: print(EAST',
    query: "what is syntax in programming",
  },
  {
    id: "lz-11",
    title: "What is a compiler?",
    method: "Explore a visual code translation machine",
    explanation:
      "A compiler translates your entire program into computer-ready machine code before running it (like C, C++, and Java).",
    analogy:
      "Translating an entire book from English to Telugu first, then handing over the finished book.",
    example: "program.c -> [Compiler] -> fast executable",
    query: "compiler vs interpreter explained simply",
    demo: "translate",
  },
  {
    id: "lz-12",
    title: "What is an interpreter?",
    method: "Watch instructions execute individually",
    explanation:
      "An interpreter reads and runs your code one line at a time, immediately showing results (like Python and JavaScript).",
    analogy:
      "A live translator speaking each sentence right after you say it.",
    example: "Line 1 -> run -> Line 2 -> run -> Line 3 -> run",
    query: "what is an interpreter in programming",
  },
  {
    id: "lz-13",
    title: "What is an error?",
    method: "Identify incorrect robot instructions",
    explanation:
      "An error (bug) just means the computer didn't understand a line or hit an impossible situation — it is normal and how every coder learns!",
    analogy: "Asking a robot to walk through a closed brick wall.",
    example: 'SyntaxError: missing closing quote in print("EAST)',
    query: "common programming errors for beginners",
  },
  {
    id: "lz-14",
    title: "What is debugging?",
    method: "Repair a malfunctioning robot",
    explanation:
      "Debugging is detective work: read the error message, inspect what happened step by step, and fix the mistake.",
    analogy: "Checking why a lamp won't turn on: plug -> switch -> bulb.",
    example: "for i in range(4):  # fixed from range(5)",
    query: "what is debugging programming beginners",
  },
  {
    id: "lz-15",
    title: "What is a code editor?",
    method: "Interactive editor tutorial",
    explanation:
      "A code editor is a smart notebook built for code. It colors keywords, numbers your lines, and highlights typos.",
    analogy: "Like Microsoft Word, but designed for recipes that computers read.",
    example: "Line numbers + colored keywords + Run button",
    query: "what is a code editor for beginners",
  },
  {
    id: "lz-16",
    title: "How to run code?",
    method: "Execute the first program",
    explanation:
      "Running code tells the computer to execute your instructions and show the result in the Console and Simulation.",
    analogy: "Pressing 'Start' on a microwave after setting the timer.",
    example: "Write code -> Click Run -> Watch output -> Click Submit",
    query: "how to run your first program",
  },
  {
    id: "lz-17",
    title: "Keyboard fundamentals",
    method: "Learn brackets, quotes, colons and semicolons",
    explanation:
      "Coding uses a few special punctuation marks on your keyboard. Tap each symbol below to learn its plain-English job.",
    analogy: "Just like road signs tell drivers when to stop, turn, or slow down.",
    example: '( )   { }   [ ]   " "   =   :   ;   #',
    query: "coding symbols keyboard brackets braces quotes explained",
    demo: "symbols",
  },
  {
    id: "lz-18",
    title: "What is output?",
    method: "Observe the results of instructions",
    explanation:
      "Output is anything your program sends back out — text on screen, a robot moving on a grid, a lantern turning on, or a table of rows.",
    analogy: "The finished coffee that comes out after pressing Brew.",
    example: 'print("EAST") -> moves Pip 1 tile east',
    query: "input and output in programming explained",
  },
];

const SYMBOLS: [string, string, string][] = [
  ["( )", "Parentheses", "Run a command and pass values inside, like print(\"EAST\")."],
  ["\" \"", "Quotes", "Mark plain text (strings) so the computer reads it as words."],
  ["=", "Equals / Assign", "Put the value on the right inside the variable box on the left."],
  [":", "Colon", "Starts an indented block in Python (if, for, def)."],
  ["{ }", "Curly braces", "Group a block of code together in C, C++, Java, and JS."],
  [";", "Semicolon", "Ends a statement in C, C++, Java, JS, and SQL."],
  ["[ ]", "Square brackets", "Create or pick items from a list/array by position."],
  ["# / //", "Comment", "A human note the computer completely ignores."],
];

const STAGES_10 = [
  "Understand concept",
  "Real-life analogy",
  "Visual demo",
  "Play without coding",
  "Block coding",
  "Guided coding",
  "Independent coding",
  "Debugging challenge",
  "Real-world use",
  "Mastery challenge",
];

const PROGRESSION_10 = [
  ["0", "Absolute beginner", "Understand what programming is"],
  ["1", "Visual learner", "Solve problems without typing code"],
  ["2", "Block programmer", "Arrange programming instructions"],
  ["3", "Beginner programmer", "Write basic syntax"],
  ["4", "Junior programmer", "Use conditions, loops and functions"],
  ["5", "Intermediate programmer", "Solve problems independently"],
  ["6", "Advanced programmer", "Understand advanced language features"],
  ["7", "Application developer", "Build real-world applications"],
  ["8", "Professional preparation", "Testing, architecture and deployment"],
  ["9", "Mastery", "Complete independent capstone projects"],
];

function CoinBoxDemo() {
  const [coins, setCoins] = useState(0);
  return (
    <div className="lz-demo">
      <div className="lz-coin-box">
        <div>
          <small>VARIABLE BOX</small>
          <b>coins</b>
        </div>
        <div className="lz-coin-val">
          <Coins size={20} /> {coins}
        </div>
      </div>
      <pre className="lib-example">
        {`coins = ${coins}\n# Collect a coin\ncoins = coins + 1  # becomes ${coins + 1}`}
      </pre>
      <div className="lib-actions">
        <button
          className="primary"
          type="button"
          onClick={() => setCoins((c) => c + 1)}
        >
          Collect coin +1
        </button>
        <button className="lib-btn" type="button" onClick={() => setCoins(0)}>
          <RotateCcw size={14} /> Reset
        </button>
      </div>
    </div>
  );
}

function RobotSeqDemo() {
  const [queue, setQueue] = useState<string[]>(["EAST", "EAST"]);
  const [pos, setPos] = useState<[number, number]>([0, 0]);
  const [msg, setMsg] = useState("Tap directions to build instructions, then Run!");

  const run = () => {
    let x = 0;
    let y = 0;
    for (const step of queue) {
      if (step === "EAST" && x < 3) x++;
      if (step === "WEST" && x > 0) x--;
      if (step === "SOUTH" && y < 2) y++;
      if (step === "NORTH" && y > 0) y--;
    }
    setPos([x, y]);
    setMsg(
      x === 2 && y === 1
        ? "Goal reached! You just wrote a robot program without typing code."
        : `Pip moved to (${x}, ${y}). Goal is the flag at (2, 1)!`,
    );
  };

  return (
    <div className="lz-demo">
      <div className="lz-grid">
        {[0, 1, 2].map((y) =>
          [0, 1, 2, 3].map((x) => {
            const isBot = pos[0] === x && pos[1] === y;
            const isGoal = x === 2 && y === 1;
            return (
              <div
                key={`${x}-${y}`}
                className={
                  "lz-cell " + (isBot ? "bot" : isGoal ? "goal" : "")
                }
              >
                {isBot ? "PIP" : isGoal ? "FLAG" : ""}
              </div>
            );
          }),
        )}
      </div>
      <div className="lib-actions">
        {["EAST", "SOUTH", "NORTH", "WEST"].map((d) => (
          <button
            key={d}
            className="lib-btn"
            type="button"
            onClick={() => setQueue((q) => (q.length < 8 ? [...q, d] : q))}
          >
            + {d}
          </button>
        ))}
        <button className="primary" type="button" onClick={run}>
          <Play size={14} /> Run Robot
        </button>
        <button
          className="lib-btn"
          type="button"
          onClick={() => {
            setQueue([]);
            setPos([0, 0]);
            setMsg("Cleared! Try reaching the FLAG at (2, 1).");
          }}
        >
          <RotateCcw size={14} /> Clear
        </button>
      </div>
      <pre className="lib-example">
        {queue.length
          ? queue.map((d) => `print("${d}")`).join("\n")
          : "# No instructions yet"}
      </pre>
      <p className="lz-msg">{msg}</p>
    </div>
  );
}

function SymbolsDemo() {
  const [selected, setSelected] = useState(0);
  const [sym, name, desc] = SYMBOLS[selected];
  return (
    <div className="lz-demo">
      <div className="lz-sym-row">
        {SYMBOLS.map(([s], i) => (
          <button
            key={s}
            type="button"
            className={"tier-tab " + (selected === i ? "active" : "")}
            onClick={() => setSelected(i)}
          >
            <Keyboard size={12} /> {s}
          </button>
        ))}
      </div>
      <div className="brief-inline-box">
        <p>
          <strong>{sym} — {name}:</strong> {desc}
        </p>
      </div>
    </div>
  );
}

function TranslateDemo() {
  const [mode, setMode] = useState<"compiler" | "interpreter">("compiler");
  return (
    <div className="lz-demo">
      <div className="tier-tabs">
        <button
          type="button"
          className={"tier-tab " + (mode === "compiler" ? "active" : "")}
          onClick={() => setMode("compiler")}
        >
          Compiler (C, C++, Java)
        </button>
        <button
          type="button"
          className={"tier-tab " + (mode === "interpreter" ? "active" : "")}
          onClick={() => setMode("interpreter")}
        >
          Interpreter (Python, JS)
        </button>
      </div>
      <pre className="lib-example">
        {mode === "compiler"
          ? "1. Read ALL lines of code\n2. Check errors & translate into machine code\n3. Run the fast finished program!"
          : "1. Read Line 1 -> Run it now!\n2. Read Line 2 -> Run it now!\n3. Read Line 3 -> Run it now!"}
      </pre>
    </div>
  );
}

export function LevelZero() {
  const [done, setDone] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem("cv_level_zero") || "[]");
    } catch {
      return [];
    }
  });

  useEffect(() => {
    try {
      localStorage.setItem("cv_level_zero", JSON.stringify(done));
    } catch {
      /* ignore storage errors */
    }
  }, [done]);

  const toggle = (id: string) => {
    setDone((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    );
  };

  return (
    <>
      <div className="eyebrow">
        <Sparkles size={13} /> START HERE · NO PRIOR EXPERIENCE NEEDED
      </div>
      <h1>Level Zero — Before Programming</h1>
      <p>
        Never written a single line of code? Start right here. Learn what a
        computer, code, errors, and symbols are through simple language,
        interactive demos, and zero-typing puzzles before entering any world.
      </p>

      <div className="panel lz-progress">
        <div>
          <b>
            {done.length} / {LEVEL_ZERO_TOPICS.length} lessons completed
          </b>
          <div className="progressline">
            <i
              style={{
                width: `${(100 * done.length) / LEVEL_ZERO_TOPICS.length}%`,
              }}
            />
          </div>
        </div>
        <a className="primary lz-start-btn" href="#mission/python-1">
          Start Python Mission 01 <ArrowRight size={15} />
        </a>
      </div>

      <div className="panel">
        <h3 style={{ marginTop: 0 }}>10-Stage Learning Loop (for every topic)</h3>
        <div className="lib-stages">
          {STAGES_10.map((s, i) => (
            <span key={s} className="lib-stage ready">
              {i + 1}. {s}
            </span>
          ))}
        </div>
      </div>

      <div className="lib-grid">
        {LEVEL_ZERO_TOPICS.map((t, i) => {
          const isDone = done.includes(t.id);
          const ytUrl = `https://www.youtube.com/results?search_query=${encodeURIComponent(
            t.query,
          )}`;
          return (
            <article className="lib-card" key={t.id}>
              <div className="lib-card-top">
                <span className="lib-badge">
                  Lesson {String(i + 1).padStart(2, "0")}
                </span>
                <span className="lib-tier">{t.method}</span>
                {isDone && (
                  <span className="lib-tagged">
                    <Check size={12} /> Done
                  </span>
                )}
              </div>
              <h3>{t.title}</h3>
              <p className="lib-desc">{t.explanation}</p>
              <p className="lz-analogy">
                <strong>Real-life analogy:</strong> {t.analogy}
              </p>
              <pre className="lib-example">{t.example}</pre>

              {t.demo === "robot" && <RobotSeqDemo />}
              {t.demo === "coins" && <CoinBoxDemo />}
              {t.demo === "symbols" && <SymbolsDemo />}
              {t.demo === "translate" && <TranslateDemo />}

              <div className="lib-actions">
                <a
                  className="lib-btn lib-btn-yt"
                  href={ytUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  <Youtube size={15} /> Watch tutorial
                  <ExternalLink size={12} />
                </a>
                <button
                  className={"lib-btn " + (isDone ? "lib-btn-play" : "")}
                  type="button"
                  onClick={() => toggle(t.id)}
                >
                  <Check size={14} /> {isDone ? "Completed" : "Mark complete"}
                </button>
              </div>
            </article>
          );
        })}
      </div>

      <div className="panel" style={{ marginTop: 18 }}>
        <h3 style={{ marginTop: 0 }}>Complete Learning Progression (Levels 0–9)</h3>
        <div className="lz-prog-grid">
          {PROGRESSION_10.map(([lv, title, ability]) => (
            <div className="lz-prog-row" key={lv}>
              <span className="lib-badge">L{lv}</span>
              <b>{title}</b>
              <span>{ability}</span>
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
