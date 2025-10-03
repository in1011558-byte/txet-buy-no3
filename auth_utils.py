from functools import wraps
from flask import jsonify, request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from models.user import User
import re

def validate_email(email):
    """メールアドレスの形式をチェック"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """パスワードの強度をチェック"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    if len(password) > 128:
        return False, "Password is too long"
    
    # 英数字を含むかチェック（オプション）
    if not re.search(r'[a-zA-Z]', password) or not re.search(r'\d', password):
        return False, "Password should contain both letters and numbers"
    
    return True, "Password is valid"

def validate_username(username):
    """ユーザー名の形式をチェック"""
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 50:
        return False, "Username is too long"
    
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username can only contain letters, numbers, and underscores"
    
    return True, "Username is valid"

def jwt_required(f):
    """JWT認証が必要なエンドポイント用デコレーター"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            
            # ユーザーが存在し、アクティブかチェック
            current_user = User.query.get(current_user_id)
            if not current_user or not current_user.is_active:
                return jsonify({
                    'error': {
                        'code': 'USER_INACTIVE',
                        'message': 'User account is inactive or not found'
                    }
                }), 401
            
            # 現在のユーザー情報を関数に渡す
            return f(current_user=current_user, *args, **kwargs)
            
        except Exception as e:
            return jsonify({
                'error': {
                    'code': 'AUTHENTICATION_ERROR',
                    'message': 'Authentication failed'
                }
            }), 401
    
    return decorated_function

def admin_required(f):
    """管理者権限が必要なエンドポイント用デコレーター"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            
            current_user = User.query.get(current_user_id)
            if not current_user or not current_user.is_active:
                return jsonify({
                    'error': {
                        'code': 'USER_INACTIVE',
                        'message': 'User account is inactive or not found'
                    }
                }), 401
            
            if not current_user.is_admin:
                return jsonify({
                    'error': {
                        'code': 'INSUFFICIENT_PRIVILEGES',
                        'message': 'Admin privileges required'
                    }
                }), 403
            
            return f(current_user=current_user, *args, **kwargs)
            
        except Exception as e:
            return jsonify({
                'error': {
                    'code': 'AUTHENTICATION_ERROR',
                    'message': 'Authentication failed'
                }
            }), 401
    
    return decorated_function

def school_access_required(f):
    """学校アクセス権限チェック（管理者は全学校、学生は所属学校のみ）"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            
            current_user = User.query.get(current_user_id)
            if not current_user or not current_user.is_active:
                return jsonify({
                    'error': {
                        'code': 'USER_INACTIVE',
                        'message': 'User account is inactive or not found'
                    }
                }), 401
            
            # URLパラメータから学校IDを取得
            school_id = request.view_args.get('school_id') or request.json.get('school_id') if request.json else None
            
            # 管理者は全学校にアクセス可能
            if current_user.is_admin:
                return f(current_user=current_user, *args, **kwargs)
            
            # 学生は所属学校のみアクセス可能
            if school_id and int(school_id) != current_user.school_id:
                return jsonify({
                    'error': {
                        'code': 'ACCESS_DENIED',
                        'message': 'Access to this school data is not allowed'
                    }
                }), 403
            
            return f(current_user=current_user, *args, **kwargs)
            
        except Exception as e:
            return jsonify({
                'error': {
                    'code': 'AUTHENTICATION_ERROR',
                    'message': 'Authentication failed'
                }
            }), 401
    
    return decorated_function

def get_current_user():
    """現在のユーザーを取得（JWTから）"""
    try:
        current_user_id = get_jwt_identity()
        if current_user_id:
            return User.query.get(current_user_id)
    except:
        pass
    return None

def create_error_response(code, message, details=None, status_code=400):
    """統一されたエラーレスポンスを作成"""
    error_response = {
        'error': {
            'code': code,
            'message': message
        }
    }
    
    if details:
        error_response['error']['details'] = details
    
    return jsonify(error_response), status_code

def create_success_response(data=None, message=None, status_code=200):
    """統一された成功レスポンスを作成"""
    response = {}
    
    if message:
        response['message'] = message
    
    if data:
        response.update(data)
    
    return jsonify(response), status_code