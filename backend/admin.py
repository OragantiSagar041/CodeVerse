"""Operator-only role management: python -m backend.admin <registered-handle>"""

import argparse
import time
from sqlalchemy import insert, update
from . import store as db

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("handle")
    p.add_argument("--revoke", action="store_true")
    args = p.parse_args()
    db.initialize()
    with db.engine.begin() as c:
        result = c.execute(
            update(db.users)
            .filter_by(handle=args.handle.lower())
            .values(admin=not args.revoke)
        )
        if result.rowcount != 1:
            p.error("Registered explorer not found.")
        c.execute(
            insert(db.audit).values(
                actor="operator",
                action=f"Set admin={not args.revoke} for {args.handle}",
                created=time.time(),
            )
        )
    print("Role updated.")
