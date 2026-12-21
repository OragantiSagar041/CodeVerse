import { ChevronLeft, ChevronRight } from "lucide-react";
import { useState } from "react";
import { Step } from "./model";
export function Debugger({ steps, source }: { steps: Step[]; source: string }) {
  const [index, setIndex] = useState(0),
    [stop, setStop] = useState("");
  const at = Math.min(index, steps.length - 1),
    step = steps[at],
    next = steps.findIndex((s, i) => i > at && s.line === Number(stop));
  if (!step) return null;
  return (
    <details className="panel">
      <summary>Source debugger · {steps.length} recorded steps</summary>
      <p>
        Inspect the variables immediately before each statement. Up to 192 steps
        are retained.
      </p>
      <div className="tutorbuttons">
        <button disabled={at <= 0} onClick={() => setIndex((i) => i - 1)}>
          <ChevronLeft size={16} />
          Previous
        </button>
        <button
          disabled={at >= steps.length - 1}
          onClick={() => setIndex((i) => i + 1)}
        >
          Step <ChevronRight size={16} />
        </button>
        <small>
          Step {at + 1} / {steps.length}
        </small>
      </div>
      <pre>
        Line {step.line} · {source.split("\n")[step.line - 1]?.trim()}
      </pre>
      <div className="row">
        <label>
          Break at line
          <input
            type="number"
            min="1"
            value={stop}
            onChange={(e) => setStop(e.target.value)}
          />
        </label>
        <button disabled={next < 0} onClick={() => setIndex(next)}>
          Advance to line
        </button>
      </div>
      <b>Call stack</b>
      <pre>{step.stack.join(" → ")}</pre>
      <b>Local variables</b>
      <pre>
        {Object.entries(step.variables)
          .map(([n, v]) => n + " = " + (v ?? "uninitialized"))
          .join("\n") || "No local variables yet."}
      </pre>
    </details>
  );
}
