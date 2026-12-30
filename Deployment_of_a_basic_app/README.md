# Flask + MySQL + Docker Compose

Flask API talking to a MySQL database, both running in containers on the same Docker network via Compose. Built this to actually understand multi-container setups instead of just reading about them.

## What it does

- Flask app connects to MySQL using `mysql-connector-python`
- Verified end-to-end: browser → Flask → MySQL → JSON response at `/users`

## Stack

- Flask (Python)
- MySQL
- Docker + Docker Compose

## Running it

```bash
docker-compose up --build
```

`docker-compose up --build` reads `docker-compose.yml` automatically (it's the default filename, so it doesn't need to be specified), builds the images, and starts all services.

- `up` — runs in the foreground, keeps going until `Ctrl+C`
- `up -d` — runs detached, in the background
- `down` — stops and removes containers; data survives in the named volume (`db_data`)

Once running, hit:

```
GET /users
```

## Notes on how it's put together

### Docker Compose

`docker-compose.yml` describes the containers and how they connect — replacing what would otherwise be a set of long, manual `docker run` commands.

Containers on the same Compose network reach each other by **service name**, not `localhost`. For example, Flask connects to MySQL using `DB_HOST=db`, where `db` is the service name defined in the Compose file. Compose sets up this internal networking automatically.

### Dockerfile

`COPY <source> <destination>`:
- `.` on the left = the local project folder (build context)
- `.` on the right = the current directory *inside* the container, as set by `WORKDIR`

Order matters — a file has to exist inside the container before any command tries to use it, so `COPY` comes before the `RUN` that depends on it.

Dependencies are copied and installed in a separate step from the rest of the app code:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

This is a caching optimization. Docker skips reinstalling dependencies if `requirements.txt` hasn't changed, even if the app code has. `--no-cache-dir` is unrelated to this — it just skips pip's own download cache to keep the final image smaller.

### YAML, briefly

Both `docker-compose.yml` and `init.sql`-adjacent config live in YAML — a human-readable, indentation-based config format (no braces). `.yml` and `.yaml` are the same format, just two accepted file extensions. It's also what Kubernetes and GitHub Actions use.

## Why this matters going forward

## Why this mattered going forward

This project laid the foundation for my larger **Your Notes** deployment on AWS. The concepts I practised here — multi-container networking, Dockerfile layer caching, environment-based configuration and persistent volumes — became building blocks for running my Flask and MySQL application on an EC2 instance.

My next project took these basics further by adding Nginx, HTTPS, Docker Hub, GitHub Actions and automated deployments. Understanding how containers communicate and manage data locally made it much easier to work with them on a real cloud server.

Going forward, these fundamentals give me a foundation to work with more advanced cloud features and larger container-based deployments.