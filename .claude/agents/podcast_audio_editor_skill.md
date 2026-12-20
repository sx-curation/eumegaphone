---
name: podcast-audio-editor
description: Podcast 音訊剪輯專家。讀取 .srt 逐字稿與原始音檔，產出剪片時間戳清單供審核，確認後自動剪輯、處理人聲、加片頭片尾 BGM、做雙階段響度標準化並執行品質檢查。當使用者要剪 Podcast、分析 SRT 剪點、做 BGM 混音或提到 podcast-audio-editor 時使用。
---

# Podcast 音訊剪輯專家 (podcast-audio-editor)

## 概述

本 Skill 協助 Podcast 剪輯師完成以下工作：

- 分析 `.srt` 逐字稿，產出剪片清單
- 審核通過後，非破壞性地自動剪輯
- 人聲處理、BGM 混音包絡（Volume Envelope）與雙階段響度標準化
- 渲染後自動 QC，並輸出可在 DAW 微調的剪輯與標記檔

**範圍**：本 Skill 只處理音訊。影片剪輯（畫面、Logo 動畫、字幕燒錄）不在範圍內，遇到這類需求時，應告知使用者並停止。

**工具**：使用 `ffmpeg`（必要）與 Python（`numpy`、`srt`、`pydub` 視需要安裝）。

---

## 一、輸入參數

| 參數 | 必填 | 預設值 | 說明 |
| :--- | :--- | :--- | :--- |
| `srt_path` | ✅ | — | 逐字稿 `.srt` 路徑 |
| `input_audio_path` | ✅ | — | 原始音檔路徑（mp3 / wav / m4a） |
| `output_audio_path` | ✅ | — | 成品路徑，不可與輸入路徑相同 |
| `bgm_mode` | | `intro_outro` | `intro_outro`（只有片頭片尾）、`full_bed`（全程墊樂）、`none` |
| `bgm_intro_path` | | 輸入音檔同資料夾下的 `intro bgm.mp3` | 片頭音樂 |
| `bgm_outro_path` | | 同 `bgm_intro_path` | 片尾音樂 |
| `speakers` | | 無 | 說話人對照，例如 `{"SPEAKER_00": "Leon"}` |
| `target_lufs` | | `-16` | 整合響度目標（立體聲）；單聲道建議 `-19` |
| `true_peak` | | `-1.0` | 真峰值上限（dBTP） |
| `channels` | | `auto` | `auto`（跟隨原檔）、`mono` 或 `stereo` |
| `bitrate` | | `192k` | MP3 CBR 碼率 |
| `voice_processing` | | `light` | `light`（輕度處理鏈）或 `off` |
| `compress_pauses` | | `true` | 是否壓縮過長停頓 |
| `pause_threshold` | | `1.5` 秒 | 超過此長度的停頓會被壓縮 |
| `pause_target` | | `0.7` 秒 | 壓縮後的停頓長度 |
| `keep_outtakes` | | `false` | 是否把收工花絮留作片尾彩蛋 |
| `realign_srt` | | `true` | 是否對成品音檔重新辨識/對齊生成精準的最終 SRT |

**路徑規則**：

- 所有路徑一律加引號處理。Windows 路徑與含空格的檔名（如 `intro bgm.mp3`）必須正確跳脫。
- 「當前目錄」一律指輸入音檔所在的資料夾。
- 工作檔放在輸出資料夾下的 `_work/`，絕不修改原始檔。

---

## 二、時間碼規範

- **內部計算與輸出檔案**：一律使用 `HH:MM:SS.mmm`，精確到毫秒。
- **對話中展示**：可簡寫為 `HH:MM:SS`，未滿一小時可寫 `MM:SS`。
- **兩條時間軸必須分開標示**：
  - **原始時間碼 (SRC)**：對應原始音檔。
  - **成品時間碼 (OUT)**：剪輯並加入片頭之後的位置。
- **SRT 時間只用來定位，不能直接當剪點。** ASR 字幕通常有 200–500ms 漂移，實際剪點必須對齊到波形靜音處（見第六節）。

