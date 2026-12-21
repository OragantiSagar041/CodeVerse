import {
  ArrowRight,
  ArrowUpRight,
  CalendarDays,
  Code2,
  Flag,
} from "lucide-react";
import { useEffect, useState } from "react";
import { api, Catalog, Profile, Summary } from "./model";

type Practice = {
  daily: string | null;
  retry: string[];
  due: string[];
  recommendations: string[];
};
export function PracticeArena({ cat, me }: { cat: Catalog; me: Profile }) {
  const [plan, setPlan] = useState<Practice>(),
    [error, setError] = useState("");
  const load = () =>
    api<Practice>("/learning/practice")
      .then(setPlan)
      .catch((e) => setError(e.message));
  useEffect(() => {
    void load();
  }, [me.id]);
  const mission = (id: string) => cat.missions.find((m) => m.id === id);
  const row = (m: Summary) => (
    <a className="listrow" key={m.id} href={"#mission/" + m.id}>
      <Flag size={16} />
      <span>
        <b>{m.title}</b>
        <small>
          {cat.worlds.find((w) => w.id === m.world)?.language} · {m.concept}
        </small>
      </span>
      <ArrowUpRight size={16} />
    </a>
  );
  const list = (ids: string[]) =>
    ids
      .map(mission)
      .filter((m): m is Summary => !!m)
      .map(row);
  const day = plan?.daily ? mission(plan.daily) : null;
  return (
    <>
      <div className="eyebrow">TRAINING GROUND</div>
      <h1>Practice Arena</h1>
      <p>Revisit a concept, repair a program or try an open checkpoint.</p>
      {error && (
        <div className="notice">
          {error} <button onClick={load}>Retry</button>
        </div>
      )}
      {day && (
        <section className="panel">
          <div className="eyebrow">
            <CalendarDays size={15} /> DAILY CHALLENGE
          </div>
          <h2>{day.title}</h2>
          <p>
            {day.concept} · {cat.worlds.find((w) => w.id === day.world)?.name}
          </p>
          <a className="primary" href={"#mission/" + day.id}>
            Open challenge <ArrowRight size={15} />
          </a>
        </section>
      )}
      <div className="accountgrid">
        <section className="panel">
          <h3>Recommended missions</h3>
          {plan ? list(plan.recommendations) : <p>Loading recommendations…</p>}
        </section>
        <section className="panel">
          <h3>Scheduled reviews</h3>
          {plan?.due.length ? (
            list(plan.due)
          ) : (
            <p>Cleared missions return for practice after two days.</p>
          )}
          <h3>Debugging workshop</h3>
          {list(
            cat.missions
              .filter((m) => m.concept.startsWith("Debugging"))
              .map((m) => m.id),
          )}
        </section>
      </div>
      <a className="primary" href={"#playground/" + (me.last || "python-1")}>
        Open playground <Code2 size={16} />
      </a>
    </>
  );
}
