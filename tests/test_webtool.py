from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
WEBTOOL = ROOT / "index.html"
WEBTOOL_ASSETS = ROOT / "webtool" / "assets"
RELEASE = ROOT / "releases" / "arc-community-banner-v3"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class WebtoolTests(unittest.TestCase):
    def test_webtool_declares_existing_favicon(self) -> None:
        html = WEBTOOL.read_text(encoding="utf-8")
        self.assertRegex(
            html,
            r'<link rel="icon" href="data:image/png;base64,[A-Za-z0-9+/=]+">',
        )

    def test_webtool_exposes_avatar_crop_and_profile_controls(self) -> None:
        html = WEBTOOL.read_text(encoding="utf-8")
        required_ids = [
            "avatar-upload",
            "avatar-dropzone",
            "avatar-crop-preview",
            "avatar-zoom",
            "avatar-x",
            "avatar-y",
            "reset-crop",
            "profile-name",
            "profile-handle",
            "profile-bio",
            "tab-profile",
            "tab-header",
            "artwork-clean",
            "artwork-x-header",
            "preview-canvas",
            "download-header",
            "download-preview",
            "chapter-country-primary",
            "chapter-country-secondary",
            "chapter-label",
            "chapter-tabs",
            "add-chapter",
            "remove-chapter",
            "move-chapter-left",
            "move-chapter-right",
            "chapter-person-slots",
            "add-chapter-person",
        ]
        for element_id in required_ids:
            self.assertIn(f'id="{element_id}"', html)

        for preset in ("global", "africa", "apac", "latam"):
            self.assertIn(f'id="chapter-preset-{preset}"', html)
        for removed_id in (
            "profile-country",
            "profile-chapter",
            "profile-location",
            "profile-flag",
        ):
            self.assertNotIn(f'id="{removed_id}"', html)

    def test_webtool_leads_with_the_banner_and_reveals_profile_preview_controls(self) -> None:
        html = WEBTOOL.read_text(encoding="utf-8")

        self.assertIn("<h1>Build your Arc-tist banner</h1>", html)
        self.assertIn('mode: "header"', html)
        self.assertLess(html.index('id="tab-header"'), html.index('id="tab-profile"'))
        self.assertRegex(
            html,
            r'id="tab-header"[^>]*aria-selected="true"[^>]*>Banner</button>',
        )
        self.assertRegex(
            html,
            r'id="tab-profile"[^>]*aria-selected="false"[^>]*>Preview on X</button>',
        )
        self.assertIn(
            '<details class="profile-preview" id="profile-preview-controls">',
            html,
        )
        self.assertIn(
            "Preview only · never included in your downloaded PNG",
            html,
        )

        set_mode = re.search(
            r"function setMode\(mode\) \{(?P<body>.*?)\n    \}",
            html,
            re.S,
        )
        self.assertIsNotNone(set_mode)
        self.assertIn(
            "elements.profilePreview.open = profileSelected;",
            set_mode.group("body"),
        )

    def test_webtool_uses_both_relay_gate_variants_and_separate_export_paths(self) -> None:
        html = WEBTOOL.read_text(encoding="utf-8")
        self.assertIn('clean: "webtool/assets/arc-relay-gate-template-clean.png"', html)
        self.assertIn('xHeader: "webtool/assets/arc-relay-gate-template-x-header.png"', html)
        self.assertIn('const BANNER_SOURCES = Object.freeze({', html)
        self.assertGreaterEqual(html.count('"data:image/png;base64,'), 17)
        self.assertIn('artworkMode: "xHeader"', html)
        self.assertIn("function setArtworkMode", html)
        self.assertIn("const HEADER_WIDTH = 1500", html)
        self.assertIn("const HEADER_HEIGHT = 500", html)
        self.assertIn("const PREVIEW_WIDTH = 1200", html)
        self.assertIn("const PREVIEW_HEIGHT = 738", html)
        self.assertIn("function drawAvatarCover", html)
        self.assertIn("function createHeaderExportCanvas", html)
        self.assertIn("function createProfileExportCanvas", html)
        self.assertIn("function downloadCanvasPng", html)
        self.assertIn("window.__arcProfileLabReady = true", html)

        header_export = re.search(
            r"function createHeaderExportCanvas\(\) \{(?P<body>.*?)\n    \}",
            html,
            re.S,
        )
        self.assertIsNotNone(header_export)
        self.assertNotIn("drawAvatarCover", header_export.group("body"))

    def test_inlined_banner_templates_match_the_installed_assets(self) -> None:
        """The base64 baked into the page must match the template PNGs on disk.

        The tool renders from its inlined copies, so if a template is
        regenerated and only the file on disk is updated, the tool silently
        keeps shipping the stale artwork and its output diverges from the
        submitted banner. That happened once; this test makes it impossible
        to happen quietly again.
        """
        html = WEBTOOL.read_text(encoding="utf-8")
        pairs = {
            "clean": WEBTOOL_ASSETS / "arc-relay-gate-template-clean.png",
            "xHeader": WEBTOOL_ASSETS / "arc-relay-gate-template-x-header.png",
        }
        for key, installed in pairs.items():
            self.assertTrue(installed.is_file(), f"missing asset: {installed}")
            match = re.search(rf'{key}:\s*"data:image/png;base64,([A-Za-z0-9+/=]+)"', html)
            self.assertIsNotNone(match, f"no inlined template for {key}")
            inlined = base64.b64decode(match.group(1))
            self.assertEqual(hashlib.sha256(inlined).hexdigest(),
                             hashlib.sha256(installed.read_bytes()).hexdigest())
            with Image.open(io.BytesIO(inlined)) as banner:
                self.assertEqual(banner.size, (1500, 500))

    def test_webtool_restores_the_global_chapter_compositor(self) -> None:
        html = WEBTOOL.read_text(encoding="utf-8")
        self.assertIn("Global Chapters", html)
        self.assertIn("const COUNTRIES = Object.freeze({", html)
        self.assertIn("const CHAPTER_PRESETS = Object.freeze({", html)
        self.assertIn("const PEOPLE = Object.freeze([", html)
        for index in range(7):
            self.assertIn(f'asset: "assets/people/p{index}.png"', html)
        self.assertIn("const GROUPS = Object.freeze([", html)
        for index in range(4):
            self.assertIn(f'asset: "assets/groups/g{index}.png"', html)
        self.assertGreaterEqual(html.count('source: "data:image/png;base64,'), 15)
        self.assertNotIn("const SCENES = Object.freeze([", html)
        self.assertNotIn('source: "../assets/', html)
        self.assertNotIn('source: "./assets/', html)
        self.assertIn('asset: "assets/skylines/s0.png"', html)
        self.assertIn('id="chapter-ensemble"', html)
        self.assertIn('id="use-chapter-ensemble"', html)
        self.assertIn("function applyChapterPreset", html)
        self.assertIn("function setChapterCountry", html)
        self.assertIn("function addChapter", html)
        self.assertIn("function removeChapter", html)
        self.assertIn("function moveChapter", html)
        self.assertIn("function addChapterPerson", html)
        self.assertIn("function removeChapterPerson", html)
        self.assertIn("function setChapterPerson", html)
        self.assertIn("function setChapterEnsemble", html)
        self.assertIn("function useChapterEnsemble", html)
        self.assertIn("function switchChapterToCustom", html)
        self.assertIn("const MIN_CHAPTERS = 1", html)
        self.assertIn("const MAX_CHAPTERS = 6", html)
        self.assertIn("const MAX_PEOPLE_PER_CHAPTER = 2", html)
        self.assertIn("const FIGURE_MAX_HEIGHT = 250", html)
        self.assertIn("const ARCH_FIT_TOLERANCE = 6.0", html)
        self.assertIn("function archHalfWidth", html)
        self.assertIn("function sampleGroupProfile", html)
        self.assertIn("function fitGroupScale", html)
        self.assertIn("const groupProfiles = new Map()", html)
        self.assertIn("function drawChapterEnsemble", html)
        self.assertIn("function drawChapterComposition", html)
        self.assertIn("function drawRelayInfrastructure", html)
        self.assertIn(
            "const unit = Math.min(280, (HEADER_WIDTH - firstWidth) / state.chapters.length);",
            html,
        )
        self.assertIn("chapters: cloneChapters(CHAPTER_PRESETS.global)", html)

    def test_chapter_preset_clamps_an_active_dynamic_group_before_rendering(self) -> None:
        html = WEBTOOL.read_text(encoding="utf-8")
        preset = re.search(
            r"function applyChapterPreset\(name, announce = true\) \{(?P<body>.*?)\n    \}",
            html,
            re.S,
        )
        self.assertIsNotNone(preset)
        self.assertIn(
            "state.activeChapter = Math.min(state.activeChapter, state.chapters.length - 1);",
            preset.group("body"),
        )


if __name__ == "__main__":
    unittest.main()
