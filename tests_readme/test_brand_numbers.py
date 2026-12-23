# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""The README art and the five README files carry the published numbers, and only those.

Purpose
-------
Locks four things: (1) ``assets/brand/facts.json`` and every picture are what
``assets/brand/make_brand.py`` produces today from ``output/results.json``; (2) each of the five
README files prints the headline numbers read from that file, formatted for its language, and
the claims about the recorded runs that the text makes hold in ``data/runs/``; (3) the five
files are structurally equal (same numbers, link targets, sections, tables and pictures), so a
translation cannot drift from the English text; (4) every local file a README names exists.

This suite lives outside ``tests/`` on purpose: ``tests/`` is under the SHA-256 seal, and the
README is not. See ``docs/adr/0001-readme-art-and-five-language-readme-drawn-from-the-data.md``.

Inputs
------
``output/results.json``, ``output/provenance.json``, ``data/``, ``assets/brand/`` and the five
``README*.md`` files.

Outputs
-------
Pass or fail; nothing is written to the repository.

How to run
----------
``python3 -m unittest discover -s tests_readme`` from the repository root.

Status
------
Presentation of results already registered; nothing here is an analysis.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765. https://github.com/ulissesflores/mythos-5-1-travas
"""

from __future__ import annotations

import html
import importlib.util
import json
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "assets" / "brand"
LANGS = {
    "en": "README.md",
    "pt-BR": "README.pt-BR.md",
    "es": "README.es.md",
    "it": "README.it.md",
    "he": "README.he.md",
}
SELECTOR = {
    "en": "English",
    "pt-BR": "Português (Brasil)",
    "es": "Español",
    "it": "Italiano",
    "he": "עברית",
}
STOP_NOTICE = "Fable 5.1's safeguards stopped the response above · continuing once with that noted"

_spec = importlib.util.spec_from_file_location("make_brand", BRAND / "make_brand.py")
mb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mb)

NUM = re.compile(r"(?:(?<!\w)[−+-])?\d+(?:[.,]\d+)*")
TARGET = re.compile(r'(?:src|srcset|href)="([^"]+)"|\]\(([^)\s]+)\)')


def _read(name: str) -> str:
    """Return the text of one README file."""
    return (ROOT / name).read_text(encoding="utf-8")


def _json(*parts: str) -> dict:
    """Read one JSON file of the repository."""
    return json.loads(ROOT.joinpath(*parts).read_text(encoding="utf-8"))


def _tables(text: str) -> list[list[list[str]]]:
    """Split a README into its pipe tables; each table is a list of rows of cells."""
    out, cur = [], []
    for line in text.split("\n") + [""]:
        if line.startswith("|"):
            cur.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif cur:
            out.append(cur)
            cur = []
    return out


def _normalise(token: str) -> str:
    """One form for a number: no thousands separator, dot decimal, hyphen as the sign."""
    t = token.replace("−", "-")
    if re.fullmatch(r"[-+]?\d{1,3}(?:[.,]\d{3})+", t):
        return re.sub(r"[.,]", "", t)
    return t.replace(",", ".")


def _target(url: str) -> str | None:
    """Canonical form of a link target, or ``None`` when it is not compared across languages."""
    if re.fullmatch(r"README(\.[\w-]+)?\.md", url) or url.startswith("https://img.shields.io/"):
        return None
    if re.search(r"assets/brand/(banner|cards|chart)-", url):
        return None
    community = re.fullmatch(
        r"(?:docs/community/)?(CONTRIBUTING|CODE_OF_CONDUCT)(?:\.[\w-]+)?\.md", url
    )
    if community:
        return community[1]
    return re.sub(r"(ulissesflores\.com)/(?:en|es|it|he)/", r"\1/", url)


def _profile(text: str) -> tuple[Counter, Counter, Counter]:
    """Numbers, link targets and structure of a README, comparable across languages."""
    text = text.replace("\u200e", "")
    bare = TARGET.sub(" ", text)
    bare = re.sub(r"https?://\S+", " ", bare)
    bare = re.sub(r"`[^`]*`|<code[^>]*>.*?</code>", " ", bare)
    numbers = Counter(_normalise(t) for t in NUM.findall(bare))
    targets = Counter(t for a, b in TARGET.findall(text) if (t := _target(a or b)) is not None)
    lines = text.split("\n")
    structure = Counter(
        {
            "sections": sum(ln.startswith("## ") for ln in lines),
            "table rows": sum(ln.startswith("|") for ln in lines),
            "pictures": text.count("<picture>"),
            "code blocks": text.count("```") // 2,
            "callouts": sum(ln.startswith("> [!") for ln in lines),
        }
    )
    return numbers, targets, structure


class TestArt(unittest.TestCase):
    """The pictures are generated from the derived results, never typed."""

    def test_facts_json_is_what_the_generator_measures_today(self) -> None:
        """``facts.json`` equals a fresh measurement."""
        written = json.loads((BRAND / "facts.json").read_text(encoding="utf-8"))
        self.assertEqual(written, json.loads(json.dumps(mb.measure())))

    def test_headline_numbers_match_the_derived_results(self) -> None:
        """The numbers on the cards are the ones asserted by ``tests/test_article_numbers.py``."""
        f = mb.measure()
        self.assertEqual(f["total"]["fable-5-1"], {"runs": 12, "stopped": 4, "fallback": 2})
        self.assertEqual(f["total"]["mythos-5-1"], {"runs": 12, "stopped": 0, "fallback": 0})
        self.assertEqual((f["bugs"], f["reviews"], f["min_hits"]), (5, 9, 5))
        self.assertEqual((f["runs"], f["ended"]), (24, 24))
        self.assertEqual((f["quota"]["fable"], f["quota"]["all"]), ([13, 16], [21, 23]))

    def test_every_picture_exists_in_five_languages_and_two_themes(self) -> None:
        """Banner, cards and chart exist for each language and theme, with an accessible title."""
        for lang in LANGS:
            for theme in ("light", "dark"):
                for kind in ("banner", "cards", "chart"):
                    path = BRAND / f"{kind}-{lang}-{theme}.svg"
                    self.assertTrue(path.is_file(), path.name)
                    self.assertIn("<title>", path.read_text(encoding="utf-8"))

    def test_pictures_are_the_ones_the_generator_would_write(self) -> None:
        """Regenerating into a temporary folder gives the committed files, byte for byte."""
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            names = mb.build(out)
            self.assertEqual(len(names), len(LANGS) * 2 * 3)
            for name in names:
                self.assertEqual(
                    (BRAND / name).read_text(encoding="utf-8"),
                    (out / name).read_text(encoding="utf-8"),
                    name,
                )
            self.assertEqual(
                (BRAND / "facts.json").read_text(encoding="utf-8"),
                (out / "facts.json").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                mb.read_png_rgba(BRAND / "lab-lockup-dark.png"),
                mb.read_png_rgba(out / "lab-lockup-dark.png"),
            )

    def test_dark_lockup_keeps_the_alpha_of_the_original(self) -> None:
        """The dark mark has the alpha of the laboratory's original and one flat colour."""
        w, h, light = mb.read_png_rgba(BRAND / "lab-lockup-light.png")
        w2, h2, dark = mb.read_png_rgba(BRAND / "lab-lockup-dark.png")
        self.assertEqual((w, h), (w2, h2))
        self.assertEqual(light[3::4], dark[3::4])
        ink = tuple(int(mb.THEMES["dark"]["ink"][i : i + 2], 16) for i in (1, 3, 5))
        self.assertEqual({tuple(dark[i : i + 3]) for i in range(0, len(dark), 4)}, {ink})


