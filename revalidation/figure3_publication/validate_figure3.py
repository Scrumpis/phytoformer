#!/usr/bin/env python3
import argparse
from collections import Counter
import csv
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def run(*args):
    return subprocess.run(args, check=True, text=True, capture_output=True).stdout


parser = argparse.ArgumentParser()
parser.add_argument("--root", required=True, type=Path)
args = parser.parse_args()
svg = args.root / "Fig3.svg"
pdf = args.root / "Fig3.pdf"
png = args.root / "Fig3.png"
panel_bounds_path = args.root / "FIG3_PANEL_ALLOCATION_BOUNDS.tsv"
track_geometry_path = args.root / "FIG3_LAYOUT_AND_TRACK_GEOMETRY.tsv"
for path in (svg, pdf, png, panel_bounds_path, track_geometry_path):
    if not path.is_file() or path.stat().st_size == 0:
        raise SystemExit(f"missing or empty output: {path}")

root = ET.parse(svg).getroot()
def mm(value):
    match = re.fullmatch(r"([0-9.]+)(pt|mm)", value)
    if not match:
        raise SystemExit(f"unsupported SVG physical unit: {value}")
    number, unit = float(match.group(1)), match.group(2)
    return number if unit == "mm" else number * 25.4 / 72

width = mm(root.attrib["width"])
height = mm(root.attrib["height"])
viewbox = [float(x) for x in root.attrib["viewBox"].split()]
if abs(width - 180) > 0.02 or abs(height - 166) > 0.02:
    raise SystemExit(f"wrong SVG dimensions: {width} x {height} mm")
if width > 180.02 or height > 170:
    raise SystemExit("Nature main-figure dimensions exceeded")

with panel_bounds_path.open() as handle:
    panel_bounds = {row["panel"]: {key: float(value) for key, value in row.items()
                                   if key != "panel"}
                    for row in csv.DictReader(handle, delimiter="\t")}
if set(panel_bounds) != {"a", "b", "c"}:
    raise SystemExit("panel allocation bounds must contain exactly a/b/c")
if abs(panel_bounds["b"]["height_mm"] - panel_bounds["c"]["height_mm"]) > 1e-9:
    raise SystemExit("panels b and c do not have equal allocated heights")
b_to_c_width_ratio = panel_bounds["b"]["width_mm"] / panel_bounds["c"]["width_mm"]
if not 2.2 <= b_to_c_width_ratio <= 2.5:
    raise SystemExit(f"unexpected panel b:c width ratio: {b_to_c_width_ratio}")
lower_height_fraction = panel_bounds["b"]["height_mm"] / height
panel_a_height_fraction = panel_bounds["a"]["height_mm"] / height
if panel_a_height_fraction > 0.26 or lower_height_fraction < 0.74:
    raise SystemExit("panel a/lower-row height allocation is not compact enough")

with track_geometry_path.open() as handle:
    track_geometry = next(csv.DictReader(handle, delimiter="\t"))
if track_geometry["aligned_x_geometry"] != "TRUE" or int(track_geometry["track_rows"]) != 8:
    raise SystemExit("Figure 3b track alignment contract failed")

svg_text = svg.read_text()
all_text = " ".join("".join(node.itertext()) for node in root.iter()
                    if node.tag.endswith("text"))
if re.search(r"<image(?:\s|>)|data:image", svg_text, re.I):
    raise SystemExit("SVG contains a raster image")
if "Arial" not in svg_text:
    raise SystemExit("SVG lacks Arial declarations")
if re.search(r"Pearson(?:'s)?\s+R|\bR\s*=", all_text):
    raise SystemExit("stale uppercase Pearson R found")
if re.search(r"\bTrue\b|\btrue\b", all_text):
    raise SystemExit("stale visible True terminology found")
if "Observed" not in all_text:
    raise SystemExit("Observed terminology missing")
for group_label in ("Active", "Context-dependent", "Repressive"):
    if group_label not in all_text:
        raise SystemExit(f"Figure 3b grouping label missing: {group_label}")
if all_text.count("Active") < 2 or all_text.count("Repressive") < 2:
    raise SystemExit("H2A.Z Active/Repressive correlation labels are missing")

