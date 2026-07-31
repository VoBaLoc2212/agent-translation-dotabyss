---
document_type: dotabyss_translation_progress
schema_version: 2

active_workflow:
  id: JA_JSON_TO_SEMANTIC_CHUNKS_TO_VI_JSON
  version: 2
  status: ACTIVE

legacy_workflow:
  id: JP_NOVELS_TO_EN_MATCHING_TO_VI_ASSET_TXT
  version: 1
  status: ARCHIVED
  artifact_policy: REFERENCE_ONLY

source_root: dotabyss-translation-main/translations/novels
source_filename: ja.json
reference_filename: en.json
output_filename: vi.json
progress_authority: TRANSLATION_PROGRESS_VI.md

selection_priority:
  - RESUME_CURRENT_BATCH
  - NEEDS_FIX
  - NEEDS_QA
  - PENDING

blocked_policy:
  automatic_selection: false
  requires_user_decision: true

last_updated: 2026-07-30T16:30:16.834003+00:00
current_batch:
  id: null
  scene_id: null
  status: null
  started_at: null
  workspace: null
  pending_chunks: []
  completed_chunks: []
  failed_chunks: []
last_completed_scene: null
---

# Tiến trình Việt hóa Dot Abyss - Workflow V2

## 1. Workflow hiện hành

```text
ja.json → kiểm kê scene → nạp ngữ cảnh → semantic chunks
→ translator partials → parent merge → structural QA
→ linguistic QA → targeted patch → vi.json → cập nhật tiến trình
```

`ja.json` là nguồn chính; `en.json` chỉ tham khảo. Chỉ parent orchestrator được ghi `vi.json` cuối.

## 2. Workflow lịch sử

V1 (`JP novels → EN matching → VI asset TXT`) là `ARCHIVED` và `REFERENCE_ONLY`. Asset TXT không chứng minh scene hoàn thành và không được tự động sửa/chạy trong V2. Xem `docs/workflow-v1/README.md`.

## 3. Tiêu chuẩn trạng thái

| Trạng thái | Điều kiện |
|---|---|
| `PENDING` | Có `ja.json`, chưa có `vi.json`. |
| `IN_PROGRESS` | Có workspace/batch đang hoạt động. |
| `NEEDS_QA` | Có `vi.json`, structure cơ bản hợp lệ, chưa có QA pass khớp source hash. |
| `NEEDS_FIX` | JSON/key/order/tag/placeholder/untranslated hoặc blocker khác. |
| `BLOCKED` | Thiếu dữ liệu hoặc cần quyết định con người. |
| `COMPLETED` | Structural + linguistic QA pass và source hash vẫn khớp. |

Sự tồn tại của `vi.json` không đủ để đặt `COMPLETED`.

## 4. Thuật toán chọn và phục hồi công việc

1. Chạy audit.

2. Kiểm tra `current_batch` trước khi chọn scene mới.

3. Nếu `current_batch.status` là `IN_PROGRESS`:
   - Kiểm tra scene và workspace còn tồn tại.
   - Kiểm tra source hash có còn khớp `ja.json`.
   - Kiểm tra các partial output đã hoàn thành.
   - Tiếp tục các chunk còn thiếu.
   - Không tạo batch mới.

4. Nếu batch cũ không thể phục hồi:
   - Ghi rõ nguyên nhân.
   - Chuyển scene thành `NEEDS_FIX` hoặc `BLOCKED`.
   - Không tự xóa workspace hay partial output.

5. Nếu không có batch đang hoạt động, chọn đúng một scene theo thứ tự:

   `NEEDS_FIX → NEEDS_QA → PENDING`

6. Không tự động chọn scene `BLOCKED`.

7. Nếu chỉ còn scene `BLOCKED`:
   - Ghi scene và nguyên nhân bị chặn.
   - Ghi quyết định hoặc dữ liệu cần người dùng cung cấp.
   - Dừng thay vì tự suy đoán.

8. Không chọn scene đang thuộc batch của agent khác.

9. Chuẩn bị workspace và semantic chunks.

10. Một scene có thể có nhiều hơn ba chunk, nhưng chỉ được chạy tối đa ba sub-agent đồng thời. Các chunk dư phải được xử lý trong lượt tiếp theo.

11. Merge, validate, linguistic QA và targeted patch tối đa ba vòng cho cùng một blocker.

12. Sau ba vòng chưa sửa được:
   - Đặt `NEEDS_FIX` nếu nguyên nhân kỹ thuật hoặc bản dịch vẫn có thể tự xử lý sau.
   - Đặt `BLOCKED` nếu cần dữ liệu hoặc quyết định từ người dùng.
   - Không công bố `COMPLETED`.

## 5. Bảng tiến trình hiện hành

<!-- VI_PIPELINE_MANAGED_START -->
| Trạng thái | Số scene |
|---|---:|
| `PENDING` | 717 |
| `IN_PROGRESS` | 0 |
| `NEEDS_QA` | 37 |
| `NEEDS_FIX` | 210 |
| `BLOCKED` | 0 |
| `COMPLETED` | 0 |

- Tổng scene có `ja.json`: **964**
- Có `en.json`: **964**
- Có `vi.json`: **247**
- Audit: `2026-07-30T16:30:16.834003+00:00`
<!-- VI_PIPELINE_MANAGED_END -->

## 6. Batch đang xử lý

Không có batch dịch đang hoạt động trong lượt tái cấu trúc này.

## 7. Scene cần QA

Các scene có structure hợp lệ hiện được xem là `NEEDS_QA` cho tới khi có structural và linguistic report khớp source hash. Danh sách máy đọc nằm trong `reports/vi/inventory.json`.

## 8. Blocker

Các scene có JSON/key/order/token/content blocker được phân loại `NEEDS_FIX`; chi tiết nằm trong `reports/vi/structural-issues.json`.

## 9. Điều cần người dùng quyết định

- Scene có nội dung người lớn hoặc tuổi nhân vật không rõ phải được xử lý theo chính sách an toàn hiện hành.
- Baseline audit không tự động sửa hay xóa bản dịch lịch sử.

## 10. Thống kê lịch sử

Toàn bộ số liệu, danh sách asset và ghi chú cũ đã được bảo toàn nguyên vẹn tại:

`docs/history/TRANSLATION_PROGRESS_VI_legacy_snapshot.md`

## 11. Ghi chú vận hành

Progress updater chỉ được sửa vùng giữa hai marker `VI_PIPELINE_MANAGED_START/END`; ghi chú thủ công ngoài vùng phải được bảo toàn.