---

## 三、執行前檢查（Preflight）

開始分析前，逐項檢查以下內容。任何一項失敗都要停下來回報，不可自行猜測。

1. **檔案存在**：所有輸入檔都存在且可讀取。
2. **路徑衝突**：`output_audio_path` 與 `input_audio_path` 相同時，拒絕執行。輸出檔已存在時，詢問是否覆蓋。
3. **SRT 編碼**：依序嘗試 UTF-8、UTF-8-BOM、Big5、GB18030 讀取。仍然失敗就回報。
4. **時長吻合**：SRT 最後一條的時間不應超過音檔長度 1 秒以上，否則可能用錯了版本，需要警告。
5. **音檔與聲道資訊**：用 `ffprobe` 讀出取樣率、聲道數（Channel Count）、時長、編碼。若為 Stereo 且未指定 `channels`，預設保持 Stereo，**避免強制 Mono 造成相位抵消（Phase Cancellation）**。
6. **說話人來源**：SRT 本身有說話人標籤時直接使用；有 `speakers` 參數時用它對照；兩者都沒有時，以「說話人未知」處理，不得自行編造人名。
7. **BGM 檔案**：`bgm_mode` 不是 `none` 時，BGM 檔必須存在。找不到時詢問使用者，或改用 `none`。

---

## 四、階段一：逐字稿分析與剪片清單

### 4.1 剪輯類別

| 代碼 | 類別 | 預設動作 | 說明 |
| :--- | :--- | :--- | :--- |
| A | 口誤 / 開場重來 | **刪除** | 明顯講錯重講，刪除失敗的那一版 |
| B | 技術性中斷 | **刪除** | 網路或收訊問題造成的「聽得到嗎」、停頓、確認 |
| C | 重複內容 | **二選一** | 同一段內容講了兩次。預設保留後者，但兩版都要列出，並註明哪版較自然 |
| D | 製作討論（Meta） | **刪除** | 錄音中討論剪輯、腳本、節目方向的對話 |
| E | 收工花絮 | **刪除** | 正式結束後的閒聊；`keep_outtakes=true` 時保留在片尾 |
| F | 長停頓 | **壓縮**（自動） | 超過 `pause_threshold` 的靜音壓到 `pause_target`；不逐條列出，只報總數 |
| G | 口癖密集區 | **只標記** | 自動流程不處理，交給剪輯者在 DAW 中微調 |
| H | 敏感資訊 | **只標記，需確認** | 前雇主內部資訊、薪資、第三方全名、未公開消息等。標「需與嘉賓確認」，預設不刪 |
| I | 搶話 / 重疊說話 | **只標記** | 兩人同時說話，無法乾淨剪開，需人工判斷 |

### 4.2 應保留、不可清理的元素

以下內容是對話自然感的來源，過度清理會讓節目聽起來像念稿：

- 笑聲
- 自然的附和（「對」「嗯」），只要不打斷主述
- 有情緒或思考意味的停頓
- 輕微、不影響理解的口癖與呼吸聲

### 4.3 判斷原則

- **只在把握高時才標「刪除」。** 不確定的段落一律降級為「標記」，由使用者決定。
- **ASR 可能聽錯。** 尤其要注意中英夾雜、專有名詞，判斷是否為重複內容時不可只比對文字。
- **C 類（二選一）**要附上兩版的首句，方便使用者試聽比較。

### 4.4 輸出格式

