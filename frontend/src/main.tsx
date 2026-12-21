import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  Boxes,
  Check,
  ChevronLeft,
  ChevronRight,
  ChevronsUpDown,
  CircleHelp,
  Code2,
  Compass,
  Flag,
  Gamepad2,
  Globe2,
  Layers3,
  Map,
  Menu,
  Orbit,
  Search,
  Settings2,
  SlidersHorizontal,
  Target,
  Trophy,
  X,
  Zap,
} from "lucide-react";
import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api, Catalog, fmt, go, level, Profile, Summary, World } from "./model";
import { Account, Studio } from "./panels";
import { PracticeArena } from "./practice";
import { LearningLibrary } from "./library";
import { LevelZero } from "./levelzero";
import { ModuleView } from "./moduleview";
import { Dialog } from "./dialog";
import "./style.css";
const MissionRoom = React.lazy(() =>
  import("./mission").then((m) => ({ default: m.MissionRoom })),
);

const navigation = [
  {
    title: "Explore",
    items: [
      ["levelzero", "Level Zero", Compass],
      ["atlas", "World Atlas", Globe2],
      ["journal", "Mission Log", Flag],
      ["practice", "Practice Arena", Target],
    ],
  },
  {
    title: "Field guide",
    items: [
      ["library", "Learning Library", BookOpen],
      ["achievements", "Achievements", Trophy],
      ["progress", "My Progress", Activity],
    ],
  },
] as const;
const getRoute = () => location.hash.slice(1).split("/");
function Brand() {
  return (
    <a href="#atlas" className="brand">
      <img src="/mark.svg" alt="" />
      <span>
        Code<span>Verse</span>
      </span>
    </a>
  );
}
function App() {
  const [route, setRoute] = useState(getRoute),
    [catalog, setCat] = useState<Catalog>(),
    [me, setMe] = useState<Profile>(),
    [error, setError] = useState(""),
    [drawer, setDrawer] = useState(false),
    [search, setSearch] = useState(false),
    [query, setQuery] = useState("");
  const refresh = async () => {
    setMe(await api<Profile>("/me"));
  };
  const load = async () => {
    setError("");
    try {
      await api("/session", "POST");
      const [cat, p] = await Promise.all([
        api<Catalog>("/catalog"),
        api<Profile>("/me"),
      ]);
      setCat(cat);
      setMe(p);
    } catch (e) {
      setError(String((e as Error).message));
    }
  };
  useEffect(() => {
    void load();
    const hash = () => {
      setRoute(getRoute());
      setDrawer(false);
      setSearch(false);
      window.scrollTo(0, 0);
    };
    const keys = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearch((s) => !s);
      }
      if (e.key === "Escape") {
        setSearch(false);
        setDrawer(false);
      }
    };
    window.addEventListener("hashchange", hash);
    window.addEventListener("keydown", keys);
    return () => {
      window.removeEventListener("hashchange", hash);
      window.removeEventListener("keydown", keys);
    };
  }, []);
  useEffect(() => {
    document.documentElement.dataset.theme = me?.preferences.theme || "dark";
    document.documentElement.dataset.motion =
      me?.preferences.motion === false ? "off" : "on";
  }, [me]);
  let [page, id, sub] = route;
  page = page || "atlas";
  const active = page === "world" || page === "mission" ? "atlas" : page;
  if (!catalog || !me)
    return (
      <main className="loading">
        <Brand />
        {error ? (
          <>
            <p role="alert">{error}</p>
            <button onClick={load}>Retry connection</button>
          </>
        ) : (
          <>
            <div className="loadingline" />
            <p>Opening expedition console…</p>
          </>
        )}
      </main>
    );
  const selectedWorld =
    catalog.worlds.find((w) => w.id === id) || catalog.worlds[0];
  const title =
    navigation.flatMap((x) => [...x.items]).find((i) => i[0] === active)?.[1] ||
    (
      {
        settings: "Settings",
        help: "Help Center",
        studio: "Level Studio",
        profile: "Player Profile",
        playground: "Playground",
      } as Record<string, string>
    )[page] ||
    "World Atlas";
  const done = new Set(me.wins.map((w) => w.mission));
  const closeSearch = () => {
    setSearch(false);
    setQuery("");
  };
  return (
    <div className="shell">
      {drawer && (
        <button
          className="scrim"
          aria-label="Close navigation"
          onClick={() => setDrawer(false)}
        />
      )}
      <aside className={"sidebar " + (drawer ? "open" : "")}>
        <Brand />
        <div className="sidenav">
          {navigation.map((group) => (
            <div key={group.title}>
              <p className="navlabel">{group.title}</p>
              {group.items.map(([key, text, Icon]) => (
                <a
                  key={key}
                  aria-current={active === key ? "page" : undefined}
                  href={"#" + key}
                  className={active === key ? "selected" : ""}
                >
                  <Icon size={18} />
                  {text}
                  {active === key && <i />}
                </a>
              ))}
            </div>
          ))}
        </div>
        <div className="sidefoot">
          {me.admin && (
            <a href="#studio">
              <Boxes size={17} />
              Level Studio
            </a>
          )}
          <a href="#settings">
            <Settings2 size={17} />
            Settings
          </a>
          <a href="#help">
            <CircleHelp size={17} />
            Help Center
          </a>
          <a className="player" href="#profile">
            <span className="avatar">
              <Gamepad2 size={21} />
            </span>
            <span>
              <b>{me.nickname}</b>
              <small>Level {level(me.xp)} explorer</small>
            </span>
            <ChevronsUpDown size={15} />
          </a>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div>
            <button
              className="mobile icon"
              aria-label="Menu"
              onClick={() => setDrawer(true)}
            >
              <Menu />
            </button>
            <Compass size={16} />
            <span>Workspace</span>
            <ChevronRight size={14} />
            <b>{title}</b>
          </div>
          <div>
            <button
              className="searchbtn"
              onClick={() => setSearch(true)}
              aria-keyshortcuts="Control+K Meta+K"
              title="Search worlds and missions"
            >
              <Search size={16} />
              <span>Search</span>
              <kbd aria-hidden="true">Ctrl K</kbd>
            </button>
            <span className="xp">
              <Zap size={15} fill="currentColor" />
              {me.xp} XP
            </span>
            <a
              href="#profile"
              className="topavatar"
              aria-label="Open player profile"
            >
              <Gamepad2 size={18} />
            </a>
          </div>
        </header>
        <main
          className={
            "content " +
            (page === "mission" || page === "playground"
              ? "mission-content"
              : "")
          }
        >
          <React.Suspense
            fallback={
              <div className="panel" role="status">
                Opening the editor…
              </div>
            }
          >
            {page === "atlas" ? (
              <Atlas cat={catalog} me={me} />
            ) : page === "world" ? (
              <WorldMap
                world={selectedWorld}
                missions={catalog.missions.filter(
                  (m) => m.world === selectedWorld.id,
                )}
                done={done}
              />
            ) : page === "mission" || page === "playground" ? (
              <MissionRoom
                key={id || "python-1"}
                mid={id || "python-1"}
                cat={catalog}
                me={me}
                refresh={refresh}
                playground={page === "playground"}
              />
            ) : page === "settings" || page === "profile" ? (
              <Account
                key={me.id}
                me={me}
                cat={catalog}
                refresh={load}
                profile={page === "profile"}
              />
            ) : page === "levelzero" ? (
              <LevelZero />
            ) : page === "module" && id ? (
              <ModuleView moduleId={id} initialStage={sub} cat={catalog} />
            ) : page === "studio" && me.admin ? (
              <Studio cat={catalog} reload={load} />
            ) : (
              <Field page={page} cat={catalog} me={me} />
            )}
          </React.Suspense>
        </main>
      </div>
      {search && (
        <Dialog label="Search missions" close={closeSearch}>
          <div className="row">
            <Search />
            <input
              autoFocus
              placeholder="Search worlds, missions or concepts"
              aria-label="Search worlds, missions or concepts"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
            <button
              className="icon"
              onClick={closeSearch}
              aria-label="Close search"
            >
              <X />
            </button>
          </div>
          <div className="results">
            {catalog.missions
              .filter((m) =>
                (m.world + " " + m.title + " " + m.concept)
                  .toLowerCase()
                  .includes(query.toLowerCase()),
              )
              .slice(0, 12)
              .map((m) => (
                <a key={m.id} href={"#mission/" + m.id} onClick={closeSearch}>
                  <span>
                    <b>{m.title}</b>
                    <small>
                      {m.world} · {m.concept}
                    </small>
                  </span>
                  <ChevronRight size={16} />
                </a>
              ))}
            {!catalog.missions.some((m) =>
              (m.world + " " + m.title + " " + m.concept)
                .toLowerCase()
                .includes(query.toLowerCase()),
            ) && <p>No matching missions.</p>}
          </div>
        </Dialog>
      )}
    </div>
  );
}

