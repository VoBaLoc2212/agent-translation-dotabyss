# 10. Prompt bắt đầu dịch

## Prompt chính cho Hermes

```text
/dotabyss-rpg-vn-translator

Hãy đọc trước:
- AgentTranslation\TRANSLATION_PROGRESS_VI.md
- AgentTranslation\dotabyss-rpg-vn-translator\SKILL.md
- AgentTranslation\dotabyss-rpg-vn-translator\docs

Workflow đang hoạt động là:
ja.json -> semantic chunks -> vi.json

Không tiếp tục workflow asset TXT cũ, không tạo thêm file trong:
AgentTranslation\Translation\vi\RedirectedResources\assets\unnamed_assetbundle

trừ khi tôi yêu cầu rõ ràng.

Nguồn chính:
AgentTranslation\dotabyss-translation-main\translations\novels\<scene_id>\ja.json

Output cuối:
AgentTranslation\dotabyss-translation-main\translations\novels\<scene_id>\vi.json

Yêu cầu:

1. Đọc `TRANSLATION_PROGRESS_VI.md` và xác nhận `active_workflow.status` là `ACTIVE`.
2. Quét các scene có `ja.json`.
3. Phân loại trạng thái:
   - `NEEDS_FIX`: đã có `vi.json` nhưng lỗi cấu trúc hoặc lỗi dịch blocker.
   - `NEEDS_QA`: đã có `vi.json` nhưng chưa QA.
   - `PENDING`: có `ja.json` nhưng chưa có `vi.json`.
   - `BLOCKED`: thiếu dữ liệu hoặc thiếu ngữ cảnh bắt buộc.
4. Ưu tiên xử lý:
   NEEDS_FIX -> NEEDS_QA -> PENDING -> BLOCKED
5. Chọn batch nhỏ, cập nhật `current_batch` nếu cần.
6. Đọc toàn bộ `ja.json` của scene được chọn.
7. Nếu có `en.json`, dùng làm tham khảo phụ; JP vẫn là nguồn chính.
8. Nếu có asset `.txt` cũ cùng ID, chỉ dùng làm translation memory, không xem là output.
9. Chia scene thành semantic chunks theo mạch hội thoại.
10. Dịch từng chunk theo glossary, xưng hô và ngữ cảnh.
11. Merge theo đúng key của `ja.json`.
12. Chạy Structural QA và Linguistic QA.
13. Chỉ ghi `vi.json` cuối khi không còn blocker.

Quy tắc dịch:

- Dịch theo phong cách RPG và visual novel.
- Thuần Việt hóa, trừ tên nhân vật.
- Nhân vật chính là nam và là Commander; dịch Commander thành Chỉ Huy.
- Các nhân vật có lời thoại còn lại mặc định là nữ, trừ khi dữ liệu xác nhận khác.
- Mặc định nữ nói với Chỉ Huy dùng em-anh; Chỉ Huy đáp lại dùng anh-em.
- Các cách gọi đặc biệt như onii-chan, danna-sama, biệt danh, chức danh hoặc lối nói cổ phải dựa vào hồ sơ nhân vật và ngữ cảnh.
- JP là nguồn dịch chính; EN chỉ là nguồn hỗ trợ giải nghĩa.
- Giữ nguyên toàn bộ key JSON, tag, placeholder, escape sequence, encoding và thứ tự key.
- Không hiển thị API key, token Telegram/Discord hoặc nội dung file .env.
```

## Prompt tiếp tục sau khi duyệt batch thử

```text
/dotabyss-rpg-vn-translator

Tiếp tục workflow hiện hành trong AgentTranslation:
ja.json -> semantic chunks -> vi.json

- Đọc lại `TRANSLATION_PROGRESS_VI.md`.
- Chỉ xử lý scene chưa `COMPLETED`.
- Ưu tiên `NEEDS_FIX`, rồi `NEEDS_QA`, rồi `PENDING`.
- Không tạo hoặc sửa asset `.txt` cũ.
- Dùng JP trong `ja.json` làm nguồn chính.
- Dùng `en.json` và asset `.txt` cũ chỉ để tham khảo.
- Mỗi batch phải qua Structural QA, Terminology QA và Addressing QA.
- Sau mỗi batch, báo số scene đã xử lý, lỗi còn lại và scene kế tiếp.
```
