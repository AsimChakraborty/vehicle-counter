"""Upload validation and streaming to disk."""

from __future__ import annotations

from pathlib import Path

from ..config import ALLOWED_EXTENSIONS, MAX_UPLOAD_BYTES, UPLOAD_CHUNK_SIZE


class UnsupportedFileType(ValueError):
    pass


class EmptyUpload(ValueError):
    pass


class UploadTooLarge(ValueError):
    pass


def validate_extension(filename: str | None) -> str:
    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileType(
            f"Unsupported file type '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}"
        )
    return ext


async def stream_to_file(upload, dest: Path) -> int:
    """Stream an UploadFile to `dest` in chunks. Returns the byte count."""

    size = 0
    try:
        with dest.open("wb") as out:
            while chunk := await upload.read(UPLOAD_CHUNK_SIZE):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise UploadTooLarge("Upload exceeds the allowed size")
                out.write(chunk)
    except Exception:
        dest.unlink(missing_ok=True)
        raise
    finally:
        await upload.close()

    if size == 0:
        dest.unlink(missing_ok=True)
        raise EmptyUpload("Empty file")
    return size
