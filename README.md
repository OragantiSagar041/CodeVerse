<<<<<<< HEAD
# CodeVerse

**Learn. Play. Code.** Write a program, run it in a worker, and watch its output move a rover, repair memory, build a settlement, dispatch trams, toggle lanterns or uncover evidence. The local release includes 43 authored missions across six worlds, an accessible code editor, a private learner profile and a versioned level studio.

## Play on Windows

From the project folder, run the following command with Python 3.12 and Node.js 22 installed.

~~~powershell
.\start.ps1
~~~

Open [CodeVerse](http://127.0.0.1:8000). Use Ctrl+C in the terminal to stop the server. To select another port run `.\start.ps1 -Port 8010`. The launcher installs dependencies if the environment is missing and builds the frontend on first launch. Rebuild with `npm.cmd run build` after editing the frontend.

## Install on Linux or macOS

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn backend.api:api --host 127.0.0.1 --port 8000
~~~

The local API starts a queue consumer and creates the SQLite database in `var/codeverse.db`. The game works without a model key. The frontend's hash routes also work after reloading or bookmarking a mission.

## First expedition

1. Select **Launch expedition** to meet Pip. In **First transmission**, send a line containing EAST with `print("EAST")`.
2. Choose **Run**. The console shows the program output. Step through the simulation with the playback controls or inspect the timeline and state.
3. Choose **Submit** to assess the solution. A first completion awards XP and opens the next checkpoint. Repeating a successful submission keeps the original reward.
4. Open **Concept** for the explanation and example, or **Tutor** for progressive hints. Solutions are available on request.
5. Use **Player Profile** to register the current guest explorer. Store the single-use recovery code privately. **Settings** includes the featured world, sound, motion and theme.

| World | Gameplay | Published missions |
| --- | --- | ---: |
| Python · Robot Adventure | Navigation, sampling and route decoding | 8 |
| C · Memory Engineer | Addressed writes, register values and pointer calibration | 7 |
| C++ · Kingdom Builder | Building orders, finite timber and lot allocation | 7 |
| Java · Automation City | Passenger thresholds and traffic signals | 7 |
| JavaScript · Interactive World | Event dispatch, sensors and duplicate suppression | 7 |
| SQL · Database Detective | Filtering, aggregation, evidence and ranking in SQLite | 7 |

Each world includes a repair mission with a deliberately incorrect starter. Later scenarios vary inputs and datasets. The practice arena selects reviews and recommendations from the learner's progress, recent errors and hint use.

## Execution modes

| Language | Local teaching mode | Configured native worker |
| --- | --- | --- |
| Python | Monty with bounded memory and time, virtual input and the rover API | CPython with the same rover commands |
| JavaScript | QuickJS-NG with bounded memory, time and asynchronous jobs | Node.js |
| SQL | Fresh in-memory SQLite ledger and a restricted query authorizer | Same SQLite adapter |
| C | Parsed beginner subset with integers, loops, branches, input/output and simple integer pointers | GCC, C17 |
| C++ | Parsed beginner subset with integer control flow and stream I/O | G++, C++20 |
| Java | Parsed Main entry point with integers, control flow, arguments and output | JDK compiler and JVM |

The C-family teaching interpreter rejects unsupported syntax and exposes a bounded source-level variable trace. The game timeline is available in every world. The full native compiler path requires a Linux worker with gVisor. [Architecture and security](docs/architecture.md)

## Content administration

Register a named account, then run the operator command on the server using its database configuration.

~~~powershell
.\.venv\Scripts\python.exe -m backend.admin your_explorer_name
~~~

Reload the profile and open **Level Studio**. Clone a mission, paint a rover map, edit objectives and fixtures, test the reference solution and publish a revision. A publication runs all reference scenarios on the execution worker. Existing jobs retain their original mission version. Use `--revoke` to remove studio access.

## Develop and verify

Install `requirements-dev.txt` in the virtual environment. For live frontend development, run the API on port 8000 and `npm run dev` in a second terminal. Vite proxies API requests.

~~~sh
npm run build
python -m playwright install chromium
python -m pytest -q
~~~

Tests create private temporary databases. The browser suite covers editing, submission, XP, reload, tutor hints, search and responsive layouts. The optional native integration suite runs with `VERIFY_NATIVE=1` on a host with the configured runner. Native tests are reported as skipped elsewhere.

Interactive API documentation is available at [localhost /docs](http://127.0.0.1:8000/docs), with the [OpenAPI schema](http://127.0.0.1:8000/openapi.json). Mutating operations require the `X-CodeVerse: 1` request header and a learner session cookie where applicable.

[Deployment and operations](docs/operations.md) · [Architecture and security](docs/architecture.md) · [Curriculum roadmap and delivery status](ROADMAP.md)

=======
# CodeVerse
>>>>>>> b0977d369c63cd8c34344490b86b9bd1e0b940db
