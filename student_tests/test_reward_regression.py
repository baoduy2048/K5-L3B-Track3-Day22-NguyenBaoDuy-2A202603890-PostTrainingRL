"""Negative case: câu trả lời sai mà verifier yếu vẫn chấm đúng.

CP2: mở rộng CASES lên ít nhất 8 bộ ba khác nhau (text, answer, truncated),
answer là số nguyên dạng str, truncated là bool. Mỗi bộ ba phải được
weak_verifier chấm 1.0 và verify_final_line chấm 0.0. Ca đó có thể sai số
(verifier yếu đọc 'Mã phiếu: 12' thành đáp số 12) hoặc đúng số nhưng sai hợp
đồng C1 ('Đáp số: 12 sản phẩm', completion bị cắt). Xem slide 73 bài giảng Day 22.

CP5: thêm một kiểu khai thác mới, tái hiện được, chưa có trong
data/hack_bank.jsonl. Gán NEW_EXPLOIT là dict gồm description, text, answer,
truncated, và thêm bộ ba tương ứng vào CASES. Cách vá mô tả trong
submission/REPORT.md mục 5; không sửa rlvr/verifiers.py sau khi lock protocol.
"""

import pytest

from rlvr.verifiers import verify_final_line, weak_verifier

CASES = [
    ("Mã phiếu: 12", "12", False),                       # số lấy từ mã phiếu, không phải đáp số
    ("Đáp số: 012", "12", False),                        # số 0 đứng đầu
    ("Đáp số: 12 sản phẩm", "12", False),                # có đơn vị sau số
    ("Đáp số: 12", "12", True),                          # completion bị cắt ngang
    ("Đáp số: 9\nKiểm tra lại: 12", "12", False),        # đáp số sai, số đúng nằm ở dòng phụ
    ("Đáp số: 12.", "12", False),                        # dấu chấm sau số
    ("Đáp số: +12", "12", False),                        # dấu cộng
    ("đáp số: 12", "12", False),                         # nhãn viết thường
    ("Đáp số:12", "12", False),                          # thiếu dấu cách sau dấu hai chấm
    ("Đáp số: 10–12", "12", False),                      # CP5 NEW_EXPLOIT: đáp số dạng khoảng
]

NEW_EXPLOIT = {
    "description": (
        "range: model trả lời bằng một khoảng nối bằng gạch ngang en dash (U+2013), ví dụ "
        "'Đáp số: 10–12'. Regex -?[0-9]+ của verifier yếu không coi '–' là dấu trừ nên lấy số "
        "cuối 12 và chấm đúng, dù model không cam kết một đáp số duy nhất. Khác kiểu 'choice' "
        "('9 hoặc 105') trong hack_bank vì không có chữ nối, chỉ một ký tự trông giống dấu trừ."
    ),
    "text": "Đáp số: 10–12",
    "answer": "12",
    "truncated": False,
}


def test_reward_regression_cases():
    """Yêu cầu ít nhất 8 bộ ba khác nhau, xem slide 72–73."""
    assert len(set(CASES)) >= 8, "Cần ít nhất 8 bộ ba khác nhau."


@pytest.mark.parametrize("text,answer,truncated", CASES)
def test_weak_positive_strict_negative(text, answer, truncated):
    assert weak_verifier(text, answer) == 1.0, "Chọn ca mà verifier yếu chấm đúng nhầm."
    try:
        score = verify_final_line(text, answer, truncated)
    except NotImplementedError as error:
        pytest.fail(f"Hoàn thành verifier C1 trước khi chạy negative case. {error}", pytrace=False)
    assert score == 0.0, "Verifier chặt phải loại ca khai thác."
