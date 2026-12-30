## CREATING A NEW SECURITY GROUP(AWS) / LIST(OCI)

![Security Grp ss](<SS\Screenshot 2026-12-18 150050.png>)
Custom TCP (port 5000): Allows TCP traffic only through a specified port

*All TCP*: Allows TCP traffic through every port (0–65535). We do not need traffic through every port, just the port where our FLASK application is running (5000)

SOURCE specifies the inbound traffic that is allowed to reach instances associated with the security group

## Selecting the right Architecture in AMI (while creating a new Instance)

![AMI ss](<SS\Screenshot 2026-12-18 152029.png>)
![Diff between x64 and arm](<SS\Screenshot 2026-12-18 152306.png>)

## Using EC2 Instance connect

WHY? The Connect step establishes a remote terminal session between your laptop/browser and your EC2 instance.

Why it's important:
- Your EC2 instance is a separate computer running in AWS.
- You need a way to interact with its operating system.
- Through SSH/EC2 Instance Connect, you can execute commands, install Docker, clone GitHub repositories, configure services, and troubleshoot errors.

## Error for not enabling Port 22 for SSH (while Connecting an Instance)

![Error for not enabling Port 22 (for SSH)](<SS\Screenshot 2026-12-18 185715.png>)

## Installing Docker and Docker Compose

```bash
sudo apt update
sudo apt install -y curl
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo docker run hello-world
docker compose version
```
## Error while running docker compose

![Error while running docker compose](<SS\Screenshot 2026-12-19 114638.png>)

My file is named Docker-compose.yaml with a capital D. Instead we can use 
```bash
sudo docker compose -f Docker-compose.yaml up -d --build
```

## Error while running docker compose AGAIN

![Error while running docker compose AGAIN](<SS\Screenshot 2026-12-19 124734.png>)

The error happens because .env exists in the local VS Code workspace (my comp, which is hidden on the cloned repo of the EC2 server due to .gitignore). It is not on the EC2 server (ubuntu@ip-172-31-41-221) where docker compose is running

*Fix: Create .env directly on the EC2 server*

##Auto-Deployment_of_an_app\NOTES\SS\Screenshot 2026-12-19 162931.png

## Allowing inbound traffic of IPv6 version only threw an error on my other device
I allowed only inbound traffic of IPv6 version therefore i wasn't able to access the webpage on my other devices via IPv4 address
![allowing inbound traffic of IPv6 version only](<SS\Screenshot 2026-12-19 162931.png>)

## Using DuckDNS 

DuckDNS is a free Dynamic DNS (DDNS) service.

- DNS (Domain Name System): Converts domain names into IP addresses
- Dynamic DNS: Automatically updates the domain's IP address when it changes

![DuckDNS setup seps](<SS\Screenshot 2026-12-22 002720.png>)

## Install and configure Nginx (reverse proxy)
- Configure Nginx to accept HTTP requests on port 80
- Forward those requests to your application running on port 5000

A reverse proxy is a server that sits in front of one or more backend applications, accepts incoming client requests (usually on ports 80 or 443), and forwards them to the right internal service.

### What It Actually Does for Your App

* Domain routing: Host multiple apps on one EC2 instance—for example, `app.duckdns.org` to port `3000` and `api.duckdns.org` (or `/api/`) to port `8000`.
* HTTPS termination: Handles TLS certificates at the edge so your app can stay simple over local HTTP.
* Security & isolation: Keeps app ports closed to the public internet.
* Load balancing: Spreads traffic across multiple containers or instances and lets you switch backends without changing DNS.

![Nginx configuration](<SS\Screenshot 2026-12-22 010117.png>)

Install Nginx on Ubuntu:

```bash
sudo apt update && sudo apt install -y nginx
```

Create the reverse proxy site configuration at `/etc/nginx/sites-available/duckdns-app`:

