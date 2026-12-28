"""Keep reviewed character assignments and root boundaries in the bundled JA/ZH/KO tables."""
import gzip
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GLOBAL = '全域替换用のリスト(列表)型配列(replacements_final_list)'
LOCAL = '局部文字替换用のリスト(列表)型配列(replacements_list_for_localized_string)'
RUBY = re.compile(r'<ruby>(.*?)<rt[^>]*>(.*?)</rt></ruby>')


class CentimetrMikorizDingTests(unittest.TestCase):
    def test_independent_and_component_readings_in_both_editions(self):
        for lang in ('JA', 'ZH', 'KO'):
            for edition in ('current', 'legacy'):
                with self.subTest(language=lang, edition=edition):
                    if edition == 'legacy':
                        path = ROOT / 'assignment_editions/legacy' / lang / 'kanji.json.gz'
                        with gzip.open(path, 'rt', encoding='utf-8') as stream:
                            payload = json.load(stream)
                        centimeter, mycorrhiza, dingo = '厘ᶜᴹ', '菌ᴹᶻ', '兽ᴰ'
                        pneumonia = '肺炎ᴾᴺ'
                    else:
                        path = ROOT / f'Esperanto-Kanji-Ruby-{lang}/app_data/置換リスト_漢字.json'
                        payload = json.loads(path.read_bytes())
                        centimeter, mycorrhiza, dingo = '厘米', '菌ᴹ根ᴿᶻ', '犬ᴰᴺ'
                        pneumonia = '肺ᴾᴺ炎ᵀ'

                    explicit = {
                        'centimetr': f'{centimeter}[centimetr]',
                        'mikoriz': f'{mycorrhiza}[mikoriz]',
                        'ding': f'{dingo}[ding]',
                        'pneŭmoni': '肺ᴾᴵ[pneŭmoni]',
                        'pneŭmonit': f'{pneumonia}[pneŭmonit]',
                        'dog': '犬ᴰ[dog]',
                        'hund': '犬[hund]',
                        'riz': '米ᴿ[riz]',
                        'puding': '奶冻[puding]',
                    }
                    ordinary = {
                        **explicit,
                        'centimetr': '厘[centi]米[metr]',
                        'pneŭmoni': '肺ᴾᴺ[pneŭmon]i',
                        'pneŭmonit': '肺ᴾᴺ[pneŭmon]炎ᵀ[it]',
                        'dingo': f'{dingo}[ding]o',
                    }
                    for group, expected in ((LOCAL, explicit), (GLOBAL, ordinary)):
                        actual = {
                            key: RUBY.sub(r'\1[\2]', body.replace('<br>', ''))
                            for key, body, _ in payload[group] if key in expected
                        }
                        self.assertEqual(actual, expected)
                    del payload


if __name__ == '__main__':
    unittest.main()