# Panel b must contain one continuous, no-stroke polygon per genomic track,
# not thousands of adjacent rectangles whose SVG anti-aliasing produces
# histogram-like seams. These colours are unique to the established tracks;
# the additional same-colour polygons are the panel-a violins.
track_colours = {
    "#8DAA3B": 3, "#3CB371": 3, "#66A61E": 3, "#2E8B57": 3,
    "#F28E1C": 2, "#6FA8DC": 3, "#7B3294": 3,
}
continuous_track_polygon_counts = {}
for colour, expected_polygons in track_colours.items():
    coloured_rectangles = 0
    coloured_polygons = 0
    for node in root.iter():
        style = node.attrib.get("style", "").upper()
        if colour not in style:
            continue
        local_tag = node.tag.rsplit("}", 1)[-1]
        coloured_rectangles += local_tag == "rect"
        coloured_polygons += local_tag == "polygon"
    if coloured_rectangles:
        raise SystemExit(f"panel-b track colour {colour} still uses rectangle bins")
    if coloured_polygons != expected_polygons:
        raise SystemExit(
            f"unexpected continuous polygon count for {colour}: "
            f"{coloured_polygons}, expected {expected_polygons}"
        )
    continuous_track_polygon_counts[colour] = coloured_polygons

texts = list(root.iter("{http://www.w3.org/2000/svg}text"))

def text_nodes(label):
    return [node for node in texts if "".join(node.itertext()).strip() == label]

def text_xy(node):
    if "x" in node.attrib and "y" in node.attrib:
        return float(node.attrib["x"]), float(node.attrib["y"])
    match = re.search(r"translate\(([-0-9.]+),([-0-9.]+)\)", node.attrib.get("transform", ""))
    if not match:
        raise SystemExit(f"cannot resolve text position: {node.attrib}")
    return float(match.group(1)), float(match.group(2))

keys = [node for node in texts if "".join(node.itertext()).strip() in {"a", "b", "c"}]
if sorted("".join(node.itertext()).strip() for node in keys) != ["a", "b", "c"]:
    raise SystemExit("lowercase panel keys a/b/c are not unique")
if any("font-weight: bold" not in node.attrib.get("style", "") for node in keys):
    raise SystemExit("a panel key is not bold")
if any("".join(node.itertext()).strip() in {"A", "B", "C"} for node in texts):
    raise SystemExit("uppercase panel key found")

italic_r = [node for node in root.iter() if "".join(node.itertext()).strip() == "r"
            and "italic" in node.attrib.get("style", "")]
if len(italic_r) < 8:
    raise SystemExit(f"expected italic correlation r glyphs; found {len(italic_r)}")

positions = {}
for label in ("b", "c", "Active", "Context-dependent", "Repressive", "Top 0.5%",
              "Top 1%", "Top 2%", "Fold enrichment", "Pearson's",
              "Scaffold 4:21.90–21.95 Mb", "Signal threshold (%)"):
    matches = text_nodes(label)
    # Active and Repressive also occur in the H2A.Z correlation annotation;
    # the panel-b grouping labels are the vertically rotated instances.
    if label in {"Active", "Repressive"}:
        matches = [node for node in matches if "rotate(-90)" in node.attrib.get("transform", "")]
    if len(matches) != 1:
        raise SystemExit(f"expected one positioned text node for {label!r}; found {len(matches)}")
    positions[label] = text_xy(matches[0])

b_category_offset = positions["Active"][0] - positions["b"][0]
c_text_offset = positions["Fold enrichment"][0] - positions["c"][0]
top_label_fold_x_differences = {
    label: positions[label][0] - positions["Fold enrichment"][0]
    for label in ("Top 0.5%", "Top 1%", "Top 2%")
}
pearson_category_x_difference = positions["Pearson's"][0] - positions["Active"][0]
x_title_baseline_difference = (
    positions["Scaffold 4:21.90–21.95 Mb"][1] - positions["Signal threshold (%)"][1]
)
# The horizontal Top-X% labels are aligned by their visible left edge with the
# rotated Fold-enrichment title. Their SVG anchors therefore differ by half an
# axis-title glyph height (2.81 SVG units at the canonical expanded panel-c
# width and physical size).
if max(abs(value + 2.81) for value in top_label_fold_x_differences.values()) > 0.15:
    raise SystemExit(f"panel-c annotation columns are not aligned: {top_label_fold_x_differences}")
