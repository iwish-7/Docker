# Your Notes

## Aim

I built **Your Notes** to take my understanding of Docker and multi-container applications beyond local development and put it into practice on a real cloud server.

My previous Flask + MySQL + Docker Compose project helped me understand how containers communicate, how services connect through Docker networking, and how to manage persistent database storage. With those fundamentals in place, I wanted to take the next step: deploy an actual application on AWS and learn what goes into keeping it accessible, secure and updated.

This project allowed me to work with AWS EC2, Nginx, HTTPS, Docker Hub, GitHub Actions and automated deployments. The goal wasn't just to get an application running, but to understand the process of deploying and maintaining it in a real-world environment.

**Live app:** https://your-notes.duckdns.org        *(Live until June 14, 2027 — hosted on AWS during my Free Tier period)*

## What’s inside

- **Flask + MySQL** — the application and its database.
- **Docker Compose** — runs the web app and database as separate services.
- **Nginx + DuckDNS + HTTPS** — connects a domain to the app through a reverse proxy and SSL certificate.
- **Admin login** — protected editing with password hashing, sessions, and CSRF protection.
- **Persistent storage** — notes are kept in a Docker volume across container restarts.

## Skills I worked with

This project gave me hands-on practice with more than just deploying an app:

- **Linux & server administration:** working on an Ubuntu EC2 server over SSH, installing packages, configuring services, managing files and environment variables, and running shell scripts.
- **AWS & cloud networking:** launching EC2 instances, choosing the right AMI architecture, configuring security groups, understanding inbound rules, and checking IPv4/IPv6 connectivity.
- **Docker & containerisation:** writing a Dockerfile, using a slim Python base image, building and tagging images, and running a multi-service application with Docker Compose.
- **Application configuration & storage:** passing configuration through `.env`, keeping secrets out of source control, connecting the web and database services, and using Docker volumes for persistent MySQL data.
- **Networking & DNS:** understanding ports, DNS and Dynamic DNS, pointing a DuckDNS domain to an instance, and keeping the application port private behind a reverse proxy.
- **Nginx & HTTPS:** configuring a reverse proxy, forwarding requests with the appropriate headers, setting up TLS with Certbot and Let's Encrypt, and testing certificate renewal.
- **CI/CD with GitHub Actions:** writing YAML workflows, using triggers, jobs, runners and steps, understanding `run` versus `uses`, managing GitHub Secrets, and publishing Docker images to Docker Hub.
- **Deployment automation:** writing Bash automation, scheduling it with cron, checking the latest GitHub commit, deploying an image tagged with that commit, and avoiding unnecessary changes to the database container.
- **Deployment reliability:** using container health checks, checking a new release before accepting it, and keeping a previous image available for rollback.
- **Flask application security:** setting up admin authentication, password-hash based login, session handling, CSRF protection, and read-only access for visitors.
- **Troubleshooting:** diagnosing deployment issues involving missing environment files, case-sensitive filenames, instance architecture, port rules, and network connectivity.

## Deployment

When code is pushed to `main`, GitHub Actions builds the Docker image and pushes it to Docker Hub (`iwish7/your-notes`). The EC2 instance checks for a new commit on a schedule, pulls the image tagged with that commit, and updates the web container. A health check helps catch a failed release, with rollback to the previous image.

The EC2 polling job runs every five minutes, so a new version may take a few minutes to appear.

## Run it locally

Create a `.env` file with the required values, then start the services:

```bash
docker compose --env-file .env -f Docker-compose.yaml up -d --build
```

The `.env` file should define `DB_ROOT_PASSWORD`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `FLASK_SECRET_KEY`, and `ADMIN_PASSWORD_HASH`. Keep real secrets out of GitHub and never commit your `.env` file.

## Can improve

These are planned improvements, not features to assume are already in place.

| Deferred work | What it would add |
| --- | --- |
| **Database backups & recovery** | Scheduled MySQL backups, an off-instance copy, and a restore test so notes can be recovered after data loss or an instance failure. |
| **Monitoring & logging** | Centralised application and server logs, CPU/memory/disk and uptime monitoring, plus alerts when the app or server has a problem. |
| **Security & cost optimisation** | A wider security review, tighter access and secret handling, regular updates, AWS budget alerts, and cleanup of unused resources. |
| **Database-aware health check** | Extend `/health` to verify the MySQL connection as well as Flask responding. |
| **Faster deployments** | Replace the five-minute EC2 polling cycle with an event-driven deployment approach. |
| **Automated tests** | Run application and database tests in GitHub Actions before publishing a new image. |
---


*Built as a hands-on project to learn how an application is packaged, secured, deployed, and maintained on a cloud server.*
