#!/usr/bin/env python3
"""Render the approved lesson as native SVG teaching frames and an MP4.

No network or generation services are used. On macOS, Quick Look rasterizes
temporary square SVG wrappers; the delivered SVGs retain the true 16:9 frame.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from prepare_lesson import BUILD, FINAL, PROJECT, ROOT, STEM, norm, sha, write_json

W, H = 1280, 720
BG, INK, MUTED, RULE = "#faf7f1", "#1a1a1a", "#6b6b6b", "#e0d9cc"
PAPER, GREEN, PINK, PURPLE = "#fffdf8", "#1B9E77", "#E7298A", "#7570B3"
FONTS = Path("/System/Library/Fonts/Supplemental")
WORDS = json.loads((BUILD / "timed-words.json").read_text())
NORMAL = [norm(w["text"]) for w in WORDS]
MANIFEST = json.loads((ROOT / "lesson-manifest.json").read_text())
DURATION = MANIFEST["duration_seconds"]
FONT_CACHE = {}


@dataclass
class Run:
    text: str
    italic: bool = False
    underline: bool = False


def font(size, italic=False):
    key = (size, italic)
    if key not in FONT_CACHE:
        name = "Georgia Italic.ttf" if italic else "Georgia.ttf"
        FONT_CACHE[key] = ImageFont.truetype(str(FONTS / name), size)
    return FONT_CACHE[key]


def at(phrase, after=0):
    wanted = [norm(x) for x in phrase.split()]
    matches = [WORDS[i]["start"] for i in range(len(NORMAL) - len(wanted) + 1)
               if NORMAL[i:i + len(wanted)] == wanted and WORDS[i]["start"] >= after]
    if not matches:
        raise ValueError(f"Unmatched timing phrase: {phrase!r} after {after}")
    return matches[0]


class Frame:
    def __init__(self, title, section, duration, start):
        self.bits = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">',
            f'<rect width="1280" height="720" fill="{BG}"/>',
            '<style>text{font-family:Georgia,serif}path,line{stroke-linejoin:round;stroke-linecap:round}</style>',
        ]
        self.checks = []
        self.text(80, 54, "Language Landscapes", 22, color=MUTED)
        self.text(1200, 54, f"Chapter 1 · {section}", 22, color=MUTED, anchor="end")
        self.line(80, 76, 1200, 76, RULE, 1)
        self.text(80, 143, title, 46)
        self.text(80, 687, "Brett Reynolds · Language Science Press · CC BY 4.0", 18, color=MUTED)
        self.text(1200, 687, section, 18, color=MUTED, anchor="end")
        self.line(80, 704, 1200, 704, RULE, 2)
        self.line(80, 704, 80 + 1120 * min(1, (start + duration) / DURATION), 704, GREEN, 2)

    def text(self, x, y, content, size=36, color=INK, anchor="start", italic=False):
        runs = content if isinstance(content, list) else [Run(str(content), italic)]
        width = sum(font(size, r.italic).getlength(r.text) for r in runs)
        left = x - (width if anchor == "end" else width / 2 if anchor == "middle" else 0)
        assert left >= 35 and left + width <= 1245, (content, size, left, width)
        assert 20 <= y <= 704, (content, y)
        self.checks.append({"text": "".join(r.text for r in runs), "size": size,
                            "left": round(left, 1), "right": round(left + width, 1), "baseline": y})
        spans = []
        for r in runs:
            attrs = (' font-style="italic"' if r.italic else "")
            attrs += (' text-decoration="underline"' if r.underline else "")
            spans.append(f'<tspan{attrs}>{html.escape(r.text)}</tspan>')
        self.bits.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">'
                         + "".join(spans) + "</text>")

    def lines(self, x, y, lines, size=36, step=None, **kwargs):
        for i, line in enumerate(lines):
            self.text(x, y + i * (step or size * 1.32), line, size, **kwargs)

    def line(self, x1, y1, x2, y2, color=INK, width=2):
        self.bits.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')

    def rect(self, x, y, w, h, fill=PAPER, stroke=RULE, sw=1.5):
        self.bits.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def circle(self, x, y, r, fill=GREEN, stroke="none", sw=2):
        self.bits.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def arrow(self, x1, y, x2, color=INK, width=3):
        self.line(x1, y, x2, y, color, width)
        direction = 1 if x2 > x1 else -1
        self.line(x2 - direction * 15, y - 9, x2, y, color, width)
        self.line(x2 - direction * 15, y + 9, x2, y, color, width)

    def tick(self, x, y, size=24, color=GREEN):
        self.bits.append(f'<path d="M{x} {y} l{size * .32} {size * .33} l{size * .68} {-size * .86}" fill="none" stroke="{color}" stroke-width="4"/>')

    def cross(self, x, y, size=22, color=PINK):
        self.line(x - size / 2, y - size / 2, x + size / 2, y + size / 2, color, 4)
        self.line(x + size / 2, y - size / 2, x - size / 2, y + size / 2, color, 4)

    def food(self, x, y, kind="soup", scale=1):
        # Schematic objects, with the comparison left as a question.
        self.bits.append(f'<g transform="translate({x} {y}) scale({scale})">')
        self.bits.append(f'<ellipse cx="0" cy="125" rx="170" ry="13" fill="{RULE}" opacity=".42"/>')
        if kind == "tea":
            self.bits.append(f'<path d="M70 -40 C160 -45 160 80 70 75" fill="none" stroke="{INK}" stroke-width="5"/>')
            self.bits.append(f'<path d="M-85 -40 L-70 93 Q0 128 70 93 L85 -40Z" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
            self.bits.append('<ellipse cx="0" cy="-40" rx="85" ry="22" fill="#b38d5d" stroke="#1a1a1a" stroke-width="3"/>')
        elif kind == "juice":
            self.bits.append(f'<path d="M-70 -82 L-54 106 Q0 119 54 106 L70 -82Z" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
            self.bits.append('<path d="M-63 -35 L-49 98 Q0 109 49 98 L63 -35Z" fill="#e5b874"/>')
            self.bits.append('<ellipse cx="0" cy="-35" rx="63" ry="12" fill="#efce96"/>')
            self.bits.append(f'<ellipse cx="0" cy="-82" rx="70" ry="13" fill="none" stroke="{INK}" stroke-width="3"/>')
        elif kind == "sauce":
            self.bits.append(f'<path d="M75 -30 Q155 -55 130 20 Q112 55 77 45" fill="none" stroke="{INK}" stroke-width="4"/>')
            self.bits.append(f'<path d="M-140 -25 Q-90 0 -90 45 Q-55 108 57 95 Q104 65 96 -25Z" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
            self.bits.append('<ellipse cx="-15" cy="-25" rx="105" ry="25" fill="#9a795d" stroke="#1a1a1a" stroke-width="3"/>')
        else:
            broth = {"soup": "#d99a70", "gazpacho": "#c87963", "porridge": "#d7c8a7", "stew": "#a88967"}.get(kind, "#d99a70")
            self.bits.append(f'<path d="M-150 -15 Q-130 119 0 125 Q130 119 150 -15Z" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
            self.bits.append(f'<ellipse cx="0" cy="-15" rx="150" ry="36" fill="{broth}" stroke="{INK}" stroke-width="3"/>')
            if kind == "porridge":
                for dx, dy in [(-76, -20), (-40, -10), (0, -27), (28, -3), (66, -15), (98, -20)]:
                    self.bits.append(f'<ellipse cx="{dx}" cy="{dy}" rx="10" ry="4" fill="#eee3ca"/>')
            elif kind == "stew":
                for dx, dy in [(-73, -15), (-23, -25), (20, -6), (67, -18)]:
                    self.bits.append(f'<rect x="{dx}" y="{dy}" width="24" height="16" fill="#d8b18a" stroke="#7a634e" stroke-width="1"/>')
            else:
                for dx, dy, turn in [(-60, -20, 15), (-14, -7, -20), (32, -25, 25), (75, -7, -10)]:
                    self.bits.append(f'<ellipse cx="{dx}" cy="{dy}" rx="12" ry="5" transform="rotate({turn} {dx} {dy})" fill="#73937d"/>')
        self.bits.append("</g>")

    def svg(self):
        return "".join(self.bits) + "</svg>"


def draw_scene(scene):
    f = Frame(scene["title"], scene["section"], scene["end"] - scene["start"], scene["start"])
    kind, phase = scene["kind"], scene.get("phase", 0)
    if kind == "opening":
        f.food(945, 315, scale=1.05)
        f.lines(90, 283, ["Test a proposed definition", "with a counter-example."], 39)
        f.text(90, 462, "A companion to Chapter 1", 28, color=MUTED)
        f.text(90, 519, "AI-generated narration", 24, color=MUTED)
    elif kind == "question":
        f.food(640, 303, scale=1.1)
        f.text(640, 534, "…until you try to answer it.", 33, anchor="middle")
    elif kind == "comparison":
        alternatives = ["tea", "sauce", "porridge", "stew", "juice"]
        choice = alternatives[phase]
        f.food(330, 313, "soup", .91)
        f.food(960, 313, choice, .91)
        f.text(640, 359, "?", 90, anchor="middle", color=PURPLE)
        f.text(330, 495, "Soup", 34, anchor="middle")
        f.text(960, 495, choice.capitalize(), 34, anchor="middle")
        for i, name in enumerate(alternatives):
            x = 240 + i * 200
            f.text(x, 562, name, 25, color=INK if i == phase else MUTED, anchor="middle")
            if i == phase:
                f.line(x - 47, 574, x + 47, 574, PURPLE, 3)
    elif kind == "cold":
        f.food(337, 325, "gazpacho", 1.04)
        for i, name in enumerate(["Gazpacho", "Salmorejo", "Cucumber soup"][:phase + 1]):
            f.text(680, 276 + i * 64, name, 37)
        f.text(337, 519, "Served cold", 32, anchor="middle")
        f.tick(681, 518)
        f.text(728, 524, "Still soup", 34)
    elif kind == "hot-rule":
        f.text(88, 230, "Proposed rule", 27, color=MUTED)
        f.text(88, 297, "“Soup must be hot.”", 43)
        f.line(105, 317, 528, 317, PINK, 3)
        f.text(88, 420, "The rule excludes a member.", 31, color=PINK)
        f.food(966, 304, "gazpacho", .94)
        f.text(966, 476, "Gazpacho", 34, anchor="middle")
        f.text(966, 528, "Served cold · still soup", 27, anchor="middle")
    elif kind in ("conditions", "noun-conditions"):
        noun = kind == "noun-conditions"
        left, right = ("Noun", "Characteristic A") if noun else ("Membership", "Property")
        if phase == 0:
            f.text(640, 305, "Necessary", 58, anchor="middle", color=GREEN)
            f.text(640, 450, "Sufficient", 58, anchor="middle", color=PURPLE)
        for i, label in enumerate(["Necessary", "Sufficient"]):
            if phase < i + 1:
                continue
            y = 250 + i * 205
            color = GREEN if i == 0 else PURPLE
            f.text(88, y - 30, label, 28, color=color)
            f.text(264, y + 29, left, 41, anchor="middle")
            f.text(995, y + 29, right, 37 if noun else 41, anchor="middle")
            f.arrow(468 if i == 0 else 791, y + 13, 791 if i == 0 else 468, color)
            explanatory = ("Membership requires the property." if i == 0
                           else "The property guarantees membership.")
            f.text(88, y + 96, explanatory, 28)
    elif kind == "even":
        f.lines(640, 226, ["An integer is even if dividing it by two", "gives an integer."],
                37, anchor="middle", step=48)
        if phase == 0:
            f.text(640, 418, "8 ÷ 2 = 4", 88, anchor="middle")
            f.text(640, 485, "integer", 27, anchor="middle", color=GREEN)
        else:
            f.text(278, 392, "Even integer", 38, anchor="middle")
            f.lines(1030, 370, ["Dividing by 2", "gives an integer"], 29,
                    anchor="middle", step=39)
            f.text(640, 329, "Necessary", 25, anchor="middle", color=GREEN)
            f.arrow(460, 358, 800, GREEN)
            if phase == 2:
                f.arrow(800, 415, 460, PURPLE)
                f.text(640, 456, "Sufficient", 25, anchor="middle", color=PURPLE)
            f.text(640, 546, "8 ÷ 2 = 4", 34, anchor="middle", color=MUTED)
    elif kind == "typicality":
        f.line(648, 204, 648, 494, RULE, 2)
        f.text(90, 232, "Mathematical membership", 30)
        f.lines(90, 312, ["An integer is even if", "dividing it by two", "gives an integer."], 32)
        f.text(731, 232, "Typicality judgments", 30)
        f.lines(731, 325, ["How people think", "about numbers"], 34)
        f.text(640, 546, "The mathematical definition remains categorical.", 29, anchor="middle", color=GREEN)
    elif kind == "definitions":
        f.text(90, 218, "Proposed definitions", 26, color=MUTED)
        f.line(640, 248, 640, 517, RULE, 2)
        f.text(90, 296, "Noun", 37)
        f.lines(90, 365, ["“A word that denotes", "a person, place,", "or thing.”"], 37)
        f.text(752, 296, "Verb", 37)
        f.lines(752, 370, ["“An action", "word.”"], 48)
    elif kind == "action-question":
        f.text(640, 331, "action", 112, anchor="middle", italic=True)
        f.text(640, 431, "Noun or verb?", 43, anchor="middle")
        if phase:
            f.text(640, 540, "Pause to check a dictionary.", 29, anchor="middle", color=MUTED)
    elif kind == "action-uses":
        f.text(305, 267, "action", 65, anchor="middle", italic=True)
        f.text(305, 324, "Noun", 32, anchor="middle")
        f.text(305, 373, "more common", 26, anchor="middle", color=MUTED)
        if phase >= 1:
            f.text(976, 267, "action", 65, anchor="middle", italic=True)
            f.text(976, 324, "Verb", 32, anchor="middle")
            if phase >= 3:
                f.text(976, 373, "relatively rare", 26, anchor="middle", color=MUTED)
        if phase >= 2:
            f.line(88, 410, 1192, 410, RULE, 1)
            f.text(640, 473, [Run("We need to ", True), Run("action", True, True),
                              Run(" these tasks", True)], 38, anchor="middle")
            f.text(640, 524, "before the end of the day.", 38, anchor="middle", italic=True)
    elif kind == "violation":
        f.text(390, 347, "violation", 81, anchor="middle", italic=True)
        f.tick(773, 285)
        f.text(821, 290, "Noun", 37)
        f.tick(773, 372)
        f.lines(821, 373, ["Denotes", "an action"], 37, step=48)
        f.text(640, 555, "The action meaning is not enough.", 32, anchor="middle")
    elif kind == "other-nouns":
        for i, word in enumerate(["blow", "cue", "signal", "sin"][:phase + 1]):
            f.text(243 + i * 260, 322, word, 56, italic=True, anchor="middle")
        f.text(640, 431, "Nouns with action meanings", 37, anchor="middle")
    elif kind == "action-rule":
        f.text(640, 246, "Proposed rule", 27, anchor="middle", color=MUTED)
        f.text(640, 314, "“Every action word is a verb.”", 43, anchor="middle")
        f.cross(1130, 299, 29)
        f.text(640, 420, [Run("violation", True), Run(": noun; denotes an action")],
               36, anchor="middle")
        f.text(640, 526, "Nouns can be action words too.", 34, anchor="middle")
    elif kind == "method":
        f.line(640, 232, 640, 489, RULE, 2)
        f.tick(183, 300, 50)
        f.text(364, 391, "Affirming evidence", 35, anchor="middle")
        f.text(945, 335, "?", 85, anchor="middle", color=PINK)
        f.text(945, 391, "Counter-examples", 35, anchor="middle")
        f.text(640, 543, "Look for where the rule fails.", 34, anchor="middle")
    elif kind == "failures":
        f.text(338, 238, "Includes a non-member", 32, anchor="middle")
        f.text(943, 238, "Excludes a member", 32, anchor="middle")
        for x in (120, 745):
            f.rect(x, 285, 386, 170, fill="none", stroke=INK, sw=2)
        for x, y in [(185, 330), (320, 378), (426, 332), (810, 330), (915, 389)]:
            f.circle(x, y, 16)
        f.rect(190, 389, 28, 28, fill="none", stroke=INK, sw=2)
        f.circle(204, 403, 30, fill="none", stroke=PINK, sw=3)
        f.circle(1171, 360, 16)
        f.circle(1171, 360, 30, fill="none", stroke=PINK, sw=3)
        f.text(318, 484, "Proposed definition", 24, anchor="middle", color=MUTED)
        f.text(937, 484, "Proposed definition", 24, anchor="middle", color=MUTED)
        f.circle(384, 549, 10)
        f.text(407, 558, "Member", 24)
        f.rect(731, 539, 20, 20, fill="none", stroke=INK, sw=2)
        f.text(764, 558, "Non-member", 24)
    elif kind == "run-positive":
        f.text(320, 341, "run", 100, anchor="middle", italic=True)
        f.text(320, 410, "Verb use", 28, anchor="middle", color=MUTED)
        f.tick(765, 287)
        f.text(812, 291, "An action word", 36)
        f.tick(765, 385)
        f.text(812, 389, "A verb", 36)
        f.text(640, 543, "A confirming case", 32, anchor="middle")
    elif kind == "run-counter":
        f.text(640, 320, [Run("I went for a ", True), Run("run", True, True),
                          Run(".", True)], 62, anchor="middle")
        f.text(640, 420, "Noun · denotes an action", 37, anchor="middle")
        f.lines(640, 523, ["An action meaning does not establish the word class."],
                30, anchor="middle")
    elif kind == "exist-sense":
        f.text(347, 302, "exist", 78, anchor="middle", italic=True)
        f.text(933, 302, "sense", 78, anchor="middle", italic=True)
        f.text(640, 401, "Can be verbs", 39, anchor="middle", color=GREEN)
        f.lines(640, 486, ["Not necessarily perceived", "as “action words”"], 33, anchor="middle", step=44)
    elif kind == "categories":
        if phase <= 1:
            f.text(335, 313, "Noun", 64, anchor="middle")
            f.text(938, 313, "Verb", 64, anchor="middle")
            if phase:
                f.text(640, 477, "Categorizing is a tool.", 40, anchor="middle")
        else:
            f.lines(640, 293, ["Categories help us make", "general statements", "about language."],
                    47, anchor="middle", step=66)
    elif kind == "rules":
        f.text(338, 306, "More “rules”", 49, anchor="middle")
        f.text(929, 306, "More “exceptions”", 44, anchor="middle")
        for i in range(5):
            f.line(164, 359 + i * 33, 510 - i * 23, 359 + i * 33, RULE, 5)
            f.line(758, 359 + i * 33, 1100 - (4 - i) * 23, 359 + i * 33, RULE, 5)
    elif kind == "closing":
        f.lines(640, 299, ["Say more", "with less."], 81, anchor="middle", step=97)
        f.text(640, 539, "For you and for your students.", 33, anchor="middle")
    elif kind == "end":
        f.text(640, 248, "Language Landscapes", 62, italic=True, anchor="middle")
        f.text(640, 302, "The ESL teacher’s guide to how English works", 29, anchor="middle")
        f.text(640, 383, "Brett Reynolds", 36, anchor="middle")
        f.text(640, 444, "AI-generated narration", 27, anchor="middle", color=MUTED)
        f.text(640, 512, "CC BY 4.0 · Language Science Press · 2026", 27, anchor="middle")
        f.text(640, 557, "doi.org/10.5281/zenodo.20612113", 26, anchor="middle", color=MUTED)
    else:
        raise ValueError(kind)
    return f


def scene_list():
    scenes = []

    def add(start, kind, title, section, phase=0):
        scenes.append({"start": round(start, 3), "kind": kind, "title": title,
                       "section": section, "phase": phase})

    add(0, "opening", "What makes soup soup?", "The question")
    add(at("It seems like a silly"), "question", "What makes soup soup?", "The question")
    for phase, phrase in enumerate(["tea", "sauce and soup", "porridge and soup", "stew and soup", "juice and soup"]):
        start = at("What's the difference between tea") if phase == 0 else at(phrase)
        add(start, "comparison", "What’s the difference?", "Soup", phase)
    for phase, phrase in enumerate(["Don't forget", "salmorejo", "cucumber soup"]):
        add(at(phrase), "cold", "Cold soups belong too", "Soup", phase)
    add(at("This isn't special"), "hot-rule", "Test the proposed rule", "Soup")
    add(at("In both philosophical"), "conditions", "Necessary and sufficient conditions", "Conditions")
    add(at("A necessary condition"), "conditions", "Keep the two directions distinct", "Conditions", 1)
    add(at("a sufficient condition if present"), "conditions", "Keep the two directions distinct", "Conditions", 2)
    add(at("In other words"), "noun-conditions", "What would the definition require?", "Conditions", 1)
    add(at("and that if characteristic A"), "noun-conditions", "What would the definition require?", "Conditions", 2)
    add(at("A clear and straightforward"), "even", "Even numbers", "Conditions")
    add(at("No even number exists"), "even", "Even numbers", "Conditions", 1)
    add(at("And any such number"), "even", "Even numbers", "Conditions", 2)
    add(at("There's a psychological qualification"), "typicality", "A psychological qualification", "Conditions")
    add(at("So from philosophical"), "conditions", "Necessary and sufficient conditions", "Conditions", 2)
    add(at("But when we come to language"), "definitions", "Definitions to test", "Word categories")
    add(at("Take a moment"), "action-question", "Which category?", "Word categories")
    add(at("Here's a hint"), "action-question", "Which category?", "Word categories", 1)
    add(at("To be clear"), "action-uses", [Run("Two uses of "), Run("action", True)], "Word categories")
    add(at("but it's also a verb"), "action-uses", [Run("Two uses of "), Run("action", True)], "Word categories", 1)
    add(at("We need to action"), "action-uses", [Run("Two uses of "), Run("action", True)], "Word categories", 2)
    add(at("Or perhaps"), "action-uses", [Run("Two uses of "), Run("action", True)], "Word categories", 3)
    add(at("Consider the definition of violation"), "violation", "A noun can denote an action", "Counter-examples")
    for phase, phrase in enumerate(["The same is true", "cue", "signal", "sin"]):
        add(at(phrase, after=200), "other-nouns", "Other nouns with action meanings", "Counter-examples", phase)
    add(at("They are defined using"), "action-rule", "Test the proposed definition", "Counter-examples")
    add(at("Our goal is not only"), "method", "Look for a counter-example", "The method")
    add(at("A definition that either includes"), "failures", "Two ways a definition can fail", "The method")
    add(at("For example we can check"), "run-positive", "Check the proposed definition", "Apply the method")
    add(at("On the other hand we also"), "run-counter", "Read the word in its context", "Apply the method")
    add(at("And words like exist"), "exist-sense", "Check the other direction too", "Apply the method")
    add(at("As language teachers"), "categories", "Why teachers use categories", "Teaching")
    add(at("But categorizing words"), "categories", "Why teachers use categories", "Teaching", 1)
    add(at("The purpose of categorizing"), "categories", "Why teachers use categories", "Teaching", 2)
    add(at("Here's why this matters"), "rules", "The wrong categories create more work", "Teaching")
    add(at("Having the right categories"), "closing", "Having the right categories", "Teaching")
    add(MANIFEST["source_map"][-1]["video_out"], "end", "Continue with Chapter 1", "Keep reading")
    scenes.sort(key=lambda s: s["start"])
    for i, s in enumerate(scenes):
        s["id"] = f"{i + 1:02d}-{s['kind']}"
        s["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else DURATION
        assert s["end"] > s["start"], s
    return scenes


def render_frames(scenes):
    vectors = ROOT / "assets/frames"
    thumbnails = BUILD / "quicklook"
    frames = BUILD / "frames"
    for p in (vectors, thumbnails, frames):
        p.mkdir(parents=True, exist_ok=True)
    sources, geometry = [], []
    for scene in scenes:
        frame = draw_scene(scene)
        svg = frame.svg()
        original = vectors / f"{scene['id']}.svg"
        original.write_text(svg)
        wrapped = thumbnails / original.name
        wrapped.write_text(svg.replace('height="720" viewBox="0 0 1280 720"',
                                       'height="1280" viewBox="0 0 1280 1280"', 1))
        sources.append(wrapped)
        geometry.append({"scene": scene["id"], "text": frame.checks})
    if not shutil.which("qlmanage"):
        raise SystemExit("This renderer uses macOS qlmanage. Render assets/frames SVGs at 1280 × 720 on other systems.")
    with (BUILD / "quicklook.log").open("w") as log:
        subprocess.run(["qlmanage", "-t", "-s", "1280", "-o", str(thumbnails)]
                       + [str(p) for p in sources], stdout=log, stderr=subprocess.STDOUT, check=True)
    for scene in scenes:
        source = thumbnails / f"{scene['id']}.svg.png"
        with Image.open(source) as im:
            assert im.size == (1280, 1280), (source, im.size)
            im.convert("RGB").crop((0, 0, W, H)).save(frames / f"{scene['id']}.png")
    write_json(ROOT / "evidence/layout-check.json", geometry)
    serializable = [{**s, "title": "".join(r.text for r in s["title"])
                     if isinstance(s["title"], list) else s["title"]} for s in scenes]
    write_json(ROOT / "lesson-scenes.json", serializable)
    cols, tw, th = 4, 320, 180
    rows = math.ceil(len(scenes) / cols)
    contact = Image.new("RGB", (cols * tw, rows * (th + 30)), BG)
    d = ImageDraw.Draw(contact)
    for i, s in enumerate(scenes):
        with Image.open(frames / f"{s['id']}.png") as im:
            im.thumbnail((tw, th))
            x, y = i % cols * tw, i // cols * (th + 30)
            contact.paste(im, (x, y + 30))
            d.text((x + 6, y + 5), f"{s['id']} · {s['start']:.1f}s", font=font(15), fill=INK)
    contact.save(ROOT / "evidence/lesson-contact-sheet.png")
    return frames


def encode(scenes, frames):
    # Still frames hold until the next spoken cue; no repeated raster rendering.
    concat = BUILD / "frames.ffconcat"
    lines = ["ffconcat version 1.0"]
    for s in scenes:
        path = (frames / f"{s['id']}.png").resolve()
        lines.extend([f"file '{path}'", f"duration {s['end'] - s['start']:.6f}"])
    lines.append(f"file '{(frames / (scenes[-1]['id'] + '.png')).resolve()}'")
    concat.write_text("\n".join(lines) + "\n")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-i", str(FINAL / f"{STEM}.wav"), "-i", str(FINAL / f"{STEM}.srt"),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-vf", "fps=25,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
        "-tune", "stillimage", "-crf", "18", "-profile:v", "high",
        "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=English captions",
        "-disposition:s:0", "0", "-movflags", "+faststart", "-t", str(DURATION),
        "-metadata", "title=What makes soup soup?",
        "-metadata", "artist=Brett Reynolds",
        "-metadata", "comment=Selected Chapter 1 passages from Language Landscapes. AI-generated narration; locally rendered teaching graphics. CC BY 4.0.",
        str(FINAL / f"{STEM}.mp4"),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(FINAL / f"{STEM}.wav"),
        "-c:a", "libmp3lame", "-b:a", "192k", "-id3v2_version", "3",
        "-metadata", "title=What makes soup soup?",
        "-metadata", "artist=Brett Reynolds",
        "-metadata", "album=Language Landscapes video companions",
        str(FINAL / f"{STEM}.mp3"),
    ], check=True)
    for ext in ("mp4", "mp3"):
        MANIFEST["files"][f"{STEM}.{ext}"] = sha(FINAL / f"{STEM}.{ext}")
    MANIFEST["status"] = "rendered_pending_final_checks"
    MANIFEST["video"] = {"width": W, "height": H, "fps": 25, "pixel_format": "yuv420p",
                         "captions": "Optional English mov_text track plus SRT and WebVTT sidecars",
                         "scene_count": len(scenes)}
    write_json(ROOT / "lesson-manifest.json", MANIFEST)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames-only", action="store_true")
    parser.add_argument("--encode-only", action="store_true")
    args = parser.parse_args()
    scenes = scene_list()
    frames = BUILD / "frames" if args.encode_only else render_frames(scenes)
    if not args.frames_only:
        encode(scenes, frames)
    print(f"Prepared {len(scenes)} teaching states for {DURATION:.2f} seconds.")


if __name__ == "__main__":
    main()
