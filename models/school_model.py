from . import db, BaseModel
from sqlalchemy.orm import validates

class School(BaseModel):
    """学校モデル"""
    __tablename__ = 'schools'
    
    school_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    school_name = db.Column(db.String(255), nullable=False, unique=True)
    prefecture = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # リレーション
    users = db.relationship('User', backref='school', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<School {self.school_name}>'
    
    @validates('email')
    def validate_email(self, key, address):
        """メールアドレスの簡単なバリデーション"""
        if address and '@' not in address:
            raise ValueError('Invalid email address')
        return address
    
    @validates('phone')
    def validate_phone(self, key, phone):
        """電話番号のバリデーション"""
        if phone and not phone.replace('-', '').replace('(', '').replace(')', '').replace(' ', '').isdigit():
            raise ValueError('Invalid phone number')
        return phone
    
    def to_dict(self):
        """辞書形式に変換"""
        base_dict = super().to_dict()
        base_dict.update({
            'school_id': self.school_id,
            'school_name': self.school_name,
            'prefecture': self.prefecture,
            'city': self.city,
            'address': self.address,
            'phone': self.phone,
            'email': self.email,
            'is_active': self.is_active,
            'users_count': self.users.count()
        })
        return base_dict
    
    @classmethod
    def get_active_schools(cls):
        """有効な学校一覧を取得"""
        return cls.query.filter_by(is_active=True).order_by(cls.school_name).all()
    
    @classmethod
    def search(cls, query=None, prefecture=None):
        """学校検索"""
        schools = cls.query
        
        if query:
            schools = schools.filter(cls.school_name.contains(query))
        
        if prefecture:
            schools = schools.filter_by(prefecture=prefecture)
        
        return schools.order_by(cls.school_name)