#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тушевые пиктограммы: эмодзи в меню и ступеньках заменены SVG.

Продолжение «рукотворного» дизайна (запрос «не выглядит как созданный
ИИ»): эмодзи в навигации и ступеньках — типовой дешёвый приём. Теперь
там 17 рисованных иконок-штрихов (INK_ICONS, currentColor, чуть
дрожащая линия) в стиле туши; эмодзи остаются только в контенте.
"""

import json
import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOM_SCRIPT = r"""
const fs = require('fs');
const {JSDOM} = require(process.argv[2] + '/jsdom/lib/api.js');
const dom = new JSDOM(fs.readFileSync(process.argv[1], 'utf8'), {
  runScripts: 'dangerously', url: 'http://127.0.0.1/', pretendToBeVisual: true,
  beforeParse(w) {
    w.matchMedia = () => ({matches: false, addEventListener(){}, removeEventListener(){}});
    w.HTMLMediaElement.prototype.play = () => Promise.resolve();
    w.speechSynthesis = {speak(){}, cancel(){}, getVoices: () => []};
    w.SpeechSynthesisUtterance = function (t) { this.text = t; };
    w.scrollTo = () => {};
    w.fetch = () => Promise.reject(new Error('offline'));
  }
});
const w = dom.window;
setTimeout(() => {
  const out = {};
  const nav = w.document.getElementById('nav');
  out.navSvg = nav ? nav.querySelectorAll('.ink-ic').length : 0;
  const navText = nav ? nav.textContent : '';
  out.navEmoji = ['🏠', '📚', '🎯', '🗂', '🎬', '🐼', '🎵', '✍', '📄', '💬', '🔎', '📊', '👨', '👤', '🔤']
    .filter(e => navText.includes(e));
  out.mnavSvg = (w.document.getElementById('mnav') || {querySelectorAll(){return []}}).querySelectorAll('.ink-ic').length;
  const uniq = new Set();
  nav && nav.querySelectorAll('.ink-ic path').forEach(p => uniq.add(p.getAttribute('d')));
  out.navUnique = uniq.size;
  out.stepsSvg = (() => {
    const s = w.eval('renderSteps(LESSONS.l1)');
    const n = s.querySelectorAll('.sc-ic .ink-ic').length;
    return n;
  })();
  out.stepEmoji = (() => {
    const s = w.eval('renderSteps(LESSONS.l1)');
    const txt = s.querySelector('.sp-row').textContent;
    return ['🐼', '🔤', '📖', '📐', '💬', '✏', '🏠'].filter(e => txt.includes(e)).length;
  })();
  const grid = w.document.querySelector('.card-grid');
  out.tilesSvg = grid ? grid.querySelectorAll('.tile-ic .ink-ic').length : 0;
  out.tilesEmoji = grid ? ['📚', '🎯', '🗂', '🎬', '🐼', '🎵', '✍', '📄', '💬', '🏠', '🔎', '📊']
    .filter(e => grid.textContent.includes(e)).length : -1;
  const tr = w.document.createElement('div');
  w.__toneRoot = tr;
  w.eval('renderTones(window.__toneRoot)');
  out.toneCellShapes = tr.querySelectorAll('.tc-shape .ink-ic').length;
  const uniqTones = new Set();
  tr.querySelectorAll('.tc-shape .ink-ic path').forEach(pp => uniqTones.add(pp.getAttribute('d')));
  out.toneCellUnique = uniqTones.size;
  w.eval('toneState.mode = "quiz"; toneState.pool = []');
  const tq = w.document.createElement('div');
  w.__quizRoot = tq;
  w.eval('renderTones(window.__quizRoot)');
  out.toneOptIcons = tq.querySelectorAll('.tone-opt .ink-ic').length;
  out.toneOptText = tq.querySelector('.tone-opt').textContent.trim();
  w.eval('cardSession = { pool: [{h:"你好", p:"nǐ hǎo", r:"привет"}], idx: 0, right: 0, wrong: 0, revealed: false }');
  const cr = w.document.createElement('div');
  w.__cardRoot = cr;
  w.eval('renderCard(window.__cardRoot)');
  out.cardStrips = cr.querySelectorAll('.tone-strip').length;
  out.cardStripIcons = cr.querySelector('.tone-strip').querySelectorAll('.ink-ic').length;
  out.cardPy = cr.querySelector('.fc-pinyin').textContent;
  w.eval('cardSession = { pool: [{h:"中文", p:"zhōngwén", r:"китайский"}], idx: 0, right: 0, wrong: 0, revealed: false }');
  cr.innerHTML = '';
  w.eval('renderCard(window.__cardRoot)');
  const ds = [];
  cr.querySelector('.tone-strip').querySelectorAll('.ink-ic path').forEach(pp => ds.push(pp.getAttribute('d')));
  out.cardStripUnique = new Set(ds).size;
  w.eval('cardSession = { pool: [{h:"的", p:"de", r:" possessive"}], idx: 0, right: 0, wrong: 0, revealed: false }');
  cr.innerHTML = '';
  w.eval('renderCard(window.__cardRoot)');
  out.cardNoTone = cr.querySelectorAll('.tone-strip').length;
  const pr = w.document.createElement('div');
  w.__phraseRoot = pr;
  w.eval('renderPhrases(window.__phraseRoot)');
  out.phStrips = pr.querySelectorAll('.ph-p .tone-strip').length;
  out.phFirstIcons = pr.querySelector('.ph-p .tone-strip').querySelectorAll('.ink-ic').length;
  w.eval('dictQuery = "你好"');
  const dr = w.document.createElement('div');
  w.__dictRoot = dr;
  w.eval('renderDict(window.__dictRoot)');
  out.dictRows = dr.querySelectorAll('.dict-row').length;
  out.dictStripIcons = dr.querySelector('.d-p .tone-strip') ? dr.querySelector('.d-p .tone-strip').querySelectorAll('.ink-ic').length : 0;
  w.eval('window.__kidCard = kidVocabCard({h:"你好", p:"nǐ hǎo", r:"привет", ru:"ни хао"})');
  out.kidStripIcons = w.__kidCard.querySelector('.kid-p .tone-strip').querySelectorAll('.ink-ic').length;
  process.stdout.write(JSON.stringify(out));
  process.exit(0);
}, 900);
"""


def read(*parts) -> str:
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class InkIconsWiring(unittest.TestCase):
    def test_icon_set_exists(self):
        app = read("src", "app.js")
        self.assertIn("const INK_ICONS = {", app, "нет набора тушевых иконок")
        for key in ("home", "lessons", "abc", "target", "cards", "film", "panda",
                    "tones", "brush", "scroll", "chat", "search", "bag",
                    "chart", "teacher", "person", "book", "ruler", "pencil"):
            self.assertIn(f"{key}: '", app, f"нет иконки «{key}»")
        self.assertIn("function inkIcon(name)", app)

    def test_nav_and_steps_use_ink_icons(self):
        app = read("src", "app.js")
        self.assertNotIn("['home', '🏠'", app, "в меню остались эмодзи")
        self.assertNotIn("icon: '🐼'", app, "у ступеньки-учителя остался эмодзи")
        self.assertIn("inkIcon(s.icon)", app, "чипс ступеньки не рисует SVG")
        self.assertIn('${inkIcon(t.ic)}', app, "плитка главной не рисует SVG")
        self.assertNotIn("ic: '📚'", app, "у плитки «План курса» остался эмодзи")
        for key in ("tone1", "tone2", "tone3", "tone4"):
            self.assertIn(f"{key}: '", app, f"нет контура тона «{key}»")
        self.assertIn("${inkIcon('tone' + t.n)}", app, "карточка тона не рисует контур")
        self.assertIn("${inkIcon('tone' + n)}<b>${n}</b>", app, "кнопка-ответ без контура")
        self.assertIn("const TONE_MARKS = {", app, "нет таблицы диакритики")
        self.assertIn("function toneStrip(pinyin)", app, "нет сборщика полоски контуров")
        self.assertIn("${toneStrip(py)}", app, "карточка SRS не рисует полоску контуров")
        self.assertIn('${toneStrip(w.p)}</div>', app, "слова урока/детские карточки без полоски")
        self.assertIn('${toneStrip(it.p)}', app, "фразы без полоски")
        self.assertEqual(app.count("toneStrip("), 7, "определение + 6 мест использования")
        self.assertIn('class="ink-ic"', app, "SVG не рендерится")

    def test_css_styles_icons(self):
        css = read("src", "styles.css")
        for cls in (".ink-ic", ".ni .ink-ic", ".sc-ic .ink-ic"):
            self.assertIn(cls, css, f"в styles.css нет {cls}")
        self.assertIn("stroke: currentColor", css, "иконки должны наследовать цвет")


class InkIconsDom(unittest.TestCase):
    """jsdom: в меню и ступеньках — SVG, эмодзи не осталось."""

    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("нет node — нечего проверять в браузере")
        if not os.path.isdir(os.path.join(ROOT, "node_modules", "jsdom")):
            raise unittest.SkipTest("нет jsdom — браузерные проверки пропущены")
        index = os.path.join(ROOT, "index.html")
        if not os.path.exists(index):
            raise unittest.SkipTest("нет index.html — сначала сборка")
        res = subprocess.run([node, "-e", DOM_SCRIPT, index,
                              os.path.join(ROOT, "node_modules")],
                             capture_output=True, text=True, timeout=180)
        if res.returncode != 0:
            raise AssertionError("jsdom упал: " + res.stderr[-800:])
        cls.out = json.loads(res.stdout)

    def test_nav_has_svg_icons(self):
        self.assertGreaterEqual(self.out["navSvg"], 15,
                                f"в меню меньше 15 SVG: {self.out['navSvg']}")

    def test_nav_has_no_emoji(self):
        self.assertEqual(self.out["navEmoji"], [],
                         f"в меню остались эмодзи: {self.out['navEmoji']}")

    def test_icons_are_distinct(self):
        self.assertGreaterEqual(self.out["navUnique"], 15,
                                "иконки повторяются — должно быть по одной на раздел")

    def test_tone_strips_everywhere(self):
        self.assertGreaterEqual(self.out["phStrips"], 1,
                                f"во фразах нет полосок: {self.out['phStrips']}")
        self.assertGreaterEqual(self.out["phFirstIcons"], 1, "контур у первой фразы пуст")
        self.assertGreaterEqual(self.out["dictRows"], 1, "словарь не нашёл 你好")
        self.assertEqual(self.out["dictStripIcons"], 2,
                         f"контуров у 你好 в словаре: {self.out['dictStripIcons']}")
        self.assertEqual(self.out["kidStripIcons"], 2, "детская карточка без контуров")

    def test_tone_strip_on_srs_cards(self):
        self.assertEqual(self.out["cardStrips"], 2,
                         f"полосок контура на карточке: {self.out['cardStrips']} (лицо+оборот)")
        self.assertEqual(self.out["cardStripIcons"], 2,
                         f"контуров в полоске «nǐ hǎo»: {self.out['cardStripIcons']}")
        self.assertIn("nǐ hǎo", self.out["cardPy"], "пиньинь на карточке искажён")
        self.assertEqual(self.out["cardStripUnique"], 2, "в zhōngwén должны быть 2 разных контура (1,2)")
        self.assertEqual(self.out["cardNoTone"], 0, "у нейтрального слога не должно быть контура")

    def test_tone_shapes_in_trainer(self):
        self.assertEqual(self.out["toneCellShapes"], 4,
                         f"контуров в карточках тонов: {self.out['toneCellShapes']}")
        self.assertEqual(self.out["toneCellUnique"], 4, "контуры тонов повторяются")
        self.assertEqual(self.out["toneOptIcons"], 4, "в кнопках-ответах нет контуров")
        self.assertIn(self.out["toneOptText"], {"1", "2", "3", "4"},
                      f"цифра в кнопке-ответе не читается: {self.out['toneOptText']!r}")

    def test_home_tiles_use_ink_icons(self):
        self.assertGreaterEqual(self.out["tilesSvg"], 12,
                                f"на главной меньше 12 SVG-плиток: {self.out['tilesSvg']}")
        self.assertEqual(self.out["tilesEmoji"], 0,
                         "на главной остались эмодзи-плитки")

    def test_mobile_nav_and_steps(self):
        self.assertGreaterEqual(self.out["mnavSvg"], 8, "в мобильном меню нет SVG")
        self.assertGreaterEqual(self.out["stepsSvg"], 5, "у ступенек нет SVG")
        self.assertEqual(self.out["stepEmoji"], 0, "в ступеньках остались эмодзи")


if __name__ == "__main__":
    unittest.main()
