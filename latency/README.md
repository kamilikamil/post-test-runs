# Ping, TCP, TLS and first byte to five cities

Post: [What is latency, and why more bandwidth doesn't fix it](https://fullbytedeveloper.com/blog/what-is-latency).

We measured from one wired home line in Dubai on 2026-12-20, with curl 8.7.1 and macOS `ping`. The servers are public speed-test hosts from Cloudflare and Hetzner, listed in `hosts.txt`.

## Run it

You need `bash`, `curl` and `ping`.

```bash
cd latency
bash r1-ping.sh
bash r2-stages.sh | tee my-stages.log
bash medians.sh my-stages.log
bash r3-size.sh
bash r4-limit.sh
bash r8-reuse.sh
bash distance.sh
```

`r3-size.sh` downloads about 150 MB and `r4-limit.sh` about 30 MB. `r6-loaded.sh` fills your line with 792 MB of downloads while it pings, so run it only on a line without a data cap.

The `dxb` host is Cloudflare's speed test, which answers from the location nearest to you. For us that was Dubai. To add a city, add a line to `hosts.txt` with a name, a host and the path of a file of at least 10 MB, on a server that accepts range requests. `medians.sh` has its own list of names, so add the name there too.

## Files

| Script | Log in `logs/` | What it measures |
|---|---|---|
| `r1-ping.sh` | `r1-ping.log` | 10 pings per host |
| `r2-stages.sh` | `r2-stages.log` | Seconds until DNS, TCP, TLS, first byte and end, 5 new connections per host |
| `medians.sh` | `r2-medians.log` | The medians of the log above, in milliseconds |
| `r3-size.sh` | `r3-size.log` | 1,000 bytes against 10,000,000 bytes, 3 runs each |
| `r4-limit.sh` | `r4-limit.log` | The same with curl capped at 1 MiB a second |
| `r6-loaded.sh` | `r6-loaded.log` | Ping on an idle line and on a full one |
| `r8-reuse.sh` | `r8-reuse.log` | A second request on the same connection |
| `distance.sh` | `distance.log` | The shortest possible round trip for each distance |

`r5-networkquality.log` is from macOS's `networkQuality -v`, and `tls-version.log` holds the TLS lines from `curl -v`.

## What was cut

- `r5-networkquality.log` keeps only the download capacity, the one figure from it that the post uses.
- We ran a `traceroute` too, and left its log out because it lists addresses inside our provider's network.
- The post prints one request to Oregon, one `ping` to Oregon and one pair of requests on a reused connection. Those three single runs aren't here. The logs of `r1`, `r2` and `r8` cover the same measurements.
- In `r6-loaded.log` the first attempt asked for 100 MB per download and got 1 byte each, so it put no load on the line. The two attempts after it are the ones the post uses.