function Atlas({ cat, me }: { cat: Catalog; me: Profile }) {
  const [filter, setFilter] = useState("all"),
    [sort, setSort] = useState(false);
  const done = new Set(me.wins.map((w) => w.mission)),
    w = cat.worlds.find((w) => w.id === me.preferences.world) || cat.worlds[0],
    worldM = cat.missions.filter((m) => m.world === w.id),
    next = worldM.find((m) => !done.has(m.id)) || worldM[0];
  const worlds = cat.worlds.filter(
    (w) =>
      filter === "all" ||
      cat.missions.some((m) => m.world === w.id && done.has(m.id)),
  );
  if (sort) worlds.sort((a, b) => a.language.localeCompare(b.language));
  return (
    <>
      <div className="atlas-title">
        <div className="eyebrow">
          <i /> EXPEDITION CONSOLE
        </div>
        <h1>
          World Atlas<span>.</span>
        </h1>
        <p>Choose a world. Write real code. Shape what happens next.</p>
      </div>
      {!me.preferences.email && (
        <div className="panel" style={{ marginBottom: 14 }}>
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 10,
            }}
          >
            <div>
              <b>Get daily mission reminders via Brevo</b>
              <div style={{ fontSize: 13, opacity: 0.8 }}>
                Add your email in your profile so we remind you whenever a
                mission is incomplete.
              </div>
            </div>
            <a className="primary lz-start-btn" href="#profile">
              Add email in Profile <ArrowRight size={15} />
            </a>
          </div>
        </div>
      )}
      <section
        className="hero"
        style={
          { "--cover": "url(/art/" + w.id + ".webp)" } as React.CSSProperties
        }
      >
        <div className="hero-art" />
        <div className="hero-shade" />
        <div className="hero-copy">
          <span className="hero-label">
            <Orbit size={15} /> FEATURED WORLD
          </span>
          <h2>{w.name}</h2>
          <p>{w.description}</p>
          <button className="primary" onClick={() => go("mission/" + next.id)}>
            <Gamepad2 size={18} />
            {done.size ? "Continue expedition" : "Launch expedition"}
            <ArrowRight size={16} />
          </button>
        </div>
        <span className="hero-coord">
          {w.region.toUpperCase()} <span>◆</span>
        </span>
      </section>
      <div className="sectionheading">
        <div>
          <div className="eyebrow muted">
            <Layers3 size={13} /> LANGUAGE CAMPAIGNS
          </div>
          <h2>
            Explore worlds{" "}
            <span className="count">{fmt(cat.worlds.length)}</span>
          </h2>
        </div>
        <div className="filters">
          <select
            aria-label="Filter worlds"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="all">All worlds</option>
            <option value="played">With progress</option>
          </select>
          <button
            className={"icon bordered " + (sort ? "on" : "")}
            title="Sort worlds alphabetically"
            aria-label="Sort worlds alphabetically"
            aria-pressed={sort}
            onClick={() => setSort(!sort)}
          >
            <SlidersHorizontal size={16} />
          </button>
        </div>
      </div>
      <div className="cards">
        {worlds.map((world) => (
          <WorldCard key={world.id} world={world} cat={cat} done={done} />
        ))}
      </div>
      {!worlds.length && (
        <div className="panel">
          <h3>Your expedition starts here</h3>
          <p>Complete a mission to see its world in this view.</p>
          <button onClick={() => setFilter("all")}>Browse all worlds</button>
        </div>
      )}
    </>
  );
}
function WorldCard({
  world: w,
  cat,
  done,
}: {
  world: World;
  cat: Catalog;
  done: Set<string>;
}) {
  const ms = cat.missions.filter((m) => m.world === w.id),
    n = ms.filter((m) => done.has(m.id)).length;
  return (
    <a
      className="worldcard"
      href={"#world/" + w.id}
      style={{ "--wc": w.color } as React.CSSProperties}
    >
      <div
        className="card-art"
        style={{ backgroundImage: "url(/art/" + w.id + ".webp)" }}
      >
        <span className="world-number">
          WORLD {fmt(cat.worlds.indexOf(w) + 1)}
        </span>
        <span className="card-enter">
          <ArrowUpRight size={15} />
        </span>
      </div>
      <div className="card-body">
        <span className="language">
          <Code2 size={13} />
          {w.language}
        </span>
        <h3>{w.name}</h3>
        <div className="card-meta">
          <span>
            <Flag size={13} />
            {ms.length} missions
          </span>
          <span>
            {n}/{ms.length} cleared
          </span>
        </div>
        <div className="progressline">
          <i style={{ width: (100 * n) / ms.length + "%" }} />
        </div>
      </div>
    </a>
  );
}
const TIERS = ["Beginner", "Intermediate", "Advanced", "DSA"] as const;
const TIER_LABELS: Record<string, string> = {
  Beginner: "Beginner expedition",
  Intermediate: "Intermediate systems",
  Advanced: "Advanced techniques",
  DSA: "Data structures & algorithms",
};
function WorldMap({
  world: w,
  missions,
  done,
}: {
  world: World;
  missions: Summary[];
  done: Set<string>;
}) {
  const [tierFilter, setTierFilter] = useState<string>("All");
  const availableTiers = TIERS.filter((t) =>
    missions.some((m) => (m.tier || "Beginner") === t),
  );
  const shownTiers =
    tierFilter === "All"
      ? availableTiers
      : availableTiers.filter((t) => t === tierFilter);
  return (
    <>
      <a className="back" href="#atlas">
        <ChevronLeft size={15} /> World Atlas
      </a>
      <section
        className="world-banner"
        style={{
          backgroundImage:
            "linear-gradient(90deg,#101a22 5%,#101a22da 45%,transparent),url(/art/" +
            w.id +
            ".webp)",
        }}
      >
        <div className="eyebrow">
          <Map size={15} />
          {w.region}
        </div>
        <h1>{w.name}</h1>
        <p>{w.description}</p>
        <span className="badge">{w.language} campaign</span>
      </section>
      <div className="sectionheading">
        <div>
          <div className="eyebrow muted">CAMPAIGN MAP</div>
          <h2>Beginner to DSA</h2>
        </div>
        <span>
          {missions.filter((m) => done.has(m.id)).length} / {missions.length}{" "}
          cleared
        </span>
      </div>
      <div className="tier-tabs" role="tablist" aria-label="Filter by tier">
        {["All", ...availableTiers].map((t) => {
          const count =
            t === "All"
              ? missions.length
              : missions.filter((m) => (m.tier || "Beginner") === t).length;
          return (
            <button
              key={t}
              role="tab"
              aria-selected={tierFilter === t}
              className={"tier-tab " + (tierFilter === t ? "active" : "")}
              onClick={() => setTierFilter(t)}
            >
              {t} <span>{count}</span>
            </button>
          );
        })}
      </div>
      {shownTiers.map((tier) => {
        const group = missions.filter((m) => (m.tier || "Beginner") === tier);
        const cleared = group.filter((m) => done.has(m.id)).length;
        return (
          <section key={tier} className="tier-group">
            <div className="tier-heading">
              <h3>{TIER_LABELS[tier] || tier}</h3>
              <span>
                {cleared} / {group.length} cleared
              </span>
            </div>
            <div className="pathlist">
              {group.map((m) => (
                <a className="pathrow" key={m.id} href={"#mission/" + m.id}>
                  <span
                    className={"node " + (done.has(m.id) ? "complete" : "")}
                  >
                    {done.has(m.id) ? <Check size={17} /> : fmt(m.number)}
                  </span>
                  <span>
                    <small>{m.concept}</small>
                    <b>{m.title}</b>
                  </span>
                  <span className="pathstatus">
                    {done.has(m.id)
                      ? "Completed"
                      : !m.prerequisite || done.has(m.prerequisite)
                        ? "Available"
                        : "Practice available"}
                  </span>
                  <span className="xp">{m.xp} XP</span>
                  <ChevronRight size={17} />
                </a>
              ))}
            </div>
          </section>
        );
      })}
    </>
  );
}

