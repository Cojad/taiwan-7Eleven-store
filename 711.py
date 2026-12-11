import os

import httpx
from bs4 import BeautifulSoup

from store_io import SCRIPT_DIR, update_readme, write_outputs

# 設 DEBUG_HTML=1 時將各縣市原始回應存為 {縣市}.html 供除錯（已 gitignore）
DEBUG_HTML = os.environ.get("DEBUG_HTML") == "1"


def main():
    all_stores = {}

    with httpx.Client(base_url="https://www.ibon.com.tw") as client:
        # 取得城市列表
        res = client.get("/retail_inquiry.aspx")
        cities = [opt.text.strip() for opt in BeautifulSoup(res.text, "html.parser").select("#Class1 option")]
        
        print(f"正在處理 {len(cities)} 個城市...")

        for city in cities:
            print(f"處理城市: {city}")
            res = client.post("/retail_inquiry_ajax.aspx", data={"strTargetField": "COUNTY", "strKeyWords": city})

            if DEBUG_HTML:
                filename = city.replace("/", "_")
                with open(os.path.join(SCRIPT_DIR, f"{filename}.html"), "w", encoding="utf-8") as f:
                    f.write(res.text)
                print(f"  已儲存 {filename}.html")

            # 只選擇 store_table 中的 tr，排除表頭和其他 tr
            table = BeautifulSoup(res.text, "html.parser").select_one("table.font16")
            if not table:
                print(f"  找不到表格，繼續下一個城市")
                continue
            print(f"  找到表格，有 {len(table.select('tr'))} 行")

            all_stores.update({
                cols[0].text.strip(): {
                    "store": cols[1].text.strip(),
                    "address": cols[2].text.strip()
                }
                for row in table.select("tr")
                if row.get("style") and (cols := row.select("td")) and len(cols) >= 3
            })
            print(f"  完成，已處理 {len([r for r in table.select('tr') if r.get('style')])} 筆店鋪")

    # stores-711.* 為與其他品牌一致的命名；stores.* 為歷史名稱，下游既有使用，不可移除
    write_outputs(all_stores, "stores-711", aliases=("stores",))
    update_readme("7-ELEVEN", len(all_stores))

if __name__ == "__main__":
    main()