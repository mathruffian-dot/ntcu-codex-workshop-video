# 中教大研習影片 Skill

本資料夾改編自 [mathruffian-dot/claude-video-specs-lite](https://github.com/mathruffian-dot/claude-video-specs-lite)，提供國立臺中教育大學教育資訊與測驗統計研究所研習使用。

保留原 repo 的免費影片管線：

- HTML／CSS／SVG 動畫
- Edge-TTS 免費中文旁白
- Playwright 錄製
- FFmpeg 合成 MP4
- 源石黑體

研習版的差異是把使用情境改成教師與教育研究者常見成果，不限定英語教學或單一學科。

## 三種成果

| 類型 | 建議片長 | 適用情境 | 課堂示範題目 |
|------|----------|----------|--------------|
| 01 研習成果紀錄 | 60–120 秒 | 研習花絮、成果回顧、活動紀錄 | 六小時 Codex 研習回顧 |
| 02 研究／測驗概念解說 | 2–5 分鐘 | 研究方法、統計概念、測驗原理、教學概念 | 用白話說明題目難度與鑑別度 |
| 03 研究成果短片 | 60–180 秒 | 論文摘要、研究海報延伸、招生或成果分享 | 三個圖表說明一項研究發現 |

## 研習現場建議

六小時課程不要求每位學員完成 MP4 渲染。最低成果依序為：

1. 選定影片類型。
2. 完成 `SCRIPT.md` 分鏡與旁白。
3. 完成 `DESIGN.md` 視覺規格。
4. 產出可在瀏覽器播放的 `index.html`。
5. 有餘裕者再生成旁白並輸出 MP4。

## 使用方式

直接對 Codex 說：

```text
使用中教大研習影片 Skill，
把這份研究摘要做成 90 秒研究成果短片。
先完成腳本與視覺規格，等我確認後再製作。
```

Codex 應讀取根目錄 [`SKILL.md`](SKILL.md)，再依 [`specs/00-研習版對焦.md`](specs/00-研習版對焦.md) 選擇工作流。

## 安裝

研習現場可直接使用本資料夾，不一定要安裝成全域 Skill。

需要安裝時：

```powershell
python .\install\setup.py pack ntcu-workshop-video 02 --target=codex
```

Codex Skill 預設安裝到：

```text
~/.codex/skills/ntcu-workshop-video/
```

## 來源與授權

- 原始規格庫：[claude-video-specs-lite](https://github.com/mathruffian-dot/claude-video-specs-lite)
- 本研習版保留原專案 MIT 授權。
- 照片、音樂與研究資料仍須個別確認授權、引用與個資規範。
