# Task Management System

A Flask task manager where each user manages their own tasks, built to practise
DevOps. It is a cloud computing group project: the app is kept simple, and the
focus is on Git, Docker, Jenkins, GitHub Actions and Microsoft Azure.

Live site: https://tms-flask-bc4198.azurewebsites.net

## Features

- **Login:** register, sign in and sign out, with hashed passwords
- **Tasks:** create, list, edit and delete your own tasks
- **Categories:** create, rename and delete your own categories, and assign them to tasks
- **Search and filters:** find tasks by words in the title or description, and by status
- **Health check:** `/health` shows the status and the version that is running

## Technologies

Python 3.12, Flask, SQLite, pytest, ruff, Docker, Docker Hub, Jenkins, GitHub
Actions, Azure App Service and Azure Monitor.

## Run it locally

You need Git and Python 3.12.

```powershell
git clone https://github.com/Aizaz-ull-haq/task-management-system.git
cd task-management-system
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m flask --app wsgi run --debug
```

Open http://127.0.0.1:5000. The data is saved in `instance/tasks.db`.
On macOS or Linux, use `python3.12` and `.venv/bin/python`.

Run the checks:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

## Run it with Docker

```powershell
Copy-Item .env.example .env    # then put a long random value in SECRET_KEY
docker build --build-arg APP_VERSION=$(git rev-parse HEAD) -t task-management-system .
docker run -d --name tasks -p 8000:8000 --env-file .env -v tasks-data:/data task-management-system
docker logs tasks              # see the logs
docker stop tasks; docker rm tasks
```

Open http://localhost:8000. The `tasks-data` volume keeps the data when the
container is removed. Images are published at
https://hub.docker.com/r/aizazullhaq/task-management-system, tagged with the commit ID.

## Settings

All settings are environment variables. Never commit real secret values.

| Name | Meaning | Default |
|---|---|---|
| `SECRET_KEY` | Signs the session cookies | A temporary random value |
| `DATABASE_PATH` | Where the SQLite file is saved | `instance/tasks.db` |
| `APP_VERSION` | Version shown by `/health` | `dev` |
| `COOKIE_SECURE` | Set to `1` when the site uses HTTPS | `0` |

## Pipelines

Two pipelines test, build, publish and deploy this app to the same Azure web app:

- **GitHub Actions:** `.github/workflows/ci.yml` checks pull requests and
  `deploy.yml` releases `main`. It signs in to Azure with OIDC, so no Azure
  password is stored.
- **Jenkins:** `Jenkinsfile`, with the setup described in `jenkins/README.md`.

They never deploy at the same time: `deploy-target.txt` contains `github` or
`jenkins`, and only that pipeline deploys the commit. The other one still tests,
builds and publishes its own image. Change the file in a pull request to switch.

Image tags are the commit ID plus the pipeline, for example `<commit>-github`.
`/health` shows the same value, so you can see which pipeline released the site.

See `docs/MONITORING.md` for logs, common problems and rollbacks.

## How we work

1. Pick an Issue and create a branch, for example `feature/categories`.
2. Commit small steps with clear messages.
3. Open a pull request that says `Closes #<issue number>`.
4. A teammate reviews it, then it is merged into `main`.
