import hashlib
import hmac
import os
import secrets
import subprocess
import sys
import time
from contextlib import asynccontextmanager
from urllib.parse import urlsplit
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.exc import IntegrityError
from . import mailer, mongo, store as db
from .curriculum import public_mission
from .engine import initial


def _build_and_send_reminder(u, c):
    prefs = u.get("preferences") or {}
    email = (prefs.get("email") or "").strip()
    if not email:
        return {"sent": False, "reason": "No email saved in profile."}
    all_missions = c.scalars(
        select(db.missions.c.data)
        .where(db.missions.c.published == True)
        .order_by(db.missions.c.world, db.missions.c.number)
    ).all()
    done_ids = set(
        c.scalars(
            select(db.awards.c.mission).where(db.awards.c.user_id == u["id"])
        ).all()
    )
    preferred_world = prefs.get("world", "python")
    world_ms = [m for m in all_missions if m["world"] == preferred_world]
    next_m = next((m for m in world_ms if m["id"] not in done_ids), None) or next(
        (m for m in all_missions if m["id"] not in done_ids), None
    )
    subject, html_body, plain_body = mailer.build_reminder_email(
        u.get("nickname") or "Explorer",
        len(done_ids),
        len(all_missions),
        next_m,
    )
    return mailer.send_email(email, u.get("nickname") or "Explorer", subject, html_body, plain_body)


def _dispatch_due_reminders(force=False):
    from datetime import datetime

    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    hhmm = now.strftime("%H:%M")
    results = []
    with db.engine.begin() as c:
        all_users = c.execute(select(db.users)).mappings().all()
        for u in all_users:
            prefs = dict(u["preferences"] or {})
            email = (prefs.get("email") or "").strip()
            if not email or not prefs.get("reminders_enabled", True):
                continue
            if not force:
                if prefs.get("last_reminder_date") == today:
                    continue
                if prefs.get("reminder_time", "09:00") > hhmm:
                    continue
            res = _build_and_send_reminder(dict(u), c)
            results.append({"user": u["id"], "email": email, **res})
            if res.get("sent"):
                prefs["last_reminder_date"] = today
                c.execute(
                    update(db.users)
                    .filter_by(id=u["id"])
                    .values(preferences=prefs)
                )
                mongo.mark_reminder_sent(u["id"], today)
    return results


