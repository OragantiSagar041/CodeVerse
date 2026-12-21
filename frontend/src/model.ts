export type World = {
  id: string;
  language: string;
  name: string;
  description: string;
  region: string;
  color: string;
  badge: string;
  guide: string;
};
export type Summary = {
  id: string;
  world: string;
  number: number;
  title: string;
  concept: string;
  tier?: string;
  explanation?: string;
  analogy?: string;
  example?: string;
  tutorial?: string;
  xp: number;
  prerequisite: string | null;
};
export type TutorialTag = {
  url: string;
  label: string;
  updated?: number;
};
export type Scene = {
  kind: string;
  tiles?: string[];
  target?: (string | number)[];
  wood?: number;
  input?: string;
  columns?: string[];
  records?: (string | number)[][];
};
export type Frame = {
  action: string;
  state: {
    pos?: number[];
    inventory?: string[];
    collected?: number[][];
    cells?: (number | string)[];
    rows?: (string | number)[][];
    wood?: number;
  };
};
export type Mission = Summary & {
  story: string;
  instructions: string;
  explanation: string;
  analogy: string;
  example: string;
  starter: string;
  draft: string | null;
  tutorial?: string;
  tutorial_label?: string;
  scene: Scene;
  initial: Frame["state"];
  mistake: string;
  version: number;
};
export type Step = {
  line: number;
  statement: string;
  variables: Record<string, string | number | null>;
  stack: string[];
};
export type Result = {
  passed: boolean;
  feedback: string;
  frames: Frame[];
  output: string;
  tests: { name: string; passed: boolean }[];
  trace?: Step[];
};
export type Catalog = { worlds: World[]; missions: Summary[]; mode: string };
export type Pref = {
  theme: "light" | "dark";
  sound: boolean;
  motion: boolean;
  world: string;
  email?: string;
  reminders_enabled?: boolean;
  reminder_time?: string;
  last_reminder_date?: string;
};
export type Profile = {
  id: string;
  nickname: string;
  handle: string | null;
  admin: boolean;
  preferences: Pref;
  wins: { mission: string; xp: number; created: number; review_due: number }[];
  xp: number;
  attempts: number;
  last: string | null;
  recent: {
    mission: string;
    created: number;
    submit: boolean;
    passed: boolean | null;
    state: string;
  }[];
};
export async function api<T = any>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const res = await fetch("/api" + path, {
    method,
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", "X-CodeVerse": "1" },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
  const data = await res.json();
  if (!res.ok)
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : data.detail?.[0]?.msg || "The request did not finish.",
    );
  return data;
}
export const go = (page: string) => {
  location.hash = page;
};
export const level = (xp: number) => 1 + Math.floor(xp / 250);
export const fmt = (n: number) => String(n).padStart(2, "0");
export function tone(enabled: boolean) {
  if (!enabled) return;
  try {
    const ctx = new AudioContext();
    const osc = ctx.createOscillator();
    const volume = ctx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(520, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(780, ctx.currentTime + 0.1);
    volume.gain.setValueAtTime(0.04, ctx.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.18);
    osc.connect(volume).connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.2);
    osc.onended = () => {
      void ctx.close();
    };
  } catch {
    /* Audio is optional. */
  }
}