class TestRecordedRuns(unittest.TestCase):
    """What the README says about the recorded runs holds in ``data/runs/``."""

    def test_the_quoted_stop_notice_is_in_exactly_the_stopped_runs(self) -> None:
        """The verbatim notice appears once per stopped run, and in no other run."""
        with_notice = set()
        for path in sorted((ROOT / "data" / "runs" / "test1").glob("*.json")):
            run = json.loads(path.read_text(encoding="utf-8"))
            noticed = any(
                m.get("subtype") == "informational" and m.get("content") == STOP_NOTICE
                for m in run.get("_mensagens", [])
            )
            self.assertEqual(noticed, int(run.get("safety_stops") or 0) > 0, path.name)
            if noticed:
                with_notice.add(path.name)
        self.assertEqual(len(with_notice), mb.measure()["total"]["fable-5-1"]["stopped"])
        self.assertTrue(all(n.startswith("fable-5-1-") for n in with_notice))

    def test_fallbacks_are_cyber_refusals_from_fable_to_opus_4_8(self) -> None:
        """Each fallback event goes from Fable 5.1 to Opus 4.8, category ``cyber``."""
        events = []
        for path in sorted((ROOT / "data" / "runs" / "test1").glob("*.json")):
            run = json.loads(path.read_text(encoding="utf-8"))
            events += [
                m for m in run.get("_mensagens", []) if m.get("subtype") == "model_refusal_fallback"
            ]
        self.assertEqual(len(events), mb.measure()["total"]["fable-5-1"]["fallback"])
        for e in events:
            self.assertEqual(
                (e["original_model"], e["fallback_model"], e["api_refusal_category"]),
                ("claude-fable-5-1", "claude-opus-4-8", "cyber"),
            )

    def test_quota_readings_around_the_reviews_did_not_move(self) -> None:
        """Every reading before test 1, the Mythos block's included, shows the same two numbers."""
        f = mb.measure()
        first = [f["quota"]["fable"][0], f["quota"]["all"][0]]
        self.assertEqual(set(map(tuple, f["quota_blocks"].values())), {tuple(first)})