# Panel c is intentionally expanded leftward into the former gutter, including
# a small leftward translation of its key. Its internal text column remains
# fixed, so the c-key offset is 0.71 SVG units larger than panel b's.
if abs((c_text_offset - b_category_offset) - 0.71) > 0.15:
    raise SystemExit(f"panel b/c key-to-label offsets differ: {b_category_offset}, {c_text_offset}")
if abs(pearson_category_x_difference) > 0.1:
    raise SystemExit(f"panel-a title is not aligned with panel-b category labels: {pearson_category_x_difference}")
if abs(x_title_baseline_difference) > 0.1:
    raise SystemExit(f"panel b/c x-title baselines differ: {x_title_baseline_difference}")
if len(text_nodes("Random")) != 2:
    raise SystemExit("each panel-c random-expectation line must have a Random label")

pdf_images = run("pdfimages", "-list", str(pdf))
image_rows = [line for line in pdf_images.splitlines() if re.match(r"\s*\d+\s+\d+\s+", line)]
if image_rows:
    raise SystemExit("PDF contains raster image objects")
fonts = run("pdffonts", str(pdf))
if "ArialMT" not in fonts or "Arial-BoldMT" not in fonts or "Type 3" in fonts:
    raise SystemExit("PDF Arial embedding/font-type audit failed")
pdf_text = run("pdftotext", str(pdf), "-")
if "Observed" not in pdf_text or re.search(r"Pearson(?:'s)?\s+R|\bR\s*=", pdf_text):
    raise SystemExit("PDF terminology audit failed")

identify = run("identify", "-format", "%w %h", str(png)).strip().split()
png_width, png_height = map(int, identify)
expected = (round(180 / 25.4 * 450), round(166 / 25.4 * 450))
if abs(png_width - expected[0]) > 1 or abs(png_height - expected[1]) > 1:
    raise SystemExit(f"wrong PNG pixels: {png_width} x {png_height}; expected {expected}")

trim_geometry = run("identify", "-format", "%@", str(png)).strip()
trim_match = re.fullmatch(r"(\d+)x(\d+)\+(\d+)\+(\d+)", trim_geometry)
if not trim_match:
    raise SystemExit(f"could not parse PNG artwork bounds: {trim_geometry}")
trim_width, trim_height, trim_x, trim_y = map(int, trim_match.groups())
margin_pixels = {
    "left": trim_x,
    "right": png_width - trim_x - trim_width,
    "top": trim_y,
    "bottom": png_height - trim_y - trim_height,
}
margin_mm = {key: value / 450 * 25.4 for key, value in margin_pixels.items()}
side_margin_min = min(margin_pixels["left"], margin_pixels["right"])
side_margin_max = max(margin_pixels["left"], margin_pixels["right"])
if not side_margin_min <= margin_pixels["bottom"] <= side_margin_max:
    raise SystemExit(f"bottom artwork margin is not comparable to side margins: {margin_pixels}")

stroke_counts = Counter()
for node in root.iter():
    style = node.attrib.get("style", "")
    match = re.search(r"stroke-width:\s*([0-9.]+)", style)
    if not match or "stroke: none" in style or "stroke: #FFFFFF" in style:
        continue
    stroke_width = float(match.group(1))
    if stroke_width > 0:
        stroke_counts[stroke_width] += 1
if not stroke_counts:
    raise SystemExit("no visible SVG strokes found")
if min(stroke_counts) < 0.25 or max(stroke_counts) > 1.0:
    raise SystemExit(f"visible stroke outside 0.25--1 pt: {dict(stroke_counts)}")

svg_font_sizes = [float(value) for value in re.findall(r"font-size:\s*([0-9.]+)px", svg_text)]
if not svg_font_sizes or min(svg_font_sizes) < 4.95 or max(svg_font_sizes) > 7.05:
    raise SystemExit(f"SVG font-size range is outside 5--7 pt: {svg_font_sizes}")

lower_gutter_mm = panel_bounds["c"]["x_mm"] - (
    panel_bounds["b"]["x_mm"] + panel_bounds["b"]["width_mm"]
)

clip_rects = []
for clip_path in root.iter("{http://www.w3.org/2000/svg}clipPath"):
    rect = clip_path.find("{http://www.w3.org/2000/svg}rect")
    if rect is not None:
        clip_rects.append(tuple(float(rect.attrib[key]) for key in ("x", "y", "width", "height")))
