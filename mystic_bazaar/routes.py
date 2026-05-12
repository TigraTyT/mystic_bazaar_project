from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from mystic_bazaar import db
from mystic_bazaar.forms import LoginForm, RegisterForm, ItemForm, SearchForm, ReviewForm
from mystic_bazaar.models import User, Item, Review
from mystic_bazaar.services import convert_currency
from mystic_bazaar.utils import save_image, delete_image

bp = Blueprint('main', __name__)


# ГЛАВНАЯ (страничка встречи)
@bp.route('/')
def index():
    items = Item.query.order_by(Item.created_at.desc()).limit(8).all()
    return render_template('index.html', items=items)


# КАТАЛОГ
@bp.route('/catalog')
def catalog():
    page = request.args.get('page', 1, type=int)
    form = SearchForm(request.args, meta={'csrf': False})

    query = Item.query

    if form.q.data:
        query = query.filter(
            Item.title.ilike(f'%{form.q.data}%') |
            Item.description.ilike(f'%{form.q.data}%')
        )
    if form.category.data and form.category.data != '':
        query = query.filter(Item.category_id == form.category.data)
    if form.min_price.data is not None:
        query = query.filter(Item.price >= form.min_price.data)
    if form.max_price.data is not None:
        query = query.filter(Item.price <= form.max_price.data)

    items = query.order_by(Item.created_at.desc()).paginate(
        page=page, per_page=9, error_out=False
    )

    # Параметры для пагинации без ключа 'page'
    pagination_args = {k: v for k, v in request.args.items() if k != 'page'}

    return render_template('catalog.html', items=items, form=form, pagination_args=pagination_args)


# ДЕТАЛИ ТОВАРА + ОТЗЫВЫ
@bp.route('/item/<int:item_id>')
def item_detail(item_id):
    item = Item.query.get_or_404(item_id)
    reviews = Review.query.filter_by(item_id=item.id).order_by(Review.created_at.desc()).all()
    form = ReviewForm()
    form.item_id.data = item.id
    return render_template('item_detail.html', item=item, reviews=reviews, form=form)


# АВТОРИЗАЦИЯ
@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Добро пожаловать в Мистический Базар!', 'success')
            return redirect(url_for('main.index'))
        flash('Неверное имя пользователя или пароль.', 'danger')
    return render_template('login.html', form=form)


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Это имя уже занято.', 'danger')
        elif User.query.filter_by(email=form.email.data).first():
            flash('Этот email уже используется.', 'danger')
        else:
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Регистрация успешна! Войдите в аккаунт.', 'success')
            return redirect(url_for('main.login'))
    return render_template('register.html', form=form)


@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))


# ПРОФИЛЬ
@bp.route('/profile')
@login_required
def profile():
    items = Item.query.filter_by(user_id=current_user.id).order_by(Item.created_at.desc()).all()
    return render_template('profile.html', user=current_user, items=items)


# КАРТОЧКИ
@bp.route('/item/create', methods=['GET', 'POST'])
@login_required
def create_item():
    form = ItemForm()
    if form.validate_on_submit():
        filename = save_image(form.image.data) if form.image.data else None
        item = Item(
            title=form.title.data,
            description=form.description.data,
            price=form.price.data,
            category_id=form.category_id.data,
            image_filename=filename,
            user_id=current_user.id
        )
        db.session.add(item)
        db.session.commit()
        flash('Товар добавлен на базар!', 'success')
        return redirect(url_for('main.item_detail', item_id=item.id))
    return render_template('create_item.html', form=form)


@bp.route('/item/<int:item_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        flash('Вы можете редактировать только свои товары.', 'danger')
        return redirect(url_for('main.index'))

    form = ItemForm(obj=item)
    if form.validate_on_submit():
        item.title = form.title.data
        item.description = form.description.data
        item.price = form.price.data
        item.category_id = form.category_id.data

        if form.image.data:
            delete_image(item.image_filename)
            item.image_filename = save_image(form.image.data)

        db.session.commit()
        flash('Товар обновлён!', 'success')
        return redirect(url_for('main.item_detail', item_id=item.id))

    return render_template('edit_item.html', form=form, item=item)


@bp.route('/item/<int:item_id>/delete', methods=['POST'])
@login_required
def delete_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        flash('Вы можете удалять только свои товары.', 'danger')
        return redirect(url_for('main.index'))

    delete_image(item.image_filename)
    db.session.delete(item)
    db.session.commit()
    flash('Товар удалён.', 'info')
    return redirect(url_for('main.index'))


# ОТЗЫВЫ
@bp.route('/review/create', methods=['POST'])
@login_required
def create_review():
    form = ReviewForm()
    if form.validate_on_submit():
        item = Item.query.get_or_404(form.item_id.data)
        if item.user_id == current_user.id:
            flash('Нельзя оставить отзыв на свой товар.', 'danger')
            return redirect(url_for('main.item_detail', item_id=item.id))

        existing = Review.query.filter_by(user_id=current_user.id, item_id=item.id).first()
        if existing:
            flash('Вы уже оставили отзыв на этот товар.', 'danger')
            return redirect(url_for('main.item_detail', item_id=item.id))

        review = Review(
            content=form.content.data,
            rating=form.rating.data,
            user_id=current_user.id,
            item_id=item.id
        )
        db.session.add(review)
        db.session.commit()
        flash('Отзыв добавлен!', 'success')
    return redirect(url_for('main.item_detail', item_id=form.item_id.data))


@bp.route('/exchange', methods=['GET', 'POST'])
def exchange():
    result = None
    error = None
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            direction = request.form.get('direction', 'to_crystals')
            if amount < 0:
                error = 'Мошенничество!'
            else:
                result = convert_currency(amount, direction)
        except (ValueError, TypeError):
            error = 'Это не число'
    return render_template('exchange.html', result=result, error=error)


@bp.app_errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@bp.app_errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500
