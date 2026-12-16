#!/usr/bin/env python3
"""Fetch the past year of GitHub activity and write data/stats.json.

Usage: GITHUB_TOKEN=... fetch_stats.py LOGIN OUT.json
"""
import datetime as dt
import json
import os
import sys
import urllib.request

LOGIN, OUT = sys.argv[1], sys.argv[2]
TOKEN = os.environ["GITHUB_TOKEN"]

QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
  }
}
"""


def gql(variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-card"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not body.get("data", {}).get("user"):
        sys.exit(f"GraphQL error: {body.get('errors') or 'user not found'}")
    return body["data"]["user"]


user = gql({"login": LOGIN, "after": None})
calendar = user["contributionsCollection"]["contributionCalendar"]
repos = user["repositories"]
nodes = list(repos["nodes"])
while repos["pageInfo"]["hasNextPage"]:
    repos = gql({"login": LOGIN, "after": repos["pageInfo"]["endCursor"]})["repositories"]
    nodes += repos["nodes"]

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
days = [d for w in calendar["weeks"] for d in w["contributionDays"]]

streak = best = 0
for d in days:
    streak = streak + 1 if d["contributionCount"] else 0
    best = max(best, streak)

months, weekdays = {}, [0] * 7
for d in days:
    date = dt.date.fromisoformat(d["date"])
    months[(date.year, date.month)] = months.get((date.year, date.month), 0) + d["contributionCount"]
    weekdays[date.weekday()] += d["contributionCount"]
last12 = sorted(months)[-12:]
top_month = max(last12, key=lambda k: months[k])

sizes = {}
for n in nodes:
    for e in n["languages"]["edges"]:
        sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
total_size = sum(sizes.values()) or 1
languages = [[name, round(100 * size / total_size)]
             for name, size in sorted(sizes.items(), key=lambda kv: -kv[1])[:5]]

stats = {
    "contributions": calendar["totalContributions"],
    "streak": best,
    "best_month": dt.date(top_month[0], top_month[1], 1).strftime("%B"),
    "best_day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][weekdays.index(max(weekdays))],
    "stars": sum(n["stargazerCount"] for n in nodes),
    "languages": [l for l in languages if l[1] > 0],
    "months": [[dt.date(y, m, 1).strftime("%b"), months[(y, m)]] for y, m in last12],
    "weeks": [[LEVELS[d["contributionLevel"]] for d in w["contributionDays"]] for w in calendar["weeks"]],
}
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w") as f:
    json.dump(stats, f, indent=1)
    f.write("\n")
print({k: v for k, v in stats.items() if k not in ("weeks", "months")})