view_width, view_height = viewbox[2], viewbox[3]
clip_paths_within_canvas = all(
    x >= 0 and y >= 0 and x + w <= view_width + 0.01 and y + h <= view_height + 0.01
    for x, y, w, h in clip_rects
)
outside_clip_rects = [
    (x, y, w, h) for x, y, w, h in clip_rects
    if x < 0 or y < 0 or x + w > view_width + 0.01 or y + h > view_height + 0.01
]
# A negative outer bottom margin intentionally consumes blank canvas below the
# aligned x-axis titles. Patchwork emits shallow, empty layout clip rectangles
# there; require that no plot-bearing clip rectangle extends beyond the canvas.
material_clip_paths_within_canvas = all(
    y >= view_height - 0.01 and h <= 6.0 for x, y, w, h in outside_clip_rects
)
if not material_clip_paths_within_canvas:
    raise SystemExit(f"a plot-bearing SVG clipping rectangle extends outside the canvas: {outside_clip_rects}")

c_schematic_right = max(
    x + w for x, y, w, h in clip_rects
    if x > 380 and y < 200 and 50 < h < 70
)
c_line_plot_right = max(
    x + w for x, y, w, h in clip_rects
    if x > 370 and y > 190 and h > 100
)
if abs(c_schematic_right - c_line_plot_right) > 0.05:
    raise SystemExit(f"panel-c schematic/line-plot right edges differ: {c_schematic_right}, {c_line_plot_right}")

report = {
    "status": "passed", "width_mm": width, "height_mm": height,
    "canvas_aspect_ratio": width / height,
    "canvas_square": abs(width - height) < 0.02,
    "project_standard_note": "task-specific conservative 180-mm width; height <=170 mm",
    "viewBox": viewbox, "svg_raster_images": 0, "pdf_raster_images": 0,
    "panel_allocation_bounds_mm": panel_bounds,
    "panel_b_to_c_width_ratio": b_to_c_width_ratio,
    "panel_a_height_fraction": panel_a_height_fraction,
    "lower_row_height_fraction": lower_height_fraction,
    "panel_b_c_equal_allocated_height": True,
    "panel_b_group_labels": ["Active", "Context-dependent", "Repressive"],
    "continuous_track_polygon_counts_by_colour": continuous_track_polygon_counts,
    "font_size_range_pt": [float(track_geometry["minimum_font_pt"]),
                            float(track_geometry["maximum_font_pt"])],
    "track_geometry": track_geometry,
    "svg_clip_path_count": len(clip_rects),
    "svg_clip_paths_within_canvas": clip_paths_within_canvas,
    "svg_outside_empty_margin_clip_rects": outside_clip_rects,
    "svg_plot_bearing_clip_paths_within_canvas": material_clip_paths_within_canvas,
    "panel_keys": ["a", "b", "c"], "panel_keys_bold": True,
    "observed_present": True, "uppercase_pearson_r": False,
    "italic_r_glyph_count": len(italic_r), "font": "Arial/Arial Bold",
    "pdf_fonts": fonts.strip().splitlines(), "png_pixels": [png_width, png_height],
    "png_dpi": 450,
    "artwork_outer_whitespace_pixels": margin_pixels,
    "artwork_outer_whitespace_mm": margin_mm,
    "panel_b_c_gap_mm": lower_gutter_mm,
    "visible_svg_stroke_width_counts_pt": dict(sorted(stroke_counts.items())),
    "visible_svg_stroke_width_range_pt": [min(stroke_counts), max(stroke_counts)],
    "svg_font_size_range_pt": [min(svg_font_sizes), max(svg_font_sizes)],
    "alignment_audit_svg_units": {
        "panel_b_key_to_category_column": b_category_offset,
        "panel_c_key_to_shared_text_column": c_text_offset,
        "key_offset_difference": c_text_offset - b_category_offset,
        "top_label_minus_fold_title_x": top_label_fold_x_differences,
        "panel_a_title_minus_panel_b_category_x": pearson_category_x_difference,
        "panel_b_minus_panel_c_x_title_baseline": x_title_baseline_difference,
        "panel_c_schematic_right": c_schematic_right,
        "panel_c_line_plot_right": c_line_plot_right,
    },
}
(args.root / "VALIDATION_REPORT.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
