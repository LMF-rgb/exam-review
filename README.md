# 期末复习 · 大一上

康复治疗技术大一上的期末复习站：把一学期的豆包课堂纪要整理成能直接用的复习工具。

当前有两套形态：

| 形态 | 入口 | 数据 | 权限 |
|---|---|---|---|
| 授权版（推荐） | `node server/server.js` | 服务端 `server/private/materials.json` | 邀请码兑换 + 管理员后台，后端强校验 |
| 静态公开版（旧） | https://lmf-rgb.github.io/exam-review/ | 公开 `data.js` | 无，任何人可看 |

> 授权版的完整说明（数据库、权限逻辑、部署、测试结果）见 [docs/授权系统.md](docs/授权系统.md)。
> 注意：GitHub Pages 旧版是公开的，要真正做授权就用服务端版，别把新版推到 Pages。

## 功能

| 页面 | 做什么 |
|---|---|
| 总览 | 倒计时、近期硬截止、按挂科风险排的复习顺序、各科进度 |
| 背诵 | 6 科共 423 张问答卡，遮住答案自测，点卡片翻面，标记「记住了 / 没记住」 |
| 刷题 | 6 科 326 题，按真实题型：单选 / 多选 / 判断 / 填空 / 简答 / 案例，骨骼肌肉是抽考卡 |
| 错题 | 做错自动收录，第二天、第七天复盘，两次都对才算过 |
| 提纲 | 6 份分科知识提纲（从 70 份课堂纪要合并而来） |

授权版的进度按学生存在服务端（换设备也能接着刷）；静态公开版的进度在浏览器 localStorage。

## 数据来源

`D:\录音纪要\_整理\` 下的 18 份 markdown（6 份提纲 + 6 份背诵单 + 6 份题库），
由 `build_data.py` 解析成 `data.js`。

有新录音进来时：

```bash
# 1. 更新 D:\录音纪要\_整理\ 里的 md
# 2. 重新生成数据
python build_data.py
# 3. 提交
git add data.js && git commit -m "更新题库" && git push
```

## 本地运行

授权版（需 Node ≥ 22.5，零依赖）：

```bash
cd D:\项目\exam-review
set ADMIN_PASSWORD=换成够长的密码
node server\server.js
# 学生端 http://127.0.0.1:8787/
# 管理后台 http://127.0.0.1:8787/admin.html
```

跑验收测试：

```bash
node server/test.js
```

静态公开版（旧）：

```bash
python -m http.server 8288
# 打开 http://127.0.0.1:8288/
```

## 目录

```
index.html / login.html / admin.html   学生端 / 邀请码页 / 管理后台
css/app.css         样式（设计语言沿用「康复课表」：蓝色渐变头 / 圆角卡片 / 底部导航）
js/auth.js          启动前鉴权，拿到资料和进度后再加载 app.js
js/app.js           全部逻辑：路由、背诵、刷题、错题本、Markdown 渲染
server/server.js    HTTP 服务：路由 / 鉴权 / 限流 / 静态白名单
server/store.js     SQLite 数据层：用户 / 邀请码 / 会话 / 进度
server/test.js      验收测试（60 项断言）
server/private/     受保护资料（不对外静态提供）
data.js             静态公开版的生成数据
build_data.py       markdown → data.js + server/private/materials.json
tools/gen_icon.py   PWA 图标
sw.js / manifest    PWA，可加到手机桌面离线用（/api/ 不走缓存）
```