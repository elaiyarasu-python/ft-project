import uuid
from pathlib import Path

from app.config.settings import settings

ALLOWED_NOTES_ATTACHMENT_EXTENSIONS = frozenset(
    {".pdf", ".doc", ".docx", ".png", ".jpg", ".jpeg", ".txt"}
)


def validate_admission_notes_attachment(filename: str) -> None:
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_NOTES_ATTACHMENT_EXTENSIONS:
        raise ValueError(
            "Attachment type is not allowed. "
            "Use PDF, Word, image, or plain-text files.",
        )


def get_uploads_root() -> Path:
    root = Path(settings.uploads_dir)
    root.mkdir(parents=True, exist_ok=True)
    return root


def save_admission_notes_attachment(
    admission_id: uuid.UUID,
    original_filename: str,
    content: bytes,
) -> str:
    validate_admission_notes_attachment(original_filename)
    safe_name = Path(original_filename).name
    extension = Path(safe_name).suffix
    stored_name = f"{admission_id}_{uuid.uuid4().hex}{extension}"
    target_dir = get_uploads_root() / "admission-notes"
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / stored_name
    target_path.write_bytes(content)
    return stored_name
