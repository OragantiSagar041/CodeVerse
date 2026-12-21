import {
  ArrowLeft,
  ArrowRight,
  Check,
  Code2,
  ExternalLink,
  Gamepad2,
  Link2,
  Play,
  Trash2,
  Youtube,
} from "lucide-react";
import React, { useEffect, useState } from "react";
import { api, Catalog, Summary, TutorialTag } from "./model";
import { youtubeEmbedUrl } from "./library";
import { ModuleDiagram } from "./diagrams";

type SubtopicDetail = {
  detail: string;
  analogy: string;
  example: string;
  visual: string;
};

type QuizQuestion = {
  question: string;
  options: string[];
  answer: number;
  explanation: string;
};

type Lesson = {
  overview: string;
  why_it_matters: string;
  analogy: string;
  subtopics: Record<string, string>;
  subtopic_details?: Record<string, SubtopicDetail>;
  quiz?: QuizQuestion[];
  code_example: string;
  breakdown: string[];
  visual: string;
};

export type SyllabusModule = {
  id: string;
  world: string;
  number: number;
  title: string;
  topics: string;
  level: number;
  level_name: string;
  level_focus: string;
  tutorial: string;
  missions: string[];
};

export type SyllabusPayload = {
  modules: SyllabusModule[];
  total_modules: number;
  planned_missions: number;
  levels: { level: number; name: string; focus: string }[];
  stages: { name: string; description: string }[];
};

const STAGE_KEYS = ["learn", "guided", "independent", "debug", "boss", "test"] as const;
const STAGE_LABELS = [
  "1. Learn",
  "2. Guided",
  "3. Independent",
  "4. Debugging",
  "5. Boss",
  "6. Skill Test",
];

function loadChecked(key: string): string[] {
  try {
    return JSON.parse(localStorage.getItem(key) || "[]");
  } catch {
    return [];
  }
}

