#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""«Ручная полировка»: страница не должна выглядеть ИИ-шаблоном.

Запрос пользователя: «дизайн приятнее и не выглядит как созданный
искусственный интеллект». Проверяем признаки рукотворности в CSS:
книжный сериф в заголовках (системный, без загрузки), чернильный
росчерк под заголовком страницы, кнопка-оттиск без градиента,
стикеры-подсказки со «скотчем», наклейки-чипсы вразнобой, тёплое
выделение текста, уважение prefers-reduced-motion.
"""

import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts) -> str:
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class HandmadePolish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = read("src", "styles.css")

    def test_serif_headings(self):
        self.assertIn('"Iowan Old Style", "Palatino Linotype", Georgia',
                      self.css, "заголовки должны быть книжным серифом")
        self.assertIn('.page-title, .panel h3', self.css)

    def test_brush_underline(self):
        self.assertIn("background-image: url(\"data:image/svg+xml", self.css,
                      "нет чернильного росчерка под заголовком")
        self.assertIn("background-size: min(240px, 60%) 8px", self.css)

    def test_stamp_buttons_without_gradient(self):
        prim = self.css[self.css.rindex(".btn-primary {"):]
        self.assertNotIn("linear-gradient", prim.split("}")[0],
                         "главная кнопка должна быть плоской, без градиента")
        self.assertIn(".btn-primary:active { transform: translateY(1px) scale(.985);",
                      self.css, "кнопка не «продавливается» при нажатии")

    def test_violet_gone_from_buttons(self):
        btn_hover = [l for l in self.css.splitlines() if ".btn:hover {" in l]
        self.assertFalse(any("--violet" in l for l in btn_hover),
                         "фиолетовый акцент вне палитры остался на кнопках")

    def test_sticky_notes_with_tape(self):
        self.assertIn(".pa-tip::before", self.css, "нет «скотча» у стикера")
        self.assertIn("rgba(255,214,90,.14)", self.css, "стикер не жёлтая бумага")

    def test_chips_rotated_like_stickers(self):
        self.assertIn(".t-chips .btn:nth-child(odd)  { transform: rotate(-.5deg); }", self.css)
        self.assertIn("rotate(0deg)", self.css, "чипс не выравнивается при наведении")

    def test_warm_selection_and_focus(self):
        self.assertIn("::selection { background: rgba(193,84,58,.22); }", self.css)
        self.assertIn("2px dashed rgba(154,112,22,.75)", self.css,
                      "фокус должен быть «карандашным»")

    def test_reduced_motion_respected(self):
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.css,
                      "анимации должны отключаться по системной настройке")

    def test_paper_labels_on_panel_headers(self):
        self.assertIn("Бумажные ярлыки: заголовки панелей", self.css)
        self.assertIn("border-radius: 9px 7px 10px 6px / 7px 10px 6px 9px", self.css,
                      "углы ярлыка должны быть «отрезаны ножницами» (4 разных радиуса)")
        self.assertIn("width: fit-content", self.css,
                      "ярлык должен обнимать текст, а не тянуться через панель")
        self.assertIn("transform: rotate(-.4deg)", self.css, "ярлык наклеен чуть набок")
        block = self.css.split("Бумажные ярлыки")[1]
        self.assertNotIn("gradient", block, "в ярлыках не должно быть градиентов")

    def test_quiz_done_label_centered(self):
        self.assertIn(".quiz-done h3 { margin-left: auto; margin-right: auto; }", self.css,
                      "ярлык «Сессия завершена!» должен остаться по центру")

    def test_readme_mentions_human_touches(self):
        readme = read("README.md")
        self.assertIn("кнопки — оттиски печати без градиентов", readme)
        self.assertIn("стикеры со «скотчем»", readme)


if __name__ == "__main__":
    unittest.main()
