from . import db, BaseModel
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import validates
import re

class User(BaseModel):
    """ユーザーモデル"""
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    school_id = db.Column(db.Integer, db.ForeignKey('schools.school_id'), nullable=False)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    student_id = db.Column(db.String(20))
    grade = db.Column(db.String(10))
    class_name = db.Column(db.String(10))
    role = db.Column(db.Enum('student', 'admin', name='user_roles'), default='student', nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    last_login = db.Column(db.DateTime)
    
    # リレーション
    carts = db.relationship('Cart', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    @validates('email')
    def validate_email(self, key, address):
        """メールアドレスのバリデーション"""
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', address):
            raise ValueError('Invalid email address')
        return address.lower()
    
    @validates('username')
    def validate_username(self, key, username):
        """ユーザー名のバリデーション"""
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValueError('Username can only contain letters, numbers, and underscores')
        if len(username) < 3:
            raise ValueError('Username must be at least 3 characters long')
        return username
    
    def set_password(self, password):
        """パスワードをハッシュ化して設定"""
        if len(password) < 6:
            raise ValueError('Password must be at least 6 characters long')
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """パスワードの検証"""
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        """フルネーム"""
        return f"{self.last_name} {self.first_name}"
    
    @property
    def is_admin(self):
        """管理者かどうか"""
        return self.role == 'admin'
    
    @property
    def is_student(self):
        """学生かどうか"""
        return self.role == 'student'
    
    def to_dict(self, include_sensitive=False):
        """辞書形式に変換"""
        base_dict = super().to_dict()
        base_dict.update({
            'user_id': self.user_id,
            'school_id': self.school_id,
            'school_name': self.school.school_name if self.school else None,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'student_id': self.student_id,
            'grade': self.grade,
            'class_name': self.class_name,
            'role': self.role,
            'phone': self.phone,
            'address': self.address,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None
        })
        
        if include_sensitive:
            base_dict['password_hash'] = self.password_hash
        
        return base_dict
    
    @classmethod
    def find_by_email(cls, email):
        """メールアドレスでユーザーを検索"""
        return cls.query.filter_by(email=email.lower()).first()
    
    @classmethod
    def find_by_username(cls, username):
        """ユーザー名でユーザーを検索"""
        return cls.query.filter_by(username=username).first()
    
    @classmethod
    def get_students_by_school(cls, school_id):
        """学校IDで学生を取得"""
        return cls.query.filter_by(school_id=school_id, role='student').all()
    
    @classmethod
    def search(cls, query=None, school_id=None, role=None, is_active=None):
        """ユーザー検索"""
        users = cls.query
        
        if query:
            users = users.filter(
                db.or_(
                    cls.username.contains(query),
                    cls.first_name.contains(query),
                    cls.last_name.contains(query),
                    cls.email.contains(query),
                    cls.student_id.contains(query)
                )
            )
        
        if school_id:
            users = users.filter_by(school_id=school_id)
        
        if role:
            users = users.filter_by(role=role)
        
        if is_active is not None:
            users = users.filter_by(is_active=is_active)
        
        return users.order_by(cls.last_name, cls.first_name)