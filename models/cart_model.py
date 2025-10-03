from . import db, BaseModel
from sqlalchemy.orm import validates
from decimal import Decimal

class Cart(BaseModel):
    """ショッピングカートモデル"""
    __tablename__ = 'carts'
    
    cart_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    textbook_id = db.Column(db.Integer, db.ForeignKey('textbooks.textbook_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    added_at = db.Column(db.DateTime, default=db.func.current_timestamp(), nullable=False)
    
    # インデックス
    __table_args__ = (
        db.Index('idx_carts_user', 'user_id'),
        db.UniqueConstraint('user_id', 'textbook_id', name='unique_user_textbook'),
        db.CheckConstraint('quantity > 0', name='check_positive_quantity'),
    )
    
    def __repr__(self):
        return f'<Cart User:{self.user_id} Textbook:{self.textbook_id} Qty:{self.quantity}>'
    
    @validates('quantity')
    def validate_quantity(self, key, quantity):
        """数量のバリデーション"""
        if quantity is None or quantity <= 0:
            raise ValueError('Quantity must be a positive number')
        return quantity
    
    @property
    def subtotal(self):
        """小計を計算"""
        if self.textbook:
            return self.textbook.price * self.quantity
        return Decimal('0.00')
    
    @property
    def subtotal_formatted(self):
        """フォーマットされた小計"""
        return f"¥{self.subtotal:,.0f}"
    
    def can_fulfill(self):
        """注文可能かどうか（在庫チェック）"""
        return self.textbook and self.textbook.can_order(self.quantity)
    
    def to_dict(self):
        """辞書形式に変換"""
        base_dict = super().to_dict()
        base_dict.update({
            'cart_id': self.cart_id,
            'user_id': self.user_id,
            'textbook_id': self.textbook_id,
            'textbook_title': self.textbook.title if self.textbook else None,
            'textbook_price': float(self.textbook.price) if self.textbook else 0,
            'textbook_image_url': self.textbook.image_url if self.textbook else None,
            'quantity': self.quantity,
            'subtotal': float(self.subtotal),
            'subtotal_formatted': self.subtotal_formatted,
            'can_fulfill': self.can_fulfill(),
            'added_at': self.added_at.isoformat() if self.added_at else None
        })
        return base_dict
    
    @classmethod
    def get_user_cart(cls, user_id):
        """ユーザーのカート内容を取得"""
        return cls.query.filter_by(user_id=user_id).join(
            cls.textbook
        ).filter_by(is_active=True).order_by(cls.added_at.desc()).all()
    
    @classmethod
    def get_cart_total(cls, user_id):
        """カートの合計金額を計算"""
        cart_items = cls.get_user_cart(user_id)
        total = sum(item.subtotal for item in cart_items)
        return total
    
    @classmethod
    def get_cart_item_count(cls, user_id):
        """カート内のアイテム数を取得"""
        return cls.query.filter_by(user_id=user_id).count()
    
    @classmethod
    def add_or_update_item(cls, user_id, textbook_id, quantity):
        """カートアイテムを追加または更新"""
        from .textbook import Textbook
        
        # 教科書の存在と在庫をチェック
        textbook = Textbook.query.get(textbook_id)
        if not textbook or not textbook.