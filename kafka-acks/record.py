#!/usr/bin/env python3
"""Follow one message through a 3-broker Kafka 4.1.0 cluster in Docker, then kill leaders and see what is lost.
Clients run in a separate container, `kclient`, never in a broker. Every line is logged with its time to OUT/events.jsonl.
  A  topic orders: 3 partitions, 3 replicas, min.insync.replicas=2; 1042 earlier orders of user-42 + 1500 of other users
  B  user-42 -> order-1042 (acks=all): partition, offset, leader, replicas, the record in the log file on each broker
  C  consumer group billing reads and commits; its offsets
  D  kill the leader of that partition: time to a new leader; the consumer resumes after the next order
  E  followers paused, then the leader killed, on 1-partition topics. fast = acks=1; safe = acks=all, min ISR 2
  F  throughput (acks=all and acks=1) and end-to-end latency (acks=all)
Run: python3 record.py OUT
It creates and removes containers named ctl, kafka-1, kafka-2, kafka-3 and kclient."""
import json, subprocess, sys, threading, time, re
from pathlib import Path
COMPOSE = Path(__file__).resolve().parent / 'compose.yml'
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
EV = open(OUT / 'events.jsonl', 'w'); T0 = time.time(); lk = threading.Lock()
BS = 'kafka-1:9092,kafka-2:9092,kafka-3:9092'; BIN = '/opt/kafka/bin/'; P = 'post-test-runs-kafka-acks'


def log(src, line):
    with lk:
        EV.write(json.dumps(dict(t=round(time.time() - T0, 3), wall=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), src=src, line=line.rstrip('\n'))) + '\n'); EV.flush()


def sh(src, cmd, cont='kclient', show=True, inp=None):
    if show: log(src, '$ ' + cmd.replace(BIN, ''))
    r = subprocess.run(['docker', 'exec', '-i', cont, 'bash', '-c', cmd], capture_output=True, text=True, input=inp)
    out = r.stdout + r.stderr
    if show:
        for l in out.splitlines():
            if not l.lstrip().startswith(('at ', 'java.', 'SLF4J')): log(src, l)
    return out


def host(src, cmd):
    log(src, '$ ' + ' '.join(cmd)); r = subprocess.run(cmd, capture_output=True, text=True)
    for l in (r.stdout + r.stderr).splitlines(): log(src, l)


def ready(n):
    return subprocess.run(['docker', 'exec', 'kclient', BIN + 'kafka-broker-api-versions.sh', '--bootstrap-server', f'kafka-{n}:9092'], capture_output=True).returncode == 0


def describe(topic, show=True, bs=BS):
    return sh('describe', f'{BIN}kafka-topics.sh --bootstrap-server {bs} --describe --topic {topic}', show=show)


def part_line(desc, p):
    for l in desc.splitlines():
        if f'Partition: {p}\t' in l: return l
    return ''


def leader_of(desc, p):
    m = re.search(r'Leader: (-?\d+)', part_line(desc, p)); return int(m.group(1)) if m else None


def datadir(cont):
    return sh('x', 'dirname $(find / -type d -name "orders-0" 2>/dev/null | head -1)', cont, show=False).strip()


subprocess.run(['docker', 'compose', '-f', str(COMPOSE), '-p', P, 'down', '-v'], capture_output=True)
subprocess.run(['docker', 'compose', '-f', str(COMPOSE), '-p', P, 'up', '-d'], check=True, capture_output=True)
subprocess.run(['docker', 'rm', '-f', 'kclient'], capture_output=True)
subprocess.run(['docker', 'run', '-d', '--name', 'kclient', '--network', f'{P}_default', '--entrypoint', 'sleep', 'apache/kafka:4.1.0', 'infinity'], check=True, capture_output=True)
for _ in range(90):
    if all(ready(n) for n in (1, 2, 3)): break
    time.sleep(2)
log('sys', 'cluster up: 1 KRaft controller + 3 brokers, apache/kafka:4.1.0; clients in kclient')
sh('version', f'{BIN}kafka-topics.sh --version')

# ---------------- A
log('phase', 'A')
sh('setup', f'{BIN}kafka-topics.sh --bootstrap-server {BS} --create --topic orders --partitions 3 --replication-factor 3 --config min.insync.replicas=2')
time.sleep(2)
others = ''.join(f'user-{(i * 7) % 100 if (i * 7) % 100 != 42 else 43}:order-x{i}\n' for i in range(1500))
mine = ''.join(f'user-42:order-{i}\n' for i in range(1042))
prod = f'{BIN}kafka-console-producer.sh --bootstrap-server {BS} --topic orders --producer-property acks=all --property parse.key=true --property key.separator=:'
sh('prefill', prod, show=False, inp=others + mine)
log('prefill', f'sent 1500 orders of other users + 1042 earlier orders of user-42 (acks=all)')
time.sleep(1)

