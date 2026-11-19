#!/usr/bin/env python3
"""Validate Figure 2 scientific inputs and vector artwork."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def run(*cmd: str) -> str:
    return subprocess.run(cmd, check=True, text=True, capture_output=True).stdout


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, type=Path)
    args = ap.parse_args()
    pdf, svg = args.root / "Fig2.pdf", args.root / "Fig2.svg"
    for path in (pdf, svg, args.root / "figure2_source_manifest.json",
                 args.root / "figure2_panel_provenance.tsv",
                 args.root / "fig2c_displayed_region_correlations.tsv"):
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"missing/empty Figure 2 artifact: {path}")

    info = run("pdfinfo", str(pdf))
    match = re.search(r"Page size:\s+([0-9.]+) x ([0-9.]+) pts", info)
    if not match:
        raise ValueError("cannot parse PDF page size")
    width_mm, height_mm = (float(v) * 25.4 / 72 for v in match.groups())
    # Cairo 1.16 writes integer-point MediaBoxes, so 183 mm (518.74 pt) is
    # represented as 518 pt (182.739 mm). This is the closest lower integer
    # point and is within 0.3 mm of the requested final width.
    if abs(width_mm - 183) > 0.3 or height_mm > 170.0:
        raise ValueError(f"invalid PDF dimensions: {width_mm:.3f} x {height_mm:.3f} mm")

    fonts = run("pdffonts", str(pdf))
    font_lines = fonts.splitlines()[2:]
    if not font_lines or any("Type 3" in line for line in font_lines):
        raise ValueError("PDF contains no fonts or contains a Type 3 font")
    if not all("Arial" in line for line in font_lines):
        raise ValueError(f"PDF includes a non-Arial font:\n{fonts}")
    if any(line.split()[-5:-3] != ["yes", "yes"] for line in font_lines):
        raise ValueError(f"PDF fonts are not embedded/subsetted:\n{fonts}")

    text = run("pdftotext", str(pdf), "-")
    expected = ["a", "b", "c", "Pearson", "Tracks", "Fine-tuned",
                "Linear probe", "ATAC", "CAGE", "ChIP", "Zero-shot", "Observed"]
    missing = [label for label in expected if label not in text]
    if missing:
        raise ValueError(f"PDF editable text is missing labels: {missing}")
    images = run("pdfimages", "-list", str(pdf))
    image_rows = [line for line in images.splitlines() if re.match(r"\s*\d+\s+\d+\s+image", line)]
    if image_rows:
        raise ValueError(f"PDF contains raster images:\n{images}")

    root = ET.parse(svg).getroot()
    width, height = root.attrib.get("width", ""), root.attrib.get("height", "")
    def svg_mm(value: str) -> float:
        if value.endswith("mm"):
            return float(value[:-2])
        if value.endswith("pt"):
            return float(value[:-2]) * 25.4 / 72
        raise ValueError(f"SVG dimension has no supported physical unit: {value}")
    svg_width_mm, svg_height_mm = svg_mm(width), svg_mm(height)
    if abs(svg_width_mm - 183) > 0.02 or svg_height_mm > 170:
        raise ValueError(f"invalid SVG dimensions: {width} x {height}")
    nodes = list(root.iter())
    local = lambda node: node.tag.rsplit("}", 1)[-1]
    text_nodes = [n for n in nodes if local(n) == "text"]
    image_nodes = [n for n in nodes if local(n) == "image"]
    if len(text_nodes) < 25:
        raise ValueError("SVG text appears outlined or unexpectedly absent")
    if image_nodes:
        raise ValueError("SVG contains embedded raster image elements")
    svg_text = " ".join("".join(n.itertext()) for n in text_nodes)
    missing_svg = [label for label in expected if label not in svg_text]
    if missing_svg:
        raise ValueError(f"SVG text missing labels: {missing_svg}")
    style_text = svg.read_text(errors="replace")
    if "Arial" not in style_text:
        raise ValueError("SVG does not preserve Arial font-family information")
    if "Signal (scaled)" in svg_text or "Number of output tracks" in svg_text:
        raise ValueError("SVG retains superseded Figure 2 labels")
    if "Number of tracks" not in svg_text:
        raise ValueError("SVG lacks the revised panel-b x-axis title")
    if "Pearson R" in text or "Pearson R" in svg_text or "R =" in text or "R =" in svg_text:
        raise ValueError("Figure 2 retains an uppercase, upright Pearson R label")
    italic_r_nodes = [n for n in text_nodes
                      if "".join(n.itertext()).strip() == "r" and
                      "font-style: italic" in n.attrib.get("style", "")]
    if len(italic_r_nodes) != 8:
        raise ValueError(
            "expected lowercase italic r in two axis titles and six panel-c "
            f"annotations; found {len(italic_r_nodes)}"
        )

    def text_style(node):
        return node.attrib.get("style", "")

    def font_size(node):
        match = re.search(r"font-size:\s*([0-9.]+)px", text_style(node))
        return float(match.group(1)) if match else None

    keyed = {"".join(n.itertext()).strip(): n for n in text_nodes
             if "".join(n.itertext()).strip() in {"a", "b", "c"}}
    if set(keyed) != {"a", "b", "c"}:
        raise ValueError("SVG panel keys are not exactly lowercase a/b/c")
    for label, node in keyed.items():
        style = text_style(node)
        if font_size(node) != 8.0 or "font-weight: bold" not in style or "Arial" not in style:
            raise ValueError(f"panel key {label} is not bold 8-pt Arial")
        if "font-style: italic" in style:
            raise ValueError(f"panel key {label} is italic")
    non_key_sizes = [font_size(n) for n in text_nodes if n not in keyed.values()]
    non_key_sizes = [size for size in non_key_sizes if size is not None]
    if not non_key_sizes or max(non_key_sizes) > 7.0:
        raise ValueError("ordinary Figure 2 text exceeds the 7-pt maximum")
    # The facet layout retains non-painted strip text solely to preserve the
    # established cross-panel widths. Validate only the visible 7-pt labels.
    row_labels = {"".join(n.itertext()).strip(): n for n in text_nodes
                  if "".join(n.itertext()).strip() in {"Zero-shot", "Fine-tuned", "Observed"}
                  and "fill: none" not in n.attrib.get("style", "").lower()
                  and font_size(n) == 7.0}
    for label in ("Zero-shot", "Fine-tuned", "Observed"):
        transform = row_labels.get(label, {}).attrib.get("transform", "") if label in row_labels else ""
        if "rotate(-90)" not in transform:
            raise ValueError(f"panel-c row label is not left-axis oriented: {label}")
    if abs(float(keyed["a"].attrib["x"]) - float(keyed["c"].attrib["x"])) > 0.01:
        raise ValueError("panel key c is not horizontally aligned with panel key a")

    def translated_xy(node):
        match = re.search(r"translate\(([0-9.]+),([0-9.]+)\)",
                          node.attrib.get("transform", ""))
        if not match:
            raise ValueError("cannot parse rotated text coordinates")
        return tuple(map(float, match.groups()))

    tracks_nodes = [n for n in text_nodes if "".join(n.itertext()).strip() == "Tracks"]
    if len(tracks_nodes) != 1:
        raise ValueError("cannot uniquely locate panel-a Tracks title")
    tracks_x, _ = translated_xy(tracks_nodes[0])
    row_xy = [translated_xy(row_labels[label])
              for label in ("Zero-shot", "Fine-tuned", "Observed")]
    if abs(tracks_x - 18.25) > 0.01:
        raise ValueError("panel-a Tracks title moved")
    if any(abs(x - 26.50) > 0.01 for x, _ in row_xy):
        raise ValueError("panel-c row labels do not share the final right-shifted x position")
    if max(x for x, _ in row_xy) - min(x for x, _ in row_xy) > 0.01:
        raise ValueError("panel-c row labels do not share one x position")
    row_gaps = [row_xy[1][1] - row_xy[0][1], row_xy[2][1] - row_xy[1][1]]
    if abs(row_gaps[0] - row_gaps[1]) > 0.01 or row_gaps[0] <= 67.89:
        raise ValueError("panel-c row gaps are not equal and larger than the prior figure")

    track_colours = {"#3B6C8E", "#D989A6", "#F28E1C"}
    coloured_polygons = {colour: 0 for colour in track_colours}
    for node in nodes:
        style = node.attrib.get("style", "").upper()
        for colour in track_colours:
            if local(node) == "polygon" and f"FILL: {colour}" in style:
                coloured_polygons[colour] += 1
            if local(node) == "rect" and f"FILL: {colour}" in style:
                raise ValueError("panel-c signal still uses adjacent SVG rectangles")
    if any(count != 3 for count in coloured_polygons.values()):
        raise ValueError(
            f"expected one continuous polygon per assay/trace: {coloured_polygons}"
        )
    vertical_edge_masks = [node for node in nodes
                           if local(node) == "line" and
                           "STROKE: #FFFFFF" in node.attrib.get("style", "").upper()]
    if len(vertical_edge_masks) != 18:
        raise ValueError(
            "panel-c must contain two background-coloured vertical-edge masks "
            f"for each of nine tracks; found {len(vertical_edge_masks)}"
        )

    manifest = json.loads((args.root / "figure2_source_manifest.json").read_text())
    if manifest["dataset_id"] != "dataset_403c3e65774b1253":
        raise ValueError("wrong Figure 2 dataset ID")
    panel_c_contract = manifest.get("panel_c_data_contract", {})
    example = panel_c_contract.get("test_example", {})
    if (panel_c_contract.get("record_type"), panel_c_contract.get("dataset_id"),
        example.get("split"), example.get("shard"),
        example.get("record_index_zero_based"), example.get("chromosome"),
        example.get("target_start"), example.get("target_end"),
        example.get("display_start"), example.get("display_end"),
        example.get("sequence_sha256")) != (
            "canonical_figure2c_data_contract", "dataset_403c3e65774b1253",
            "test", "test-0.tfr", 5, "Chr4", 14_210_432, 14_325_120,
            14_310_000, 14_325_000,
            "b68ce8bae7722315bb8a773ec6e7ce82838c0afcab3358b8723d40edbaf8bc7e"):
        raise ValueError("Figure 2c canonical provenance contract mismatch")
    if panel_c_contract.get("observed", {}).get(
            "canonical_record_equals_evaluation_target_exactly") is not True:
        raise ValueError("Figure 2c observed provenance is not canonical")
    if panel_c_contract.get("sequence_equivalence", {}).get(
            "exact_byte_equality") is not True:
        raise ValueError("Figure 2c zero-shot canonical-sequence equivalence failed")
    expected_best = {
        "ATAC": ("SRR12362023_avg4", "ENCFF133IZI"),
        "CAGE": ("SRR10881981_avg3", "ENCFF006FZE"),
        "ChIP": ("SRR31357470_avg2", "ENCFF967TSR"),
    }
    selected = panel_c_contract.get("selected_tracks", {})
    for assay, (plant_identifier, human_identifier) in expected_best.items():
        entry = selected.get(assay, {})
        if (entry.get("plant_identifier") != plant_identifier or
                entry.get("human_identifier") != human_identifier):
            raise ValueError(f"Figure 2c does not use the preferred Chr4 pairing: {assay}")
    report = {
        "status": "PASS", "pdf_width_mm": width_mm, "pdf_height_mm": height_mm,
        "pdf_font_rows": font_lines, "pdf_raster_images": 0,
        "svg_width": width, "svg_height": height, "svg_text_elements": len(text_nodes),
        "svg_raster_images": 0, "dataset_id": manifest["dataset_id"],
        "panel_keys": "lowercase bold upright Arial 8 pt",
        "largest_ordinary_text_pt": max(non_key_sizes),
        "lowercase_italic_pearson_r_labels": len(italic_r_nodes),
        "panel_c_row_labels": "left side, rotate(-90; bottom-to-top)",
        "panel_c_y_title_present": False,
        "panel_a_c_key_x": float(keyed["a"].attrib["x"]),
        "panel_a_tracks_x": tracks_x,
        "panel_c_row_label_x": row_xy[0][0],
        "panel_c_equal_row_gap_svg_units": row_gaps[0],
        "panel_c_signal_polygons": coloured_polygons,
        "panel_c_vertical_edge_masks": len(vertical_edge_masks),
        "panel_c_test_record": "test-0.tfr record 5",
        "panel_c_sequence_sha256": example["sequence_sha256"],
        "panel_c_zero_shot_selection": "restored preferred Chr4 plant/human track pairings",
    }
    (args.root / "artwork_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