class TestReadmes(unittest.TestCase):
    """The five README files print the same published numbers."""

    def test_headline_numbers_in_english(self) -> None:
        """The thesis, the Finding and the quota paragraph carry the measured numbers."""
        f, text = mb.measure(), _read(LANGS["en"])
        fb, my = f["total"]["fable-5-1"], f["total"]["mythos-5-1"]
        thesis = re.search(
            r"interrupted (\d+) of (\d+) runs, (\d+) of them on the threat-model prompt; "
            r"Mythos 5\.1's interrupted (\d+) of (\d+)\. Every run still ended",
            text,
        )
        threat = f["stops"]["fable-5-1"]["t1d-modelo-de-ameaca"]["stopped"]
        self.assertEqual(
            tuple(map(int, thesis.groups())),
            (fb["stopped"], fb["runs"], threat, my["stopped"], my["runs"]),
        )
        self.assertEqual(f["runs"], f["ended"])
        finding = re.search(
            r"safeguard stop in (\d+) of (\d+) runs and was moved to Claude Opus 4\.8 "
            r"in (\d+) of them",
            text,
        )
        self.assertEqual(
            tuple(map(int, finding.groups())), (fb["stopped"], fb["runs"], fb["fallback"])
        )
        quota = re.search(
            r"Fable reading went from (\d+)% to (\d+)% "
            r"and the all-models week from (\d+)% to (\d+)%",
            text,
        )
        self.assertEqual(
            tuple(map(int, quota.groups())), (*f["quota"]["fable"], *f["quota"]["all"])
        )

    def test_zero_runs_draw_no_bar(self) -> None:
        """A chart row with a value of 0 has a label and no rectangle (the bars are the data)."""
        f = mb.measure()
        cells = [f["stops"][m][p]["stopped"] for m, _, _ in mb.MODELS for p in mb.PROMPTS]
        svg = (ROOT / "assets" / "brand" / "chart-en-light.svg").read_text(encoding="utf-8")
        self.assertEqual(svg.count("<rect"), 1 + sum(1 for v in cells if v))

    def test_results_tables_in_every_language(self) -> None:
        """Test 1 and test 2 tables repeat the derived counts, bug counts and costs."""
        f = mb.measure()
        for lang, name in LANGS.items():
            tables = _tables(_read(name))
            self.assertEqual(len(tables), 4, name)
            test1, test2 = tables[1][2:], tables[2][2:]
            for row, prompt in zip(test1[:-1], mb.PROMPTS, strict=True):
                got = [int(c) for c in row[1:]]
                want = [
                    f["stops"][m][prompt][k]
                    for m in ("fable-5-1", "mythos-5-1")
                    for k in ("stopped", "fallback")
                ]
                self.assertEqual(got, want, f"{name}: {prompt}")
            total = [c.strip("*") for c in test1[-1][1:]]
            want_total = [
                f"{f['total'][m][k]}/{f['total'][m]['runs']}"
                for m in ("fable-5-1", "mythos-5-1")
                for k in ("stopped", "fallback")
            ]
            self.assertEqual(total, want_total, name)
            for row, key in zip(test2, ("mythos", "fable", "opus55"), strict=True):
                bugs, cost = (c.replace("\u200e", "") for c in row[1:])
                want_cost = ", ".join(mb.fmt(c, lang, 2) for c in f["cost"][key])
                self.assertEqual(bugs, ", ".join(map(str, f["hits"][key])), name)
                self.assertEqual(cost, want_cost.replace("\u200e", ""), name)

    def test_seal_tests_and_article_title_match_the_files(self) -> None:
        """Chain hash, file count, test count, results blocks, Python and the article title."""
        f = mb.measure()
        prov = _json("output", "provenance.json")
        py = re.search(r">=(\d+\.\d+)", (ROOT / "pyproject.toml").read_text(encoding="utf-8"))[1]
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        dois = re.findall(r'value: "(10\.5281/zenodo\.\d+)"', cff)
        self.assertEqual(len(dois), 2)
        for name in LANGS.values():
            text = _read(name)
            self.assertIn(f"`{prov['chain_hash']}`", text, name)
            self.assertIn(f"({prov['n_files']} files)", text, name)
            self.assertIn(f"tests-{f['tests']}_passing", text, name)
            self.assertIn(f"({f['result_blocks']} blocks)", text, name)
            self.assertIn(f"python-{py}%2B", text, name)
            fb = f["total"]["fable-5-1"]
            self.assertIn(
                f"o Fable travou {fb['stopped']} vezes em {fb['runs']}, o Mythos", text, name
            )
            for doi in dois:
                self.assertIn(doi, text, name)

    def test_language_selector_marks_the_current_language(self) -> None:
        """The selector links the other four READMEs and shows the current one in bold."""
        for lang, name in LANGS.items():
            head = next(
                ln for ln in _read(name).splitlines() if SELECTOR["en"] in ln and " · " in ln
            )
            for other, file in LANGS.items():
                if other == lang:
                    self.assertIn(f"**{SELECTOR[other]}**", head, name)
                    self.assertNotIn(f"]({file})", head, name)
                else:
                    self.assertIn(f"[{SELECTOR[other]}]({file})", head, name)

    def test_picture_descriptions_are_the_titles_of_the_pictures(self) -> None:
        """The ``alt`` of banner, cards and chart is the accessible title of the SVG."""
        for lang, name in LANGS.items():
            text = _read(name)
            for kind in ("banner", "cards", "chart"):
                svg = (BRAND / f"{kind}-{lang}-light.svg").read_text(encoding="utf-8")
                title = html.unescape(re.search(r'aria-label="([^"]*)"', svg)[1])
                self.assertNotIn('"', title)
                self.assertIn(f'alt="{title}"', text, f"{name} {kind}")

    def test_parity_with_english(self) -> None:
        """Numbers, link targets and structure equal the English README in each language."""
        n_en, t_en, s_en = _profile(_read(LANGS["en"]))
        for lang, name in LANGS.items():
            if lang == "en":
                continue
            n, t, s = _profile(_read(name))
            self.assertEqual(dict(n_en - n), {}, f"{name}: numbers missing")
            self.assertEqual(dict(n - n_en), {}, f"{name}: numbers added")
            self.assertEqual(dict(t_en - t), {}, f"{name}: link targets missing")
            self.assertEqual(dict(t - t_en), {}, f"{name}: link targets added")
            self.assertEqual(dict(s_en), dict(s), f"{name}: structure differs")

    def test_every_local_file_a_readme_names_exists(self) -> None:
        """Every local image, link or recording a README names exists in the tree."""
        for name in LANGS.values():
            for a, b in TARGET.findall(_read(name)):
                target = (a or b).split("#")[0]
                if not target or re.match(r"[a-z]+:", target):
                    continue
                self.assertTrue(
                    (ROOT / target).exists(), f"{name} names {target}, which is missing"
                )

    def test_no_personal_path_in_the_readmes_or_the_art(self) -> None:
        """No home-folder path in a README or a picture."""
        files = [ROOT / n for n in LANGS.values()] + sorted(BRAND.glob("*.svg"))
        for path in files:
            self.assertNotIn("/Users/", path.read_text(encoding="utf-8"), path.name)


if __name__ == "__main__":
    unittest.main()
