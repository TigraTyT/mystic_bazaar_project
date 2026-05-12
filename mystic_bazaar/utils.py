import os
import uuid

from PIL import Image
from flask import current_app


def save_image(file):
    if not file:
        return None

    # создание неповторяющегося имени
    ext = file.filename.rsplit('.', 1)[-1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"

    # путь
    upload_path = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_path, exist_ok=True)
    filepath = os.path.join(upload_path, filename)

    # Сохраняем и оптимизируем (снгижаем качество)
    image = Image.open(file)
    image.thumbnail((800, 800))
    image.save(filepath, quality=85)

    return filename


def delete_image(filename):  # делает что написано в названии
    if filename:
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            os.remove(filepath)
