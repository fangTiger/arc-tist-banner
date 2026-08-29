import tempfile
import unittest
from unittest import mock
from pathlib import Path

import build_banner
from build_banner import CHAPTERS, SKY, build_svg, catenary_arch, crescent


ROOT = Path(__file__).resolve().parents[1]


class RefinedOriginalBannerTests(unittest.TestCase):
    def test_renderer_does_not_silently_keep_a_stale_png(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(
            build_banner, "OUT", Path(tmp)
        ), mock.patch("build_banner.subprocess.run") as run:
            build_banner.render_svg("<svg/>", "preview")

        self.assertTrue(run.call_args.kwargs["check"])

    def test_refined_mode_unifies_first_arch_without_moving_the_arcade(self) -> None:
        svg = build_svg(CHAPTERS, refined=True)
        refined_path = catenary_arch(190.0, 420.0, 340.0, 286.0)

        self.assertIn(
            f'<path d="{refined_path}" fill="none" stroke="{SKY}" '
            'stroke-width="2.8" opacity="0.95"/>',
            svg,
        )
        self.assertNotIn('stroke-dasharray="11 9"', svg)
        self.assertIn('cx="190.0" cy="134.0" r="15"', svg)
        self.assertIn('cx="520.0"', svg)

    def test_refined_mode_uses_soft_edge_sunlight_without_the_old_ring(self) -> None:
        svg = build_svg(CHAPTERS, refined=True)

        self.assertIn('<radialGradient id="sun-glow"', svg)
        self.assertIn('<stop offset="1" stop-color="#F2B477"/>', svg)
        self.assertIn(
            '<circle cx="1450" cy="118" r="270" fill="url(#sun-glow)"/>',
            svg,
        )
        self.assertNotIn('r="45" fill="none"', svg)

    def test_activated_first_arch_connects_avatar_halo_to_first_node(self) -> None:
        svg = build_svg(CHAPTERS, refined=True, activate_first_arch=True)

        self.assertIn('<radialGradient id="avatar-portal-glow"', svg)
        self.assertIn('<g id="first-arch-activation">', svg)
        self.assertIn('id="avatar-halo"', svg)
        self.assertIn('id="activation-trail"', svg)
        self.assertEqual(svg.count('class="activation-particle"'), 4)
        self.assertIn('id="first-node-pulse"', svg)

    def test_refined_mode_keeps_first_arch_activation_opt_in(self) -> None:
        svg = build_svg(CHAPTERS, refined=True)

        self.assertNotIn('id="first-arch-activation"', svg)
        self.assertNotIn('id="avatar-halo"', svg)

    def test_arc_relay_gate_opens_the_daylight_before_the_right_edge(self) -> None:
        svg = build_svg(
            CHAPTERS,
            refined=True,
            activate_first_arch=True,
            arc_relay_gate=True,
        )

        self.assertIn('<stop offset="0.72" stop-color="#2A5896"/>', svg)
        self.assertIn('<stop offset="0.86" stop-color="#6E98C4"/>', svg)
        self.assertIn('id="day-aware-vignette"', svg)
        self.assertIn(
            '<circle cx="1460" cy="116" r="360" fill="url(#sun-glow)"/>',
            svg,
        )

    def test_arc_relay_gate_balances_celestial_bodies_and_updates_slogan(self) -> None:
        svg = build_svg(CHAPTERS, arc_relay_gate=True)

        self.assertIn(crescent(96, 104, 20), svg)
        self.assertNotIn(crescent(96, 74, 20), svg)
        self.assertIn(
            'ENTER HERE · BUILD EVERYWHERE · ALWAYS ON ARC',
            svg,
        )
        self.assertNotIn('ONE ARCH EACH · ONE ARCADE TOGETHER', svg)

    def test_arc_relay_gate_is_a_clean_standalone_poster(self) -> None:
        svg = build_svg(CHAPTERS, arc_relay_gate=True)

        self.assertIn('id="arc-gate"', svg)
        self.assertNotIn('id="first-arch-activation"', svg)
        self.assertNotIn('id="avatar-halo"', svg)
        self.assertNotIn('id="activation-trail"', svg)

    def test_x_header_halo_implies_arc_relay_gate_and_activation(self) -> None:
        svg = build_svg(CHAPTERS, x_header_halo=True)

        self.assertIn('id="arc-gate"', svg)
        self.assertIn('id="first-arch-activation"', svg)
        self.assertIn('id="avatar-halo"', svg)
        self.assertIn('id="activation-trail"', svg)
        self.assertEqual(svg.count('class="activation-particle"'), 4)
        self.assertIn('id="first-node-pulse"', svg)

    def test_chapter_template_leaves_all_dynamic_chapter_infrastructure_to_browser(self) -> None:
        svg = build_svg(CHAPTERS, arc_relay_gate=True, chapter_template=True)

        self.assertIn('id="arc-gate"', svg)
        self.assertIn('ARC-TIST COMMUNITY', svg)
        self.assertNotIn('data-meaning="community-on-arc-infrastructure"', svg)
        self.assertNotIn(catenary_arch(520.0, 420.0, 280.0, 264.0), svg)
        self.assertNotIn('x1="0" y1="420" x2="1500" y2="420"', svg)
        self.assertNotIn('cx="520.0" cy="156.0" r="15"', svg)
        self.assertNotIn('data:image/png;base64,', svg)
        self.assertNotIn('YOUR CHAPTER', svg)
        for chapter in CHAPTERS:
            self.assertNotIn(chapter["name"], svg)
            self.assertNotIn(chapter["flag"], svg)

    def test_x_header_template_keeps_avatar_activation_layer(self) -> None:
        svg = build_svg(CHAPTERS, x_header_halo=True, chapter_template=True)

        self.assertIn('id="arc-gate"', svg)
        self.assertIn('id="first-arch-activation"', svg)
        self.assertIn('id="avatar-halo"', svg)
        self.assertNotIn('HONG KONG · TOKYO', svg)

    def test_arc_relay_gate_draws_first_gateway_from_an_original_curve(self) -> None:
        """The gateway must be our own catenary, never the official Arc mark.

        The contest binds entries to the Circle Brand Use Policy, and recolouring
        the official icon with a gradient, stroking it, and scaling it into a
        piece of architecture would breach it. This is a compliance regression
        test: it fails if the mark is ever wired back in as artwork.
        """
        svg = build_svg(
            CHAPTERS,
            refined=True,
            activate_first_arch=True,
            arc_relay_gate=True,
        )
        refined_path = catenary_arch(190.0, 420.0, 340.0, 286.0)

        self.assertIn('<g id="arc-gate" data-source="original-catenary">', svg)
        self.assertIn(f'<path d="{refined_path} Z" fill="url(#arc-gate-fill)"', svg)
        # The official mark must not appear as a reusable graphic anywhere.
        self.assertNotIn('arc-gate-shape', svg)
        self.assertNotIn('official-arc-icon', svg)

    def test_arc_relay_gate_turns_links_into_directional_semantic_packets(self) -> None:
        svg = build_svg(
            CHAPTERS,
            refined=True,
            activate_first_arch=True,
            arc_relay_gate=True,
        )

        self.assertIn('data-meaning="community-on-arc-infrastructure"', svg)
        self.assertEqual(svg.count('class="relay-packet"'), 4)
        self.assertEqual(svg.count('class="relay-packet-head"'), 4)

    def test_arc_relay_gate_moves_only_the_logo_away_from_the_sun(self) -> None:
        svg = build_svg(
            CHAPTERS,
            refined=True,
            activate_first_arch=True,
            arc_relay_gate=True,
        )

        self.assertNotIn('brand-quiet-zone', svg)
        self.assertIn('transform="translate(1319.4,38) scale(0.6000)"', svg)

    def test_activated_mode_keeps_arc_relay_gate_opt_in(self) -> None:
        svg = build_svg(CHAPTERS, refined=True, activate_first_arch=True)

        self.assertNotIn('id="arc-gate"', svg)
        self.assertNotIn('class="relay-packet"', svg)


if __name__ == "__main__":
    unittest.main()
