# Jenkins

Jenkins runs in Docker on a laptop, so GitHub can't reach it with a webhook.
Instead, Jenkins checks GitHub every 2 minutes and builds branches that changed.

```powershell
docker compose -f jenkins/docker-compose.yml up -d --build   # start
docker compose -f jenkins/docker-compose.yml stop            # stop, keeps all data
```

Open http://localhost:8080. The job is created from `job.xml`. It watches `main`
and branches that start with `scenario-`.

The pipeline needs these entries in **Manage Jenkins > Credentials**:

| ID | Type | Use |
|---|---|---|
| `dockerhub` | Username and password | Docker Hub user and access token |
| `azure-deployer` | Username and password | Azure app ID and secret, allowed to change only this web app |
| `azure-tenant` | Secret text | Azure tenant ID |

Jenkins can control the laptop's Docker, so keep it private: the port is only open
on `127.0.0.1`.
