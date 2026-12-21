# Kafka: kill the leader and count what is lost

Posts: [When Kafka's OK means saved](https://fullbytedeveloper.com/blog/when-kafka-ok-means-saved) and [What happens when you send a message to Kafka](https://fullbytedeveloper.com/blog/what-happens-when-you-send-a-kafka-message).

The script starts one controller and three brokers (Apache Kafka 4.1.0) in Docker. In part E it pauses both followers, keeps producing, kills the leader, and reads back what survived.

## Run it

You need Docker with Compose, Python 3 and `jq`. The run takes about 3 minutes, and the first one also downloads the Kafka image.

**The script deletes things before it starts.** It removes any container called `kclient`, and the containers, network and volumes of a Compose project called `post-test-runs-kafka-acks`. It also creates containers named `ctl`, `kafka-1`, `kafka-2` and `kafka-3`, and stops with an error if you already have one of those. When the run finishes, it removes everything it created.

```bash
cd kafka-acks
python3 record.py out
bash lost.sh out/events.jsonl
```

To check our log:

```bash
bash lost.sh logs/events.jsonl
```

```text
fast: 59 confirmed, 1 errors, 5 confirmed but missing: 20 21 22 23 24 
safe: 55 confirmed, 5 errors, 0 confirmed but missing: none
```

`fast` is the topic written with `acks=1`. `safe` uses `acks=all` and `min.insync.replicas=2`.

The number of lost messages varies from run to run, because it depends on when the kill lands. Our logged run lost 5 and a later one lost 6. In every run so far, `acks=1` lost some confirmed messages and `acks=all` lost none.

## Files

- `record.py` runs the test and logs every command and its output.
- `compose.yml` describes the cluster.
- `lost.sh` compares the confirmed messages with the ones read back.
- `logs/events.jsonl` is the complete log of the run on 2026-11-16. The `wall` times were converted to UTC afterwards. Nothing else was changed, and no line was cut.

After that run we changed the script's header comment, the path to `compose.yml`, the Compose project name, and the `wall` times, which are now UTC. We wrote `lost.sh` later, to count from the log.

All brokers shared one laptop, so the run shows the behavior and says nothing about speed on real servers.
