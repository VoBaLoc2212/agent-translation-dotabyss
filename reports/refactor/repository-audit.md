# Kiểm toán repository Dot Abyss

## Phạm vi và kết luận

- Repository: `/home/asatakakuserver/agent-translation-dotabyss`
- Commit được kiểm toán: `99184ad317ffb90be215451082dc9c0360dff815`
- Phạm vi: toàn bộ **4283 file tracked**; không sửa source, pipeline, tài liệu gốc hay bản dịch.
- Source of truth hiện hành là `TRANSLATION_PROGRESS_VI.md`: workflow **V2** `ja.json → semantic chunks → vi.json`; workflow asset TXT **V1** đã `ARCHIVED`.
- Kết luận chính: ranh giới V2/V1 đã được ghi rõ trong docs, nhưng repository vẫn chứa một khối lớn script one-off/V1 có thể ghi asset VI, đường dẫn ổ đĩa Windows và staging lịch sử. Không nên chạy tự động các script đó.

## Bản đồ component

| Component | Phân loại | Vai trò / chính sách |
|---|---|---|
| `.hermes.md`, `TRANSLATION_PROGRESS_VI.md` | `ACTIVE_V2` | Chỉ thị và source of truth của workflow hiện hành. |
| `dotabyss-translation-main/translations/novels/*/ja.json` | `DO_NOT_DELETE` | Nguồn Nhật chuẩn; phải bảo toàn. |
| `dotabyss-translation-main/translations/novels/*/vi.json` | `ACTIVE_V2` | Output V2; chỉ hoàn tất sau structural + linguistic QA. |
| `dotabyss-translation-main/translations/novels/*/en.json` | `REFERENCE` | Chỉ đối chiếu phụ; không ưu tiên hơn JA. |
| `AGENTWORKING/` | `LEGACY_V1` | 61 file archive của pipeline EN-match/asset TXT; README đã cảnh báo không chạy tự động. |
| `Translation/` | `LEGACY_V1` | 1.159 file asset/Text V1; dữ liệu tham khảo/translation memory, không phải completion V2. |
| `dotabyss-rpg-vn-translator/work/` | `HISTORICAL_OUTPUT` / `POSSIBLY_REDUNDANT` | 720 file staging, QA, diff, tracker và script theo scene; không phải source of truth. |
| `dotabyss-rpg-vn-translator/` ngoài `work/` | `ACTIVE_V2` / `REFERENCE` | Skill, quy tắc, glossary, template. |
| `dotabyss-translation-main/tools/`, `.github/`, non-novel translations | `REFERENCE` | Tooling/dữ liệu upstream CDN zh_Hant song song; không phải pipeline Việt V2. |
| `dotabyss-translation-main/reports/` | `HISTORICAL_OUTPUT` | Snapshot migrate/gap/MT/coverage; không dùng làm trạng thái live. |

Phân loại đầy đủ từng file, lý do và cờ rủi ro nằm trong `file-classification.json`. Tổng số theo lớp: `ACTIVE_V2`=263, `DO_NOT_DELETE`=964, `HISTORICAL_OUTPUT`=599, `LEGACY_V1`=1220, `POSSIBLY_REDUNDANT`=213, `REFERENCE`=1024, `UNCLASSIFIED`=0.

## Tình trạng dữ liệu V2 kiểm tra trực tiếp

- `ja.json`: **964** scene; `en.json`: **964**; `vi.json`: **248**.
- Trong các cặp có cả JA và VI: **164** cặp khớp thứ tự key, **83** cặp lệch key/thứ tự, **0** cặp parse lỗi.
- Có **1** `vi.json` không có `ja.json`: `evs_10300010401`.
- Frontmatter tiến trình ghi 247 `vi.json`, nhưng scan commit thực tế thấy 248; snapshot tiến trình vì vậy đang chậm **1 file**. Các số 164 khớp / 83 lệch vẫn đúng cho 247 cặp JA–VI.

