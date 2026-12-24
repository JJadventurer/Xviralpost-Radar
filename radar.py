"""Read one public FeedSieve snapshot and generate a GitHub job summary."""
import json
import os
import re
import time
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

URL = "https://api.feedsieve.win/v1/hot"
TOPICS = {
    "AI": r"人工智能|大模型|智能体|机器学习|生成式|(?<![a-z])(ai|llm|gpt|openai|chatgpt|claude|gemini|codex|deepseek|grok|agents?)(?![a-z])",
    "美股": r"美股|纳指|标普|纳斯达克|伯克希尔|英伟达|特斯拉|道琼斯|(?<![a-z])(voo|qqq|spy|brk[.\-]?b|nvda|tsla|googl|aapl|msft|nasdaq|s&p 500|stocks?|etfs?)(?![a-z])",
    "科技": r"芯片|编程|软件|科技|开源|机器人|开发者|苹果手机|程序员|显卡|半导体|插件|代码|github|python|iphone|android|robotics|semiconductor|developer|macbook|javascript|nvidia",
}
LIFE = r"留学|海外|工程师|健身|高尔夫|新西兰|奥克兰|澳洲|职场|健身房|生活|创业|副业|摄影|理财|定投|投资|蓝[V标]|涨粉|工具|教程|相机|旅游|旅行|美食"
BLOCK = (r"政治|政府|总统|总理|部长|选举|大选|议员|政党|国会|法案|中南海|习近平|川普|特朗普|民主党|共和党|白宫|制裁|外交|军事|军队|战争|乌克兰|以色列|巴勒斯坦|台海|台独|中共|共产党|执政|政权|党派|左派|右派|关税|盟友|"
         r"色情|约炮|成人视频|福利姬|随时删|裸照|性爱|黄片|返佣|邀请码|推广|抽奖|加群|带单|空投|返利|私信领取|免费领取|福利来了|越狱|尼玛|抽送|限时免费|优惠码|"
         r"politic|trump|election|president|government|congress|republican|democrat|military|sanction|ukraine|israel|palestin|tariff|\bwar\b|nsfw|porn|onlyfans|xxx|giveaway|sponsored|referral|airdrop")
HANDLE = r"[A-Za-z0-9_]{1,15}"


def watchlist():
    names = []
    for line in Path("watchlist.txt").read_text().splitlines():
        name = line.split("#")[0].strip().lstrip("@").lower()
        if name and not re.fullmatch(HANDLE, name):
            raise ValueError("watchlist.txt 用户名格式错误")
        if name and name not in names:
            names.append(name)
    return names


def select(data, names, now):
    groups = {k: [] for k in ["中文热门", *TOPICS, "关注博主"]}
    seen = set()
    for p in data["posts"] + data.get("day", []):
        try:
            uid, name = str(p["postId"]), p["handle"]
            age = (now - int(p["createdAt"]) / 1000) / 60
            views, replies = int(p["views"]), int(p["replies"])
            text = re.sub(r"https?://\S+", "", p["snippet"]).strip()
        except (KeyError, TypeError, ValueError):
            continue
        if (uid in seen or not re.fullmatch(r"[0-9]{1,22}", uid)
                or not re.fullmatch(HANDLE, name or "") or not 0 <= age <= 1440
                or min(views, replies) < 0 or not text or text.startswith("@")
                or re.search(BLOCK, text, re.I)):
            continue
        topics = [k for k, pattern in TOPICS.items() if re.search(pattern, text, re.I)]
        if p.get("lang") == "zh" and (topics or re.search(LIFE, text, re.I)):
            topics.append("中文热门")
        if name.lower() in names:
            topics.append("关注博主")
        seen.add(uid)
        speed = views * 60 / max(age, 10)
        title = re.sub(r"[^\w\s，。？！、：；（）.,?!$%+\-]", " ", text)
        title = " ".join(title.replace("_", " ").split())[:72] or "查看原帖"
        priority = age <= 120 and views >= 3000 and replies < 50
        row = (f"| [{'⭐ ' if priority else ''}{name} · {title}](https://x.com/{name}/status/{uid}) "
               f"| {int(age)} 分 | {views:,} | {replies:,} | {int(speed):,} |")
        for k in topics:
            groups[k].append((priority, speed, row))
    return groups


def report(data, names, now):
    if not data.get("posts") and not data.get("day"):
        raise ValueError("热榜为空，请检查数据源")
    stamp = data["generated_at"] / 1000
    if abs(now - stamp) > 7200:
        raise ValueError("数据源时间异常或超过两小时未更新")
    local = datetime.fromtimestamp(stamp, ZoneInfo("Pacific/Auckland"))
    lines = ["# 🥝 Xviralpost Radar", f"{local:%Y-%m-%d %H:%M %Z} · [FeedSieve 公开样本]({URL}) · 近 24 小时",
             "⭐ 优先看发布时间 ≤ 2 小时、浏览 ≥ 3,000、回复 < 50 的帖子。组内按发布以来平均浏览/小时排序，分母至少 10 分钟。",
             "中文榜限定科技、投资和生活等话题。关键词过滤可能遗漏，请打开原帖核实。"]
    for k, rows in select(data, names, now).items():
        lines.append(f"## {k} · {len(rows)}")
        if k == "关注博主":
            lines.append("仅匹配上榜帖。手动查看最新帖 " + " · ".join(
                f"[{n}](https://x.com/search?q=from%3A{n}&f=live)" for n in names))
        if rows:
            lines.append("| 作者及原帖 | 已发布 | 浏览 | 回复 | 均速/h |\n|---|---:|---:|---:|---:|\n" +
                         "\n".join(r[2] for r in sorted(rows, reverse=True)[:10]))
        else:
            lines.append("本次样本没有匹配项。")
    return "\n\n".join(lines)


if __name__ == "__main__":
    snapshot = json.loads(subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--max-time", "25",
        "--retry", "1", URL]))
    output = report(snapshot, watchlist(), time.time())
    if os.getenv("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(output)
    else:
        print(output)
