"""Pull PDFs from Google Drive folder for ingestion. 

Downloads run concurrently via a thread pool since there are I/O bound (waiting for network)
Parsing happens later, separately.
"""

from __future__ import annotations

import hashlib
import io
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from app.config import settings

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

@dataclass
class DriveFile:
    file_id: str
    name: str
    content: bytes
    file_hash: str

def _build_service():
    """
    Service to connect with Drive 
    """
    credentials = service_account.Credentials.from_service_account_file(
        settings.GDRIVE_CREDENTIALS_PATH, scopes=SCOPES
    )
    return build("drive", "v3", credentials=credentials, cache_discovery=False)

def list_pdf_files(service, folder_id: str) -> list[dict]:
    """
    List all of the pdf from the folder in Drive
    """
    query = (
        f"'{folder_id}' in parents"
        f" and mimeType='application/pdf'"
        f" and trashed=false"
    )
    files: list[dict] = []
    page_token = None
    while True:
        resp = (
            service.files()
            .list(
                q=query, 
                fields="nextPageToken, files(id, name)", 
                pageSize=100, 
                pageToken=page_token,
            )
            .execute()
        )
        files.extend(resp.get("files", []))
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    return files 

def _download_one(file_meta: dict) -> DriveFile: 
    """Download a single PDF. Each thread builds its own service client
    because google-api-python-client objects are not thread-safe to share"""
    service = _build_service()
    request = service.files().get_media(fileId=file_meta["id"])
    buffer = io.BytesIO()
    downloader = MediaIoBaseDownload(buffer, request, chunksize=1024 * 1024)
    done = False
    while not done: 
        _, done = downloader.next_chunk()
    content = buffer.getvalue()
    return DriveFile(
        file_id=file_meta['id'],
        name=file_meta['name'], 
        content=content, 
        file_hash=hashlib.sha256(content).hexdigest(),
    )

def fetch_all_pdfs(
        folder_id: str | None = None, 
        max_workers: int = 4,
) -> list[DriveFile]: 
    """
    List and concurrently download every PDF in the target folder

    max_workers caps concurrent downloads. 4 is fine to Drive's API and fast
    for small corpus. Downloads are I/O bound, so thread (not processes) are 
    the right tool 
    """

    folder_id = folder_id or settings.GDRIVE_FOLDER_ID
    if not folder_id: 
        raise ValueError("GDRIVE_FOLDER_ID not set. check env")

    service = _build_service()
    file_list = list_pdf_files(service, folder_id)
    print(f"[drive] found {len(file_list)} PDF(s), download with {max_workers} workers")

    results: list[DriveFile] = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(_download_one, f): f for f in file_list}
        print(futures)
        for future in as_completed(futures):
            meta = futures[future]
            try: 
                df = future.result()
                results.append(df)
                print(f"[drive] {df.name} ({len(df.content):,} bytes)")
            except Exception as e:
                print(f"[drive] failed {meta['name']}: {e}")

    print(f"[drive] downloaded {len(results)}/{len(file_list)} PDF(s)")
    return results


if __name__ == "__main__":
    pdfs = fetch_all_pdfs()
    for p in pdfs:
        print(f"    {p.name}: {len(p.content):,} bytes, hash={p.file_hash[:12]}...")