@asynccontextmanager
async def lifespan(app):
    import threading

    db.initialize()
    try:
        mongo.sync_catalog()
    except Exception:
        pass
    stop_event = threading.Event()

    def scheduler_loop():
        while not stop_event.wait(60):
            if not mailer.is_configured():
                continue
            try:
                _dispatch_due_reminders(force=False)
            except Exception:
                pass

    sched_thread = threading.Thread(target=scheduler_loop, daemon=True)
    sched_thread.start()
    worker = None
    if os.getenv("CODEVERSE_WORKER", "local") == "local":
        worker = subprocess.Popen(
            [sys.executable, "-m", "backend.worker", "--parent-pipe"],
            cwd=db.ROOT,
            stdin=subprocess.PIPE,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    try:
        yield
    finally:
        stop_event.set()
        if worker:
            worker.stdin.close()
            try:
                worker.wait(timeout=3)
            except subprocess.TimeoutExpired:
                worker.terminate()
                worker.wait(timeout=5)


api = FastAPI(title="CodeVerse Expedition API", version="0.1.0", lifespan=lifespan)
COOKIE = "cv_session"
TTL = 60 * 60 * 24 * 30


def fail(status, msg):
    raise HTTPException(status, msg)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


@api.middleware("http")
async def guards(req, call):
    if req.method not in ("GET", "HEAD", "OPTIONS"):
        origin = (req.headers.get("origin") or "").rstrip("/")
        origin_host = urlsplit(origin).netloc if origin else ""
        req_host = req.headers.get("host") or ""
        fwd_host = (req.headers.get("x-forwarded-host") or "").split(",")[0].strip()
        allowed_origins = {
            os.getenv("CODEVERSE_DEV_ORIGIN", "http://127.0.0.1:5173").rstrip("/"),
            os.getenv("APP_URL", "").rstrip("/"),
            *[
                o.strip().rstrip("/")
                for o in os.getenv("ALLOWED_ORIGINS", "").split(",")
                if o.strip()
            ],
        }
        allowed_origins.discard("")
        origin_ok = (
            not origin
            or origin_host == req_host
            or (fwd_host and origin_host == fwd_host)
            or origin in allowed_origins
        )
        if req.headers.get("x-codeverse") != "1" or not origin_ok:
            return JSONResponse({"detail": "Refresh the page and try again."}, 403)
        try:
            length = int(req.headers.get("content-length") or 0)
        except ValueError:
            return JSONResponse({"detail": "Invalid request length."}, 400)
        if length > 60000:
            return JSONResponse({"detail": "Request is too large."}, 413)
        if "content-length" not in req.headers:
            body = bytearray()
            async for chunk in req.stream():
                if len(body) + len(chunk) > 60000:
                    return JSONResponse({"detail": "Request is too large."}, 413)
                body.extend(chunk)
            req._body = bytes(body)
    res = await call(req)
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["Referrer-Policy"] = "same-origin"
    res.headers["X-Frame-Options"] = "DENY"
    if req.url.path.startswith("/api"):
        res.headers["Cache-Control"] = "no-store"
    return res


def session(res, uid):
    token = secrets.token_urlsafe(32)
    with db.engine.begin() as c:
        c.execute(delete(db.sessions).where(db.sessions.c.expires < time.time()))
        c.execute(
            insert(db.sessions).values(
                id=digest(token), user_id=uid, expires=time.time() + TTL
            )
        )
    res.set_cookie(
        COOKIE,
        token,
        httponly=True,
        secure=os.getenv("CODEVERSE_HTTPS") == "1",
        samesite="strict",
        max_age=TTL,
    )


def optional_user(req):
    with db.engine.connect() as c:
        return (
            c.execute(
                select(db.users)
                .join(db.sessions)
                .where(
                    db.sessions.c.id == digest(req.cookies.get(COOKIE, "")),
                    db.sessions.c.expires > time.time(),
                )
            )
            .mappings()
            .first()
        )


def user(req: Request):
    u = optional_user(req)
    if u is None:
        fail(401, "Start a session to save your expedition.")
    return u


def admin(u=Depends(user)):
    if not u["admin"]:
        fail(403, "Studio access requires an administrator account.")
    return u


def throttle(key, allowed, period):
    now = time.time()
    with db.engine.begin() as c:
        c.execute(delete(db.limits).where(db.limits.c.expires<now))
        if db.engine.dialect.name == "sqlite":
            from sqlalchemy.dialects.sqlite import insert as ins
        else:
            from sqlalchemy.dialects.postgresql import insert as ins
        from sqlalchemy import case

        stmt = ins(db.limits).values(id=digest(key), count=1, expires=now + period)
        expired = db.limits.c.expires <= now
        stmt = stmt.on_conflict_do_update(
            index_elements=["id"],
            set_={
                "count": case((expired, 1), else_=db.limits.c.count + 1),
                "expires": case((expired, now + period), else_=db.limits.c.expires),
            },
        ).returning(db.limits.c.count)
        count = c.scalar(stmt)
    if count > allowed:
        fail(429, "Take a moment before trying again.")


def ip(req):
    return req.client.host if req.client else "local"


def passwd(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return (
        salt
        + "."
        + hashlib.scrypt(
            password.encode(),
            salt=bytes.fromhex(salt),
            n=2**15,
            r=8,
            p=1,
            maxmem=64 * 1024 * 1024,
        ).hex()
    )


class Account(BaseModel):
    handle: str = Field(min_length=3, max_length=28, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=10, max_length=128)


class Reset(Account):
    recovery: str = Field(min_length=16, max_length=128)


class Preferences(BaseModel):
    nickname: str = Field(min_length=1, max_length=32)
    theme: str = Field(pattern="^(light|dark)$")
    motion: bool = True
    sound: bool = False
    world: str = Field(pattern="^(python|c|cpp|java|javascript|sql)$")
    email: str = Field(default="", max_length=160)
    reminders_enabled: bool = True
    reminder_time: str = Field(default="09:00", pattern=r"^\d{2}:\d{2}$")


class Source(BaseModel):
    code: str = Field(max_length=12000)


class Run(Source):
    mission: str = Field(max_length=96)
    submit: bool = False


class TutorialTag(BaseModel):
    url: str = Field(min_length=8, max_length=500)
    label: str = Field(default="YouTube tutorial", max_length=120)


@api.get("/api/tutorials")
def get_tutorials(u=Depends(user)):
    with db.engine.connect() as c:
        rows = (
            c.execute(
                select(
                    db.tutorials.c.mission,
                    db.tutorials.c.url,
                    db.tutorials.c.label,
                    db.tutorials.c.updated,
                ).where(db.tutorials.c.user_id == u["id"])
            )
            .mappings()
            .all()
        )
    return {
        r["mission"]: {
            "url": r["url"],
            "label": r["label"],
            "updated": r["updated"],
        }
        for r in rows
    }


@api.get("/api/syllabus")
def get_syllabus():
    from .syllabus import LEVEL_FOCUS, LEVEL_NAMES, STAGES, SYLLABUS

    return {
        "modules": SYLLABUS,
        "total_modules": len(SYLLABUS),
        "planned_missions": len(SYLLABUS) * 5,
        "levels": [
            {"level": k, "name": LEVEL_NAMES[k], "focus": LEVEL_FOCUS[k]}
            for k in sorted(LEVEL_NAMES)
        ],
        "stages": [{"name": n, "description": d} for n, d in STAGES],
    }


@api.get("/api/db/status")
def db_status():
    return mongo.status()


@api.get("/api/syllabus/{mid}")
def get_syllabus_module(mid: str):
    from .lessons import get_module_with_lesson

    item = get_module_with_lesson(mid)
    if not item:
        fail(404, "Module not found.")
    return item


@api.put("/api/tutorials/{mid}")
def save_tutorial(mid: str, data: TutorialTag, u=Depends(user)):
    from .syllabus import SYLLABUS_IDS

    url = data.url.strip()
    if not (url.startswith("https://") or url.startswith("http://")):
        fail(400, "Use a valid http:// or https:// tutorial link.")
    label = data.label.strip() or "YouTube tutorial"
    with db.engine.begin() as c:
        if mid not in SYLLABUS_IDS:
            mission(c, mid)
        db.upsert(
            c,
            db.tutorials,
            {"user_id": u["id"], "mission": mid},
            {"url": url, "label": label, "updated": time.time()},
        )
    mongo.save_tutorial(u["id"], mid, url, label)
    return {"mission": mid, "url": url, "label": label}


@api.delete("/api/tutorials/{mid}")
def delete_tutorial(mid: str, u=Depends(user)):
    with db.engine.begin() as c:
        c.execute(
            delete(db.tutorials).where(
                db.tutorials.c.user_id == u["id"], db.tutorials.c.mission == mid
            )
        )
    mongo.delete_tutorial(u["id"], mid)
    return {"ok": True}


class Tutor(BaseModel):
    mission: str = Field(max_length=96)
    kind: str = Field(pattern="^(hint|analogy|solution|explain|model)$")
    code: str = Field(default="", max_length=12000)


def info(u):
    return {k: u[k] for k in ("id", "handle", "nickname", "preferences", "admin")}


@api.post("/api/session")
def guest(req: Request, res: Response):
    u = optional_user(req)
    if u:
        return info(u)
    throttle("guest" + ip(req), 80, 3600)
    uid = secrets.token_hex(16)
    item = dict(
        id=uid,
        handle=None,
        password=None,
        nickname="Explorer",
        admin=False,
        preferences={
            "theme": "dark",
            "motion": True,
            "sound": False,
            "world": "python",
        },
        created=time.time(),
    )
    with db.engine.begin() as c:
        c.execute(insert(db.users).values(**item))
    mongo.save_user(item)
    session(res, uid)
    return info(item)


@api.post("/api/register")
def register(data: Account, req: Request, res: Response, u=Depends(user)):
    throttle("register" + ip(req), 12, 3600)
    if u["handle"]:
        fail(409, "This explorer already has a sign-in.")
    recovery = secrets.token_urlsafe(24)
    try:
        with db.engine.begin() as c:
            if not c.execute(
                update(db.users)
                .where(db.users.c.id == u["id"], db.users.c.handle.is_(None))
                .values(
                    handle=data.handle.lower(),
                    nickname=data.handle,
                    password=passwd(data.password),
                )
            ).rowcount:
                fail(409, "This explorer already has a sign-in.")
            c.execute(
                insert(db.recovery).values(user_id=u["id"], digest=digest(recovery))
            )
            c.execute(delete(db.sessions).filter_by(user_id=u["id"]))
    except IntegrityError:
        fail(409, "That explorer name is already taken.")
    session(res, u["id"])
    return {"recovery": recovery}


@api.post("/api/login")
def login(data: Account, req: Request, res: Response):
    throttle("login" + ip(req), 20, 600)
    with db.engine.connect() as c:
        u = (
            c.execute(select(db.users).filter_by(handle=data.handle.lower()))
            .mappings()
            .first()
        )
    stored = u["password"] if u else "00" * 16 + "." + "00" * 64
    if (
        not hmac.compare_digest(passwd(data.password, stored.split(".")[0]), stored)
        or not u
    ):
        fail(401, "Check your explorer name and password.")
    session(res, u["id"])
    return info(u)


@api.post("/api/reset")
def reset(data: Reset, req: Request):
    throttle("reset" + ip(req), 12, 600)
    with db.engine.begin() as c:
        uid = c.scalar(select(db.users.c.id).filter_by(handle=data.handle.lower()))
        new = secrets.token_urlsafe(24)
        if (
            not uid
            or not c.execute(
                update(db.recovery)
                .where(
                    db.recovery.c.user_id == uid,
                    db.recovery.c.digest == digest(data.recovery),
                )
                .values(digest=digest(new))
            ).rowcount
        ):
            fail(400, "The recovery details did not match.")
        c.execute(
            update(db.users).filter_by(id=uid).values(password=passwd(data.password))
        )
        c.execute(delete(db.sessions).filter_by(user_id=uid))
    return {"recovery": new}


@api.post("/api/logout")
def logout(req: Request, res: Response):
    with db.engine.begin() as c:
        c.execute(delete(db.sessions).filter_by(id=digest(req.cookies.get(COOKIE, ""))))
    res.delete_cookie(COOKIE)
    return {"ok": True}


@api.delete("/api/me")
def remove(res: Response, u=Depends(user)):
    with db.engine.begin() as c:
        c.execute(delete(db.users).filter_by(id=u["id"]))
    res.delete_cookie(COOKIE)
    return {"ok": True}


@api.put("/api/preferences")
def preferences(data: Preferences, u=Depends(user)):
    email = data.email.strip().lower()
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        fail(400, "Enter a valid email address for daily mission reminders.")
    nick = data.nickname.strip() or "Explorer"
    prev = dict(u["preferences"] or {})
    prefs = {
        **prev,
        **data.model_dump(exclude={"nickname"}),
        "email": email,
    }
    with db.engine.begin() as c:
        c.execute(
            update(db.users)
            .filter_by(id=u["id"])
            .values(
                nickname=nick,
                preferences=prefs,
            )
        )
    mongo.save_user_preferences(u["id"], nick, prefs)
    return {"ok": True, "preferences": prefs}


@api.get("/api/reminders/status")
def reminder_status():
    return mailer.config_status()


@api.post("/api/reminders/test")
def reminder_test(u=Depends(user)):
    with db.engine.connect() as c:
        res = _build_and_send_reminder(dict(u), c)
    return res


@api.post("/api/reminders/dispatch-daily")
def reminder_dispatch_daily(u=Depends(admin)):
    results = _dispatch_due_reminders(force=True)
    return {"sent_count": sum(1 for r in results if r.get("sent")), "results": results}


def mission(c, mid):
    m = c.scalar(select(db.missions.c.data).filter_by(id=mid, published=True))
    if not m:
        fail(404, "This mission is unavailable.")
    return m


def default_tutorial(world, concept):
    from urllib.parse import quote_plus

    lang_name = {
        "python": "Python",
        "c": "C programming",
        "cpp": "C++",
        "java": "Java",
        "javascript": "JavaScript",
        "sql": "SQL",
    }.get(world, world)
    q = quote_plus(f"{lang_name} {concept} tutorial")
    return f"https://www.youtube.com/results?search_query={q}"


@api.get("/api/catalog")
def catalog():
    with db.engine.connect() as c:
        worlds = c.scalars(select(db.worlds.c.data)).all()
        ms = [
            {
                **{
                    k: m[k]
                    for k in (
                        "id",
                        "world",
                        "number",
                        "title",
                        "concept",
                        "xp",
                        "prerequisite",
                    )
                },
                "tier": m.get("tier", "Beginner"),
                "explanation": m.get("explanation", ""),
                "analogy": m.get("analogy", ""),
                "example": m.get("example", ""),
                "tutorial": m.get("tutorial")
                or default_tutorial(m["world"], m["concept"]),
            }
            for m in c.scalars(
                select(db.missions.c.data)
                .where(db.missions.c.published == True)
                .order_by(db.missions.c.number)
            )
        ]
    return {
        "worlds": worlds,
        "missions": ms,
        "mode": "native" if os.getenv("CODEVERSE_NATIVE") == "1" else "teaching",
    }


@api.get("/api/me")
def profile(u=Depends(user)):
    with db.engine.connect() as c:
        wins = [
            dict(row)
            for row in c.execute(
                select(db.awards).filter_by(user_id=u["id"])
            ).mappings()
        ]
        recent = [
            dict(row)
            for row in c.execute(
                select(
                    db.jobs.c.mission,
                    db.jobs.c.created,
                    db.jobs.c.submit,
                    db.jobs.c.state,
                    db.jobs.c.result,
                )
                .filter_by(user_id=u["id"])
                .order_by(db.jobs.c.created.desc())
                .limit(15)
            ).mappings()
        ]
        for row in recent:
            result = row.pop("result") or {}
            row["passed"] = result.get("passed")
        attempts = c.scalar(
            select(func.count())
            .select_from(db.jobs)
            .where(db.jobs.c.user_id == u["id"], db.jobs.c.submit == True)
        )
        last = c.scalar(
            select(db.drafts.c.mission)
            .filter_by(user_id=u["id"])
            .order_by(db.drafts.c.updated.desc())
            .limit(1)
        )
    return {
        **info(u),
        "wins": wins,
        "xp": sum(w["xp"] for w in wins),
        "attempts": attempts,
        "recent": recent,
        "last": last,
    }


@api.get("/api/missions/{mid}")
def read_mission(mid: str, u=Depends(user)):
    with db.engine.connect() as c:
        m = mission(c, mid)
        draft = c.scalar(
            select(db.drafts.c.code).filter_by(user_id=u["id"], mission=mid)
        )
        tag = (
            c.execute(
                select(db.tutorials.c.url, db.tutorials.c.label).filter_by(
                    user_id=u["id"], mission=mid
                )
            )
            .mappings()
            .first()
        )
    return {
        **public_mission(m),
        "initial": initial(m["scene"]),
        "draft": draft,
        "tutorial": tag["url"]
        if tag
        else (m.get("tutorial") or default_tutorial(m["world"], m["concept"])),
        "tutorial_label": tag["label"] if tag else "Watch YouTube tutorial",
    }


@api.put("/api/missions/{mid}/draft")
def save(mid: str, data: Source, u=Depends(user)):
    with db.engine.begin() as c:
        mission(c, mid)
        db.upsert(
            c,
            db.drafts,
            {"user_id": u["id"], "mission": mid},
            {"code": data.code, "updated": time.time()},
        )
    mongo.save_draft(u["id"], mid, data.code)
    return {"ok": True}


@api.get("/api/missions/{mid}/history")
def history(mid: str, u=Depends(user)):
    with db.engine.connect() as c:
        return [
            dict(r)
            for r in c.execute(
                select(db.jobs.c.code, db.jobs.c.created, db.jobs.c.state)
                .filter_by(user_id=u["id"], mission=mid)
                .order_by(db.jobs.c.created.desc())
                .limit(12)
            ).mappings()
        ]


@api.post("/api/jobs", status_code=202)
def enqueue(data: Run, u=Depends(user)):
    throttle("run" + u["id"], 35, 60)
    jid = secrets.token_hex(16)
    with db.engine.begin() as c:
        m = mission(c, data.mission)
        if (
            data.submit
            and m["prerequisite"]
            and not c.scalar(
                select(db.awards.c.mission).filter_by(
                    user_id=u["id"], mission=m["prerequisite"]
                )
            )
        ):
            fail(409, "Submit the previous mission first to unlock this checkpoint.")
        if (
            c.scalar(
                select(func.count())
                .select_from(db.jobs)
                .where(db.jobs.c.state.in_(["queued", "running"]))
            )
            >= 80
        ):
            fail(429, "The execution queue is full. Try again shortly.")
        c.execute(
            insert(db.jobs).values(
                id=jid,
                user_id=u["id"],
                mission=m["id"],
                version=m["version"],
                code=data.code,
                submit=data.submit,
                state="queued",
                created=time.time(),
            )
        )
        db.upsert(
            c,
            db.drafts,
            {"user_id": u["id"], "mission": m["id"]},
            {"code": data.code, "updated": time.time()},
        )
    return {"id": jid}


@api.get("/api/jobs/{jid}")
def status(jid: str, u=Depends(user)):
    with db.engine.connect() as c:
        job = (
            c.execute(
                select(db.jobs.c.id, db.jobs.c.state, db.jobs.c.result).filter_by(
                    id=jid, user_id=u["id"]
                )
            )
            .mappings()
            .first()
        )
    if not job:
        fail(404, "Execution not found.")
    return dict(job)


@api.delete("/api/jobs/{jid}")
def cancel(jid: str, u=Depends(user)):
    with db.engine.begin() as c:
        c.execute(
            update(db.jobs)
            .where(
                db.jobs.c.id == jid,
                db.jobs.c.user_id == u["id"],
                db.jobs.c.state.in_(["queued", "running"]),
            )
            .values(state="cancelled")
        )
    return status(jid, u)


@api.post("/api/tutor")
def tutor(data: Tutor, u=Depends(user)):
    throttle("tutor" + u["id"], 40, 60)
    with db.engine.begin() as c:
        m = mission(c, data.mission)
        key = {"user_id": u["id"], "mission": m["id"]}
        n = c.scalar(select(db.hints.c.count).filter_by(**key)) or 0
        if data.kind == "hint":
            db.upsert(c, db.hints, key, {"count": n + 1})
            answer = ([m["explanation"], m["mistake"]] + m["hints"][1:])[min(n, 2)]
        elif data.kind == "solution":
            answer = m["solution"]
        elif data.kind == "analogy":
            answer = m["analogy"]
        else:
            last = c.scalar(
                select(db.jobs.c.result)
                .filter_by(**key, state="done")
                .order_by(db.jobs.c.created.desc())
                .limit(1)
            )
            answer = (
                (last["feedback"] + " " if last and not last["passed"] else "")
                + m["explanation"]
                + "\n\n"
                + m["example"]
            )
    if data.kind == "model":
        from .tutor import model_hint

        answer = model_hint(m, data.code, answer)
    return {"answer": answer, "concept": m["concept"]}


@api.get("/api/health")
def health():
    with db.engine.connect() as c:
        c.scalar(select(db.schema.c.version))
    return {"status": "ok"}


from .studio import router

api.include_router(router)
from .learning import router as learning_router

api.include_router(learning_router)
if (db.ROOT / "dist").is_dir():
    api.mount("/", StaticFiles(directory=db.ROOT / "dist", html=True), name="game")
