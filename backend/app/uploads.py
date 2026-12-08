from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile, HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError


UPLOAD_DIR = Path("uploads").resolve()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000

ALLOWED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp"
}


async def save_image(file: UploadFile) -> str:
    try:
        content = await file.read(MAX_FILE_SIZE + 1)
    finally:
        await file.close()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Размер файла не должен превышать 5 МБ"
        )

    try:
        with Image.open(BytesIO(content)) as image:
            image_format = image.format

            if image_format not in ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=415,
                    detail="Допустимые форматы: JPEG, PNG, WebP"
                )

            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=413,
                    detail="Слишком большое разрешение изображения"
                )

            image.verify()

        with Image.open(BytesIO(content)) as image:
            image = ImageOps.exif_transpose(image)

            if image_format == "JPEG":
                image = image.convert("RGB")

            buffer = BytesIO()
            image.save(buffer, format=image_format)

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):
        raise HTTPException(
            status_code=415,
            detail="Некорректное изображение"
        )

    filename = f"{uuid4().hex}{ALLOWED_FORMATS[image_format]}"
    file_path = UPLOAD_DIR / filename

    file_path.write_bytes(buffer.getvalue())

    return f"/uploads/{filename}"