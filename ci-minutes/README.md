# An npm cache that saved no time on GitHub Actions

Post: [CI minutes](https://fullbytedeveloper.com/blog/ci-minutes).

On 2026-12-20 we timed `npm ci` on GitHub's runners with and without `actions/cache`, for a project of 127 packages. We also ran a job past its time limit and pushed twice to one pull request.

| Setup on `ubuntu-latest` | Restore | `npm ci` | Together | Runs |
|---|---:|---:|---:|---|
| No cache | none | 1.6 to 2.3 s | 1.6 to 2.3 s | run-01, run-02, run-03 |
| Cache hit | 0.5 to 1.6 s | 1.9 to 4.2 s | 3.2 to 4.8 s | run-09, run-10, run-11 |

`run-04` is the first run with the cache on, when there was nothing to restore. `run-05`, `run-12` and `run-13` used the smaller `ubuntu-slim` runner with no cache.

## Read the times from our logs

```bash
cd ci-minutes
grep -H 'real' logs/run-*.log
bash stepspan.sh logs/run-*.log
```

The `real` lines are the `npm ci` times. `stepspan.sh` prints how long each step took, which gives the restore times.

## Run it on your account

1. Copy `cachedemo/` to the root of a repository of yours, and the three files in `workflows/` to `.github/workflows/`. Push to the default branch.
2. Run `gh workflow run cache.yml -f mode=none -f runner=ubuntu-latest` a few times, then the same with `mode=cache`. The first cached run fills the cache.
3. Run `gh workflow run hang.yml` to see a job stopped by `timeout-minutes: 1`.
4. Open a pull request and push to it twice within two minutes. `ci.yml` cancels the first run.
5. Print the steps with `bash steps.sh OWNER/REPO RUN_ID`. It needs the `gh` CLI, signed in.

To time the install on your own machine, run `npm ci` in `cachedemo/`.

`logs/timeout-and-cancel.log` is what `steps.sh` printed for the job that hit its limit, the canceled run and the run that replaced it.

## What was cut

- The run logs keep three steps: the cache restore, the install and the cache save. Checkout, setup and cleanup are gone.
- The name of our private test repository is masked as `REPO`.
- GitHub's run ids are replaced by `run-01` to `run-13`, in the order the runs started.
- `timeout-and-cancel.log` keeps the three runs named above and leaves out the cache runs, whose times are in their own logs.
- `steps.sh` now takes the repository as an argument.

These runs are in the post and have no log here:

- the tests with `act`, which runs workflows on your own machine
- two pushes to `main` while a run was going, where the waiting run was canceled
- a pull request that changed only `README.md` and started no run
- the first of the two runs that hit the 1-minute limit, from the day before
- the checks that search workflow files for a missing `timeout-minutes`, and what `gh run list` and the billing API printed

The post also says that 5 pushes, 3 minutes apart, cost 50 minutes of a 10-minute job without a concurrency group and 22 with cancel on. We worked that out by hand: 5 x 10 = 50, and 4 canceled runs of 3 minutes plus one full run is 4 x 3 + 10 = 22.
