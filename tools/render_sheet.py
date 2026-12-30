#!/usr/bin/env python3
"""Render unified bilingual YAML cubing cheat sheets + cubegen SVGs to printable PDFs."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Flowable, Paragraph
from svglib import fonts as svg_fonts
from svglib.svglib import svg2rlg

ALIGN_MAP = {
    "left": TA_LEFT,
    "center": TA_CENTER,
    "right": TA_RIGHT,
}

PAGE_SIZES = {
    "a4": A4,
    "letter": LETTER,
}


@dataclass(frozen=True)
class Theme:
    """Central visual design tokens; scaled uniformly by density when auto-fitting."""

    accent: str = "#c0392b"
    muted: str = "#5f6368"
    text: str = "#1a1a1a"
    card_fill: str = "#ffffff"
    card_border: str = "#444444"
    subcard_fill: str = "#f4f5f7"
    subcard_border: str = "#c8cdd3"

    # Page chrome (fixed, not scaled)
    margin_top: float = 8.0 * mm
    margin_right: float = 9.0 * mm
    margin_bottom: float = 9.0 * mm
    margin_left: float = 9.0 * mm
    header_size: float = 13.0
    header_sub_size: float = 9.5
    header_gap: float = 2.8 * mm
    footer_size: float = 7.6

    # Scaled spacing & typography (density = 1.0)
    block_gap: float = 2.8 * mm
    card_pad_v: float = 6.0
    card_pad_h: float = 8.2
    subcard_pad_v: float = 4.8
    subcard_pad_h: float = 6.2
    card_gap: float = 4.2
    subcard_gap: float = 3.4
    col_gap: float = 6.0
    bullet_gap: float = 2.2

    stage_title_size: float = 9.4
    stage_hint_size: float = 8.4
    body_size: float = 8.1
    small_size: float = 7.6
    caption_size: float = 7.2

    # Role-based diagram target heights (density = 1.0)
    goal_h: float = 23.0 * mm
    puzzle_h: float = 20.0 * mm
    case_h: float = 18.0 * mm
    step_fig_h: float = 19.0 * mm
    icon_h: float = 15.0 * mm
    strip_h: float = 14.0 * mm
    legend_strip_h: float = 16.5 * mm

    def scaled(self, d: float) -> "Theme":
        f = 1.0 if d >= 1.0 else max(0.88, 1.0 - (1.0 - d) * 0.45)
        s = d
        return Theme(
            accent=self.accent,
            muted=self.muted,
            text=self.text,
            card_fill=self.card_fill,
            card_border=self.card_border,
            subcard_fill=self.subcard_fill,
            subcard_border=self.subcard_border,
            margin_top=self.margin_top,
            margin_right=self.margin_right,
            margin_bottom=self.margin_bottom,
            margin_left=self.margin_left,
            header_size=self.header_size,
            header_sub_size=self.header_sub_size,
            header_gap=self.header_gap,
            footer_size=self.footer_size,
            block_gap=self.block_gap * s,
            card_pad_v=self.card_pad_v * s,
            card_pad_h=self.card_pad_h,
            subcard_pad_v=self.subcard_pad_v * s,
            subcard_pad_h=self.subcard_pad_h,
            card_gap=self.card_gap * s,
            subcard_gap=self.subcard_gap * s,
            col_gap=self.col_gap,
            bullet_gap=self.bullet_gap * s,
            stage_title_size=self.stage_title_size * f,
            stage_hint_size=self.stage_hint_size * f,
            body_size=self.body_size * f,
            small_size=self.small_size * f,
            caption_size=self.caption_size * f,
            goal_h=self.goal_h * s,
            puzzle_h=self.puzzle_h * s,
            case_h=self.case_h * s,
            step_fig_h=self.step_fig_h * s,
            icon_h=self.icon_h * s,
            strip_h=self.strip_h * s,
            legend_strip_h=self.legend_strip_h * s,
        )


def register_fonts() -> str:
    """Register a Unicode/Cyrillic-capable sans-serif font family."""
    candidates = [
        (
            "SheetSans",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf",
        ),
        (
            "SheetSans",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
        ),
    ]
    for family, reg, bold, italic, bold_italic in candidates:
        if all(os.path.exists(p) for p in (reg, bold, italic, bold_italic)):
            pdfmetrics.registerFont(TTFont(family, reg))
            pdfmetrics.registerFont(TTFont(f"{family}-Bold", bold))
            pdfmetrics.registerFont(TTFont(f"{family}-Italic", italic))
            pdfmetrics.registerFont(TTFont(f"{family}-BoldItalic", bold_italic))
            for alias in ("Liberation Sans", "DejaVu Sans", "Arial", "Helvetica", "Sans", "sans-serif"):
                svg_fonts.register_font(alias, reg, weight="normal", rlgFontName="SvgSans")
                svg_fonts.register_font(alias, bold, weight="bold", rlgFontName="SvgSans-Bold")
                svg_fonts.register_font(alias, italic, style="italic", rlgFontName="SvgSans-Italic")
                svg_fonts.register_font(alias, bold_italic, weight="bold", style="italic", rlgFontName="SvgSans-BoldItalic")
            registerFontFamily(
                family,
                normal=family,
                bold=f"{family}-Bold",
                italic=f"{family}-Italic",
                boldItalic=f"{family}-BoldItalic",
            )
            return family
    return "Helvetica"


def format_inline(text: str, accent: str = "#c0392b", muted: str = "#5f6368") -> str:
    """Convert lightweight inline markup into ReportLab Paragraph XML."""
    s = str(text)
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\{red:([^{}]+)\}", rf'<font color="{accent}">\1</font>', s, flags=re.DOTALL)
    s = re.sub(r"\{muted:([^{}]+)\}", rf'<font color="{muted}">\1</font>', s, flags=re.DOTALL)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s, flags=re.DOTALL)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", s, flags=re.DOTALL)
    s = s.replace("\n", "<br/>")
    return s


def make_style(
    font_family: str,
    size: float,
    color: str = "#1a1a1a",
    align: str = "left",
    bold: bool = False,
    italic: bool = False,
    leading_ratio: float = 1.24,
    left_indent: float = 0.0,
    bullet_indent: float = 0.0,
) -> ParagraphStyle:
    font_name = font_family
    if bold and italic:
        font_name = f"{font_family}-BoldItalic"
    elif bold:
        font_name = f"{font_family}-Bold"
    elif italic:
        font_name = f"{font_family}-Italic"
    return ParagraphStyle(
        name="sheet",
        fontName=font_name,
        fontSize=size,
        leading=size * leading_ratio,
        textColor=colors.HexColor(color),
        alignment=ALIGN_MAP.get(align, TA_LEFT),
        leftIndent=left_indent,
        bulletIndent=bullet_indent,
        spaceBefore=0,
        spaceAfter=0,
    )


# --- i18n Helpers ---


def detect_languages(data: dict[str, Any]) -> list[str]:
    """Detect available language codes from top-level localized fields."""
    if isinstance(data.get("languages"), list) and data["languages"]:
        return [str(x) for x in data["languages"]]
    title = data.get("title")
    if isinstance(title, dict):
        return [str(k) for k in title.keys()]
    return ["en"]


def loc_str(val: Any, lang: str, context: str = "") -> str:
    """Resolve a localized string (either plain string or {lang: str} mapping)."""
    if val is None:
        return ""
    if isinstance(val, str):
        return val
    if isinstance(val, dict):
        if lang in val:
            return str(val[lang])
        raise KeyError(f"Missing translation for lang={lang!r} at {context} (available: {list(val.keys())})")
    return str(val)


def loc_list(val: Any, lang: str, context: str = "") -> list[str]:
    """Resolve a localized list of strings ({lang: [...]} or list of strings/dicts)."""
    if val is None:
        return []
    if isinstance(val, dict):
        if lang in val:
            return [str(x) for x in val[lang]]
        raise KeyError(f"Missing translation list for lang={lang!r} at {context} (available: {list(val.keys())})")
    if isinstance(val, list):
        return [loc_str(item, lang, f"{context}[{i}]") for i, item in enumerate(val)]
    raise TypeError(f"Expected list or localized dict at {context}, got {type(val).__name__}")


# --- Diagram Spec Extraction & cubegen Batch Runner ---


def slugify_alg(alg: str) -> str:
    """Convert a cubing move sequence into a clean, case-insensitive-FS-safe slug."""
    # Remove parentheses / brackets / semicolons; split into move tokens.
    cleaned = re.sub(r"[()\[\];,]", " ", alg)
    tokens = cleaned.split()
    parts: list[str] = []
    for tok in tokens:
        # Handle repetition suffix like x3 or 3
        m = re.fullmatch(r"x?(\d+)", tok, flags=re.IGNORECASE)
        if m:
            parts.append(f"x{m.group(1)}")
            continue
        # Move token: face letter(s) + optional 2 + optional '
        prime = tok.endswith("'")
        core = tok[:-1] if prime else tok
        # Lowercase single-letter face/tip moves (r, l, u, d, f, b) vs rotations (x, y, z)
        if len(core) >= 1 and core[0] in "rludfb":
            face = f"{core[0]}w{core[1:].lower()}"
        else:
            face = core.lower()
        face = re.sub(r"[^a-z0-9]+", "", face)
        if not face:
            continue
        if prime:
            face += "p"
        parts.append(face)
    slug = "alg-" + "-".join(parts) if parts else "alg"
    return slug


def slugify_id(raw: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-")
    return s or "diagram"


class DiagramRegistry:
    """Collects inline diagram/strip specs from YAML and assigns stable, readable slugs."""

    def __init__(self, defaults: str = "") -> None:
        self.defaults = defaults
        # Maps normalized spec string -> assigned slug id
        self.spec_to_id: dict[str, str] = {}
        # Maps slug id -> spec string (preserves insertion order)
        self.id_to_spec: dict[str, str] = {}

    def register(self, spec: str, *, explicit_id: str | None = None, context_slug: str = "diagram", is_strip: bool = False) -> str:
        spec = spec.strip()
        if not spec:
            raise ValueError(f"Empty diagram spec at {context_slug}")

        # Reuse existing slug when the exact same spec was already registered (unless explicit_id requested).
        if spec in self.spec_to_id and explicit_id is None:
            return self.spec_to_id[spec]

        if explicit_id:
            base = slugify_id(explicit_id)
        elif is_strip or ("=" not in spec):
            base = slugify_alg(spec)
        else:
            base = slugify_id(context_slug)

        slug = base
        counter = 2
        while slug in self.id_to_spec and self.id_to_spec[slug] != spec:
            slug = f"{base}-{counter}"
            counter += 1

        self.id_to_spec[slug] = spec
        self.spec_to_id.setdefault(spec, slug)
        return slug

    def collect_from_sheet(self, data: dict[str, Any]) -> None:
        """Walk the sheet YAML and register every figure/strip spec with a readable contextual slug."""
        pages = data["pages"] if "pages" in data else [{"sections": data.get("sections", [])}]
        stage_idx = 0

        for page in pages:
            for sec in page.get("sections", []):
                kind = sec.get("type", "stage")
                if kind == "basics":
                    self._collect_fig_field(sec.get("figure"), "basics-figure")
                    for bi, box in enumerate(sec.get("boxes", []), start=1):
                        self._collect_strip_field(box.get("strip"), f"basics-box{bi}")
                        self._collect_fig_field(box.get("figure"), f"basics-box{bi}")
                elif kind == "legend":
                    self._collect_strip_field(sec.get("strip"), "legend-strip")
                elif kind == "stage":
                    stage_idx += 1
                    prefix = f"stage{stage_idx}"
                    if sec.get("layout") == "compact":
                        self._collect_fig_field(sec.get("figure"), f"{prefix}-figure")
                        self._collect_strip_field(sec.get("strip"), f"{prefix}-strip")
                        continue
                    self._collect_goal(sec.get("goal"), f"{prefix}-goal")
                    for si, item in enumerate(sec.get("side_strip", []), start=1):
                        self._collect_fig_field(item, f"{prefix}-step{si}")
                    for blk in sec.get("body", []):
                        self._collect_inner(blk, prefix)

    def _collect_goal(self, goal: Any, prefix: str) -> None:
        if not goal:
            return
        if isinstance(goal, list):
            for i, g in enumerate(goal, start=1):
                self._collect_fig_field(g, f"{prefix}{i}")
        else:
            self._collect_fig_field(goal, prefix)

    def _collect_inner(self, blk: dict[str, Any], prefix: str) -> None:
        kind = blk.get("type")
        if kind == "case_grid":
            for ci, case in enumerate(blk.get("cases", []), start=1):
                self._collect_fig_field(case.get("figure"), f"{prefix}-case{ci}")
                self._collect_strip_field(case.get("strip"), f"{prefix}-case{ci}-alg")
        elif kind == "pattern_grid":
            for ci, case in enumerate(blk.get("cases", []), start=1):
                self._collect_fig_field(case.get("figure"), f"{prefix}-pat{ci}")
        elif kind == "alg_rows":
            for ri, row in enumerate(blk.get("rows", []), start=1):
                self._collect_fig_field(row.get("figure"), f"{prefix}-row{ri}")
                self._collect_strip_field(row.get("strip"), f"{prefix}-row{ri}-alg")
                for si, st in enumerate(row.get("steps", []), start=1):
                    self._collect_strip_field(st.get("strip"), f"{prefix}-row{ri}-step{si}")
        elif kind == "step_strip":
            for ii, item in enumerate(blk.get("items", []), start=1):
                if isinstance(item, dict) and item.get("box"):
                    box = item["box"]
                    self._collect_strip_field(box.get("strip"), f"{prefix}-alg")
                    self._collect_fig_field(box.get("figure"), f"{prefix}-box{ii}")
                elif isinstance(item, dict) and item.get("card"):
                    self._collect_strip_field(item["card"].get("strip"), f"{prefix}-card{ii}")
                else:
                    self._collect_fig_field(item, f"{prefix}-step{ii}")

    def _collect_fig_field(self, val: Any, context_slug: str) -> str | None:
        if not val:
            return None
        if isinstance(val, str):
            return self.register(val, context_slug=context_slug, is_strip=False)
        if isinstance(val, dict):
            spec = val.get("spec")
            if not spec:
                raise ValueError(f"Figure object at {context_slug} is missing 'spec'")
            return self.register(spec, explicit_id=val.get("id"), context_slug=context_slug, is_strip=False)
        return None

    def _collect_strip_field(self, val: Any, context_slug: str) -> str | None:
        if not val:
            return None
        if isinstance(val, str):
            return self.register(val, context_slug=context_slug, is_strip=True)
        if isinstance(val, dict):
            spec = val.get("spec")
            if not spec:
                raise ValueError(f"Strip object at {context_slug} is missing 'spec'")
            return self.register(spec, explicit_id=val.get("id"), context_slug=context_slug, is_strip=True)
        return None

    def resolve_id(self, val: str | dict[str, Any]) -> str:
        if isinstance(val, str):
            return self.spec_to_id[val.strip()]
        if val.get("id"):
            return slugify_id(val["id"])
        return self.spec_to_id[val["spec"].strip()]

    def prune_unused_svgs(self, diagrams_dir: Path) -> list[Path]:
        """Remove *.svg files in diagrams_dir not produced by the current sheet."""
        if not diagrams_dir.is_dir():
            return []
        expected = {f"{slug}.svg" for slug in self.id_to_spec}
        removed: list[Path] = []
        for svg_path in sorted(diagrams_dir.glob("*.svg")):
            if svg_path.name not in expected:
                svg_path.unlink()
                removed.append(svg_path)
        if removed:
            print(f"Pruned {len(removed)} unused SVG(s) in {diagrams_dir}: {', '.join(p.name for p in removed)}")
        return removed

    def generate_svgs(self, diagrams_dir: Path, cubegen_bin: str, *, prune: bool = True) -> None:
        """Invoke cubegen ONCE to generate all registered SVGs into diagrams_dir."""
        if not self.id_to_spec:
            if prune:
                self.prune_unused_svgs(diagrams_dir)
            return
        diagrams_dir.mkdir(parents=True, exist_ok=True)
        batch_cfg = {
            "output_dir": str(diagrams_dir),
            "formats": ["svg"],
            "defaults": self.defaults,
            "pictures": [{"id": slug, "spec": spec} for slug, spec in self.id_to_spec.items()],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False, encoding="utf-8") as tmp:
            yaml.safe_dump(batch_cfg, tmp, sort_keys=False, allow_unicode=True)
            tmp_path = Path(tmp.name)
        try:
            cmd = [cubegen_bin, "-config", str(tmp_path), "-out", str(diagrams_dir), "-svg"]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0:
                raise RuntimeError(f"cubegen failed ({proc.returncode}):\n{proc.stderr or proc.stdout}")
            if proc.stdout.strip():
                print(proc.stdout.strip())
            if prune:
                self.prune_unused_svgs(diagrams_dir)
        finally:
            tmp_path.unlink(missing_ok=True)


def find_cubegen(cli_path: str | None) -> str:
    """Locate cubegen from --cubegen flag, CUBEGEN env var, or PATH."""
    candidate = cli_path or os.environ.get("CUBEGEN")
    if candidate:
        p = Path(candidate).expanduser()
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
        raise FileNotFoundError(f"cubegen executable not found: {candidate}")
    found = shutil.which("cubegen")
    if found:
        return found
    raise FileNotFoundError(
        "cubegen executable not found in PATH. Install it (e.g. 'make install' in cubing-tools), "
        "set CUBEGEN=/path/to/cubegen, or pass --cubegen."
    )


class SvgCache:
    """Caches parsed SVG natural dimensions to keep auto-fit iterations fast."""

    def __init__(self, diagrams_dir: Path, registry: DiagramRegistry) -> None:
        self.diagrams_dir = diagrams_dir
        self.registry = registry
        self._dims: dict[Path, tuple[float, float]] = {}

    def resolve(self, spec_or_obj: str | dict[str, Any]) -> Path:
        slug = self.registry.resolve_id(spec_or_obj)
        candidate = self.diagrams_dir / f"{slug}.svg"
        if not candidate.exists():
            raise FileNotFoundError(f"SVG diagram not found: {candidate}")
        return candidate

    def resolve_asset(self, rel_or_abs: str) -> Path:
        candidate = Path(rel_or_abs)
        if not candidate.is_absolute():
            candidate = (Path.cwd() / candidate).resolve()
        if not candidate.exists():
            raise FileNotFoundError(f"SVG asset not found: {candidate}")
        return candidate

    def dims(self, path: Path) -> tuple[float, float]:
        if path not in self._dims:
            d = svg2rlg(str(path))
            if d is None:
                raise RuntimeError(f"Failed to parse SVG: {path}")
            self._dims[path] = (float(d.width) or 1.0, float(d.height) or 1.0)
        return self._dims[path]

    def load_scaled(self, path: Path, scale: float) -> Drawing:
        inner = svg2rlg(str(path))
        if inner is None:
            raise RuntimeError(f"Failed to parse SVG: {path}")
        w = (float(inner.width) or 1.0) * scale
        h = (float(inner.height) or 1.0) * scale
        out = Drawing(w, h)
        inner.scale(scale, scale)
        out.add(inner)
        return out


# --- Core Layout Primitives (internal) ---


class EmptyFlowable(Flowable):
    """Zero-height placeholder used to preserve column widths in partial grid rows."""

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        self.height = 0.0
        return (self.width, self.height)

    def draw(self) -> None:
        pass


class StackFlowable(Flowable):
    def __init__(self, children: list[Flowable], gap: float = 3.0) -> None:
        super().__init__()
        self.children = children
        self.gap = gap
        self._heights: list[float] = []

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        self._heights = []
        total_h = 0.0
        for i, child in enumerate(self.children):
            _, h = child.wrap(availWidth, availHeight)
            self._heights.append(h)
            total_h += h + (self.gap if i > 0 else 0.0)
        self.height = total_h
        return (self.width, self.height)

    def draw(self) -> None:
        y = self.height
        for i, child in enumerate(self.children):
            h = self._heights[i]
            y -= h
            child.drawOn(self.canv, 0, y)
            y -= self.gap


class SvgFigureFlowable(Flowable):
    def __init__(
        self,
        svg_cache: SvgCache,
        svg_path: Path,
        font_family: str,
        theme: Theme,
        target_height: float,
        title: str | None = None,
        caption: str | None = None,
        align: str = "center",
        strip_rows: int = 1,
    ) -> None:
        super().__init__()
        self.svg_cache = svg_cache
        self.svg_path = svg_path
        self.target_height = target_height
        self.align = align
        self.strip_rows = max(1, strip_rows)
        self.min_strip_row_h = 10.5 * mm
        self.title_gap = 2.0
        self.caption_gap = 1.8

        self.title_para = (
            Paragraph(
                format_inline(title, accent=theme.accent, muted=theme.muted),
                make_style(font_family, size=theme.small_size, align=align, bold=True),
            )
            if title
            else None
        )
        self.caption_para = (
            Paragraph(
                format_inline(caption, accent=theme.accent, muted=theme.muted),
                make_style(font_family, size=theme.caption_size, align=align),
            )
            if caption
            else None
        )

        self._scale = 1.0
        self._img_w = 0.0
        self._img_h = 0.0
        self._title_h = 0.0
        self._caption_h = 0.0

    def _effective_target_height(self) -> float:
        if self.strip_rows > 1:
            row_h = max(self.min_strip_row_h, self.target_height * 0.86)
            return row_h * self.strip_rows
        return self.target_height

    def natural_width_at_target(self) -> float:
        orig_w, orig_h = self.svg_cache.dims(self.svg_path)
        return orig_w * (self._effective_target_height() / orig_h)

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        self._title_h = 0.0
        if self.title_para is not None:
            _, self._title_h = self.title_para.wrap(availWidth, availHeight)

        self._caption_h = 0.0
        if self.caption_para is not None:
            _, self._caption_h = self.caption_para.wrap(availWidth, availHeight)

        orig_w, orig_h = self.svg_cache.dims(self.svg_path)
        eff_target_h = self._effective_target_height()

        scale_h = eff_target_h / orig_h
        scale_w = availWidth / orig_w
        self._scale = min(scale_h, scale_w)
        self._img_w = orig_w * self._scale
        self._img_h = orig_h * self._scale

        total_h = self._img_h
        if self.title_para is not None:
            total_h += self._title_h + self.title_gap
        if self.caption_para is not None:
            total_h += self._caption_h + self.caption_gap
        self.height = total_h
        return (self.width, self.height)

    def draw(self) -> None:
        y = self.height
        if self.title_para is not None:
            y -= self._title_h
            self.title_para.drawOn(self.canv, 0, y)
            y -= self.title_gap

        y -= self._img_h
        if self.align == "center":
            x = (self.width - self._img_w) / 2.0
        elif self.align == "right":
            x = self.width - self._img_w
        else:
            x = 0.0
        drawing = self.svg_cache.load_scaled(self.svg_path, self._scale)
        renderPDF.draw(drawing, self.canv, x, y)

        if self.caption_para is not None:
            y -= self.caption_gap + self._caption_h
            self.caption_para.drawOn(self.canv, 0, y)


class CardFlowable(Flowable):
    def __init__(
        self,
        children: list[Flowable],
        font_family: str,
        theme: Theme,
        title: str | None = None,
        hint: str | None = None,
        is_subcard: bool = False,
        fill: str | None = None,
        border_color: str | None = None,
        border_width: float | None = None,
        title_color: str | None = None,
    ) -> None:
        super().__init__()
        self.children = children
        self.fill = fill or (theme.subcard_fill if is_subcard else theme.card_fill)
        self.border_color = border_color or (theme.subcard_border if is_subcard else theme.card_border)
        self.border_width = border_width if border_width is not None else (0.65 if is_subcard else 0.85)
        self.radius = 4.0 if is_subcard else 4.5
        self.pad_v = theme.subcard_pad_v if is_subcard else theme.card_pad_v
        self.pad_h = theme.subcard_pad_h if is_subcard else theme.card_pad_h
        self.gap = theme.subcard_gap if is_subcard else theme.card_gap
        self.header_gap = self.gap * 0.85
        self.min_height = 0.0

        t_size = theme.small_size if is_subcard else theme.stage_title_size
        self.title_para = (
            Paragraph(
                format_inline(title, accent=theme.accent, muted=theme.muted),
                make_style(font_family, size=t_size, color=title_color or theme.text, bold=True),
            )
            if title
            else None
        )
        self.hint_para = (
            Paragraph(
                format_inline(hint, accent=theme.accent, muted=theme.muted),
                make_style(font_family, size=theme.stage_hint_size, color=theme.accent, align="right", bold=True),
            )
            if hint
            else None
        )
        self._header_h = 0.0
        self._title_w = 0.0
        self._hint_w = 0.0
        self._child_heights: list[float] = []

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        inner_w = max(1.0, availWidth - 2 * self.pad_h)

        self._header_h = 0.0
        self._title_w = 0.0
        self._hint_w = 0.0
        if self.title_para is not None or self.hint_para is not None:
            th = sh = 0.0
            if self.title_para is not None and self.hint_para is not None:
                t_plain = re.sub(r"<[^>]+>", "", self.title_para.text)
                h_plain = re.sub(r"<[^>]+>", "", self.hint_para.text)
                t_nat = pdfmetrics.stringWidth(t_plain, self.title_para.style.fontName, self.title_para.style.fontSize)
                h_nat = pdfmetrics.stringWidth(h_plain, self.hint_para.style.fontName, self.hint_para.style.fontSize)
                gap_hdr = 8.0
                if t_nat + h_nat + gap_hdr <= inner_w:
                    self._hint_w = h_nat + 2.0
                    self._title_w = inner_w - self._hint_w - gap_hdr
                else:
                    self._title_w = inner_w * 0.58
                    self._hint_w = inner_w * 0.42
                _, th = self.title_para.wrap(self._title_w, availHeight)
                _, sh = self.hint_para.wrap(self._hint_w, availHeight)
            elif self.title_para is not None:
                self._title_w = inner_w
                _, th = self.title_para.wrap(inner_w, availHeight)
            elif self.hint_para is not None:
                self._hint_w = inner_w
                _, sh = self.hint_para.wrap(inner_w, availHeight)
            self._header_h = max(th, sh)

        self._child_heights = []
        body_h = 0.0
        for i, child in enumerate(self.children):
            _, h = child.wrap(inner_w, availHeight)
            self._child_heights.append(h)
            body_h += h + (self.gap if i > 0 else 0.0)

        total_h = 2 * self.pad_v + body_h
        if self._header_h > 0:
            total_h += self._header_h + (self.header_gap if self.children else 0.0)
        self.height = max(total_h, self.min_height)
        return (self.width, self.height)

    def draw(self) -> None:
        c = self.canv
        c.saveState()
        c.setFillColor(colors.HexColor(self.fill))
        c.setStrokeColor(colors.HexColor(self.border_color))
        c.setLineWidth(self.border_width)
        c.roundRect(0, 0, self.width, self.height, self.radius, stroke=1, fill=1)
        c.restoreState()

        inner_w = self.width - 2 * self.pad_h
        y = self.height - self.pad_v

        if self._header_h > 0:
            y -= self._header_h
            if self.title_para is not None and self.hint_para is not None:
                self.title_para.drawOn(c, self.pad_h, y + (self._header_h - self.title_para.height) / 2.0)
                self.hint_para.drawOn(
                    c,
                    self.pad_h + inner_w - self._hint_w,
                    y + (self._header_h - self.hint_para.height) / 2.0,
                )
            elif self.title_para is not None:
                self.title_para.drawOn(c, self.pad_h, y)
            elif self.hint_para is not None:
                self.hint_para.drawOn(c, self.pad_h, y)
            y -= self.header_gap

        for i, child in enumerate(self.children):
            h = self._child_heights[i]
            y -= h
            child.drawOn(c, self.pad_h, y)
            y -= self.gap


class RowFlowable(Flowable):
    def __init__(
        self,
        items: list[Flowable],
        widths: list[float | str] | None = None,
        gap: float = 6.0,
        valign: str = "center",
        equal_height: bool = False,
    ) -> None:
        super().__init__()
        self.items = items
        self.raw_widths = widths
        self.gap = gap
        self.valign = valign
        self.equal_height = equal_height
        self._col_widths: list[float] = []
        self._col_heights: list[float] = []

    def _resolve_widths(self, availWidth: float) -> list[float]:
        n = len(self.items)
        if n == 0:
            return []
        usable = max(1.0, availWidth - self.gap * (n - 1))
        specs = self.raw_widths if self.raw_widths and len(self.raw_widths) == n else [1.0] * n

        fixed_total = 0.0
        weight_total = 0.0
        parsed: list[tuple[str, float]] = []
        for sp in specs:
            if isinstance(sp, str) and (sp.endswith("mm") or sp.endswith("pt")):
                px = float(sp[:-2]) * mm if sp.endswith("mm") else float(sp[:-2])
                fixed_total += px
                parsed.append(("fixed", px))
            else:
                w = float(sp)
                weight_total += w
                parsed.append(("weight", w))

        remaining = max(1.0, usable - fixed_total)
        out: list[float] = []
        for kind, val in parsed:
            if kind == "fixed":
                out.append(val)
            else:
                out.append(remaining * (val / weight_total) if weight_total > 0 else remaining / n)
        return out

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        self._col_widths = self._resolve_widths(availWidth)
        self._col_heights = []

        max_h = 0.0
        for item, cw in zip(self.items, self._col_widths):
            _, h = item.wrap(cw, availHeight)
            self._col_heights.append(h)
            max_h = max(max_h, h)

        if self.equal_height:
            for idx, (item, cw) in enumerate(zip(self.items, self._col_widths)):
                if isinstance(item, CardFlowable):
                    item.min_height = max_h
                    _, h = item.wrap(cw, availHeight)
                    self._col_heights[idx] = h

        self.height = max_h
        return (self.width, self.height)

    def draw(self) -> None:
        x = 0.0
        for item, cw, ch in zip(self.items, self._col_widths, self._col_heights):
            if self.valign == "center":
                y = (self.height - ch) / 2.0
            elif self.valign == "bottom":
                y = 0.0
            else:
                y = self.height - ch
            item.drawOn(self.canv, x, y)
            x += cw + self.gap


# --- Semantic Sheet Builder ---


class SemanticBuilder:
    """Translates high-level semantic YAML sections into Flowables for a given language."""

    def __init__(self, svg_cache: SvgCache, font_family: str, theme: Theme, lang: str) -> None:
        self.svg_cache = svg_cache
        self.font_family = font_family
        self.t = theme
        self.lang = lang

    def _tr(self, val: Any, ctx: str = "") -> str:
        return loc_str(val, self.lang, ctx)

    def _tr_list(self, val: Any, ctx: str = "") -> list[str]:
        return loc_list(val, self.lang, ctx)

    def _p(self, text: str, *, size: float | None = None, bold: bool = False, align: str = "left", color: str | None = None) -> Paragraph:
        return Paragraph(
            format_inline(text, accent=self.t.accent, muted=self.t.muted),
            make_style(
                self.font_family,
                size=size or self.t.body_size,
                color=color or self.t.text,
                align=align,
                bold=bold,
            ),
        )

    def _bullets(self, items: list[str], *, numbered: bool = False, small: bool = False) -> Flowable:
        size = self.t.small_size if small else self.t.body_size
        paras = []
        for idx, item in enumerate(items, start=1):
            marker = f"{idx}." if numbered else "•"
            indent = 10.5 if numbered else 8.5
            style = make_style(self.font_family, size=size, left_indent=indent, bullet_indent=1.0)
            paras.append(Paragraph(format_inline(item, accent=self.t.accent, muted=self.t.muted), style, bulletText=marker))
        return StackFlowable(paras, gap=self.t.bullet_gap)

    def _fig(self, spec: str | dict[str, Any], role: str = "puzzle", align: str = "center") -> SvgFigureFlowable:
        if isinstance(spec, str):
            title, caption = None, None
        else:
            title = self._tr(spec.get("title"), "figure.title") if spec.get("title") else None
            caption = self._tr(spec.get("caption"), "figure.caption") if spec.get("caption") else None
            align = spec.get("align", align)

        heights = {
            "goal": self.t.goal_h,
            "puzzle": self.t.puzzle_h,
            "case": self.t.case_h,
            "step_fig": self.t.step_fig_h,
            "strip": self.t.strip_h,
            "legend": self.t.legend_strip_h,
        }
        strip_rows = 1
        if role in ("strip", "legend"):
            raw_spec = spec if isinstance(spec, str) else str(spec.get("spec", ""))
            strip_rows = max(1, len([part for part in re.split(r"[;\n]", raw_spec) if part.strip()]))
        return SvgFigureFlowable(
            svg_cache=self.svg_cache,
            svg_path=self.svg_cache.resolve(spec),
            font_family=self.font_family,
            theme=self.t,
            target_height=heights.get(role, self.t.puzzle_h),
            title=title,
            caption=caption,
            align=align,
            strip_rows=strip_rows,
        )

    def _icon(self, path_str: str, align: str = "center", height: float | None = None) -> SvgFigureFlowable:
        return SvgFigureFlowable(
            svg_cache=self.svg_cache,
            svg_path=self.svg_cache.resolve_asset(path_str),
            font_family=self.font_family,
            theme=self.t,
            target_height=height if height is not None else self.t.icon_h,
            align=align,
        )

    def _build_goal(self, goal_spec: Any) -> Flowable:
        if isinstance(goal_spec, list):
            return StackFlowable([self._fig(g, role="case") for g in goal_spec], gap=self.t.subcard_gap)
        return self._fig(goal_spec, role="goal")

    def build_section(self, sec: dict[str, Any]) -> Flowable:
        kind = sec.get("type", "stage")
        if kind == "basics":
            return self._build_basics(sec)
        if kind == "legend":
            return self._build_legend(sec)
        if kind == "stage":
            return self._build_stage(sec)
        if kind == "tips":
            return self._build_tips(sec)
        raise ValueError(f"Unknown section type: {kind!r}")

    def _build_basics(self, sec: dict[str, Any]) -> Flowable:
        left_items: list[Flowable] = []
        if sec.get("title"):
            left_items.append(self._p(self._tr(sec["title"], "basics.title"), size=self.t.body_size + 0.5, bold=True))
        if sec.get("bullets"):
            left_items.append(self._bullets(self._tr_list(sec["bullets"], "basics.bullets"), small=True))
        cols: list[Flowable] = [StackFlowable(left_items, gap=self.t.subcard_gap * 0.8)]
        widths: list[float | str] = [1.35]

        if sec.get("figure"):
            cols.append(self._fig(sec["figure"], role="puzzle"))
            widths.append(0.65)

        boxes = sec.get("boxes", [])
        for bi, box in enumerate(boxes):
            box_body: list[Flowable] = []
            if box.get("title"):
                align = "left" if len(boxes) > 1 else "center"
                box_body.append(self._p(self._tr(box["title"], f"basics.boxes[{bi}].title"), size=self.t.small_size, bold=True, align=align))
            if box.get("strip"):
                box_body.append(self._fig(box["strip"], role="strip", align="center"))
            elif box.get("figure"):
                box_body.append(self._fig(box["figure"], role="puzzle", align="center"))
            if box.get("caption"):
                align = "left" if len(boxes) > 1 else "center"
                box_body.append(self._p(self._tr(box["caption"], f"basics.boxes[{bi}].caption"), size=self.t.caption_size, align=align))
            cols.append(CardFlowable(box_body, self.font_family, self.t, is_subcard=True, fill="#ffffff"))
            widths.append(1.15 if len(boxes) > 1 else 1.85)

        return CardFlowable(
            [RowFlowable(cols, widths=widths, gap=self.t.col_gap, valign="center", equal_height=(len(boxes) > 1))],
            self.font_family,
            self.t,
        )

    def _build_tips(self, sec: dict[str, Any]) -> Flowable:
        body: list[Flowable] = []
        if sec.get("title"):
            body.append(self._p(self._tr(sec["title"], "tips.title"), size=self.t.body_size + 0.2, bold=True, color=self.t.accent))
        if sec.get("items"):
            body.append(self._bullets(self._tr_list(sec["items"], "tips.items"), small=True))
        return CardFlowable(body, self.font_family, self.t, border_color=self.t.accent, border_width=0.95)

    def _build_legend(self, sec: dict[str, Any]) -> Flowable:
        title_str = self._tr(sec["title"], "legend.title") if sec.get("title") else None
        hint_str = self._tr(sec["hint"], "legend.hint") if sec.get("hint") else None
        body: list[Flowable] = []
        if sec.get("strip"):
            body.append(self._fig(sec["strip"], role="legend", align="center"))
        if sec.get("note"):
            body.append(self._p(self._tr(sec["note"], "legend.note"), size=self.t.small_size, align="center"))
        return CardFlowable(body, self.font_family, self.t, title=title_str, hint=hint_str)

    def _build_stage(self, sec: dict[str, Any]) -> Flowable:
        title_str = self._tr(sec["title"], "stage.title") if sec.get("title") else None
        hint_str = self._tr(sec["hint"], "stage.hint") if sec.get("hint") else None

        if sec.get("layout") == "compact":
            cols: list[Flowable] = []
            widths: list[float | str] = []
            if sec.get("figure"):
                cols.append(self._fig(sec["figure"], role="case"))
                widths.append("25mm")
            mid: list[Flowable] = []
            if title_str:
                mid.append(self._p(title_str, size=self.t.stage_title_size, bold=True))
            if sec.get("text"):
                mid.append(self._p(self._tr(sec["text"], "stage.text")))
            cols.append(StackFlowable(mid, gap=self.t.subcard_gap * 0.8))
            widths.append(1.0)
            if sec.get("strip"):
                strip_fig = self._fig(sec["strip"], role="strip", align="right")
                cols.append(strip_fig)
                widths.append(f"{min(62.0, strip_fig.natural_width_at_target() / mm + 2):.1f}mm")
            return CardFlowable(
                [RowFlowable(cols, widths=widths, gap=self.t.col_gap, valign="center")],
                self.font_family,
                self.t,
            )

        body: list[Flowable] = []
        if sec.get("intro"):
            body.append(self._p(self._tr(sec["intro"], "stage.intro")))
        if sec.get("numbered_intro"):
            body.append(self._bullets(self._tr_list(sec["numbered_intro"], "stage.numbered_intro"), numbered=True))

        if sec.get("bullets") and sec.get("side_strip"):
            left = self._bullets(self._tr_list(sec["bullets"], "stage.bullets"))
            right = self._build_step_strip({"items": sec["side_strip"], "boxed": True})
            body.append(RowFlowable([left, right], widths=[1.25, 1.1], gap=self.t.col_gap, valign="center"))
        elif sec.get("goal") and sec.get("bullets") and sec.get("body"):
            goal_col = self._build_goal(sec["goal"])
            bul_col = self._bullets(self._tr_list(sec["bullets"], "stage.bullets"))
            body.append(RowFlowable([goal_col, bul_col], widths=["29mm", 1.0], gap=self.t.col_gap, valign="center"))
            for blk in sec.get("body", []):
                body.append(self._build_inner(blk))
        elif sec.get("goal") and sec.get("body"):
            goal_col = self._build_goal(sec["goal"])
            inner_list = [self._build_inner(blk) for blk in sec["body"]]
            right_col = inner_list[0] if len(inner_list) == 1 else StackFlowable(inner_list, gap=self.t.subcard_gap)
            body.append(RowFlowable([goal_col, right_col], widths=["29mm", 1.0], gap=self.t.col_gap, valign="center"))
        else:
            if sec.get("bullets"):
                body.append(self._bullets(self._tr_list(sec["bullets"], "stage.bullets")))
            for blk in sec.get("body", []):
                body.append(self._build_inner(blk))

        return CardFlowable(body, self.font_family, self.t, title=title_str, hint=hint_str)

    def _build_inner(self, blk: dict[str, Any]) -> Flowable:
        kind = blk.get("type")
        if kind == "case_grid":
            return self._build_case_grid(blk)
        if kind == "pattern_grid":
            return self._build_pattern_grid(blk)
        if kind == "alg_rows":
            return self._build_alg_rows(blk)
        if kind == "step_strip":
            return self._build_step_strip(blk)
        if kind == "bullets":
            return self._bullets(self._tr_list(blk["items"], "bullets.items"), numbered=bool(blk.get("numbered", False)))
        if kind == "text":
            return self._p(self._tr(blk["text"], "text"))
        raise ValueError(f"Unknown inner block type: {kind!r}")

    def _build_case_grid(self, blk: dict[str, Any]) -> Flowable:
        strip_pos = blk.get("strip_position", "below")
        cards: list[Flowable] = []
        for ci, case in enumerate(blk["cases"]):
            c_body: list[Flowable] = []
            fig = self._fig(case["figure"], role="case") if case.get("figure") else None
            strip = self._fig(case["strip"], role="strip") if case.get("strip") else None
            txt = self._p(self._tr(case["text"], f"case_grid[{ci}].text"), size=self.t.small_size) if case.get("text") else None

            if strip_pos == "beside":
                top_items = [x for x in (fig, strip) if x is not None]
                if top_items:
                    c_body.append(RowFlowable(top_items, widths=[1.1, 0.9] if len(top_items) == 2 else None, gap=self.t.col_gap * 0.7, valign="center"))
                if txt is not None:
                    c_body.append(txt)
            elif strip_pos == "left":
                row_items: list[Flowable] = []
                row_widths: list[float | str] = []
                if strip is not None:
                    row_items.append(strip)
                    row_widths.append(f"{min(22.0, strip.natural_width_at_target() / mm + 1):.1f}mm")
                if fig is not None:
                    row_items.append(fig)
                    row_widths.append("18mm")
                if txt is not None:
                    row_items.append(txt)
                    row_widths.append(1.0)
                c_body.append(RowFlowable(row_items, widths=row_widths, gap=self.t.col_gap * 0.7, valign="center"))
            elif len(blk["cases"]) <= 2 and fig is not None and strip is not None:
                # Wide 2-column cards: place figure on left and stack text + strip on right.
                strip.align = "left"
                right_col = StackFlowable([x for x in (txt, strip) if x is not None], gap=self.t.subcard_gap)
                c_body.append(RowFlowable([fig, right_col], widths=["21mm", 1.0], gap=self.t.col_gap * 0.75, valign="center"))
            else:
                top_items = [x for x in (fig, txt) if x is not None]
                if len(top_items) == 2:
                    c_body.append(RowFlowable(top_items, widths=[1.0, 1.05], gap=self.t.col_gap * 0.7, valign="center"))
                elif len(top_items) == 1:
                    c_body.append(top_items[0])
                if strip is not None:
                    c_body.append(strip)

            cards.append(CardFlowable(c_body, self.font_family, self.t, is_subcard=True))

        return RowFlowable(cards, gap=self.t.col_gap * 0.85, valign="top", equal_height=True)

    def _build_pattern_grid(self, blk: dict[str, Any]) -> Flowable:
        cols = max(1, int(blk.get("columns", 2)))
        cases = blk.get("cases", [])
        rows_out: list[Flowable] = []
        for start in range(0, len(cases), cols):
            chunk = cases[start : start + cols]
            row_cards: list[Flowable] = []
            for offset, case in enumerate(chunk):
                ci = start + offset
                has_icon = bool(case.get("icon"))
                fig_role = "case" if has_icon else "puzzle"
                fig_w = "20mm" if has_icon else "24mm"
                fig = self._fig(case["figure"], role=fig_role) if case.get("figure") else None
                right_items: list[Flowable] = []
                title_p = (
                    self._p(
                        self._tr(case["title"], f"pattern_grid[{ci}].title"),
                        size=self.t.body_size + 0.3,
                        bold=True,
                        color=self.t.accent,
                    )
                    if case.get("title")
                    else None
                )
                if has_icon:
                    icon_h = 11.5 * mm * (self.t.icon_h / (15.0 * mm))
                    icon_fig = self._icon(str(case["icon"]), align="right", height=icon_h)
                    if title_p is not None:
                        right_items.append(
                            RowFlowable([title_p, icon_fig], widths=[1.0, "14.5mm"], gap=self.t.col_gap * 0.5, valign="center")
                        )
                    else:
                        right_items.append(icon_fig)
                elif title_p is not None:
                    right_items.append(title_p)
                if case.get("alg"):
                    right_items.append(
                        Paragraph(
                            format_inline(str(case["alg"]), accent=self.t.accent, muted=self.t.muted),
                            make_style(
                                self.font_family,
                                size=self.t.body_size + 0.4,
                                color=self.t.text,
                                bold=True,
                                leading_ratio=1.3,
                            ),
                        )
                    )
                if case.get("text"):
                    right_items.append(
                        self._p(
                            self._tr(case["text"], f"pattern_grid[{ci}].text"),
                            size=self.t.caption_size,
                            color=self.t.text,
                        )
                    )
                if case.get("note"):
                    right_items.append(
                        self._p(
                            self._tr(case["note"], f"pattern_grid[{ci}].note"),
                            size=self.t.caption_size,
                            color=self.t.muted,
                        )
                    )
                right_col = StackFlowable(right_items, gap=self.t.bullet_gap)
                if fig is not None:
                    content = RowFlowable([fig, right_col], widths=[fig_w, 1.0], gap=self.t.col_gap * 0.8, valign="center")
                    row_cards.append(CardFlowable([content], self.font_family, self.t, is_subcard=True))
                else:
                    row_cards.append(CardFlowable([right_col], self.font_family, self.t, is_subcard=True))
            while len(row_cards) < cols:
                row_cards.append(EmptyFlowable())
            rows_out.append(RowFlowable(row_cards, gap=self.t.col_gap * 0.85, valign="top", equal_height=True))
        return StackFlowable(rows_out, gap=self.t.subcard_gap)

    def _build_alg_rows(self, blk: dict[str, Any]) -> Flowable:
        default_side = blk.get("strip_side", "left")
        rows_out: list[Flowable] = []

        max_strip_w_mm = 0.0
        for row in blk["rows"]:
            for sp in [row.get("strip")] + [st.get("strip") for st in row.get("steps", [])]:
                if sp:
                    f = self._fig(sp, role="strip")
                    max_strip_w_mm = max(max_strip_w_mm, f.natural_width_at_target() / mm)
        shared_left_strip_mm = min(80.0, max(26.0, max_strip_w_mm + 2.0))

        for ri, row in enumerate(blk["rows"]):
            strip_side = row.get("strip_side", default_side)
            content_items: list[Flowable] = []

            if row.get("intro"):
                content_items.append(self._p(self._tr(row["intro"], f"alg_rows[{ri}].intro"), size=self.t.small_size))

            if row.get("strip") and not row.get("steps"):
                strip_fig = self._fig(row["strip"], role="strip", align="left" if strip_side == "left" else "right")
                raw_txt = row.get("text") if row.get("text") is not None else row.get("note", "")
                text_p = self._p(self._tr(raw_txt, f"alg_rows[{ri}].text"), size=self.t.small_size)
                if strip_side == "right":
                    max_sw = 78.0 if row.get("icon") else 106.0
                    sw = min(max_sw, strip_fig.natural_width_at_target() / mm + 2.0)
                    content_items.append(
                        RowFlowable([text_p, strip_fig], widths=[1.0, f"{sw:.1f}mm"], gap=self.t.col_gap, valign="center")
                    )
                else:
                    sw = shared_left_strip_mm if not row.get("intro") else min(95.0, strip_fig.natural_width_at_target() / mm + 2.0)
                    content_items.append(
                        RowFlowable([strip_fig, text_p], widths=[f"{sw:.1f}mm", 1.0], gap=self.t.col_gap, valign="center")
                    )
            elif not row.get("steps") and (row.get("title") or row.get("alg")):
                parts: list[Flowable] = []
                if row.get("title"):
                    parts.append(
                        self._p(
                            self._tr(row["title"], f"alg_rows[{ri}].title"),
                            size=self.t.body_size + 0.3,
                            bold=True,
                            color=self.t.accent,
                        )
                    )
                if row.get("alg"):
                    parts.append(
                        Paragraph(
                            format_inline(self._tr(row["alg"], f"alg_rows[{ri}].alg"), accent=self.t.accent, muted=self.t.muted),
                            make_style(
                                self.font_family,
                                size=self.t.body_size + 1.1,
                                color=self.t.text,
                                bold=True,
                                leading_ratio=1.25,
                            ),
                        )
                    )
                if row.get("text") is not None:
                    parts.append(self._p(self._tr(row["text"], f"alg_rows[{ri}].text"), size=self.t.small_size))
                if row.get("note") is not None:
                    parts.append(
                        self._p(
                            self._tr(row["note"], f"alg_rows[{ri}].note"),
                            size=self.t.caption_size,
                            color=self.t.muted,
                        )
                    )
                content_items.append(StackFlowable(parts, gap=self.t.bullet_gap))
            elif (row.get("text") is not None or row.get("note") is not None) and not row.get("steps"):
                raw_txt = row.get("text") if row.get("text") is not None else row.get("note", "")
                content_items.append(self._p(self._tr(raw_txt, f"alg_rows[{ri}].text"), size=self.t.small_size))

            if row.get("steps"):
                step_strip_mm = 0.0
                for st in row["steps"]:
                    if st.get("strip"):
                        step_strip_mm = max(step_strip_mm, self._fig(st["strip"], role="strip").natural_width_at_target() / mm)
                step_strip_mm = min(82.0, max(28.0, step_strip_mm + 2.0))
                for si, st in enumerate(row["steps"]):
                    sf = self._fig(st["strip"], role="strip", align="left")
                    tp = self._p(self._tr(st["text"], f"alg_rows[{ri}].steps[{si}].text"), size=self.t.small_size)
                    content_items.append(
                        RowFlowable([sf, tp], widths=[f"{step_strip_mm:.1f}mm", 1.0], gap=self.t.col_gap, valign="center")
                    )

            if row.get("after"):
                content_items.append(self._p(self._tr(row["after"], f"alg_rows[{ri}].after"), size=self.t.small_size))

            stack = content_items[0] if len(content_items) == 1 else StackFlowable(content_items, gap=self.t.subcard_gap)

            if row.get("icon"):
                left_cols: list[Flowable] = []
                left_widths: list[float | str] = []
                if row.get("figure"):
                    left_cols.append(self._fig(row["figure"], role="case"))
                    left_widths.append("21mm")
                left_cols.append(self._icon(str(row["icon"])))
                left_widths.append("17mm")
                left_cols.append(stack)
                left_widths.append(1.0)
                inner: list[Flowable] = [RowFlowable(left_cols, widths=left_widths, gap=self.t.col_gap * 0.85, valign="center")]
            elif row.get("figure"):
                fig = self._fig(row["figure"], role="case")
                inner = [RowFlowable([fig, stack], widths=["23mm", 1.0], gap=self.t.col_gap, valign="center")]
            else:
                inner = [stack]

            rows_out.append(CardFlowable(inner, self.font_family, self.t, is_subcard=True))

        return StackFlowable(rows_out, gap=self.t.subcard_gap)

    def _build_step_strip(self, blk: dict[str, Any]) -> Flowable:
        items_out: list[Flowable] = []
        widths: list[float | str] = []
        boxed_outer = bool(blk.get("boxed", False))

        for ii, item in enumerate(blk["items"]):
            if isinstance(item, dict) and item.get("box"):
                box = item["box"]
                b_items: list[Flowable] = []
                if box.get("title"):
                    b_items.append(self._p(self._tr(box["title"], f"step_strip[{ii}].box.title"), size=self.t.small_size, bold=True, align="center"))
                if box.get("strip"):
                    b_items.append(self._fig(box["strip"], role="strip", align="center"))
                if box.get("caption"):
                    b_items.append(self._p(self._tr(box["caption"], f"step_strip[{ii}].box.caption"), size=self.t.caption_size, align="center"))
                items_out.append(CardFlowable(b_items, self.font_family, self.t, is_subcard=True, fill="#ffffff"))
                widths.append(2.8)
            elif isinstance(item, dict) and item.get("card"):
                card = item["card"]
                lbl = self._p(self._tr(card["text"], f"step_strip[{ii}].card.text"), size=self.t.small_size)
                sf = self._fig(card["strip"], role="strip", align="right")
                sw = min(56.0, sf.natural_width_at_target() / mm + 2.0)
                row = RowFlowable([lbl, sf], widths=[1.0, f"{sw:.1f}mm"], gap=self.t.col_gap * 0.7, valign="center")
                items_out.append(CardFlowable([row], self.font_family, self.t, is_subcard=True))
                widths.append(1.4 if sw > 30 else 0.9)
            else:
                fig = self._fig(item, role="step_fig")
                items_out.append(fig)
                widths.append(1.0)

        row = RowFlowable(
            items_out,
            widths=widths,
            gap=self.t.col_gap * 0.85,
            valign="bottom" if boxed_outer else "center",
            equal_height=(not boxed_outer),
        )
        if boxed_outer:
            return CardFlowable([row], self.font_family, self.t, is_subcard=True)
        return row


# --- Page Layout & Auto-Fit Engine ---


def measure_page(
    sections: list[dict[str, Any]],
    svg_cache: SvgCache,
    font_family: str,
    theme: Theme,
    lang: str,
    avail_w: float,
) -> tuple[list[Flowable], list[float], float]:
    builder = SemanticBuilder(svg_cache, font_family, theme, lang)
    flowables = [builder.build_section(s) for s in sections]
    heights: list[float] = []
    total = 0.0
    for i, fl in enumerate(flowables):
        _, h = fl.wrap(avail_w, 10000.0)
        heights.append(h)
        total += h + (theme.block_gap if i > 0 else 0.0)
    return flowables, heights, total


def fit_page(
    sections: list[dict[str, Any]],
    svg_cache: SvgCache,
    font_family: str,
    base_theme: Theme,
    lang: str,
    avail_w: float,
    avail_h: float,
    auto_fit: bool = True,
) -> tuple[list[Flowable], list[float], float, float, bool]:
    fls, hs, total = measure_page(sections, svg_cache, font_family, base_theme, lang, avail_w)
    if not auto_fit:
        return fls, hs, base_theme.block_gap, 1.0, (total <= avail_h)

    if total <= avail_h:
        n_gaps = max(1, len(fls) - 1)
        spare = avail_h - total
        extra_gap = min(base_theme.block_gap * 0.55, spare / n_gaps) if len(fls) > 1 else 0.0
        return fls, hs, base_theme.block_gap + extra_gap, 1.0, True

    lo, hi = 0.76, 1.0
    best: tuple[list[Flowable], list[float], float, float] | None = None
    for _ in range(9):
        mid = (lo + hi) / 2.0
        th = base_theme.scaled(mid)
        m_fls, m_hs, m_total = measure_page(sections, svg_cache, font_family, th, lang, avail_w)
        if m_total <= avail_h:
            best = (m_fls, m_hs, th.block_gap, mid)
            lo = mid
        else:
            hi = mid

    if best is not None:
        return best[0], best[1], best[2], best[3], True

    th = base_theme.scaled(lo)
    m_fls, m_hs, _ = measure_page(sections, svg_cache, font_family, th, lang, avail_w)
    return m_fls, m_hs, th.block_gap, lo, False


def render_language_pdf(
    data: dict[str, Any],
    svg_cache: SvgCache,
    font_family: str,
    lang: str,
    out_pdf: Path,
    strict: bool = False,
) -> bool:
    page_w, page_h = PAGE_SIZES.get(str(data.get("page_size", "a4")).lower(), A4)
    theme = Theme()

    title = loc_str(data.get("title", ""), lang, "title")
    footer = loc_str(data.get("footer", ""), lang, "footer")
    auto_fit = bool(data.get("auto_fit", True))

    if "pages" in data:
        pages = data["pages"]
    else:
        pages = [{"subtitle": data.get("subtitle"), "sections": data.get("sections", [])}]

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(out_pdf), pagesize=(page_w, page_h))
    c.setTitle(title)
    if data.get("author"):
        c.setAuthor(loc_str(data["author"], lang, "author"))

    avail_w = page_w - theme.margin_left - theme.margin_right
    had_overflow = False

    for page_idx, page in enumerate(pages, start=1):
        subtitle = loc_str(page["subtitle"], lang, f"pages[{page_idx-1}].subtitle") if page.get("subtitle") else None
        sections = page.get("sections", [])

        y_top = page_h - theme.margin_top
        header_h = 0.0
        if title or subtitle:
            t_para = Paragraph(
                format_inline(title, accent=theme.accent),
                make_style(font_family, size=theme.header_size, bold=True, leading_ratio=1.15),
            ) if title else None
            s_para = Paragraph(
                format_inline(subtitle, accent=theme.accent),
                make_style(font_family, size=theme.header_sub_size, color=theme.accent, align="right", bold=True, leading_ratio=1.15),
            ) if subtitle else None

            th = sh = 0.0
            if t_para and s_para:
                t_plain = re.sub(r"<[^>]+>", "", t_para.text)
                s_plain = re.sub(r"<[^>]+>", "", s_para.text)
                t_nat = pdfmetrics.stringWidth(t_plain, t_para.style.fontName, t_para.style.fontSize)
                s_nat = pdfmetrics.stringWidth(s_plain, s_para.style.fontName, s_para.style.fontSize)
                gap_hdr = 10.0
                if t_nat + s_nat + gap_hdr <= avail_w:
                    sw = s_nat + 2.0
                    tw = avail_w - sw - gap_hdr
                else:
                    tw = avail_w * 0.62
                    sw = avail_w * 0.38
                _, th = t_para.wrap(tw, 100)
                _, sh = s_para.wrap(sw, 100)
                header_h = max(th, sh)
                t_para.drawOn(c, theme.margin_left, y_top - header_h + (header_h - th) / 2.0)
                s_para.drawOn(c, theme.margin_left + avail_w - sw, y_top - header_h + (header_h - sh) / 2.0)
            elif t_para:
                _, th = t_para.wrap(avail_w, 100)
                header_h = th
                t_para.drawOn(c, theme.margin_left, y_top - header_h)
            y_top -= header_h + theme.header_gap

        y_bottom = theme.margin_bottom
        avail_h = y_top - y_bottom

        fls, hs, block_gap, density, fits = fit_page(
            sections, svg_cache, font_family, theme, lang, avail_w, avail_h, auto_fit=auto_fit
        )
        if not fits:
            had_overflow = True
            total_h = sum(hs) + block_gap * max(0, len(fls) - 1)
            print(
                f"WARNING: {out_pdf} page {page_idx} overflowed by {(total_h - avail_h) / mm:.1f}mm (min density={density:.2f})",
                file=sys.stderr,
            )

        y = y_top
        anchor_bottom = (
            len(fls) >= 2
            and sections[-1].get("anchor") == "bottom"
            and fits
        )
        if anchor_bottom:
            for i in range(len(fls) - 1):
                y -= hs[i]
                fls[i].drawOn(c, theme.margin_left, y)
                if i + 1 < len(fls) - 1:
                    y -= block_gap
            y_legend = y_bottom if y >= y_bottom + hs[-1] + block_gap else y - block_gap - hs[-1]
            fls[-1].drawOn(c, theme.margin_left, y_legend)
        else:
            for i, (fl, h) in enumerate(zip(fls, hs)):
                y -= h
                fl.drawOn(c, theme.margin_left, y)
                if i + 1 < len(fls):
                    y -= block_gap

        if footer:
            c.saveState()
            c.setFont(f"{font_family}-Italic" if font_family != "Helvetica" else "Helvetica-Oblique", theme.footer_size)
            c.setFillColor(colors.HexColor("#777777"))
            c.drawString(theme.margin_left, 4.5 * mm, footer)
            c.restoreState()

        c.showPage()
        if density < 0.995:
            print(f"  [{lang}] page {page_idx}: auto-fit density={density:.2f}")

    c.save()
    print(f"Rendered {out_pdf} ({len(pages)} page{'s' if len(pages) != 1 else ''})")
    return not (strict and had_overflow)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render unified bilingual YAML cubing cheat sheet to PDF(s).")
    parser.add_argument("input", type=Path, help="Input unified YAML cheat sheet file")
    parser.add_argument("--lang", default=None, help="Language code to render (e.g. en, ru). Omit to render all languages.")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output PDF path (when rendering a single language)")
    parser.add_argument(
        "--out-pattern",
        default="{lang}/pdf/{slug}.pdf",
        help="Output path pattern when rendering multiple languages (supports {lang} and {slug})",
    )
    parser.add_argument("--diagrams-dir", type=Path, default=None, help="Directory for persistent generated SVGs")
    parser.add_argument("--cubegen", default=None, help="Path to cubegen binary (defaults to $CUBEGEN or PATH)")
    parser.add_argument("--skip-diagrams", action="store_true", help="Skip calling cubegen (reuse existing SVGs)")
    parser.add_argument("--no-prune", action="store_true", help="Do not delete unused *.svg files in diagrams_dir")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any page overflows")
    args = parser.parse_args()

    try:
        if not args.input.is_file():
            raise FileNotFoundError(f"sheet YAML not found: {args.input}")
        data = yaml.safe_load(args.input.read_text(encoding="utf-8"))
        slug = args.input.stem

        if args.diagrams_dir is not None:
            diagrams_dir = args.diagrams_dir
        elif data.get("diagrams_dir"):
            diagrams_dir = Path(data["diagrams_dir"])
        else:
            diagrams_dir = Path("assets/diagrams") / slug
        if not diagrams_dir.is_absolute():
            diagrams_dir = (Path.cwd() / diagrams_dir).resolve()

        # 1. Extract all unique diagram/strip specs and invoke cubegen ONCE.
        registry = DiagramRegistry(defaults=str(data.get("defaults", "")))
        registry.collect_from_sheet(data)
        if not args.skip_diagrams:
            cubegen_bin = find_cubegen(args.cubegen)
            registry.generate_svgs(diagrams_dir, cubegen_bin, prune=not args.no_prune)

        # 2. Render requested language(s) sharing the parsed SVG cache.
        font_family = register_fonts()
        svg_cache = SvgCache(diagrams_dir, registry)

        langs = [args.lang] if args.lang else detect_languages(data)
        if args.output is not None and len(langs) > 1:
            parser.error("-o/--output can only be used with a single --lang; use --out-pattern for multiple languages")

        ok = True
        for lang in langs:
            out_pdf = args.output if args.output is not None else Path(args.out_pattern.format(lang=lang, slug=slug))
            if not render_language_pdf(data, svg_cache, font_family, lang, out_pdf, strict=args.strict):
                ok = False

        return 0 if ok else 1
    except (FileNotFoundError, KeyError, ValueError, RuntimeError, yaml.YAMLError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
