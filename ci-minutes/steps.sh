#!/bin/bash
# Print each job's steps with seconds, from the GitHub API, for the given run ids.
set -eo pipefail
repo=${1:?usage: steps.sh OWNER/REPO RUN_ID...}; shift
for id in "$@"; do
  gh api "repos/$repo/actions/runs/$id/jobs" --jq '.jobs[] | "run \(.run_id) job \(.name) runner=\(.labels|join(",")) \(.conclusion) job_s=\(((.completed_at|fromdate)-(.started_at|fromdate)))", (.steps[] | "  \(.name): \(.conclusion) \(if .completed_at and .started_at then ((.completed_at|fromdate)-(.started_at|fromdate)) else "-" end) s")'
done
