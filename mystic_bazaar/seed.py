from mystic_bazaar import db
from mystic_bazaar.models import User, Item, Category


def seed():
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@example.com')
        admin.set_password('admin')
        db.session.add(admin)
        db.session.commit()

    # несколько тестовых товаров, ЕСЛИ КАТАЛОГ ПУСТ
    if Item.query.count() == 0:
        admin = User.query.filter_by(username='admin').first()
        cat = Category.query.first()
        if admin and cat:
            items = [
                Item(title='Эликсир скорости', description='-тест-', price=15.0,
                     user_id=admin.id, category_id=cat.id),
                Item(title='Свиток чего-то там', description='-тест', price=45.0,
                     user_id=admin.id, category_id=cat.id),
            ]
            db.session.add_all(items)
            db.session.commit()
