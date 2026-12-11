# Taiwan Convenience Store Scraper

## Overview
這個專案提供台灣四大超商（7-ELEVEN、全家、萊爾富、OK超商）門市列表爬蟲，
也可直接取用已抓取好的資料檔快速使用。

- 採用 Github Action 每日自動更新
- 參考文章：[iThome - 使用爬蟲取得 7-11 門市清單](https://ithelp.ithome.com.tw/articles/10193779)
- 參考來源：[owenworktest/taiwan-7Eleven-store](https://github.com/owenworktest/taiwan-7Eleven-store) 提供另外三大超商的來源及相關程式碼

## 資料集

| 超商 | 檔名前綴 | 筆數 | 更新日期 | 爬蟲 | 資料來源 |
| --- | --- | --- | --- | --- | --- |
| 7-ELEVEN | `stores-711` | 7368 | 2026/12/11 | `711.py` | ibon 門市查詢 |
| 全家 | `stores-familymart` | 4548 | 2026/12/11 | `familymart.py` | 全家店鋪地圖 api.map.com.tw |
| 萊爾富 | `stores-hilife` | 1860 | 2026/12/11 | `hilife.py` | 萊爾富官網 webapi |
| OK超商 | `stores-okmart` | 372 | 2026/12/11 | `okmart.py` | OK超商官網門市查詢（含 OK mini） |

> 7-ELEVEN 另會輸出內容完全相同的 `stores.*`（無品牌後綴的歷史檔名），供既有下游繼續使用；新串接請使用 `stores-711.*`。

## Project Structure
```
.
├─ 711.py                          # 7-ELEVEN 爬蟲
├─ familymart.py                   # 全家爬蟲
├─ hilife.py                       # 萊爾富爬蟲
├─ okmart.py                       # OK超商爬蟲
├─ store_io.py                     # 共用：全形轉半形、輸出檔案、更新 README
├─ stores.yaml / .json / -pretty.json              # 7-ELEVEN 門市資料（歷史名稱相容性保留）
├─ stores-711.yaml / .json / -pretty.json          # 7-ELEVEN 門市資料
├─ stores-familymart.yaml / .json / -pretty.json   # 全家門市資料
├─ stores-hilife.yaml / .json / -pretty.json       # 萊爾富門市資料
├─ stores-okmart.yaml / .json / -pretty.json       # OK超商門市資料
└─ requirements.txt                # 依賴
```

## Output Formats
每個品牌都會同步輸出三種格式，內容完全相同，依使用情境選用：

| 檔名 | 格式 | 適合用途 |
| --- | --- | --- |
| `{前綴}.yaml` | YAML | 給人看、版本控制 diff 友善 |
| `{前綴}.json` | JSON（單行壓縮） | 程式讀取、檔案最小化 |
| `{前綴}-pretty.json` | JSON（indent=2） | 給人看、跨語言除錯 |

四個品牌的資料結構一致，皆以門市編號（字串）為 key：
```json
{
  "110817": { "store": "千翔", "address": "台北市中正區許昌街17號1樓" }
}
```

## Usage

若不需要最新資料，可直接使用 repo 內已生成的檔案，不必跑爬蟲。

### 本地執行

四支爬蟲各自獨立，**跑哪支就只更新哪家的檔案**，彼此不影響。
請在 repo 根目錄執行（四支共用 `store_io.py`，換目錄會 import 失敗）。

```bash
# 1. 建立虛擬環境並安裝依賴（第一次才需要）
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. 只更新想要的超商
python 711.py          # 7-ELEVEN
python familymart.py   # 全家
python hilife.py       # 萊爾富
python okmart.py       # OK超商
```

| 指令 | 產出檔案 | 請求數 |
| --- | --- | --- |
| `python 711.py` | `stores-711.yaml` / `.json` / `-pretty.json`（另寫一份相同內容的 `stores.*`） | 24 |
| `python familymart.py` | `stores-familymart.yaml` / `.json` / `-pretty.json` | 2 |
| `python hilife.py` | `stores-hilife.yaml` / `.json` / `-pretty.json` | 2 |
| `python okmart.py` | `stores-okmart.yaml` / `.json` / `-pretty.json` | 2 |

每支跑完會順手更新上方資料表中**自己那一列**的筆數與日期，不會動到其他品牌。

除錯 7-ELEVEN 時可設 `DEBUG_HTML=1`，會把各縣市原始回應另存為 `{縣市}.html`（已 gitignore）：

```bash
DEBUG_HTML=1 python 711.py
```

> **跑 `hilife.py` 請節制。** 萊爾富短時間內約十幾次請求就會整站 403 封鎖數小時。
> 它一次請求就能取回全部門市，失敗時不要重試，等待即可。

### 直接讀取資料檔

```python
import json

with open("stores-familymart.json", encoding="utf-8") as f:
    stores = json.load(f)

print(stores["020909"])
# {'store': '全家芳苑王功店', 'address': '彰化縣芳苑鄉芳漢路王功段535號'}
```

### 合併四家

**店號在不同品牌間會重複**（例如萊爾富與 OK超商都是 4 碼店號，目前已有數筆相同），
合併時務必加上品牌前綴：

```python
import json

BRANDS = {
    "711": "stores-711.json",
    "familymart": "stores-familymart.json",
    "hilife": "stores-hilife.json",
    "okmart": "stores-okmart.json",
}

all_stores = {}
for brand, path in BRANDS.items():
    with open(path, encoding="utf-8") as f:
        for store_id, info in json.load(f).items():
            all_stores[f"{brand}-{store_id}"] = {"brand": brand, **info}
```

### 不想自己跑爬蟲

直接抓 repo 內每日更新的檔案即可：

```bash
curl -O https://raw.githubusercontent.com/Cojad/Taiwan-Convenience-Stores-List/master/stores-familymart.json
```

## Notes
- 使用非公開 API 請保持禮貌，避免造成伺服器負擔；建議對資料做好快取與重用，沒有特殊需求可直接每日從本專案抓取最新資料。
- 各家原始資料的全形使用差異極大（全家約 99% 地址用全形數字，7-ELEVEN 幾乎全半形），
  輸出前已統一將全形英數標點轉為半形，下游可直接做跨品牌地址搜尋。
- 全家的 `api.map.com.tw` 金鑰由爬蟲從店鋪地圖頁面即時抓取，不寫死；該站僅支援 `http`。
- 萊爾富的 Akamai WAF 會比對 TLS 指紋，一般 HTTP 客戶端（httpx / requests）會直接 403，
  因此 `hilife.py` 使用 `curl_cffi` 以 Chrome 指紋連線。
- 萊爾富 API 一次請求即可取回全部門市，**請勿**改寫成逐縣市迴圈，否則會觸發封鎖。
- 萊爾富原始地址帶有 3 碼郵遞區號前綴，爬蟲已移除以對齊其他品牌格式。
- 萊爾富部分門市名稱含 `(暫歇中)` 標記，資料保留原樣，下游如需過濾請自行處理。
- 萊爾富僅在 17 個縣市設點（無花蓮、台東、澎湖、金門、連江）。
- 爬蟲行為需遵循相關網站使用規範與法律。

## License
資料來源為各超商官方網站，請依照原服務條款使用。
