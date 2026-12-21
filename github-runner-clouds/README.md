# Where 57 GitHub-hosted jobs ran

Post: [What is cloud computing, seen from inside a rented machine](https://fullbytedeveloper.com/blog/what-is-the-cloud).

On 2026-12-20 we ran 57 `ubuntu-latest` jobs from a private repository on a GitHub Free account. GitHub prints the cloud and region at the top of each job's log.

## Count from our logs

```bash
cd github-runner-clouds
bash count.sh
bash pool-summary.sh logs/run-04.log
```

`count.sh` prints 52 jobs on Azure and 5 on AWS, then the start times of both runs of 22 jobs. In each run, 20 jobs started within 12 seconds and the last 2 waited for the first ones to end.

## Run it on your account

Copy a file from `workflows/` into `.github/workflows/` in a repository of yours and push it to the default branch. `whose-computer.yml` runs on every push. Start the other three from the Actions tab, or with `gh workflow run cloud-pool.yml`.

`cloud-pool.yml` starts 22 jobs of about a minute each. GitHub rounds each job up, so in a private repository one run counts as about 44 minutes.

To count your own run, save its log with `gh run view RUN_ID --log` and look for the lines `Cloud:` and `Region:`.

## Files

| Workflow | Runs in `logs/` |
|---|---|
| `cloud-explore.yml`, one job that describes its machine | run-01 |
| `cloud-twice.yml`, a second job looks for the first one's file | run-02 |
| `cloud-pool.yml`, 22 jobs at once | run-03, run-04 |
| `whose-computer.yml`, the workflow printed in the post | run-05, run-06, run-07, run-08, run-09 |

`logs/jobs.tsv` has the created, started and completed times of all 57 jobs, from GitHub's API.

## What was cut

- The job logs keep the `Cloud` and `Region` lines and what our commands printed. The rest of GitHub's setup and cleanup output is gone, and so are the commands it echoes.
- Virtual machine ids are cut to their first 8 characters.
- GitHub's run ids are replaced by `run-01` to `run-09`, in the order the runs started.
- The runner's name is cut from the first log and from `jobs.tsv`, along with the commit id.
- Three workflows ran on a push to a test branch. Here they start by hand instead, and `cloud-explore.yml` no longer prints the runner's name.
- The first run of 22 used a version of `cloud-pool.yml` without the `vendor` line, so its log has none.
- The post also gives the times of our pushes, the billing API's answer and a check on our own laptop. Those outputs aren't here.

The address `169.254.169.254` in the workflows is the metadata service that Azure and AWS offer inside every virtual machine. It is the same for everyone.
