# Deployment and rollback test: 24 December 2026

Run on a temporary `t3.micro` EC2 server (Ubuntu 24.04, Mumbai), set up with `scripts/setup-ec2.sh`. Times are IST.

| Time | Event |
|---|---|
| 18:58 | Nginx and Docker running, no app deployed: the site returns 502 |
| 18:58:45 | Commit `2025908` pushed to `main` |
| 19:00:15 | New container started on the server; smoke test through Nginx passed |
| 19:01:01 | Wrong image deployed on purpose |
| 19:01:39 | Health check failed, previous version restored and healthy |

## Deployment

All three stages passed. From the start of the tests to the end of the deployment took 85 seconds: test 16 s, build and push 32 s, deploy 24 s, plus waiting time between jobs.

![Pipeline run](images/pipeline.jpg)

Before and after. The version on the page is the commit that was pushed:

![Before the first deployment](images/before-deploy.jpg)
![After the deployment](images/live-site.jpg)

The same image on Docker Hub, tagged with the commit:

![Docker Hub tags](images/docker-hub-tags.jpg)

## Rollback

`nginx:alpine` was deployed as a stand-in for a broken release, because nothing in it listens on port 8000. Shortened output:

```text
$ deploy-app nginx alpine
==> Pulling nginx:alpine
==> Starting nginx:alpine
curl: (56) Recv failure: Connection reset by peer      (15 attempts)
!! New container failed its health check
==> Rolling back to samarth9299/cicd-demo:2025908
==> Rollback OK
exit code: 1
```

The script exits with an error after a rollback, so the pipeline would show the release as failed.

## What the test showed

- **A failed release still causes downtime.** The old container is removed before the new one is checked, so the site was down for about 38 seconds. Running two containers and switching Nginx between them (blue-green) would avoid that.
- **HTTPS was not tested**, because it needs a domain name.
- **SSH had to be open to GitHub's runners**, which use changing addresses. AWS Systems Manager would remove the need for an open SSH port.

## Rebuilding the server

The first server was deleted after the test. A second one was then created and set up by `scripts/setup-ec2.sh` at first boot, with no manual installation. Only the `EC2_HOST` secret had to change.

Before the pipeline ran, Nginx was up with no app behind it:

![New server before the deployment](images/rebuild-before.jpg)

Commit `9f8be52` was then pushed, and the pipeline deployed it to the new server in 1 minute 35 seconds:

![Pipeline run for the rebuilt server](images/rebuild-pipeline.jpg)
![Live site on the rebuilt server](images/rebuild-live.jpg)
