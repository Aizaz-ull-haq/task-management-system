# Demo guide

Practise this once from start to finish. Every team member should be able to
explain every step.

## Before the demo (15 minutes early)

1. Close other apps. The laptop has only 8 GB of memory.
2. Start Docker Desktop and wait for "Engine running".
3. In PowerShell: `cd D:\Projects\task-management-system`, then `docker compose -f jenkins/docker-compose.yml up -d`
4. Sign in at http://localhost:8080 (user `admin`).
5. Open these tabs: the repository, its Actions page, the project board, Docker
   Hub, the Azure portal and https://tms-flask-bc4198.azurewebsites.net/health
6. Run `git switch main` and `git pull`.

Pipelines take a few minutes. Start a run, then explain the files while it works.

## The project in 30 seconds

> "Our app is a simple task manager. The real project is how it gets to the
> internet. We push code to GitHub. A pipeline tests it, packs it into a Docker
> image, stores the image on Docker Hub and tells Azure to run it. We built that
> pipeline twice: with Jenkins and with GitHub Actions."

## Script for each demo step

| # | Show | Say |
|---|---|---|
| 1 | Live site: register, add a task | "It has login, tasks and a health page. Passwords are stored as hashes, and users only see their own tasks." |
| 2 | Repository, README, Issues, board | "Each piece of work started as an Issue and was merged through a pull request." |
| 3 | Pull request #18 and `git log --graph --oneline` | "Two branches changed the same README line. Git couldn't choose, so we edited the file, kept both ideas, and committed the result." |
| 4 | `Dockerfile`, Docker Hub tags | "The Dockerfile is a recipe. It installs the packages, copies the code and runs as a normal user, not root. Each tag is a commit ID, so we know exactly which code is inside." |
| 5 | Jenkins dashboard | "Jenkins runs in Docker on our laptop. GitHub can't reach a laptop, so Jenkins checks GitHub every 2 minutes instead of using a webhook." |
| 6 | Jenkins: open `main` > Build Now | "Each box is one stage. If one fails, the later ones don't run." |
| 7 | `Jenkinsfile` | "The pipeline is code in our repository, so changes to it are reviewed too. Secrets come from Jenkins's credential store." |
| 8 | Actions page, the latest Deploy run | "The same steps, but on a computer GitHub gives us for a few minutes." |
| 9 | `ci.yml` and `deploy.yml` | "`on` is the trigger, `jobs` run on a runner, and `steps` are the commands. `needs` makes one job wait for another." |
| 10 | Azure portal: resource group, web app | "App Service runs our container, so we don't manage a server. The database is in `/home`, which survives restarts." |
| 11 | `/health` | "This shows the version that is running and which pipeline built it." |
| 12 | Make a change (steps below) | "I only push code. Everything after that is automatic." |
| 13 | Failed test (steps below) | "The test failed, so nothing was published and the live site didn't change." |
| 14 | Rollback (steps below) | "Old images are still on Docker Hub, so going back means running an older tag." |
| 15 | The comparison table below | "Both work. They suit different teams." |

## Step 12: a change that deploys itself

```powershell
git switch main; git pull
git switch -c demo-change
# Change the footer text in app/templates/base.html, for example "Version" to "Release"
git add .
git commit -m "Change the footer text"
git push -u origin demo-change
```

Open the pull request on GitHub, wait for the green check, and merge it. Watch the
Actions page (or Jenkins), then refresh `/health` until the version changes.

`deploy-target.txt` decides who deploys: `github` or `jenkins`.

## Step 13: a failed test

1. Create a branch that starts with `scenario-`, so Jenkins builds it too.
2. In `tests/test_health.py`, change `== 200` to `== 201`. Commit and push.
3. Open a pull request. Show the red cross, open the log and find the line that
   starts with `E`. In Jenkins, show the failed Testing stage.
4. Change it back, push again and show both turning green.

You can also show pull request #23, where we did this for real.

## Step 14: a rollback

1. Copy an older tag from Docker Hub.
2. GitHub Actions: Actions > Deploy > Run workflow > paste the tag.
   Jenkins: main > Build with Parameters > paste it in `ROLLBACK_TAG`.
3. Refresh `/health` until it shows the older version.
4. Go back to the newest version in the same way, using the newest tag.

## Jenkins and GitHub Actions compared

| | Jenkins | GitHub Actions |
|---|---|---|
| Where it runs | On our own machine | On GitHub's machines |
| Setup | We install, update and secure it | Ready with the repository |
| File | `Jenkinsfile` (Groovy) | `.github/workflows/*.yml` (YAML) |
| Trigger here | Checks GitHub every 2 minutes | Starts at once on push |
| Azure sign-in here | An app secret stored in Jenkins | OIDC, no stored Azure password |
| Good for | Full control and private networks | Projects already on GitHub |
| Weak point | Stops when the laptop is off | Depends on GitHub |

## Words to know

- **CI (continuous integration):** every change is tested automatically.
- **CD (continuous deployment):** tested changes are released automatically.
- **Image:** a packed copy of the app. **Container:** a running image.
- **Virtual machine and container:** a virtual machine has its own full operating
  system. Containers share one, so they are smaller and start faster.
- **Controller and agent (Jenkins):** the controller plans the work and an agent does
  it. Ours is small, so the controller does both jobs.
- **Freestyle and Pipeline (Jenkins):** Freestyle is set up by clicking in the web
  page. A Pipeline is written in a file and kept in Git.
- **OIDC:** GitHub proves to Azure who it is with a short-lived token.
- **Managed identity:** an account in Azure for software instead of a person.

## Likely questions

1. **Why don't the two pipelines clash?** `deploy-target.txt` names one of them for
   each commit. Both also check that the commit is still the newest on `main`.
2. **What if verification fails?** The run turns red, but the new image is already
   set, so we roll back to the last good tag.
3. **Why SQLite?** It needs no server and costs nothing. A bigger app with more than
   one server would use a separate database.
4. **Where are the secrets?** In GitHub Secrets, Jenkins credentials and Azure app
   settings, and never in the repository.
5. **How do you know the site is up?** Azure calls `/health` all the time, an alert
   watches the result, and a workflow checks from outside every 30 minutes.
6. **What does it cost?** About $12.50 a month, nearly all for the App Service plan.

## After the demo

- Stop Jenkins: `docker compose -f jenkins/docker-compose.yml stop`
- The Azure plan costs money until it is deleted. When the marks are final, delete
  only the resource group `rg-task-management`, and the Azure identity
  `sp-jenkins-task-management`.
