"""Versioned studio API. A publication must pass its reference program before commit."""

import time
import secrets
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.exc import IntegrityError
from . import store as db
from .api import admin, fail

router = APIRouter(prefix="/api/admin")


class Edit(BaseModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9-]{1,60}$")
    world: str = Field(pattern="^(python|c|cpp|java|javascript|sql)$")
    title: str = Field(min_length=1, max_length=80)
    concept: str = Field(min_length=1, max_length=100)
    story: str = Field(min_length=1, max_length=1200)
    instructions: str = Field(min_length=1, max_length=1200)
    explanation: str = Field(min_length=1, max_length=1200)
    analogy: str = Field(min_length=1, max_length=1000)
    example: str = Field(min_length=1, max_length=2000)
    starter: str = Field(max_length=12000)
    solution: str = Field(min_length=1, max_length=12000)
    scene: dict
    hidden: list[dict] = Field(default_factory=list, max_length=4)
    hints: list[str] = Field(min_length=2, max_length=6)
    mistake: str = Field(min_length=1, max_length=400)
    xp: int = Field(ge=1, le=500)
    version: int = Field(ge=0)
    published: bool = False


def validate_scene(world, s):
    kind = {
        "python": "trail",
        "c": "memory",
        "cpp": "kingdom",
        "java": "city",
        "javascript": "garden",
        "sql": "archive",
    }[world]
    if s.get("kind") != kind:
        fail(422, "The scene type must match its world.")
    if not isinstance(s.get("input", ""), str) or len(s.get("input", "")) > 300:
        fail(422, "Invalid mission input.")
    if kind == "trail":
        rows = s.get("tiles")
        if (
            not isinstance(rows, list)
            or not 2 <= len(rows) <= 16
            or not all(
                isinstance(r, str)
                and 2 <= len(r) <= 20
                and len(r) == len(rows[0])
                and set(r) <= set("#.S*G")
                for r in rows
            )
        ):
            fail(422, "Use a rectangular 2–20 by 2–16 tile map.")
        if any("".join(rows).count(t) != 1 for t in "SG"):
            fail(422, "Place one starting point and one beacon.")
    elif kind == "archive":
        if (
            s.get("columns") != ["id", "courier", "sector", "parcels"]
            or not isinstance(s.get("query"), str)
            or not isinstance(s.get("records"), list)
            or not 1 <= len(s["records"]) <= 50
        ):
            fail(422, "Supply a shipments table and a reference query.")
        for r in s["records"]:
            if (
                not isinstance(r, list)
                or len(r) != 4
                or not isinstance(r[0], int)
                or not isinstance(r[3], int)
                or not all(isinstance(x, str) for x in r[1:3])
            ):
                fail(422, "Invalid shipment record.")
    else:
        target = s.get("target")
        if not isinstance(target, list) or not 1 <= len(target) <= 24:
            fail(422, "Include 1–24 target cells.")
        allowed = {
            "memory": None,
            "city": ["RED", "AMBER", "GREEN"],
            "kingdom": ["—", "HUT", "TOWER", "MILL"],
            "garden": [0, 1],
        }[kind]
        if any(
            (type(v) != int or not -32768 <= v <= 32767)
            if allowed is None
            else v not in allowed
            for v in target
        ):
            fail(422, "Invalid target cell.")
        if kind == "kingdom" and (
            type(s.get("wood")) != int or not 0 <= s["wood"] <= 100
        ):
            fail(422, "Supply a timber budget between 0 and 100.")


@router.get("/missions/{mid}")
def definition(mid: str, u=Depends(admin)):
    with db.engine.connect() as c:
        m = c.scalar(select(db.missions.c.data).filter_by(id=mid))
    if not m:
        fail(404, "Definition not found.")
    return m


