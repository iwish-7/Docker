<div align="center">

# Your Notes

### Keep the little things close.

A simple notes app built with **Flask, MySQL and Docker**, deployed on an **AWS EC2** server.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?style=flat-square&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Docker](https://img.shields.io/badge/Docker-Containers-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![AWS](https://img.shields.io/badge/AWS-EC2-FF9900?style=flat-square&logo=amazonaws&logoColor=white)](https://aws.amazon.com/ec2/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/features/actions)

</div>

---

## The idea

I wanted to take what I knew about Docker beyond running containers on my laptop and use it to put an actual application on the internet.

My earlier **Flask + MySQL + Docker Compose** project was the starting point. It taught me how to connect containers over a Docker network, let Flask communicate with MySQL through a service name, and keep database data in a named volume. That made the next step much easier: taking the same kind of application, putting it on an AWS EC2 server, and learning how to deploy, secure, update and maintain it.

That next step became **Your Notes**.

**Open the live app: https://your-notes.duckdns.org**

<sub>*(Live until **June 14, 2027** — hosted on AWS during my Free Tier period)*</sub>

## What it does

- Anyone can open the site and read the notes.
- Only the admin can log in to add, edit or delete notes.
- Notes are stored in MySQL and persist across container restarts.
- The app is served over HTTPS through Nginx and a DuckDNS domain.

## How it fits together

```mermaid
flowchart TD
    A[Visitor's browser] --> B[DuckDNS domain]
    B --> C[Nginx reverse proxy<br/>HTTPS / TLS]
    C --> D[Flask + Gunicorn<br/>Docker container]
    D --> E[MySQL<br/>Docker container]
    E --> F[(db_data volume)]
```

Nginx receives public web traffic and forwards it to Flask inside the server. Flask talks to MySQL over the private Docker Compose network. MySQL stores its data in a named volume, so recreating a container does not automatically erase the notes.

## Built with

| Part | Tools | What they handle |
|---|---|---|
| Application | Python, Flask, Gunicorn | Serves the notes app and its routes |
| Database | MySQL, PyMySQL | Stores notes and application data |
| Containers | Docker, Docker Compose | Runs the web app and database as separate services |
| Cloud server | AWS EC2, Ubuntu | Hosts the application |
| Domain & HTTPS | DuckDNS, Nginx, Certbot, Let's Encrypt | Domain routing, reverse proxy and TLS certificate |
| CI/CD | GitHub Actions, Docker Hub | Builds and publishes updated app images |
| Automation | Bash, cron | Checks for new releases and deploys them on the server |

## How deployment works

A code push to `main` starts the GitHub Actions workflow. It builds the Docker image and pushes it to Docker Hub with a tag based on that commit. The EC2 server checks for a newer commit on a schedule and, when it finds one, pulls the matching image and updates the web container.

```mermaid
flowchart LR
    A[Push to GitHub] --> B[GitHub Actions]
    B --> C[Build Docker image]
    C --> D[Push image to Docker Hub]
    D --> E[EC2 checks for new commit]
    E --> F[Pull commit-tagged image]
    F --> G[Update web container]
    G --> H[Health check]
    H -->|Pass| I[Keep new release]
    H -->|Fail| J[Restore previous image]
```

The EC2 polling job runs every five minutes, so a new version may take a few minutes to appear. The database container is kept separate from the web update, so deploying a new app image does not require recreating the database service.

## What I got hands-on with

This project taught me how the pieces fit together on a real server, not just what each tool is called.

- **Linux & server administration** — connecting to an Ubuntu server over SSH, installing packages, managing files and permissions, editing service configuration, and running shell scripts.
- **AWS & cloud networking** — launching EC2, selecting the right machine architecture, setting inbound security-group rules, and understanding why public ports and private service ports should be treated differently.
- **Docker & containerisation** — writing a Dockerfile, choosing a slim base image, using build-layer caching, tagging images, and managing multiple services with Compose.
- **Container networking & storage** — connecting Flask to MySQL by service name, separating services, configuring environment variables, and persisting database files with a named volume.
- **DNS, reverse proxy & HTTPS** — pointing a DuckDNS domain at the server, configuring Nginx to forward requests, setting up TLS with Certbot and Let's Encrypt, and checking certificate renewal.
- **CI/CD with GitHub Actions** — writing workflow YAML, configuring triggers, jobs, runners and steps, using actions, and storing registry credentials as GitHub Secrets.
- **Image publishing & release automation** — building images in CI, pushing them to Docker Hub, using commit-specific image tags, and having EC2 check for updates with Bash and cron.
- **Deployment reliability** — checking container health before accepting a release and keeping the previous image available for rollback.
- **Application security** — implementing admin authentication, password-hash verification, session handling, CSRF protection, and read-only access for visitors.
- **Debugging real deployment issues** — tracing problems with missing `.env` files, case-sensitive filenames, AMI architecture, security-group rules, and network connectivity.

## Run it locally

You will need Docker and Docker Compose installed. Create a `.env` file in the project folder with the required variables, then start the services:

```bash
docker compose --env-file .env -f Docker-compose.yaml up -d --build
```

The `.env` file should define:

```env
DB_ROOT_PASSWORD=your_root_password
DB_NAME=notesdb
DB_USER=notes
DB_PASSWORD=your_database_password
FLASK_SECRET_KEY=your_long_random_secret
ADMIN_PASSWORD_HASH=your_werkzeug_password_hash
```

Use your own values. **Never commit `.env` or real credentials to Git.** The admin password should be stored as a Werkzeug password hash, not as plain text.

## Things I want to improve

These are planned improvements, not features currently claimed as complete.

| Planned improvement | What it would add |
|---|---|
| **Database backups & recovery** | Schedule MySQL backups, keep a copy away from the EC2 instance, and test restoring it. This protects notes if the server or database is lost. |
| **Monitoring & logging** | Collect useful application and server logs, monitor uptime and CPU, memory and disk usage, and add alerts when something goes wrong. |
| **Security & cost optimisation** | Review access and secret handling, keep packages updated, add AWS budget alerts, and clean up resources that are no longer needed. |
| **Database-aware health check** | Make `/health` check MySQL connectivity as well as whether Flask is responding. |
| **Automated tests** | Run application and database tests in GitHub Actions before publishing a new image. |
| **Faster deployments** | Replace the five-minute polling cycle with an event-driven deployment process. |

---

<div align="center">

*Built as a hands-on project to learn how an application is packaged, secured, deployed, and maintained on a cloud server.*

</div>
