import os
import uuid
from app.core.config import settings


class StorageService:

    def __init__(self):
        self.upload_dir = settings.storage_dir
        os.makedirs(self.upload_dir, exist_ok=True)

    async def save_image(self, file_bytes: bytes, filename: str = "label.jpg") -> str:
        """
        Saves uploaded label image to disk (or storage bucket) and returns access URL/path.
        """
        ext = filename.split(".")[-1] if "." in filename else "jpg"
        file_id = f"{uuid.uuid4()}.{ext}"
        file_path = os.path.join(self.upload_dir, file_id)

        with open(file_path, "wb") as f:
            f.write(file_bytes)

        return f"/static/uploads/{file_id}"


storage_service = StorageService()