# ---------------- B
log('phase', 'B')
log('hero', '$ echo "user-42:order-1042" | kafka-console-producer.sh --topic orders --producer-property acks=all --property parse.key=true')
t_send = time.time(); sh('hero', prod, show=False, inp='user-42:order-1042\n'); log('hero', f'producer returned in {time.time() - t_send:.2f} s (JVM start included)')
found = sh('find', f'{BIN}kafka-console-consumer.sh --bootstrap-server {BS} --topic orders --from-beginning --timeout-ms 8000 --property print.key=true --property print.partition=true --property print.offset=true 2>/dev/null | grep "order-1042$"')
m = re.search(r'Partition:(\d+)\s+Offset:(\d+)', found); HP, HO = (int(m.group(1)), int(m.group(2))) if m else (0, -1)
log('hero', f'hero partition {HP} offset {HO}')
d = describe('orders'); L = leader_of(d, HP); log('hero', f'leader of orders-{HP}: broker {L}')
dd = datadir(f'kafka-{L}')
sh('segfiles', f'ls -la {dd}/orders-{HP}/', f'kafka-{L}')
sh('dump', f'{BIN}kafka-dump-log.sh --files {dd}/orders-{HP}/00000000000000000000.log --print-data-log | grep -E "offset: {HO} "', f'kafka-{L}')
sh('dumpb', f'{BIN}kafka-dump-log.sh --files {dd}/orders-{HP}/00000000000000000000.log | tail -2', f'kafka-{L}')
for b in (1, 2, 3):
    if b != L:
        dd2 = datadir(f'kafka-{b}')
        sh('follower', f'{BIN}kafka-dump-log.sh --files {dd2}/orders-{HP}/00000000000000000000.log --print-data-log | grep -E "offset: {HO} "', f'kafka-{b}')
sh('logdirs', f'{BIN}kafka-log-dirs.sh --bootstrap-server {BS} --describe --topic-list orders')
sh('endoffsets', f'{BIN}kafka-get-offsets.sh --bootstrap-server {BS} --topic orders')

# ---------------- C
log('phase', 'C')
total = 1500 + 1043
sh('billing', f'{BIN}kafka-console-consumer.sh --bootstrap-server {BS} --topic orders --group billing --from-beginning --max-messages {total} --timeout-ms 15000 >/dev/null 2>&1; echo consumed')
sh('group', f'{BIN}kafka-consumer-groups.sh --bootstrap-server {BS} --describe --group billing')
sh('commitlog', f'{BIN}kafka-console-consumer.sh --bootstrap-server {BS} --topic __consumer_offsets --from-beginning --timeout-ms 6000 --formatter org.apache.kafka.tools.consumer.OffsetsMessageFormatter 2>/dev/null | grep "billing,orders,{HP}" | tail -2')
sh('cfgdefaults', f'{BIN}kafka-configs.sh --bootstrap-server {BS} --describe --entity-type topics --entity-name orders --all | grep -E "min.insync|segment.bytes|retention.ms|unclean"')

# ---------------- D
log('phase', 'D')
host('kill', ['docker', 'kill', f'kafka-{L}']); tk = time.time(); NL = None
while time.time() - tk < 40:
    dsc = describe('orders', show=False, bs=','.join(f'kafka-{b}:9092' for b in (1, 2, 3) if b != L))
    nl = leader_of(dsc, HP)
    if nl is not None and nl != L and nl != -1:
        NL = nl; log('failover', f'new leader of orders-{HP}: broker {nl} after {time.time() - tk:.1f} s'); log('describe', part_line(dsc, HP)); break
    time.sleep(0.3)
bs2 = ','.join(f'kafka-{b}:9092' for b in (1, 2, 3) if b != L)
sh('next', f'echo "user-42:order-1043" | {BIN}kafka-console-producer.sh --bootstrap-server {bs2} --topic orders --producer-property acks=all --property parse.key=true --property key.separator=: 2>&1 | grep -v WARN; echo sent')
sh('resume', f'{BIN}kafka-console-consumer.sh --bootstrap-server {bs2} --topic orders --group billing --max-messages 1 --timeout-ms 20000 --property print.key=true --property print.partition=true --property print.offset=true 2>/dev/null')
if NL:
    dd3 = datadir(f'kafka-{NL}')
    sh('dumpnew', f'{BIN}kafka-dump-log.sh --files {dd3}/orders-{HP}/00000000000000000000.log | tail -3', f'kafka-{NL}')
