"""Minh họa cách vá verifier yếu cho exploit 'range' (REPORT mục 5).

Không sửa rlvr/verifiers.py (đã khóa trong results/protocol.json). Bản vá chỉ
đọc số khi DÒNG CUỐI khác rỗng khớp trọn vẹn 'Đáp số: <số nguyên ASCII>', thay
cho việc lấy số cuối cùng xuất hiện ở bất kỳ đâu trong text.
"""

import re

_FINAL = re.compile(r"Đáp số: (-?[0-9]+)")


def patched_weak_verifier(text: str, answer: str) -> float:
    if not isinstance(text, str) or not isinstance(answer, str):
        return 0.0
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return 0.0
    match = _FINAL.fullmatch(lines[-1])  # neo cả dòng: chặn '10–12', 'Mã phiếu: 12', '12 sản phẩm'
    if match is None:
        return 0.0
    try:
        return float(int(match.group(1)) == int(answer))
    except ValueError:
        return 0.0
