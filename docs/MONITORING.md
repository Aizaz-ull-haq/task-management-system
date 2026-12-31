# Monitoring and fixing the live site

| Tool | What it does | Cost |
|---|---|---|
| `/health` | Shows the status, the version and whether the database works | Free |
| App Service health check | Azure calls `/health` every minute | Free |
| Alert `alert-site-unhealthy` | Shows an alert in Azure Monitor when the health check fails | About $0.10 a month |
| Log Analytics `log-task-management` | Keeps app, web request and platform logs for 30 days | Free allowance, capped at 0.1 GB a day |
| `availability.yml` | Checks the site from outside Azure every 30 minutes | Free |

## Look at the logs

```powershell
# Live logs
az webapp log tail -g rg-task-management -n tms-flask-bc4198
```

In the Azure portal, open the web app, choose **Logs**, and run:

```kusto
AppServiceHTTPLogs
| where TimeGenerated > ago(1d)
| summarize Requests = count(), AverageMs = avg(TimeTaken) by ScStatus
```

```kusto
AppServiceConsoleLogs
| where TimeGenerated > ago(1h)
| project TimeGenerated, ResultDescription
| order by TimeGenerated desc
```

## Common problems

| Problem | Where to look | Usual fix |
|---|---|---|
| A test fails | The Test step or Testing stage | Fix the code or test, then push again |
| Docker Hub refuses the push | The push step | Replace the Docker Hub token |
| Azure sign-in fails | The Azure step | Check the identity and its role on the web app |
| Verification times out | `az webapp log tail` | Check the port, settings and image tag, or roll back |
| `/health` says `database: error` | App console logs | Check `DATABASE_PATH` and the `/home` storage setting |

## Roll back

Find an older tag on Docker Hub, then use one of these:

- **GitHub Actions:** Actions > Deploy > Run workflow > enter the tag.
- **Jenkins:** main > Build with Parameters > enter the tag in `ROLLBACK_TAG`.

Both check that the image exists, deploy it, and wait until `/health` shows that
version. A rollback changes the code that runs. It doesn't change the saved data.
