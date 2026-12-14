#!/usr/bin/env python3
"""Apply the engineering document styles to one Google Docs tab."""

import argparse
import json
import re
import subprocess
import sys


INDIGO = "0F172A"
NAVY = "1E3A8A"
COBALT = "1E40AF"
CHARCOAL = "1F2937"
SLATE_TINT = "F8FAFC"
WHITE = "FFFFFF"

HEADING_STYLES = {
    "TITLE": (INDIGO, 20),
    "HEADING_1": (NAVY, 15),
    "HEADING_2": (COBALT, 12.5),
    "HEADING_3": (COBALT, 11),
}
MONOSPACE = re.compile(
    r"\b(?:mono(?:space)?|courier|consolas|menlo|monaco|inconsolata|"
    r"fira code|source code pro|cascadia code)\b",
    re.IGNORECASE,
)
CRITICAL_RISK = re.compile(r"\b(?:P0|极高|阻断)\b", re.IGNORECASE)
HIGH_RISK = re.compile(r"\b(?:P1|高)\b", re.IGNORECASE)


def points(magnitude):
    return {"magnitude": magnitude, "unit": "PT"}


HEADING_SPACING = {
    "TITLE": {"lineSpacing": 130, "spaceBelow": points(10)},
    "HEADING_1": {"lineSpacing": 135, "spaceAbove": points(20), "spaceBelow": points(8)},
    "HEADING_2": {"lineSpacing": 140, "spaceAbove": points(14), "spaceBelow": points(6)},
    "HEADING_3": {"lineSpacing": 140, "spaceAbove": points(10), "spaceBelow": points(4)},
}


def color(hex_rgb):
    red, green, blue = bytes.fromhex(hex_rgb)
    return {
        "color": {"rgbColor": {"red": red / 255, "green": green / 255, "blue": blue / 255}}
    }


def border(hex_rgb, width):
    return {"color": color(hex_rgb), "width": points(width), "dashStyle": "SOLID"}


def text_style(hex_rgb, size, *, bold=False):
    style = {"foregroundColor": color(hex_rgb), "fontSize": points(size)}
    if bold:
        style["bold"] = True
    return style


def find_tab(tabs, tab_id):
    for tab in tabs:
        if tab["tabProperties"]["tabId"] == tab_id:
            return tab
        child = find_tab(tab.get("childTabs", []), tab_id)
        if child is not None:
            return child
    return None


def select_body(document, tab_id):
    tabs = document.get("tabs")
    if not tabs:
        if tab_id is not None:
            raise ValueError("Cannot select --tab-id because read_doc returned no tabs.")
        return document["body"]["content"], None

    tab = tabs[0] if tab_id is None else find_tab(tabs, tab_id)
    if tab is None:
        raise ValueError(f"Tab {tab_id!r} was not found.")
    return tab["documentTab"]["body"]["content"], tab["tabProperties"]["tabId"]


def paragraph_text(paragraph):
    return "".join(
        element.get("textRun", {}).get("content", "")
        for element in paragraph.get("elements", [])
    )


