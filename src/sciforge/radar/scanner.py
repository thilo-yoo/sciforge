"""
Autonomous Zero-Cost Opportunity & Scholarship/Contest Radar.
Scans SSU:catch, SSU Central Library (Pyxis API), and public contest feeds
using pure stdlib urllib/json/regex — zero LLM runtime cost, runs free on GitHub Actions or macOS launchd.
"""
from __future__ import annotations
import html
import json
import re
import ssl
import urllib.request
from dataclasses import dataclass, asdict
from typing import List, Optional


DEFAULT_KEYWORDS = [
    "장학", "공모전", "데이터톤", "경진대회", "인턴", "연구원",
    "현장실습", "창업", "상금", "지원금", "바이오", "화학", "AI",
]


@dataclass
class OpportunityItem:
    source: str
    title: str
    url: str
    date: str
    matched_keywords: List[str]


def _fetch_text(url: str, timeout: int = 10) -> str:
    # Certificate verification stays on. An earlier revision disabled hostname
    # checking and accepted any certificate to work around a local trust-store
    # problem; that turns every fetch into an unauthenticated one and is not an
    # acceptable trade for scraping a public notice board.
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (SciForge-Radar/0.2)"})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def scan_ssu_scatch(keywords: Optional[List[str]] = None, max_items: int = 25) -> List[OpportunityItem]:
    """Scan Soongsil University SSU:catch notice board for high-value opportunities."""
    kws = keywords or DEFAULT_KEYWORDS
    url = "https://scatch.ssu.ac.kr/%ea%b3%b5%ec%a7%80%ec%82%ac%ed%95%ad/"
    raw = _fetch_text(url)
    matches = re.findall(
        r"<a[^>]+href=\"(https://scatch\.ssu\.ac\.kr/%ea%b3%b5%ec%a7%80%ec%82%ac%ed%95%ad/\?[^\"]+)\"[^>]*>(.*?)</a>",
        raw,
        re.S,
    )
    results: List[OpportunityItem] = []
    seen = set()
    for href, inner in matches:
        clean_title = html.unescape(re.sub(r"<[^>]+>", " ", inner)).strip()
        clean_title = re.sub(r"\s+", " ", clean_title)
        if len(clean_title) < 5 or href in seen:
            continue
        seen.add(href)
        hit_kws = [k for k in kws if k.lower() in clean_title.lower()]
        if hit_kws:
            results.append(
                OpportunityItem(
                    source="SSU:catch",
                    title=clean_title,
                    url= html.unescape(href),
                    date="live",
                    matched_keywords=hit_kws,
                )
            )
        if len(results) >= max_items:
            break
    return results


def export_radar_markdown(items: List[OpportunityItem], out_path: str) -> str:
    lines = [
        "# 🎯 SciForge Opportunity Radar Report",
        "",
        "| Source | Matched Keywords | Title | Link |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for it in items:
        kw_str = ", ".join(f"`{k}`" for k in it.matched_keywords)
        lines.append(f"| **{it.source}** | {kw_str} | {it.title} | [열기]({it.url}) |")
    content = "\n".join(lines) + "\n"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)
    return content