export function ModuleView({
  moduleId,
  initialStage,
  cat,
}: {
  moduleId: string;
  initialStage?: string;
  cat: Catalog;
}) {
  const [syllabus, setSyllabus] = useState<SyllabusPayload | null>(null);
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [tags, setTags] = useState<Record<string, TutorialTag>>({});
  const [stage, setStage] = useState<number>(() => {
    const idx = STAGE_KEYS.indexOf((initialStage || "learn") as (typeof STAGE_KEYS)[number]);
    return idx >= 0 ? idx : 0;
  });
  const [showTagForm, setShowTagForm] = useState(false);
  const [draftUrl, setDraftUrl] = useState("");
  const [draftLabel, setDraftLabel] = useState("");
  const [showEmbed, setShowEmbed] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  const [doneModules, setDoneModules] = useState<string[]>(() =>
    loadChecked("cv_done_modules"),
  );
  const [checkedTopics, setCheckedTopics] = useState<string[]>(() =>
    loadChecked("cv_topics_" + moduleId),
  );
  const [selectedSubtopic, setSelectedSubtopic] = useState<string>("");
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [quizSubmitted, setQuizSubmitted] = useState(false);
  const [bestScores, setBestScores] = useState<Record<string, number>>(() => {
    try {
      return JSON.parse(localStorage.getItem("cv_quiz_scores") || "{}");
    } catch {
      return {};
    }
  });

  useEffect(() => {
    const idx = STAGE_KEYS.indexOf((initialStage || "learn") as (typeof STAGE_KEYS)[number]);
    setStage(idx >= 0 ? idx : 0);
  }, [initialStage, moduleId]);

  useEffect(() => {
    setCheckedTopics(loadChecked("cv_topics_" + moduleId));
    setShowTagForm(false);
    setShowEmbed(false);
    setMsg("");
    setErr("");
    setLesson(null);
    setSelectedSubtopic("");
    setAnswers({});
    setQuizSubmitted(false);
    void api<SyllabusModule & { lesson: Lesson }>(`/syllabus/${moduleId}`)
      .then((res) => {
        setLesson(res.lesson);
        const first = res.topics.split(",")[0]?.trim() || "";
        setSelectedSubtopic(first);
      })
      .catch(() => undefined);
  }, [moduleId]);

  useEffect(() => {
    void api<SyllabusPayload>("/syllabus")
      .then(setSyllabus)
      .catch(() => undefined);
    void api<Record<string, TutorialTag>>("/tutorials")
      .then(setTags)
      .catch(() => undefined);
  }, []);

  if (!syllabus) {
    return (
      <div className="panel">
        <p>Loading module…</p>
      </div>
    );
  }

  const modIndex = syllabus.modules.findIndex((m) => m.id === moduleId);
  const mod = syllabus.modules[modIndex];
  if (!mod) {
    return (
      <div className="panel">
        <h2>Module not found</h2>
        <p>This curriculum module could not be located.</p>
        <a className="lib-btn" href="#library">
          <ArrowLeft size={14} /> Back to Learning Library
        </a>
      </div>
    );
  }

  const w = cat.worlds.find((x) => x.id === mod.world);
  const worldMods = syllabus.modules.filter((m) => m.world === mod.world);
  const posInWorld = worldMods.findIndex((m) => m.id === mod.id);
  const prevMod = posInWorld > 0 ? worldMods[posInWorld - 1] : null;
  const nextMod =
    posInWorld >= 0 && posInWorld < worldMods.length - 1
      ? worldMods[posInWorld + 1]
      : null;

  const linkedMissions = mod.missions
    .map((id) => cat.missions.find((m) => m.id === id))
    .filter(Boolean) as Summary[];
  const topicList = mod.topics
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

  const custom = tags[mod.id];
  const ytUrl = custom?.url || mod.tutorial;
  const embed = custom ? youtubeEmbedUrl(custom.url) : null;
  const isDone = doneModules.includes(mod.id);

  const toggleTopic = (t: string) => {
    const next = checkedTopics.includes(t)
      ? checkedTopics.filter((x) => x !== t)
      : [...checkedTopics, t];
    setCheckedTopics(next);
    try {
      localStorage.setItem("cv_topics_" + mod.id, JSON.stringify(next));
    } catch {
      /* ignore */
    }
  };

  const toggleDone = () => {
    const next = isDone
      ? doneModules.filter((x) => x !== mod.id)
      : [...doneModules, mod.id];
    setDoneModules(next);
    try {
      localStorage.setItem("cv_done_modules", JSON.stringify(next));
    } catch {
      /* ignore */
    }
  };

  const saveTag = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setMsg("");
    try {
      const saved = await api<{ url: string; label: string }>(
        `/tutorials/${mod.id}`,
        "PUT",
        { url: draftUrl, label: draftLabel },
      );
      setTags((prev) => ({
        ...prev,
        [mod.id]: { url: saved.url, label: saved.label },
      }));
      setShowTagForm(false);
      setMsg("Saved! Click the YouTube button above to watch.");
    } catch (ex) {
      setErr(String((ex as Error).message));
    }
  };

  const removeTag = async () => {
    setErr("");
    setMsg("");
    try {
      await api(`/tutorials/${mod.id}`, "DELETE");
      setTags((prev) => {
        const next = { ...prev };
        delete next[mod.id];
        return next;
      });
      setShowEmbed(false);
      setMsg("Removed custom tutorial tag.");
    } catch (ex) {
      setErr(String((ex as Error).message));
    }
  };

  const worldFallbackMission = cat.missions.find((m) => m.world === mod.world);

  return (
    <>
      <a className="back" href="#library">
        <ArrowLeft size={15} /> Back to Learning Library
      </a>

      <div
        className="panel mod-hero mod-hero-art"
        style={{
          backgroundImage: `linear-gradient(90deg, rgba(13,22,30,0.96) 28%, rgba(13,22,30,0.82) 65%, rgba(13,22,30,0.55)), url(/art/${mod.world}.webp)`,
        }}
      >
        <div className="lib-card-top">
          <span
            className="lib-badge"
            style={{ borderColor: w?.color || "#b7ef84" }}
          >
            <Code2 size={12} /> {w?.language || mod.world} · Module{" "}
            {String(mod.number).padStart(2, "0")}
          </span>
          <span className="lib-tier">
            L{mod.level} · {mod.level_name} ({mod.level_focus})
          </span>
          {isDone && (
            <span className="lib-tagged">
              <Check size={12} /> Completed
            </span>
          )}
          {bestScores[mod.id] !== undefined && (
            <span className="lib-tagged">
              Test Best: {bestScores[mod.id]} / {lesson?.quiz?.length || 5}
            </span>
          )}
        </div>
        <h1>{mod.title}</h1>
        <p className="lib-desc">
          Topics covered: <b>{mod.topics}</b>
        </p>

        <div className="lib-actions" style={{ marginTop: 12 }}>
          <a
            className="lib-btn lib-btn-yt"
            href={ytUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            <Youtube size={15} />
            {custom ? custom.label : "Watch YouTube tutorial"}
            <ExternalLink size={12} />
          </a>
          {embed && (
            <button
              className="lib-btn"
              type="button"
              onClick={() => setShowEmbed((v) => !v)}
            >
              <Play size={14} /> {showEmbed ? "Hide video" : "Play inline"}
            </button>
          )}
          <button
            className="lib-btn"
            type="button"
            onClick={() => {
              setDraftUrl(custom?.url || "");
              setDraftLabel(
                custom?.label || `${w?.language || mod.world} ${mod.title}`,
              );
              setShowTagForm((v) => !v);
            }}
          >
            <Link2 size={14} /> {custom ? "Edit video tag" : "Tag YouTube video"}
          </button>
          <button
            className={"lib-btn " + (isDone ? "lib-btn-play" : "")}
            type="button"
            onClick={toggleDone}
          >
            <Check size={14} /> {isDone ? "Completed" : "Mark module complete"}
          </button>
        </div>

        {showEmbed && embed && (
          <div className="lib-embed" style={{ marginTop: 12 }}>
            <iframe
              src={embed}
              title={custom?.label || mod.title}
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowFullScreen
            />
          </div>
        )}

        {showTagForm && (
          <form
            className="lib-tag-form"
            style={{ marginTop: 12 }}
            onSubmit={(e) => void saveTag(e)}
          >
            <label className="inputlabel">
              YouTube or tutorial URL
              <input
                required
                type="url"
                value={draftUrl}
                onChange={(e) => setDraftUrl(e.target.value)}
                placeholder="https://www.youtube.com/watch?v=..."
              />
            </label>
            <label className="inputlabel">
              Button label
              <input
                value={draftLabel}
                onChange={(e) => setDraftLabel(e.target.value)}
                placeholder="e.g. Python Introduction Full Guide"
              />
            </label>
            <div className="lib-tag-buttons">
              <button className="primary" type="submit">
                Save video tag
              </button>
              <button type="button" onClick={() => setShowTagForm(false)}>
                Cancel
              </button>
              {custom && (
                <button
                  type="button"
                  className="lib-danger"
                  onClick={() => void removeTag()}
                >
                  <Trash2 size={14} /> Remove tag
                </button>
              )}
            </div>
          </form>
        )}

        {(msg || err) && (
          <p className={err ? "lib-err" : "lib-ok"} style={{ marginTop: 10 }}>
            {err || msg}
          </p>
        )}
      </div>

      <div className="tier-tabs" role="tablist" aria-label="Module stages">
        {STAGE_LABELS.map((label, idx) => (
          <button
            key={label}
            role="tab"
            aria-selected={stage === idx}
            className={"tier-tab " + (stage === idx ? "active" : "")}
            onClick={() => setStage(idx)}
          >
            {label}
          </button>
        ))}
      </div>

      <div className="panel mod-stage-panel">
        {stage === 0 && (
          <>
            <h2>Stage 1 · Learn — {mod.title}</h2>
            {lesson && (
              <div className="mod-lesson">
                <div className="mod-explain-box">
                  <h3>Deep Explanation</h3>
                  <p>{lesson.overview}</p>
                  <p className="lz-analogy">
                    <strong>Real-life analogy:</strong> {lesson.analogy}
                  </p>
                  <p className="mod-why">
                    <strong>Why developers use this:</strong>{" "}
                    {lesson.why_it_matters}
                  </p>
                </div>

                <ModuleDiagram
                  kind={lesson.visual}
                  title={mod.title}
                  color={w?.color || "#b7ef84"}
                />

                <div className="mod-code-block">
                  <h3>Code Example ({w?.language || mod.world})</h3>
                  <pre className="lib-example">{lesson.code_example}</pre>
                  {lesson.breakdown.length > 0 && (
                    <ul className="mod-bullets">
                      {lesson.breakdown.map((b) => (
                        <li key={b}>{b}</li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            )}

            <h3 style={{ marginTop: 18 }}>
              Sub-topics deep guides ({checkedTopics.length} / {topicList.length})
            </h3>
            <p className="lib-desc">
              Click any sub-topic card below to open its <b>deep explanation</b>,{" "}
              <b>visual diagram</b>, <b>analogy</b>, and <b>code example</b>:
            </p>
            <div className="mod-checklist">
              {topicList.map((t) => {
                const checked = checkedTopics.includes(t);
                const isActive = selectedSubtopic === t;
                const detail = lesson?.subtopics?.[t];
                return (
                  <div
                    key={t}
                    className={
                      "mod-check mod-check-rich " +
                      (checked ? "checked " : "") +
                      (isActive ? "active-sub" : "")
                    }
                    onClick={() => setSelectedSubtopic(t)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" || e.key === " ") {
                        e.preventDefault();
                        setSelectedSubtopic(t);
                      }
                    }}
                  >
                    <button
                      type="button"
                      className="mod-box"
                      aria-label={`Mark ${t} completed`}
                      onClick={(e) => {
                        e.stopPropagation();
                        toggleTopic(t);
                      }}
                    >
                      {checked && <Check size={13} />}
                    </button>
                    <span className="mod-check-text">
                      <b>{t}</b>
                      {detail && <small>{detail}</small>}
                      <small className="mod-read-hint">
                        {isActive ? "Viewing deep guide ↓" : "Click to read deep guide →"}
                      </small>
                    </span>
                  </div>
                );
              })}
            </div>

            {selectedSubtopic &&
              lesson?.subtopic_details?.[selectedSubtopic] && (
                <div className="mod-sub-detail">
                  <div className="mod-sub-head">
                    <div>
                      <span className="lib-badge">
                        <Code2 size={12} /> {w?.language || mod.world} Sub-topic
                      </span>
                      <h3>{selectedSubtopic}</h3>
                    </div>
                    <button
                      type="button"
                      className={
                        "lib-btn " +
                        (checkedTopics.includes(selectedSubtopic)
                          ? "lib-btn-play"
                          : "")
                      }
                      onClick={() => toggleTopic(selectedSubtopic)}
                    >
                      <Check size={14} />{" "}
                      {checkedTopics.includes(selectedSubtopic)
                        ? "Understood"
                        : "Mark understood"}
                    </button>
                  </div>

                  <p className="mod-sub-copy">
                    {lesson.subtopic_details[selectedSubtopic].detail}
                  </p>
                  <p className="lz-analogy">
                    <strong>Real-life analogy:</strong>{" "}
                    {lesson.subtopic_details[selectedSubtopic].analogy}
                  </p>

                  <ModuleDiagram
                    kind={lesson.subtopic_details[selectedSubtopic].visual}
                    title={selectedSubtopic}
                    color={w?.color || "#b7ef84"}
                  />

                  <pre className="lib-example">
                    {lesson.subtopic_details[selectedSubtopic].example}
                  </pre>

                  <div className="lib-actions">
                    <a
                      className="lib-btn lib-btn-yt"
                      href={`https://www.youtube.com/results?search_query=${encodeURIComponent(
                        `${w?.language || mod.world} ${selectedSubtopic} tutorial`,
                      )}`}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      <Youtube size={15} /> Watch YouTube tutorial for{" "}
                      {selectedSubtopic}
                      <ExternalLink size={12} />
                    </a>
                  </div>
                </div>
              )}
          </>
        )}

        {stage === 1 && (
          <>
            <h2>Stage 2 · Guided gameplay</h2>
            <p className="lib-desc">
              Apply <b>{mod.title}</b> inside a real playable game mission with
              step-by-step instructions, explanations, and hints.
            </p>
            {linkedMissions.length ? (
              <div className="lib-grid" style={{ marginTop: 12 }}>
                {linkedMissions.map((m) => (
                  <article className="lib-card" key={m.id}>
                    <div className="lib-card-top">
                      <span className="lib-tier">{m.tier || "Beginner"}</span>
                      <span className="lib-badge">{m.xp} XP</span>
                    </div>
                    <h3>{m.title}</h3>
                    <p className="lib-desc">
                      {m.explanation || m.concept}
                    </p>
                    <a
                      className="primary lz-start-btn"
                      href={"#mission/" + m.id}
                    >
                      <Gamepad2 size={15} /> Launch mission
                    </a>
                  </article>
                ))}
              </div>
            ) : (
              <div className="brief-inline-box" style={{ marginTop: 12 }}>
                <p>
                  No dedicated mission is linked to this module yet — jump into
                  the {w?.language || mod.world} Playground or practice mission
                  to try these concepts right away!
                </p>
                <div className="lib-actions">
                  {worldFallbackMission && (
                    <a
                      className="primary lz-start-btn"
                      href={"#mission/" + worldFallbackMission.id}
                    >
                      <Gamepad2 size={15} /> Open {w?.language || mod.world}{" "}
                      world
                    </a>
                  )}
                  <a className="lib-btn" href="#levelzero">
                    Review Level Zero basics
                  </a>
                </div>
              </div>
            )}
          </>
        )}

        {stage === 2 && (
          <>
            <h2>Stage 3 · Independent coding</h2>
            <p className="lib-desc">
              Try writing a small program from scratch using{" "}
              <b>{topicList.slice(0, 3).join(", ")}</b> without looking at a
              solution.
            </p>
            <div className="brief-inline-box" style={{ marginTop: 12 }}>
              <p>
                <strong>Practice challenge:</strong> Combine{" "}
                <b>{mod.title}</b> with what you learned in previous modules of{" "}
                {w?.name || mod.world}. Run your code, read the output, and
                experiment with different inputs!
              </p>
              <div className="lib-actions">
                <a
                  className="primary lz-start-btn"
                  href={
                    "#mission/" +
                    (linkedMissions[0]?.id ||
                      worldFallbackMission?.id ||
                      "python-1")
                  }
                >
                  <Code2 size={15} /> Open code editor & run
                </a>
              </div>
            </div>
          </>
        )}

        {stage === 3 && (
          <>
            <h2>Stage 4 · Debugging challenge</h2>
            <p className="lib-desc">
              Common mistakes to watch for when working with <b>{mod.title}</b>:
            </p>
            <ul className="mod-bullets">
              <li>Read the exact line number in any error message first.</li>
              <li>
                Double-check syntax symbols: quotes, brackets, colons, and
                semicolons.
              </li>
              <li>
                Print or trace intermediate values step by step to find where
                behavior changed.
              </li>
              <li>
                Test edge cases (empty inputs, zero, boundary values, and large
                numbers).
              </li>
            </ul>
            <a
              className="lib-btn lib-btn-play"
              href={
                "#mission/" +
                (linkedMissions[0]?.id ||
                  worldFallbackMission?.id ||
                  "python-1")
              }
            >
              <Gamepad2 size={14} /> Practice debugging in mission editor
            </a>
          </>
        )}

        {stage === 4 && (
          <>
            <h2>Stage 5 · Boss mission</h2>
            <p className="lib-desc">
              Build a mini-project combining every sub-topic in{" "}
              <b>{mod.title}</b> ({mod.topics}).
            </p>
            <div className="brief-inline-box" style={{ marginTop: 12 }}>
              <p>
                When you can explain each sub-topic in your own words and solve
                a problem without hints, mark this module complete!
              </p>
              <div className="lib-actions">
                <button
                  className="primary"
                  type="button"
                  onClick={toggleDone}
                >
                  <Check size={15} />{" "}
                  {isDone ? "Module completed!" : "Mark module complete"}
                </button>
                <a className="lib-btn" href="#world/" onClick={(e) => {
                  e.preventDefault();
                  location.hash = "world/" + mod.world;
                }}>
                  View {w?.language || mod.world} campaign
                </a>
                <button
                  className="lib-btn lib-btn-play"
                  type="button"
                  onClick={() => setStage(5)}
                >
                  Take Skill Test →
                </button>
              </div>
            </div>
          </>
        )}

        {stage === 5 && (
          <>
            <h2>Stage 6 · Skill Test — {mod.title}</h2>
            <p className="lib-desc">
              Test your understanding of <b>{mod.title}</b>. Score{" "}
              <b>4 / 5 (80%)</b> or higher to pass!
            </p>
            {lesson?.quiz && lesson.quiz.length > 0 ? (
              <div className="quiz-wrap">
                {quizSubmitted && (() => {
                  const score = lesson.quiz!.filter(
                    (q, i) => answers[i] === q.answer,
                  ).length;
                  const pct = Math.round((score / lesson.quiz!.length) * 100);
                  const passed = score >= Math.ceil(lesson.quiz!.length * 0.8);
                  return (
                    <div
                      className={"quiz-banner " + (passed ? "pass" : "retry")}
                      role="status"
                    >
                      <b>
                        {passed ? "Passed!" : "Keep practicing!"} Score: {score}{" "}
                        / {lesson.quiz!.length} ({pct}%)
                      </b>
                      <span>
                        {passed
                          ? "Great job! You mastered this module's key concepts."
                          : "Review the explanations below and try again anytime."}
                      </span>
                    </div>
                  );
                })()}

                {lesson.quiz.map((q, qi) => {
                  const picked = answers[qi];
                  const isCorrect = picked === q.answer;
                  return (
                    <div className="quiz-q" key={q.question}>
                      <h4>
                        Q{qi + 1}. {q.question}
                      </h4>
                      <div className="quiz-opts">
                        {q.options.map((opt, oi) => {
                          let cls = "quiz-opt";
                          if (picked === oi) cls += " selected";
                          if (quizSubmitted) {
                            if (oi === q.answer) cls += " correct";
                            else if (picked === oi && !isCorrect)
                              cls += " wrong";
                          }
                          return (
                            <button
                              key={opt}
                              type="button"
                              className={cls}
                              disabled={quizSubmitted}
                              onClick={() =>
                                setAnswers((prev) => ({ ...prev, [qi]: oi }))
                              }
                            >
                              <span className="quiz-letter">
                                {String.fromCharCode(65 + oi)}
                              </span>
                              <span>{opt}</span>
                            </button>
                          );
                        })}
                      </div>
                      {quizSubmitted && (
                        <p className={"quiz-exp " + (isCorrect ? "ok" : "bad")}>
                          {isCorrect ? "Correct! " : "Not quite. "}
                          {q.explanation}
                        </p>
                      )}
                    </div>
                  );
                })}

                <div className="lib-actions">
                  {!quizSubmitted ? (
                    <button
                      type="button"
                      className="primary"
                      disabled={
                        Object.keys(answers).length < lesson.quiz.length
                      }
                      onClick={() => {
                        const score = lesson.quiz!.filter(
                          (q, i) => answers[i] === q.answer,
                        ).length;
                        setQuizSubmitted(true);
                        const prevBest = bestScores[mod.id] ?? -1;
                        if (score > prevBest) {
                          const next = { ...bestScores, [mod.id]: score };
                          setBestScores(next);
                          try {
                            localStorage.setItem(
                              "cv_quiz_scores",
                              JSON.stringify(next),
                            );
                          } catch {
                            /* ignore */
                          }
                        }
                      }}
                    >
                      Submit Skill Test
                    </button>
                  ) : (
                    <button
                      type="button"
                      className="primary"
                      onClick={() => {
                        setAnswers({});
                        setQuizSubmitted(false);
                      }}
                    >
                      Retake Test
                    </button>
                  )}
                </div>
              </div>
            ) : (
              <p className="lib-desc">Loading quiz questions…</p>
            )}
          </>
        )}
      </div>

      <div className="mod-nav">
        {prevMod ? (
          <a className="lib-btn" href={"#module/" + prevMod.id}>
            <ArrowLeft size={14} /> Module {String(prevMod.number).padStart(2, "0")}:{" "}
            {prevMod.title}
          </a>
        ) : (
          <span />
        )}
        {nextMod && (
          <a className="lib-btn lib-btn-play" href={"#module/" + nextMod.id}>
            Module {String(nextMod.number).padStart(2, "0")}: {nextMod.title}{" "}
            <ArrowRight size={14} />
          </a>
        )}
      </div>
    </>
  );
}
