"""One-off helper: generate a starter sources.yaml from the Drive folder.

Pulls file_id + filename for each PDF, pre-fills what it can derive
(source_id, title, url), and leaves `topic` as 'TODO' for you to edit by hand.

Run once, then hand-edit the topics.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from app.config import settings
from ingest.drive_source import _build_service, list_pdf_files

OUT = Path(__file__).parent / "sources.yaml"


def source_id_from_name(name: str) -> str:
    m = re.match(r"(\d{4}\.\d{4,5})", name)
    return m.group(1) if m else name.replace(".pdf", "")


def title_from_name(name: str) -> str:
    stripped = name.replace(".pdf", "")
    return stripped.split(" - ", 1)[1] if " - " in stripped else stripped


def main() -> None:
    service = _build_service()
    files = list_pdf_files(service, settings.GDRIVE_FOLDER_ID)
    print(f"found {len(files)} PDFs")

    entries = []
    for f in files:
        sid = source_id_from_name(f["name"])
        entries.append({
            "drive_file_id": f["id"],
            "source_id": sid,
            "title": title_from_name(f["name"]),
            "authors": None,
            "year": None,
            "topic": "TODO",         
            "subtopic": None,
            "source_type": "arxiv",
            "url": f"https://arxiv.org/abs/{sid}" if re.match(r"\d{4}\.\d", sid) else None,
        })

    with open(OUT, "w", encoding="utf-8") as fh:
        yaml.safe_dump(entries, fh, sort_keys=False, allow_unicode=True, default_flow_style=False)

    print(f"wrote {len(entries)} entries to {OUT}")
    print("Now open sources.yaml and replace each 'TODO' topic with a real one.")


if __name__ == "__main__":
    main()