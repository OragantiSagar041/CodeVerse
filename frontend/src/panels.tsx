import { Award, Gamepad2, Plus, Save, Shield, Trash2 } from "lucide-react";
import React, { useEffect, useState } from "react";
import { api, Catalog, level, Pref, Profile } from "./model";
export function Account({
  me,
  cat,
  refresh,
  profile,
}: {
  me: Profile;
  cat: Catalog;
  refresh: () => Promise<void>;
  profile: boolean;
}) {
  const [pref, setPref] = useState({ ...me.preferences }),
    [nickname, setNick] = useState(me.nickname),
    [mode, setMode] = useState("register"),
    [handle, setHandle] = useState(""),
    [password, setPass] = useState(""),
    [recovery, setRecovery] = useState(""),
    [newKey, setNewKey] = useState(""),
    [msg, setMsg] = useState(""),
    [mailMsg, setMailMsg] = useState(""),
    [mailPreview, setMailPreview] = useState<{
      to: string;
      subject: string;
      text: string;
    } | null>(null);
  const completed = cat.worlds.filter((w) => {
    const ms = cat.missions.filter((m) => m.world === w.id);
    return (
      ms.length && ms.every((m) => me.wins.some((x) => x.mission === m.id))
    );
  });
  async function save(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api("/preferences", "PUT", {
        nickname,
        theme: pref.theme,
        motion: pref.motion,
        sound: pref.sound,
        world: pref.world,
        email: pref.email || "",
        reminders_enabled: pref.reminders_enabled ?? true,
        reminder_time: pref.reminder_time || "09:00",
      });
      await refresh();
      setMsg("Explorer profile and email reminder settings saved.");
    } catch (e) {
      setMsg((e as Error).message);
    }
  }
  async function sendTestMail() {
    setMailMsg("Sending reminder preview…");
    setMailPreview(null);
    try {
      const r = await api<{
        sent: boolean;
        configured: boolean;
        message: string;
        preview?: { to: string; subject: string; text: string };
      }>("/reminders/test", "POST");
      setMailMsg(r.message);
      if (r.preview) setMailPreview(r.preview);
    } catch (e) {
      setMailMsg((e as Error).message);
    }
  }
  async function auth(e: React.FormEvent) {
    e.preventDefault();
    try {
      const r = await api("/" + mode, "POST", {
        handle,
        password,
        ...(mode === "reset" ? { recovery } : {}),
      });
      setNewKey(r.recovery || "");
      setPass("");
      setMsg(
        mode === "reset"
          ? "Password updated. Use the new password to sign in."
          : "Explorer account ready.",
      );
      await refresh();
    } catch (e) {
      setMsg((e as Error).message);
    }
  }
  return (
    <>
      <div className="eyebrow">EXPLORER CONSOLE</div>
      <h1>{profile ? "Player Profile" : "Settings"}</h1>
      <div className="accountgrid">
        <section className="panel">
          <div className="row">
            <span className="avatar">
              <Gamepad2 />
            </span>
            <div>
              <h3>{me.nickname}</h3>
              <small>
                Level {level(me.xp)} · {me.xp} XP
              </small>
            </div>
          </div>
          <form onSubmit={save}>
            <label>
              Display name
              <input
                required
                maxLength={32}
                value={nickname}
                onChange={(e) => setNick(e.target.value)}
              />
            </label>
            <label>
              Email for daily mission reminders
              <input
                type="email"
                placeholder="you@example.com"
                value={pref.email || ""}
                onChange={(e) => setPref({ ...pref, email: e.target.value })}
              />
            </label>
            <label className="check">
              <input
                type="checkbox"
                checked={pref.reminders_enabled ?? true}
                onChange={(e) =>
                  setPref({ ...pref, reminders_enabled: e.target.checked })
                }
              />
              Send daily Brevo email when missions are incomplete
            </label>
            <label>
              Daily reminder time (24h)
              <input
                type="time"
                value={pref.reminder_time || "09:00"}
                onChange={(e) =>
                  setPref({ ...pref, reminder_time: e.target.value })
                }
              />
            </label>
            <label>
              Featured expedition
              <select
                value={pref.world}
                onChange={(e) => setPref({ ...pref, world: e.target.value })}
              >
                {cat.worlds.map((w) => (
                  <option key={w.id} value={w.id}>
                    {w.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Appearance
              <select
                value={pref.theme}
                onChange={(e) =>
                  setPref({ ...pref, theme: e.target.value as Pref["theme"] })
                }
              >
                <option value="dark">Night console</option>
                <option value="light">Day console</option>
              </select>
            </label>
            <label className="check">
              <input
                type="checkbox"
                checked={pref.sound}
                onChange={(e) => setPref({ ...pref, sound: e.target.checked })}
              />
              Mission completion sound
            </label>
            <label className="check">
              <input
                type="checkbox"
                checked={pref.motion}
                onChange={(e) => setPref({ ...pref, motion: e.target.checked })}
              />
              Animate mission replays
            </label>
            <div className="lib-actions" style={{ marginTop: 6 }}>
              <button className="primary">
                <Save size={16} />
                Save profile &amp; preferences
              </button>
              <button
                type="button"
                className="lib-btn"
                onClick={() => void sendTestMail()}
              >
                Send test reminder email
              </button>
            </div>
            {mailMsg && (
              <p className="lib-ok" role="status" style={{ marginTop: 8 }}>
                {mailMsg}
              </p>
            )}
            {mailPreview && (
              <pre className="lib-example" style={{ marginTop: 8 }}>
                {`To: ${mailPreview.to}\nSubject: ${mailPreview.subject}\n\n${mailPreview.text}`}
              </pre>
            )}
          </form>
        </section>
        <section className="panel">
          <h3>
            <Shield size={19} /> Private explorer account
          </h3>
          {me.handle ? (
            <>
              <p>
                Signed in as <b>{me.handle}</b>.
              </p>
              <button
                onClick={async () => {
                  try {
                    await api("/logout", "POST");
                    setNewKey("");
                    await refresh();
                  } catch (e) {
                    setMsg((e as Error).message);
                  }
                }}
              >
                Sign out
              </button>
            </>
          ) : (
            <>
              <p>
                Your guest session saves progress in this browser. Register to
                keep access from another device.
              </p>
              <div className="tabs">
                {["register", "login", "reset"].map((v) => (
                  <button
                    type="button"
                    key={v}
                    className={v === mode ? "active" : ""}
                    onClick={() => setMode(v)}
                  >
                    {v === "register"
                      ? "Register"
                      : v === "login"
                        ? "Sign in"
                        : "Recover"}
                  </button>
                ))}
              </div>
              <form onSubmit={auth}>
                <label>
                  Explorer name
                  <input
                    required
                    autoComplete="username"
                    pattern="[A-Za-z0-9_]{3,28}"
                    value={handle}
                    onChange={(e) => setHandle(e.target.value)}
                  />
                </label>
                <label>
                  {mode === "reset" ? "New password" : "Password"}
                  <input
                    type="password"
                    minLength={10}
                    maxLength={128}
                    autoComplete={
                      mode === "login" ? "current-password" : "new-password"
                    }
                    required
                    value={password}
                    onChange={(e) => setPass(e.target.value)}
                  />
                </label>
                {mode === "reset" && (
                  <label>
                    Recovery code
                    <input
                      required
                      value={recovery}
                      onChange={(e) => setRecovery(e.target.value)}
                    />
                  </label>
                )}
                <button>
                  {mode === "register"
                    ? "Create account"
                    : mode === "login"
                      ? "Sign in"
                      : "Reset password"}
                </button>
              </form>
            </>
          )}
          {newKey && (
            <div className="notice">
              <b>Save your private recovery code</b>
              <p>This code lets you reset your password. Store it privately.</p>
              <code>{newKey}</code>
            </div>
          )}
        </section>
      </div>
      {profile && (
        <section className="panel">
          <h3>
            <Award size={19} /> Campaign certificates
          </h3>
          {completed.length ? (
            completed.map((w) => (
              <div className="listrow" key={w.id}>
                <Award />
                <span>
                  <b>{w.language} · Beginner expedition</b>
                  <small>
                    Awarded to {me.nickname} for completing {w.name}.
                  </small>
                </span>
                <button onClick={() => window.print()}>Print</button>
              </div>
            ))
          ) : (
            <p>
              Clear every mission in a world to earn its beginner campaign
              certificate.
            </p>
          )}
        </section>
      )}
      {msg && (
        <p className="notice" role="status">
          {msg}
        </p>
      )}
      <details className="panel">
        <summary>Account data</summary>
        <p>
          Deleting your explorer removes saved programs, execution history,
          rewards and sessions.
        </p>
        <button
          onClick={async () => {
            if (
              confirm(
                "Permanently delete this explorer and all saved progress?",
              )
            ) {
              try {
                await api("/me", "DELETE");
                await refresh();
              } catch (e) {
                setMsg((e as Error).message);
              }
            }
          }}
        >
          <Trash2 size={15} />
          Delete explorer
        </button>
      </details>
    </>
  );
}

export function Studio({
  cat,
  reload,
}: {
  cat: Catalog;
  reload: () => Promise<void>;
}) {
  const [overview, setOverview] = useState<any>(),
    [draft, setDraft] = useState<any>(),
    [detail, setDetail] = useState(""),
    [scene, setScene] = useState(""),
    [hidden, setHidden] = useState(""),
    [brush, setBrush] = useState("."),
    [busy, setBusy] = useState(false);
  async function list() {
    setOverview(await api("/admin/overview"));
  }
  async function open(id: string) {
    try {
      const m = await api("/admin/missions/" + id);
      show(m);
      setDetail("");
    } catch (e) {
      setDetail((e as Error).message);
    }
  }
  function show(m: any) {
    setDraft(m);
    setScene(JSON.stringify(m.scene, null, 2));
    setHidden(JSON.stringify(m.hidden, null, 2));
  }
  useEffect(() => {
    list()
      .then(() => open(cat.missions[0].id))
      .catch((e) => setDetail(e.message));
  }, []);
  function field(k: string, v: any) {
    setDraft({ ...draft, [k]: v });
  }
  async function action(preview: boolean, publish = false) {
    setBusy(true);
    try {
      const m = {
        ...draft,
        scene: JSON.parse(scene),
        hidden: JSON.parse(hidden),
        published: publish,
      };
      if (preview) {
        const r = await api("/admin/preview", "POST", m);
        setDetail(
          r.feedback +
            " · " +
            r.tests
              .map((t: any) => t.name + " " + (t.passed ? "✓" : "×"))
              .join(", "),
        );
      } else {
        const r = await api("/admin/missions", "PUT", m);
        show(r);
        setDetail(
          "Saved revision " +
            r.version +
            (publish ? " · Published" : " · Draft"),
        );
        await list();
        await reload();
      }
    } catch (e) {
      setDetail((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  let parsed: any;
  try {
    parsed = JSON.parse(scene);
  } catch {
    /* The JSON field can contain an incomplete edit. */
  }
  function paint(x: number, y: number) {
    const rows = parsed.tiles.map((r: string, i: number) =>
      i === y ? r.slice(0, x) + brush + r.slice(x + 1) : r,
    );
    setScene(JSON.stringify({ ...parsed, tiles: rows }, null, 2));
  }
  return (
    <>
      <div className="eyebrow">CONTENT MANAGEMENT</div>
      <h1>Level Studio</h1>
      {overview && (
        <div className="statgrid">
          {["learners", "submissions", "completions"].map((k) => (
            <div key={k} className="panel">
              <strong>{overview[k]}</strong>
              <small>{k}</small>
            </div>
          ))}
        </div>
      )}
      <div className="panel">
        <label>
          Mission definition
          <select
            value={draft?.version ? draft.id : ""}
            onChange={(e) => open(e.target.value)}
          >
            <option value="" disabled>
              New mission
            </option>
            {overview?.missions.map((m: any) => (
              <option key={m.id} value={m.id}>
                {m.id} · revision {m.version}
                {m.published ? "" : " · draft"}
              </option>
            ))}
          </select>
        </label>
        {draft && (
          <>
            <button
              onClick={() =>
                show({
                  ...draft,
                  id: draft.world + "-new",
                  version: 0,
                  published: false,
                  title: "New expedition",
                })
              }
            >
              <Plus size={15} />
              New from this mission
            </button>
            {[
              "id",
              "title",
              "concept",
              "story",
              "instructions",
              "explanation",
              "analogy",
              "example",
              "mistake",
              "starter",
              "solution",
            ].map((k) => (
              <label key={k}>
                {k}
                <textarea
                  readOnly={k === "id" && draft.version > 0}
                  rows={["starter", "solution"].includes(k) ? 5 : 2}
                  value={draft[k]}
                  onChange={(e) => field(k, e.target.value)}
                />
              </label>
            ))}
            <label>
              Hints, one per line
              <textarea
                value={draft.hints.join("\n")}
                onChange={(e) => field("hints", e.target.value.split("\n"))}
              />
            </label>
            <label>
              XP reward
              <input
                type="number"
                min="1"
                max="500"
                value={draft.xp}
                onChange={(e) => field("xp", +e.target.value)}
              />
            </label>
            {parsed?.kind === "trail" && (
              <>
                <label>
                  Map brush
                  <select
                    value={brush}
                    onChange={(e) => setBrush(e.target.value)}
                  >
                    {[
                      [".", "Path"],
                      ["#", "Wall"],
                      ["S", "Start"],
                      ["G", "Beacon"],
                      ["*", "Crystal"],
                    ].map(([v, k]) => (
                      <option key={v} value={v}>
                        {k}
                      </option>
                    ))}
                  </select>
                </label>
                <div className="tileedit">
                  {parsed.tiles.map((r: string, y: number) => (
                    <div key={y}>
                      {r.split("").map((t, x) => (
                        <button
                          type="button"
                          key={x}
                          aria-label={"Paint " + x + "," + y}
                          onClick={() => paint(x, y)}
                        >
                          {t}
                        </button>
                      ))}
                    </div>
                  ))}
                </div>
              </>
            )}
            <label>
              Scene definition
              <textarea
                rows={7}
                value={scene}
                onChange={(e) => setScene(e.target.value)}
              />
            </label>
            <label>
              Hidden scenarios
              <textarea
                rows={5}
                value={hidden}
                onChange={(e) => setHidden(e.target.value)}
              />
            </label>
            <div className="tutorbuttons">
              <button disabled={busy} onClick={() => action(true)}>
                Test solution
              </button>
              <button disabled={busy} onClick={() => action(false)}>
                Save as draft
              </button>
              <button
                disabled={busy}
                className="primary"
                onClick={() => action(false, true)}
              >
                Test and publish
              </button>
            </div>
          </>
        )}
      </div>
      {detail && (
        <p className="notice" role="status">
          {detail}
        </p>
      )}
    </>
  );
}