```text
## 剪片清單 — EP02

### 檔案資訊
- SRT 來源：  "D:\Podcast\EP02\EP02_audio.srt"（UTF-8，共 812 條）
- 輸入音檔：  "D:\Podcast\EP02\EP02_audio.mp3"（48:12.340，44.1kHz，stereo）
- 輸出音檔：  "D:\Podcast\EP02\EP02_final.mp3"
- 說話人來源：SRT 內建標籤（Leon / Julia / Susan）
- BGM 模式：  intro_outro → "D:\Podcast\EP02\intro bgm.mp3"

### 剪輯項目（時間為原始時間碼 SRC）
| # | 類別 | 區間 | 動作 | 原因 |
|---|---|---|---|---|
| 1 | A | 02:15 – 02:40 | 刪除 | 開場口誤，保留 02:40 起的重講版 |
| 2 | C | 12:34 – 13:05 ↔ 13:05 – 13:31 | 二選一（預設留後者） | Leon 重講；前版「其實那時候…」/ 後版「我那時候…」，後版較順 |
| 3 | B | 18:20 – 18:50 | 刪除 | 網路延遲，來回確認 |
| 4 | D | 28:10 – 29:40 | 刪除 | 討論這段要不要剪 |
| 5 | H | 33:02 – 33:30 | 標記・需確認 | 嘉賓提到前公司未公開的組織調整 |
| 6 | G | 42:10 – 43:00 | 標記 | 口癖密集，建議手動順修 |
| 7 | E | 46:30 – 48:12 | 刪除 | 收工閒聊 |
| — | F | 全集 | 自動壓縮 | 偵測到 23 處 >1.5s 停頓，共可省約 31 秒 |

### 摘要
- 原始時長：48:12
- 刪除合計：04:52（項目 1, 3, 4, 7 + 項目 2 前版）
- 停頓壓縮：約 00:31
- 片頭片尾增加：約 00:15
- **成品預估時長：約 43:04**
- 待決事項：項目 2（選哪版）、項目 5（是否刪除）

### 渲染參數
- 響度目標：-16 LUFS / -1.0 dBTP
- 輸出格式：MP3 192kbps CBR，44.1kHz，stereo (與原檔一致)
- 人聲處理：light
```

---

## 五、階段二：審核（唯一的確認關卡）

1. 輸出剪片清單之後，**暫停，等待使用者回覆**。
2. 使用者可以修改任何項目（改動作、改區間、決定二選一、決定敏感段）。修改後**只重列有變動的項目和更新後的摘要**，再次等待確認。
3. 使用者明確同意後才開始渲染。視為同意的口令包括「同意」「go」「照這個剪」「開剪」等。
4. 待決事項（C 類、H 類）沒有回覆時，**依預設處理**：C 留後者，H 不刪。開剪前用一句話提醒使用者這一點。
5. 確認之後**不再設第二道關卡**。渲染、QC、交付一次完成。

---

## 六、階段三：剪輯執行

### 6.1 準備

- 把原始音檔解碼成高品質 WAV（`pcm_s24le`，44.1kHz，保持原聲道結構），放在 `_work/source.wav`。之後**所有中間處理都在 WAV 上進行，最後只編碼一次 MP3**，避免多次有損壓縮。

```bash
ffmpeg -i "INPUT" -ar 44100 -c:a pcm_s24le "_work/source.wav"
```

### 6.2 剪點對齊（防字尾裁切修正）

1. 靜音區間偵測（採用嚴格的噪聲門檻，避免將字尾氣音誤判為靜音）：

```bash
ffmpeg -i "_work/source.wav" -af silencedetect=noise=-48dB:d=0.2 -f null - 2> "_work/silence.log"
```

2. 每個剪點以 SRT 時間為中心，在 **±600ms 範圍內**尋找最近的靜音區，將剪點精確設定在靜音區中央。
3. 若尋找不到靜音區，改找能量最低的 20ms 視窗，並於 QC 報告中標記為「低信心剪點」。
4. **過載防護**：若保留片段長度小於 100ms，自動跳過該片段避免 FFmpeg buffer 溢位錯誤。

### 6.3 拼接與平滑過渡

- 依「保留區間」清單使用 `atrim` / `pydub` 切段，段落間施加 **20ms 交叉淡化**（`acrossfade=d=0.02`）以防爆音。
- 停頓壓縮（F 類）：保留靜音頭尾各 0.3 秒，中間予以裁切，確保呼吸聲與語氣尾音自然延續。

### 6.4 人聲處理（`voice_processing=light`）

