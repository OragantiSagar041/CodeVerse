# Architecture and security

## Paths through the application

The React and TypeScript client uses CodeMirror 6. Vite compiles a same-origin client served by FastAPI. The world atlas loads the editor when a learner enters a mission. Six original environment paintings accompany the campaign maps and simulation views.

A learner opens a published level and receives the public scene, starter program and their own saved draft. The hidden fixtures, reference query and solution stay on the server. The explicit solution tutor action returns the reference program. Run evaluates the public scenario. Submit also checks the prerequisites and alternate scenarios.

The FastAPI process validates an execution request and commits a job associated with the user, mission and immutable revision. A worker claims the job with a conditional database update. It starts a fresh runtime subprocess with a restricted environment and an overall deadline. The runtime evaluates each scenario in fresh language state. Its output passes through a deterministic game transition function. The browser receives the resulting frames for playback. The studio uses its own preview queue on the same worker and requires a passing assessment before publication.

The worker commits the result and completion record together. A unique learner/mission key makes XP idempotent. Cancellation changes job state on the server. Late results can only commit while a job is still running. A worker cleans up abandoned running jobs, and subsequent workers can claim queued jobs after a restart.

## Storage

SQLAlchemy Core describes the relational tables in backend/store.py. SQLite WAL provides local persistence. PostgreSQL is supported through the psycopg driver and the Compose configuration. Schema revisions initialize an empty installation and add newly authored content while preserving existing edits.

| Area | Tables and relationships |
| --- | --- |
| Identity | users, sessions, account_recovery, rate_windows |
| Curriculum | worlds, missions, mission_revisions keyed by mission and version |
| Execution | execution_jobs and studio_preview_jobs with ownership, timestamps and results |
| Learning | saved_programs and mission_completions keyed by learner and mission, hint_usage |
| Governance | schema_revisions, admin_audit |

A versioned JSON mission definition contains the map, concept, explanation, starter, objective, examples and fixtures. Server queries use relational ownership, publication, order and revision columns. User deletion cascades through private learner data. The administrative audit records use opaque actor IDs.

## Runtime boundaries

- Python programs run in Monty's subprocess VM with instruction-duration, heap, recursion, suspension and sleep limits. The application exposes a virtual input list and rover commands. The runtime receives no host mounts or network callback.
- JavaScript runs in a fresh QuickJS context with a time limit, memory limit and bounded asynchronous job draining. The exposed console only records text.
- The local C-family interpreter parses supported constructs into an AST and interprets them with bounded steps, output and integer values. Step traces show local variables before each supported statement. References to a register are scoped to its lifetime.
- SQLite uses a new in-memory database per query, an operation authorizer, restricted functions, row/byte limits, heap limits and a progress handler. Only the fictional mission ledger is available.
- Full native compilation uses one gVisor sandbox per scenario. The command explicitly requests runsc, disables networking, drops capabilities, applies process, CPU, memory, file-size and wall-time quotas, uses a read-only root and grants only temporary write space. A missing runtime returns an execution failure.
- The teaching runtimes are development tools. Public multi-tenant deployment still needs separate worker hosts, runtime patching, host-level resource quotas and an independent security review. The API host never needs the native worker's Docker socket.

## Private accounts and learning

Sessions use random opaque tokens. The database stores token digests. Cookies are HttpOnly and SameSite Strict, with Secure enabled by CODEVERSE_HTTPS. Passwords use salted scrypt. Account registration upgrades the current guest and rotates sessions. Account recovery consumes and rotates a randomly generated recovery code and invalidates all prior sessions. Roles are assigned by a host operator.

Mutations require a custom request header and same-origin checks. SQL operations use bound parameters. The React client renders code and tutor feedback as text. Session creation, sign-in, registration, execution and tutor calls have throttles. Profiles, execution history and progress are private. The app collects no email address in its local account flow.

Hints, analogies and explanations are available offline. The configured-model action can send the current mission and program to a local or hosted OpenAI-compatible model endpoint. A missing provider or failed request returns a deterministic hint. Other game actions do not contact a model.

## Extending a world

Author definitions in the curriculum modules or the level studio. Supply an original concept, meaningful goal, runnable reference solution, starter, map and alternate fixtures when behavior depends on input. Add a new interpreter adapter in runtime.py and new deterministic actions in engine.py when the world requires them. Keep grading independent of the browser. Run all reference, repair, API and browser tests after changing a mission or adapter.

