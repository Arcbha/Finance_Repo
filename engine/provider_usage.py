"""Write minimal quota and provider balance snapshots."""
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


def byteplus_balance():
    # Billing uses signed OpenAPI requests, never an image-generation bearer key.
    ak = os.getenv("BYTEPLUS_ACCESS_KEY_ID", "").strip()
    sk = os.getenv("BYTEPLUS_SECRET_ACCESS_KEY", "").strip()
    if not ak or not sk:
        return {"unavailable": True, "reason": "setup"}
    try:
        import byteplussdkbilling as billing
        import byteplussdkcore as core

        config = core.Configuration()
        config.ak, config.sk = ak, sk
        config.connect_timeout, config.read_timeout = 5, 15
        api = billing.BILLINGApi(core.ApiClient(config))
        result = api.query_balance_acct(billing.QueryBalanceAcctRequest())
        total = str(result.available_balance).strip()
        currency = result.currency
        if not re.fullmatch(r"[A-Z]{3}", currency or "") or not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", total):
            raise ValueError("Invalid balance")
        return {"balance": {"currency": currency, "total": total}}
    except Exception as exc:
        # SDK exceptions can include signed headers and full account information.
        denied = getattr(exc, "status", None) in (401, 403)
        return {"unavailable": True, "reason": "access" if denied else "provider"}


def stage_codex_access_credentials():
    auth = json.loads(os.environ.get("CODEX_AUTH_JSON", ""))
    tokens = auth.get("tokens") or {}
    if not tokens.get("access_token"):
        raise ValueError("stored Codex login has no access token")
    # Use the normal login file format and leave the reusable refresh token out.
    tokens["refresh_token"] = ""
    home = Path(os.environ["CODEX_HOME"])
    (home / "auth.json").write_text(json.dumps(auth))
    (home / "config.toml").write_text('cli_auth_credentials_store = "file"\n')


def codex_rate_limits(access_only=False):
    if access_only:
        stage_codex_access_credentials()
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
                if message.get("id") == request_id and "method" not in message:
                    if "error" in message:
                        error = str(message["error"]).lower()
                        if any(term in error for term in ("401", "unauthorized", "expired", "not logged in", "authentication")):
                            raise ValueError("stored Codex login needs renewal")
                        raise ValueError("Codex app-server rejected the quota request")
                    return message.get("result", {})

        try:
            send({"id": 1, "method": "initialize", "params": {
                "clientInfo": {"name": "rm-inbox-usage", "version": "1.0.0"}
            }})
            response(1)
            send({"method": "initialized"})
            send({"id": 2, "method": "account/rateLimits/read"})
            return response(2)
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
        read = {"codex": lambda: codex_usage(access_only), "deepseek": deepseek_balance, "byteplus": byteplus_balance}
        snapshot.update(read[provider]())
    except urllib.error.HTTPError as exc:
        print(f"{provider} usage unavailable (HTTP {exc.code})")
        snapshot["unavailable"] = True
    except (ValueError, OSError, TypeError, AttributeError, queue.Empty) as exc:
        reasons = {
            "stored Codex login has no access token",
            "stored Codex login needs renewal",
            "Codex app-server rejected the quota request",
            "Codex app-server closed",
            "No Codex usage windows reported",
        }
        reason = str(exc) if str(exc) in reasons else type(exc).__name__
        print(f"{provider} usage unavailable ({reason})")
        snapshot["unavailable"] = True
        if reason in ("stored Codex login has no access token", "stored Codex login needs renewal"):
            # RM Inbox tells the editor to renew the login instead of showing a stale bar (2026-12-18)
            snapshot["reason"] = "login"
    return snapshot


def with_history(snapshot, previous, days=35):
    """balance readings over time, so engine/spend_audit.py can reconcile a billing day against the balance burn (E-115)"""
    try:
        old = json.loads(previous.read_text()).get("history") or []
    except (OSError, ValueError, AttributeError):
        old = []
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    bal = snapshot.get("balance") or {}
    if bal.get("total") is not None:
        old.append({"at": now.isoformat(timespec="seconds"), "total": str(bal["total"]), "currency": bal.get("currency")})
    cut = (now - timedelta(days=days)).isoformat()
    return [h for h in old if isinstance(h, dict) and str(h.get("at", "")) >= cut]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=("codex", "deepseek", "byteplus"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--access-only", action="store_true", help="read using a temporary Codex login without its refresh token")
    parser.add_argument("--history", type=Path, help="the previous snapshot: carry its balance history forward (spend_audit.py)")
    args = parser.parse_args()
    snapshot = usage_snapshot(args.provider, args.access_only)
    if args.history:
        snapshot["history"] = with_history(snapshot, args.history)
    args.output.write_text(json.dumps(snapshot, indent=2) + "\n")


if __name__ == "__main__":
    main()
