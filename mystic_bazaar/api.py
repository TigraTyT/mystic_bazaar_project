from flask import Blueprint, jsonify, request
from mystic_bazaar.models import Item, Category

api_bp = Blueprint('api', __name__)


@api_bp.route('/items')
def api_items():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    category_id = request.args.get('category', type=int)
    q = request.args.get('q', type=str)
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)

    query = Item.query
    if category_id:
        query = query.filter(Item.category_id == category_id)
    if q:
        query = query.filter(
            Item.title.ilike(f'%{q}%') |
            Item.description.ilike(f'%{q}%')
        )
    if min_price is not None:
        query = query.filter(Item.price >= min_price)
    if max_price is not None:
        query = query.filter(Item.price <= max_price)

    pagination = query.order_by(Item.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    items_data = [{
        'id': item.id,
        'title': item.title,
        'description': item.description[:200],
        'price': item.price,
        'category': item.category.name,
        'image_url': item.image_url,
        'seller': item.seller.username,
        'created_at': item.created_at.isoformat()
    } for item in pagination.items]

    return jsonify({
        'items': items_data,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })


@api_bp.route('/items/<int:item_id>')
def api_item_detail(item_id):
    item = Item.query.get_or_404(item_id)
    reviews = [{
        'author': r.author.username,
        'content': r.content,
        'rating': r.rating,
        'created_at': r.created_at.isoformat()
    } for r in item.reviews.order_by('created_at').all()]

    return jsonify({
        'id': item.id,
        'title': item.title,
        'description': item.description,
        'price': item.price,
        'category': item.category.name,
        'image_url': item.image_url,
        'seller': item.seller.username,
        'created_at': item.created_at.isoformat(),
        'reviews': reviews
    })