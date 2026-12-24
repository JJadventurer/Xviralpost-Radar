# Xviralpost-Radar
AI-powered X trending posts tracker


## 🥝 v0.1 · 热帖简报

[打开 X Radar](https://github.com/JJadventurer/Xviralpost-Radar/actions/workflows/radar.yml) → 点击最近一次成功的运行 → Summary 下方看榜单。首次没有运行记录时，点 Run workflow，选择 main 并确认。只需查看上一期时不用重新运行。

- 每小时第 23 分钟计划运行，可能延迟或跳过。电脑可关机。在工作流右上角菜单选择 Disable workflow 可暂停。每次限时 2 分钟，请留意全账号共享的 Actions 免费额度。
- 编辑 [watchlist.txt](watchlist.txt)，每行一个用户名。样例可删。只匹配公开榜单中通过筛选的作者，搜索链接可手动补查。
- 从 [FeedSieve](https://api.feedsieve.win/v1/hot) 读取公开近期榜和日榜，不登录 X，不发送名单或自动互动。第三方接口可能变更、限流或停用。无需 API 密钥。
- 中文榜有主题限制。AI、美股、科技按摘要关键词筛选，可能重叠或误判。跳过以 @ 开头的回复，并尽量排除政治、成人、推广内容。无图像审核。每组展示前 10 条，表中浏览量为公开数据，不能用于计算分成资格。
- 排名先看星标，再按平均每小时浏览量。暂未采集跨时段增量，未开启手机推送。
- 本地复现需要 Python 3.10+、时区数据库和 curl。在项目根目录运行 `python3 -m unittest` 和 `python3 radar.py`。
