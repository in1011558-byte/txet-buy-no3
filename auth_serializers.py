from marshmallow import Schema, fields, validate, validates, ValidationError
from models.user import User
from models.school import School

class UserRegistrationSchema(Schema):
    """ユーザー登録用スキーマ"""
    username = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=50),
        error_messages={'required': 'Username is required'}
    )
    email = fields.Email(
        required=True,
        error_messages={'required': 'Email is required', 'invalid': 'Invalid email format'}
    )
    password = fields.Str(
        required=True,
        validate=validate.Length(min=6, max=128),
        error_messages={'required': 'Password is required'}
    )
    first_name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50),
        error_messages={'required': 'First name is required'}
    )
    last_name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50),
        error_messages={'required': 'Last name is required'}
    )
    school_id = fields.Int(
        required=True,
        error_messages={'required': 'School ID is required'}
    )
    student_id = fields.Str(validate=validate.Length(max=20))
    grade = fields.Str(validate=validate.Length(max=10))
    class_name = fields.Str(validate=validate.Length(max=10))
    phone = fields.Str(validate=validate.Length(max=20))
    address = fields.Str()
    
    @validates('username')
    def validate_username(self, value):
        """ユーザー名の重複チェック"""
        if User.find_by_username(value):
            raise ValidationError('Username already exists')
        return value
    
    @validates('email')
    def validate_email(self, value):
        """メールアドレスの重複チェック"""
        if User.find_by_email(value):
            raise ValidationError('Email already registered')
        return value
    
    @validates('school_id')
    def validate_school_id(self, value):
        """学校IDの存在チェック"""
        school = School.query.get(value)
        if not school or not school.is_active:
            raise ValidationError('Invalid or inactive school')
        return value

class UserLoginSchema(Schema):
    """ログイン用スキーマ"""
    email = fields.Email(
        required=True,
        error_messages={'required': 'Email is required', 'invalid': 'Invalid email format'}
    )
    password = fields.Str(
        required=True,
        error_messages={'required': 'Password is required'}
    )

class UserProfileUpdateSchema(Schema):
    """プロフィール更新用スキーマ"""
    first_name = fields.Str(validate=validate.Length(min=1, max=50))
    last_name = fields.Str(validate=validate.Length(min=1, max=50))
    student_id = fields.Str(validate=validate.Length(max=20))
    grade = fields.Str(validate=validate.Length(max=10))
    class_name = fields.Str(validate=validate.Length(max=10))
    phone = fields.Str(validate=validate.Length(max=20))
    address = fields.Str()

class PasswordChangeSchema(Schema):
    """パスワード変更用スキーマ"""
    current_password = fields.Str(
        required=True,
        error_messages={'required': 'Current password is required'}
    )
    new_password = fields.Str(
        required=True,
        validate=validate.Length(min=6, max=128),
        error_messages={'required': 'New password is required'}
    )
    confirm_password = fields.Str(
        required=True,
        error_messages={'required': 'Password confirmation is required'}
    )
    
    def validate_passwords_match(self, data, **kwargs):
        """パスワード確認の一致チェック"""
        if data.get('new_password') != data.get('confirm_password'):
            raise ValidationError({'confirm_password': ['Passwords do not match']})

class PasswordResetRequestSchema(Schema):
    """パスワードリセット要求用スキーマ"""
    email = fields.Email(
        required=True,
        error_messages={'required': 'Email is required', 'invalid': 'Invalid email format'}
    )

class PasswordResetSchema(Schema):
    """パスワードリセット用スキーマ"""
    token = fields.Str(
        required=True,
        error_messages={'required': 'Reset token is required'}
    )
    new_password = fields.Str(
        required=True,
        validate=validate.Length(min=6, max=128),
        error_messages={'required': 'New password is required'}
    )
    confirm_password = fields.Str(
        required=True,
        error_messages={'required': 'Password confirmation is required'}
    )
    
    def validate_passwords_match(self, data, **kwargs):
        """パスワード確認の一致チェック"""
        if data.get('new_password') != data.get('confirm_password'):
            raise ValidationError({'confirm_password': ['Passwords do not match']})

class UserResponseSchema(Schema):
    """ユーザー情報レスポンス用スキーマ"""
    user_id = fields.Int()
    username = fields.Str()
    email = fields.Str()
    first_name = fields.Str()
    last_name = fields.Str()
    full_name = fields.Str()
    school_id = fields.Int()
    school_name = fields.Str()
    student_id = fields.Str()
    grade = fields.Str()
    class_name = fields.Str()
    role = fields.Str()
    phone = fields.Str()
    address = fields.Str()
    is_active = fields.Bool()
    last_login = fields.DateTime()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()

class AdminUserUpdateSchema(Schema):
    """管理者によるユーザー更新用スキーマ"""
    username = fields.Str(validate=validate.Length(min=3, max=50))
    email = fields.Email()
    first_name = fields.Str(validate=validate.Length(min=1, max=50))
    last_name = fields.Str(validate=validate.Length(min=1, max=50))
    school_id = fields.Int()
    student_id = fields.Str(validate=validate.Length(max=20))
    grade = fields.Str(validate=validate.Length(max=10))
    class_name = fields.Str(validate=validate.Length(max=10))
    role = fields.Str(validate=validate.OneOf(['student', 'admin']))
    phone = fields.Str(validate=validate.Length(max=20))
    address = fields.Str()
    is_active = fields.Bool()
    
    @validates('username')
    def validate_username_unique(self, value):
        """ユーザー名の重複チェック（更新時は現在のユーザーを除く）"""
        existing_user = User.find_by_username(value)
        # 更新時は現在のユーザーIDと比較が必要（この部分は呼び出し側で処理）
        return value
    
    @validates('email')
    def validate_email_unique(self, value):
        """メールアドレスの重複チェック（更新時は現在のユーザーを除く）"""
        existing_user = User.find_by_email(value)
        # 更新時は現在のユーザーIDと比較が必要（この部分は呼び出し側で処理）
        return value
    
    @validates('school_id')
    def validate_school_exists(self, value):
        """学校IDの存在チェック"""
        if value:
            school = School.query.get(value)
            if not school or not school.is_active:
                raise ValidationError('Invalid or inactive school')
        return value