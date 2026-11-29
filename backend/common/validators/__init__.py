ALLOWED_DOCUMENT_TYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openedocument.text",
}
MAX_UPLOAD_SIZE = 25 * 1024 * 1024


def validate_uploaded_file(upload, allowed_types=None, max_size=MAX_UPLOAD_SIZE):
    allowed_types = allowed_types or ALLOWED_DOCUMENT_TYPES
    if upload.content_type not in allowed_types:
        raise ValueError("Unsupported file type")
    if upload.size > max_size:
        raise ValueError("File exceeds the maximum upload size")
