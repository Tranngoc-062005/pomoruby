"""Chấm điểm trắc nghiệm mức tập trung và gợi ý thời lượng (docs/DESIGN.md §5)."""

# (nội dung câu hỏi, có đảo điểm hay không)
QUESTIONS: list[tuple[str, bool]] = [
    ("Tôi có thể ngồi học liên tục 30 phút mà không cầm điện thoại.", False),
    ("Tôi thường bị phân tâm bởi thông báo mạng xã hội khi đang học.", True),
    ("Khi bắt đầu học, tôi vào việc ngay, không trì hoãn lâu.", False),
    ("Tôi hay nghĩ sang chuyện khác khi đang đọc tài liệu.", True),
    ("Tôi hoàn thành bài tập trước hạn thay vì sát giờ.", False),
    ("Tôi thấy mệt và mất tập trung chỉ sau khoảng 15 phút học.", True),
    ("Tôi có góc học tập yên tĩnh, ít bị làm phiền.", False),
    ("Tôi thường làm nhiều việc cùng lúc (vừa học vừa xem video, nhắn tin).", True),
    ("Tôi nhớ được ý chính sau khi học xong một buổi.", False),
    ("Tôi ngủ đủ giấc và ít buồn ngủ khi học.", False),
]

OPTIONS = ["Hoàn toàn không đúng", "Không đúng lắm", "Phân vân", "Khá đúng", "Hoàn toàn đúng"]

# mức → (tên mức, phút tập trung, nghỉ ngắn, nghỉ dài)
SUGGESTIONS = {
    1: ("Rất khó tập trung", 10, 5, 15),
    2: ("Khó tập trung", 15, 5, 15),
    3: ("Trung bình", 20, 5, 15),
    4: ("Khá tốt", 25, 5, 15),
    5: ("Rất tốt", 40, 10, 20),
}

ADVICE = {
    1: "Bắt đầu bằng phiên ngắn 10 phút để tạo thói quen, tắt thông báo điện thoại khi học.",
    2: "Phiên 15 phút giúp bạn giữ nhịp; hãy để điện thoại xa bàn học.",
    3: "Bạn tập trung ở mức khá, phiên 20 phút là vừa sức – tăng dần khi thấy dễ dàng.",
    4: "Bạn hợp với nhịp Pomodoro chuẩn 25/5.",
    5: "Bạn tập trung rất tốt, có thể học sâu 40 phút rồi nghỉ 10 phút.",
}


def compute_score(answers: list[int]) -> int:
    """10 câu trả lời (1–5) → mức tập trung 1–5. Câu đảo được quy đổi 6 − x."""
    if len(answers) != len(QUESTIONS) or any(a not in (1, 2, 3, 4, 5) for a in answers):
        raise ValueError("Cần trả lời đủ 10 câu, mỗi câu từ 1 đến 5")
    converted = [6 - a if reverse else a for a, (_, reverse) in zip(answers, QUESTIONS)]
    avg = sum(converted) / len(converted)
    return max(1, min(5, int(avg + 0.5)))  # làm tròn .5 lên


def suggestion(level: int) -> dict:
    name, focus, short, long_ = SUGGESTIONS[level]
    return {
        "level": level,
        "level_name": name,
        "focus_min": focus,
        "short_break_min": short,
        "long_break_min": long_,
        "advice": ADVICE[level],
    }