class StyleRequests:
    def __init__(self, tab_id):
        self.tab_fields = {"tabId": tab_id} if tab_id is not None else {}
        self.requests = []

    def add(self, style_key, style, **location):
        request_key = "update" + style_key[0].upper() + style_key[1:]
        self.requests.append({
            request_key: {style_key: style, "fields": ",".join(style), **location},
        })

    def add_range(self, style_key, style, element):
        start = max(1, element.get("startIndex", 0))
        end = element.get("endIndex", 0)
        if start < end:
            self.add(style_key, style, range={
                "startIndex": start, "endIndex": end, **self.tab_fields,
            })

    def style_content(self, content, *, in_table=False, cell_text_style=None):
        for element in content:
            if "paragraph" in element:
                self.style_paragraph(element, in_table, cell_text_style)
            elif "table" in element:
                self.style_table(element)

    def style_paragraph(self, element, in_table, cell_text_style):
        paragraph = element["paragraph"]
        text = paragraph_text(paragraph)
        if not text.strip():
            if in_table:
                self.add_range("paragraphStyle", {"lineSpacing": 140}, element)
            return

        named_style = paragraph.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")
        paragraph_style = {}
        if in_table:
            paragraph_style["lineSpacing"] = 140
            if cell_text_style is not None:
                self.add_range("textStyle", cell_text_style, element)
        elif named_style in HEADING_STYLES:
            self.add_range("textStyle", text_style(*HEADING_STYLES[named_style], bold=True), element)
            paragraph_style.update(HEADING_SPACING[named_style])
        elif named_style == "NORMAL_TEXT":
            self.add_range("textStyle", text_style(CHARCOAL, 10.5), element)
            paragraph_style["lineSpacing"] = 155
            if "bullet" in paragraph:
                paragraph_style.update(spaceAbove=points(2), spaceBelow=points(8))
            else:
                paragraph_style["spaceBelow"] = points(7)
            for run_element in paragraph.get("elements", []):
                run = run_element.get("textRun", {})
                font = run.get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "")
                if run.get("content", "").strip() and MONOSPACE.search(font):
                    self.add_range("textStyle", {"backgroundColor": color("F1F5F9")}, run_element)

        if "[TODO" in text:
            paragraph_style.update(
                shading={"backgroundColor": color(SLATE_TINT)},
                borderLeft={**border(NAVY, 2.25), "padding": points(6)},
                indentFirstLine=points(8),
                indentStart=points(8),
                spaceAbove=points(8),
                spaceBelow=points(10),
            )
        if paragraph_style:
            self.add_range("paragraphStyle", paragraph_style, element)

    def style_table(self, element):
        start = element.get("startIndex", 0)
        if start < 1:
            return
        table = element["table"]
        table_start = {"index": start, **self.tab_fields}
        callout = table["rows"] == table["columns"] == 1
        cell_border = border("CBD5E1", 0.5)
        borders = {f"border{side}": cell_border for side in ("Top", "Bottom", "Left", "Right")}
        # Row spans can occupy columns in subsequent rows without a cell entry.
        occupied_until = [0] * table["columns"]
        for row_index, row in enumerate(table["tableRows"]):
            column_index = 0
            for cell in row["tableCells"]:
                while occupied_until[column_index] > row_index:
                    column_index += 1
                existing = cell.get("tableCellStyle", {})
                row_span = existing.get("rowSpan", 1)
                column_span = existing.get("columnSpan", 1)
                next_column = column_index + column_span
                occupied_until[column_index:next_column] = [row_index + row_span] * column_span

                content = cell["content"]
                cell_style, cell_text_style = self.cell_styles(content, row_index, callout)
                cell_style.update(borders)
                self.add("tableCellStyle", cell_style, tableRange={
                    "tableCellLocation": {
                        "tableStartLocation": table_start,
                        "rowIndex": row_index,
                        "columnIndex": column_index,
                    },
                    "rowSpan": row_span,
                    "columnSpan": column_span,
                })
                self.style_content(content, in_table=True, cell_text_style=cell_text_style)
                column_index = next_column

    @staticmethod
    def cell_styles(content, row_index, callout):
        if callout:
            return {"backgroundColor": color(SLATE_TINT)}, None
        if row_index == 0:
            return {
                "backgroundColor": color(NAVY),
                "paddingTop": points(6),
                "paddingBottom": points(6),
                "paddingLeft": points(8),
                "paddingRight": points(8),
            }, text_style(WHITE, 10, bold=True)

        padding = {
            "paddingTop": points(5),
            "paddingBottom": points(5),
            "paddingLeft": points(8),
            "paddingRight": points(8),
        }
        text = "\n".join(
            paragraph_text(element["paragraph"]).strip()
            for element in content if "paragraph" in element
        ).strip()
        if len(text) <= 20:
            if CRITICAL_RISK.search(text):
                return {**padding, "backgroundColor": color("FEF2F2")}, text_style("B91C1C", 9.5, bold=True)
            if "极高" not in text and HIGH_RISK.search(text):
                return {**padding, "backgroundColor": color("FFFBEB")}, text_style("B45309", 9.5, bold=True)

        background = SLATE_TINT if row_index % 2 else WHITE
        return {**padding, "backgroundColor": color(background)}, text_style(CHARCOAL, 9.5)


def run_gwscli(action, doc_id, *args):
    result = subprocess.run(
        ["gwscli", "docs", action, "--documentId", doc_id, *args],
        stdout=subprocess.PIPE,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(f"gwscli docs {action} exited with status {result.returncode}.")
    return result.stdout


def apply_batches(doc_id, requests, batch_size):
    for start in range(0, len(requests), batch_size):
        args = []
        for request in requests[start:start + batch_size]:
            args.extend(("--requests", json.dumps(request, separators=(",", ":"))))
        try:
            run_gwscli("update_doc", doc_id, *args)
        except (OSError, RuntimeError) as error:
            raise RuntimeError(f"Stopped after submitting {start} requests. {error}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doc-id", required=True, help="Google Docs document ID")
    parser.add_argument("--tab-id", help="Target tab ID (defaults to the first tab)")
    parser.add_argument("--keep-pages", action="store_true", help="Keep the existing page mode")
    parser.add_argument("--dry-run", action="store_true", help="Print request counts without writing")
    parser.add_argument("--batch-size", type=int, default=40, help="Requests per batch (default: 40)")
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size must be greater than zero")

    try:
        document = json.loads(run_gwscli("read_doc", args.doc_id))["content"]
        content, tab_id = select_body(document, args.tab_id)
        styles = StyleRequests(tab_id)
        if not args.keep_pages:
            styles.requests.append({
                "updateDocumentStyle": {
                    "documentStyle": {"documentFormat": {"documentMode": "PAGELESS"}},
                    "fields": "documentFormat.documentMode",
                    **styles.tab_fields,
                },
            })
        styles.style_content(content)
        if not args.dry_run:
            apply_batches(args.doc_id, styles.requests, args.batch_size)
    except (KeyError, OSError, RuntimeError, ValueError) as error:
        print(f"style-gdoc: {error}", file=sys.stderr)
        return 1

    counts = dict.fromkeys((
        "updateTextStyle",
        "updateParagraphStyle",
        "updateTableCellStyle",
        "updateDocumentStyle",
    ), 0)
    for request in styles.requests:
        counts[next(iter(request))] += 1
    action = "Planned" if args.dry_run else "Applied"
    target = f"tab {tab_id}" if tab_id is not None else "document body"
    print(f"{action} {len(styles.requests)} requests for {target}")
    for request_type, count in counts.items():
        print(f"  {request_type}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
