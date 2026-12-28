"""Render the portfolio's last 365 days for the GitHub profile README."""
import json
from datetime import date, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

DATA = Path(__file__).resolve().parents[1] / "data"
THEMES = {
    "light": ("#1f2328", "#59636e", ["#eff2f5", "#a5f3fc", "#22d3ee", "#0891b2", "#155e75"]),
    "dark": ("#f0f6fc", "#a2adba", ["#212830", "#164e63", "#0e7490", "#06b6d4", "#67e8f9"]),
}


def render(counts, end, theme):
    foreground, muted, colors = THEMES[theme]
    start = end - timedelta(days=364)
    offset = (start.weekday() + 1) % 7
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="800", height="196",
                     viewBox="0 0 800 196", fill=muted,
                     attrib={"font-family": "Arial, sans-serif", "font-size": "12"})

    def label(x, y, text, **attrs):
        ET.SubElement(svg, "text", x=str(x), y=str(y), attrib=attrs).text = text

    def square(x, y, level):
        return ET.SubElement(svg, "rect", x=str(x), y=str(y), width="11", height="11",
                             rx="2", fill=colors[level])

    total = active = 0
    for index in range(365):
        day = start + timedelta(days=index)
        count = counts.get(day.isoformat(), 0)
        total += count
        active += count > 0
        week, weekday = divmod(offset + index, 7)
        x = 49 + week * 14
        if day.day == 1 and week < 51:
            label(x, 51, day.strftime("%b"))
        level = sum(count >= threshold for threshold in (1, 2, 5, 10))
        cell = square(x, 61 + weekday * 14, level)
        ET.SubElement(cell, "title").text = f"{day} · {count} commit{'s' if count != 1 else ''}"

    label(5, 23, f"{total:,} public commits · {active} active days", fill=foreground,
          **{"font-size": "17", "font-weight": "bold"})
    label(788, 23, f"{start:%b %d, %Y} – {end:%b %d, %Y}", **{"text-anchor": "end"})
    for i, name in enumerate(("Mon", "Wed", "Fri")):
        label(5, 85 + i * 28, name)
    label(5, 184, f"All time · {sum(counts.values()):,} commits across {len(counts):,} active days")
    label(635, 184, "Less")
    for i in range(5):
        square(670 + i * 15, 174, i)
    label(750, 184, "More")
    ET.indent(svg)
    ET.ElementTree(svg).write(DATA / f"commits-{theme}.svg", encoding="utf-8")


if __name__ == "__main__":
    snapshot = json.loads((DATA / "github_activity.json").read_text())
    for theme in THEMES:
        render(snapshot["counts"], date.fromisoformat(snapshot["asOf"]), theme)
