# Requirement checklist

Status on 1 January 2027. "Needs the team" means a person has to do it.

## Assignment steps

| Step | Status | Evidence or what is missing |
|---|---|---|
| 1. Web app with 2 to 3 modules | Done | Login, tasks, categories (Haroon, #28), search and filters (Faizan, #29) |
| 2. GitHub repository, README, collaborators | Done | Haroon and Faizan have joined. Maimoona's GitHub username wasn't found |
| 3. Git commands, branches, merge conflict | Done | Conflict in pull request #18 |
| 4. Issues, project board, pull requests | Done | 11 Issues and a public board |
| 4. Review other members' code | **Not done** | Changes were tested with Claude Code and merged without teammate review because of time. #28 has one approval without comments, added after the merge |
| 5. Docker: build, run, logs, push, run elsewhere | Done | Azure runs the image from Docker Hub |
| 6. Jenkins in Docker, credentials, automatic trigger | Done | Checks GitHub every 2 minutes |
| 7. Jenkinsfile with all 8 stages | Done | Builds 2, 3 and 4 of `main` deployed to Azure |
| 8. GitHub Actions CI and deployment | Done | `ci.yml` and `deploy.yml` |
| 9. Azure setup | Done | App Service in Malaysia West |
| 10. Both pipelines deploy the same app | Done | `/health` shows which pipeline released it |
| 11. Scenarios A, B and C | Done on both | Pull requests #22 to #26 |
| 11. Scenario D, rollback | Done on both | Jenkins builds 6 and 7, and Deploy runs 9 to 11 |
| 12. Monitoring and availability | Done | Health check, alert, logs and `availability.yml` (passed when run by hand) |
| Contributions from every member | **Partly done** | Aizaz, Haroon and Faizan have commits on `main`. Maimoona has none |

## Demonstration steps

| Steps in the brief | Status |
|---|---|
| 1 to 15 | Ready: `DEMO-GUIDE.md` has a script for each one |
| Practice run by the whole team | **Needs the team** |

## The 15 submission items

| # | Item | Where |
|---|---|---|
| 1 | GitHub repository | https://github.com/Aizaz-ull-haq/task-management-system |
| 2 | Docker Hub image | https://hub.docker.com/r/aizazullhaq/task-management-system |
| 3 | Live application | https://tms-flask-bc4198.azurewebsites.net |
| 4 | Dockerfile | [Dockerfile](../Dockerfile) |
| 5 | Jenkinsfile | [Jenkinsfile](../Jenkinsfile) |
| 6 | Workflow files | [.github/workflows](../.github/workflows) |
| 7 | Jenkins screenshots | `screenshots/phase-6-jenkins` and `phase-8-scenarios` in the submission folder |
| 8 | GitHub Actions screenshots | `phase-5-github-actions` and `phase-8-scenarios` |
| 9 | Azure deployment screenshots | `phase-4-azure` and `phase-9-monitoring` |
| 10 | Failed pipeline screenshots | `phase-8-scenarios`, files that start with B |
| 11 | Architecture diagram | [architecture.png](diagrams/architecture.png) |
| 12 | Jenkins diagram | [jenkins-pipeline.png](diagrams/jenkins-pipeline.png) |
| 13 | GitHub Actions diagram | [github-actions-pipeline.png](diagrams/github-actions-pipeline.png) |
| 14 | Project report | [Project-Report.docx](Project-Report.docx) |
| 15 | Contribution details | Report, section 14 |
