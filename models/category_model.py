from . import db, BaseModel
from sqlalchemy.orm import validates

class Category(BaseModel):
    """教科書カテゴリモデル"""
    __tablename__ = 'categories'
    
    category_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # リレーション
    textbooks = db.relationship('Textbook', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<Category {self.category_name}>'
    
    @validates('category_name')
    def validate_category_name(self, key, name):
        """カテゴリ名のバリデーション"""
        if not name or len(name.strip()) == 0:
            raise ValueError('Category name cannot be empty')
        return name.strip()
    
    def to_dict(self):
        """辞書形式に変換"""
        base_dict = super().to_dict()
        base_dict.update({
            'category_id': self.category_id,
            'category_name': self.category_name,
            'description': self.description,
            'is_active': self.is_active,
            'textbooks_count': self.textbooks.filter_by(is_active=True).count()
        })
        return base_dict
    
    @classmethod
    def get_active_categories(cls):
        """有効なカテゴリ一覧を取得"""
        return cls.query.filter_by(is_active=True).order_by(cls.category_name).all()
    
    @classmethod
    def search(cls, query=None):
        """カテゴリ検索"""
        categories = cls.query
        
        if query:
            categories = categories.filter(
                db.or_(
                    cls.category_name.contains(query),
                    cls.description.contains(query)
                )
            )
        
        return categories.order_by(cls.category_name)