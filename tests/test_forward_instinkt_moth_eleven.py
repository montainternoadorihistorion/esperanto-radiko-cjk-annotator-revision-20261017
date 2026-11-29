"""Verify the eleven displays and the biological/chemical readings of sfing."""
import gzip
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GLOBAL = '全域替换用のリスト(列表)型配列(replacements_final_list)'
LOCAL = '局部文字替换用のリスト(列表)型配列(replacements_list_for_localized_string)'
RUBY = re.compile(r'<ruby>(.*?)<rt[^>]*>(.*?)</rt></ruby>')
DISPLAYS = {
    'instinkt': ('本', '本能'),
    'piĵam': ('睡ᴾ', '睡衣'),
    'molekul': ('分ᴹᴸ', '分子'),
    'martagon': ('草ᴹᴳ', '百合ᴹ'),
    'tine': ('虫ᵀ', '蛾ᵀ'),
    'hospital': ('医ᴴ', '医院'),
    'dioskore': ('草ᴰᴿ', '薯ᴰ'),
    'sfing': ('天蛾', '蛾ˢ'),
    'akeronti': ('虫ᴬᴵ', '蛾ᴬ'),
    'aĥeronti': ('虫ᴬᴴ̂', '蛾ᴬᴴ̂'),
    'atropos': ('虫ᴬᴾ', '蛾ᴬᵀ'),
    'mote': ('蛾', '蛾'),
}


class InstinktMothAssignmentsTests(unittest.TestCase):
    def test_bundled_displays_and_readings(self):
        for lang in ('JA', 'ZH', 'KO'):
            for edition in ('legacy', 'current'):
                with self.subTest(language=lang, edition=edition):
                    current = edition == 'current'
                    if current:
                        path = ROOT / f'Esperanto-Kanji-Ruby-{lang}/app_data/置換リスト_漢字.json'
                        data = json.loads(path.read_bytes())
                    else:
                        path = ROOT / 'assignment_editions/legacy' / lang / 'kanji.json.gz'
                        with gzip.open(path, 'rt', encoding='utf8') as stream:
                            data = json.load(stream)
                    expected = {
                        root: f'{(new if current else old)}[{root}]'
                        for root, (old, new) in DISPLAYS.items()
                    }
                    for group in (GLOBAL, LOCAL):
                        readings = dict(expected)
                        if group == GLOBAL:
                            for root in ('piĵam', 'sfing', 'tine', 'mote'):
                                readings[root + 'o'] = expected[root] + 'o'
                            readings['sfinglipid'] = expected['sfing'] + '脂ᴸᴾ[lipid]'
                        else:
                            label = '天蛾脂ᴸᴾ' if current else '天蛾脂'
                            readings['sfinglipid'] = label + '[sfinglipid]'
                        observed = {
                            key: RUBY.sub(r'\1[\2]', body.replace('<br>', ''))
                            for key, body, _ in data[group] if key in readings
                        }
                        self.assertEqual(observed, readings)


if __name__ == '__main__':
    unittest.main()
