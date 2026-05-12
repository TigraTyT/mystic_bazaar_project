from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import StringField, PasswordField, FloatField, TextAreaField, SelectField, FileField, SubmitField, \
    HiddenField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional

from mystic_bazaar.models import Category


def get_category_choices():
    categories = Category.query.order_by(Category.name).all()
    return [(c.id, c.name) for c in categories]


class LoginForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')


class RegisterForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Зарегистрироваться')


class ItemForm(FlaskForm):
    title = StringField('Название', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Описание', validators=[DataRequired()])
    price = FloatField('Цена (в золотых)', validators=[DataRequired(), NumberRange(min=0.1)])
    category_id = SelectField('Категория', coerce=int, validators=[DataRequired()])
    image = FileField('Изображение', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 'Только изображения!')
    ])
    submit = SubmitField('Сохранить')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.category_id.choices = get_category_choices()


class SearchForm(FlaskForm):
    q = StringField('Поиск')
    category = SelectField('Категория', coerce=int, validators=[Optional()])
    min_price = FloatField('Цена от', validators=[Optional(), NumberRange(min=0)])
    max_price = FloatField('Цена до', validators=[Optional(), NumberRange(min=0)])
    submit = SubmitField('Найти')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.category.choices = [('', 'Все категории')] + get_category_choices()


class ReviewForm(FlaskForm):
    content = TextAreaField('Отзыв', validators=[DataRequired(), Length(min=10)])
    rating = SelectField('Оценка', coerce=int, choices=[(5, '⭐⭐⭐⭐⭐'), (4, '⭐⭐⭐⭐'), (3, '⭐⭐⭐'), (2, '⭐⭐'), (1, '⭐')],
                         validators=[DataRequired()])
    item_id = HiddenField(validators=[DataRequired()])
    submit = SubmitField('Оставить отзыв')