@router.get("/overview")
def overview(u=Depends(admin)):
    with db.engine.connect() as c:
        count = lambda t: c.scalar(select(func.count()).select_from(t))
        return {
            "learners": count(db.users),
            "submissions": c.scalar(
                select(func.count()).select_from(db.jobs).filter_by(submit=True)
            ),
            "completions": count(db.awards),
            "missions": [
                dict(r)
                for r in c.execute(
                    select(
                        db.missions.c.id,
                        db.missions.c.world,
                        db.missions.c.published,
                        db.missions.c.version,
                    ).order_by(db.missions.c.world, db.missions.c.number)
                ).mappings()
            ],
        }


@router.post("/preview")
def preview(data: Edit, u=Depends(admin)):
    for s in [data.scene, *data.hidden]:
        validate_scene(data.world, s)
    jid = secrets.token_hex(16)
    with db.engine.begin() as c:
        c.execute(delete(db.previews).where(db.previews.c.created < time.time() - 600))
        c.execute(
            insert(db.previews).values(
                id=jid,
                user_id=u["id"],
                state="queued",
                created=time.time(),
                payload={
                    "mission": data.model_dump(),
                    "code": data.solution,
                    "submit": True,
                },
            )
        )
    try:
        deadline = time.monotonic() + 100
        while time.monotonic() < deadline:
            with db.engine.connect() as c:
                row = c.execute(
                    select(db.previews.c.state, db.previews.c.result).filter_by(id=jid)
                ).first()
                if row and row.state == "done":
                    return row.result
            time.sleep(0.15)
        fail(503, "The preview worker did not finish. Check the execution queue.")
    finally:
        with db.engine.begin() as c:
            c.execute(delete(db.previews).filter_by(id=jid))


@router.put("/missions")
def publish(data: Edit, u=Depends(admin)):
    for s in [data.scene, *data.hidden]:
        validate_scene(data.world, s)
    if data.published and not preview(data, u)["passed"]:
        fail(422, "The reference solution must pass all scenarios before publishing.")
    m = data.model_dump()
    try:
        with db.engine.begin() as c:
            old = (
                c.execute(select(db.missions).filter_by(id=data.id)).mappings().first()
            )
            if old and (old["version"] != data.version or old["world"] != data.world):
                fail(409, "This definition changed. Reload it before saving.")
            if not old and data.version:
                fail(409, "New missions start at revision zero.")
            number = (
                old["number"]
                if old
                else 1
                + (
                    c.scalar(
                        select(func.max(db.missions.c.number)).filter_by(
                            world=data.world
                        )
                    )
                    or 0
                )
            )
            prior = c.scalar(
                select(db.missions.c.id).filter_by(world=data.world, number=number - 1)
            )
            if (
                data.published
                and prior
                and not c.scalar(select(db.missions.c.published).filter_by(id=prior))
            ):
                fail(409, "Publish the preceding mission before publishing this one.")
            if old and old["published"] and not data.published:
                downstream = c.scalars(
                    select(db.missions.c.data).filter_by(
                        world=data.world, published=True
                    )
                )
                if any(child["prerequisite"] == data.id for child in downstream):
                    fail(
                        409,
                        "Unpublish the dependent mission before removing its prerequisite.",
                    )
            m.update(number=number, version=data.version + 1, prerequisite=prior)
            row = dict(
                world=data.world,
                data=m,
                number=number,
                version=m["version"],
                published=data.published,
            )
            if old:
                if not c.execute(
                    update(db.missions)
                    .filter_by(id=data.id, version=data.version)
                    .values(**row)
                ).rowcount:
                    fail(409, "Revision conflict.")
            else:
                c.execute(insert(db.missions).values(id=data.id, **row))
            c.execute(
                insert(db.revisions).values(
                    mission=data.id, version=m["version"], created=time.time(), data=m
                )
            )
            c.execute(
                insert(db.audit).values(
                    actor=u["id"],
                    action=f"Saved {data.id} revision {m['version']}",
                    created=time.time(),
                )
            )
    except IntegrityError:
        fail(409, "Another editor changed this campaign. Reload the studio.")
    return m
