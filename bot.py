import datetime
import json
import urllib.request

CF_HANDLE = "jahongirholmatov"
LC_USERNAME = "your_leetcode_username"  # <-- LeetCode username'ingni yoz
LOG_FILE = "daily_progress.txt"


def fetch_json(url, payload=None, extra_headers=None):
  headers = {"User-Agent": "Mozilla/5.0 (ProgressTracker)"}
  if extra_headers:
    headers.update(extra_headers)

  data = json.dumps(payload).encode("utf-8") if payload is not None else None
  req = urllib.request.Request(url, data=data, headers=headers)
  with urllib.request.urlopen(req, timeout=10) as response:
    return json.loads(response.read().decode("utf-8"))


def check_codeforces():
  url = f"https://codeforces.com/api/user.status?handle={CF_HANDLE}&from=1&count=30"
  try:
    data = fetch_json(url)
    if data.get("status") == "OK":
      today = datetime.date.today()
      solved_problems = set()

      for sub in data.get("result", []):
        sub_date = datetime.date.fromtimestamp(sub["creationTimeSeconds"])
        if sub_date == today and sub.get("verdict") == "OK":
          prob = sub.get("problem", {})
          prob_id = f"{prob.get('contestId', '')}-{prob.get('index', '')}"
          solved_problems.add(prob_id)

      return len(solved_problems)
  except Exception as e:
    print(f"Codeforces API error: {e}")
  return 0


def check_leetcode():
  url = "https://leetcode.com/graphql"
  query = """
    query recentAcSubmissions($username: String!, $limit: Int!) {
      recentAcSubmissionList(username: $username, limit: $limit) {
        titleSlug
        timestamp
      }
    }
    """
  payload = {
      "query": query,
      "variables": {"username": LC_USERNAME, "limit": 20},
  }
  headers = {
      "Content-Type": "application/json",
      "Referer": f"https://leetcode.com/u/{LC_USERNAME}/",
  }

  try:
    data = fetch_json(url, payload=payload, extra_headers=headers)
    submissions = (
        data.get("data", {}).get("recentAcSubmissionList") or []
    )
    today = datetime.date.today()
    solved_slugs = set()

    for sub in submissions:
      ts = int(sub["timestamp"])
      sub_date = datetime.date.fromtimestamp(ts)
      if sub_date == today:
        solved_slugs.add(sub["titleSlug"])

    return len(solved_slugs)
  except Exception as e:
    print(f"LeetCode API error: {e}")
  return 0


def already_logged_today(today_str):
  try:
    with open(LOG_FILE, "r", encoding="utf-8") as f:
      return any(line.startswith(f"{today_str} | ") for line in f)
  except FileNotFoundError:
    return False


if __name__ == "__main__":
  print("Checking Codeforces and LeetCode...")
  cf_solved = check_codeforces()
  lc_solved = check_leetcode()
  total_solved = cf_solved + lc_solved

  print(f"Codeforces today: {cf_solved}")
  print(f"LeetCode today: {lc_solved}")
  print(f"Total solved today: {total_solved}")

  if total_solved > 0:
    today_str = str(datetime.date.today())
    if not already_logged_today(today_str):
      with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(
            f"{today_str} | Jahongir solved {cf_solved} on Codeforces, "
            f"{lc_solved} on LeetCode (total: {total_solved})\n"
        )
      print("Log file updated!")
    else:
      print("Today's progress is already logged.")
  else:
    print("No new problems solved today.")
import subprocess


def git_push():
  try:
    subprocess.run(["git", "add", "."], check=True)
    subprocess.run(
        ["git", "commit", "-m", "Update daily progress"], check=True
    )
    subprocess.run(["git", "push"], check=True)
    print("Pushed to GitHub!")
  except subprocess.CalledProcessError:
    print("Nothing new to push or git error occurred.")