sh('group2', f'{BIN}kafka-consumer-groups.sh --bootstrap-server {bs2} --describe --group billing')
host('restart', ['docker', 'start', f'kafka-{L}'])
for _ in range(60):
    if ready(L): break
    time.sleep(1)


# ---------------- E
def wait_isr(topic, isr):
    for _ in range(90):
        if f'Isr: {isr}' in describe(topic, show=False): return True
        time.sleep(1)


def trap(tag, topic, acks, extra):
    log('phase', tag)
    sh('setup', f'{BIN}kafka-topics.sh --bootstrap-server {BS} --create --topic {topic} --replica-assignment 3:1:2 {extra}')
    wait_isr(topic, '3,1,2'); describe(topic)
    pr = subprocess.Popen(['docker', 'exec', 'kclient', 'bash', '-c', f'{BIN}kafka-verifiable-producer.sh --bootstrap-server {BS} --topic {topic} --throughput 4 --max-messages 60 --acks {acks}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    log('prod', f'$ kafka-verifiable-producer.sh --topic {topic} --throughput 4 --max-messages 60 --acks {acks}')
    def pump():
        for l in pr.stdout:
            if l.startswith('{'): log('prod', l)
    th = threading.Thread(target=pump, daemon=True); th.start()
    time.sleep(5)
    host('pause', ['docker', 'pause', 'kafka-1', 'kafka-2']); time.sleep(1.6)
    host('kill', ['docker', 'kill', 'kafka-3']); time.sleep(0.3)
    host('unpause', ['docker', 'unpause', 'kafka-1', 'kafka-2'])
    tk = time.time()
    while time.time() - tk < 16:
        dsc = describe(topic, show=False, bs='kafka-1:9092,kafka-2:9092')
        if 'Leader: 1' in dsc or 'Leader: 2' in dsc:
            log('failover', f'{topic}: new leader after {time.time() - tk:.1f} s'); log('describe', part_line(dsc, 0)); break
        time.sleep(0.4)
    try: pr.wait(timeout=60)
    except subprocess.TimeoutExpired: pr.terminate(); log('sys', 'producer timeout')
    th.join(timeout=5); time.sleep(2)
    sh('readback', f'{BIN}kafka-console-consumer.sh --bootstrap-server kafka-1:9092,kafka-2:9092 --topic {topic} --from-beginning --property print.offset=true --timeout-ms 8000 2>/dev/null')
    host('restart', ['docker', 'start', 'kafka-3'])
    for _ in range(60):
        if ready(3): break
        time.sleep(1)


trap('E1', 'fast', '1', '')
trap('E2', 'safe', '-1', '--config min.insync.replicas=2')

# ---------------- F
log('phase', 'F')
wait_isr('orders', '')  # no-op wait helper; ISR may differ after restarts
sh('perfsetup', f'{BIN}kafka-topics.sh --bootstrap-server {BS} --create --topic perf --partitions 3 --replication-factor 3 --config min.insync.replicas=2')
time.sleep(3)
sh('perf', f'{BIN}kafka-producer-perf-test.sh --topic perf --num-records 500000 --record-size 200 --throughput -1 --producer-props bootstrap.servers={BS} acks=all 2>&1 | tail -1')
sh('perf1', f'{BIN}kafka-producer-perf-test.sh --topic perf --num-records 500000 --record-size 200 --throughput -1 --producer-props bootstrap.servers={BS} acks=1 2>&1 | tail -1')
sh('e2esetup', f'{BIN}kafka-topics.sh --bootstrap-server {BS} --create --topic lat --partitions 1 --replication-factor 3 --config min.insync.replicas=2')
time.sleep(3)
sh('e2e', f'{BIN}kafka-e2e-latency.sh {BS} lat 2000 all 200 2>&1 | grep -v WARN | tail -4')
log('sys', 'done')
subprocess.run(['docker', 'rm', '-f', 'kclient'], capture_output=True)
subprocess.run(['docker', 'compose', '-f', str(COMPOSE), '-p', P, 'down', '-v'], capture_output=True)
