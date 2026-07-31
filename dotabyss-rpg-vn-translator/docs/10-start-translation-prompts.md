# 10. Prompt bắt đầu dịch — workflow V2

Các prompt dưới đây dùng đường dẫn tương đối từ repository root. Chúng không khóa model/provider cụ thể.

## Prompt khởi động V2

```text
/dotabyss-rpg-vn-translator

Thực hiện workflow V2 đang hoạt động trong repository này.

Đọc trước:
- TRANSLATION_PROGRESS_VI.md
- dotabyss-rpg-vn-translator/SKILL.md
- dotabyss-rpg-vn-translator/docs/
- docs/workflow-v2/linguistic-qa-contract.md

Xác nhận frontmatter có:
- active_workflow.version: 2
- active_workflow.status: ACTIVE

Nguồn chính:
dotabyss-translation-main/translations/novels/<scene_id>/ja.json

Output cuối:
dotabyss-translation-main/translations/novels/<scene_id>/vi.json

Quy trình bắt buộc:
1. Quét scene theo ja.json và phân loại NEEDS_FIX, NEEDS_QA, PENDING, IN_PROGRESS, COMPLETED hoặc BLOCKED.
2. Ưu tiên NEEDS_FIX -> NEEDS_QA -> PENDING -> BLOCKED.
3. Đọc toàn bộ scene trước khi chia semantic chunks.
4. Dùng JP làm nguồn chính; en.json và asset TXT V1 chỉ là tham khảo phụ.
5. Mỗi translator chỉ ghi partial output staging theo key path được giao.
6. Chỉ agent chính merge; không cho nhiều agent sửa trực tiếp vi.json.
7. Không đổi key, order, type, array, tag, placeholder hoặc escape sequence.
8. Chạy Structural QA trước Linguistic QA.
9. Chỉ đề xuất COMPLETED khi cả hai QA PASS và không còn Blocker/Major mở.
10. Báo issue ngoài vi.json; không chèn marker hoặc giải thích vào value.

Quy tắc dịch:
- Tiếng Việt tự nhiên theo phong cách RPG/visual novel, đúng và đủ nghĩa JP.
- Giữ tên nhân vật theo glossary; Commander -> Chỉ Huy.
- Xưng hô theo character registry và ngữ cảnh; mặc định chỉ dùng khi không có override.
- Không thêm/bớt lore, hành động, cảm xúc, mức chắc chắn hoặc consent.

Workflow V1 asset TXT đã ARCHIVED. Không tạo hoặc sửa file dưới
Translation/vi/RedirectedResources/assets/unnamed_assetbundle/
trừ khi tôi yêu cầu rõ workflow V1.
```

## Prompt tiếp tục batch V2

```text
/dotabyss-rpg-vn-translator

Tiếp tục V2 từ trạng thái repository hiện tại:
- đọc lại TRANSLATION_PROGRESS_VI.md;
- không tiếp quản scene/chunk đang có owner khác;
- ưu tiên NEEDS_FIX, rồi NEEDS_QA, rồi PENDING;
- đọc toàn scene và context carry-over trước khi dịch;
- dùng ja.json làm nguồn chính;
- ghi partial output staging, không ghi đè output cuối từ nhiều agent;
- merge theo đúng key path;
- chạy Structural QA và Linguistic QA theo docs/workflow-v2/linguistic-qa-contract.md;
- báo scene/chunk xử lý, kết quả PASS/FAIL/BLOCKED, issue mở và bước kế tiếp.

Không tạo/sửa asset TXT V1.
```

## Prompt Linguistic QA độc lập

```text
Đóng vai Linguistic QA reviewer ở chế độ read-only cho scene <scene_id>.

Đọc:
- dotabyss-translation-main/translations/novels/<scene_id>/ja.json
- dotabyss-translation-main/translations/novels/<scene_id>/vi.json
- en.json nếu cần giải nghĩa phụ
- glossary, character registry và context liên quan
- docs/workflow-v2/linguistic-qa-contract.md

Không sửa file trong vòng review đầu. Báo issue theo key_path với category, severity,
source_ja, current_vi, evidence/context và proposed_vi. Kết luận PASS, FAIL hoặc BLOCKED.
Không duyệt nếu còn Blocker/Major mở. Không coi Structural QA PASS là Linguistic QA PASS.
```

## Prompt xử lý V1 theo yêu cầu ngoại lệ

```text
Workflow mặc định vẫn là V2. Chỉ chạy V1 asset TXT trong phạm vi tôi nêu rõ.
Đánh dấu mọi output là legacy, không cập nhật completion V2 và không dùng tài liệu/provider
lịch sử để hạ tiêu chuẩn QA.
```