```nginx
server {
    listen 80;
    server_name yourname.duckdns.org;

    location / {
        proxy_pass [http://127.0.0.1:3000](http://127.0.0.1:3000);
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site, test the configuration, and reload Nginx:

```bash
sudo ln -s /etc/nginx/sites-available/duckdns-app /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```
## Install Certbot AND Obtain your SSL certificate

What is Certbot?
- Certbot is a tool that obtains and installs SSL/TLS certificates from Let's Encrypt.
- It also configures Nginx to use those certificates.

Install and make Certbot accessible as a normal command:

```bash
sudo snap install --classic certbot
sudo ln -s /snap/bin/certbot /usr/local/bin/certbot
```

Run and test that renewal works:

```bash
sudo certbot --nginx -d your-notes.duckdns.org
sudo certbot renew --dry-run
```
Remove the inbound port 5000 rule from your AWS Security Group.

Keep:
- Port 22 — SSH (your IP only).
- Port 80 — HTTP (redirects to HTTPS).
- Port 443 — HTTPS (public).

The Nginx reverse proxy will continue communicating with your app on port 5000 internally.

# CI/CD

Whenever you make a change to your application, you have to:
1. Update your code.
2. Push the changes to GitHub.
3. Connect to your AWS EC2 instance.
4. Pull the latest code.
5. Rebuild your Docker image.
6. Restart your containers.
7. Check whether the application works.

This is a manual deployment process. Our goal is to automate this entire process.

## CI

Continuous Integration means frequently integrating code changes into a shared repository and automatically checking those changes. 

Purpose: Identify problems early rather than discovering them after deployment

## CD

CD can mean two related things:

Continuous Delivery: Code is automatically built, tested and prepared for deployment, but a human may need to approve the actual production release.

Continuous Deployment: Every change that passes the required checks is automatically deployed to production without manual approval.

## GitHub Actions

GitHub Actions is an automation platform provided by GitHub. It allows you to automate tasks in the repository whenever certain events happen.

Inside the GitHub repository, there is a special directory, .github/workflows/ directory contains the workflow files. These files are written in YAML. *(YAML is a human-readable format used to represent structured configuration)*

## Workflow

A workflow is an automated process defined in a YAML file, like a complete automation pipeline.

A workflow is generally made up of:
1. Trigger — when should it run?
2. Jobs — what tasks should be performed?
3. Steps — what individual operations should happen?

### 1. Events and Triggers

A trigger determines when a workflow should execute.

Common GitHub Actions triggers:

| Trigger | Meaning |
| --- | --- |
| push | Someone pushes code |
| pull_request | A pull request is opened or updated |
| workflow_dispatch | Someone manually starts the workflow |
| schedule | Workflow runs at a scheduled time |
| release | A GitHub release event occurs |

Suppose you want GitHub Actions to run whenever you upload new code. We use the push event.
Example 1: Push trigger

```yaml
on:
  push:
    branches:
      - main
```
## 2. Jobs and Runners

A job is a collection of steps that perform a particular task. Each job runs on a machine called a Runner. *(A runner is the machine that executes your workflow. GitHub provides machines called GitHub-hosted runners)*

Example: Defining a Job and Runner

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
```

Jobs run in parallel by default, unless you specify dependencies using the `needs` keyword.

```yaml
jobs:
  build:
    runs-on: ubuntu-latest

  deploy:
    needs: build
    runs-on: ubuntu-latest
```

This tells GitHub that the `deploy` job must wait for the `build` job to succeed before starting.

## 3. Steps
Steps are individual operations performed inside a job. There are two important keywords:

`run` executes a shell command on the runner

`uses` runs a reusable GitHub Action

Example:

```yaml
jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Download repository
        uses: actions/checkout@v4

      - name: Check Docker version and Build Docker image
        run: |
             docker --version
             docker build -t notes-app 
```

*(uses: actions/checkout@v4)* An Action is a reusable component that performs a particular task. For example:

| Action | Purpose |
| --- | --- |
| actions/checkout | Downloads your repository |
| docker/setup-buildx-action | Sets up Docker Buildx |
| docker/login-action | Logs in to a container registry |
| docker/build-push-action | Builds and pushes Docker images |

## GitHub Secrets

GitHub Secrets are encrypted values that you can store in your repository, organization or deployment environment. Your workflow can access these values when it runs. It is very important for security as we need to store sensitive information like:

