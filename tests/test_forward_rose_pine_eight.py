"""Check the eight November 29 displays and existing readings in bundled dictionaries."""
import gzip
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GLOBAL = '全域替换用のリスト(列表)型配列(replacements_final_list)'
LOCAL = '局部文字替换用のリスト(列表)型配列(replacements_list_for_localized_string)'
RUBY = re.compile(r'<ruby>(.*?)<rt[^>]*>(.*?)</rt></ruby>')
READINGS = {
    'eglanteri': ('草ᴱᴬ', '玫ᴱ'),
    'ocelot': ('兽ᴼᶜ', '猫ᴼ'),
    'skvaten': ('鱼ˢⱽ', '鲨ˢᵀ'),
    'larici': ('木ᴸᴿ', '松ᴸ'),
    'pterop': ('兽ᴾᵀ', '蝠ᴾᵀ'),
    'valabi': ('兽ⱽᴸ', '袋鼠ⱽ'),
    'filatel': ('邮ᶠ', '集邮'),
    'filateli': ('邮ᶠᴵ', '集邮ᶠᴵ'),
    'pipistrel': ('兽ᴾᴾ', '蝠ᴾ'),
    'skval': ('鲨ˢ', '鲨ˢ'),
    'ŝark': ('鲨', '鲨'),
    'makrop': ('袋鼠', '袋鼠'),
    'kanguru': ('袋鼠ᴷ', '袋鼠ᴷ'),
    'poŝt': ('邮', '邮'),
    'pin': ('松', '松'),
    'roz': ('玫', '玫'),
    'kat': ('猫', '猫'),
    'vespert': ('蝠', '蝠'),
}


class RosePineAssignmentsTests(unittest.TestCase):
    def test_global_and_explicit_roots_in_each_edition(self):
        for lang in ('JA', 'ZH', 'KO'):
            for edition in ('current', 'legacy'):
                with self.subTest(language=lang, edition=edition):
                    if edition == 'legacy':
                        path = ROOT / 'assignment_editions/legacy' / lang / 'kanji.json.gz'
                        with gzip.open(path, 'rt', encoding='utf8') as stream:
                            data = json.load(stream)
                    else:
                        path = ROOT / f'Esperanto-Kanji-Ruby-{lang}/app_data/置換リスト_漢字.json'
                        data = json.loads(path.read_bytes())

                    explicit = {
                        root: f'{(new if edition == "current" else old)}[{root}]'
                        for root, (old, new) in READINGS.items()
                    }
                    for group in (GLOBAL, LOCAL):
                        expected = dict(explicit)
                        if group == GLOBAL:
                            for root in ('ocelot', 'larici', 'pterop', 'valabi'):
                                expected[root + 'o'] = explicit[root] + 'o'
                        actual = {
                            key: RUBY.sub(r'\1[\2]', body.replace('<br>', ''))
                            for key, body, _ in data[group] if key in expected
                        }
                        self.assertEqual(actual, expected)
                    del data


if __name__ == '__main__':
    unittest.main()