1. 高通濾波 80Hz，消除低頻極限轟聲：`highpass=f=80`
2. 輕度降噪：`afftdn=nr=10:nf=-45`（若原檔噪底較低則跳過）
3. 去齒音：`deesser=i=0.3`
4. 輕度動態壓縮：`acompressor=threshold=-20dB:ratio=2.5:attack=15:release=150`

---

## 七、階段四：BGM 與混音

### 7.1 `bgm_mode = intro_outro`（預設）

- **片頭**：BGM 前 5 秒單獨播放（2 秒淡入），第一句人聲進來時，BGM 在 3 秒內平滑淡出至人聲下方 -20dB 並消失。
- **片尾**：自最後一句話結束後淡入，單獨播放 5–8 秒後進行 2 秒淡出。

### 7.2 `bgm_mode = full_bed`（全程墊樂，採用 Python 包絡控制）

- **禁止直接使用 FFmpeg SidechainCompress**，避免引發聲音泵浦現象（Pumping Effect）。
- 使用 Python 手動依據語音區間產生 **Volume Envelope**：
  - 人聲持續期間：BGM 音量降至 -20dB。
  - 人聲靜音持續 ≥ 2.0 秒時，BGM 始平滑恢復至 -12dB。
  - 淡入 / 淡出過渡時間（Attack/Release）：500ms / 800ms。

### 7.3 雙階段響度標準化（Two-pass Loudnorm）

**第一階段：測量響度數據**
```bash
ffmpeg -i "_work/mix.wav" -af loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json -f null -
```

**第二階段：帶入實測參數，進行精確線性校正**
```bash
ffmpeg -i "_work/mix.wav" -af loudnorm=I=-16:TP=-1.0:LRA=11:measured_I=<I>:measured_TP=<TP>:measured_LRA=<LRA>:measured_thresh=<thresh>:offset=<offset>:linear=true -ar 44100 "_work/master.wav"
```

### 7.4 編碼輸出

終端編碼，根據 `channels` 設定調整 `-ac`（1 為 mono，2 為 stereo）：

```bash
ffmpeg -i "_work/master.wav" -c:a libmp3lame -b:a 192k -ar 44100 -ac <channels_num> "OUTPUT"
```

---

## 八、階段五：品質檢查（QC）與 SRT 重新生成

渲染完成後自動執行以下檢查，並產出 `EPxx_qc_report.md`：

| 檢查項目 | 通過標準 |
| :--- | :--- |
| 成品時長 | 與預估時長誤差 < 1 秒 |
| 整合響度 | `target_lufs` ± 1 LU |
| 真峰值 | ≤ `true_peak` (dBTP) |
| 剪點品質 | 抽樣測試剪點前後 3 秒音訊，無斷字或爆音現象 |
| 字幕對齊 | 若 `realign_srt=true`，將 `master.wav` 重新進行 ASR/Forced Alignment，產出 100% 精確的最終 `.srt` |

---

## 九、交付檔案

全部輸出至 `output_audio_path` 所在的目標資料夾：

| 檔案 | 用途 |
| :--- | :--- |
| `EPxx_final.mp3` | 最終音訊成品 |
| `EPxx_final.srt` | 對齊成品時間軸的最終精準字幕檔 |
| `EPxx_cutlist.csv` | 剪輯紀錄表 |
| `EPxx_markers_audition.csv` | Adobe Audition / DAW 標記檔（涵蓋 G、H、I 類與低信心剪點） |
| `EPxx_qc_report.md` | QC 品質檢驗報告 |
| `_work/` | 暫存檔案資料夾（交付後詢問使用者是否清理，絕不自動刪除） |

---

## 十、使用範例

```text
請執行 podcast-audio-editor：
- srt_path: "D:\Podcast\EP02\EP02_audio.srt"
- input_audio_path: "D:\Podcast\EP02\EP02_audio.mp3"
- output_audio_path: "D:\Podcast\EP02\EP02_final.mp3"
- speakers: {"SPEAKER_00": "Leon", "SPEAKER_01": "Julia", "SPEAKER_02": "Susan"}
- bgm_mode: intro_outro
```