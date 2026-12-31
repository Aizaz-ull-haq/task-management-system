# Task Management System

A small Flask web app for managing personal tasks. It is a cloud computing group
project: the app is kept simple, and the focus is on Git, Docker, Jenkins, GitHub
Actions and Microsoft Azure.

## Features

- **Login:** register, sign in and sign out, with hashed passwords
- **Tasks:** create, list, edit and delete your own tasks
- **Categories:** planned, see issue #4
- **Search and filters:** planned, see issue #5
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

## Settings

All settings are environment variables. Never commit real secret values.

| Name | Meaning | Default |
|---|---|---|
| `SECRET_KEY` | Signs the session cookies | A temporary random value |
| `DATABASE_PATH` | Where the SQLite file is saved | `instance/tasks.db` |
| `APP_VERSION` | Version shown by `/health` | `dev` |
| `COOKIE_SECURE` | Set to `1` when the site uses HTTPS | `0` |

## How we work

1. Pick an Issue and create a branch, for example `feature/categories`.
2. Commit small steps with clear messages.
3. Open a pull request that says `Closes #<issue number>`.
4. A teammate reviews it, then it is merged into `main`.
