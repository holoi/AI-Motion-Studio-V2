import re
import unittest

from taogiongdoc.narration import STYLE_PRESETS, analyze_script, validate_timeline


SAMPLE = """Có bao giờ bạn tự hỏi, vì sao có những người cả đời nghèo khó, nhưng lại sống bình an đến tận tuổi già? Trong khi có người vừa kiếm được một khoản tiền lớn, tai họa lại bất ngờ ập đến.

Cuộc đời không phải lúc nào cũng trả lời ngay. Hãy nhớ: điều quan trọng không chỉ là ta có bao nhiêu, mà còn là ta có đủ bình an để giữ lấy những gì đang có."""


class NarrationPlannerTests(unittest.TestCase):
    def test_preserves_vietnamese_content_and_punctuation(self):
        result = analyze_script(SAMPLE, style="suy_ngam", voice_id="minhquang")
        self.assertTrue(result["validation"]["valid"])
        source = re.sub(r"\s+", "", SAMPLE)
        rebuilt = re.sub(r"\s+", "", "".join(x["text"] for x in result["segments"]))
        self.assertEqual(source, rebuilt)

    def test_question_and_emphasis_are_detected(self):
        result = analyze_script(SAMPLE, style="tu_nhien")
        emotions = {x["emotion"] for x in result["segments"]}
        self.assertIn("suy_ngam", emotions)
        self.assertIn("nhan_manh", emotions)

    def test_safe_native_ranges(self):
        for style in STYLE_PRESETS:
            result = analyze_script(SAMPLE, style=style, voice_id="ngochuyen")
            for segment in result["segments"]:
                self.assertGreaterEqual(segment["speed"], 0.8)
                self.assertLessEqual(segment["speed"], 1.2)
                self.assertGreaterEqual(segment["pause_after"], 0.0)
                self.assertLessEqual(segment["pause_after"], 3.0)

    def test_long_sentence_splits_only_at_boundaries(self):
        long_text = ("Đây là một câu chuyện rất dài, " * 30).strip() + "."
        result = analyze_script(long_text, max_chars=120, target_chars=90)
        self.assertGreater(len(result["segments"]), 1)
        self.assertTrue(validate_timeline(long_text, result["segments"])["valid"])

    def test_empty_and_unknown_style_rejected(self):
        with self.assertRaises(ValueError):
            analyze_script("   ")
        with self.assertRaises(ValueError):
            analyze_script("Nội dung.", style="khong_ton_tai")


    def test_long_plans_preserve_every_character_within_independent_limits(self):
        seed = "Cau chuyen nho nhac chung ta song cham, biet yeu thuong va giu long binh an. "
        for length in (5001, 10000, 20000):
            source = (seed * (length // len(seed) + 1))[:length]
            result = analyze_script(source, style="suy_ngam", voice_id="minhquang")
            rebuilt = "".join(segment["text"] for segment in result["segments"])
            self.assertEqual(source, rebuilt)
            self.assertLessEqual(len(result["segments"]), 300)
            self.assertLessEqual(max(len(segment["text"]) for segment in result["segments"]), 1000)

    def test_validation_detects_even_whitespace_loss(self):
        segments = [{"index": 0, "text": "Xin chao."}]
        self.assertFalse(validate_timeline("Xin  chao.", segments)["valid"])


if __name__ == "__main__":
    unittest.main()