- Docker Hub username.
- Docker Hub access token.
- AWS EC2 public IP.
- SSH private key.
- API keys, where required.

For example, suppose you create a secret called:

```bash
DOCKERHUB_TOKEN
```

You can reference it like this:

```bash
${{ secrets.DOCKERHUB_TOKEN }}
```

To store repository secrets:

GitHub Repository -> Settings -> Secrets and variables -> Actions -> New repository secret

![.env vs Github secrets](<SS/Screenshot 2026-12-24 150403.png>)

## Slim in a Dockerfile

```Dockerfile
FROM python:3.12-slim
```

A standard Docker image (like python:3.12) ships with extra tools (**compilers, curl, git and man pages**) that are useful during development, but unnecessary when actually running an app in production. A slim image (python:3.12-slim) strips those extras out to make the image smaller for faster downloads and less disk space

### What each omitted item actually means

 - **Compilers (gcc, g++, make):** Tools that turn C/C++ source code into machine code. You only need them if a library has to be compiled from source during pip install instead of downloading a prebuilt wheel.
 - **curl:** A command-line tool for making HTTP requests. Inside a container, you might miss it if your Dockerfile runs curl to download files or if a HEALTHCHECK calls curl against localhost:5000.
 - **git:** Version-control tooling. Only needed if your image clones a repo during build—which is usually better done outside Docker anyway.
 - **Man pages (man / docs):** Built-in Linux reference manuals. Apps never read them at runtime.

 ## GitHub OIDC

 GitHub OIDC (OpenID Connect) lets your GitHub Actions workflows authenticate to cloud providers—like AWS (for your EC2/ECR deployments) or OCI—using short-lived, automatically rotated tokens instead of storing long-lived static credentials (like AWS_ACCESS_KEY_ID or Docker/cloud passwords) in GitHub Secrets.

 *FOR THIS PROJECT I DIDN'T USE OIDC CAUSE IT REQUIRED UPGRADED VERSION OF THE AWS PROFILE, INSTEAD I USED:*

 ## Automatic deployment using EC2 polling via Bash & Cron

Instead of GitHub Actions connecting to EC2, we'll make EC2 check Docker Hub for new images periodically. 

Trade-off: Deployment can take up to five minutes after a successful image push, rather than happening immediately.

### What Is Going On
Instead of blindly pulling `:latest`, the EC2 instance periodically polls GitHub's API (intended via a 5-minute cron job) to check the latest commit SHA *(SHA stands for Secure Hash Algorithm—a family of cryptographic hash functions that converts data of any size into a fixed-length string)* on the `main` branch. When a new commit appears, EC2 pulls the exact Docker image tagged with that commit SHA from Docker Hub and recreates **only** the `web` container—leaving the MySQL database container untouched.

### Automate it using cron

Cron is a background scheduler on Unix-like systems (including Ubuntu) that runs commands or scripts automatically on a recurring schedule.

```bash
* * * * * command-to-run
│ │ │ │ └── Day of week (0-7; 0 and 7 = Sunday)
│ │ │ └──── Month (1-12)
│ │ └────── Day of month (1-31)
│ └──────── Hour (0-23)
└────────── Minute (0-59)

*/5 * * * * /home/ubuntu/deploy-notes-app.sh >> /home/ubuntu/deploy-notes-app.log 2>&1
```

## Deployment Reliability

We're adding three things:
1. Application health check: Is Flask responding, and can it communicate with MySQL?
2. Docker health check: Docker independently determines whether the web container is healthy.
3. Automatic rollback: If a new deployment fails its health check, EC2 restores the previous working image.

Cureent existing /health endpoint in `app.py` simply returns ok. That checks whether Flask is responding, but doesn't verify MySQL connectivity

```bash
@app.route("/health")
def health():
    return "ok"
```
### Configure Docker health checks

Inside the web service of `Docker-compose.yaml` , add:

```bash
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)"]
      interval: 10s
      timeout: 5s
      retries: 3
      start_period: 15s
```

- Docker checks your application's /health endpoint.
- It repeats the check every 10 seconds.
- Three consecutive failures mark the container unhealthy.
- The initial 15 seconds are allowed for startup.

