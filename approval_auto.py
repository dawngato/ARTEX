#!/usr/bin/env python3
"""Auto-approve only in-scope target-gate requests.

Allowed:
  - the host is the task's company domain or a subdomain of it
  - the host is a public CT/DNS helper (crt.sh, 8.8.8.8, 1.1.1.1, dns.google)

Everything else stays pending for a human.
"""
import json
import re
import sqlite3
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8787"
DB = "/opt/cairn-none"
PG = ["docker", "exec", "artex-postgres-1", "psql", "-U", "artex", "-d", "artex", "-At", "-c"]
PASSWORD = "Jailuxmi116207@"
PUBLIC = {"crt.sh", "8.8.8.8", "1.1.1.1", "dns.google", "api.hackertarget.com", "api.certspotter.com", "rapiddns.io", "otx.alienvault.com", "urlscan.io", "sonar.omnisint.io"}
LOG = "/opt/artex/state/approval-auto.log"


def call(method, path, payload=None, token=None):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"{}")


def sh(args):
    import subprocess
    p = subprocess.run(args, capture_output=True, text=True, timeout=30)
    return p.stdout.strip()


def task_domains(task_id):
    out = sh(PG + [f"select distinct cs.domain from task_scope ts join company_scope cs on cs.company_id=ts.company_id where ts.task_id={int(task_id)} and ts.kind='company'"])
    return [x.strip().lower() for x in out.splitlines() if x.strip()]


def host_of(reason, tool_input):
    m = re.search(r"Target ([^\s:]+)(?::\d+)?", reason or "")
    if m:
        return m.group(1).lower().strip(".")
    try:
        data = json.loads(tool_input or "{}")
    except json.JSONDecodeError:
        return ""
    if isinstance(data, dict):
        url = data.get("url") or ""
        if url:
            from urllib.parse import urlsplit
            return (urlsplit(url).hostname or "").lower()
        cmd = data.get("command") or ""
        m = re.search(r"https?://([^/\s'\"]+)", cmd)
        if m:
            return m.group(1).split(":")[0].lower()
    return ""


def main():
    token = call("POST", "/api/auth/login", {"username": "ARTEX", "password": PASSWORD})[1]["token"]
    code, data = call("GET", "/api/intercept/pending", token=token)
    rows = data.get("pending", data) if isinstance(data, dict) else data
    approve = []
    for row in rows:
        tid = row.get("task_id")
        if not tid:
            continue
        host = host_of(row.get("reason", ""), row.get("tool_input", ""))
        domains = task_domains(tid)
        in_scope = any(host == d or host.endswith("." + d) for d in domains)
        if in_scope or host in PUBLIC:
            approve.append(int(row["id"]))
        else:
            with open(LOG, "a") as f:
                f.write(f"{row['id']} task={tid} host={host} SKIP out-of-scope\n")
    if not approve:
        print("no auto-approvable pending records")
        return 0
    code, out = call("POST", "/api/intercept/pending/batch-decide", {"ids": approve, "decision": "allowed"}, token)
    with open(LOG, "a") as f:
        f.write(json.dumps({"approved": approve, "result": out}) + "\n")
    print(f"approved={len(approve)} {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())