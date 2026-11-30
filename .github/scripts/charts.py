import os, json, urllib.request, urllib.parse, datetime as dt
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

U, T = os.environ["GH_USER"], os.environ["GH_TOKEN"]
COR = "#00bfbf"
q = """query($u:String!){user(login:$u){contributionsCollection{
 totalCommitContributions totalPullRequestContributions totalIssueContributions
 totalPullRequestReviewContributions totalRepositoryContributions
 contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    json.dumps({"query": q, "variables": {"u": U}}).encode(),
    {"Authorization": "bearer " + T})
c = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]

dias = [d for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
x = [dt.date.fromisoformat(d["date"]) for d in dias]
y, s = [], 0
for d in dias:
    s += d["contributionCount"]; y.append(s)

desde = (dt.date.today() - dt.timedelta(days=365)).isoformat()
def busca(tipo, q):
    url = f"https://api.github.com/search/{tipo}?per_page=1&q=" + urllib.parse.quote(q)
    r = urllib.request.Request(url, headers={"Authorization": "bearer " + T})
    return json.load(urllib.request.urlopen(r))["total_count"]

os.makedirs("assets", exist_ok=True)
with plt.xkcd():
    f, a = plt.subplots(figsize=(9, 5))
    a.plot(x, y, color=COR, lw=2.5, label=U)
    a.legend(loc="upper left")
    a.set_title("Historico de contribuicoes"); a.set_xlabel("Data"); a.set_ylabel("Commits + PRs + issues + reviews (acumulado)")
    a.spines[["top", "right"]].set_visible(False)
    f.autofmt_xdate(); f.savefig("assets/commits.svg", bbox_inches="tight"); plt.close(f)

    k = ["Commits", "Pull Requests", "Issues", "Reviews", "Repos criados"]
    v = [busca("commits", f"author:{U} committer-date:>={desde}"),
         busca("issues", f"author:{U} is:pr created:>={desde}"),
         busca("issues", f"author:{U} is:issue created:>={desde}"),
         busca("issues", f"reviewed-by:{U} is:pr created:>={desde}"),
         c["totalRepositoryContributions"]]
    f, a = plt.subplots(figsize=(9, 4))
    a.bar_label(a.bar(k, v, color=COR))
    a.set_title("Estatisticas do ultimo ano"); a.set_yticks([])
    a.spines[["top", "right", "left"]].set_visible(False)
    f.savefig("assets/stats.svg", bbox_inches="tight"); plt.close(f)
