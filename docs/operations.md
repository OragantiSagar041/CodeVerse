# Deployment and operations

## Local release

Use the Windows launcher or the installation commands in the README. Back up a running SQLite database with SQLite's backup API, or stop the API and worker before copying the database with its WAL state. Keep backups private because they contain learner code, password hashes and session digests. Check /api/health for database readiness. Uvicorn writes request logs to standard output.

## Separate services with PostgreSQL

Copy .env.example to .env and set a unique, URL-safe POSTGRES_PASSWORD. Run the following commands in the project directory.

~~~sh
docker compose build
docker compose up -d
docker compose ps
docker compose logs api worker
~~~

The API binds to loopback port 8000. The database has a named volume. The worker waits for successful initialization before consuming jobs. Use pg_dump and a tested restore procedure for PostgreSQL backups. The Compose setup defaults to the teaching runtimes.

For public hosting, terminate TLS at a reverse proxy, set CODEVERSE_HTTPS=1 on the API, configure request size and connection limits, run a single migration task before scaling API replicas, and use a separately provisioned worker network. Set CODEVERSE_DEV_ORIGIN to the application's trusted origin in production. Use private database networking and operator-managed secrets. Track worker availability, queue age, failure rate, storage growth and request latency. Set a retention period for completed jobs and logs appropriate to the deployment.

## Native worker

On a dedicated Linux machine with an operator-configured Docker daemon and gVisor's runsc runtime, install the project runtime dependencies, then build the runner image and run the smoke suite.

~~~sh
docker build -t codeverse-runner:local ./runner
VERIFY_NATIVE=1 python -m pytest -q tests/test_native.py
~~~

Set DATABASE_URL for the shared PostgreSQL database. Set CODEVERSE_WORKER=external and CODEVERSE_NATIVE=1 on the API so the UI reports the correct adapter. Run the following on the dedicated host with the same database configuration.

~~~sh
CODEVERSE_NATIVE=1 python -m backend.worker
~~~

Stop teaching consumers for the same queue when switching to native mode. The worker needs access to its own Docker daemon. Deploy it separately from the web application. The runner image, cgroup limits and runsc configuration must pass validation on the deployment host before accepting public programs. The default image name can be overridden with CODEVERSE_RUNNER_IMAGE.

## Optional tutor provider

Set TUTOR_BASE_URL to an operator-controlled OpenAI-compatible base URL and TUTOR_MODEL to the local or hosted model name. Set TUTOR_API_KEY only when the provider requires it. The game uses the provider exclusively when the learner chooses the configured-tutor action. Environment variables for a local PowerShell session use the $env:NAME syntax. Docker Compose reads its configuration from .env; pass additional optional variables explicitly to the appropriate service.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| The atlas reports a connection error | Start FastAPI, verify /api/health, and use the server URL. |
| The API works but / returns 404 | Run npm ci and npm run build, then restart the API. |
| Jobs remain queued | Start the worker and confirm that API and worker point at the same database. |
| Native compilation is unavailable | Check Docker, the runsc runtime, the runner tag and the dedicated worker logs. |
| A learner cannot submit a later mission | Complete its prerequisite, or use Run for ungraded practice. |
| Studio publishing fails | Inspect the reference program, visible objective, hidden scenarios and current revision. |
| Password recovery | Use the private recovery code issued during registration. A successful reset issues a replacement. |

