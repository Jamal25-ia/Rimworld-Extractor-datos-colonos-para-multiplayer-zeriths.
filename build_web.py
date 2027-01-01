#!/usr/bin/env python3
"""Genera una página web HTML independiente y en español (index.html)
a partir de colonos_elamigos.json exportado por parse_elamigos_pawns.py.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Colonos — Facción de elamigos | RimWorld</title>
<style>
  :root {
    --bg: #0c1118;
    --bg-grad: #111823;
    --surface: #151d28;
    --surface-2: #1b2533;
    --surface-3: #222f40;
    --border: #2a394d;
    --border-strong: #394d66;
    --text: #e8eef6;
    --text-muted: #98a9be;
    --text-dim: #6f829a;

    --accent: #f0b35e;
    --accent-soft: rgba(240, 179, 94, 0.14);
    --cyan: #59c6eb;
    --cyan-soft: rgba(89, 198, 235, 0.14);
    --green: #58cf8e;
    --green-soft: rgba(88, 207, 142, 0.14);
    --red: #f07676;
    --red-soft: rgba(240, 118, 118, 0.14);
    --purple: #a792f7;
    --purple-soft: rgba(167, 146, 247, 0.15);
    --blue: #6aa7ff;
    --blue-soft: rgba(106, 167, 255, 0.14);

    --radius: 14px;
    --radius-sm: 9px;
    --shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    --font: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    --mono: ui-monospace, "Cascadia Code", "Consolas", monospace;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: radial-gradient(1200px 600px at 15% -10%, #192638 0%, var(--bg) 60%) fixed;
    color: var(--text);
    font-family: var(--font);
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }

  button, input, select {
    font-family: inherit;
    font-size: 0.88rem;
    color: var(--text);
  }

  .container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 20px 20px 60px;
  }

  /* Header */
  .hero {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 16px;
    padding: 18px 22px;
    background: linear-gradient(135deg, rgba(25, 36, 50, 0.94), rgba(18, 25, 35, 0.94));
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
  }
  .hero-title {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .eyebrow {
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--accent);
    font-weight: 700;
  }
  .hero h1 {
    margin: 0;
    font-size: 1.6rem;
    font-weight: 750;
    letter-spacing: -0.02em;
  }
  .hero-sub {
    color: var(--text-muted);
    font-size: 0.88rem;
  }
  .hero-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }
  .btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 8px 13px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border-strong);
    background: var(--surface-2);
    color: var(--text);
    cursor: pointer;
    font-weight: 600;
    font-size: 0.82rem;
    transition: background 0.15s, border-color 0.15s, transform 0.1s;
  }
  .btn:hover { background: var(--surface-3); border-color: #4c6482; }
  .btn:active { transform: translateY(1px); }
  .btn-toggle.active {
    background: var(--cyan-soft);
    border-color: var(--cyan);
    color: var(--cyan);
  }

  /* Summary KPIs */
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    gap: 12px;
    margin-top: 14px;
  }
  .stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 12px 15px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .stat-label {
    color: var(--text-muted);
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }
  .stat-value {
    font-size: 1.45rem;
    font-weight: 780;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
  }
  .stat-note {
    font-size: 0.75rem;
    color: var(--text-dim);
  }

  /* Filter toolbar */
  .toolbar {
    margin-top: 14px;
    padding: 14px 16px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .toolbar-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    justify-content: space-between;
  }
  .tabs {
    display: inline-flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .tab {
    padding: 6px 12px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text-muted);
    cursor: pointer;
    font-size: 0.82rem;
    font-weight: 600;
    transition: all 0.15s;
  }
  .tab:hover { color: var(--text); border-color: var(--border-strong); }
  .tab.active {
    background: var(--accent-soft);
    border-color: var(--accent);
    color: var(--accent);
  }
  .tab .count {
    display: inline-block;
    margin-left: 5px;
    padding: 0 6px;
    border-radius: 999px;
    background: rgba(255,255,255,0.08);
    font-size: 0.73rem;
    font-variant-numeric: tabular-nums;
  }

  .controls {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    flex: 1;
  }
  .search-wrap {
    position: relative;
    flex: 1 1 260px;
    min-width: 220px;
  }
  .search-wrap svg {
    position: absolute;
    left: 11px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-dim);
    pointer-events: none;
  }
  .search-input {
    width: 100%;
    padding: 8px 12px 8px 34px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--text);
    outline: none;
  }
  .search-input:focus { border-color: var(--cyan); }
  .select {
    padding: 8px 10px;
    border-radius: var(--radius-sm);
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--text);
    cursor: pointer;
    outline: none;
  }
  .select:focus { border-color: var(--cyan); }

  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
  }
  .chip-filter {
    padding: 5px 10px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--text-muted);
    font-size: 0.78rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s;
  }
  .chip-filter:hover { border-color: var(--border-strong); color: var(--text); }
  .chip-filter.active {
    background: var(--cyan-soft);
    border-color: var(--cyan);
    color: var(--cyan);
  }

  .view-switch {
    display: inline-flex;
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    overflow: hidden;
  }
  .view-btn {
    padding: 6px 11px;
    border: none;
    background: var(--surface-2);
    color: var(--text-muted);
    cursor: pointer;
    font-size: 0.8rem;
    font-weight: 600;
  }
  .view-btn.active {
    background: var(--surface-3);
    color: var(--text);
  }

  .result-meta {
    margin-top: 12px;
    font-size: 0.82rem;
    color: var(--text-muted);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }

  /* Card Grid */
  .cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(410px, 1fr));
    gap: 16px;
    margin-top: 12px;
  }
  @media (max-width: 520px) {
    .cards-grid { grid-template-columns: 1fr; }
  }

  .pawn-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 13px;
    transition: border-color 0.18s, transform 0.15s, box-shadow 0.18s;
  }
  .pawn-card:hover {
    border-color: var(--border-strong);
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.35);
    transform: translateY(-2px);
  }
  .pawn-card.is-refugee {
    border-color: rgba(240, 179, 94, 0.28);
  }

  .card-head {
    display: flex;
    gap: 12px;
    align-items: flex-start;
  }
  .avatar {
    width: 46px;
    height: 46px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 1rem;
    flex-shrink: 0;
    border: 1px solid rgba(255,255,255,0.12);
    letter-spacing: -0.02em;
  }
  .head-info { flex: 1; min-width: 0; }
  .name-row {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 6px;
  }
  .pawn-name {
    margin: 0;
    font-size: 1.08rem;
    font-weight: 760;
    letter-spacing: -0.01em;
  }
  .pawn-nick {
    color: var(--accent);
    font-weight: 600;
    font-size: 0.9rem;
  }
  .meta-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-top: 5px;
  }
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 650;
    border: 1px solid transparent;
    white-space: nowrap;
  }
  .badge-role { background: var(--accent-soft); color: var(--accent); border-color: rgba(240, 179, 94, 0.3); }
  .badge-map0 { background: var(--blue-soft); color: var(--blue); border-color: rgba(106, 167, 255, 0.28); }
  .badge-map23 { background: var(--cyan-soft); color: var(--cyan); border-color: rgba(89, 198, 235, 0.28); }
  .badge-refugee { background: rgba(240, 179, 94, 0.1); color: #dfb87a; border-color: rgba(240, 179, 94, 0.25); }
  .badge-world { background: var(--purple-soft); color: var(--purple); border-color: rgba(167, 146, 247, 0.28); }
  .badge-dead { background: var(--red-soft); color: var(--red); border-color: rgba(240, 118, 118, 0.3); }
  .badge-royalty { background: rgba(240, 179, 94, 0.2); color: #ffd48c; border-color: rgba(240, 179, 94, 0.45); }
  .badge-xeno { background: var(--purple-soft); color: #cbbcff; border-color: rgba(167, 146, 247, 0.3); }
  .badge-neutral { background: var(--surface-2); color: var(--text-muted); border-color: var(--border); }

  .backstory-line {
    font-size: 0.78rem;
    color: var(--text-muted);
    margin-top: 2px;
  }
  .backstory-line strong { color: #c7d4e5; font-weight: 600; }

  .section-box {
    background: rgba(12, 17, 24, 0.45);
    border: 1px solid rgba(42, 57, 77, 0.7);
    border-radius: var(--radius-sm);
    padding: 10px 11px;
  }
  .section-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 0 0 8px 0;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    font-weight: 700;
  }
  .section-title .hint {
    text-transform: none;
    letter-spacing: 0;
    font-weight: 500;
    color: var(--text-dim);
  }

  /* Items (Weapons & Armor) */
  .items-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .item-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 6px 8px;
    background: var(--surface-2);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 7px;
    font-size: 0.82rem;
  }
  .item-row.armor-heavy {
    border-color: rgba(89, 198, 235, 0.35);
    background: linear-gradient(90deg, rgba(89, 198, 235, 0.1), var(--surface-2));
  }
  .item-left {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }
  .item-icon {
    width: 24px;
    height: 24px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255,255,255,0.05);
    color: var(--text-muted);
    flex-shrink: 0;
  }
  .item-row.armor-heavy .item-icon { color: var(--cyan); background: var(--cyan-soft); }
  .item-row.weapon .item-icon { color: var(--accent); background: var(--accent-soft); }
  .item-name-wrap { min-width: 0; }
  .item-name {
    font-weight: 650;
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .item-sub {
    font-size: 0.72rem;
    color: var(--text-muted);
  }
  .item-right {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }
  .q-pill {
    padding: 1px 7px;
    border-radius: 5px;
    font-size: 0.69rem;
    font-weight: 700;
    letter-spacing: 0.02em;
  }
  .q-Poor { background: var(--red-soft); color: var(--red); }
  .q-Normal { background: rgba(152, 169, 190, 0.14); color: #bccad9; }
  .q-Good { background: var(--green-soft); color: var(--green); }
  .q-Excellent { background: var(--cyan-soft); color: var(--cyan); }
  .q-Masterwork { background: var(--accent-soft); color: var(--accent); border: 1px solid rgba(240, 179, 94, 0.35); }
  .q-Legendary { background: rgba(255, 196, 61, 0.2); color: #ffe08a; border: 1px solid rgba(255, 196, 61, 0.5); }

  .hp-pill {
    font-family: var(--mono);
    font-size: 0.7rem;
    color: var(--text-dim);
  }
  .empty-line {
    font-size: 0.8rem;
    color: var(--text-dim);
    font-style: italic;
  }

  /* Skills */
  .skills-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 5px 12px;
  }
  .skill-row {
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: center;
    gap: 2px 6px;
    font-size: 0.76rem;
  }
  .skill-label {
    display: flex;
    align-items: center;
    gap: 4px;
    color: #c9d5e4;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .passion {
    font-size: 0.76rem;
    line-height: 1;
    flex-shrink: 0;
  }
  .skill-lvl {
    font-family: var(--mono);
    font-weight: 700;
    font-size: 0.78rem;
    color: var(--text);
  }
  .skill-lvl.high { color: var(--accent); }
  .skill-lvl.mid { color: var(--cyan); }
  .skill-lvl.low { color: var(--text-dim); }
  .skill-bar {
    grid-column: 1 / -1;
    height: 4px;
    background: rgba(255,255,255,0.06);
    border-radius: 99px;
    overflow: hidden;
  }
  .skill-fill {
    height: 100%;
    border-radius: 99px;
    background: #4e6580;
  }
  .skill-fill.minor { background: #4aa9d4; }
  .skill-fill.major { background: linear-gradient(90deg, #f09d4d, #ffd278); }

  /* Tags (Traits, Powers, Bionics) */
  .tag-list {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
  }
  .tag {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 0.74rem;
    font-weight: 600;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: #d6e0ec;
  }
  .tag-pos { background: var(--green-soft); border-color: rgba(88, 207, 142, 0.3); color: #8be6b2; }
  .tag-neg { background: var(--red-soft); border-color: rgba(240, 118, 118, 0.3); color: #f6a0a0; }
  .tag-power { background: var(--cyan-soft); border-color: rgba(89, 198, 235, 0.35); color: #8fdff9; }
  .tag-cj { background: var(--purple-soft); border-color: rgba(167, 146, 247, 0.35); color: #d0c3ff; }
  .tag-bionic { background: rgba(89, 198, 235, 0.12); border-color: rgba(89, 198, 235, 0.32); color: #9ce0f7; }
  .tag-flesh { background: rgba(240, 118, 118, 0.13); border-color: rgba(240, 118, 118, 0.32); color: #f5a6a6; }
  .tag-wood { background: rgba(240, 179, 94, 0.12); border-color: rgba(240, 179, 94, 0.28); color: #e9c990; }

  .card-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 4px;
    margin-top: auto;
    font-size: 0.74rem;
    color: var(--text-dim);
  }
  .raw-id {
    font-family: var(--mono);
    font-size: 0.7rem;
    color: var(--text-dim);
  }
  .detail-btn {
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: #c9d8eb;
    padding: 4px 10px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.75rem;
    font-weight: 600;
  }
  .detail-btn:hover { border-color: var(--cyan); color: var(--cyan); }

  /* Table view */
  .table-wrap {
    margin-top: 12px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow-x: auto;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    min-width: 980px;
    font-size: 0.82rem;
  }
  thead th {
    text-align: left;
    padding: 11px 12px;
    background: var(--surface-2);
    color: var(--text-muted);
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }
  tbody td {
    padding: 10px 12px;
    border-bottom: 1px solid rgba(42, 57, 77, 0.6);
    vertical-align: top;
  }
  tbody tr:hover { background: rgba(255,255,255,0.025); }
  tbody tr:last-child td { border-bottom: none; }
  .tbl-name { font-weight: 700; color: var(--text); }
  .tbl-sub { font-size: 0.73rem; color: var(--text-muted); margin-top: 2px; }
  .tbl-list { display: flex; flex-direction: column; gap: 3px; }
  .mini-chip {
    display: inline-block;
    padding: 1px 6px;
    border-radius: 5px;
    background: var(--surface-2);
    border: 1px solid rgba(255,255,255,0.06);
    font-size: 0.73rem;
    margin: 1px 2px 1px 0;
  }

  /* Modal */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(6, 9, 14, 0.78);
    backdrop-filter: blur(4px);
    display: none;
    align-items: center;
    justify-content: center;
    padding: 18px;
    z-index: 100;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    width: 100%;
    max-width: 780px;
    max-height: 90vh;
    overflow-y: auto;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: var(--radius);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .modal-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 12px;
  }
  .close-btn {
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text);
    width: 32px;
    height: 32px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 1.1rem;
    line-height: 1;
  }
  .close-btn:hover { border-color: var(--red); color: var(--red); }

  .empty-state {
    margin-top: 24px;
    padding: 36px;
    text-align: center;
    background: var(--surface);
    border: 1px dashed var(--border-strong);
    border-radius: var(--radius);
    color: var(--text-muted);
  }
  .raw-def {
    display: none;
    font-family: var(--mono);
    font-size: 0.67rem;
    color: var(--text-dim);
    margin-left: 4px;
  }
  body.show-raw .raw-def { display: inline; }
  .armor-bar-note {
    font-size: 0.72rem;
    color: var(--cyan);
    font-weight: 600;
  }

  /* Interactive Hover Tooltips */
  .has-tip {
    cursor: help;
    transition: filter 0.14s, transform 0.12s, border-color 0.14s;
  }
  .has-tip:hover, .has-tip:focus-visible {
    filter: brightness(1.16);
    border-color: rgba(255, 255, 255, 0.34);
    outline: none;
  }
  .tbl-tip {
    border-bottom: 1px dotted rgba(152, 169, 190, 0.55);
    display: inline-block;
    margin-right: 4px;
  }
  .floating-tooltip {
    position: fixed;
    left: 0;
    top: 0;
    z-index: 300;
    max-width: 310px;
    padding: 10px 12px;
    border-radius: 10px;
    background: rgba(14, 20, 29, 0.97);
    border: 1px solid var(--border-strong);
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.62);
    backdrop-filter: blur(8px);
    color: var(--text);
    font-size: 0.79rem;
    line-height: 1.42;
    pointer-events: none;
    opacity: 0;
    transform: translateY(4px);
    transition: opacity 0.12s ease, transform 0.12s ease;
  }
  .floating-tooltip.visible {
    opacity: 1;
    transform: translateY(0);
  }
  .tip-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 4px;
  }
  .tip-title {
    font-weight: 750;
    color: var(--text);
    font-size: 0.84rem;
  }
  .tip-kind {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 999px;
    border: 1px solid var(--border);
    color: var(--text-muted);
    white-space: nowrap;
  }
  .tip-kind.pos { color: #8be6b2; border-color: rgba(88, 207, 142, 0.35); background: var(--green-soft); }
  .tip-kind.neg { color: #f6a0a0; border-color: rgba(240, 118, 118, 0.35); background: var(--red-soft); }
  .tip-kind.power { color: #8fdff9; border-color: rgba(89, 198, 235, 0.38); background: var(--cyan-soft); }
  .tip-kind.cj { color: #d0c3ff; border-color: rgba(167, 146, 247, 0.38); background: var(--purple-soft); }
  .tip-desc {
    color: #ccd7e6;
  }
  .tip-effect {
    margin-top: 6px;
    padding-top: 5px;
    border-top: 1px solid rgba(42, 57, 77, 0.8);
    font-size: 0.73rem;
    color: var(--accent);
    font-weight: 600;
  }
</style>
</head>
<body>
<div class="container">
  <header class="hero">
    <div class="hero-title">
      <span class="eyebrow">RimWorld Multiplayer · Informe de Facción</span>
      <h1 id="factionTitle">Facción de elamigos</h1>
      <div class="hero-sub" id="factionSub">Cargando datos...</div>
    </div>
    <div class="hero-actions">
      <button class="btn btn-toggle" id="toggleRawBtn" title="Mostrar u ocultar los identificadores internos de RimWorld">IDs técnicos</button>
      <label class="btn" style="cursor:pointer;">
        Cargar otro JSON
        <input type="file" id="jsonFileInput" accept=".json,application/json" hidden />
      </label>
    </div>
  </header>

  <section class="stats-grid" id="statsGrid"></section>

  <section class="toolbar">
    <div class="toolbar-row">
      <div class="tabs" id="groupTabs"></div>
      <div class="view-switch">
        <button class="view-btn active" data-view="cards">Tarjetas</button>
        <button class="view-btn" data-view="table">Tabla</button>
      </div>
    </div>
    <div class="toolbar-row">
      <div class="controls">
        <div class="search-wrap">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input type="search" id="searchInput" class="search-input" placeholder="Buscar por nombre, rol, arma, armadura, habilidad, rasgo, poder o biónico..." />
        </div>
        <select id="mapFilter" class="select">
          <option value="all">Todos los mapas</option>
        </select>
        <select id="sortSelect" class="select">
          <option value="default">Orden: Mapa y nombre</option>
          <option value="total">Mayor suma de habilidades</option>
          <option value="Shooting">Mejor Tiro</option>
          <option value="Melee">Mejor Cuerpo a cuerpo</option>
          <option value="Construction">Mejor Construcción</option>
          <option value="Mining">Mejor Minería</option>
          <option value="Cooking">Mejor Cocina</option>
          <option value="Plants">Mejor Plantas</option>
          <option value="Animals">Mejor Animales</option>
          <option value="Crafting">Mejor Manufactura</option>
          <option value="Artistic">Mejor Arte</option>
          <option value="Medicine">Mejor Medicina</option>
          <option value="Social">Mejor Social</option>
          <option value="Intellectual">Mejor Intelectual</option>
        </select>
      </div>
    </div>
    <div class="chips" id="quickFilters">
      <span style="font-size:0.75rem;color:var(--text-dim);margin-right:4px;">Filtros rápidos:</span>
      <button class="chip-filter" data-filter="bionics">Con biónicos / implantes</button>
      <button class="chip-filter" data-filter="powers">Con poderes / psycasts</button>
      <button class="chip-filter" data-filter="heavy_armor">Con armadura de combate</button>
      <button class="chip-filter" data-filter="no_weapon">Sin arma</button>
      <button class="chip-filter" data-filter="has_role">Con rol asignado</button>
    </div>
  </section>

  <div class="result-meta">
    <span id="resultCount"></span>
    <span>Pasa el mouse sobre rasgos, poderes o biónicos para ver su descripción · 🔥 Interés · 🔥🔥 Pasión ardiente</span>
  </div>

  <main id="mainOutput"></main>
</div>

<div class="modal-backdrop" id="modalBackdrop">
  <div class="modal" id="modalBody" role="dialog" aria-modal="true"></div>
</div>
<div class="floating-tooltip" id="floatingTooltip" role="tooltip" aria-hidden="true"></div>

<script id="embeddedData" type="application/json">__EMBEDDED_JSON__</script>
<script>
const ES = {
  skills: {
    Shooting: "Tiro",
    Melee: "Cuerpo a cuerpo",
    Construction: "Construcción",
    Mining: "Minería",
    Cooking: "Cocina",
    Plants: "Plantas",
    Animals: "Animales",
    Crafting: "Manufactura",
    Artistic: "Arte",
    Medicine: "Medicina",
    Social: "Social",
    Intellectual: "Intelectual"
  },
  quality: {
    Awful: "Pésima",
    Poor: "Deficiente",
    Normal: "Normal",
    Good: "Buena",
    Excellent: "Excelente",
    Masterwork: "Magistral",
    Legendary: "Legendaria"
  },
  weapons: {
    Gun_AssaultRifle: "Rifle de asalto",
    Gun_Autopistol: "Pistola automática",
    Gun_ChainShotgun: "Escopeta automática",
    Gun_ChargeLance: "Lanza de carga",
    Gun_HeavySMG: "Subfusil pesado",
    Gun_LMG: "Ametralladora ligera",
    Gun_MachinePistol: "Pistola ametralladora",
    Gun_PumpShotgun: "Escopeta de corredera",
    Gun_Revolver: "Revólver",
    Gun_SniperRifle: "Rifle de francotirador",
    MeleeWeapon_Club: "Garrote",
    MeleeWeapon_Knife: "Cuchillo",
    MeleeWeapon_MonoSwordBladelink: "Monoespada ligada",
    Weapon_GrenadeFrag: "Granadas de fragmentación"
  },
  armor: {
    Apparel_PowerArmor: "Servoarmadura",
    Apparel_ArmorRecon: "Armadura de reconocimiento",
    Apparel_PlateArmor: "Armadura de placas",
    Apparel_FlakVest: "Chaleco antifragmentos",
    Apparel_FlakJacket: "Chaqueta antifragmentos",
    Apparel_FlakPants: "Pantalones antifragmentos",
    Apparel_SimpleHelmet: "Casco simple",
    Apparel_EltexSkullcap: "Casquete éltex",
    Apparel_FirefoampopPack: "Mochila antiincendios",
    Apparel_Parka: "Parka",
    Apparel_Duster: "Guardapolvo",
    Apparel_Jacket: "Chaqueta",
    Apparel_BasicShirt: "Camiseta",
    Apparel_CollarShirt: "Camisa con cuello",
    Apparel_Pants: "Pantalones",
    Apparel_Tuque: "Gorro de lana",
    Apparel_Sash: "Faja",
    Apparel_TribalA: "Ropa tribal",
    Apparel_KidPants: "Pantalones infantiles",
    Apparel_KidShirt: "Camisa infantil",
    Apparel_KidParka: "Parka infantil",
    Apparel_KidRomper: "Mono infantil"
  },
  armorSlotOrder: {
    Apparel_PowerArmor: 2,
    Apparel_ArmorRecon: 2,
    Apparel_PlateArmor: 2,
    Apparel_FlakVest: 2,
    Apparel_FlakJacket: 3,
    Apparel_SimpleHelmet: 1,
    Apparel_EltexSkullcap: 1,
    Apparel_Tuque: 1,
    Apparel_FirefoampopPack: 4,
    Apparel_Parka: 5,
    Apparel_Duster: 5,
    Apparel_Jacket: 5,
    Apparel_KidParka: 5,
    Apparel_BasicShirt: 6,
    Apparel_CollarShirt: 6,
    Apparel_KidShirt: 6,
    Apparel_KidRomper: 6,
    Apparel_TribalA: 6,
    Apparel_Sash: 7,
    Apparel_FlakPants: 8,
    Apparel_Pants: 8,
    Apparel_KidPants: 8
  },
  heavyArmor: new Set([
    "Apparel_PowerArmor",
    "Apparel_ArmorRecon",
    "Apparel_PlateArmor",
    "Apparel_FlakVest",
    "Apparel_FlakJacket",
    "Apparel_FlakPants",
    "Apparel_SimpleHelmet"
  ]),
  helmets: new Set(["Apparel_SimpleHelmet", "Apparel_EltexSkullcap", "Apparel_Tuque"]),
  utility: new Set(["Apparel_FirefoampopPack"]),
  stuff: {
    Steel: "Acero",
    WoodLog: "Madera",
    BlocksSandstone: "Arenisca",
    Cloth: "Tela",
    DevilstrandCloth: "Hilo infernal",
    Hyperweave: "Hipertejido",
    Synthread: "Sintetejido",
    Leather_Plain: "Cuero liso",
    Leather_Light: "Cuero ligero",
    Leather_Heavy: "Cuero grueso",
    Leather_Bluefur: "Piel azul",
    Leather_Camel: "Piel de camello",
    Leather_Fox: "Piel de zorro",
    Leather_GuineaPig: "Piel de cobaya",
    Leather_Pig: "Cuero de cerdo",
    WoolSheep: "Lana de oveja",
    WoolMegasloth: "Lana de megaholgazán",
    WoolMastodon: "Lana de mastodonte"
  },
  traits: {
    "Abrasive:0": { label: "Abrasivo", tone: "neg" },
    "Ascetic:0": { label: "Asceta", tone: "pos" },
    "Beauty:-2": { label: "Asquerosamente feo", tone: "neg" },
    "Bloodlust:0": { label: "Sanguinario", tone: "neg" },
    "Delicate:0": { label: "Delicado", tone: "neg" },
    "DislikesMen:0": { label: "Odia a los hombres", tone: "neg" },
    "Disturbing:0": { label: "Inquietante", tone: "neg" },
    "DrugDesire:1": { label: "Interés químico", tone: "neg" },
    "DrugDesire:2": { label: "Fascinación química", tone: "neg" },
    "FastLearner:0": { label: "Aprendizaje rápido", tone: "pos" },
    "Gourmand:0": { label: "Glotón", tone: "neg" },
    "GreatMemory:0": { label: "Gran memoria", tone: "pos" },
    "Greedy:0": { label: "Codicioso", tone: "neg" },
    "Immunity:-1": { label: "Enfermizo", tone: "neg" },
    "Industriousness:-2": { label: "Vago", tone: "neg" },
    "Industriousness:-1": { label: "Perezoso", tone: "neg" },
    "Kind:0": { label: "Amable", tone: "pos" },
    "Masochist:0": { label: "Masoquista", tone: "pos" },
    "NaturalMood:-2": { label: "Depresivo", tone: "neg" },
    "NaturalMood:2": { label: "Optimista", tone: "pos" },
    "Nerves:2": { label: "Voluntad de hierro", tone: "pos" },
    "NightOwl:0": { label: "Noctámbulo", tone: "neutral" },
    "Nimble:0": { label: "Ágil", tone: "pos" },
    "Nudist:0": { label: "Nudista", tone: "neutral" },
    "Occultist:0": { label: "Ocultista", tone: "pos" },
    "PsychicSensitivity:-1": { label: "Psíquicamente apagado", tone: "neutral" },
    "PsychicSensitivity:1": { label: "Psíquicamente sensible", tone: "pos" },
    "PsychicSensitivity:2": { label: "Psíquicamente hipersensible", tone: "pos" },
    "Psychopath:0": { label: "Psicópata", tone: "neg" },
    "Pyromaniac:0": { label: "Pirómano", tone: "neg" },
    "QuickSleeper:0": { label: "Sueño ligero", tone: "pos" },
    "Recluse:0": { label: "Solitario", tone: "neutral" },
    "ShootingAccuracy:-1": { label: "Gatillo fácil", tone: "neutral" },
    "ShootingAccuracy:1": { label: "Buen tirador", tone: "pos" },
    "SlowLearner:0": { label: "Aprendizaje lento", tone: "neg" },
    "SpeedOffset:-1": { label: "Caminante lento", tone: "neg" },
    "SpeedOffset:1": { label: "Caminante rápido", tone: "pos" },
    "TooSmart:0": { label: "Demasiado listo", tone: "pos" },
    "Tough:0": { label: "Duro", tone: "pos" },
    "Undergrounder:0": { label: "Subterráneo", tone: "pos" }
  },
  abilities: {
    AnimalWarcall: "Llamada bélica animal",
    Chunkskip: "Salto de escombro",
    SolarPinhole: "Agujero solar",
    Stun: "Aturdir"
  },
  traitDesc: {
    "Abrasive:0": {
      desc: "Suele decir exactamente lo que piensa, aunque sea ofensivo o imprudente.",
      effect: "Insulta con más frecuencia; peores relaciones sociales."
    },
    "Ascetic:0": {
      desc: "Prefiere una vida austera y se conforma con dormitorios humildes y comida simple.",
      effect: "Mejor humor en cuartos pobres; no le molestan las comidas crudas o simples."
    },
    "Beauty:-2": {
      desc: "Su apariencia genera rechazo inmediato en casi cualquier persona.",
      effect: "Belleza -2 · Gran penalización de opinión social."
    },
    "Bloodlust:0": {
      desc: "Disfruta del combate y de herir o ver morir a otros.",
      effect: "No le afectan los cadáveres; gana humor al matar; inicia más peleas sociales."
    },
    "Delicate:0": {
      desc: "Su cuerpo es frágil y soporta mal los golpes y las heridas.",
      effect: "Recibe +15% de daño en combate."
    },
    "DislikesMen:0": {
      desc: "Siente una profunda desconfianza y antipatía hacia los hombres.",
      effect: "Opinión social -25 hacia personajes masculinos."
    },
    "Disturbing:0": {
      desc: "Tiene una presencia inquietante y perturbadora que incomoda a quienes lo rodean (Anomalía).",
      effect: "Reduce la opinión social de los demás y puede dar mal humor cercano."
    },
    "DrugDesire:1": {
      desc: "Tiene un fuerte interés por las drogas recreativas y tiende a consumirlas con frecuencia.",
      effect: "Puede iniciar atracones de drogas si no se le controla."
    },
    "DrugDesire:2": {
      desc: "Vive obsesionado con las sustancias químicas y busca consumirlas constantemente.",
      effect: "Mayor riesgo de atracones químicos y necesidad de satisfacer su deseo."
    },
    "FastLearner:0": {
      desc: "Capta y domina nuevas habilidades mucho más rápido que el promedio.",
      effect: "Velocidad global de aprendizaje +75%."
    },
    "Gourmand:0": {
      desc: "Su vida gira en torno a la comida y es propenso a perder el control en la despensa.",
      effect: "+4 en Cocina · Puede sufrir crisis de atracón de comida."
    },
    "GreatMemory:0": {
      desc: "Conserva con facilidad lo aprendido incluso sin practicarlo a menudo.",
      effect: "Pérdida de experiencia por desuso reducida a la mitad."
    },
    "Greedy:0": {
      desc: "Exige un dormitorio realmente lujoso para estar satisfecho.",
      effect: "Penalización de humor si su habitación no es impresionante."
    },
    "Immunity:-1": {
      desc: "Su sistema inmunitario es débil y contrae infecciones o enfermedades con facilidad.",
      effect: "Contrae enfermedades con mayor frecuencia."
    },
    "Industriousness:-2": {
      desc: "Evita esforzarse y trabaja muy por debajo del ritmo normal.",
      effect: "Velocidad de trabajo global -35%."
    },
    "Industriousness:-1": {
      desc: "Prefiere tomarse las cosas con calma y suele rendir menos que el resto.",
      effect: "Velocidad de trabajo global -20%."
    },
    "Kind:0": {
      desc: "Es una persona bondadosa que rara vez insulta y suele animar a sus compañeros.",
      effect: "No insulta ni juzga por apariencia; da bonificación de humor a otros."
    },
    "Masochist:0": {
      desc: "Encuentra cierto placer en el dolor físico.",
      effect: "Recibe humor positivo cuanto más dolor físico sufre."
    },
    "NaturalMood:-2": {
      desc: "Ve siempre el lado negativo y su ánimo base es crónicamente bajo.",
      effect: "Humor permanente -12."
    },
    "NaturalMood:2": {
      desc: "Mantiene una actitud positiva sin importar las circunstancias.",
      effect: "Humor permanente +12."
    },
    "Nerves:2": {
      desc: "Conserva la calma incluso bajo una presión extrema.",
      effect: "Umbral de colapso mental -18% (mucho más resistente al estrés)."
    },
    "NightOwl:0": {
      desc: "Prefiere trabajar de noche y descansar durante el día.",
      effect: "Humor positivo si está despierto entre 23:00 y 06:00; negativo de día."
    },
    "Nimble:0": {
      desc: "Posee reflejos sobresalientes para el combate cuerpo a cuerpo.",
      effect: "Probabilidad de esquivar en cuerpo a cuerpo +15; menos trampas activadas."
    },
    "Nudist:0": {
      desc: "Se siente libre y feliz cuando no lleva ropa puesta.",
      effect: "Humor positivo estando desnudo; penalización si lleva ropa en exceso."
    },
    "Occultist:0": {
      desc: "Tiene facilidad innata para comprender rituales oscuros y fenómenos de Anomalía.",
      effect: "+50% de sensibilidad y eficiencia en estudios/rituales psíquicos y ocultos."
    },
    "PsychicSensitivity:-1": {
      desc: "Su mente responde menos a ondas, pulsos y poderes psíquicos.",
      effect: "Sensibilidad psíquica -50%."
    },
    "PsychicSensitivity:1": {
      desc: "Su mente es más receptiva a la energía psíquica.",
      effect: "Sensibilidad psíquica +40% (mejor para psycasts, peor ante pulsos negativos)."
    },
    "PsychicSensitivity:2": {
      desc: "Su mente vibra intensamente con cualquier fenómeno psíquico.",
      effect: "Sensibilidad psíquica +80% (máximo potencial psíquico, muy vulnerable a drones)."
    },
    "Psychopath:0": {
      desc: "Carece de empatía: no le importan el sufrimiento ajeno ni los actos crueles.",
      effect: "Inmune a penalizaciones por desollar, ejecutar o ver morir; tampoco recibe bonus sociales."
    },
    "Pyromaniac:0": {
      desc: "Le fascina el fuego y nunca lo apagará.",
      effect: "No combate incendios · Puede sufrir crisis mentales de incendio provocado."
    },
    "QuickSleeper:0": {
      desc: "Necesita mucho menos tiempo en cama para recuperarse por completo.",
      effect: "Velocidad de descanso +50%."
    },
    "Recluse:0": {
      desc: "Prefiere la soledad y rinde mejor en colonias pequeñas.",
      effect: "Humor positivo con pocos colonos; penalización en colonias grandes."
    },
    "ShootingAccuracy:-1": {
      desc: "Dispara más rápido de lo normal a costa de perder algo de puntería.",
      effect: "Tiempo de apuntado -50% · Precisión de tiro -5."
    },
    "ShootingAccuracy:1": {
      desc: "Apunta con paciencia y precisión quirúrgica antes de disparar.",
      effect: "Tiempo de apuntado +25% · Precisión de tiro +5."
    },
    "SlowLearner:0": {
      desc: "Le cuesta más tiempo asimilar nuevas tareas y conocimientos.",
      effect: "Velocidad global de aprendizaje -75%."
    },
    "SpeedOffset:-1": {
      desc: "Se desplaza algo más despacio que una persona promedio.",
      effect: "Velocidad de movimiento -0,2 c/s."
    },
    "SpeedOffset:1": {
      desc: "Camina y corre a un paso notablemente más ágil.",
      effect: "Velocidad de movimiento +0,2 c/s."
    },
    "TooSmart:0": {
      desc: "Su intelecto es extraordinario, aunque también más difícil de mantener estable.",
      effect: "Aprendizaje global +75% · Umbral de colapso mental +12%."
    },
    "Tough:0": {
      desc: "Tiene una resistencia física impresionante y aguanta muchísimo castigo.",
      effect: "Recibe solo la mitad del daño (50%)."
    },
    "Undergrounder:0": {
      desc: "Adora vivir y trabajar bajo tierra y no necesita ver el cielo.",
      effect: "No sufre penalizaciones por encierro ni oscuridad subterránea."
    }
  },
  abilityDesc: {
    AnimalWarcall: {
      desc: "Emite un rugido grave que altera a un animal salvaje cercano y lo vuelve cazahombres contra los enemigos.",
      effect: "Habilidad genética de Yttakin · Útil para distraer o emboscar incursiones."
    },
    Chunkskip: {
      desc: "Teletransporta hasta 5 trozos de roca cercanos hacia el punto elegido.",
      effect: "Psicompoder (Nv. 1) · Crea cobertura improvisada en pleno combate."
    },
    SolarPinhole: {
      desc: "Abre un microportal solar que emite luz brillante y calor suave en la zona durante varios días.",
      effect: "Psicompoder (Nv. 1) · Ideal para iluminar minas o evitar el frío extremo."
    },
    Stun: {
      desc: "Perturba brevemente el sistema motor del objetivo, dejándolo incapacitado para moverse o disparar.",
      effect: "Psicompoder (Nv. 1) · Control rápido en combate."
    }
  },
  powerHediffDesc: {
    PsychicAmplifier: {
      desc: "Implante neural que permite canalizar energía psíquica, acumular psicofoco y lanzar psicompoderes (psycasts).",
      effect: "A mayor nivel, mayor variedad de psicompoderes y capacidad psíquica."
    },
    MechlinkImplant: {
      desc: "Interfaz cerebral que vincula al colono con la red de mecanoides de la colonia (Mecanitor).",
      effect: "Permite gestar, reparar y comandar mecanoides aliados."
    },
    Ghoul: {
      desc: "Humano mutado por Anomalía en un combatiente frenético y regenerativo.",
      effect: "Solo combate cuerpo a cuerpo y se alimenta de carne."
    },
    Regeneration: {
      desc: "Acelera notablemente el cierre de heridas y la recuperación física.",
      effect: "Regeneración continua de salud."
    }
  },
  xenotypeDesc: {
    Baseliner: "Humano estándar sin modificaciones genéticas heredadas.",
    Highmate: "Xenohumano diseñado para la compañía, belleza, carisma y vínculo psíquico. Incapaz de violencia.",
    Neanderthal: "Robusto y fuerte cuerpo a cuerpo, pero de aprendizaje lento y menos ágil mentalmente.",
    Pigskin: "Resistente a la comida cruda y al entorno, aunque con menor precisión manual y de tiro.",
    Waster: "Adaptado a la contaminación y toxinas; depende del consumo periódico de psychite.",
    Yttakin: "Peludo, resistente al frío, fuerte y capaz de invocar animales con Llamada bélica."
  },
  xenogeneDesc: {
    AptitudeRemarkable_Social: { desc: "Enorme talento innato para persuadir, comerciar y relacionarse.", effect: "Aptitud Social +8." },
    AptitudeTerrible_Mining: { desc: "Muy mala predisposición para picar roca y excavar.", effect: "Aptitud Minería -8." },
    AptitudeTerrible_Plants: { desc: "Dificultad notable para sembrar, cuidar o cosechar cultivos.", effect: "Aptitud Plantas -8." },
    Beauty_Beautiful: { desc: "Rasgos armoniosos y extraordinariamente atractivos.", effect: "Belleza +2." },
    Body_Standard: { desc: "Complexión física estándar.", effect: "Rasgo cosmético." },
    Body_Thin: { desc: "Complexión física delgada.", effect: "Rasgo cosmético." },
    Delicate: { desc: "Constitución física más frágil en combate.", effect: "Recibe más daño al ser golpeado." },
    Hair_Grayless: { desc: "Su cabello conserva el color natural y no encanece con la edad.", effect: "Rasgo cosmético." },
    Hair_LongOnly: { desc: "Tiende genéticamente a llevar cabello largo.", effect: "Rasgo cosmético." },
    Hair_SnowWhite: { desc: "Pigmentación de cabello blanco nieve.", effect: "Rasgo cosmético." },
    KindInstinct: { desc: "Predisposición genética a ser amable y evitar insultos.", effect: "Actúa como el rasgo Amable." },
    Libido_High: { desc: "Mayor impulso romántico con su pareja.", effect: "Más probabilidad de relaciones íntimas." },
    MaxTemp_SmallDecrease: { desc: "Soporta algo peor las temperaturas altas.", effect: "Temperatura máxima cómoda reducida." },
    Mood_Sanguine: { desc: "Disposición genética naturalmente alegre.", effect: "Humor base elevado." },
    PsychicAbility_Enhanced: { desc: "Mayor capacidad para interactuar con fenómenos psíquicos.", effect: "Sensibilidad psíquica mejorada." },
    PsychicBonding: { desc: "Puede crear un fuerte vínculo psíquico con su pareja romántica.", effect: "Gran bonus de humor y conciencia cerca de su pareja; penalización si se separan." },
    Skin_Blue: { desc: "Pigmentación de piel en tono azulado.", effect: "Rasgo cosmético." },
    Skin_Purple: { desc: "Pigmentación de piel en tono púrpura.", effect: "Rasgo cosmético." },
    Skin_SheerWhite: { desc: "Pigmentación de piel blanca pálida.", effect: "Rasgo cosmético." },
    ViolenceDisabled: { desc: "Incapacitado genéticamente para atacar o ejercer violencia.", effect: "No puede usar armas ni pelear." }
  },
  bionics: {
    FleshWhip: { label: "Látigo de carne", kind: "flesh", note: "Mutación de carne (Anomalía): reemplaza un brazo por un apéndice orgánico ofensivo de largo alcance." },
    FleshmassLung: { label: "Pulmón de masa carnosa", kind: "flesh", note: "Mutación de carne (Anomalía): pulmón orgánico grotesco que mejora la resistencia a toxinas." },
    MechlinkImplant: { label: "Mechaenlace", kind: "bionic", note: "Implante de Mecanitor: permite gestar y controlar mecanoides de la colonia." },
    PegLeg: { label: "Pata de palo", kind: "wood", note: "Prótesis básica de madera: permite caminar con eficiencia reducida (60%)." },
    PsychicAmplifier: { label: "Psicoenlace", kind: "bionic", note: "Implante psíquico: habilita el uso de psicofoco y psicompoderes (psycasts)." },
    VenomTalon: { label: "Garra venenosa", kind: "bionic", note: "Implante de combate: garra oculta en la mano que inflige veneno cuerpo a cuerpo." },
    WoodenFoot: { label: "Pie de madera", kind: "wood", note: "Prótesis básica de madera: reemplaza un pie perdido con movilidad limitada." }
  },
  xenotypes: {
    Baseliner: "Humano base",
    Highmate: "Highmate",
    Neanderthal: "Neandertal",
    Pigskin: "Pielcerdo",
    Waster: "Yermo",
    Yttakin: "Yttakin"
  },
  xenogenes: {
    AptitudeRemarkable_Social: "Aptitud social notable",
    AptitudeTerrible_Mining: "Aptitud minera terrible",
    AptitudeTerrible_Plants: "Aptitud botánica terrible",
    Beauty_Beautiful: "Belleza deslumbrante",
    Body_Standard: "Cuerpo estándar",
    Body_Thin: "Cuerpo delgado",
    Delicate: "Delicado",
    Hair_Grayless: "Cabello sin canas",
    Hair_LongOnly: "Solo cabello largo",
    Hair_SnowWhite: "Cabello blanco nieve",
    KindInstinct: "Instinto amable",
    Libido_High: "Libido alta",
    MaxTemp_SmallDecrease: "Menor tolerancia al calor",
    Mood_Sanguine: "Ánimo optimista",
    PsychicAbility_Enhanced: "Habilidad psíquica mejorada",
    PsychicBonding: "Vínculo psíquico",
    Skin_Blue: "Piel azul",
    Skin_Purple: "Piel púrpura",
    Skin_SheerWhite: "Piel blanca pura",
    ViolenceDisabled: "Incapaz de violencia"
  },
  royalty: {
    Yeoman: "Escudero"
  },
  creepjoiner: {
    form: { LoneGenius: "Genio solitario" },
    benefit: { Occultist: "Ocultista" },
    downside: { Disturbing: "Inquietante" },
    rejection: { AggressiveRejection: "Rechazo agresivo" },
    aggressive: { Assault: "Asalto" }
  },
  factions: {
    ResearchExpedition: "Expedición de investigación",
    PlayerColony: "Colonia de jugadores"
  },
  backstories: {
    BuddingArtist44: "Artista en ciernes",
    Bully70: "Matón",
    CaveworldTunneler48: "Tunelador cavernario",
    Child27: "Niño",
    ColonyChild59: "Niño de colonia",
    ComaChild93: "Niño en coma",
    CultChild3: "Niño de culto",
    Empath47: "Empático",
    IndworldUrchin73: "Pilluelo industrial",
    MusicalKid86: "Niño musical",
    Pyromaniac18: "Pirómano",
    ShopKid36: "Niño de tienda",
    SicklyChild55: "Niño enfermizo",
    TraumatizedYouth87: "Joven traumatizado",
    UnknownChildhood: "Infancia desconocida",
    VatgrownSoldier8: "Soldado de cubeta",
    WreckageExplorer93: "Explorador de restos",
    Actor72: "Actor",
    Builder96: "Constructor",
    CaveworldIlluminator95: "Iluminador cavernario",
    Colonist97: "Colono",
    DoomsdayPariah18: "Paria del fin del mundo",
    Drifter67: "Vagabundo",
    EscapedConvict90: "Convicto fugado",
    FearfulChef49: "Chef miedoso",
    HearthTender66: "Cuidador del hogar",
    Logger95: "Leñador",
    LoreKeeper51: "Guardián del saber",
    LowWageWorker7: "Obrero mal pagado",
    MedievalLord57: "Señor medieval",
    Ranger96: "Guardabosques",
    UnknownAdulthood: "Adultez desconocida",
    Veterinarian99: "Veterinario"
  }
};

const SKILL_ORDER = Object.keys(ES.skills);

function tr(dict, key, fallback) {
  if (!key) return fallback ?? "";
  return dict[key] ?? fallback ?? key;
}

function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function rawTag(def) {
  return def ? `<span class="raw-def">(${escapeHtml(def)})</span>` : "";
}

function tipAttrs(title, kind, desc, effect = "", kindTone = "") {
  const payload = { title, kind, desc, effect, kindTone };
  return `tabindex="0" data-tip="${escapeHtml(JSON.stringify(payload))}"`;
}

function getTraitInfo(t) {
  const key = `${t.def}:${t.degree || 0}`;
  const base = ES.traits[key] || {
    label: `${t.def}${t.degree ? ` (${t.degree > 0 ? "+" : ""}${t.degree})` : ""}`,
    tone: "neutral"
  };
  const extra = ES.traitDesc[key] || { desc: "Rasgo de personalidad del colono.", effect: "" };
  return { ...base, ...extra };
}

function hasHeavyArmor(pawn) {
  return (pawn.armor || []).some(a => ES.heavyArmor.has(a.def));
}

function hasPowers(pawn) {
  const pw = pawn.powers || {};
  return Boolean(
    (pw.abilities && pw.abilities.length) ||
    (pw.special_hediffs && pw.special_hediffs.length) ||
    (pw.royalty_permits && pw.royalty_permits.length) ||
    (pw.creepjoiner && Object.keys(pw.creepjoiner).length)
  );
}

function getSkillLevel(pawn, skillDef) {
  const sk = (pawn.skills || []).find(s => s.def === skillDef);
  return sk ? sk.level : 0;
}

function getTotalSkills(pawn) {
  return (pawn.skills || []).reduce((acc, s) => acc + (s.level || 0), 0);
}

function getMapKey(pawn) {
  const m = String(pawn.location || "").match(/Mapa\s+(\d+)/i);
  if (m) return `map_${m[1]}`;
  if (pawn.status !== "En mapa") return "world";
  return "other";
}

function getMapLabel(pawn) {
  const m = String(pawn.location || "").match(/Mapa\s+(\d+)/i);
  if (m) return `Mapa ${m[1]}`;
  if (pawn.location === "world:pawnsAlive") return "Mundo (vivo)";
  if (pawn.location === "world:pawnsMothballed") return "Mundo (en espera)";
  if (pawn.location === "world:pawnsDead") return "Fallecido";
  return pawn.location || "Sin mapa";
}

function getInitials(name) {
  const cleaned = String(name || "?").replace(/"[^"]*"/g, "").trim();
  const parts = cleaned.split(/\s+/).filter(Boolean);
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

function avatarColor(pawn) {
  if (pawn.status === "Fallecido") return "background: rgba(240,118,118,0.18); color: #f6a0a0;";
  if (pawn.is_refugee) return "background: rgba(240,179,94,0.16); color: #f0c27c;";
  if (getMapKey(pawn) === "map_0") return "background: rgba(106,167,255,0.2); color: #8ec0ff;";
  if (getMapKey(pawn) === "map_23") return "background: rgba(89,198,235,0.2); color: #84dcf7;";
  return "background: rgba(167,146,247,0.2); color: #c7b8ff;";
}

function iconSvg(kind) {
  if (kind === "weapon") {
    return `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.5 17.5 3 6V3h3l11.5 11.5"/><path d="m13 19 6-6"/><path d="m16 16 4 4"/><path d="m19 21 2-2"/></svg>`;
  }
  if (kind === "helmet") {
    return `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 14a8 8 0 0 1 16 0v3a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-3Z"/><path d="M12 6v6"/></svg>`;
  }
  if (kind === "armor") {
    return `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`;
  }
  if (kind === "utility") {
    return `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="4" width="12" height="16" rx="3"/><path d="M9 9h6M12 9v6"/></svg>`;
  }
  return `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 3h12l3 4-3 3v11H6V10L3 7l3-4Z"/></svg>`;
}

function formatRoleBadges(pawn) {
  const badges = [];
  const r = pawn.role || {};
  if (r.is_faction_leader) {
    badges.push(`<span class="badge badge-royalty">Líder de facción</span>`);
  }
  if (r.custom_title) {
    badges.push(`<span class="badge badge-role">${escapeHtml(r.custom_title)}</span>`);
  }
  if (r.ideo_roles && r.ideo_roles.length) {
    r.ideo_roles.forEach(ir => badges.push(`<span class="badge badge-role">${escapeHtml(ir)}</span>`));
  }
  if (r.royalty_titles && r.royalty_titles.length) {
    r.royalty_titles.forEach(rt => {
      badges.push(`<span class="badge badge-royalty">Realeza: ${escapeHtml(tr(ES.royalty, rt.def))}</span>`);
    });
  }
  if (pawn.is_refugee) {
    badges.push(`<span class="badge badge-refugee">Refugiado temporal</span>`);
  }
  const xeno = pawn.powers?.xenotype;
  if (xeno && xeno !== "Baseliner") {
    const xLabel = tr(ES.xenotypes, xeno);
    const xDesc = ES.xenotypeDesc[xeno] || "Xenotipo genético del colono.";
    badges.push(`<span class="badge badge-xeno has-tip" ${tipAttrs(xLabel, "Xenotipo", xDesc, "", "cj")}>${escapeHtml(xLabel)}</span>`);
  }
  const mapKey = getMapKey(pawn);
  if (mapKey === "map_0") badges.push(`<span class="badge badge-map0">${escapeHtml(getMapLabel(pawn))}</span>`);
  else if (mapKey === "map_23") badges.push(`<span class="badge badge-map23">${escapeHtml(getMapLabel(pawn))}</span>`);
  else if (pawn.status === "Fallecido") badges.push(`<span class="badge badge-dead">${escapeHtml(getMapLabel(pawn))}</span>`);
  else badges.push(`<span class="badge badge-world">${escapeHtml(getMapLabel(pawn))}</span>`);
  return badges.join("");
}

function renderItemRow(item, isWeapon) {
  const name = isWeapon ? tr(ES.weapons, item.def) : tr(ES.armor, item.def);
  const stuff = item.stuff ? tr(ES.stuff, item.stuff) : "";
  const qualityEs = item.quality ? tr(ES.quality, item.quality) : "";
  const isHeavy = !isWeapon && ES.heavyArmor.has(item.def);
  let kind = "cloth";
  if (isWeapon) kind = "weapon";
  else if (ES.helmets.has(item.def)) kind = "helmet";
  else if (ES.utility.has(item.def)) kind = "utility";
  else if (isHeavy) kind = "armor";

  const cls = isWeapon ? "item-row weapon" : (isHeavy ? "item-row armor-heavy" : "item-row");
  const subParts = [];
  if (stuff) subParts.push(stuff);
  if (isHeavy) subParts.push("Protección de combate");
  return `
    <div class="${cls}">
      <div class="item-left">
        <div class="item-icon">${iconSvg(kind)}</div>
        <div class="item-name-wrap">
          <div class="item-name">${escapeHtml(name)}${rawTag(item.def)}</div>
          ${subParts.length ? `<div class="item-sub">${escapeHtml(subParts.join(" · "))}</div>` : ""}
        </div>
      </div>
      <div class="item-right">
        ${qualityEs ? `<span class="q-pill q-${escapeHtml(item.quality)}">${escapeHtml(qualityEs)}</span>` : ""}
        ${item.health != null ? `<span class="hp-pill">HP ${escapeHtml(item.health)}</span>` : ""}
      </div>
    </div>
  `;
}

function sortedArmor(pawn) {
  return [...(pawn.armor || [])].sort((a, b) => {
    const oa = ES.armorSlotOrder[a.def] ?? 99;
    const ob = ES.armorSlotOrder[b.def] ?? 99;
    if (oa !== ob) return oa - ob;
    return a.def.localeCompare(b.def);
  });
}

function renderSkills(pawn) {
  const byDef = Object.fromEntries((pawn.skills || []).map(s => [s.def, s]));
  return `
    <div class="skills-grid">
      ${SKILL_ORDER.map(sdef => {
        const sk = byDef[sdef] || { level: 0, passion: "None" };
        const pct = Math.min(100, Math.round((sk.level / 20) * 100));
        const pClass = sk.passion === "Major" ? "major" : (sk.passion === "Minor" ? "minor" : "");
        const flame = sk.passion === "Major" ? "🔥🔥" : (sk.passion === "Minor" ? "🔥" : "");
        const lvlCls = sk.level >= 12 ? "high" : (sk.level >= 7 ? "mid" : "low");
        return `
          <div class="skill-row">
            <div class="skill-label">
              <span>${escapeHtml(ES.skills[sdef])}</span>
              ${flame ? `<span class="passion" title="${sk.passion === 'Major' ? 'Pasión ardiente' : 'Interés'}">${flame}</span>` : ""}
            </div>
            <span class="skill-lvl ${lvlCls}">${sk.level}</span>
            <div class="skill-bar"><div class="skill-fill ${pClass}" style="width:${pct}%"></div></div>
          </div>
        `;
      }).join("")}
    </div>
  `;
}

function renderPowersTags(pawn, expandGenes = false) {
  const pw = pawn.powers || {};
  const tags = [];
  if (pw.special_hediffs && pw.special_hediffs.length) {
    pw.special_hediffs.forEach(sh => {
      const bio = ES.bionics[sh.def];
      const lbl = bio ? bio.label : sh.def;
      const detail = sh.detail === "Mecanitor" ? " · Mecanitor" : (sh.detail ? ` · ${sh.detail}` : "");
      const info = ES.powerHediffDesc[sh.def] || { desc: bio?.note || "Poder o implante especial.", effect: "" };
      tags.push(`<span class="tag tag-power has-tip" ${tipAttrs(lbl + detail, "Poder", info.desc, info.effect, "power")}>${escapeHtml(lbl + detail)}${rawTag(sh.def)}</span>`);
    });
  }
  if (pw.abilities && pw.abilities.length) {
    pw.abilities.forEach(ab => {
      const isPsy = ab.class === "Psycast";
      const prefix = isPsy ? "Psicompoder: " : "Habilidad: ";
      const nameEs = tr(ES.abilities, ab.def);
      const info = ES.abilityDesc[ab.def] || { desc: "Habilidad especial del colono.", effect: isPsy ? "Psicompoder" : "Habilidad activa" };
      tags.push(`<span class="tag tag-power has-tip" ${tipAttrs(nameEs, isPsy ? "Psicompoder" : "Habilidad", info.desc, info.effect, "power")}>${escapeHtml(prefix + nameEs)}${rawTag(ab.def)}</span>`);
    });
  }
  if (pw.royalty_permits && pw.royalty_permits.length) {
    pw.royalty_permits.forEach(pm => {
      tags.push(`<span class="tag tag-power has-tip" ${tipAttrs(pm, "Permiso real", "Permiso imperial otorgado por un título de la realeza.", "", "power")}>Permiso: ${escapeHtml(pm)}</span>`);
    });
  }
  const cj = pw.creepjoiner || {};
  if (cj.form || cj.benefit || cj.downside) {
    const parts = [];
    if (cj.form) parts.push(`Forma: ${tr(ES.creepjoiner.form, cj.form)}`);
    if (cj.benefit) parts.push(`Ventaja: ${tr(ES.creepjoiner.benefit, cj.benefit)}`);
    if (cj.downside) parts.push(`Contra: ${tr(ES.creepjoiner.downside, cj.downside)}`);
    const cjDesc = "Extraño visitante de Anomalía unido a la colonia. Posee un trasfondo misterioso, una ventaja especial y una desventaja oculta o evidente.";
    const cjFx = [
      cj.rejection ? `Si lo rechazas: ${tr(ES.creepjoiner.rejection, cj.rejection)}` : "",
      cj.aggressive ? `Reacción hostil: ${tr(ES.creepjoiner.aggressive, cj.aggressive)}` : ""
    ].filter(Boolean).join(" · ");
    tags.push(`<span class="tag tag-cj has-tip" ${tipAttrs("Visitante de Anomalía", "CreepJoiner", cjDesc, cjFx || parts.join(" · "), "cj")}>Anomalía · ${escapeHtml(parts.join(" · "))}</span>`);
  }
  if (pw.xenogenes && pw.xenogenes.length) {
    if (expandGenes) {
      pw.xenogenes.forEach(g => {
        const gName = tr(ES.xenogenes, g);
        const gInfo = ES.xenogeneDesc[g] || { desc: "Gen instalado o heredado del xenotipo.", effect: "" };
        tags.push(`<span class="tag has-tip" ${tipAttrs(gName, "Xenogen", gInfo.desc, gInfo.effect, "cj")}>${escapeHtml(gName)}${rawTag(g)}</span>`);
      });
    } else {
      const xLabel = tr(ES.xenotypes, pw.xenotype || "");
      const xDesc = ES.xenotypeDesc[pw.xenotype] || "Conjunto de genes del colono.";
      tags.push(`<span class="tag has-tip" ${tipAttrs(`${pw.xenogenes.length} xenogenes (${xLabel})`, "Genética", xDesc, "Haz clic en «Ver ficha completa» para inspeccionar cada gen.", "cj")}>${pw.xenogenes.length} xenogenes de ${escapeHtml(xLabel)}</span>`);
    }
  }
  return tags.length ? `<div class="tag-list">${tags.join("")}</div>` : `<div class="empty-line">Sin poderes especiales</div>`;
}

function renderTraitsTags(pawn) {
  const trList = pawn.traits || [];
  if (!trList.length) return `<div class="empty-line">Sin rasgos</div>`;
  return `
    <div class="tag-list">
      ${trList.map(t => {
        const info = getTraitInfo(t);
        const cls = info.tone === "pos" ? "tag-pos" : (info.tone === "neg" ? "tag-neg" : "");
        const kindLabel = info.tone === "pos" ? "Positivo" : (info.tone === "neg" ? "Negativo" : "Neutro");
        const kindTone = info.tone === "pos" ? "pos" : (info.tone === "neg" ? "neg" : "");
        return `<span class="tag ${cls} has-tip" ${tipAttrs(info.label, `Rasgo · ${kindLabel}`, info.desc, info.effect, kindTone)}>${escapeHtml(info.label)}${rawTag(t.def)}</span>`;
      }).join("")}
    </div>
  `;
}

function renderBionicsTags(pawn) {
  const list = pawn.bionics || [];
  if (!list.length) return `<div class="empty-line">Ninguno</div>`;
  return `
    <div class="tag-list">
      ${list.map(b => {
        const info = ES.bionics[b.def] || { label: b.def, kind: "bionic", note: "Modificación corporal instalada." };
        const cls = info.kind === "flesh" ? "tag-flesh" : (info.kind === "wood" ? "tag-wood" : "tag-bionic");
        const meta = [];
        if (b.level != null) meta.push(`nv. ${b.level}`);
        if (b.part_index != null) meta.push(`parte #${b.part_index}`);
        const kLbl = info.kind === "flesh" ? "Mutación" : (info.kind === "wood" ? "Prótesis" : "Implante");
        const kTone = info.kind === "flesh" ? "neg" : "power";
        return `<span class="tag ${cls} has-tip" ${tipAttrs(info.label, kLbl, info.note, meta.join(" · "), kTone)}>${escapeHtml(info.label)}${meta.length ? ` (${meta.join(", ")})` : ""}${rawTag(b.def)}</span>`;
      }).join("")}
    </div>
  `;
}

function renderCard(pawn) {
  const armorList = sortedArmor(pawn);
  const armorCount = armorList.length;
  const heavyCount = armorList.filter(a => ES.heavyArmor.has(a.def)).length;
  const child = tr(ES.backstories, pawn.role?.childhood, "—");
  const adult = pawn.role?.adulthood ? tr(ES.backstories, pawn.role.adulthood) : "—";

  return `
    <article class="pawn-card ${pawn.is_refugee ? "is-refugee" : ""}">
      <div class="card-head">
        <div class="avatar" style="${avatarColor(pawn)}">${escapeHtml(getInitials(pawn.name))}</div>
        <div class="head-info">
          <div class="name-row">
            <h2 class="pawn-name">${escapeHtml(pawn.name.replace(/\s*"[^"]*"\s*/g, " ").trim())}</h2>
            ${pawn.nick && !pawn.name.startsWith(pawn.nick) && !pawn.name.endsWith(pawn.nick) ? `<span class="pawn-nick">«${escapeHtml(pawn.nick)}»</span>` : ""}
          </div>
          <div class="meta-badges">${formatRoleBadges(pawn)}</div>
          <div class="backstory-line">Infancia: <strong>${escapeHtml(child)}</strong> · Adultez: <strong>${escapeHtml(adult)}</strong></div>
        </div>
      </div>

      <div class="section-box">
        <h3 class="section-title">Armas <span class="hint">${(pawn.weapons || []).length} equipada(s)</span></h3>
        <div class="items-list">
          ${(pawn.weapons || []).length ? pawn.weapons.map(w => renderItemRow(w, true)).join("") : `<div class="empty-line">Desarmado</div>`}
        </div>
      </div>

      <div class="section-box">
        <h3 class="section-title">
          Armadura y vestimenta
          <span class="hint">${armorCount} pieza(s)${heavyCount ? ` · <span class="armor-bar-note">${heavyCount} de combate</span>` : ""}</span>
        </h3>
        <div class="items-list">
          ${armorCount ? armorList.map(a => renderItemRow(a, false)).join("") : `<div class="empty-line">Sin ropa ni armadura</div>`}
        </div>
      </div>

      <div class="section-box">
        <h3 class="section-title">Habilidades <span class="hint">Total: ${getTotalSkills(pawn)}</span></h3>
        ${renderSkills(pawn)}
      </div>

      <div class="section-box">
        <h3 class="section-title">Poderes y xenotipo</h3>
        ${renderPowersTags(pawn, false)}
      </div>

      <div class="section-box">
        <h3 class="section-title">Rasgos</h3>
        ${renderTraitsTags(pawn)}
      </div>

      <div class="section-box">
        <h3 class="section-title">Biónicos, implantes y prótesis</h3>
        ${renderBionicsTags(pawn)}
      </div>

      <div class="card-foot">
        <span class="raw-id">${escapeHtml(pawn.id)} · ${escapeHtml(pawn.source_file)}</span>
        <button class="detail-btn" data-open-id="${escapeHtml(pawn.id)}">Ver ficha completa</button>
      </div>
    </article>
  `;
}

function renderTable(pawns) {
  return `
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Colono</th>
            <th>Mapa / Rol</th>
            <th>Armas</th>
            <th>Armadura y ropa</th>
            <th>Top habilidades</th>
            <th>Poderes</th>
            <th>Rasgos</th>
            <th>Biónicos</th>
          </tr>
        </thead>
        <tbody>
          ${pawns.map(p => {
            const topSkills = [...(p.skills || [])]
              .sort((a, b) => b.level - a.level)
              .slice(0, 4)
              .map(s => {
                const fl = s.passion === "Major" ? "🔥🔥" : (s.passion === "Minor" ? "🔥" : "");
                return `<span class="mini-chip">${escapeHtml(ES.skills[s.def])}: <strong>${s.level}</strong> ${fl}</span>`;
              }).join("");
            const wHtml = (p.weapons || []).map(w => {
              const q = w.quality ? ` (${tr(ES.quality, w.quality)})` : "";
              return `<div>${escapeHtml(tr(ES.weapons, w.def) + q)}</div>`;
            }).join("") || `<span class="empty-line">Ninguna</span>`;
            const aHtml = sortedArmor(p).map(a => {
              const heavy = ES.heavyArmor.has(a.def);
              const q = a.quality ? ` · ${tr(ES.quality, a.quality)}` : "";
              const st = a.stuff ? ` · ${tr(ES.stuff, a.stuff)}` : "";
              return `<div style="${heavy ? "color:var(--cyan);font-weight:600;" : ""}">${escapeHtml(tr(ES.armor, a.def) + st + q)}</div>`;
            }).join("") || `<span class="empty-line">Ninguna</span>`;
            const bHtml = (p.bionics || []).map(b => escapeHtml((ES.bionics[b.def]?.label || b.def) + (b.level != null ? ` nv.${b.level}` : ""))).join(", ") || "—";
            const pwSpans = [];
            (p.powers?.special_hediffs || []).forEach(s => {
              const lbl = (ES.bionics[s.def]?.label || s.def) + (s.detail ? ` (${s.detail})` : "");
              const info = ES.powerHediffDesc[s.def] || { desc: ES.bionics[s.def]?.note || "", effect: "" };
              pwSpans.push(`<span class="tbl-tip has-tip" ${tipAttrs(lbl, "Poder", info.desc, info.effect, "power")}>${escapeHtml(lbl)}</span>`);
            });
            (p.powers?.abilities || []).forEach(a => {
              const lbl = tr(ES.abilities, a.def);
              const info = ES.abilityDesc[a.def] || { desc: "Habilidad especial.", effect: "" };
              pwSpans.push(`<span class="tbl-tip has-tip" ${tipAttrs(lbl, a.class === "Psycast" ? "Psicompoder" : "Habilidad", info.desc, info.effect, "power")}>${escapeHtml(lbl)}</span>`);
            });
            if (p.powers?.creepjoiner?.benefit) {
              const lbl = `Anomalía: ${tr(ES.creepjoiner.benefit, p.powers.creepjoiner.benefit)}`;
              pwSpans.push(`<span class="tbl-tip has-tip" ${tipAttrs("Visitante de Anomalía", "CreepJoiner", "Extraño visitante con poderes y desventajas especiales.", "", "cj")}>${escapeHtml(lbl)}</span>`);
            }
            const trSpans = (p.traits || []).map(t => {
              const info = getTraitInfo(t);
              const kindTone = info.tone === "pos" ? "pos" : (info.tone === "neg" ? "neg" : "");
              const kindLabel = info.tone === "pos" ? "Positivo" : (info.tone === "neg" ? "Negativo" : "Neutro");
              return `<span class="tbl-tip has-tip" ${tipAttrs(info.label, `Rasgo · ${kindLabel}`, info.desc, info.effect, kindTone)}>${escapeHtml(info.label)}</span>`;
            }).join(" ") || "—";
            return `
              <tr style="cursor:pointer;" data-open-id="${escapeHtml(p.id)}">
                <td>
                  <div class="tbl-name">${escapeHtml(p.name)}</div>
                  <div class="tbl-sub">${escapeHtml(p.id)}</div>
                </td>
                <td><div class="meta-badges" style="margin-top:0;">${formatRoleBadges(p)}</div></td>
                <td><div class="tbl-list">${wHtml}</div></td>
                <td><div class="tbl-list">${aHtml}</div></td>
                <td>${topSkills}</td>
                <td>${pwSpans.length ? pwSpans.join(" ") : "—"}</td>
                <td>${trSpans}</td>
                <td>${bHtml}</td>
              </tr>
            `;
          }).join("")}
        </tbody>
      </table>
    </div>
  `;
}

function openModal(pawnId) {
  const pawn = state.data.pawns.find(p => p.id === pawnId);
  if (!pawn) return;
  const armorList = sortedArmor(pawn);
  const child = tr(ES.backstories, pawn.role?.childhood, "—");
  const adult = pawn.role?.adulthood ? tr(ES.backstories, pawn.role.adulthood) : "—";

  const modal = document.getElementById("modalBody");
  modal.innerHTML = `
    <div class="modal-head">
      <div class="card-head">
        <div class="avatar" style="${avatarColor(pawn)}">${escapeHtml(getInitials(pawn.name))}</div>
        <div>
          <h2 class="pawn-name" style="font-size:1.3rem;">${escapeHtml(pawn.name)}</h2>
          <div class="meta-badges">${formatRoleBadges(pawn)}</div>
          <div class="backstory-line">Infancia: <strong>${escapeHtml(child)}</strong>${rawTag(pawn.role?.childhood)} · Adultez: <strong>${escapeHtml(adult)}</strong>${rawTag(pawn.role?.adulthood)}</div>
        </div>
      </div>
      <button class="close-btn" id="closeModalBtn" aria-label="Cerrar">×</button>
    </div>

    <div class="section-box">
      <h3 class="section-title">Armas</h3>
      <div class="items-list">
        ${(pawn.weapons || []).length ? pawn.weapons.map(w => renderItemRow(w, true)).join("") : `<div class="empty-line">Desarmado</div>`}
      </div>
    </div>

    <div class="section-box">
      <h3 class="section-title">Armadura y vestimenta (${armorList.length} piezas)</h3>
      <div class="items-list">
        ${armorList.length ? armorList.map(a => renderItemRow(a, false)).join("") : `<div class="empty-line">Sin ropa ni armadura</div>`}
      </div>
    </div>

    <div class="section-box">
      <h3 class="section-title">Habilidades completas (Total: ${getTotalSkills(pawn)})</h3>
      ${renderSkills(pawn)}
    </div>

    <div class="section-box">
      <h3 class="section-title">Poderes, xenotipo y xenogenes</h3>
      ${renderPowersTags(pawn, true)}
    </div>

    <div class="section-box">
      <h3 class="section-title">Rasgos</h3>
      ${renderTraitsTags(pawn)}
    </div>

    <div class="section-box">
      <h3 class="section-title">Biónicos, implantes y prótesis</h3>
      ${renderBionicsTags(pawn)}
    </div>

    <div class="card-foot">
      <span>Archivo origen: <code>${escapeHtml(pawn.source_file)}</code> · Ubicación: <code>${escapeHtml(pawn.location)}</code></span>
      ${pawn.quest_tags?.length ? `<span>Misiones: <code>${escapeHtml(pawn.quest_tags.join(", "))}</code></span>` : ""}
    </div>
  `;
  document.getElementById("modalBackdrop").classList.add("open");
  document.getElementById("closeModalBtn").onclick = closeModal;
}

function closeModal() {
  document.getElementById("modalBackdrop").classList.remove("open");
}

const state = {
  data: JSON.parse(document.getElementById("embeddedData").textContent),
  group: "all",
  map: "all",
  sort: "default",
  search: "",
  quick: new Set(),
  view: "cards"
};

function pawnSearchBlob(p) {
  const parts = [
    p.id, p.name, p.nick, p.location, p.source_file,
    p.role?.summary, p.role?.custom_title,
    tr(ES.backstories, p.role?.childhood),
    tr(ES.backstories, p.role?.adulthood),
    tr(ES.xenotypes, p.powers?.xenotype)
  ];
  (p.weapons || []).forEach(w => parts.push(w.def, tr(ES.weapons, w.def), tr(ES.stuff, w.stuff), tr(ES.quality, w.quality)));
  (p.armor || []).forEach(a => parts.push(a.def, tr(ES.armor, a.def), tr(ES.stuff, a.stuff), tr(ES.quality, a.quality)));
  (p.traits || []).forEach(t => parts.push(t.def, getTraitInfo(t).label));
  (p.bionics || []).forEach(b => parts.push(b.def, ES.bionics[b.def]?.label || ""));
  (p.powers?.abilities || []).forEach(ab => parts.push(ab.def, tr(ES.abilities, ab.def)));
  (p.powers?.special_hediffs || []).forEach(sh => parts.push(sh.def, sh.detail, ES.bionics[sh.def]?.label || ""));
  (p.skills || []).forEach(sk => { if (sk.level >= 8) parts.push(ES.skills[sk.def]); });
  if (p.powers?.creepjoiner?.form) parts.push("creepjoiner anomalía genio solitario ocultista inquietante");
  return parts.filter(Boolean).join(" ").toLowerCase();
}

function getFilteredPawns() {
  const q = state.search.trim().toLowerCase();
  let list = state.data.pawns.filter(p => {
    if (state.group === "colonists" && (p.status !== "En mapa" || p.is_refugee)) return false;
    if (state.group === "refugees" && !p.is_refugee) return false;
    if (state.group === "world" && p.status === "En mapa") return false;
    if (state.map !== "all" && getMapKey(p) !== state.map) return false;
    if (state.quick.has("bionics") && !(p.bionics || []).length) return false;
    if (state.quick.has("powers") && !hasPowers(p)) return false;
    if (state.quick.has("heavy_armor") && !hasHeavyArmor(p)) return false;
    if (state.quick.has("no_weapon") && (p.weapons || []).length > 0) return false;
    if (state.quick.has("has_role") && !(p.role?.custom_title || p.role?.royalty_titles?.length || p.role?.ideo_roles?.length)) return false;
    if (q && !pawnSearchBlob(p).includes(q)) return false;
    return true;
  });

  if (state.sort === "default") {
    list.sort((a, b) => {
      const ga = a.status !== "En mapa" ? 2 : (a.is_refugee ? 1 : 0);
      const gb = b.status !== "En mapa" ? 2 : (b.is_refugee ? 1 : 0);
      if (ga !== gb) return ga - gb;
      const ma = getMapKey(a), mb = getMapKey(b);
      if (ma !== mb) return ma.localeCompare(mb);
      return a.name.localeCompare(b.name, "es");
    });
  } else if (state.sort === "total") {
    list.sort((a, b) => getTotalSkills(b) - getTotalSkills(a));
  } else {
    list.sort((a, b) => getSkillLevel(b, state.sort) - getSkillLevel(a, state.sort));
  }
  return list;
}

function renderHeaderAndStats() {
  const f = state.data.faction || {};
  document.getElementById("factionTitle").textContent = f.name ? f.name.replace("elamigos's faction", "Facción de elamigos") : "Facción";
  const fdefEs = tr(ES.factions, f.def, f.def || "");
  document.getElementById("factionSub").textContent = `${fdefEs} · ${f.ref || ""} · ${state.data.pawns.length} registros cargados`;

  const pawns = state.data.pawns;
  const active = pawns.filter(p => p.status === "En mapa" && !p.is_refugee);
  const refugees = pawns.filter(p => p.is_refugee);
  const world = pawns.filter(p => p.status !== "En mapa");
  const withBionics = active.filter(p => (p.bionics || []).length > 0).length;
  const withPowers = active.filter(hasPowers).length;
  const withHeavy = active.filter(hasHeavyArmor).length;
  const map0Count = active.filter(p => getMapKey(p) === "map_0").length;
  const map23Count = active.filter(p => getMapKey(p) === "map_23").length;

  document.getElementById("statsGrid").innerHTML = `
    <div class="stat-card">
      <span class="stat-label">Colonos activos</span>
      <span class="stat-value" style="color:var(--text);">${active.length}</span>
      <span class="stat-note">Mapa 0: ${map0Count} · Mapa 23: ${map23Count}</span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Refugiados temporales</span>
      <span class="stat-value" style="color:var(--accent);">${refugees.length}</span>
      <span class="stat-note">Huéspedes de misión</span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Con armadura de combate</span>
      <span class="stat-value" style="color:var(--cyan);">${withHeavy}</span>
      <span class="stat-note">De ${active.length} colonos activos</span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Con poderes / mecanitor</span>
      <span class="stat-value" style="color:var(--purple);">${withPowers}</span>
      <span class="stat-note">Psycasts, habilidades o anomalías</span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Con biónicos / implantes</span>
      <span class="stat-value" style="color:var(--green);">${withBionics}</span>
      <span class="stat-note">Prótesis, implantes o mutaciones</span>
    </div>
  `;

  const tabs = [
    { id: "all", label: "Todos", count: pawns.length },
    { id: "colonists", label: "Colonos activos", count: active.length },
    { id: "refugees", label: "Refugiados", count: refugees.length }
  ];
  if (world.length) tabs.push({ id: "world", label: "Fuera de mapa / Fallecidos", count: world.length });

  const tabsEl = document.getElementById("groupTabs");
  tabsEl.innerHTML = tabs.map(t => `
    <button class="tab ${state.group === t.id ? "active" : ""}" data-group="${t.id}">
      ${t.label}<span class="count">${t.count}</span>
    </button>
  `).join("");
  tabsEl.querySelectorAll(".tab").forEach(btn => {
    btn.onclick = () => {
      state.group = btn.dataset.group;
      renderAll();
    };
  });

  const maps = [...new Set(pawns.map(getMapKey))].sort();
  const mapSelect = document.getElementById("mapFilter");
  const prev = state.map;
  mapSelect.innerHTML = `<option value="all">Todos los mapas</option>` + maps.map(mk => {
    const lbl = mk === "map_0" ? "Mapa 0" : (mk === "map_23" ? "Mapa 23" : (mk === "world" ? "Fuera de mapa" : mk));
    return `<option value="${mk}">${lbl}</option>`;
  }).join("");
  mapSelect.value = maps.includes(prev) ? prev : "all";
  state.map = mapSelect.value;
}

function renderList() {
  const list = getFilteredPawns();
  document.getElementById("resultCount").textContent = `Mostrando ${list.length} de ${state.data.pawns.length} registros`;

  const out = document.getElementById("mainOutput");
  if (!list.length) {
    out.innerHTML = `<div class="empty-state">No hay colonos que coincidan con los filtros actuales.</div>`;
    return;
  }
  if (state.view === "table") {
    out.innerHTML = renderTable(list);
  } else {
    out.innerHTML = `<div class="cards-grid">${list.map(renderCard).join("")}</div>`;
  }
  out.querySelectorAll("[data-open-id]").forEach(el => {
    el.onclick = () => openModal(el.dataset.openId);
  });
}

function renderAll() {
  renderHeaderAndStats();
  renderList();
}

// Eventos
document.getElementById("searchInput").addEventListener("input", e => {
  state.search = e.target.value;
  renderList();
});
document.getElementById("mapFilter").addEventListener("change", e => {
  state.map = e.target.value;
  renderList();
});
document.getElementById("sortSelect").addEventListener("change", e => {
  state.sort = e.target.value;
  renderList();
});
document.getElementById("quickFilters").querySelectorAll(".chip-filter").forEach(btn => {
  btn.onclick = () => {
    const key = btn.dataset.filter;
    if (state.quick.has(key)) {
      state.quick.delete(key);
      btn.classList.remove("active");
    } else {
      state.quick.add(key);
      btn.classList.add("active");
    }
    renderList();
  };
});
document.querySelectorAll(".view-btn").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll(".view-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    state.view = btn.dataset.view;
    renderList();
  };
});
document.getElementById("toggleRawBtn").onclick = e => {
  document.body.classList.toggle("show-raw");
  e.currentTarget.classList.toggle("active");
};
document.getElementById("modalBackdrop").addEventListener("click", e => {
  if (e.target.id === "modalBackdrop") closeModal();
});
document.addEventListener("keydown", e => {
  if (e.key === "Escape") closeModal();
});
document.getElementById("jsonFileInput").addEventListener("change", async e => {
  const file = e.target.files?.[0];
  if (!file) return;
  try {
    const parsed = JSON.parse(await file.text());
    if (!Array.isArray(parsed.pawns)) throw new Error("Formato no válido");
    state.data = parsed;
    state.group = "all";
    state.map = "all";
    renderAll();
  } catch (err) {
    alert("No se pudo cargar el archivo JSON: " + err.message);
  }
});

// Tooltip flotante instantáneo (mouse y teclado)
const tooltipEl = document.getElementById("floatingTooltip");
let activeTipTarget = null;

function positionTooltip(target) {
  const rect = target.getBoundingClientRect();
  const ttRect = tooltipEl.getBoundingClientRect();
  const pad = 10;
  let left = rect.left + rect.width / 2 - ttRect.width / 2;
  left = Math.max(pad, Math.min(window.innerWidth - ttRect.width - pad, left));
  let top = rect.top - ttRect.height - 9;
  if (top < pad) {
    top = rect.bottom + 9;
  }
  tooltipEl.style.left = `${Math.round(left)}px`;
  tooltipEl.style.top = `${Math.round(top)}px`;
}

function showTooltip(target) {
  const raw = target.getAttribute("data-tip");
  if (!raw) return;
  let data;
  try { data = JSON.parse(raw); } catch { return; }
  const kindCls = data.kindTone ? ` ${data.kindTone}` : "";
  tooltipEl.innerHTML = `
    <div class="tip-head">
      <span class="tip-title">${escapeHtml(data.title)}</span>
      ${data.kind ? `<span class="tip-kind${kindCls}">${escapeHtml(data.kind)}</span>` : ""}
    </div>
    ${data.desc ? `<div class="tip-desc">${escapeHtml(data.desc)}</div>` : ""}
    ${data.effect ? `<div class="tip-effect">${escapeHtml(data.effect)}</div>` : ""}
  `;
  tooltipEl.classList.add("visible");
  tooltipEl.setAttribute("aria-hidden", "false");
  activeTipTarget = target;
  positionTooltip(target);
}

function hideTooltip() {
  tooltipEl.classList.remove("visible");
  tooltipEl.setAttribute("aria-hidden", "true");
  activeTipTarget = null;
}

document.addEventListener("mouseover", e => {
  const target = e.target.closest?.(".has-tip");
  if (target) showTooltip(target);
  else if (activeTipTarget) hideTooltip();
});
document.addEventListener("mouseout", e => {
  const target = e.target.closest?.(".has-tip");
  if (target && !target.contains(e.relatedTarget)) hideTooltip();
});
document.addEventListener("focusin", e => {
  const target = e.target.closest?.(".has-tip");
  if (target) showTooltip(target);
});
document.addEventListener("focusout", e => {
  if (e.target.closest?.(".has-tip")) hideTooltip();
});
window.addEventListener("scroll", () => {
  if (activeTipTarget) positionTooltip(activeTipTarget);
}, true);

renderAll();
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera el visor HTML en español.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().parent / "colonos_elamigos.json",
        help="Archivo JSON generado por parse_elamigos_pawns.py.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "index.html",
        help="Ruta del archivo HTML de salida (por defecto: index.html).",
    )
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    embedded = json.dumps(payload, ensure_ascii=False).replace("</script>", "<\\/script>")
    html = HTML_TEMPLATE.replace("__EMBEDDED_JSON__", embedded)
    args.output.write_text(html, encoding="utf-8")
    print(f"Página generada en: {args.output} ({args.output.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
