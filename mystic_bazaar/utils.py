import os
import uuid
from PIL import Image
from flask import current_app


def save_image(file):
    """Сохраняет загруженное изображение и возвращает имя файла."""
    if not file:
        return None

    # Генерируем уникальное имя
    ext = file.filename.rsplit('.', 1)[-1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"

    # Полный путь
    upload_path = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_path, exist_ok=True)
    filepath = os.path.join(upload_path, filename)

    # Сохраняем и уменьшаем до разумного размера
    image = Image.open(file)
    image.thumbnail((800, 800))
    image.save(filepath, quality=85)

    return filename


def delete_image(filename):
    """Удаляет файл изображения."""
    if filename:
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            os.remove(filepath)