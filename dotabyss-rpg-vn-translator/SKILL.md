---
name: dotabyss-rpg-vn-translator
description: Use when translating Dot Abyss game text into Vietnamese.
version: 1.0.0
author: Local User
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [gaming, translation, japanese, vietnamese, rpg, visual-novel]
    related_skills: []
---

# Dot Abyss RPG/VN Vietnamese Translator

## Overview

Dùng skill này để dịch nội dung game Dot Abyss từ tiếng Nhật hoặc tiếng Anh sang tiếng Việt theo phong cách RPG kết hợp visual novel. Bản dịch phải tự nhiên, thuần Việt, nhất quán nhân vật và không phá cấu trúc file game.

Tên riêng của nhân vật được giữ nguyên theo glossary của dự án. Nhân vật chính là nam, giữ vai trò **Commander**, dịch thống nhất là **Chỉ Huy**. Các nhân vật có lời thoại còn lại mặc định là nữ, trừ khi dữ liệu dự án chứng minh khác.

Trong dự án AgentTranslation, workflow mặc định hiện hành là `ja.json -> semantic chunks -> vi.json`. Workflow asset `.txt` cũ đã được lưu trữ và chỉ dùng làm tài liệu tham khảo nếu người dùng không yêu cầu rõ ràng.

## When to Use

Kích hoạt skill khi người dùng yêu cầu:

- Dịch cốt truyện, sự kiện, hội thoại, mô tả hoặc cảnh H-18 của Dot Abyss.
- Dịch file trong thư mục BepInEx Translation hoặc asset text tương tự.
- Dịch hoặc QA `dotabyss-translation-main/translations/novels/**/ja.json` thành `vi.json`.
- Kiểm tra, hiệu đính hoặc đồng bộ cách xưng hô trong bản dịch.
- Nghiên cứu nhân vật trên GameWith để cải thiện giọng văn và quan hệ nhân vật.

## JSON Localization Mode

Kích hoạt mode này khi input là locale JSON như `ja.json` và output cần tạo là `vi.json` có cấu trúc giống hệt.

Mode này không dùng pipeline asset-bundle JP–EN matching, trừ khi người dùng yêu cầu rõ ràng dùng nó làm ngữ cảnh bổ sung.

Workflow:

1. Flatten các string có thể dịch thành record theo JSON path.
2. Gom record theo ngữ cảnh semantic.
3. Dịch từng chunk file riêng qua sub-agent.
4. Chỉ parent orchestrator được merge kết quả.
5. Validate key path, value type, placeholder và tag.
6. Chạy linguistic QA độc lập.
7. Áp dụng patch có mục tiêu.
8. Chỉ ghi `vi.json` sau khi toàn bộ structural blocker đã được xử lý.

## Mandatory Reading Order

Trước khi dịch, đọc các tài liệu sau theo thứ tự:

1. `AgentTranslation/TRANSLATION_PROGRESS_VI.md` nếu file tồn tại trong repository. Frontmatter của file này là source of truth cho workflow đang hoạt động.
2. `${HERMES_SKILL_DIR}/docs/01-translation-workflow.md`
3. `${HERMES_SKILL_DIR}/docs/02-vietnamese-style-guide.md`
4. `${HERMES_SKILL_DIR}/docs/03-character-addressing.md`
5. `${HERMES_SKILL_DIR}/docs/04-file-format-and-tags.md`
6. `${HERMES_SKILL_DIR}/docs/05-wiki-research.md`
7. `${HERMES_SKILL_DIR}/docs/06-h18-scenes.md`
8. `${HERMES_SKILL_DIR}/docs/07-quality-assurance.md`
9. `${HERMES_SKILL_DIR}/docs/08-nemotron-free-workflow.md`
10. `${HERMES_SKILL_DIR}/docs/09-project-folder-pipeline.md`
11. `${HERMES_SKILL_DIR}/docs/10-start-translation-prompts.md`

Chỉ đọc thêm template hoặc ví dụ khi cần. Không bỏ qua tài liệu định dạng file.

## Non-Negotiable Rules

1. **Không dịch tên nhân vật** trừ khi glossary dự án chỉ định cách viết chính thức.
2. **Commander → Chỉ Huy** trong toàn bộ nội dung.
3. **Mặc định nữ ↔ Chỉ Huy dùng em–anh / anh–em**, nhưng hồ sơ nhân vật và ngữ cảnh có quyền ghi đè.
4. Không tự động biến mọi cách gọi đặc biệt thành anh–em. Các cách gọi như `onii-chan`, `danna-sama`, chức danh, biệt danh hoặc lối nói cổ phải được xử lý theo hồ sơ nhân vật.
5. Không thêm, bớt hoặc đảo ý. Có thể tái cấu trúc câu để tiếng Việt tự nhiên nhưng phải giữ thông tin, cảm xúc, mức độ thân mật và hàm ý.
6. Không phá delimiter, số cột, ID, tag, placeholder, mã điều khiển, xuống dòng hoặc encoding của file. Với file dùng dấu phẩy ASCII `,` làm delimiter mà không quote field, mọi dấu phẩy cần dùng bên trong câu tiếng Việt phải đổi thành dấu `‚` (U+201A); tuyệt đối không đổi các dấu phẩy delimiter giữa các field.
7. Không ghi đè file nguồn nếu người dùng chưa cho phép. Mặc định ghi vào thư mục staging/output.
8. GameWith là nguồn tham khảo phụ. File game và ngữ cảnh cốt truyện hiện tại là nguồn chính.
9. Không bịa thông tin nhân vật khi wiki không có hoặc mâu thuẫn với game.
10. Với nội dung H-18, dịch trung thành về sắc thái và mức độ trực diện; không tự làm thô hơn, không tự làm nhẹ đi.
11. Với dự án AgentTranslation, dùng đường dẫn tương đối, không ghi ổ đĩa như `E:` hoặc `D:`:
    - `AgentTranslation\dotabyss-translation-main\translations\novels`
    - `AgentTranslation\dotabyss-translation-main\translations\novels\<scene_id>\ja.json`
    - `AgentTranslation\dotabyss-translation-main\translations\novels\<scene_id>\vi.json`
