import {
  ArrowLeft,
  ArrowRight,
  Bot,
  Box,
  Building2,
  Check,
  Code2,
  Compass,
  Diamond,
  Flag,
  History,
  Lightbulb,
  Maximize2,
  Minimize2,
  Pause,
  Play,
  RadioTower,
  RotateCcw,
  Send,
  SkipForward,
  Square,
  TreePine,
  TriangleAlert,
  X,
  Zap,
  Volume2,
  VolumeX,
} from "lucide-react";
import React, { useEffect, useRef, useState } from "react";
import { Debugger } from "./debug";
import { Dialog } from "./dialog";
import { youtubeEmbedUrl } from "./library";
import { Editor } from "./editor";
import {
  api,
  Catalog,
  fmt,
  Frame,
  Mission,
  Profile,
  Result,
  tone,
} from "./model";
export function SceneView({ m, state }: { m: Mission; state: Frame["state"] }) {
  const s = m.scene;
  const crystals = s.tiles?.join("").match(/\*/g)?.length ?? 0;
  if (s.kind === "trail")
    return (
      <div className="mapfloor">
        <div
          className="tileboard"
          role="img"
          aria-label={
            "Pip at " +
            state.pos?.join(", ") +
            "; " +
            (state.inventory?.length || 0) +
            " crystals collected"
          }
          style={{
            gridTemplateColumns: "repeat(" + s.tiles![0].length + ", 1fr)",
          }}
        >
          {s.tiles!.flatMap((row, y) =>
            row.split("").map((cell, x) => {
              const here = state.pos?.[0] === x && state.pos?.[1] === y,
                collected = state.collected?.some(
                  (p) => p[0] === x && p[1] === y,
                );
              return (
                <span
                  key={x + "," + y}
                  title={x + ", " + y + " · " + (here ? "Pip" : cell)}
                  className={
                    "tile " +
                    (cell === "#" ? "wall" : "ground") +
                    (here ? " here" : "")
                  }
                >
                  {here ? (
                    <Bot className="rover" />
                  ) : cell === "#" ? (
                    <TreePine />
                  ) : cell === "G" ? (
                    <Flag className="goal" />
                  ) : cell === "*" && !collected ? (
                    <Diamond className="gem" />
                  ) : null}
                </span>
              );
            }),
          )}
        </div>
        <small>
          <Bot size={13} /> Pip <Flag size={13} /> Beacon <Diamond size={13} />{" "}
          Crystal
        </small>
        {crystals > 0 && (
          <small>
            Crystals collected · {state.inventory?.length ?? 0}/{crystals}
          </small>
        )}
      </div>
    );
  if (s.kind === "archive")
    return (
      <div className="datagrid">
        <strong>shipments</strong>
        <table>
          <thead>
            <tr>
              {s.columns?.map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {s.records?.map((r, i) => (
              <tr key={i}>
                {r.map((v, j) => (
                  <td key={j}>{v}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        {!!state.rows?.length && (
          <p>Evidence returned · {state.rows.length} rows</p>
        )}
      </div>
    );
  return (
    <div className="cellboard">
      {state.cells?.map((v, i) => {
        const Icon =
          s.kind === "kingdom"
            ? Building2
            : s.kind === "city"
              ? RadioTower
              : s.kind === "garden"
                ? Lightbulb
                : Box;
        return (
          <div
            key={i}
            className={"gamecell " + (v === s.target?.[i] ? "matched" : "")}
          >
            <small>
              {s.kind === "memory"
                ? "0x" + i.toString(16).padStart(2, "0")
                : "0" + i}
            </small>
            <Icon size={30} />
            <b>{s.kind === "garden" ? (v ? "ON" : "OFF") : v}</b>
          </div>
        );
      })}
      {state.wood !== undefined && (
        <small>Timber remaining · {state.wood}</small>
      )}
    </div>
  );
}
export function MissionRoom({
  mid,
  cat,
  me,
  refresh,
  playground,
}: {
  mid: string;
  cat: Catalog;
  me: Profile;
  refresh: () => Promise<void>;
  playground: boolean;
}) {
  const [m, setM] = useState<Mission>(),
    [code, setCode] = useState(""),
    [notice, setNotice] = useState(""),
    [saved, setSaved] = useState(""),
    [busy, setBusy] = useState(false),
    [result, setResult] = useState<Result>(),
    [frame, setFrame] = useState(0),
    [playing, setPlay] = useState(false),
    [music, setMusic] = useState(false),
    [full, setFull] = useState(false),
    [tab, setTab] = useState("Console"),
    [tutor, setTutor] = useState(""),
    [history, setHistory] = useState<{ code: string; created: number }[]>(),
    [submitted, setSubmitted] = useState(false),
    [split, setSplit] = useState(50),
    [showExample, setShowExample] = useState(false),
    [showTagForm, setShowTagForm] = useState(false),
    [showEmbed, setShowEmbed] = useState(false),
    [tagUrl, setTagUrl] = useState(""),
    [tagLabel, setTagLabel] = useState(""),
    [tagMsg, setTagMsg] = useState("");
  const active = useRef(true),
    soundtrack = useRef<HTMLAudioElement>(null),
    job = useRef(""),
    changed = useRef(false),
    queue = useRef(Promise.resolve()),
    requesting = useRef(false),
    latestCode = useRef(""),
    executed = useRef("");
  useEffect(() => {
    active.current = true;
    api<Mission>("/missions/" + mid)
      .then((v) => {
        if (active.current) {
          setM(v);
          setCode(v.draft ?? v.starter);
          latestCode.current = v.draft ?? v.starter;
        }
      })
      .catch((e) => setNotice(e.message));
    return () => {
      active.current = false;
      if (changed.current) {
        const data = latestCode.current;
        void queue.current
          .then(() => api("/missions/" + mid + "/draft", "PUT", { code: data }))
          .catch(() => {});
      }
    };
  }, [mid]);
  useEffect(() => {
    if (!m || !changed.current) return;
    setSaved("Saving…");
    const id = setTimeout(() => {
      queue.current = queue.current
        .catch(() => {})
        .then(async () => {
          await api("/missions/" + mid + "/draft", "PUT", { code });
          if (active.current && latestCode.current === code) {
            setSaved("Saved");
            changed.current = false;
          }
        })
        .catch(() => {
          if (active.current) setSaved("Save failed");
        });
    }, 550);
    return () => clearTimeout(id);
  }, [code, m, mid]);
  useEffect(() => {
    if (!playing || !result) return;
    if (frame >= result.frames.length - 1) {
      setPlay(false);
      return;
    }
    const id = setTimeout(() => setFrame((f) => f + 1), 500);
    return () => clearTimeout(id);
  }, [frame, playing, result]);
  const change = (v: string) => {
    if (v === latestCode.current) return;
    changed.current = true;
    latestCode.current = v;
    setCode(v);
    setSubmitted(false);
  };
  async function run(submit = false) {
    if (!m || requesting.current) return;
    requesting.current = true;
    executed.current = code;
    setBusy(true);
    setNotice("");
    setResult(undefined);
    setPlay(false);
    setFrame(0);
    setTab("Console");
    setSubmitted(false);
    try {
      await queue.current;
      const data = await api("/jobs", "POST", { mission: mid, code, submit });
      job.current = data.id;
      for (;;) {
        if (!active.current) return;
        const j = await api("/jobs/" + data.id);
        if (!active.current) return;
        if (j.state === "cancelled") {
          setNotice("Execution stopped.");
          break;
        }
        if (j.state === "done") {
          setResult(j.result);
          setSubmitted(submit && j.result.passed);
          const animate =
            me.preferences.motion &&
            !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
          setPlay(animate && j.result.frames.length > 1);
          if (!animate) setFrame(Math.max(0, j.result.frames.length - 1));
          if (j.result.passed) tone(me.preferences.sound);
          await refresh();
          break;
        }
        await new Promise((r) => setTimeout(r, 250));
      }
    } catch (e) {
      if (active.current) setNotice((e as Error).message);
    } finally {
      requesting.current = false;
      job.current = "";
      if (active.current) setBusy(false);
    }
  }
  async function ask(kind: string) {
    try {
      const r = await api("/tutor", "POST", { mission: mid, kind, code });
      setTutor(r.answer);
    } catch (e) {
      setNotice((e as Error).message);
    }
  }
  if (!m) return <div className="panel">{notice || "Opening mission…"}</div>;
  const w = cat.worlds.find((w) => w.id === m.world)!,
    frames = result?.frames || [],
    current = frames[frame],
    state = current?.state || m.initial,
    next = cat.missions.find((n) => n.prerequisite === mid),
    unlocked =
      !m.prerequisite || me.wins.some((n) => n.mission === m.prerequisite);
  const ext: Record<string, string> = {
    python: "py",
    javascript: "js",
    sql: "sql",
    c: "c",
    cpp: "cpp",
    java: "java",
  };
  return (
    <>
      <a className="back" href={"#world/" + w.id}>
        <ArrowLeft size={14} />
        {w.name}
      </a>
      <div className="eyebrow">
        <i />
        {playground ? "CODING PLAYGROUND" : "MISSION " + fmt(m.number)} ·{" "}
        {w.language}
      </div>
      <div className="room-title">
        <h1>{m.title}</h1>
        <span className="xp">
          <Zap size={15} />
          {m.xp} XP
        </span>
      </div>
      <div className="brief panel">
        <div className="brieficon">
          <Flag size={19} />
        </div>
        <div className="brief-body">
          <small>
            MISSION BRIEF · {m.concept.toUpperCase()}
          </small>
          <p>{m.story}</p>
          <b>{m.instructions}</b>
          <div className="brief-learn">
            <p className="brief-explanation">
              <strong>Topic explanation:</strong> {m.explanation}
            </p>
            <div className="brief-links">
              <a
                className="lib-btn lib-btn-yt"
                href={
                  m.tutorial ||
                  `https://www.youtube.com/results?search_query=${encodeURIComponent(
                    m.world + " " + m.concept + " tutorial",
                  )}`
                }
                target="_blank"
                rel="noopener noreferrer"
              >
                {m.tutorial_label || "Watch YouTube tutorial"}
              </a>
              {m.tutorial && youtubeEmbedUrl(m.tutorial) && (
                <button
                  className="lib-btn"
                  type="button"
                  onClick={() => setShowEmbed((v) => !v)}
                >
                  {showEmbed ? "Hide video" : "Play inline"}
                </button>
              )}
              <button
                className={"lib-btn " + (showExample ? "active" : "")}
                type="button"
                aria-expanded={showExample}
                onClick={() => {
                  setShowExample((v) => !v);
                  setTab("Concept");
                }}
              >
                {showExample
                  ? "Hide code example & analogy"
                  : "See code example & analogy"}
              </button>
              <button
                className={"lib-btn " + (showTagForm ? "active" : "")}
                type="button"
                aria-expanded={showTagForm}
                onClick={() => {
                  setTagMsg("");
                  setTagUrl(
                    m.tutorial && youtubeEmbedUrl(m.tutorial)
                      ? m.tutorial
                      : "",
                  );
                  setTagLabel(
                    m.tutorial_label &&
                      m.tutorial_label !== "Watch YouTube tutorial"
                      ? m.tutorial_label
                      : `${m.concept} tutorial`,
                  );
                  setShowTagForm((v) => !v);
                }}
              >
                {showTagForm ? "Close tag form" : "Tag YouTube video"}
              </button>
              <a className="lib-btn" href="#library">
                All topics in Library
              </a>
            </div>
            {showEmbed && m.tutorial && youtubeEmbedUrl(m.tutorial) && (
              <div className="lib-embed">
                <iframe
                  src={youtubeEmbedUrl(m.tutorial)!}
                  title={m.tutorial_label || m.concept}
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                  allowFullScreen
                />
              </div>
            )}
            {showExample && (
              <div className="brief-inline-box">
                <p>
                  <strong>Analogy:</strong> {m.analogy}
                </p>
                <pre className="lib-example">{m.example}</pre>
                <p>
                  <strong>Common mistake:</strong> {m.mistake}
                </p>
              </div>
            )}
            {showTagForm && (
              <form
                className="lib-tag-form"
                onSubmit={(e) => {
                  e.preventDefault();
                  setTagMsg("Saving…");
                  void api<{ url: string; label: string }>(
                    "/tutorials/" + m.id,
                    "PUT",
                    { url: tagUrl, label: tagLabel },
                  )
                    .then((saved) => {
                      setM((prev) =>
                        prev
                          ? {
                              ...prev,
                              tutorial: saved.url,
                              tutorial_label: saved.label,
                            }
                          : prev,
                      );
                      setTagMsg("Saved! Click the YouTube button above to watch.");
                      setShowTagForm(false);
                    })
                    .catch((ex: Error) => setTagMsg(ex.message));
                }}
              >
                <label className="inputlabel">
                  YouTube or tutorial URL
                  <input
                    required
                    type="url"
                    value={tagUrl}
                    onChange={(e) => setTagUrl(e.target.value)}
                    placeholder="https://www.youtube.com/watch?v=..."
                  />
                </label>
                <label className="inputlabel">
                  Button label
                  <input
                    value={tagLabel}
                    onChange={(e) => setTagLabel(e.target.value)}
                    placeholder="e.g. Python Basics Explained"
                  />
                </label>
                <div className="lib-tag-buttons">
                  <button className="primary" type="submit">
                    Save video tag
                  </button>
                  <button type="button" onClick={() => setShowTagForm(false)}>
                    Cancel
                  </button>
                </div>
              </form>
            )}
            {tagMsg && (
              <p className="lib-ok" role="status">
                {tagMsg}
              </p>
            )}
          </div>
        </div>
      </div>
      <div
        className={"missiongrid " + (full ? "editor-full" : "")}
        style={{ "--split": split + "%" } as React.CSSProperties}
      >
        <section className="sim panel">
          <div className="panelbar">
            <span>
              <Compass size={16} /> Simulation
            </span>
            <div>
              <small>{w.region}</small>
              <audio
                ref={soundtrack}
                src="/audio/field-theme.wav"
                loop
                preload="none"
                onPlay={() => setMusic(true)}
                onPause={() => setMusic(false)}
              />
              <button
                className="icon"
                aria-label={
                  music ? "Mute background music" : "Play background music"
                }
                aria-pressed={music}
                onClick={async () => {
                  const track = soundtrack.current;
                  if (!track) return;
                  if (!track.paused) {
                    track.pause();
                    return;
                  }
                  try {
                    track.volume = 0.5;
                    await track.play();
                  } catch {
                    setNotice("Audio playback is unavailable in this browser.");
                  }
                }}
              >
                {music ? <Volume2 size={16} /> : <VolumeX size={16} />}
              </button>
            </div>
          </div>
          <div
            className="simscene"
            style={{
              backgroundImage:
                "linear-gradient(#111c2288,#101820bf),url(/art/" +
                w.id +
                ".webp)",
            }}
          >
            <SceneView m={m} state={state} />
          </div>
          <div className="playbar">
            <button
              className="icon"
              aria-label="Restart replay"
              disabled={!frames.length}
              onClick={() => {
                setFrame(0);
                setPlay(false);
              }}
            >
              <RotateCcw size={15} />
            </button>
            <button
              className="icon"
              aria-label={playing ? "Pause replay" : "Play replay"}
              disabled={frames.length < 2}
              onClick={() => {
                if (frame === frames.length - 1) setFrame(0);
                setPlay(!playing);
              }}
            >
              {playing ? <Pause size={15} /> : <Play size={15} />}
            </button>
            <button
              className="icon"
              aria-label="Step forward"
              disabled={frame >= frames.length - 1}
              onClick={() => {
                setPlay(false);
                setFrame(frame + 1);
              }}
            >
              <SkipForward size={15} />
            </button>
            <span>{current?.action || "Checkpoint"}</span>
            <small>
              {frame}/{Math.max(0, frames.length - 1)}
            </small>
          </div>
        </section>
        <section className="editorpanel panel">
          <div className="panelbar">
            <span>
              <Code2 size={16} />
              {m.world === "java" ? "Main" : "mission"}.{ext[m.world]}
            </span>
            <div>
              <small>{saved}</small>
              <button
                className="icon"
                aria-label="Code history"
                onClick={async () => {
                  try {
                    setHistory(await api("/missions/" + mid + "/history"));
                  } catch (e) {
                    setNotice((e as Error).message);
                  }
                }}
              >
                <History size={15} />
              </button>
              <button
                className="icon"
                aria-label="Toggle full-screen editor"
                onClick={() => setFull(!full)}
              >
                {full ? <Minimize2 size={15} /> : <Maximize2 size={15} />}
              </button>
            </div>
          </div>
          <Editor
            lang={m.world}
            value={code}
            light={me.preferences.theme === "light"}
            change={change}
            run={() => run(false)}
          />
          <div className="editoractions">
            <button
              title="Restore starter code"
              aria-label="Restore starter code"
              className="icon"
              onClick={() => {
                if (confirm("Replace this draft with the starter code?"))
                  change(m.starter);
              }}
            >
              <RotateCcw size={16} />
            </button>
            <div />
            {busy ? (
              <button
                onClick={async () => {
                  if (job.current)
                    try {
                      await api("/jobs/" + job.current, "DELETE");
                    } catch (e) {
                      setNotice((e as Error).message);
                    }
                }}
              >
                <Square size={14} />
                Stop
              </button>
            ) : (
              <button onClick={() => run(false)}>
                <Play size={15} />
                Run
              </button>
            )}
            {!playground && (
              <button
                className="primary"
                disabled={busy || !unlocked}
                title={
                  !unlocked ? "Clear the preceding checkpoint first" : undefined
                }
                onClick={() => run(true)}
              >
                <Send size={14} />
                Submit
              </button>
            )}
          </div>
        </section>
      </div>
      <label className="splitter">
        Panel width{" "}
        <input
          type="range"
          min="32"
          max="64"
          value={split}
          onChange={(e) => setSplit(+e.target.value)}
        />
      </label>
      {notice && (
        <p className="notice" role="alert">
          {notice}
        </p>
      )}
      {playground && m.world === "python" && (
        <section className="panel">
          <h3>Command builder</h3>
          <p>
            Append a rover instruction, then run your program to see the result.
          </p>
          <div className="tutorbuttons">
            {["NORTH", "WEST", "EAST", "SOUTH", "COLLECT"].map((d) => (
              <button
                key={d}
                onClick={() =>
                  change(
                    code.trimEnd() +
                      "\n" +
                      (d === "COLLECT"
                        ? "robot.collect_crystal()"
                        : 'robot.move("' + d + '")') +
                      "\n",
                  )
                }
              >
                {d}
              </button>
            ))}
          </div>
        </section>
      )}
      {!!result?.trace?.length && (
        <Debugger steps={result.trace} source={executed.current} />
      )}
      <section className="console panel">
        <div className="tabs">
          {["Console", "Timeline", "State", "Concept", "Tutor"].map((t) => (
            <button
              key={t}
              className={t === tab ? "active" : ""}
              onClick={() => setTab(t)}
            >
              {t}
            </button>
          ))}
        </div>
        {tab === "Console" ? (
          <div aria-live="polite">
            {busy ? (
              <p>Running in an isolated worker…</p>
            ) : result ? (
              <>
                <h3 className={result.passed ? "lime" : "warn"}>
                  {result.passed ? (
                    <Check size={17} />
                  ) : (
                    <TriangleAlert size={17} />
                  )}{" "}
                  {result.passed
                    ? submitted
                      ? "Mission cleared"
                      : "Run passed"
                    : "Check your program"}
                </h3>
                <p>{result.feedback}</p>
                {result.output && <pre>{result.output}</pre>}
                {result.tests.map((t) => (
                  <small className="test" key={t.name}>
                    {t.passed ? "✓" : "×"} {t.name}
                  </small>
                ))}
                {submitted && (
                  <a
                    className="next"
                    href={next ? "#mission/" + next.id : "#world/" + w.id}
                  >
                    {next
                      ? "Next mission · " + next.title
                      : "Return to world map"}{" "}
                    <ArrowRight size={14} />
                  </a>
                )}
              </>
            ) : (
              <p>Run your program to see its output and test results.</p>
            )}
          </div>
        ) : tab === "Timeline" ? (
          <div>
            {frames.length ? (
              frames.map((f, i) => (
                <button
                  key={i}
                  className={"trace " + (i === frame ? "on" : "")}
                  onClick={() => {
                    setFrame(i);
                    setPlay(false);
                  }}
                >
                  {fmt(i)} · {f.action}
                </button>
              ))
            ) : (
              <p>Run a program to record its game actions.</p>
            )}
          </div>
        ) : tab === "State" ? (
          <pre>{JSON.stringify(state, null, 2)}</pre>
        ) : tab === "Concept" ? (
          <div>
            <h3>{m.concept}</h3>
            <p>{m.explanation}</p>
            <p>{m.analogy}</p>
            <pre>{m.example}</pre>
            <p>
              <b>Common mistake</b> · {m.mistake}
            </p>
            <div className="concept-links">
              <a
                className="lib-btn lib-btn-yt"
                href={
                  m.tutorial ||
                  `https://www.youtube.com/results?search_query=${encodeURIComponent(
                    m.world + " " + m.concept + " tutorial",
                  )}`
                }
                target="_blank"
                rel="noopener noreferrer"
              >
                {m.tutorial_label || "Watch YouTube tutorial"}
              </a>
              <a className="lib-btn" href="#library">
                Tag custom video in Library
              </a>
            </div>
          </div>
        ) : (
          <div>
            <h3>
              <Bot size={19} /> Field tutor
            </h3>
            <div className="tutorbuttons">
              {[
                ["hint", "Give me a hint"],
                ["analogy", "Use an analogy"],
                ["explain", "Explain my last run"],
                ["solution", "Show solution"],
                ["model", "Ask configured tutor"],
              ].map(([k, t]) => (
                <button key={k} onClick={() => ask(k)}>
                  {t}
                </button>
              ))}
            </div>
            {tutor && <pre aria-live="polite">{tutor}</pre>}
          </div>
        )}
      </section>
      <details className="panel">
        <summary>Mission inputs and runtime</summary>
        <p>
          {m.scene.input !== undefined
            ? "Input for this scenario: " + m.scene.input
            : "This scenario requires no input."}
        </p>
        {m.scene.target && <p>Target state · {m.scene.target.join(" | ")}</p>}
        <p>
          {cat.mode === "teaching" && ["c", "cpp", "java"].includes(m.world)
            ? "Beginner teaching interpreter · integers, output, input, branches and counted loops."
            : "Runtime · " +
              (m.world === "sql"
                ? "SQLite"
                : m.world === "python" && cat.mode === "teaching"
                  ? "Monty sandboxed Python"
                  : w.language)}
        </p>
      </details>
      {history && (
        <Dialog label="Code history" close={() => setHistory(undefined)}>
          <div className="row">
            <h2>Code history</h2>
            <button
              aria-label="Close history"
              className="icon"
              onClick={() => setHistory(undefined)}
            >
              <X />
            </button>
          </div>
          {history.length ? (
            history.map((h, i) => (
              <button
                className="history"
                key={i}
                onClick={() => {
                  change(h.code);
                  setHistory(undefined);
                }}
              >
                {new Date(h.created * 1000).toLocaleString()}
                <pre>{h.code.slice(0, 110)}</pre>
              </button>
            ))
          ) : (
            <p>Your first run will appear here.</p>
          )}
        </Dialog>
      )}
    </>
  );
}
