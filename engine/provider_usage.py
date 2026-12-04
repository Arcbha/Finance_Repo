"""Write public-safe Codex quota or DeepSeek balance snapshots."""
import argparse
import json
import os
import queue
import re
import subprocess
import threading
import urllib.error
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path


def deepseek_request(path, payload=None):
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key:
        raise ValueError("DeepSeek is not configured")
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        "https://api.deepseek.com" + path,
        data=data,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.load(response)


def deepseek_balance():
    balances = []
    for item in deepseek_request("/user/balance").get("balance_infos", []):
        currency = item.get("currency")
        total = str(item.get("total_balance"))
        if currency in {"USD", "CNY"} and re.fullmatch(r"[+-]?\d+(?:\.\d+)?", total):
            balances.append({"currency": currency, "total": str(Decimal(total))})
    if not balances:
        raise ValueError("No balance reported")
    balance = next((item for item in balances if item["currency"] == "USD"), balances[0])
    return {"balance": balance}


def external_codex_login():
    auth = json.loads(os.environ.get("CODEX_AUTH_JSON", ""))
    tokens = auth.get("tokens") or {}
    access = tokens.get("access_token")
    account = tokens.get("account_id")
    if not access or not account:
        raise ValueError("Codex access credentials are missing")
    return {"type": "chatgptAuthTokens", "accessToken": access, "chatgptAccountId": account}


def codex_rate_limits(access_only=False):
    # External auth uses the existing access token without consuming the stored refresh token.
    login = external_codex_login() if access_only else None
    messages = queue.Queue()
    with subprocess.Popen(
        ["codex", "app-server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        env={key: value for key, value in os.environ.items() if key != "CODEX_AUTH_JSON"},
    ) as process:
        def read_stdout():
            for line in process.stdout:
                messages.put(line)
            messages.put(None)

        threading.Thread(target=read_stdout, daemon=True).start()

        def send(message):
            process.stdin.write(json.dumps(message) + "\n")
            process.stdin.flush()

        def response(request_id):
            while True:
                line = messages.get(timeout=25)
                if line is None:
                    raise ValueError("Codex app-server closed")
                message = json.loads(line)
                if login and message.get("method") == "account/chatgptAuthTokens/refresh":
                    raise ValueError("Codex access token needs a fresh login")
                if message.get("id") == request_id and "method" not in message:
                    if "error" in message:
                        raise ValueError("Codex app-server rejected the request")
                    return message.get("result", {})

        try:
            send({"id": 1, "method": "initialize", "params": {
                "clientInfo": {"name": "rm-inbox-usage", "version": "1.0.0"}
            }})
            response(1)
            send({"method": "initialized"})
            if login:
                send({"id": 2, "method": "account/login/start", "params": login})
                response(2)
            send({"id": 3, "method": "account/rateLimits/read"})
            return response(3)
        finally:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()


def codex_usage(access_only=False):
    result = codex_rate_limits(access_only)
    groups = result.get("rateLimitsByLimitId") or {}
    selected = groups.get("codex") or result.get("rateLimits") or {}
    windows = []
    for key in ("primary", "secondary"):
        item = selected.get(key) or {}
        used = item.get("usedPercent")
        if not isinstance(used, (int, float)) or isinstance(used, bool) or not 0 <= used <= 100:
            continue
        reset = item.get("resetsAt")
        windows.append({
            "left": round(100 - used, 2),
            "minutes": item.get("windowDurationMins"),
            "resets_at": datetime.fromtimestamp(reset, timezone.utc).isoformat()
            if isinstance(reset, (int, float)) and 0 < reset < 253402300799 else None,
        })
    if not windows:
        raise ValueError("No Codex usage windows reported")
    return {"windows": windows}


def usage_snapshot(provider, access_only=False):
    snapshot = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        snapshot.update(codex_usage(access_only) if provider == "codex" else deepseek_balance())
    except urllib.error.HTTPError as exc:
        print(f"{provider} usage unavailable (HTTP {exc.code})")
        snapshot["unavailable"] = True
    except (ValueError, OSError, queue.Empty):
        print(f"{provider} usage unavailable")
        snapshot["unavailable"] = True
    return snapshot


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=("codex", "deepseek"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--access-only", action="store_true", help="use external Codex access-token auth")
    args = parser.parse_args()
    snapshot = usage_snapshot(args.provider, args.access_only)
    args.output.write_text(json.dumps(snapshot, indent=2) + "\n")


if __name__ == "__main__":
    main()
