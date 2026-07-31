# Continue Dot Abyss Translation V2

```text
/dotabyss-rpg-vn-translator

Tiếp tục workflow dịch V2 của project hiện tại.

Đọc .hermes.md, TRANSLATION_PROGRESS_VI.md và SKILL.md.
Chạy audit.
Chọn scene theo NEEDS_FIX → NEEDS_QA → PENDING → BLOCKED.
Dùng tối đa 3 translator sub-agent cho semantic chunks.
Không cho sub-agent sửa trực tiếp vi.json.
Merge, validate, linguistic QA, patch và cập nhật progress.
Chỉ kết thúc khi trạng thái scene đã được ghi lại đầy đủ.
```

Để chỉ định scene:

```text
/dotabyss-rpg-vn-translator

Tiếp tục workflow V2 cho scene: <scene_id>
Đọc .hermes.md, TRANSLATION_PROGRESS_VI.md và SKILL.md; chuẩn bị semantic chunks, dịch qua partial riêng, parent merge, validate, linguistic QA, guarded patch và cập nhật progress. Không cho sub-agent sửa trực tiếp vi.json.
```
