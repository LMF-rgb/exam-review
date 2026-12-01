# 期末复习 · 大一上

康复治疗技术大一上的期末复习站：把一学期的豆包课堂纪要整理成能直接用的复习工具。

在线访问：https://lmf-rgb.github.io/exam-review/

## 功能

| 页面 | 做什么 |
|---|---|
| 总览 | 倒计时、近期硬截止、按挂科风险排的复习顺序、各科进度 |
| 背诵 | 6 科共 423 张问答卡，遮住答案自测，点卡片翻面，标记「记住了 / 没记住」 |
| 刷题 | 6 科 326 题，按真实题型：单选 / 多选 / 判断 / 填空 / 简答 / 案例，骨骼肌肉是抽考卡 |
| 错题 | 做错自动收录，第二天、第七天复盘，两次都对才算过 |
| 提纲 | 6 份分科知识提纲（从 70 份课堂纪要合并而来） |

所有进度存在浏览器 localStorage，换设备不同步。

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

```bash
python -m http.server 8288
# 打开 http://127.0.0.1:8288/
```

需要起 HTTP 服务（Service Worker 和 manifest 在 file:// 下不可用）。

## 目录

```
index.html          单页入口
css/app.css         样式（设计语言沿用「康复课表」：蓝色渐变头 / 圆角卡片 / 底部导航）
js/app.js           全部逻辑：路由、背诵、刷题、错题本、Markdown 渲染
data.js             生成的数据（背诵卡 + 题库 + 提纲）
build_data.py       markdown → data.js
tools/gen_icon.py   PWA 图标
sw.js / manifest    PWA，可加到手机桌面离线用
```