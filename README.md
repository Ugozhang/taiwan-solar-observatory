# 日光尺度

直接開啟 public/index.html 可離線瀏覽快照。外部參考連結須連網。

## GitHub Pages

1. 在 GitHub 新建空白公開 repository，建議取名 solar-atlas。若要使用帳號主站，可取名為「帳號.github.io」。已有主站請另建專案，以免覆蓋。
2. 將解壓後的內容放在 main 分支根目錄，保留 .github/workflows/pages.yml 隱藏檔。使用 GitHub Desktop 或 Git 上傳整個資料夾內容。請勿只上傳 ZIP。
3. 在 Settings → Pages → Build and deployment → Source 選 GitHub Actions。
4. 在 Actions → Solar Pages → Run workflow 手動執行一次。通過後點擊 github-pages 的網址。若初次 push 早於啟用 Pages，請在啟用後重跑。
5. 後續每週一台灣時間 06:17 排程檢查，也可手動執行。GitHub 可能延遲執行或暫停長期無活動的公開專案排程，請定期檢查 Actions。

## 本機與維護

在根目錄以 Python 3.11+ 及 curl 執行 python build.py。更新會重建 public/index.html。線上工作流程只部署產物，儲存庫內的快照不會自動提交。下載、資料格式、基準幣值或檢核失敗時不會部署，請在 Actions 查看紀錄。

- 修改版面、圖說、製造資料、建置報價及出處請編輯 template.html。更新地圖時同步檢查授權與標示。atlas.png 為原圖，圖源及授權見網頁地圖下方。
- build.py 讀取 OWID Grapher 的 solar-pv-cumulative-capacity、levelized-cost-of-energy、solar-pv-prices 和 OWID Energy CSV。欄位順序為 GW、人口、TWh、百分比、固定幣值美元/kWh。表中各地僅列所選年份有資料的項目，缺值不補零。iso.json 供瀏覽器轉換 ISO 3166 國別名稱。
- 來源連結均列在網站中。發電量包括其他太陽能技術，不可直接除以年底併網 PV 容量當作容量因數。製造地、廠商品牌與銷售市場是不同維度。報價與試算僅供教育用途。

## 五座城市模擬與雙幣換算

resources 內含五個代表點的歐盟 JRC PVGIS 5.3 PVcalc 原始 JSON。每個地點使用相同的 ERA5 2005–2023 年基準，避免因 API 改版而改變比較基準。網站五城表格各城市連結可重取 JSON。若換模型或座標，請同步更新 build.py、template.html 與對應原始檔。年發電量採 E_y，月平均發電量採每個月的 E_m，年際標準差採 SD_y，其他容量按比例縮放。這組資料和全國年度資料分開維護。

預設匯率採美國聯準會 G.5A 2025 年均值 https://www.federalreserve.gov/releases/g5a/20260105/default.htm ，使用 template.html 的 defaults 指定 TWD/USD、CNY/USD 及 USD/EUR 的數量。更改網頁匯率只影響本次檢視與 CSV。試算基準為新台幣，全球成本基準為美元，中國與義大利報價先折為美元再換為新台幣。各地回收期只比較同一成本與收益假設下的發電差異。

## 全球散布圖

potential.json 保存 ISO3 → [年 PVOUT, 洲別]。來源為 World Bank / ESMAP / Solargis (2020)，Global Photovoltaic Power Potential by Country（CC BY 4.0）。使用 Monthly data 工作表的 Yearly 欄乘 365，保留四位小數。洲別來自 ISO 3166 Countries with Regional Codes，中美洲與加勒比海歸北美洲。只繪製有同年人口、併網容量及長期潛力的地區。年度更新不改變氣候基準。全站人口缺漏以 OWID population-with-un-projections 的估計值或推估值補足。

- https://datacatalogfiles.worldbank.org/ddh-published/0038379/1/DR0046831/solargis_pvpotential_countryranking_2020_data.xlsx
- https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes
- https://datacatalogfiles.worldbank.org/ddh-published/0038379/1/DR0046835/global-pv-potential-study-raster-data-layers-globalsolaratlas.zip
- https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson

台灣為本站估算。重算時下載上述 ZIP 中 derived/PVOUT_level1.tif 及 Natural Earth GeoJSON，另安裝 numpy、rasterio。執行 python verify_pvout.py PVOUT_level1.tif ne_10m_admin_0_countries.geojson。輸出為代碼、有效格數、網格估值、網站值、相對差異。邊界版本可能造成微小差異。此工具獨立於網站自動更新，無須放入 GitHub 工作流程。

## 台灣建置費反推

template.html 內 casesTW 按台灣能源署 115 年度再生能源電能躉購費率審定會第 3 次會議紀錄表 1、表 3 建立，示例容量由本站選定。國際成本隨 OWID 資料更新，台灣預設值為 2026 年固定版本。推估建置上限時，可切換年運維費隨造價變動或固定在當前情境支出。請勿將試算視為市場均價、躉購費率或案場收益保證。


## License

The original source code of this project is licensed
under the MIT License.

## Data and Third-Party Materials

Third-party datasets, maps, images and technical
specifications remain subject to their respective
licenses and copyright terms.

The MIT License does not extend to third-party
materials unless explicitly stated otherwise.

## Disclaimer

This project is intended for educational, research
and public information purposes.

All calculations and simulations are based on
publicly available data and stated assumptions.

The results do not constitute financial, investment
or professional engineering advice.