12. Trong workflow hiện hành, `vi.json` cùng thư mục với `ja.json` là output cuối. Asset bundle `.txt` trong `Translation\vi\RedirectedResources\assets\unnamed_assetbundle` là output lịch sử, chỉ dùng tham khảo.
13. Không tạo, copy hoặc chỉnh asset `.txt` khi đang chạy workflow hiện hành, trừ khi người dùng yêu cầu rõ ràng workflow cũ.
14. Chỉ xử lý nội dung tình dục khi nhân vật được xác định rõ là người trưởng thành. Nếu tuổi không rõ hoặc có dấu hiệu vị thành niên, dừng phần đó và báo người dùng.
15. Khi thiếu ngữ cảnh ảnh hưởng đến xưng hô, đánh dấu `[[CẦN NGỮ CẢNH]]` trong bản nháp hoặc ghi vào QA log; không đoán chắc chắn.

## Translation Procedure

1. **Khảo sát đầu vào**
   - Đọc `TRANSLATION_PROGRESS_VI.md` và xác nhận `active_workflow.status: ACTIVE`.
   - Chọn scene theo thứ tự `NEEDS_FIX -> NEEDS_QA -> PENDING -> BLOCKED`.
   - Đọc `ja.json`; nếu đã có `vi.json`, parse và so key trước khi sửa.
   - Hoàn tất khi có manifest scene, key list và quy tắc QA rõ ràng.

2. **Nạp ngữ cảnh**
   - Đọc glossary, character registry, các dòng trước/sau và bản dịch cũ nếu có.
   - Hoàn tất khi xác định được người nói, người nghe và mục đích cảnh cho từng cụm.

3. **Nghiên cứu có chọn lọc**
   - Tra GameWith bằng đúng tên Nhật của nhân vật khi giọng nói, vai trò hoặc quan hệ chưa rõ.
   - Ghi URL và ngày truy cập vào research log.
   - Hoàn tất khi mọi kết luận dùng để dịch đều có nguồn hoặc được đánh dấu là suy luận.

4. **Dịch theo lô nhỏ**
   - Chia `ja.json` thành semantic chunks, không cắt ngang mạch hội thoại liên tục.
   - Áp dụng glossary và addressing matrix.
   - Giữ nguyên mọi thành phần kỹ thuật.
   - Dịch vào partial/staging theo key path; không cho nhiều sub-agent cùng sửa trực tiếp `vi.json`.
   - Hoàn tất khi mọi key nguồn có bản dịch staging tương ứng.

5. **Tự kiểm tra**
   - Thực hiện structural QA, linguistic QA, character voice QA và lore QA.
   - Hoàn tất khi không còn lỗi blocker trong checklist.

6. **Ghi kết quả**
   - Merge partial output và ghi `vi.json` cuối cùng trong cùng thư mục scene.
   - Tạo diff và summary; không ghi đè nguồn ngoài phạm vi được cho phép.
   - Hoàn tất khi mọi file sửa đổi được liệt kê và có thể khôi phục.

7. **Cập nhật bộ nhớ dự án**
   - Cập nhật glossary, character registry, translation memory và QA log.
   - Hoàn tất khi các quyết định mới có ví dụ và nguồn ngữ cảnh.

## Output Contract

Khi người dùng yêu cầu dịch file:

- Chỉ thay đổi phần văn bản được phép dịch.
- Không thêm giải thích vào file game.
- Báo cáo ngoài file gồm:
  - số file và số dòng đã dịch;
  - các dòng bị bỏ qua;
  - các điểm cần người dùng quyết định;
  - lỗi cấu trúc hoặc tag;
  - đường dẫn output/diff.

Khi người dùng yêu cầu bản dịch trực tiếp trong chat, ưu tiên định dạng:

```text
Tiếng Nhật=Tiếng Việt
```

trừ khi họ chỉ định định dạng khác.

## Common Pitfalls

- Dịch từng dòng độc lập khiến đại từ thay đổi liên tục.
- Dùng dấu phẩy trong field không được quote làm tăng số cột.
- Dịch nhầm ID, voice key, character key hoặc tag.
- Giữ nguyên trật tự câu tiếng Nhật khiến tiếng Việt cứng và tối nghĩa.
- Lạm dụng “ngươi”, “ta”, “cô”, “tôi” cho mọi nhân vật.
- Biến `onii-chan` thành một cách gọi cố định mà không xét quan hệ.
- Tin tuyệt đối vào wiki dù file game mới hơn.
- Gửi lô quá lớn cho model miễn phí và mất nhất quán ở cuối lô.

## Verification Checklist

- [ ] Đã đọc đủ tài liệu bắt buộc.
- [ ] Đã xác định field được dịch và delimiter.
- [ ] Tên nhân vật được giữ nguyên.
- [ ] Commander được dịch là Chỉ Huy.
- [ ] Xưng hô đúng character registry và ngữ cảnh.
- [ ] Tag, placeholder, ID, voice key và số cột không đổi.
- [ ] Số dòng đầu ra bằng số dòng đầu vào, trừ khi có lý do được ghi log.
- [ ] Không có thêm lời giải thích trong file game.
- [ ] Cảnh H-18 không bị tăng/giảm mức độ so với nguồn.
- [ ] Đã tạo diff, QA log và danh sách điểm chưa chắc chắn.