function Field({ page, cat, me }: { page: string; cat: Catalog; me: Profile }) {
  const won = new Set(me.wins.map((w) => w.mission));
  const mission = (id: string) => cat.missions.find((m) => m.id === id);
  if (page === "help")
    return (
      <>
        <div className="eyebrow">FIELD GUIDE</div>
        <h1>Help Center</h1>
        <div className="panel prose">
          <h3>How do I play?</h3>
          <p>
            Open a world and choose a mission. Read its objective, edit the
            program and choose Run. Watch each output line change the
            simulation. Submit a successful solution to earn XP and unlock the
            next checkpoint.
          </p>
          <h3>Where is my progress?</h3>
          <p>
            Your private session saves code and rewards on this server. Register
            in Player Profile to return from another browser. Keep your recovery
            code somewhere private.
          </p>
          <h3>Which runtimes are available?</h3>
          <p>
            {cat.mode === "native"
              ? "The worker is configured for isolated native compilation."
              : "Local teaching mode uses a sandboxed Python subset, QuickJS, SQLite and bounded beginner subsets of C, C++ and Java. The native worker supports full compilers on a configured Linux host."}
          </p>
          <h3>Editor shortcuts</h3>
          <p>
            Ctrl + Enter runs your program. Ctrl + F searches the editor. Use
            Tab to navigate the workspace and the replay controls to inspect
            game actions.
          </p>
          <a href="#playground/python-1">Open the coding playground →</a>
        </div>
      </>
    );
  if (page === "journal")
    return (
      <>
        <div className="eyebrow">EXPEDITION RECORD</div>
        <h1>Mission Log</h1>
        <p>Your latest runs and submissions.</p>
        <div className="panel">
          {me.recent.length ? (
            me.recent.map((r, i) => (
              <a className="listrow" key={i} href={"#mission/" + r.mission}>
                <Flag size={18} />
                <span>
                  <b>{mission(r.mission)?.title || r.mission}</b>
                  <small>
                    {new Date(r.created * 1000).toLocaleString()} ·{" "}
                    {r.submit ? "Submission" : "Practice run"}
                  </small>
                </span>
                <span>
                  {r.state === "done"
                    ? r.passed
                      ? "Passed"
                      : "Try again"
                    : r.state}
                </span>
              </a>
            ))
          ) : (
            <>
              <h3>No runs yet</h3>
              <p>Run your first program to start your field record.</p>
              <a className="primary" href="#mission/python-1">
                Start first transmission <ArrowRight size={16} />
              </a>
            </>
          )}
        </div>
      </>
    );
  if (page === "achievements" || page === "progress") {
    const badges = [
      ["First transmission", "Complete your first mission.", won.size >= 1],
      [
        "World traveler",
        "Complete missions in three worlds.",
        new Set(me.wins.map((w) => mission(w.mission)?.world)).size >= 3,
      ],
      [
        "Field specialist",
        "Complete a beginner campaign.",
        cat.worlds.some((w) =>
          cat.missions
            .filter((m) => m.world === w.id)
            .every((m) => won.has(m.id)),
        ),
      ],
    ];
    return (
      <>
        <div className="eyebrow">EXPLORER RECORD</div>
        <h1>{page === "progress" ? "My Progress" : "Achievements"}</h1>
        <div className="statgrid">
          {[
            [me.xp, "Experience"],
            [won.size, "Missions cleared"],
            [me.attempts, "Submissions"],
          ].map(([n, l]) => (
            <div className="panel" key={l}>
              <strong>{n}</strong>
              <small>{l}</small>
            </div>
          ))}
        </div>
        {page === "achievements" ? (
          <div className="panel">
            {badges.map(([n, d, yes]) => (
              <div className="listrow" key={String(n)}>
                <Trophy className={yes ? "lime" : ""} />
                <span>
                  <b>{n}</b>
                  <small>{d}</small>
                </span>
                <span>{yes ? "Earned" : "Locked"}</span>
              </div>
            ))}
          </div>
        ) : (
          <div className="panel">
            {cat.worlds.map((w) => (
              <a key={w.id} className="listrow" href={"#world/" + w.id}>
                <Map size={20} />
                <span>
                  <b>{w.name}</b>
                  <small>{w.language} skill path</small>
                </span>
                <b>
                  {
                    cat.missions.filter(
                      (m) => m.world === w.id && won.has(m.id),
                    ).length
                  }{" "}
                  / {cat.missions.filter((m) => m.world === w.id).length}
                </b>
              </a>
            ))}
          </div>
        )}
      </>
    );
  }
  if (page === "practice") return <PracticeArena cat={cat} me={me} />;
  return <LearningLibrary cat={cat} />;
}
createRoot(document.getElementById("root")!).render(<App />);
