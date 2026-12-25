#!/usr/bin/env python3
r"""Bounded Ministry of Ports monthly major-port cargo feasibility probe.

Run from the repository root with Python 3.12:
    py -3.12 .\experiments\source-probes\stage-c\probe_ministry_ports_monthly_cargo.py

One official publication-index GET plus at most two latest distinct Major Ports
monthly-report PDF GETs. Requests are sequential and bounded. No OCR, retries,
archive harvesting, credentials, API keys, or database changes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

try:
    import pypdf
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    pypdf = None
    PdfReader = None

INDEX_URL = "https://shipmin.gov.in/node/2017"
ALLOWED_HOSTS = {"shipmin.gov.in", "www.shipmin.gov.in"}
USER_AGENT = "SupplySentry2-StageC-MinistryPorts-Feasibility/1.0 (academic research)"
TIMEOUT_SECONDS = 45
INDEX_MAX_BYTES = 8 * 1024 * 1024
PDF_MAX_BYTES = 4 * 1024 * 1024
MAX_REPORTS = 2
MAX_REQUESTS = 1 + MAX_REPORTS
REQUEST_PAUSE_SECONDS = 0.6
OUTPUT_ROOT = Path("data/source-experiments/stage-c/ministry-ports-monthly-cargo")
SCRIPT_VERSION = "1.1.1"

MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2,
    "mar": 3, "march": 3, "apr": 4, "april": 4,
    "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9,
    "september": 9, "oct": 10, "october": 10,
    "nov": 11, "november": 11, "dec": 12, "december": 12,
}

PORT_PATTERNS = [
    ("SMP Kolkata", r"SMP\s+Kolkata"),
    ("KDS", r"KDS"),
    ("HDC", r"HDC"),
    ("Paradip", r"Paradip"),
    ("Visakhapatnam", r"Visakhapatnam"),
    ("Kamarajar", r"Kamarajar"),
    ("Chennai", r"Chennai"),
    ("V.O.C.", r"V\.?\s*O\.?\s*C\.?"),
    ("Cochin", r"Cochin"),
    ("New Mangalore", r"New\s+Mangalore"),
    ("Mormugao", r"Mormugao"),
    ("Mumbai", r"Mumbai"),
    ("JNPA", r"J\.?\s*N\.?\s*P\.?\s*A\.?"),
    ("Deendayal", r"Deendayal"),
]
PORT_PATTERN = re.compile(
    r"^\s*(?:(?:\d+)\s+)?(" + "|".join(p for _, p in PORT_PATTERNS) +
    r")\s+(Overseas|Coastal|Total)\b(.*)$",
    re.IGNORECASE,
)
TOTAL_PORT_PATTERN = re.compile(r"^\s*Total\s+(Overseas|Coastal|Total)\b(.*)$", re.IGNORECASE)

COMMODITY_GROUP_PREFIXES = {
    "pol and crude products", "coal", "iron ore", "fertilizer",
    "foodgrains", "other commodities", "container",
}

COMMODITY_PATTERNS = [
    ("Food Grains excluding Pulses", r"Food\s+Grains\s+excluding\s+Pulses"),
    ("Iron Ore Pellets/Fine", r"Iron\s+Ore\s+Pellets?\s*/?\s*Fine"),
    ("Container Tonnes", r"Container\s+Tonnes?"),
    ("Container TEUs", r"TEUs"),
    ("POL Crude", r"POL\s+Crude"),
    ("POL Products", r"POL\s+Products"),
    ("LPG or LNG", r"LPG\s+or\s+LNG"),
    ("Thermal Coal", r"Thermal\s+Coal"),
    ("Coking Coal", r"Coking\s+Coal"),
    ("Other Coal", r"Other\s+Coal"),
    ("FRM-Liquid", r"FRM\s*-\s*Liquid"),
    ("Fertilizer", r"Ferti[\s-]*lizer"),
    ("FRM-Dry", r"FRM\s*-\s*Dry"),
    ("Edible Oil", r"Edible\s+Oil"),
    ("Other Ores", r"Other\s+Ores"),
    ("Pulses", r"Pulses"),
    ("Sugar", r"Sugar"),
    ("Cement", r"Cement"),
    ("Iron and Steel", r"Iron\s+and\s+Steel"),
    ("Project Cargo", r"Project\s+Cargo"),
    ("Other Commodities", r"Other\s+Commodities"),
    ("Total", r"Total"),
]
NUMBER_RE = re.compile(r"(?<![A-Za-z])[-+]?\d[\d,]*(?:\.\d+)?")
EXPECTED_PORTS = [name for name, _ in PORT_PATTERNS]
CATEGORIES = ("Overseas", "Coastal", "Total")
AUTHORITY_PORTS = (
    "SMP Kolkata", "Paradip", "Visakhapatnam", "Kamarajar", "Chennai",
    "V.O.C.", "Cochin", "New Mangalore", "Mormugao", "Mumbai", "JNPA", "Deendayal",
)
TONNE_FIELDS = (
    "same_month_prior_year_tonnes", "current_month_tonnes",
    "ytd_prior_year_tonnes", "ytd_current_tonnes",
)
FIELD_NAMES = (
    "same_month_prior_year_tonnes", "current_month_tonnes", "current_month_share_pct",
    "current_month_vs_prior_year_change_pct", "ytd_prior_year_tonnes", "ytd_current_tonnes",
    "ytd_current_share_pct", "ytd_vs_prior_year_change_pct",
)
TEU_FIELD_NAMES = (
    "same_month_prior_year_teus", "current_month_teus", "current_month_share_pct",
    "current_month_vs_prior_year_change_pct", "ytd_prior_year_teus", "ytd_current_teus",
    "ytd_current_share_pct", "ytd_vs_prior_year_change_pct",
)

REQUEST_LOG: list[dict] = []
WARNINGS: list[str] = []
ERRORS: list[str] = []
STOP_REQUESTS = False


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def allowed_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme == "https" and (parsed.hostname or "").lower() in ALLOWED_HOSTS


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "")
    value = value.replace("\u00a0", " ").replace("\u00ad", "")
    value = value.replace("\u2011", "-").replace("\u2013", "-")
    value = value.replace("\u2014", "-").replace("\u2212", "-")
    return value


def parse_month_year(value: str) -> tuple[int, int] | None:
    match = re.search(
        r"\b(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\b[\s,/-]+(20\d{2})\b",
        value, re.IGNORECASE,
    )
    if not match:
        return None
    month = MONTHS.get(match.group(1).casefold())
    if month is None:
        return None
    return int(match.group(2)), month


class PublicationIndexParser(HTMLParser):
    """Read the server-rendered TRW publication table and its direct PDF links."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[dict] = []
        self.row: dict | None = None
        self.cell: list[str] | None = None
        self.anchor: dict | None = None
        self.page_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "tr":
            self.row = {"cells": [], "anchors": []}
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
        elif tag == "a":
            self.anchor = {"href": attr.get("href"), "parts": []}

    def handle_data(self, data: str) -> None:
        self.page_text.append(data)
        if self.cell is not None:
            self.cell.append(data)
        if self.anchor is not None:
            self.anchor["parts"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.anchor is not None:
            item = {
                "href": self.anchor.get("href"),
                "text": " ".join("".join(self.anchor["parts"]).split()),
            }
            if self.row is not None:
                self.row["anchors"].append(item)
            self.anchor = None
        elif tag in ("td", "th") and self.cell is not None:
            if self.row is not None:
                self.row["cells"].append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.cell is not None:
                self.row["cells"].append(" ".join("".join(self.cell).split()))
                self.cell = None
            self.rows.append(self.row)
            self.row = None
            self.anchor = None


def parse_index(html: str) -> dict:
    parser = PublicationIndexParser()
    parser.feed(html)
    candidates: list[dict] = []
    skipped: list[dict] = []
    for row_no, row in enumerate(parser.rows, start=1):
        cells = row.get("cells") or []
        anchors = row.get("anchors") or []
        row_text = " | ".join(cells)
        all_text = " ".join([row_text] + [a.get("text", "") for a in anchors])
        folded = normalize_text(all_text).casefold()
        if "monthly cargo traffic handled at major" not in folded:
            continue
        if "non-major" in folded or "non major" in folded:
            continue
        period = parse_month_year(all_text)
        download = next(
            (a for a in anchors if "download" in a.get("text", "").casefold()),
            None,
        )
        href = download.get("href") if download else None
        url = urljoin(INDEX_URL, href) if href else None
        item = {
            "index_row_number": row_no,
            "description": cells[1] if len(cells) > 1 else row_text,
            "month_year": f"{period[0]:04d}-{period[1]:02d}" if period else None,
            "listing_month": cells[2] if len(cells) > 2 else None,
            "listing_year": cells[3] if len(cells) > 3 else None,
            "download_url": url,
            "download_link_text": download.get("text") if download else None,
            "row_cells": cells,
        }
        if period is None or url is None:
            skipped.append(item)
        elif not allowed_url(url):
            item["url_error"] = "Download URL is not HTTPS on the official Ministry host."
            skipped.append(item)
        else:
            candidates.append(item)

    candidates.sort(key=lambda x: x["month_year"] or "", reverse=True)
    distinct: list[dict] = []
    duplicates: list[dict] = []
    seen: set[str] = set()
    for item in candidates:
        period = item["month_year"]
        if period in seen:
            duplicates.append(item)
        else:
            seen.add(period)
            distinct.append(item)

    page_text = " ".join(parser.page_text)
    modified = re.search(
        r"Website\s+Last\s+Modified\s+on\s*:\s*(\d{4}-\d{2}-\d{2})",
        normalize_text(page_text), re.IGNORECASE,
    )
    return {
        "index_rows_parsed": len(parser.rows),
        "major_port_monthly_reports_with_direct_download": len(candidates),
        "distinct_monthly_periods": len(distinct),
        "duplicate_period_entries": duplicates,
        "skipped_or_unparsed_major_port_rows": skipped,
        "selected_reports": distinct[:MAX_REPORTS],
        "website_last_modified": modified.group(1) if modified else None,
    }


def request_bytes(name: str, url: str, limit: int) -> tuple[bytes | None, dict]:
    global STOP_REQUESTS
    log = {
        "name": name, "url": url, "requested_at_utc": utc_now(),
        "http_status": None, "content_type": None, "content_length_header": None,
        "response_bytes": 0, "duration_seconds": None, "final_url": None,
        "outcome": None, "error": None,
    }
    REQUEST_LOG.append(log)
    started = perf_counter()
    print(f"\n===== {name} =====")
    print(f"Request UTC: {log['requested_at_utc']}")
    print(f"URL: {url}")

    if len(REQUEST_LOG) > MAX_REQUESTS:
        log["outcome"] = "REQUEST_CAP_EXCEEDED"
        log["error"] = f"Safety cap of {MAX_REQUESTS} GETs exceeded."
        ERRORS.append(log["error"])
        STOP_REQUESTS = True
        return None, log
    if not allowed_url(url):
        log["outcome"] = "URL_BLOCKED"
        log["error"] = "Only HTTPS requests to the official Ministry host are allowed."
        ERRORS.append(f"{name}: {log['error']}")
        STOP_REQUESTS = True
        return None, log

    try:
        request = Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/pdf,application/octet-stream;q=0.9,*/*;q=0.5",
            },
            method="GET",
        )
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            log["http_status"] = response.status
            log["content_type"] = response.headers.get("Content-Type")
            log["content_length_header"] = response.headers.get("Content-Length")
            log["final_url"] = response.geturl()
            if not allowed_url(log["final_url"]):
                log["outcome"] = "REDIRECT_HOST_BLOCKED"
                log["error"] = "Redirect left the official Ministry host."
                ERRORS.append(f"{name}: {log['error']}")
                STOP_REQUESTS = True
                return None, log
            if log["content_length_header"]:
                try:
                    if int(log["content_length_header"]) > limit:
                        log["outcome"] = "CONTENT_LENGTH_LIMIT_EXCEEDED"
                        log["error"] = f"Content-Length exceeds {limit} bytes."
                        ERRORS.append(f"{name}: {log['error']}")
                        return None, log
                except ValueError:
                    pass
            body = response.read(limit + 1)

        log["duration_seconds"] = round(perf_counter() - started, 3)
        log["response_bytes"] = len(body)
        if len(body) > limit:
            log["outcome"] = "RESPONSE_SIZE_LIMIT_EXCEEDED"
            log["error"] = f"Response exceeded {limit} bytes."
            ERRORS.append(f"{name}: {log['error']}")
            return None, log
        log["outcome"] = "HTTP_SUCCESS"
        print(
            f"HTTP {log['http_status']} | Content-Type={log['content_type']} | "
            f"bytes={len(body)} | duration={log['duration_seconds']}s"
        )
        return body, log

    except HTTPError as exc:
        log["http_status"] = exc.code
        log["duration_seconds"] = round(perf_counter() - started, 3)
        log["outcome"] = "HTTP_ERROR"
        log["error"] = str(exc)
        ERRORS.append(f"{name}: HTTP {exc.code}: {exc}")
        print(f"HTTP {exc.code} | {exc}")
        if exc.code in (401, 403, 429):
            STOP_REQUESTS = True
            print("Stopping after access-control or rate-limit response; no retry.")
        return None, log
    except (URLError, TimeoutError, OSError) as exc:
        log["duration_seconds"] = round(perf_counter() - started, 3)
        log["outcome"] = "REQUEST_FAILED"
        log["error"] = f"{type(exc).__name__}: {exc}"
        ERRORS.append(f"{name}: {log['error']}")
        print(f"Request failed | {log['error']}")
        return None, log
    finally:
        time.sleep(REQUEST_PAUSE_SECONDS)


def to_number(token: str) -> int | float:
    cleaned = token.replace(",", "")
    number = float(cleaned) if "." in cleaned else int(cleaned)
    return number


def extract_eight_values(tail: str) -> list[int | float] | None:
    tokens = NUMBER_RE.findall(tail)
    if len(tokens) < 8:
        return None
    try:
        return [to_number(token) for token in tokens[:8]]
    except ValueError:
        return None


def values_dict(values: list[int | float], field_names: tuple[str, ...] = FIELD_NAMES) -> dict:
    return dict(zip(field_names, values))



def _parse_port_table_plain(text: str) -> dict:
    """Parse plain PDF text where port names appear on separate lines."""
    lines = [normalize_text(line).strip() for line in text.splitlines()]
    rows: dict[tuple[str, str], dict] = {}
    total_rows: dict[str, dict] = {}
    duplicate_keys: list[str] = []
    current_port: str | None = None
    in_table = False
    compiled_ports = [
        (name, re.compile(rf"^{pattern}$", re.IGNORECASE))
        for name, pattern in PORT_PATTERNS
    ]

    for line in lines:
        if re.search(r"\bTABLE\s*[-:]?\s*1\b", line, re.IGNORECASE):
            in_table = True
            continue
        if not in_table:
            continue
        if re.search(r"P\s*[- ]\s*Provisional|Source\s*:\s*Major Ports", line, re.IGNORECASE):
            break
        if not line:
            continue

        # In plain extraction, a category and its eight values share one line.
        category_match = re.match(r"^(Overseas|Coastal|Total)\s+(.+)$", line, re.IGNORECASE)
        if category_match:
            category = category_match.group(1).title()
            tail = category_match.group(2).strip()
            if current_port is None or not re.match(r"^[+-]?\d", tail):
                continue
            values = extract_eight_values(tail)
            if values is None:
                continue
            if current_port == "__TOTAL__":
                if category in total_rows:
                    duplicate_keys.append(f"TOTAL:{category}")
                total_rows.setdefault(category, {**values_dict(values), "raw_text": line})
            else:
                key = (current_port, category)
                if key in rows:
                    duplicate_keys.append(f"{current_port}:{category}")
                rows.setdefault(
                    key,
                    {
                        **values_dict(values),
                        "port_name": current_port,
                        "cargo_category": category,
                        "raw_text": line,
                    },
                )
            continue

        if line.casefold() == "total":
            current_port = "__TOTAL__"
            continue

        # The PDF text layer may place the serial number on the same line as
        # the port name, for example "4 Kamarajar" or "12 Deendayal".
        clean_name = re.sub(r"^\d+\s+", "", line).strip()
        matched_port = next(
            (name for name, pattern in compiled_ports if pattern.fullmatch(clean_name)),
            None,
        )
        if matched_port:
            current_port = matched_port

    return {
        "rows": list(rows.values()),
        "total_rows": total_rows,
        "duplicate_keys": sorted(set(duplicate_keys)),
        "duplicate_key_count": len(set(duplicate_keys)),
        "strategy": "plain_stateful",
    }


def _parse_port_table_layout(text: str) -> dict:
    """Parse layout-mode rows, where the port label is vertically merged."""
    lines = [normalize_text(line).rstrip() for line in text.splitlines()]
    records: list[dict] = []
    in_table = False
    compiled_ports = [(name, re.compile(pattern, re.IGNORECASE)) for name, pattern in PORT_PATTERNS]

    for line in lines:
        if re.search(r"\bTABLE\s*[-:]?\s*1\b", line, re.IGNORECASE):
            in_table = True
            continue
        if not in_table:
            continue
        if re.search(r"P\s*[- ]\s*Provisional|Source\s*:\s*Major Ports", line, re.IGNORECASE):
            break

        # Lookahead is intentional: in a global-total row the text can be
        # "Total Coastal <numbers>". The first word is the row-group label;
        # Coastal is the actual category and must be found as an overlapping match.
        row_match = None
        values = None
        for candidate in re.finditer(r"(?=(Overseas|Coastal|Total)\s+(.+)$)", line, re.IGNORECASE):
            tail = candidate.group(2).strip()
            if not re.match(r"^[+-]?\d", tail):
                continue
            parsed = extract_eight_values(tail)
            if parsed is not None:
                row_match = candidate
                values = parsed
                break
        if row_match is None or values is None:
            continue

        prefix = line[:row_match.start()].strip()
        label = next(
            (name for name, pattern in compiled_ports if pattern.search(prefix)),
            None,
        )
        if label is None and re.search(r"\bTotal\s*$", prefix, re.IGNORECASE):
            label = "__TOTAL__"

        records.append(
            {
                "category": row_match.group(1).title(),
                "values": values,
                "label": label,
                "raw_text": line,
            }
        )

    rows: dict[tuple[str, str], dict] = {}
    total_rows: dict[str, dict] = {}
    duplicate_keys: list[str] = []

    # Each port authority is represented by three consecutive category rows:
    # Overseas, Coastal, Total. The port name is printed once in the middle row.
    for position in range(0, len(records) - 2, 3):
        group = records[position:position + 3]
        if [row["category"] for row in group] != list(CATEGORIES):
            continue
        labels = [row["label"] for row in group if row["label"]]
        if not labels:
            continue
        current_port = labels[0]

        for row in group:
            category = row["category"]
            if current_port == "__TOTAL__":
                if category in total_rows:
                    duplicate_keys.append(f"TOTAL:{category}")
                total_rows.setdefault(category, {**values_dict(row["values"]), "raw_text": row["raw_text"]})
            else:
                key = (current_port, category)
                if key in rows:
                    duplicate_keys.append(f"{current_port}:{category}")
                rows.setdefault(
                    key,
                    {
                        **values_dict(row["values"]),
                        "port_name": current_port,
                        "cargo_category": category,
                        "raw_text": row["raw_text"],
                    },
                )

    return {
        "rows": list(rows.values()),
        "total_rows": total_rows,
        "duplicate_keys": sorted(set(duplicate_keys)),
        "duplicate_key_count": len(set(duplicate_keys)),
        "strategy": "layout_triplets",
    }


def parse_port_table(text: str) -> dict:
    """Choose the port parser strategy that extracts the most complete structure."""
    plain = _parse_port_table_plain(text)
    layout = _parse_port_table_layout(text)

    def score(result: dict) -> tuple[int, int, int]:
        return (
            len(result["rows"]),
            len(result["total_rows"]),
            -result["duplicate_key_count"],
        )

    return max((plain, layout), key=score)


def parse_commodity_table(text: str) -> dict:
    """Parse commodity rows, including the separate TEUs measure."""
    lines = [
        line.rstrip()
        for line in normalize_text(text).replace("\r", "\n").splitlines()
    ]
    start = next(
        (
            index for index, line in enumerate(lines)
            if re.search(r"\bTable\s*[-:]?\s*2\s*[:：]", line, re.IGNORECASE)
        ),
        0,
    )
    end = next(
        (
            index for index in range(start + 1, len(lines))
            if re.search(r"\bABBREVATIONS\s+USED\b", lines[index], re.IGNORECASE)
        ),
        len(lines),
    )
    lines = lines[start:end]

    rows: dict[str, dict] = {}
    row_anchors: dict[str, set[int]] = {}
    duplicate_labels: list[str] = []

    for start_line in range(len(lines)):
        for width in (1, 2, 3):
            candidate_lines = [part.strip() for part in lines[start_line:start_line + width] if part.strip()]
            candidate = " ".join(candidate_lines)
            if not candidate:
                continue

            line_spans = []
            offset = 0
            for relative_index, line in enumerate(candidate_lines):
                line_spans.append((offset, offset + len(line), start_line + relative_index))
                offset += len(line) + 1

            for label, pattern in COMMODITY_PATTERNS:
                patterns = [pattern]
                # In layout extraction, "Food Grains excluding" and its
                # numeric values can occupy one line while "Pulses" is printed
                # separately on the next line as a visual continuation.
                if label == "Food Grains excluding Pulses":
                    patterns.append(r"Food\s+Grains\s+excluding(?=\s+[-+]?\d)")

                found = False
                for candidate_pattern in patterns:
                    for match in re.finditer(candidate_pattern, candidate, re.IGNORECASE):
                        tail = candidate[match.end():].strip()
                        if not re.match(r"^[+-]?\d", tail):
                            continue

                        prefix = candidate[:match.start()].strip().casefold()
                        # Do not also count the word "Pulses" at the end of
                        # the Food Grains excluding Pulses label as a separate row.
                        if label == "Pulses" and prefix.endswith("excluding"):
                            continue

                        parsed = extract_eight_values(tail)
                        if parsed is None:
                            continue
                        anchor = next(
                            (
                                line_index for left, right, line_index in line_spans
                                if left <= match.start() < right
                            ),
                            start_line,
                        )
                        anchors = row_anchors.setdefault(label, set())
                        if anchor in anchors:
                            continue
                        if anchors:
                            duplicate_labels.append(label)
                        anchors.add(anchor)
                        numeric_fields = TEU_FIELD_NAMES if label == "Container TEUs" else FIELD_NAMES
                        rows.setdefault(
                            label,
                            {
                                **values_dict(parsed, numeric_fields),
                                "commodity": label,
                                "unit": "TEUs" if label == "Container TEUs" else "tonnes",
                                "raw_text": candidate,
                            },
                        )
                        found = True
                        break
                    if found:
                        break

    return {
        "rows": list(rows.values()),
        "duplicate_labels": sorted(set(duplicate_labels)),
        "duplicate_label_count": len(set(duplicate_labels)),
    }

def find_table_page(page_texts: list[str], table_number: int) -> int | None:
    for index, text in enumerate(page_texts):
        folded = re.sub(r"\s+", " ", normalize_text(text)).casefold()
        table_marker = re.search(rf"\btable\s*[-:]?\s*{table_number}\b", folded)
        if table_number == 1:
            if table_marker and "major port" in folded and "monthly cargo" in folded:
                return index
        elif table_number == 2:
            if table_marker and "commodity" in folded and "cargo" in folded:
                return index
    return None

def reconciliation_port_table(parsed: dict) -> dict:
    row_lookup = {(r["port_name"], r["cargo_category"]): r for r in parsed["rows"]}
    checks: list[dict] = []
    for category in CATEGORIES:
        parent = row_lookup.get(("SMP Kolkata", category))
        kds = row_lookup.get(("KDS", category))
        hdc = row_lookup.get(("HDC", category))
        if not all((parent, kds, hdc)):
            checks.append({"check": f"SMP Kolkata = KDS + HDC ({category})", "status": "NOT_COMPARABLE"})
            continue
        for field in TONNE_FIELDS:
            expected = kds[field] + hdc[field]
            checks.append({
                "check": f"SMP Kolkata = KDS + HDC ({category}, {field})",
                "observed_parent": parent[field], "sum_components": expected,
                "status": "MATCH" if parent[field] == expected else "MISMATCH",
            })

    for category in CATEGORIES:
        aggregate = parsed["total_rows"].get(category)
        authority_rows = [row_lookup.get((port, category)) for port in AUTHORITY_PORTS]
        if aggregate is None or any(row is None for row in authority_rows):
            checks.append({"check": f"Major-port authority totals reconcile ({category})", "status": "NOT_COMPARABLE"})
            continue
        for field in TONNE_FIELDS:
            total = sum(row[field] for row in authority_rows if row is not None)
            checks.append({
                "check": f"Major-port authority totals reconcile ({category}, {field})",
                "observed_total": aggregate[field], "sum_authorities": total,
                "status": "MATCH" if aggregate[field] == total else "MISMATCH",
            })
    return {
        "checks": checks,
        "match_count": sum(c["status"] == "MATCH" for c in checks),
        "mismatch_count": sum(c["status"] == "MISMATCH" for c in checks),
        "not_comparable_count": sum(c["status"] == "NOT_COMPARABLE" for c in checks),
    }


def reconciliation_commodity_table(parsed: dict) -> dict:
    lookup = {r["commodity"]: r for r in parsed["rows"]}
    required = [label for label, _ in COMMODITY_PATTERNS]
    missing = [label for label in required if label not in lookup]
    total = lookup.get("Total")
    checks: list[dict] = []
    if total is None or missing:
        return {
            "status": "NOT_COMPARABLE", "missing_expected_labels": missing,
            "checks": checks,
        }
    tonne_rows = [row for label, row in lookup.items() if label not in ("Total", "Container TEUs")]
    for field in TONNE_FIELDS:
        summed = sum(row[field] for row in tonne_rows)
        checks.append({
            "check": f"Commodity rows sum to total ({field})",
            "observed_total": total[field], "sum_commodity_rows": summed,
            "status": "MATCH" if summed == total[field] else "MISMATCH",
        })
    return {
        "status": "MATCH" if all(c["status"] == "MATCH" for c in checks) else "MISMATCH",
        "missing_expected_labels": missing,
        "checks": checks,
    }



def evaluate_quality_gate(
    title_period: str | None,
    expected_period: str,
    port_result: dict,
    commodity_result: dict,
    port_headers_found: bool,
    commodity_headers_found: bool,
) -> dict:
    """Fail closed when table extraction is incomplete or arithmetic checks cannot run."""
    failures: list[str] = []
    expected_detail_rows = len(EXPECTED_PORTS) * len(CATEGORIES)
    found_keys = {
        (row["port_name"], row["cargo_category"])
        for row in port_result["rows"]
    }
    expected_keys = {
        (port, category)
        for port in EXPECTED_PORTS
        for category in CATEGORIES
    }
    missing = sorted(f"{port}:{category}" for port, category in expected_keys - found_keys)
    port_reconciliation = reconciliation_port_table(port_result)
    commodity_reconciliation = reconciliation_commodity_table(commodity_result)

    if title_period != expected_period:
        failures.append("PDF title period does not match the publication-index period.")
    if not port_headers_found:
        failures.append("Table 1 headers were not confirmed.")
    if len(port_result["rows"]) != expected_detail_rows or missing:
        failures.append(
            f"Table 1 detail rows incomplete: expected {expected_detail_rows}, "
            f"parsed {len(port_result['rows'])}, missing {len(missing)}."
        )
    if set(port_result["total_rows"]) != set(CATEGORIES):
        failures.append("Table 1 aggregate totals incomplete: expected Overseas, Coastal and Total.")
    if port_result.get("duplicate_key_count", 0):
        failures.append("Table 1 contains duplicate port/category rows.")
    if not all(
        (port, category) in found_keys
        for port in ("Chennai", "Kamarajar")
        for category in CATEGORIES
    ):
        failures.append("Chennai and Kamarajar are not both represented separately.")
    if port_reconciliation["mismatch_count"]:
        failures.append("One or more Table 1 arithmetic reconciliations do not match.")
    if port_reconciliation["not_comparable_count"]:
        failures.append("One or more Table 1 arithmetic reconciliations could not be performed.")
    if port_reconciliation["match_count"] != 24:
        failures.append(
            f"Table 1 reconciliation count was {port_reconciliation['match_count']}; expected 24."
        )

    if not commodity_headers_found:
        failures.append("Table 2 headers were not confirmed.")
    if commodity_reconciliation.get("missing_expected_labels"):
        failures.append(
            "Table 2 is missing expected labels: "
            + ", ".join(commodity_reconciliation["missing_expected_labels"])
        )
    if commodity_result.get("duplicate_label_count", 0):
        failures.append("Table 2 contains duplicate commodity labels.")
    if commodity_reconciliation.get("status") != "MATCH":
        failures.append("Table 2 commodity tonnage reconciliation did not pass.")

    return {
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "table1_reconciliation": port_reconciliation,
        "table2_reconciliation": commodity_reconciliation,
    }

def inspect_pdf(body: bytes, entry: dict, pdf_path: Path, text_dir: Path) -> dict:
    if not body.startswith(b"%PDF-"):
        return {"file_integrity": {"pdf_signature_valid": False}, "error": "Downloaded body does not begin with %PDF-."}
    reader = PdfReader(BytesIO(body))
    page_count = len(reader.pages)
    metadata = reader.metadata or {}
    output = {
        "file_integrity": {
            "pdf_signature_valid": True,
            "response_bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "saved_file": str(pdf_path),
        },
        "pdf_metadata": {
            "title": str(metadata.title) if metadata.title else None,
            "author": str(metadata.author) if metadata.author else None,
            "creator": str(metadata.creator) if metadata.creator else None,
            "producer": str(metadata.producer) if metadata.producer else None,
        },
        "page_count": page_count,
        "period_from_index": entry["month_year"],
        "extraction": {},
    }

    for mode in ("layout", "plain"):
        page_texts = []
        extraction_errors = {}
        for page_no, page in enumerate(reader.pages, start=1):
            try:
                if mode == "layout":
                    text = page.extract_text(extraction_mode="layout") or ""
                else:
                    text = page.extract_text() or ""
                page_texts.append(text)
            except Exception as exc:  # retain diagnostics, do not hide parser failures
                page_texts.append("")
                extraction_errors[str(page_no)] = f"{type(exc).__name__}: {exc}"

        full_text = "\n\n".join(page_texts)
        text_path = text_dir / f"{entry['month_year']}-{mode}.txt"
        text_path.write_text(full_text, encoding="utf-8")
        table1_page = find_table_page(page_texts, 1)
        table2_page = find_table_page(page_texts, 2)
        if table1_page is None and page_count >= 9:
            table1_page = 8
        if table2_page is None and page_count >= 10:
            table2_page = 9
        table1_text = page_texts[table1_page] if table1_page is not None else ""
        table2_text = page_texts[table2_page] if table2_page is not None else ""
        port_result = parse_port_table(table1_text)
        commodity_result = parse_commodity_table(table2_text)
        output["extraction"][mode] = {
            "text_characters_total": len(full_text),
            "extraction_errors": extraction_errors,
            "table1_page_index_zero_based": table1_page,
            "table2_page_index_zero_based": table2_page,
            "table1_headers_found": (
                "major port" in normalize_text(table1_text).casefold()
                and "monthly cargo" in normalize_text(table1_text).casefold()
                and "overseas" in normalize_text(table1_text).casefold()
                and "coastal" in normalize_text(table1_text).casefold()
            ),
            "table2_headers_found": (
                "commodity" in normalize_text(table2_text).casefold()
                and "cargo" in normalize_text(table2_text).casefold()
                and "tonnes" in normalize_text(table2_text).casefold()
            ),
            "port_rows_parsed": len(port_result["rows"]),
            "port_total_rows_parsed": len(port_result["total_rows"]),
            "commodity_rows_parsed": len(commodity_result["rows"]),
            "port_parse": port_result,
            "commodity_parse": commodity_result,
            "text_file": str(text_path),
        }


    def mode_score(item: dict, mode: str) -> tuple[int, int, int, int, int, int]:
        port_result = item["port_parse"]
        commodity_result = item["commodity_parse"]
        port_recon = reconciliation_port_table(port_result)
        commodity_recon = reconciliation_commodity_table(commodity_result)
        complete = (
            len(port_result["rows"]) == len(EXPECTED_PORTS) * len(CATEGORIES)
            and set(port_result["total_rows"]) == set(CATEGORIES)
            and port_result.get("duplicate_key_count", 0) == 0
            and port_recon["mismatch_count"] == 0
            and port_recon["not_comparable_count"] == 0
            and port_recon["match_count"] == 24
            and commodity_recon.get("status") == "MATCH"
            and commodity_result.get("duplicate_label_count", 0) == 0
        )
        return (
            int(complete),
            port_recon["match_count"],
            int(commodity_recon.get("status") == "MATCH"),
            len(port_result["rows"]),
            len(commodity_result["rows"]),
            int(mode == "layout"),
        )

    selected_mode = max(
        output["extraction"],
        key=lambda mode: mode_score(output["extraction"][mode], mode),
    )
    selected = output["extraction"][selected_mode]

    selected_port = selected["port_parse"]
    selected_commodity = selected["commodity_parse"]

    first_page_layout = output["extraction"]["layout"]
    first_page = first_page_layout
    # Document title and report period are checked independently of the listing.
    first_text = reader.pages[0].extract_text() or "" if page_count else ""
    period_match = re.search(
        r"CARGO\s+HANDLING\s+STATUS\s+FOR\s+MAJOR\s+PORTS\s+DURING\s+([A-Za-z]+)\s+(20\d{2})",
        normalize_text(first_text), re.IGNORECASE,
    )
    title_period = None
    if period_match:
        month = MONTHS.get(period_match.group(1).casefold())
        if month:
            title_period = f"{int(period_match.group(2)):04d}-{month:02d}"

    port_lookup = {(r["port_name"], r["cargo_category"]): r for r in selected_port["rows"]}
    pilot: dict[str, dict] = {}
    for port in ("Chennai", "Kamarajar"):
        rows = {}
        for category in CATEGORIES:
            row = port_lookup.get((port, category))
            rows[category] = {
                "same_month_prior_year_tonnes": row.get("same_month_prior_year_tonnes") if row else None,
                "current_month_tonnes": row.get("current_month_tonnes") if row else None,
                "current_month_share_pct": row.get("current_month_share_pct") if row else None,
                "current_month_vs_prior_year_change_pct": row.get("current_month_vs_prior_year_change_pct") if row else None,
                "ytd_current_tonnes": row.get("ytd_current_tonnes") if row else None,
                "ytd_vs_prior_year_change_pct": row.get("ytd_vs_prior_year_change_pct") if row else None,
            }
        pilot[port] = rows

    expected_keys = {(port, category) for port in EXPECTED_PORTS for category in CATEGORIES}
    found_keys = {(r["port_name"], r["cargo_category"]) for r in selected_port["rows"]}
    missing = sorted([f"{p}:{c}" for p, c in expected_keys - found_keys])
    duplicate_labels = list(selected_port.get("duplicate_keys", []))
    port_recon = reconciliation_port_table(selected_port)
    commodity_recon = reconciliation_commodity_table(selected_commodity)
    table2_names = [r["commodity"] for r in selected_commodity["rows"]]
    material_terms = ("lithium", "nickel", "cobalt", "graphite", "copper", "rare earth", "manganese", "battery")
    table2_folded = normalize_text(selected.get("text_file", "") + " " + (reader.pages[selected["table2_page_index_zero_based"]].extract_text() if selected["table2_page_index_zero_based"] is not None else "")).casefold()
    explicit_material_mentions = [term for term in material_terms if term in table2_folded]


    quality_gate = evaluate_quality_gate(
        title_period=title_period,
        expected_period=entry["month_year"],
        port_result=selected_port,
        commodity_result=selected_commodity,
        port_headers_found=selected["table1_headers_found"],
        commodity_headers_found=selected["table2_headers_found"],
    )

    output["data_quality"] = {
        "selected_extraction_mode": selected_mode,
        "quality_gate": quality_gate,
        "title_period": title_period,
        "index_and_title_period_match": title_period == entry["month_year"],
        "port_table": {
            "expected_port_labels": EXPECTED_PORTS,
            "expected_detail_rows": len(EXPECTED_PORTS) * len(CATEGORIES),
            "parsed_detail_rows": len(selected_port["rows"]),
            "missing_port_category_rows": missing,
            "duplicate_port_category_rows": duplicate_labels,
            "parsed_total_rows": sorted(selected_port["total_rows"].keys()),
            "pilot_ports_separate": all(
                (port, category) in port_lookup
                for port in ("Chennai", "Kamarajar") for category in CATEGORIES
            ),
            "pilot_ports": pilot,
            "reconciliation": port_recon,
            "hierarchy_note": "SMP Kolkata is an aggregate; KDS and HDC are its components. Do not sum SMP Kolkata together with KDS and HDC as independent authorities.",
        },
        "commodity_table": {
            "parsed_row_labels": table2_names,
            "parsed_commodity_rows_excluding_total": len([x for x in table2_names if x != "Total"]),
            "missing_expected_labels": commodity_recon.get("missing_expected_labels", []),
            "reconciliation": commodity_recon,
            "explicit_critical_material_terms_in_table": explicit_material_mentions,
            "scope_note": "The commodity table is aggregate across Major Ports; it has no port dimension and does not allocate commodity volumes to Chennai or Kamarajar.",
        },
    }
    return output



def parser_self_test() -> dict:
    """Small structural fixtures model the Ministry's real PDF text layout."""
    row = "100 110 1 10 1000 1100 1 10"
    port_sample = (
        "TABLE-1 : Major Port-wise Monthly Cargo handled\n"
        "1\nSMP Kolkata\n"
        f"Overseas {row}\nCoastal {row}\nTotal {row}\n"
        "KDS\nOverseas 40 50 1 25 400 500 1 25\n"
        "Coastal 60 70 1 16.67 600 700 1 16.67\n"
        "Total 100 120 1 20 1000 1200 1 20\n"
        "HDC\nOverseas 60 60 1 0 600 600 1 0\n"
        "Coastal 40 40 1 0 400 400 1 0\n"
        "Total 100 100 1 0 1000 1000 1 0\n"
        "4 Kamarajar\n"
        "Overseas 1000 1100 1 10 10000 11000 1 10\n"
        "Coastal 2000 2100 1 5 20000 21000 1 5\n"
        "Total 3000 3200 1 6.67 30000 32000 1 6.67\n"
        "5 Chennai\n"
        "Overseas 3000 3100 1 3.33 30000 31000 1 3.33\n"
        "Coastal 4000 4100 1 2.5 40000 41000 1 2.5\n"
        "Total 7000 7200 1 2.86 70000 72000 1 2.86\n"
        "Total\n"
        "Overseas 4000 4200 1 5 40000 42000 1 5\n"
        "Coastal 6000 6200 1 3.33 60000 62000 1 3.33\n"
        "Total 10000 10400 1 4 100000 104000 1 4\n"
        "P-Provisional A-Advanced Estimates\n"
    )
    commodity_sample = (
        "Table-2: Commodity-Wise Cargo handled by Major Ports\n"
        "Food Grains excluding Pulses 1 2 3 4 5 6 7 8\n"
        "Edible Oil 11 12 13 14 15 16 17 18\n"
        "Other Commodities 21 22 23 24 25 26 27 28\n"
        "Pulses 31 32 33 34 35 36 37 38\n"
        "Container Container Tonnes 41 42 43 44 45 46 47 48 "
        "TEUs 51 52 53 54 55 56 57 58\n"
        "Total 92 104 3 4 100 110 4 5\n"
    )
    parsed_ports = parse_port_table(port_sample)
    parsed_commodities = parse_commodity_table(commodity_sample)
    port_lookup = {
        (item["port_name"], item["cargo_category"]): item
        for item in parsed_ports["rows"]
    }
    commodity_lookup = {item["commodity"]: item for item in parsed_commodities["rows"]}
    passed = (
        len(parsed_ports["rows"]) == 15
        and set(parsed_ports["total_rows"]) == set(CATEGORIES)
        and port_lookup.get(("Kamarajar", "Total"), {}).get("current_month_tonnes") == 3200
        and "Container Tonnes" in commodity_lookup
        and commodity_lookup.get("Container TEUs", {}).get("same_month_prior_year_teus") == 51
        and commodity_lookup.get("Food Grains excluding Pulses", {}).get("same_month_prior_year_tonnes") == 1
        and commodity_lookup.get("Pulses", {}).get("same_month_prior_year_tonnes") == 31
        and commodity_lookup.get("Other Commodities", {}).get("same_month_prior_year_tonnes") == 21
        and parsed_commodities["duplicate_label_count"] == 0
    )
    return {
        "status": "PASS" if passed else "FAIL",
        "port_detail_rows_parsed": len(parsed_ports["rows"]),
        "port_aggregate_rows_parsed": len(parsed_ports["total_rows"]),
        "commodity_rows_parsed": len(parsed_commodities["rows"]),
        "container_teus_separate_check": (
            "PASS"
            if commodity_lookup.get("Container TEUs", {}).get("same_month_prior_year_tonnes") == 51
            else "FAIL"
        ),
    }

def main() -> int:
    global STOP_REQUESTS
    parser = argparse.ArgumentParser(description="Bounded Ministry major-port monthly cargo probe.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_ROOT)
    args = parser.parse_args()

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = args.output_dir / f"run_{run_id}"
    pdf_dir = run_dir / "pdfs"
    text_dir = run_dir / "extracted-text"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    text_dir.mkdir(parents=True, exist_ok=True)
    started = utc_now()

    print("SupplySentry2 | Ministry of Ports monthly major-port cargo feasibility probe")
    print(f"Run ID: {run_id}")
    print(f"Started UTC: {started}")
    print(f"pypdf version: {getattr(pypdf, '__version__', 'not-installed')}")
    print("Requests: one official publication index + at most two latest distinct Major Ports PDFs")
    print("No login, API key, retries, pagination, OCR, non-major-port downloads or database changes.")
    print(f"Output: {run_dir}")

    if PdfReader is None:
        print("\nERROR: pypdf is not installed for this Python interpreter.")
        print(r"Run: py -3.12 -m pip install -r .\experiments\source-probes\stage-c\requirements-ministry-ports.txt")
        return 2

    self_test = parser_self_test()
    if self_test["status"] != "PASS":
        ERRORS.append("Internal parser self-test failed.")
        print(f"Parser self-test: {self_test}")
        return 2

    html_bytes, _ = request_bytes("Official Ministry TRW publication index", INDEX_URL, INDEX_MAX_BYTES)
    index_data = None
    documents: list[dict] = []
    if html_bytes is not None and not STOP_REQUESTS:
        html = html_bytes.decode("utf-8", errors="replace")
        index_data = parse_index(html)
        print("\n===== PUBLICATION INDEX SUMMARY =====")
        print(f"HTML table rows parsed: {index_data['index_rows_parsed']}")
        print(f"Major-port monthly reports with direct PDF: {index_data['major_port_monthly_reports_with_direct_download']}")
        print(f"Distinct monthly periods: {index_data['distinct_monthly_periods']}")
        print(f"Website last modified: {index_data['website_last_modified']}")
        print(f"Selected reports: {len(index_data['selected_reports'])}")
        for item in index_data["selected_reports"]:
            print(f"  {item['month_year']} | {item['description']} | {item['download_link_text']}")

        if not index_data["selected_reports"]:
            ERRORS.append("No eligible Major Ports monthly PDF was found on the official publication index.")
        for entry in index_data["selected_reports"]:
            if STOP_REQUESTS:
                break
            period = entry["month_year"]
            body, log = request_bytes(
                f"Major Ports monthly cargo PDF — {period}",
                entry["download_url"],
                PDF_MAX_BYTES,
            )
            result = {
                "index_entry": entry,
                "http_metadata": log,
            }
            if body is not None:
                pdf_path = pdf_dir / f"major-ports-cargo-{period}.pdf"
                pdf_path.write_bytes(body)
                try:
                    result["inspection"] = inspect_pdf(body, entry, pdf_path, text_dir)
                    dq = result["inspection"].get("data_quality", {})
                    pilot = dq.get("port_table", {}).get("pilot_ports", {})
                    chennai = pilot.get("Chennai", {}).get("Total", {}).get("current_month_tonnes")
                    kamarajar = pilot.get("Kamarajar", {}).get("Total", {}).get("current_month_tonnes")
                    print(
                        f"PDF {period}: {result['inspection'].get('page_count')} page(s) | "
                        f"signature={result['inspection'].get('file_integrity', {}).get('pdf_signature_valid')} | "
                        f"title_period={dq.get('title_period')} | "
                        f"port_rows={dq.get('port_table', {}).get('parsed_detail_rows')} | "
                        f"commodity_rows={dq.get('commodity_table', {}).get('parsed_commodity_rows_excluding_total')} | "
                        f"quality_gate={dq.get('quality_gate', {}).get('status')} | "
                        f"Chennai total tonnes={chennai} | Kamarajar total tonnes={kamarajar}"
                    )
                except Exception as exc:
                    result["inspection_error"] = f"{type(exc).__name__}: {exc}"
                    ERRORS.append(f"{period}: PDF inspection failed: {result['inspection_error']}")
                    print(f"PDF inspection failed | {result['inspection_error']}")
            documents.append(result)


    failed_quality_reports = [
        {
            "period": document.get("index_entry", {}).get("month_year"),
            "failures": document.get("inspection", {}).get("data_quality", {}).get("quality_gate", {}).get("failures", []),
        }
        for document in documents
        if document.get("inspection", {}).get("data_quality", {}).get("quality_gate", {}).get("status") != "PASS"
    ]
    quality_gate_summary = {
        "status": "PASS" if documents and not failed_quality_reports and not ERRORS else "FAIL",
        "reports_checked": sum(1 for document in documents if "inspection" in document),
        "failed_reports": failed_quality_reports,
    }
    for failed in failed_quality_reports:
        WARNINGS.append(
            f"{failed['period']}: data-quality gate failed: " + "; ".join(failed["failures"])
        )

    summary = {
        "source": "Ministry of Ports, Shipping and Waterways — Monthly Cargo Traffic handled at Major Ports",
        "run_id": run_id,
        "script_version": SCRIPT_VERSION,
        "started_at_utc": started,
        "pypdf_version": getattr(pypdf, "__version__", None),
        "request_policy": {
            "max_requests": MAX_REQUESTS,
            "timeout_seconds": TIMEOUT_SECONDS,
            "index_max_bytes": INDEX_MAX_BYTES,
            "pdf_max_bytes_each": PDF_MAX_BYTES,
            "max_distinct_monthly_reports": MAX_REPORTS,
            "requests_sequential": True,
            "automatic_retries": False,
            "pagination": False,
            "ocr": False,
            "download_non_major_ports": False,
            "database_changes": False,
        },
        "index_url": INDEX_URL,
        "parser_self_test": self_test,
        "quality_gate": quality_gate_summary,
        "index": index_data,
        "request_log": REQUEST_LOG,
        "documents": documents,
        "warnings": WARNINGS,
        "errors": ERRORS,
    }
    summary_path = run_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n===== FINAL SUMMARY =====")
    print(f"Requests made: {len(REQUEST_LOG)} / {MAX_REQUESTS}")
    print(f"Distinct reports selected: {len(index_data['selected_reports']) if index_data else 0}")
    print(f"PDFs successfully inspected: {sum(1 for d in documents if 'inspection' in d)}")
    print(f"Data quality gate: {quality_gate_summary['status']}")
    if quality_gate_summary["failed_reports"]:
        for failed in quality_gate_summary["failed_reports"]:
            print(f"  {failed['period']}: " + "; ".join(failed["failures"]))
    print(f"Warnings: {len(WARNINGS)}")
    print(f"Errors: {len(ERRORS)}")
    print(f"Summary: {summary_path}")
    print(f"Downloaded PDFs: {pdf_dir}")
    print(f"Extracted text: {text_dir}")
    print("Monthly cargo statistics are aggregate estimates, not real-time vessel or shipment records.")
    return 0 if not ERRORS and quality_gate_summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
