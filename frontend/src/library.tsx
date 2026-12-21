import {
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

const TIERS = ["All", "Beginner", "Intermediate", "Advanced", "DSA"] as const;

type SyllabusModule = {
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

type SyllabusPayload = {
  modules: SyllabusModule[];
  total_modules: number;
  planned_missions: number;
  levels: { level: number; name: string; focus: string }[];
  stages: { name: string; description: string }[];
};

export function youtubeEmbedUrl(rawUrl: string): string | null {
  try {
    const u = new URL(rawUrl);
    const host = u.hostname.replace(/^www\./, "");
    if (host === "youtu.be") {
      const id = u.pathname.slice(1).split("/")[0];
      return id ? `https://www.youtube.com/embed/${id}` : null;
    }
    if (host === "youtube.com" || host === "m.youtube.com") {
      if (u.pathname === "/watch") {
        const id = u.searchParams.get("v");
        return id ? `https://www.youtube.com/embed/${id}` : null;
      }
      if (
        u.pathname.startsWith("/shorts/") ||
        u.pathname.startsWith("/embed/")
      ) {
        const id = u.pathname.split("/")[2];
        return id ? `https://www.youtube.com/embed/${id}` : null;
      }
    }
  } catch {
    return null;
  }
  return null;
}

export function fallbackTutorial(m: Summary): string {
  if (m.tutorial) return m.tutorial;
  const q = encodeURIComponent(`${m.world} ${m.concept} tutorial`);
  return `https://www.youtube.com/results?search_query=${q}`;
}

export function LearningLibrary({ cat }: { cat: Catalog }) {
  const [view, setView] = useState<"syllabus" | "missions">("syllabus");
  const [syllabus, setSyllabus] = useState<SyllabusPayload | null>(null);
  const [term, setTerm] = useState("");
  const [lang, setLang] = useState("All");
  const [tier, setTier] = useState("All");
  const [levelFilter, setLevelFilter] = useState<number | "All">("All");
  const [tags, setTags] = useState<Record<string, TutorialTag>>({});
  const [editing, setEditing] = useState<string | null>(null);
  const [draftUrl, setDraftUrl] = useState("");
  const [draftLabel, setDraftLabel] = useState("");
  const [previewId, setPreviewId] = useState<string | null>(null);
  const [notice, setNotice] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    void api<Record<string, TutorialTag>>("/tutorials")
      .then(setTags)
      .catch(() => undefined);
    void api<SyllabusPayload>("/syllabus")
      .then(setSyllabus)
      .catch(() => undefined);
  }, []);

  const [doneModules] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem("cv_done_modules") || "[]");
    } catch {
      return [];
    }
  });
  const worldById = new Map(cat.worlds.map((w) => [w.id, w]));
  const missionById = new Map(cat.missions.map((m) => [m.id, m]));

  const filteredModules = (syllabus?.modules || []).filter((m) => {
    if (lang !== "All" && m.world !== lang) return false;
    if (levelFilter !== "All" && m.level !== levelFilter) return false;
    if (!term.trim()) return true;
    const hay = [
      m.title,
      m.topics,
      m.world,
      m.level_name,
      worldById.get(m.world)?.language || "",
    ]
      .join(" ")
      .toLowerCase();
    return hay.includes(term.toLowerCase());
  });

  const filteredMissions = cat.missions.filter((m) => {
    if (lang !== "All" && m.world !== lang) return false;
    if (tier !== "All" && (m.tier || "Beginner") !== tier) return false;
    if (!term.trim()) return true;
    const hay = [
      m.concept,
      m.title,
      m.world,
      m.tier || "",
      m.explanation || "",
      worldById.get(m.world)?.language || "",
    ]
      .join(" ")
      .toLowerCase();
    return hay.includes(term.toLowerCase());
  });

  const startEdit = (id: string, defaultTitle: string) => {
    const existing = tags[id];
    setEditing(id);
    setDraftUrl(existing?.url || "");
    setDraftLabel(existing?.label || `${defaultTitle} video tutorial`);
    setErr("");
    setNotice("");
  };

  const saveTag = async (id: string, e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setNotice("");
    try {
      const saved = await api<{ mission: string; url: string; label: string }>(
        `/tutorials/${id}`,
        "PUT",
        { url: draftUrl, label: draftLabel },
      );
      setTags((prev) => ({
        ...prev,
        [id]: { url: saved.url, label: saved.label },
      }));
      setEditing(null);
      setNotice("Tutorial link saved.");
    } catch (ex) {
      setErr(String((ex as Error).message));
    }
  };

  const removeTag = async (id: string) => {
    setErr("");
    setNotice("");
    try {
      await api(`/tutorials/${id}`, "DELETE");
      setTags((prev) => {
        const next = { ...prev };
        delete next[id];
        return next;
      });
      if (previewId === id) setPreviewId(null);
      setNotice("Removed custom tutorial tag.");
    } catch (ex) {
      setErr(String((ex as Error).message));
    }
  };

  const renderTagBlock = (
    id: string,
    title: string,
    defaultUrl: string,
    extraActions?: React.ReactNode,
  ) => {
    const custom = tags[id];
    const url = custom?.url || defaultUrl;
    const embed = custom ? youtubeEmbedUrl(custom.url) : null;
    const isPreview = previewId === id && embed;
    return (
      <>
        <div className="lib-actions">
          <a
            className="lib-btn lib-btn-yt"
            href={url}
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
              onClick={() => setPreviewId(isPreview ? null : id)}
            >
              <Play size={14} /> {isPreview ? "Hide video" : "Play inline"}
            </button>
          )}
          <button
            className="lib-btn"
            type="button"
            onClick={() =>
              editing === id ? setEditing(null) : startEdit(id, title)
            }
          >
            <Link2 size={14} />
            {custom ? "Edit tag" : "Tag tutorial"}
          </button>
          {extraActions}
        </div>
        {isPreview && (
          <div className="lib-embed">
            <iframe
              src={embed}
              title={custom?.label || title}
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowFullScreen
            />
          </div>
        )}
        {editing === id && (
          <form
            className="lib-tag-form"
            onSubmit={(e) => void saveTag(id, e)}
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
              Label
              <input
                value={draftLabel}
                onChange={(e) => setDraftLabel(e.target.value)}
                placeholder="e.g. Full Course / Topic Explained"
              />
            </label>
            <div className="lib-tag-buttons">
              <button className="primary" type="submit">
                Save tutorial tag
              </button>
              <button type="button" onClick={() => setEditing(null)}>
                Cancel
              </button>
              {custom && (
                <button
                  type="button"
                  className="lib-danger"
                  onClick={() => void removeTag(id)}
                >
                  <Trash2 size={14} /> Remove tag
                </button>
              )}
            </div>
          </form>
        )}
      </>
    );
  };

  return (
    <>
      <div className="eyebrow">COMPLETE CURRICULUM</div>
      <h1>Learning Library</h1>
      <p>
        All <b>{syllabus?.total_modules || 380} curriculum modules</b> across
        six programming worlds — every minor topic, 5 learning stages, YouTube
        tutorials, custom video tagging, and{" "}
        <b>{cat.missions.length} playable game missions</b>.
      </p>

      <div className="lib-stats">
        <div className="lib-stat">
          <b>6</b>
          <span>Languages</span>
        </div>
        <div className="lib-stat">
          <b>{syllabus?.total_modules || 380}</b>
          <span>Modules</span>
        </div>
        <div className="lib-stat">
          <b>{syllabus?.planned_missions?.toLocaleString() || "1,900"}</b>
          <span>Planned stages</span>
        </div>
        <div className="lib-stat">
          <b>{cat.missions.length}</b>
          <span>Playable missions</span>
        </div>
        <div className="lib-stat">
          <b>5</b>
          <span>Difficulty levels</span>
        </div>
      </div>

      <div className="panel lib-controls">
        <div className="tier-tabs" role="tablist" aria-label="Library view">
          <button
            role="tab"
            aria-selected={view === "syllabus"}
            className={"tier-tab " + (view === "syllabus" ? "active" : "")}
            onClick={() => setView("syllabus")}
          >
            Full 380-Module Curriculum{" "}
            <span>{syllabus?.total_modules || 380}</span>
          </button>
          <button
            role="tab"
            aria-selected={view === "missions"}
            className={"tier-tab " + (view === "missions" ? "active" : "")}
            onClick={() => setView("missions")}
          >
            Playable Game Missions <span>{cat.missions.length}</span>
          </button>
        </div>

        <label className="inputlabel">
          Search modules, minor topics & descriptions
          <input
            value={term}
            onChange={(e) => setTerm(e.target.value)}
            placeholder="Try async, pointers, templates, Spring Boot, Event loop, CTE, window..."
          />
        </label>

        <div className="tier-tabs" role="tablist" aria-label="Filter by language">
          <button
            role="tab"
            aria-selected={lang === "All"}
            className={"tier-tab " + (lang === "All" ? "active" : "")}
            onClick={() => setLang("All")}
          >
            All languages{" "}
            <span>
              {view === "syllabus"
                ? syllabus?.total_modules || 380
                : cat.missions.length}
            </span>
          </button>
          {cat.worlds.map((w) => {
            const count =
              view === "syllabus"
                ? (syllabus?.modules || []).filter((m) => m.world === w.id)
                    .length
                : cat.missions.filter((m) => m.world === w.id).length;
            return (
              <button
                key={w.id}
                role="tab"
                aria-selected={lang === w.id}
                className={"tier-tab " + (lang === w.id ? "active" : "")}
                onClick={() => setLang(w.id)}
              >
                {w.language} <span>{count}</span>
              </button>
            );
          })}
        </div>

        {view === "syllabus" ? (
          <div className="tier-tabs" role="tablist" aria-label="Filter by level">
            <button
              role="tab"
              aria-selected={levelFilter === "All"}
              className={"tier-tab " + (levelFilter === "All" ? "active" : "")}
              onClick={() => setLevelFilter("All")}
            >
              All levels
            </button>
            {(syllabus?.levels || []).map((lv) => (
              <button
                key={lv.level}
                role="tab"
                aria-selected={levelFilter === lv.level}
                className={
                  "tier-tab " + (levelFilter === lv.level ? "active" : "")
                }
                onClick={() => setLevelFilter(lv.level)}
                title={lv.focus}
              >
                L{lv.level} · {lv.name}
              </button>
            ))}
          </div>
        ) : (
          <div className="tier-tabs" role="tablist" aria-label="Filter by tier">
            {TIERS.map((t) => (
              <button
                key={t}
                role="tab"
                aria-selected={tier === t}
                className={"tier-tab " + (tier === t ? "active" : "")}
                onClick={() => setTier(t)}
              >
                {t}
              </button>
            ))}
          </div>
        )}

        {(notice || err) && (
          <p className={err ? "lib-err" : "lib-ok"} role="status">
            {err || notice}
          </p>
        )}
      </div>

      {view === "syllabus" ? (
        <>
          <p className="lib-count">
            Showing <b>{filteredModules.length}</b> module
            {filteredModules.length === 1 ? "" : "s"}
            {Object.keys(tags).length > 0 && (
              <> · {Object.keys(tags).length} tagged tutorial(s)</>
            )}
          </p>
          <div className="lib-grid">
            {filteredModules.map((mod) => {
              const w = worldById.get(mod.world);
              const custom = tags[mod.id];
              const linked = mod.missions
                .map((mid) => missionById.get(mid))
                .filter(Boolean) as Summary[];
              return (
                <article className="lib-card" key={mod.id}>
                  <div className="lib-card-top">
                    <span
                      className="lib-badge"
                      style={{ borderColor: w?.color || "#b7ef84" }}
                    >
                      <Code2 size={12} /> {w?.language || mod.world} ·{" "}
                      {String(mod.number).padStart(2, "0")}
                    </span>
                    <span className="lib-tier">
                      L{mod.level} · {mod.level_name}
                    </span>
                    {doneModules.includes(mod.id) && (
                      <span className="lib-tagged">
                        <Check size={12} /> Done
                      </span>
                    )}
                    {custom && (
                      <span className="lib-tagged">
                        <Check size={12} /> Tagged
                      </span>
                    )}
                  </div>
                  <h3>
                    <a className="lib-title-link" href={"#module/" + mod.id}>
                      {mod.title}
                    </a>
                  </h3>
                  <p className="lib-desc">{mod.topics}</p>
                  <div className="lib-stages" aria-label="Five learning stages">
                    {(syllabus?.stages || []).map((st, idx) => {
                      const stageKeys = [
                        "learn",
                        "guided",
                        "independent",
                        "debug",
                        "boss",
                      ];
                      return (
                        <a
                          key={st.name}
                          href={`#module/${mod.id}/${stageKeys[idx] || "learn"}`}
                          className={
                            "lib-stage lib-stage-link " +
                            (idx === 0 || linked.length ? "ready" : "")
                          }
                          title={`Open ${st.name}: ${st.description}`}
                        >
                          {idx + 1}. {st.name.split(" ")[0]}
                        </a>
                      );
                    })}
                  </div>
                  {renderTagBlock(
                    mod.id,
                    `${w?.language || mod.world} ${mod.title}`,
                    mod.tutorial,
                    <>
                      <a
                        className="lib-btn lib-btn-play"
                        href={"#module/" + mod.id}
                      >
                        Open module
                      </a>
                      {linked.map((m) => (
                        <a
                          key={m.id}
                          className="lib-btn lib-btn-play"
                          href={"#mission/" + m.id}
                          title={`Play mission: ${m.title}`}
                        >
                          <Gamepad2 size={13} /> {m.title}
                        </a>
                      ))}
                    </>,
                  )}
                </article>
              );
            })}
          </div>
          {!filteredModules.length && (
            <div className="panel">
              <h3>No matching modules</h3>
              <p>Try clearing the search box or switching language/level filters.</p>
              <button
                onClick={() => {
                  setTerm("");
                  setLang("All");
                  setLevelFilter("All");
                }}
              >
                Reset filters
              </button>
            </div>
          )}
        </>
      ) : (
        <>
          <p className="lib-count">
            Showing <b>{filteredMissions.length}</b> playable mission
            {filteredMissions.length === 1 ? "" : "s"}
          </p>
          <div className="lib-grid">
            {filteredMissions.map((m) => {
              const w = worldById.get(m.world);
              const custom = tags[m.id];
              return (
                <article className="lib-card" key={m.id}>
                  <div className="lib-card-top">
                    <span
                      className="lib-badge"
                      style={{ borderColor: w?.color || "#b7ef84" }}
                    >
                      <Code2 size={12} /> {w?.language || m.world}
                    </span>
                    <span className="lib-tier">{m.tier || "Beginner"}</span>
                    {custom && (
                      <span className="lib-tagged">
                        <Check size={12} /> Tagged
                      </span>
                    )}
                  </div>
                  <h3>{m.concept}</h3>
                  <div className="lib-mission-name">Mission: {m.title}</div>
                  <p className="lib-desc">
                    {m.explanation ||
                      "Practice this concept in an interactive mission."}
                  </p>
                  {m.example && <pre className="lib-example">{m.example}</pre>}
                  {renderTagBlock(
                    m.id,
                    m.concept,
                    fallbackTutorial(m),
                    <a className="lib-btn lib-btn-play" href={"#mission/" + m.id}>
                      Play mission
                    </a>,
                  )}
                </article>
              );
            })}
          </div>
        </>
      )}
    </>
  );
}
