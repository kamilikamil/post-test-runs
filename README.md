# Test runs behind our posts

These are the scripts and logs behind numbers published on [fullbytedeveloper.com](https://fullbytedeveloper.com). Each folder holds one test: what we ran, what it printed, and how to run it again.

| Folder | Post | What the test shows |
|---|---|---|
| [`kafka-acks`](kafka-acks) | [When Kafka's OK means saved](https://fullbytedeveloper.com/blog/when-kafka-ok-means-saved) | Killing a partition leader lost confirmed messages with `acks=1` (5 in our run) and none with `acks=all` |
| [`github-runner-clouds`](github-runner-clouds) | [What is cloud computing](https://fullbytedeveloper.com/blog/what-is-the-cloud) | 52 of 57 GitHub-hosted jobs ran on Azure and 5 on AWS |
| [`latency`](latency) | [What is latency](https://fullbytedeveloper.com/blog/what-is-latency) | A new HTTPS request took about three round trips to four distant cities. The nearby server, in Dubai, took about eight, most of it the server's own wait |
| [`ci-minutes`](ci-minutes) | [CI minutes](https://fullbytedeveloper.com/blog/ci-minutes) | An npm cache saved no time on a 127-package install |

Where a log was cut or masked, the folder's README says what was removed. Your timings will differ from ours, because they depend on your machine, your line and the day.
