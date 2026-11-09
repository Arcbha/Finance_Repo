# Instagram links without the login wall (one-time, ~5 minutes on a computer)

Instagram makes GitHub's download server log in at random, so a shared Instagram link sometimes fails. Giving the
inbox Action the login cookies of a **spare Instagram account** removes the wall. Never use your main account: if
Instagram dislikes the downloads, only the spare account is at risk.

1. Make a spare Instagram account (or use an old one) and log in to it on a computer, in Chrome or Firefox.
2. Install the browser extension **"Get cookies.txt LOCALLY"** (open source; it never uploads anything).
3. On instagram.com, click the extension → **Export** (Netscape format). Optional: do the same on x.com and paste
   both files one after the other — one secret can hold several sites.
4. GitHub → **Arcbha/Finance_Repo → Settings → Secrets and variables → Actions → New repository secret**.
   Name: `INBOX_COOKIES` · Value: paste the whole file → **Add secret**.
5. In RM Inbox → Status, tap **Retry** on the failed item.

When it stops working (Instagram logs the spare account out every few weeks to months), the error in Status says
the login expired: export again and **update** the same secret.

The secret is only written to a temporary file inside the Action run (`$RUNNER_TEMP`, deleted with the run). It is
never committed and GitHub masks it in logs.
