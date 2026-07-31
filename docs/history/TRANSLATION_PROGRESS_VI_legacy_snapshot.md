---
document_type: translation_progress
schema_version: 2

active_workflow:
  id: JA_JSON_TO_SEMANTIC_CHUNKS_TO_VI_JSON
  version: 2
  status: ACTIVE
  source_pattern: dotabyss-translation-main/translations/novels/**/ja.json
  output_pattern: dotabyss-translation-main/translations/novels/**/vi.json

legacy_workflow:
  id: JP_NOVELS_TO_EN_MATCHING_TO_VI_ASSET_TXT
  version: 1
  status: ARCHIVED
  output_pattern: Translation/vi/RedirectedResources/assets/unnamed_assetbundle/*.txt
  artifact_policy: REFERENCE_ONLY

completion_source_of_truth:
  artifact: vi.json
  workflow: JA_JSON_TO_SEMANTIC_CHUNKS_TO_VI_JSON
  requires_structural_validation: true
  requires_linguistic_qa: true

last_updated: 2026-07-30
current_batch: []
next_pending_ids:
  - hmr_10010100011
  - hmr_10010100012
  - hmr_10010100013
  - hmr_10010100021
  - hmr_10010100022
  - hmr_10010100023
current_scan:
  ja_json_scene_count: 964
  vi_json_scene_count: 247
  key_matched_vi_json_count: 164
  key_mismatch_vi_json_count: 83
  invalid_vi_json_count: 0
  pending_without_vi_json_count: 717
  legacy_asset_txt_count: 165
---

# Tiến trình Việt hóa Dot Abyss

## Chỉ thị bắt buộc dành cho agent

Workflow đang hoạt động là:

```text
ja.json
-> phân tích ngữ cảnh
-> chia semantic chunks
-> dịch từng chunk
-> merge
-> Structural QA
-> Linguistic QA
-> vi.json
```

Đây là workflow mặc định duy nhất. Không tự động tiếp tục workflow asset `.txt` cũ, không tạo thêm asset `.txt`, không chạy script chuyên cho workflow cũ và không xem asset `.txt` là output hoàn thành, trừ khi người dùng yêu cầu rõ ràng.

Workflow cũ:

```text
JP novels
-> EN matching
-> VI asset TXT
```

đã được chuyển sang trạng thái `ARCHIVED`. Các file trong `Translation/vi/RedirectedResources/assets/unnamed_assetbundle` chỉ là dữ liệu tham khảo/translation memory. Một scene có asset `.txt` nhưng chưa có `vi.json` hợp lệ vẫn là `PENDING` trong workflow hiện hành.

Nếu tài liệu khác trong repository mâu thuẫn với frontmatter ở đầu file này, frontmatter `active_workflow` được ưu tiên.

## Tiêu chuẩn hoàn thành hiện hành

Một scene chỉ được xem là `COMPLETED` khi thỏa mãn toàn bộ điều kiện:

1. Có `dotabyss-translation-main/translations/novels/<scene_id>/ja.json`.
2. Có `vi.json` tương ứng trong cùng thư mục scene.
3. `ja.json` và `vi.json` đều parse JSON thành công.
4. Key của `vi.json` khớp đầy đủ với key của `ja.json`.
5. Không thiếu entry, không thừa entry, không đổi thứ tự key.
6. Tag, placeholder, escape sequence và cấu trúc dữ liệu được giữ nguyên.
7. Không còn tiếng Nhật sót ngoài những nội dung được chủ ý giữ lại.
8. Đã vượt qua Structural QA và Linguistic QA.

Sự tồn tại đơn thuần của `vi.json` chưa đủ để kết luận hoàn thành. Nếu có `vi.json` nhưng chưa QA, trạng thái là `NEEDS_QA`. Nếu lệch key hoặc lỗi dịch blocker, trạng thái là `NEEDS_FIX`.

## Thuật toán chọn việc tiếp theo

Agent chính phải thực hiện theo thứ tự:

1. Đọc toàn bộ file này.
2. Xác nhận `active_workflow.status` là `ACTIVE`.
3. Quét `dotabyss-translation-main/translations/novels/**/ja.json`.
4. Với từng scene, kiểm tra `vi.json`.
5. Phân loại trạng thái:

| Điều kiện | Trạng thái |
|---|---|
| Có `ja.json`, chưa có `vi.json` | `PENDING` |
| Có `vi.json`, chưa được QA | `NEEDS_QA` |
| Có lỗi cấu trúc hoặc lỗi dịch blocker | `NEEDS_FIX` |
| Đang được batch xử lý | `IN_PROGRESS` |
| Đã vượt qua toàn bộ QA | `COMPLETED` |
| Thiếu dữ liệu hoặc thiếu ngữ cảnh bắt buộc | `BLOCKED` |

6. Ưu tiên xử lý theo thứ tự:

```text
NEEDS_FIX -> NEEDS_QA -> PENDING -> BLOCKED
```

Không dùng danh sách asset `.txt` để quyết định bỏ qua một scene. Asset `.txt` chỉ được đọc để tham khảo thuật ngữ, giọng văn hoặc bản dịch cũ sau khi đã xác định scene bằng `ja.json`.

# Dữ liệu lịch sử từ lần rà soát trước

Phần bên dưới là snapshot cũ ngày 2026-07-24. Các số liệu này được giữ lại để tham khảo lịch sử, không phải nguồn quyết định completion hiện hành.

Ngày rà soát: 2026-07-24

## Căn cứ rà soát lịch sử

- Trong lần rà soát cũ, `Translation/vi/RedirectedResources/assets/unnamed_assetbundle`: file `.txt` trong thư mục này được xem là đã có bản dịch assetbundle.
- Trong lần rà soát cũ, `dotabyss-translation-main/translations/novels/**/vi.json`: thư mục novel nào đã có `vi.json` được xem là đã có bản dịch novel.

## Tổng quan lịch sử

- Assetbundle đã dịch: 165 file `.txt`.
- Novel đã tạo `vi.json`: 82 file.
- Trùng giữa hai nguồn: 20 ID.
- Chỉ có trong assetbundle: 145 ID.
- Chỉ có trong novel `vi.json`: 62 ID.
- Tổng ID đã có dấu hiệu dịch, tính duy nhất theo tên file/thư mục: 227 ID.

## Lưu ý về file `vi.json` nghi vấn

Khi chỉ quét toàn bộ nội dung `vi.json`, các file đều có Hán tự vì key JSON là câu gốc tiếng Nhật. Vì vậy phần cần kiểm tra là value, tức bản dịch tiếng Việt.

Kết quả hiện tại: chưa thấy Hán tự Trung/Nhật trong phần value bản dịch. Tuy nhiên có một số `vi.json` vẫn còn ký tự Nhật/CJK như kana hoặc âm kéo dài kiểu Nhật trong value, rất có khả năng là lỗi AI giữ sót hoặc ảo tưởng:

| File | Số entry nghi vấn | Số ký tự Nhật/CJK trong value |
| --- | ---: | ---: |
| `evs_10200010601/vi.json` | 4 | 6 |
| `evs_10200010701/vi.json` | 1 | 4 |
| `evs_10200020601/vi.json` | 1 | 3 |
| `evs_10200020701/vi.json` | 3 | 6 |
| `evs_10200020801/vi.json` | 2 | 4 |
| `hmn_10010100001/vi.json` | 1 | 1 |
| `hmn_10010100002/vi.json` | 13 | 17 |
| `hmn_10560100001/vi.json` | 10 | 13 |
| `hmn_10560100002/vi.json` | 8 | 14 |
| `hmn_10560100003/vi.json` | 2 | 2 |
| `hmn_10600100003/vi.json` | 2 | 3 |
| `hmn_10630100002/vi.json` | 1 | 2 |

Ngoài nhóm trên, còn nhiều value dùng dấu câu full-width kiểu CJK như `，`, `。`, `！`, `？`. Nhóm này chưa chắc là dịch sai sang tiếng Hán, nhưng nên QA vì bản Việt nên đổi về dấu câu Việt/ASCII thông thường.

## Novel chỉ có `vi.json`, chưa thấy file assetbundle tương ứng

- `evs_10300010101`
- `evs_10300010201`
- `evs_10300010401`
- `hmn_10560100001`
- `hmn_10560100002`
- `hmn_10560100003`
- `hmn_10600100003`
- `hmn_10630100001`
- `hmn_10630100002`
- `hmn_10630100003`
- `hmn_10640100001`
- `hmn_10640100002`

## Danh sách assetbundle đã dịch

- `evs_10200010101.txt`
- `evs_10200010201.txt`
- `evs_10200010301.txt`
- `evs_10200010401.txt`
- `evs_10200010501.txt`
- `evs_10200010601.txt`
- `evs_10200010701.txt`
- `evs_10200010801.txt`
- `evs_10200020101.txt`
- `evs_10200020201.txt`
- `evs_10200020301.txt`
- `evs_10200020401.txt`
- `evs_10200020501.txt`
- `evs_10200020601.txt`
- `evs_10200020701.txt`
- `evs_10200020801.txt`
- `hmn_10010100001.txt`
- `hmn_10010100002.txt`
- `hmn_10010100003.txt`
- `hmn_10020100001.txt`
- `hmn_10020100002.txt`
- `hmn_10020100003.txt`
- `hmn_10030100001.txt`
- `hmn_10030100002.txt`
- `hmn_10030100003.txt`
- `hmn_10040100001.txt`
- `hmn_10040100002.txt`
- `hmn_10040100003.txt`
- `hmn_10050100001.txt`
- `hmn_10050100002.txt`
- `hmn_10050100003.txt`
- `hmn_10060100001.txt`
- `hmn_10060100002.txt`
- `hmn_10060100003.txt`
- `hmn_10070100001.txt`
- `hmn_10070100002.txt`
- `hmn_10070100003.txt`
- `hmn_10080100001.txt`
- `hmn_10080100002.txt`
- `hmn_10080100003.txt`
- `hmn_10090100001.txt`
- `hmn_10090100002.txt`
- `hmn_10090100003.txt`
- `hmn_10100100001.txt`
- `hmn_10100100002.txt`
- `hmn_10100100003.txt`
- `hmn_10120100001.txt`
- `hmn_10120100002.txt`
- `hmn_10120100003.txt`
- `hmn_10130100001.txt`
- `hmn_10130100002.txt`
- `hmn_10130100003.txt`
- `hmn_10140100001.txt`
- `hmn_10140100002.txt`
- `hmn_10140100003.txt`
- `hmn_10160100001.txt`
- `hmn_10160100002.txt`
- `hmn_10160100003.txt`
- `hmn_10180100001.txt`
- `hmn_10180100002.txt`
- `hmn_10180100003.txt`
- `hmn_10190100001.txt`
- `hmn_10190100002.txt`
- `hmn_10190100003.txt`
- `hmn_10200100001.txt`
- `hmn_10200100002.txt`
- `hmn_10200100003.txt`
- `hmn_10210100001.txt`
- `hmn_10210100002.txt`
- `hmn_10210100003.txt`
- `hmn_10240100001.txt`
- `hmn_10240100002.txt`
- `hmn_10240100003.txt`
- `hmn_10250100001.txt`
- `hmn_10250100002.txt`
- `hmn_10250100003.txt`
- `hmn_10260100001.txt`
- `hmn_10260100002.txt`
- `hmn_10260100003.txt`
- `hmn_10280100001.txt`
- `hmn_10280100002.txt`
- `hmn_10280100003.txt`
- `hmn_10290100001.txt`
- `hmn_10290100002.txt`
- `hmn_10290100003.txt`
- `hmn_10310100001.txt`
- `hmn_10310100002.txt`
- `hmn_10310100003.txt`
- `hmn_10320100001.txt`
- `hmn_10320100002.txt`
- `hmn_10320100003.txt`
- `hmn_10330100001.txt`
- `hmn_10330100002.txt`
- `hmn_10330100003.txt`
- `hmn_10340100001.txt`
- `hmn_10340100002.txt`
- `hmn_10340100003.txt`
- `hmn_10360100001.txt`
- `hmn_10360100002.txt`
- `hmn_10360100003.txt`
- `hmn_10390100001.txt`
- `hmn_10390100002.txt`
- `hmn_10390100003.txt`
- `hmn_10400100001.txt`
- `hmn_10400100002.txt`
- `hmn_10400100003.txt`
- `hmn_10410100001.txt`
- `hmn_10410100002.txt`
- `hmn_10410100003.txt`
- `hmn_10420100001.txt`
- `hmn_10420100002.txt`
- `hmn_10420100003.txt`
- `hmn_10430100001.txt`
- `hmn_10430100002.txt`
- `hmn_10430100003.txt`
- `hmn_10440100001.txt`
- `hmn_10440100002.txt`
- `hmn_10440100003.txt`
- `hmn_10450100001.txt`
- `hmn_10450100002.txt`
- `hmn_10450100003.txt`
- `hmn_10460100001.txt`
- `hmn_10460100002.txt`
- `hmn_10460100003.txt`
- `hmn_10470100001.txt`
- `hmn_10470100002.txt`
- `hmn_10470100003.txt`
- `hmn_10480100001.txt`
- `hmn_10480100002.txt`
- `hmn_10480100003.txt`
- `hmn_10490100001.txt`
- `hmn_10490100002.txt`
- `hmn_10490100003.txt`
- `hmn_10500100001.txt`
- `hmn_10500100002.txt`
- `hmn_10500100003.txt`
- `hmn_10510100001.txt`
- `hmn_10510100002.txt`
- `hmn_10510100003.txt`
- `hmn_10520100001.txt`
- `hmn_10520100002.txt`
- `hmn_10520100003.txt`
- `hmn_10530100001.txt`
- `hmn_10530100002.txt`
- `hmn_10530100003.txt`
- `hmn_10540100001.txt`
- `hmn_10540100002.txt`
- `hmn_10540100003.txt`
- `hmn_10550100001.txt`
- `hmn_10550100002.txt`
- `hmn_10550100003.txt`
- `hmn_10580100001.txt`
- `hmn_10580100002.txt`
- `hmn_10580100003.txt`
- `hmn_10590100001.txt`
- `hmn_10590100002.txt`
- `hmn_10590100003.txt`
- `hmn_10600100001.txt`
- `hmn_10600100002.txt`
- `hmn_10610100001.txt`
- `hmn_10610100002.txt`
- `hmn_10610100003.txt`
- `hmn_10620100001.txt`
- `hmn_10620100002.txt`
- `hmn_10620100003.txt`

## Danh sách novel đã tạo `vi.json`

- `evs_10200010101/vi.json`
- `evs_10200010201/vi.json`
- `evs_10200010301/vi.json`
- `evs_10200010401/vi.json`
- `evs_10200010501/vi.json`
- `evs_10200010601/vi.json`
- `evs_10200010701/vi.json`
- `evs_10200010801/vi.json`
- `evs_10200020101/vi.json`
- `evs_10200020201/vi.json`
- `evs_10200020301/vi.json`
- `evs_10200020401/vi.json`
- `evs_10200020501/vi.json`
- `evs_10200020601/vi.json`
- `evs_10200020701/vi.json`
- `evs_10200020801/vi.json`
- `evs_10300010101/vi.json`
- `evs_10300010201/vi.json`
- `evs_10300010401/vi.json`
- `hmn_10010100001/vi.json`
- `hmn_10010100002/vi.json`
- `hmn_10010100003/vi.json`
- `hmn_10020100001/vi.json`
- `hmn_10020100002/vi.json`
- `hmn_10020100003/vi.json`
- `hmn_10500100001/vi.json`
- `hmn_10500100002/vi.json`
- `hmn_10500100003/vi.json`
- `hmn_10510100001/vi.json`
- `hmn_10510100002/vi.json`
- `hmn_10510100003/vi.json`
- `hmn_10520100001/vi.json`
- `hmn_10520100002/vi.json`
- `hmn_10520100003/vi.json`
- `hmn_10530100001/vi.json`
- `hmn_10530100002/vi.json`
- `hmn_10530100003/vi.json`
- `hmn_10540100001/vi.json`
- `hmn_10540100002/vi.json`
- `hmn_10540100003/vi.json`
- `hmn_10550100001/vi.json`
- `hmn_10550100002/vi.json`
- `hmn_10550100003/vi.json`
- `hmn_10580100001/vi.json`
- `hmn_10580100002/vi.json`
- `hmn_10580100003/vi.json`
- `hmn_10590100001/vi.json`
- `hmn_10590100002/vi.json`
- `hmn_10590100003/vi.json`
- `hmn_10600100001/vi.json`
- `hmn_10600100002/vi.json`
- `hmn_10610100001/vi.json`
- `hmn_10610100002/vi.json`
- `hmn_10610100003/vi.json`
- `hmn_10620100001/vi.json`
- `hmn_10620100002/vi.json`
- `hmn_10620100003/vi.json`
- `hmn_10630100001/vi.json`
- `hmn_10630100002/vi.json`
- `hmn_10630100003/vi.json`
- `hmn_10640100003/vi.json`
- `hmn_10560100001/vi.json`
- `hmn_10560100002/vi.json`
- `hmn_10560100003/vi.json`
- `hmn_10600100003/vi.json`
- `hmn_10630100001/vi.json`
- `hmn_10630100002/vi.json`
- `hmn_10630100003/vi.json`
- `hmn_10640100001/vi.json`
- `hmn_10640100002/vi.json`
