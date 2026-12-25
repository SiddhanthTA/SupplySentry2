#!/usr/bin/env python3
r"""Bounded IPA daily vessel-position report feasibility probe.

Run from the repository root with Python 3.12:
    py -3.12 .\experiments\source-probes\stage-c\probe_ipa_vessel_position.py

The probe fetches the official IPA reports index once, then downloads at most
five latest distinct dated vessel-position PDFs. It performs no pagination,
bulk archive download, OCR, login, retries, or database changes. PDF text is
read with pypdf and the original PDFs are retained locally for audit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import unicodedata
from datetime import date, datetime, timezone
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
except ImportError:  # pragma: no cover - exercised on an unprepared user machine
    pypdf = None
    PdfReader = None

INDEX_URL = "https://ipa.org.in/reports-statistics"
ALLOWED_HOSTS = {"ipa.org.in", "www.ipa.org.in"}
USER_AGENT = "SupplySentry2-StageC-IPA-Feasibility/1.0 (academic research)"
TIMEOUT_SECONDS = 35
INDEX_MAX_BYTES = 5 * 1024 * 1024
PDF_MAX_BYTES = 1_500_000
MAX_REPORTS = 5
MAX_REQUESTS = 1 + MAX_REPORTS
REQUEST_PAUSE_SECONDS = 0.6
OUTPUT_ROOT = Path("data/source-experiments/stage-c/ipa-vessel-position")

PORT_ALIASES = {
    "Kolkata Dock System": ("kolkata dock system",),
    "Haldia Dock Complex": ("haldia dock complex",),
    "Paradip": ("paradip",),
    "Visakhapatnam": ("visakhapatnam", "vishakhapatnam"),
    "Kamarajar": ("kamarajar", "kamarajar port"),
    "Chennai": ("chennai",),
    "V.O.Chidambaranar": (
        "v.o.chidambaranar",
        "v. o. chidambaranar",
        "vo chidambaranar",
        "voc port",
    ),
    "Cochin": ("cochin", "kochi"),
    "New Mangalore": ("new mangalore",),
    "Mormugao": ("mormugao",),
    "Mumbai": ("mumbai",),
    "J.N.P.A": ("j.n.p.a.", "j.n.p.a", "j n p a", "jnpa"),
    "Deendayal": ("deendayal", "kandla"),
}
SORTED_PORT_ALIASES = sorted(
    ((alias, canonical) for canonical, aliases in PORT_ALIASES.items() for alias in aliases),
    key=lambda item: len(item[0]),
    reverse=True,
)

REQUEST_LOG: list[dict] = []
ERRORS: list[str] = []
WARNINGS: list[str] = []
STOP_REQUESTS = False


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def safe_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme == "https" and (parsed.hostname or "").lower() in ALLOWED_HOSTS


def parse_english_date(value: str | None) -> date | None:
    if not value:
        return None
    month_map = {
        "jan": 1, "january": 1,
        "feb": 2, "february": 2,
        "mar": 3, "march": 3,
        "apr": 4, "april": 4,
        "may": 5,
        "jun": 6, "june": 6,
        "jul": 7, "july": 7,
        "aug": 8, "august": 8,
        "sep": 9, "sept": 9, "september": 9,
        "oct": 10, "october": 10,
        "nov": 11, "november": 11,
        "dec": 12, "december": 12,
    }
    match = re.search(
        r"(?<!\d)(\d{1,2})\s+([A-Za-z]+),?\s+(\d{4})(?!\d)",
        value,
        flags=re.IGNORECASE,
    )
    if not match:
        return None
    day_number = int(match.group(1))
    month_number = month_map.get(match.group(2).casefold())
    year_number = int(match.group(3))
    if month_number is None:
        return None
    try:
        return date(year_number, month_number, day_number)
    except ValueError:
        return None


def parse_as_on_date(value: str | None) -> date | None:
    if not value:
        return None
    match = re.search(
        r"\bas[\s_()-]*on[\s_-]*(\d{1,2})[\s_-]+([A-Za-z]+)[\s_-]+(\d{4})\b",
        value,
        flags=re.IGNORECASE,
    )
    if match:
        return parse_english_date(
            f"{match.group(1)} {match.group(2)} {match.group(3)}"
        )
    return parse_english_date(value)


class ReportIndexParser(HTMLParser):
    """Extract report table rows and links from the server-rendered IPA page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[dict] = []
        self.current_row: dict | None = None
        self.current_cell: list[str] | None = None
        self.current_anchor: dict | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = dict(attrs)
        if tag == "tr":
            self.current_row = {"cells": [], "anchors": []}
        elif tag in ("td", "th") and self.current_row is not None:
            self.current_cell = []
        elif tag == "a" and self.current_row is not None:
            self.current_anchor = {
                "href": attrs_dict.get("href"),
                "text_parts": [],
            }

    def handle_data(self, data: str) -> None:
        if self.current_cell is not None:
            self.current_cell.append(data)
        if self.current_anchor is not None:
            self.current_anchor["text_parts"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.current_anchor is not None:
            anchor = {
                "href": self.current_anchor.get("href"),
                "text": " ".join("".join(self.current_anchor["text_parts"]).split()),
            }
            if self.current_row is not None:
                self.current_row["anchors"].append(anchor)
            self.current_anchor = None
        elif tag in ("td", "th") and self.current_cell is not None:
            cell_text = " ".join("".join(self.current_cell).split())
            if self.current_row is not None:
                self.current_row["cells"].append(cell_text)
            self.current_cell = None
        elif tag == "tr" and self.current_row is not None:
            if self.current_cell is not None:
                cell_text = " ".join("".join(self.current_cell).split())
                self.current_row["cells"].append(cell_text)
                self.current_cell = None
            self.rows.append(self.current_row)
            self.current_row = None
            self.current_anchor = None


def parse_report_index(html: str) -> dict:
    parser = ReportIndexParser()
    parser.feed(html)
    entries: list[dict] = []
    unparsed_daily_rows: list[dict] = []

    for row_number, row in enumerate(parser.rows, start=1):
        cells = row.get("cells") or []
        anchors = row.get("anchors") or []
        row_text = " | ".join(cells)
        daily_text = " ".join([row_text] + [a.get("text", "") for a in anchors])
        folded = daily_text.casefold()
        if "daily" not in folded or "vessel" not in folded or "position" not in folded:
            continue

        title = next(
            (
                a.get("text", "")
                for a in anchors
                if "daily" in a.get("text", "").casefold()
                and "vessel" in a.get("text", "").casefold()
            ),
            cells[1] if len(cells) > 1 else row_text,
        )
        as_on = parse_as_on_date(title) or parse_as_on_date(row_text)
        listing_date = parse_english_date(cells[2] if len(cells) > 2 else None)

        download_anchor = next(
            (
                a for a in anchors
                if "download" in a.get("text", "").casefold()
                or ".pdf" in str(a.get("href") or "").casefold()
                or "page-pdf-file" in str(a.get("href") or "").casefold()
            ),
            None,
        )
        href = download_anchor.get("href") if download_anchor else None
        pdf_url = urljoin(INDEX_URL, href) if href else None

        candidate = {
            "index_row_number": row_number,
            "title": title,
            "as_on_date": as_on.isoformat() if as_on else None,
            "listing_date": listing_date.isoformat() if listing_date else None,
            "download_url": pdf_url,
            "download_link_text": download_anchor.get("text") if download_anchor else None,
            "row_cells": cells,
        }
        if as_on is None or not pdf_url:
            unparsed_daily_rows.append(candidate)
            continue
        if not safe_url(pdf_url):
            candidate["url_error"] = "Download URL is not an HTTPS link on the IPA host."
            unparsed_daily_rows.append(candidate)
            continue
        entries.append(candidate)

    # Newest as-on date first. For duplicate dates retain the first listed
    # direct download and explicitly report the duplicate index entry.
    entries.sort(
        key=lambda item: (item["as_on_date"], item.get("listing_date") or ""),
        reverse=True,
    )
    distinct: list[dict] = []
    seen_dates: set[str] = set()
    duplicates: list[dict] = []
    for entry in entries:
        report_date = entry["as_on_date"]
        if report_date in seen_dates:
            duplicates.append(entry)
            continue
        seen_dates.add(report_date)
        distinct.append(entry)

    return {
        "index_rows_parsed": len(parser.rows),
        "daily_vessel_position_entries_with_direct_pdf": len(entries),
        "daily_vessel_position_rows_skipped_or_unparsed": unparsed_daily_rows,
        "duplicate_as_on_date_entries": duplicates,
        "distinct_dated_reports": distinct,
    }


def get_bytes(name: str, url: str, max_bytes: int) -> tuple[bytes | None, dict]:
    global STOP_REQUESTS

    log = {
        "name": name,
        "url": url,
        "requested_at_utc": utc_now(),
        "http_status": None,
        "content_type": None,
        "content_length_header": None,
        "response_bytes": 0,
        "duration_seconds": None,
        "final_url": None,
        "outcome": None,
        "error": None,
    }
    REQUEST_LOG.append(log)
    started = perf_counter()
    print(f"\n===== {name} =====")
    print(f"Request UTC: {log['requested_at_utc']}")
    print(f"URL: {url}")

    if len(REQUEST_LOG) > MAX_REQUESTS:
        log["outcome"] = "REQUEST_CAP_EXCEEDED"
        log["error"] = f"Safety cap of {MAX_REQUESTS} GET requests exceeded."
        ERRORS.append(log["error"])
        STOP_REQUESTS = True
        return None, log

    if not safe_url(url):
        log["outcome"] = "URL_BLOCKED"
        log["error"] = "Only HTTPS requests to ipa.org.in are permitted."
        ERRORS.append(f"{name}: {log['error']}")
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
            if not safe_url(log["final_url"]):
                log["outcome"] = "REDIRECT_HOST_BLOCKED"
                log["error"] = f"Redirected outside the permitted IPA host: {log['final_url']}"
                ERRORS.append(f"{name}: {log['error']}")
                STOP_REQUESTS = True
                return None, log
            if log["content_length_header"]:
                try:
                    if int(log["content_length_header"]) > max_bytes:
                        log["outcome"] = "CONTENT_LENGTH_LIMIT_EXCEEDED"
                        log["error"] = f"Content-Length exceeds {max_bytes} bytes."
                        ERRORS.append(f"{name}: {log['error']}")
                        return None, log
                except ValueError:
                    pass
            body = response.read(max_bytes + 1)

        log["duration_seconds"] = round(perf_counter() - started, 3)
        log["response_bytes"] = len(body)
        if len(body) > max_bytes:
            log["outcome"] = "RESPONSE_SIZE_LIMIT_EXCEEDED"
            log["error"] = f"Response exceeded {max_bytes} bytes."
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
            print("Stopping after access-control or rate-limit response; no retry will be attempted.")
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


def identify_port_line(line: str) -> tuple[str, str] | None:
    stripped = line.strip()
    folded = re.sub(r"\s+", " ", stripped).casefold()
    for alias, canonical in SORTED_PORT_ALIASES:
        if folded == alias or folded.startswith(alias + " "):
            # Preserve the original substring after the matched alias.
            matched = re.match(re.escape(alias).replace(r"\.", r"\."), folded, flags=re.IGNORECASE)
            if matched:
                remainder = stripped[matched.end():].strip(" \t:-")
            else:
                remainder = stripped[len(alias):].strip(" \t:-")
            return canonical, remainder
    return None


def parse_count_tail(tail: str) -> dict:
    """Parse two leading count cells without inventing a value for blanks."""
    cleaned = tail.strip()
    if not cleaned:
        return {
            "at_berth": None,
            "at_anchorage": None,
            "remark": "",
            "count_parse_status": "NO_COUNT_TEXT",
        }

    number_token = re.compile(r"^(?:\d+|[-–—])$")
    # Layout extraction usually preserves column spacing, which lets us
    # distinguish two numeric cells before the free-text remark.
    cells = [part.strip() for part in re.split(r"\s{2,}", cleaned) if part.strip()]
    if len(cells) >= 2 and number_token.fullmatch(cells[0]) and number_token.fullmatch(cells[1]):
        berth = int(cells[0]) if cells[0].isdigit() else None
        anchorage = int(cells[1]) if cells[1].isdigit() else None
        return {
            "at_berth": berth,
            "at_anchorage": anchorage,
            "remark": " ".join(cells[2:]).strip(),
            "count_parse_status": "TWO_COLUMNS_PARSED",
        }

    tokens = cleaned.split()
    if len(tokens) >= 2 and number_token.fullmatch(tokens[0]) and number_token.fullmatch(tokens[1]):
        berth = int(tokens[0]) if tokens[0].isdigit() else None
        anchorage = int(tokens[1]) if tokens[1].isdigit() else None
        return {
            "at_berth": berth,
            "at_anchorage": anchorage,
            "remark": " ".join(tokens[2:]).strip(),
            "count_parse_status": "TWO_LEADING_VALUES_PARSED",
        }

    if tokens and number_token.fullmatch(tokens[0]):
        return {
            "at_berth": None,
            "at_anchorage": None,
            "remark": cleaned,
            "count_parse_status": "AMBIGUOUS_SINGLE_COUNT",
        }

    return {
        "at_berth": None,
        "at_anchorage": None,
        "remark": cleaned,
        "count_parse_status": "COUNTS_NOT_FOUND",
    }


def parse_vessel_table(text: str) -> dict:
    normalized = unicodedata.normalize("NFKC", text or "")
    normalized = (
        normalized.replace("\u00a0", " ")
        .replace("\u2011", "-")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2212", "-")
    )
    lines = normalized.replace("\r", "\n").splitlines()

    rows: list[dict] = []
    total: dict | None = None
    current: dict | None = None

    def flush_current() -> None:
        nonlocal current
        if current is not None:
            current["remark"] = " ".join(
                part.strip() for part in current.pop("remark_parts") if part.strip()
            ).strip()
            rows.append(current)
            current = None

    for raw_line in lines:
        line = raw_line.rstrip()
        if not line.strip():
            continue

        total_match = re.match(r"^\s*TOTAL\s*:?\s*(.*)$", line, flags=re.IGNORECASE)
        if total_match:
            flush_current()
            total = parse_count_tail(total_match.group(1))
            total["raw_line"] = line.strip()
            continue

        identified = identify_port_line(line)
        if identified:
            flush_current()
            port_name, tail = identified
            values = parse_count_tail(tail)
            current = {
                "port_name": port_name,
                "at_berth": values["at_berth"],
                "at_anchorage": values["at_anchorage"],
                "remark_parts": [values["remark"]] if values["remark"] else [],
                "count_parse_status": values["count_parse_status"],
                "raw_line": line.strip(),
            }
            continue

        if current is not None:
            continuation = line.strip()
            if not continuation:
                continue
            # Some PDF text extractors place count cells on the line after
            # the port label. Use it only when neither count was recovered.
            if current["at_berth"] is None and current["at_anchorage"] is None:
                possible_counts = parse_count_tail(continuation)
                if possible_counts["count_parse_status"] in (
                    "TWO_COLUMNS_PARSED",
                    "TWO_LEADING_VALUES_PARSED",
                ):
                    current["at_berth"] = possible_counts["at_berth"]
                    current["at_anchorage"] = possible_counts["at_anchorage"]
                    current["count_parse_status"] = "COUNTS_ON_CONTINUATION_LINE"
                    if possible_counts["remark"]:
                        current["remark_parts"].append(possible_counts["remark"])
                    continue
            # Ignore repeated page headings/column labels if they appear mid-page.
            low = continuation.casefold()
            if any(
                marker in low
                for marker in (
                    "indian ports association",
                    "daily vessels position",
                    "name of port",
                    "at berth",
                    "at anchorage",
                    "number of vessels",
                    "remark",
                )
            ):
                continue
            current["remark_parts"].append(continuation)

    flush_current()

    seen: set[str] = set()
    duplicate_labels: list[str] = []
    for row in rows:
        if row["port_name"] in seen:
            duplicate_labels.append(row["port_name"])
        seen.add(row["port_name"])

    found_headers = {
        "name_of_port": "name of port" in normalized.casefold(),
        "at_berth": "at berth" in normalized.casefold(),
        "at_anchorage": "at anchorage" in normalized.casefold(),
        "remark": "remark" in normalized.casefold(),
    }
    return {
        "rows": rows,
        "total": total,
        "row_count": len(rows),
        "duplicate_port_labels": duplicate_labels,
        "missing_expected_port_labels": [
            label for label in PORT_ALIASES if label not in seen
        ],
        "header_checks": found_headers,
        "header_check_pass": all(found_headers.values()),
        "text_characters": len(normalized),
        "text_preview": normalized[:1200],
    }


def analyse_report(entry: dict, pdf_bytes: bytes, pdf_path: Path) -> dict:
    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError("Downloaded body does not start with a PDF file signature (%PDF-).")

    reader = PdfReader(BytesIO(pdf_bytes), strict=False)
    page_count = len(reader.pages)
    if page_count == 0:
        raise ValueError("PDF has no pages.")

    page_texts: dict[str, str] = {}
    extraction_errors: dict[str, str] = {}
    page = reader.pages[0]
    for mode in ("layout", "plain"):
        try:
            if mode == "layout":
                extracted = page.extract_text(extraction_mode="layout")
            else:
                extracted = page.extract_text()
            page_texts[mode] = extracted or ""
        except Exception as exc:  # pypdf can report malformed text streams
            extraction_errors[mode] = f"{type(exc).__name__}: {exc}"
            page_texts[mode] = ""

    parsed_by_mode = {
        mode: parse_vessel_table(text)
        for mode, text in page_texts.items()
    }
    def extraction_score(mode: str) -> tuple[int, int, int, int, int]:
        result = parsed_by_mode[mode]
        by_name = {row["port_name"]: row for row in result["rows"]}
        pilot_rows = [by_name.get("Chennai"), by_name.get("Kamarajar")]
        pilot_complete = sum(
            1 for row in pilot_rows
            if row is not None
            and row["at_berth"] is not None
            and row["at_anchorage"] is not None
        )
        complete_rows = sum(
            1 for row in result["rows"]
            if row["at_berth"] is not None and row["at_anchorage"] is not None
        )
        return (
            pilot_complete,
            int(result["header_check_pass"]),
            complete_rows,
            result["row_count"],
            result["text_characters"],
        )

    selected_mode = max(parsed_by_mode, key=extraction_score)
    table = parsed_by_mode[selected_mode]
    pdf_text = page_texts[selected_mode]

    embedded_date = parse_as_on_date(pdf_text)
    title_date = date.fromisoformat(entry["as_on_date"])
    report_date_match = embedded_date == title_date if embedded_date else None

    row_by_name = {row["port_name"]: row for row in table["rows"]}
    chennai = row_by_name.get("Chennai")
    kamarajar = row_by_name.get("Kamarajar")

    count_rows_complete = all(
        row["at_berth"] is not None and row["at_anchorage"] is not None
        for row in table["rows"]
    )
    total = table["total"] or {}
    total_check = {}
    for field in ("at_berth", "at_anchorage"):
        values = [row[field] for row in table["rows"]]
        known_values = [value for value in values if value is not None]
        sum_known = sum(known_values)
        total_value = total.get(field)
        if total_value is None:
            status = "TOTAL_NOT_PARSED"
        elif len(known_values) != len(values):
            status = "PARTIAL_ROWS; SUM_NOT_COMPARABLE"
        elif sum_known == total_value:
            status = "MATCH"
        else:
            status = "MISMATCH"
        total_check[field] = {
            "sum_of_parsed_port_rows": sum_known,
            "rows_with_numeric_values": len(known_values),
            "port_rows_total": len(values),
            "published_total": total_value,
            "status": status,
        }

    quality = {
        "pdf_signature_valid": True,
        "page_count": page_count,
        "page_count_is_one": page_count == 1,
        "embedded_as_on_date": embedded_date.isoformat() if embedded_date else None,
        "title_as_on_date": entry["as_on_date"],
        "title_and_embedded_dates_match": report_date_match,
        "header_check_pass": table["header_check_pass"],
        "header_checks": table["header_checks"],
        "port_rows_parsed": table["row_count"],
        "expected_port_rows": len(PORT_ALIASES),
        "missing_expected_port_labels": table["missing_expected_port_labels"],
        "duplicate_port_labels": table["duplicate_port_labels"],
        "all_port_rows_have_both_counts": count_rows_complete,
        "negative_count_values": [
            {
                "port_name": row["port_name"],
                "field": field,
                "value": row[field],
            }
            for row in table["rows"]
            for field in ("at_berth", "at_anchorage")
            if row[field] is not None and row[field] < 0
        ],
        "total_reconciliation": total_check,
        "pypdf_extraction_errors": extraction_errors,
        "extraction_modes_row_counts": {
            mode: result["row_count"] for mode, result in parsed_by_mode.items()
        },
    }

    metadata = reader.metadata
    return {
        "index_entry": entry,
        "http_metadata": {
            "content_type": entry.get("content_type"),
            "response_bytes": len(pdf_bytes),
            "sha256": hashlib.sha256(pdf_bytes).hexdigest(),
            "saved_file": str(pdf_path),
        },
        "pdf_metadata": {
            "title": str(metadata.title) if metadata and metadata.title else None,
            "author": str(metadata.author) if metadata and metadata.author else None,
            "creator": str(metadata.creator) if metadata and metadata.creator else None,
            "producer": str(metadata.producer) if metadata and metadata.producer else None,
        },
        "extraction": {
            "mode_selected": selected_mode,
            "text_characters": table["text_characters"],
            "extraction_errors": extraction_errors,
        },
        "data_quality": quality,
        "port_rows": table["rows"],
        "published_total": table["total"],
        "pilot_ports": {
            "Chennai": chennai,
            "Kamarajar": kamarajar,
            "both_present_and_distinct": chennai is not None and kamarajar is not None,
        },
        "alternate_extraction_diagnostics": {
            mode: {
                "row_count": result["row_count"],
                "missing_expected_port_labels": result["missing_expected_port_labels"],
                "header_check_pass": result["header_check_pass"],
                "text_preview": result["text_preview"][:500],
            }
            for mode, result in parsed_by_mode.items()
            if mode != selected_mode
        },
    }


def offline_parser_self_test() -> None:
    sample = """Indian Ports Association - Daily Vessels Position
All Ports, (As on 24 Dec 2026)
Name Of Port                At Berth          At Anchorage         Remark
Kamarajar                   6                 1                    Awaiting Berth-1
Chennai                     8                 4                    2 Container Vessels waiting for Agent Confirmation.
TOTAL:                      156               120
"""
    parsed = parse_vessel_table(sample)
    rows = {row["port_name"]: row for row in parsed["rows"]}
    assert parsed["header_check_pass"], "Parser self-test failed: headers not detected."
    assert rows.get("Kamarajar", {}).get("at_berth") == 6, "Parser self-test failed: Kamarajar berth count."
    assert rows.get("Kamarajar", {}).get("at_anchorage") == 1, "Parser self-test failed: Kamarajar anchorage count."
    assert rows.get("Chennai", {}).get("at_berth") == 8, "Parser self-test failed: Chennai berth count."
    assert rows.get("Chennai", {}).get("at_anchorage") == 4, "Parser self-test failed: Chennai anchorage count."
    assert parsed["total"].get("at_berth") == 156, "Parser self-test failed: total berth count."
    assert parsed["total"].get("at_anchorage") == 120, "Parser self-test failed: total anchorage count."


def make_output_dir(base: Path, run_id: str) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    target = base / f"run_{run_id}"
    suffix = 1
    while target.exists():
        target = base / f"run_{run_id}_{suffix:02d}"
        suffix += 1
    (target / "pdfs").mkdir(parents=True)
    return target


def main() -> int:
    global STOP_REQUESTS

    parser = argparse.ArgumentParser(
        description="Run a bounded, read-only IPA daily vessel-position report feasibility sample."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_ROOT,
        help="Base output directory; a timestamped run folder is created inside it.",
    )
    args = parser.parse_args()

    if PdfReader is None:
        print("ERROR: pypdf is not installed for this Python 3.12 interpreter.")
        print("Install the pinned Stage C dependency:")
        print("  py -3.12 -m pip install -r .\\experiments\\source-probes\\stage-c\\requirements-ipa.txt")
        return 2

    try:
        offline_parser_self_test()
    except AssertionError as exc:
        print(f"ERROR: {exc}")
        return 2

    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    output_dir = make_output_dir(args.output_dir, run_id)
    summary = {
        "source": "Indian Ports Association (IPA) Daily Vessel Position reports",
        "run_id": run_id,
        "started_at_utc": started.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "pypdf_version": getattr(pypdf, "__version__", "unknown"),
        "request_policy": {
            "max_requests": MAX_REQUESTS,
            "timeout_seconds": TIMEOUT_SECONDS,
            "index_max_bytes": INDEX_MAX_BYTES,
            "pdf_max_bytes_each": PDF_MAX_BYTES,
            "max_distinct_reports": MAX_REPORTS,
            "requests_sequential": True,
            "automatic_retries": False,
            "pagination": False,
            "ocr": False,
            "database_changes": False,
        },
        "index_url": INDEX_URL,
        "reports_discovered": {},
        "selected_reports": [],
        "report_results": [],
        "request_log": REQUEST_LOG,
        "warnings": WARNINGS,
        "errors": ERRORS,
        "completion": {},
    }

    print("SupplySentry2 | IPA Stage C bounded daily vessel-position probe")
    print(f"Run ID: {run_id}")
    print(f"Started UTC: {summary['started_at_utc']}")
    print(f"pypdf version: {summary['pypdf_version']}")
    print("Requests: one official index + at most five distinct dated PDFs")
    print("No login, API key, retries, pagination, OCR or database changes.")
    print(f"Output: {output_dir}")

    index_body, index_log = get_bytes(
        "IPA official Reports & Statistics index",
        INDEX_URL,
        INDEX_MAX_BYTES,
    )
    if index_body is None:
        ERRORS.append("The official IPA reports index could not be retrieved.")
    else:
        content_type = (index_log.get("content_type") or "").casefold()
        if "html" not in content_type and "text" not in content_type:
            WARNINGS.append(f"Index Content-Type was not HTML/text: {index_log.get('content_type')}")
        html = index_body.decode("utf-8", errors="replace")
        listing = parse_report_index(html)
        distinct = listing["distinct_dated_reports"]
        selected = distinct[:MAX_REPORTS]

        summary["reports_discovered"] = {
            "index_rows_parsed": listing["index_rows_parsed"],
            "daily_vessel_position_entries_with_direct_pdf": listing["daily_vessel_position_entries_with_direct_pdf"],
            "distinct_dated_reports": len(distinct),
            "unparsed_or_skipped_daily_rows": listing["daily_vessel_position_rows_skipped_or_unparsed"],
            "duplicate_as_on_date_entries": listing["duplicate_as_on_date_entries"],
            "selected_distinct_report_count": len(selected),
        }
        summary["selected_reports"] = selected

        print("\n===== INDEX SUMMARY =====")
        print(f"HTML table rows parsed: {listing['index_rows_parsed']}")
        print(f"Daily vessel-position rows with dated PDF links: {listing['daily_vessel_position_entries_with_direct_pdf']}")
        print(f"Distinct as-on dates: {len(distinct)}")
        print(f"Selected latest reports: {len(selected)}")
        for entry in selected:
            print(
                f"  as-on={entry['as_on_date']} | listed={entry.get('listing_date')} | "
                f"title={entry['title']}"
            )
        if listing["daily_vessel_position_rows_skipped_or_unparsed"]:
            WARNINGS.append(
                f"{len(listing['daily_vessel_position_rows_skipped_or_unparsed'])} daily-looking index rows "
                "did not have both a parseable as-on date and a direct IPA PDF URL."
            )
        if not selected:
            ERRORS.append("No distinct dated daily vessel-position PDF entries were found on the index.")

        for number, entry in enumerate(selected, start=1):
            if STOP_REQUESTS:
                break
            pdf_body, pdf_log = get_bytes(
                f"IPA daily vessel-position PDF {number}/{len(selected)} — as on {entry['as_on_date']}",
                entry["download_url"],
                PDF_MAX_BYTES,
            )
            entry_with_download = dict(entry)
            entry_with_download["content_type"] = pdf_log.get("content_type")
            entry_with_download["http_status"] = pdf_log.get("http_status")
            if pdf_body is None:
                summary["report_results"].append({
                    "index_entry": entry_with_download,
                    "download_error": pdf_log.get("error"),
                    "download_outcome": pdf_log.get("outcome"),
                })
                continue

            if not pdf_body.startswith(b"%PDF-"):
                message = (
                    f"{entry['as_on_date']}: download returned {len(pdf_body)} bytes "
                    "but did not contain a PDF file signature."
                )
                ERRORS.append(message)
                summary["report_results"].append({
                    "index_entry": entry_with_download,
                    "download_error": message,
                    "download_outcome": "NOT_A_PDF",
                    "body_prefix_hex": pdf_body[:16].hex(),
                })
                continue

            filename = f"ipa-vessel-position-as-on-{entry['as_on_date']}.pdf"
            pdf_path = output_dir / "pdfs" / filename
            pdf_path.write_bytes(pdf_body)
            try:
                result = analyse_report(entry_with_download, pdf_body, pdf_path)
                summary["report_results"].append(result)
                quality = result["data_quality"]
                pilot = result["pilot_ports"]
                print(
                    f"PDF {entry['as_on_date']}: HTTP {pdf_log.get('http_status')} | "
                    f"{quality['page_count']} page(s) | rows={quality['port_rows_parsed']}/"
                    f"{quality['expected_port_rows']} | "
                    f"Chennai={pilot['Chennai']} | Kamarajar={pilot['Kamarajar']}"
                )
                if quality["title_and_embedded_dates_match"] is False:
                    WARNINGS.append(
                        f"{entry['as_on_date']}: report title date does not match the PDF's embedded as-on date."
                    )
                if not pilot["both_present_and_distinct"]:
                    WARNINGS.append(
                        f"{entry['as_on_date']}: Chennai and Kamarajar were not both parsed as separate rows."
                    )
                if not quality["header_check_pass"] or quality["port_rows_parsed"] < 10:
                    WARNINGS.append(
                        f"{entry['as_on_date']}: extracted PDF table structure appears incomplete; manual review is needed."
                    )
                if quality["duplicate_port_labels"]:
                    WARNINGS.append(
                        f"{entry['as_on_date']}: duplicate parsed port labels: {quality['duplicate_port_labels']}."
                    )
            except Exception as exc:
                message = f"{entry['as_on_date']}: PDF parsing failed: {type(exc).__name__}: {exc}"
                ERRORS.append(message)
                summary["report_results"].append({
                    "index_entry": entry_with_download,
                    "download_error": message,
                    "download_outcome": "PDF_PARSE_FAILED",
                    "saved_file": str(pdf_path),
                    "sha256": hashlib.sha256(pdf_body).hexdigest(),
                })

    # Compare report-date gaps and publication delays for the records actually parsed.
    parsed_reports = [
        item for item in summary["report_results"]
        if item.get("pilot_ports") is not None
    ]
    dates = sorted(
        {
            date.fromisoformat(item["index_entry"]["as_on_date"])
            for item in parsed_reports
        },
        reverse=True,
    )
    gaps = []
    for newer, older in zip(dates, dates[1:]):
        gap_days = (newer - older).days
        if gap_days > 1:
            gaps.append({
                "newer_report_date": newer.isoformat(),
                "older_report_date": older.isoformat(),
                "calendar_days_between": gap_days,
                "missing_calendar_dates_between": gap_days - 1,
            })

    publication_lags = []
    for item in parsed_reports:
        entry = item["index_entry"]
        if entry.get("listing_date"):
            as_on = date.fromisoformat(entry["as_on_date"])
            listed = date.fromisoformat(entry["listing_date"])
            publication_lags.append({
                "as_on_date": as_on.isoformat(),
                "listing_date": listed.isoformat(),
                "calendar_days_lag": (listed - as_on).days,
            })

    both_ports_counted = []
    for item in parsed_reports:
        pilot = item["pilot_ports"]
        both_ports_counted.append(
            bool(
                pilot.get("Chennai")
                and pilot["Chennai"].get("at_berth") is not None
                and pilot["Chennai"].get("at_anchorage") is not None
                and pilot.get("Kamarajar")
                and pilot["Kamarajar"].get("at_berth") is not None
                and pilot["Kamarajar"].get("at_anchorage") is not None
            )
        )

    summary["continuity_and_freshness"] = {
        "parsed_report_dates_descending": [value.isoformat() for value in dates],
        "gaps_between_selected_report_dates": gaps,
        "publication_lags_from_index_date": publication_lags,
        "reports_with_both_pilot_port_counts": sum(both_ports_counted),
        "reports_parsed": len(parsed_reports),
    }
    summary["request_log"] = REQUEST_LOG
    summary["warnings"] = WARNINGS
    summary["errors"] = ERRORS
    summary["completion"] = {
        "requests_made": len(REQUEST_LOG),
        "within_request_cap": len(REQUEST_LOG) <= MAX_REQUESTS,
        "index_retrieved": index_body is not None,
        "distinct_reports_selected": len(summary["selected_reports"]),
        "pdfs_downloaded_and_parsed": len(parsed_reports),
        "both_pilot_ports_parsed_in_every_sampled_report": bool(parsed_reports) and sum(both_ports_counted) == len(parsed_reports),
        "errors_count": len(ERRORS),
        "warnings_count": len(WARNINGS),
        "stopped_after_access_or_rate_limit": STOP_REQUESTS,
    }

    summary_path = output_dir / "summary.json"
    summary_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n===== FINAL SUMMARY =====")
    print(f"Requests made: {len(REQUEST_LOG)} / {MAX_REQUESTS}")
    print(f"Distinct reports selected: {len(summary['selected_reports'])}")
    print(f"PDFs successfully parsed: {len(parsed_reports)}")
    print(f"Reports with both Chennai and Kamarajar counts: {sum(both_ports_counted)}")
    print(f"Date gaps between selected snapshots: {len(gaps)}")
    for gap in gaps:
        print(
            f"  {gap['newer_report_date']} -> {gap['older_report_date']}: "
            f"{gap['missing_calendar_dates_between']} missing date(s)"
        )
    print(f"Warnings: {len(WARNINGS)}")
    print(f"Errors: {len(ERRORS)}")
    print(f"Summary: {summary_path}")
    print(f"Downloaded PDFs: {output_dir / 'pdfs'}")
    print("No OCR, pagination, retries, bulk archive download or database changes were performed.")
    print("Counts are aggregate snapshots, not vessel identities, AIS tracks or shipment status.")

    if not index_body or len(parsed_reports) < 3 or not summary["completion"]["both_pilot_ports_parsed_in_every_sampled_report"]:
        return 1
    return 0 if not ERRORS else 1


if __name__ == "__main__":
    raise SystemExit(main())