## Phát hiện rủi ro

### 1. Hard-coded drive và tính di động

- Tìm thấy **382 file text** chứa tham chiếu kiểu `E:/`, `E:\`, `C:\`, `D:\` hoặc `X:\`; trong đó **242 script Python**.
- Phân bố đáng chú ý: **40** file trong `AGENTWORKING/`, **328** file trong `dotabyss-rpg-vn-translator/work/` (phần còn lại chủ yếu manifest/log/report lịch sử).
- Đây là vi phạm quy ước path tương đối của skill và khiến script phụ thuộc máy tác giả. Danh sách đầy đủ + dòng nằm trong JSON.

Các trường hợp ngoài vùng `work/` đáng chú ý:
- `AGENTWORKING/analyze_asset.py` (dòng 3)
- `AGENTWORKING/build_complete_vi_json.py` (dòng 9, 10, 11, 12, 75)
- `AGENTWORKING/build_final_vi.py` (dòng 103, 185, 200)
- `AGENTWORKING/build_hmn_10500100001.py` (dòng 91, 92, 93)
- `AGENTWORKING/build_hmn_10500100002.py` (dòng 167, 231)
- `AGENTWORKING/build_mapping.py` (dòng 8, 11, 14)
- `AGENTWORKING/build_translate_hmn_10500100001.py` (dòng 12, 13, 14, 15, 16, 57, 219)
- `AGENTWORKING/build_vi_asset.py` (dòng 11, 17, 62, 147)
- `AGENTWORKING/build_vi_final.py` (dòng 5, 8, 12, 228)
- `AGENTWORKING/build_vi_hmn_105001.py` (dòng 179, 277, 292)
- `AGENTWORKING/build_vi_json.py` (dòng 6, 7, 26, 27, 92)
- `AGENTWORKING/build_vi_positional.py` (dòng 5, 9, 20, 224)
- `AGENTWORKING/check_asset.py` (dòng 4, 7, 17)
- `AGENTWORKING/check_asset2.py` (dòng 4, 7, 22)
- `AGENTWORKING/check_br.py` (dòng 2, 3)
- `AGENTWORKING/check_issues.py` (dòng 2, 3)
- `AGENTWORKING/check_ja_en.py` (dòng 6, 10)
- `AGENTWORKING/check_json.py` (dòng 3)
- `AGENTWORKING/check_lines.py` (dòng 2)
- `AGENTWORKING/check_match.py` (dòng 4, 5)
- `AGENTWORKING/check_missing.py` (dòng 4, 27)
- `AGENTWORKING/check_msg.py` (dòng 1)
- `AGENTWORKING/check_tags.py` (dòng 6, 9)
- `AGENTWORKING/count_records.py` (dòng 1)
- `AGENTWORKING/count_vi.py` (dòng 3)
- `AGENTWORKING/debug_json.py` (dòng 2)
- `AGENTWORKING/enumerate_text.py` (dòng 4)
- `AGENTWORKING/extract_asset_texts.py` (dòng 4)
- `AGENTWORKING/extract_mappings.py` (dòng 3, 6)
- `AGENTWORKING/final_build.py` (dòng 103, 183, 198)
- `AGENTWORKING/match_jp.py` (dòng 4, 8, 12)
- `AGENTWORKING/parse_jp.py` (dòng 5, 9)
- `AGENTWORKING/translate_full.py` (dòng 11, 12, 13, 14, 15)
- `AGENTWORKING/translate_full2.py` (dòng 12, 13, 14, 15, 16)
- `AGENTWORKING/translate_fuzzy.py` (dòng 12, 13, 14, 15, 16)
- `AGENTWORKING/translate_hmn10500100002.py` (dòng 5)
- `AGENTWORKING/translate_hmn105002.py` (dòng 12, 13, 14, 15, 16)
- `AGENTWORKING/translate_hmn_10500100001.py` (dòng 5, 9, 13, 239)
- `AGENTWORKING/translate_hmn_10500100001_fixed.py` (dòng 5, 9, 13, 194, 203)
- `AGENTWORKING/translate_with_vi_json.py` (dòng 12, 13, 14, 15, 16, 17, 151)
- `dotabyss-translation-main/check_vi.py` (dòng 3, 4)
- `dotabyss-translation-main/reports/client_version_new_keys.md` (dòng 3, 4)
- `dotabyss-translation-main/reports/import_client_version.md` (dòng 3)
- `dotabyss-translation-main/reports/migration_report.md` (dòng 5)
- `dotabyss-translation-main/tools/compare_author_download.py` (dòng 9)
- `dotabyss-translation-main/tools/compare_author_structure.py` (dòng 5)
- `dotabyss-translation-main/tools/compare_client_version.py` (dòng 9)
- `dotabyss-translation-main/tools/import_client_version.py` (dòng 12)
- `dotabyss-translation-main/tools/migrate_to_author_layout.py` (dòng 12, 29)
- `dotabyss-translation-main/translations/novels/translation_rules.md` (dòng 17)
- `dotabyss-translation-main/work/hmn_10250100001_build.py` (dòng 13)

### 2. V1 defaults và script có thể ghi `Translation/vi`

- `AGENTWORKING/README.md` xác nhận toàn thư mục là archive V1, nhưng nhiều script vẫn có output mặc định trỏ thẳng tới `Translation/vi/RedirectedResources/assets/unnamed_assetbundle`.
- Static AST xác định **167 script** có luồng path tới thao tác ghi asset VI. Không script nào được phép chạy mặc định trong V2.
- Không phát hiện script ghi vào `Translation/ja`; `Translation/ja` hiện chỉ có dữ liệu legacy/reference.

Danh sách script có thể ghi asset VI:
- `AGENTWORKING/build_final_vi.py` (dòng 192)
- `AGENTWORKING/build_final_vi_v2.py` (dòng 420)
- `AGENTWORKING/build_final_vi_v3.py` (dòng 436)
- `AGENTWORKING/build_final_vi_v4.py` (dòng 253)
- `AGENTWORKING/build_hmn_10500100001.py` (dòng 200)
- `AGENTWORKING/build_hmn_10500100002.py` (dòng 239)
- `AGENTWORKING/build_translate_hmn_10500100001.py` (dòng 212)
- `AGENTWORKING/build_vi.py` (dòng 131)
- `AGENTWORKING/build_vi_asset.py` (dòng 151)
- `AGENTWORKING/build_vi_final.py` (dòng 239)
- `AGENTWORKING/build_vi_hmn_105001.py` (dòng 284)
- `AGENTWORKING/build_vi_positional.py` (dòng 234)
- `AGENTWORKING/final_build.py` (dòng 190)
- `AGENTWORKING/translate_asset.py` (dòng 278)
- `AGENTWORKING/translate_asset_v2.py` (dòng 322)
- `AGENTWORKING/translate_asset_v3.py` (dòng 300)
- `AGENTWORKING/translate_asset_v4.py` (dòng 259)
- `AGENTWORKING/translate_final.py` (dòng 270)
- `AGENTWORKING/translate_final_v2.py` (dòng 268)
- `AGENTWORKING/translate_full.py` (dòng 113)
- `AGENTWORKING/translate_full2.py` (dòng 140)
- `AGENTWORKING/translate_fuzzy.py` (dòng 135)
- `AGENTWORKING/translate_hmn105002.py` (dòng 256)
- `AGENTWORKING/translate_hmn_10500100001_fixed.py` (dòng 205)
- `AGENTWORKING/translate_with_vi_json.py` (dòng 144)
- `dotabyss-rpg-vn-translator/work/build_hmn_10390100003.py` (dòng 204)
- `dotabyss-rpg-vn-translator/work/build_hmn_10400100003.py` (dòng 195)
- `dotabyss-rpg-vn-translator/work/build_hmn_10410100001.py` (dòng 190)
- `dotabyss-rpg-vn-translator/work/build_hmn_10410100003.py` (dòng 212)
- `dotabyss-rpg-vn-translator/work/build_hmn_10430100001.py` (dòng 158)
- `dotabyss-rpg-vn-translator/work/build_vi_assets.py` (dòng 126)
- `dotabyss-rpg-vn-translator/work/evs_10200010201_full/build_translation.py` (dòng 156)
- `dotabyss-rpg-vn-translator/work/evs_10200010401_full/apply_translation.py` (dòng 188)
- `dotabyss-rpg-vn-translator/work/evs_10200010501_full/generate_vi.py` (dòng 177)
- `dotabyss-rpg-vn-translator/work/evs_10200010601_full/generate_vi.py` (dòng 191)
- `dotabyss-rpg-vn-translator/work/evs_10200010701_full/generate_vi.py` (dòng 172)
- `dotabyss-rpg-vn-translator/work/evs_10200010801_full/generate_vi.py` (dòng 179)
- `dotabyss-rpg-vn-translator/work/evs_10200020101_full/generate_vi.py` (dòng 191)
- `dotabyss-rpg-vn-translator/work/evs_10200020201_full/generate_vi.py` (dòng 254)
- `dotabyss-rpg-vn-translator/work/evs_10200020301_full/generate_vi.py` (dòng 227)
- `dotabyss-rpg-vn-translator/work/evs_10200020401_full/generate_vi.py` (dòng 142)
- `dotabyss-rpg-vn-translator/work/evs_10200020501_full/generate_vi.py` (dòng 189)
- `dotabyss-rpg-vn-translator/work/evs_10200020601_full/generate_vi.py` (dòng 151)
- `dotabyss-rpg-vn-translator/work/evs_10200020701_full/generate_vi.py` (dòng 172)
- `dotabyss-rpg-vn-translator/work/evs_10200020801_full/generate_vi.py` (dòng 145)
- `dotabyss-rpg-vn-translator/work/hmn_10010100002_full/generate_vi.py` (dòng 181)
- `dotabyss-rpg-vn-translator/work/hmn_10010100003_full/generate_vi.py` (dòng 180)
- `dotabyss-rpg-vn-translator/work/hmn_10020100001_full/generate_vi.py` (dòng 216)
- `dotabyss-rpg-vn-translator/work/hmn_10020100002_full/generate_vi.py` (dòng 180)
- `dotabyss-rpg-vn-translator/work/hmn_10020100003_full/generate_vi.py` (dòng 218)
- `dotabyss-rpg-vn-translator/work/hmn_10030100001_full/generate_vi.py` (dòng 144)
- `dotabyss-rpg-vn-translator/work/hmn_10030100002_full/generate_vi.py` (dòng 175)
- `dotabyss-rpg-vn-translator/work/hmn_10030100003_full/generate_vi.py` (dòng 200)
- `dotabyss-rpg-vn-translator/work/hmn_10040100001_full/generate_vi.py` (dòng 200)
- `dotabyss-rpg-vn-translator/work/hmn_10040100002_full/generate_vi.py` (dòng 215)
- `dotabyss-rpg-vn-translator/work/hmn_10040100003_full/generate_vi.py` (dòng 168)
- `dotabyss-rpg-vn-translator/work/hmn_10050100001_full/generate_vi.py` (dòng 239)
- `dotabyss-rpg-vn-translator/work/hmn_10050100002_full/generate_vi.py` (dòng 137)
- `dotabyss-rpg-vn-translator/work/hmn_10050100003_full/generate_vi.py` (dòng 206)
- `dotabyss-rpg-vn-translator/work/hmn_10060100001_full/generate_vi.py` (dòng 189)
- `dotabyss-rpg-vn-translator/work/hmn_10060100002_full/generate_vi.py` (dòng 193)
- `dotabyss-rpg-vn-translator/work/hmn_10060100003_full/generate_vi.py` (dòng 219)
- `dotabyss-rpg-vn-translator/work/hmn_10070100001_full/generate_vi.py` (dòng 171)
- `dotabyss-rpg-vn-translator/work/hmn_10070100002_full/generate_vi.py` (dòng 216)
- `dotabyss-rpg-vn-translator/work/hmn_10070100003_full/generate_vi.py` (dòng 164)
- `dotabyss-rpg-vn-translator/work/hmn_10080100001_full/generate_hmn_10080100001_vi.py` (dòng 203)
- `dotabyss-rpg-vn-translator/work/hmn_10080100002_full/generate_vi.py` (dòng 178)
- `dotabyss-rpg-vn-translator/work/hmn_10080100003_full/generate_hmn_10080100003_vi.py` (dòng 229)
- `dotabyss-rpg-vn-translator/work/hmn_10090100001_full/generate_vi.py` (dòng 180)
- `dotabyss-rpg-vn-translator/work/hmn_10090100002_full/generate_vi.py` (dòng 151)
- `dotabyss-rpg-vn-translator/work/hmn_10100100001_full/translate_hmn_10100100001.py` (dòng 206)
- `dotabyss-rpg-vn-translator/work/hmn_10100100002_full/generate_vi.py` (dòng 213)
- `dotabyss-rpg-vn-translator/work/hmn_10100100003_full/generate_vi.py` (dòng 181)
- `dotabyss-rpg-vn-translator/work/hmn_10120100002_full/generate_vi.py` (dòng 197)
- `dotabyss-rpg-vn-translator/work/hmn_10120100003_full/generate_hmn_10120100003_vi.py` (dòng 174)
- `dotabyss-rpg-vn-translator/work/hmn_10130100001_full/generate_hmn_10130100001.py` (dòng 213)
- `dotabyss-rpg-vn-translator/work/hmn_10130100002_full/generate_vi.py` (dòng 150)
- `dotabyss-rpg-vn-translator/work/hmn_10130100003_full/generate_vi.py` (dòng 154)
- `dotabyss-rpg-vn-translator/work/hmn_10140100001_full/generate_hmn_10140100001_vi.py` (dòng 74)
- `dotabyss-rpg-vn-translator/work/hmn_10140100002_full/generate_hmn_10140100002_vi.py` (dòng 166)
- `dotabyss-rpg-vn-translator/work/hmn_10140100003_full/generate_hmn_10140100003_vi.py` (dòng 204)
- `dotabyss-rpg-vn-translator/work/hmn_10160100001_full/generate_hmn_10160100001_vi.py` (dòng 214)
- `dotabyss-rpg-vn-translator/work/hmn_10160100002_full/generate_vi.py` (dòng 162)
- `dotabyss-rpg-vn-translator/work/hmn_10160100003_full/translate_hmn_10160100003.py` (dòng 183)
- `dotabyss-rpg-vn-translator/work/hmn_10180100002_full/generate_hmn_10180100002_vi.py` (dòng 171)
- `dotabyss-rpg-vn-translator/work/hmn_10180100003_full/apply_translation.py` (dòng 229)
- `dotabyss-rpg-vn-translator/work/hmn_10190100001_full/build_vi.py` (dòng 181)
- `dotabyss-rpg-vn-translator/work/hmn_10190100002_full/generate_vi.py` (dòng 123)
- `dotabyss-rpg-vn-translator/work/hmn_10190100003_full/generate_vi.py` (dòng 190)
- `dotabyss-rpg-vn-translator/work/hmn_10200100001_full/build_vi.py` (dòng 187)
- `dotabyss-rpg-vn-translator/work/hmn_10200100002_full/generate_vi.py` (dòng 147)
- `dotabyss-rpg-vn-translator/work/hmn_10200100003_full/generate_vi.py` (dòng 192)
- `dotabyss-rpg-vn-translator/work/hmn_10210100001_full/build_vi.py` (dòng 211)
- `dotabyss-rpg-vn-translator/work/hmn_10210100002_build.py` (dòng 212)
- `dotabyss-rpg-vn-translator/work/hmn_10210100003_full/generate.py` (dòng 177)
- `dotabyss-rpg-vn-translator/work/hmn_10240100001_full/generate_vi.py` (dòng 159)
- `dotabyss-rpg-vn-translator/work/hmn_10240100002_full/build_vi.py` (dòng 180)
- `dotabyss-rpg-vn-translator/work/hmn_10240100003_full/build.py` (dòng 146)
- `dotabyss-rpg-vn-translator/work/hmn_10250100002_build.py` (dòng 230)
- `dotabyss-rpg-vn-translator/work/hmn_10250100003_build.py` (dòng 183)
- `dotabyss-rpg-vn-translator/work/hmn_10250100003_full/hmn_10250100003_build.py` (dòng 183)
- `dotabyss-rpg-vn-translator/work/hmn_10260100001_full/build_vi.py` (dòng 128)
- `dotabyss-rpg-vn-translator/work/hmn_10260100002_full/build.py` (dòng 39)
- `dotabyss-rpg-vn-translator/work/hmn_10260100003_full/build_vi.py` (dòng 164)
- `dotabyss-rpg-vn-translator/work/hmn_10280100001_full/build_vi.py` (dòng 140)
- `dotabyss-rpg-vn-translator/work/hmn_10280100002_full/build.py` (dòng 198)
- `dotabyss-rpg-vn-translator/work/hmn_10280100003_full/build_vi.py` (dòng 151)
- `dotabyss-rpg-vn-translator/work/hmn_10290100001_full/build_vi.py` (dòng 163)
- `dotabyss-rpg-vn-translator/work/hmn_10290100002_full/build_vi.py` (dòng 159)
- `dotabyss-rpg-vn-translator/work/hmn_10290100002_full/generate_vi.py` (dòng 154)
- `dotabyss-rpg-vn-translator/work/hmn_10290100003_full/build_vi.py` (dòng 189)
- `dotabyss-rpg-vn-translator/work/hmn_10310100002_full/build_vi.py` (dòng 202)
- `dotabyss-rpg-vn-translator/work/hmn_10310100003_full/build_asset_vi_hmn_10310100003.py` (dòng 207)
- `dotabyss-rpg-vn-translator/work/hmn_10310100003_full/build_vi.py` (dòng 203)
- `dotabyss-rpg-vn-translator/work/hmn_10320100001_full/build_vi.py` (dòng 143)
- `dotabyss-rpg-vn-translator/work/hmn_10320100002_full/build_vi.py` (dòng 136)
- `dotabyss-rpg-vn-translator/work/hmn_10320100003_full/build_vi.py` (dòng 191)
- `dotabyss-rpg-vn-translator/work/hmn_10330100001_full/build_asset_vi_hmn_10330100001.py` (dòng 138)
- `dotabyss-rpg-vn-translator/work/hmn_10330100002_full/build_asset_vi.py` (dòng 74)
- `dotabyss-rpg-vn-translator/work/hmn_10330100003_full/build_vi.py` (dòng 162)
- `dotabyss-rpg-vn-translator/work/hmn_10340100001_full/build_vi.py` (dòng 140)
- `dotabyss-rpg-vn-translator/work/hmn_10340100002_full/build_vi.py` (dòng 155)
- `dotabyss-rpg-vn-translator/work/hmn_10340100003_full/build_asset_vi.py` (dòng 148)
- `dotabyss-rpg-vn-translator/work/hmn_10360100001_full/script.py` (dòng 161)
- `dotabyss-rpg-vn-translator/work/hmn_10360100003_full/build_hmn_10360100003.py` (dòng 179)
- `dotabyss-rpg-vn-translator/work/hmn_10390100001_build.py` (dòng 149)
- `dotabyss-rpg-vn-translator/work/hmn_10390100002_full/build_vi.py` (dòng 140)
- `dotabyss-rpg-vn-translator/work/hmn_10400100001_full/build_vi.py` (dòng 172)
- `dotabyss-rpg-vn-translator/work/hmn_10400100002_full/build_vi.py` (dòng 152)
- `dotabyss-rpg-vn-translator/work/hmn_10410100001_full/build_hmn_10410100001.py` (dòng 190)
- `dotabyss-rpg-vn-translator/work/hmn_10410100002_full/build_vi.py` (dòng 161)
- `dotabyss-rpg-vn-translator/work/hmn_10420100001_full/build_vi.py` (dòng 203)
- `dotabyss-rpg-vn-translator/work/hmn_10420100002_full/build_vi.py` (dòng 141)
- `dotabyss-rpg-vn-translator/work/hmn_10420100003_full/build_vi.py` (dòng 203)
- `dotabyss-rpg-vn-translator/work/hmn_10430100002_full/build_vi.py` (dòng 77)
- `dotabyss-rpg-vn-translator/work/hmn_10430100003_full/build_vi.py` (dòng 184)
- `dotabyss-rpg-vn-translator/work/hmn_10440100001_full/build_vi.py` (dòng 508)
- `dotabyss-rpg-vn-translator/work/hmn_10440100002_full/build_vi.py` (dòng 236)
- `dotabyss-rpg-vn-translator/work/hmn_10440100003_full/build_vi.py` (dòng 303)
- `dotabyss-rpg-vn-translator/work/hmn_10450100001_full/build_vi.py` (dòng 564)
- `dotabyss-rpg-vn-translator/work/hmn_10450100002_full/build_vi.py` (dòng 408)
- `dotabyss-rpg-vn-translator/work/hmn_10450100003_full/build_asset_vi.py` (dòng 552)
- `dotabyss-rpg-vn-translator/work/hmn_10460100001_full/build_vi.py` (dòng 206)
- `dotabyss-rpg-vn-translator/work/hmn_10460100002_full/build_asset_vi.py` (dòng 359)
- `dotabyss-rpg-vn-translator/work/hmn_10460100003_full/build_vi.py` (dòng 233)
- `dotabyss-rpg-vn-translator/work/hmn_10470100001_full/build_vi.py` (dòng 233)
- `dotabyss-rpg-vn-translator/work/hmn_10470100002_full/build_vi.py` (dòng 283)
- `dotabyss-rpg-vn-translator/work/hmn_10470100003_full/build_vi.py` (dòng 498)
- `dotabyss-rpg-vn-translator/work/hmn_10480100001_full/build_asset_vi.py` (dòng 465)
- `dotabyss-rpg-vn-translator/work/hmn_10480100001_full/build_vi.py` (dòng 185)
- `dotabyss-rpg-vn-translator/work/hmn_10480100002_full/build_vi.py` (dòng 210)
- `dotabyss-rpg-vn-translator/work/hmn_10480100003_full/build_asset_vi_hmn_10480100003.py` (dòng 142)
- `dotabyss-rpg-vn-translator/work/hmn_10490100001_full/build_asset_vi.py` (dòng 291)
- `dotabyss-rpg-vn-translator/work/hmn_10490100002_full/01-build_vi.py` (dòng 139)
- `dotabyss-rpg-vn-translator/work/hmn_10490100003_full/build_asset_vi.py` (dòng 355)
- `dotabyss-rpg-vn-translator/work/hmn_10500100002_full/translate_asset.py` (dòng 72)
- `dotabyss-rpg-vn-translator/work/hmn_10500100002_full/translate_asset2.py` (dòng 129)
- `dotabyss-rpg-vn-translator/work/hmn_10500100002_full/translate_asset3.py` (dòng 124)
- `dotabyss-rpg-vn-translator/work/hmn_10500100002_full/translate_asset4.py` (dòng 175)
- `dotabyss-rpg-vn-translator/work/hmn_10500100002_full/translate_asset5.py` (dòng 138)
- `dotabyss-rpg-vn-translator/work/hmn_10500100003_full/build_vi.py` (dòng 321)
- `dotabyss-rpg-vn-translator/work/hmn_10500100003_full/translate_asset.py` (dòng 68)
- `dotabyss-rpg-vn-translator/work/hmn_10500100003_full/translate_asset_v2.py` (dòng 98)
- `dotabyss-rpg-vn-translator/work/hmn_10500100003_full/translate_asset_v3.py` (dòng 112)
- `dotabyss-rpg-vn-translator/work/hmn_10500100003_full/translate_v2.py` (dòng 84)
- `dotabyss-rpg-vn-translator/work/hmn_10500100003_full/translate_v3.py` (dòng 106)
- `dotabyss-translation-main/work/hmn_10250100001_build.py` (dòng 191)

### 3. One-off và scene-specific

- Có **258 script `.py`/`.ps1`** chứa ID scene cố định (`evs_…`, `hmn_…`, `hmr_…`, `men_…`, `mas_…`).
- Phần lớn nằm trong `dotabyss-rpg-vn-translator/work/*_full/` hoặc `AGENTWORKING/`; đây là dấu hiệu rõ của generator/checker dùng một lần, không phải pipeline tái sử dụng.
- `dotabyss-translation-main/check_vi.py` hard-code `E:\AgentTranslation` và `hmn_10010100001`; `dotabyss-translation-main/work/hmn_10250100001_build.py` hard-code `E:/AgentTranslation` và ghi asset VI. Cả hai được gắn `POSSIBLY_REDUNDANT`.
- Có **7 file `.pyc` tracked** trong `work/`; đây là artifact build, ứng viên dọn dẹp sau khi xác minh lịch sử.

### 4. Chồng chéo và lịch sử

- Có **13 nhóm / 35 file trùng byte tuyệt đối**. Đây chỉ là tín hiệu; không xóa tự động vì một số bản trùng có thể phục vụ locale/reference khác nhau.
- `dotabyss-rpg-vn-translator/work/` chứa tracker asset lẫn tracker `vi.json`, manifest, QA log và diff từ nhiều lượt chạy. Chúng hữu ích cho truy vết nhưng có nguy cơ bị hiểu nhầm là trạng thái live.
- `dotabyss-translation-main/reports/` là kết quả lịch sử của pipeline upstream zh_Hant/migration; không phản ánh completion Việt V2.

## Khuyến nghị refactor (không thực hiện trong audit)

1. Chặn thực thi mặc định `AGENTWORKING/`, `dotabyss-rpg-vn-translator/work/**/*.py` và `dotabyss-translation-main/work/*.py` trong mọi entrypoint V2.
2. Tạo một thư mục pipeline V2 tổng quát, chỉ nhận `--repo-root`/path tương đối và chỉ ghi staging + `novels/<scene>/vi.json` sau QA; không tái dùng builder asset.
3. Thêm guard CI: fail nếu code V2 chứa drive absolute hoặc output `Translation/vi/RedirectedResources`.
4. Đồng bộ frontmatter tiến trình bằng scan live; xử lý riêng orphan `evs_10300010401` trước khi coi là completed.
5. Review theo lô các file `POSSIBLY_REDUNDANT`; chỉ xóa sau khi xác nhận không còn giá trị tái lập/audit. Giữ nguyên `DO_NOT_DELETE`, V1 translation memory và output V2 cho tới khi có kế hoạch migration có checksum.

## Giới hạn

- Phân loại là theo vai trò trong **workflow Việt V2**, không phán quyết rằng tooling upstream zh_Hant là vô dụng.
- Cờ `MAY_WRITE_VI_ASSET_TXT` là static analysis bảo thủ; cần sandbox/dry-run trước khi quyết định xoá hoặc sửa script.
- Audit này không chạy các builder có side effect và không sửa bất kỳ file nào ngoài hai artifact audit.
