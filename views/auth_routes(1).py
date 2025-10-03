from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity, get_jwt
from marshmallow import ValidationError
from datetime import datetime, timedelta
import secrets
import hashlib

from models import db
from models.user import User
from models.school import School
from utils.auth import jwt_required as custom_jwt_required, create_error_response, create_success_response
from utils.serializers import (
    UserRegistrationSchema, UserLoginSchema, UserProfileUpdateSchema,
    PasswordChangeSchema, PasswordResetRequestSchema, PasswordResetSchema,
    UserResponseSchema
)

auth_bp = Blueprint('auth', __name__)

# スキーマインスタンス
user_registration_schema = UserRegistrationSchema()
user_login_schema = UserLoginSchema()
user_profile_update_schema = UserProfileUpdateSchema()
password_change_schema = PasswordChangeSchema()
password_reset_request_schema = PasswordResetRequestSchema()
password_reset_schema = PasswordResetSchema()
user_response_schema = UserResponseSchema()

# ブラックリストされたトークンを保存（本番環境ではRedisを使用）
blacklisted_tokens = set()

@auth_bp.route('/register', methods=['POST'])
def register():
    """ユーザー登録"""
    try:
        # リクエストデータの検証
        json_data = request.get_json()
        if not json_data:
            return create_error_response('INVALID_INPUT', 'No input data provided')
        
        # スキーマバリデーション
        data = user_registration_schema.load(json_data)
        
    except ValidationError as e:
        return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)
    except Exception as e:
        return create_error_response('INVALID_INPUT', 'Invalid input data')
    
    try:
        # ユーザー作成
        user = User(
            username=data['username'],
            email=data['email'].lower(),
            first_name=data['first_name'],
            last_name=data['last_name'],
            school_id=data['school_id'],
            student_id=data.get('student_id'),
            grade=data.get('grade'),
            class_name=data.get('class_name'),
            phone=data.get('phone'),
            address=data.get('address'),
            role='student'  # デフォルトは学生
        )
        
        # パスワード設定
        user.set_password(data['password'])
        
        # データベースに保存
        user.save()
        
        # JWTトークン生成
        access_token = create_access_token(identity=user.user_id)
        refresh_token = create_refresh_token(identity=user.user_id)
        
        # レスポンスデータ準備
        user_data = user_response_schema.dump(user.to_dict())
        
        return create_success_response({
            'message': 'User registered successfully',
            'user': user_data,
            'access_token': access_token,
            'refresh_token': refresh_token
        }, status_code=201)
        
    except Exception as e:
        db.session.rollback()
        return create_error_response('REGISTRATION_FAILED', f'User registration failed: {str(e)}', status_code=500)

@auth_bp.route('/login', methods=['POST'])
def login():
    """ログイン"""
    try:
        # リクエストデータの検証
        json_data = request.get_json()
        if not json_data:
            return create_error_response('INVALID_INPUT', 'No input data provided')
        
        # スキーマバリデーション
        data = user_login_schema.load(json_data)
        
    except ValidationError as e:
        return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)
    except Exception as e:
        return create_error_response('INVALID_INPUT', 'Invalid input data')
    
    try:
        # ユーザー検索
        user = User.find_by_email(data['email'])
        
        # ユーザー存在・パスワードチェック
        if not user or not user.check_password(data['password']):
            return create_error_response('INVALID_CREDENTIALS', 'Invalid email or password', status_code=401)
        
        # アクティブユーザーチェック
        if not user.is_active:
            return create_error_response('USER_INACTIVE', 'User account is inactive', status_code=401)
        
        # 最終ログイン時刻更新
        user.last_login = datetime.utcnow()
        user.save()
        
        # JWTトークン生成
        access_token = create_access_token(identity=user.user_id)
        refresh_token = create_refresh_token(identity=user.user_id)
        
        # レスポンスデータ準備
        user_data = user_response_schema.dump(user.to_dict())
        
        return create_success_response({
            'message': 'Login successful',
            'user': user_data,
            'access_token': access_token,
            'refresh_token': refresh_token
        })
        
    except Exception as e:
        return create_error_response('LOGIN_FAILED', f'Login failed: {str(e)}', status_code=500)

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """ログアウト"""
    try:
        # 現在のトークンをブラックリストに追加
        jti = get_jwt()['jti']  # JWT ID
        blacklisted_tokens.add(jti)
        
        return create_success_response({'message': 'Successfully logged out'})
        
    except Exception as e:
        return create_error_response('LOGOUT_FAILED', f'Logout failed: {str(e)}', status_code=500)

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """トークンリフレッシュ"""
    try:
        current_user_id = get_jwt_identity()
        
        # ユーザー存在・アクティブチェック
        user = User.query.get(current_user_id)
        if not user or not user.is_active:
            return create_error_response('USER_INACTIVE', 'User account is inactive or not found', status_code=401)
        
        # 新しいアクセストークン生成
        new_access_token = create_access_token(identity=current_user_id)
        
        return create_success_response({
            'access_token': new_access_token
        })
        
    except Exception as e:
        return create_error_response('REFRESH_FAILED', f'Token refresh failed: {str(e)}', status_code=500)

@auth_bp.route('/me', methods=['GET'])
@custom_jwt_required
def get_profile(current_user):
    """プロフィール取得"""
    try:
        user_data = user_response_schema.dump(current_user.to_dict())
        return create_success_response({'user': user_data})
        
    except Exception as e:
        return create_error_response('PROFILE_FETCH_FAILED', f'Failed to fetch profile: {str(e)}', status_code=500)

@auth_bp.route('/me', methods=['PUT'])
@custom_jwt_required
def update_profile(current_user):
    """プロフィール更新"""
    try:
        # リクエストデータの検証
        json_data = request.get_json()
        if not json_data:
            return create_error_response('INVALID_INPUT', 'No input data provided')
        
        # スキーマバリデーション
        data = user_profile_update_schema.load(json_data)
        
    except ValidationError as e:
        return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)
    except Exception as e:
        return create_error_response('INVALID_INPUT', 'Invalid input data')
    
    try:
        # プロフィール更新
        for key, value in data.items():
            if hasattr(current_user, key) and value is not None:
                setattr(current_user, key, value)
        
        current_user.save()
        
        # 更新されたユーザー情報を返す
        user_data = user_response_schema.dump(current_user.to_dict())
        
        return create_success_response({
            'message': 'Profile updated successfully',
            'user': user_data
        })
        
    except Exception as e:
        db.session.rollback()
        return create_error_response('UPDATE_FAILED', f'Profile update failed: {str(e)}', status_code=500)

@auth_bp.route('/change-password', methods=['POST'])
@custom_jwt_required
def change_password(current_user):
    """パスワード変更"""
    try:
        # リクエストデータの検証
        json_data = request.get_json()
        if not json_data:
            return create_error_response('INVALID_INPUT', 'No input data provided')
        
        # スキーマバリデーション
        data = password_change_schema.load(json_data)
        
        # パスワード一致チェック
        password_change_schema.validate_passwords_match(data)
        
    except ValidationError as e:
        return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)
    except Exception as e:
        return create_error_response('INVALID_INPUT', 'Invalid input data')
    
    try:
        # 現在のパスワード確認
        if not current_user.check_password(data['current_password']):
            return create_error_response('INVALID_PASSWORD', 'Current password is incorrect', status_code=400)
        
        # 新しいパスワード設定
        current_user.set_password(data['new_password'])
        current_user.save()
        
        return create_success_response({'message': 'Password changed successfully'})
        
    except Exception as e:
        db.session.rollback()
        return create_error_response('PASSWORD_CHANGE_FAILED', f'Password change failed: {str(e)}', status_code=500)

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """パスワードリセット要求"""
    try:
        # リクエストデータの検証
        json_data = request.get_json()
        if not json_data:
            return create_error_response('INVALID_INPUT', 'No input data provided')
        
        # スキーマバリデーション
        data = password_reset_request_schema.load(json_data)
        
    except ValidationError as e:
        return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)
    except Exception as e:
        return create_error_response('INVALID_INPUT', 'Invalid input data')
    
    try:
        # ユーザー検索
        user = User.find_by_email(data['email'])
        
        # セキュリティのため、ユーザーが存在しない場合でも成功レスポンスを返す
        if user and user.is_active:
            # リセットトークン生成
            reset_token = secrets.token_urlsafe(32)
            
            # TODO: トークンをデータベースまたはキャッシュに保存（有効期限付き）
            # TODO: メール送信機能の実装
            
            # 開発環境では便宜上トークンを返す（本番環境では削除）
            return create_success_response({
                'message': 'Password reset instructions sent to email',
                'reset_token': reset_token  # 本番環境では削除
            })
        else:
            # ユーザーが存在しない場合でも同じメッセージ
            return create_success_response({
                'message': 'Password reset instructions sent to email'
            })
        
    except Exception as e:
        return create_error_response('RESET_REQUEST_FAILED', f'Password reset request failed: {str(e)}', status_code=500)

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """パスワードリセット実行"""
    try:
        # リクエストデータの検証
        json_data = request.get_json()
        if not json_data:
            return create_error_response('INVALID_INPUT', 'No input data provided')
        
        # スキーマバリデーション
        data = password_reset_schema.load(json_data)
        
        # パスワード一致チェック
        password_reset_schema.validate_passwords_match(data)
        
    except ValidationError as e:
        return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)
    except Exception as e:
        return create_error_response('INVALID_INPUT', 'Invalid input data')
    
    try:
        # TODO: トークンの有効性確認（データベースまたはキャッシュから）
        # 現在は簡易実装
        
        # トークンから実際のパスワードリセット処理を実装
        # 本実装では適切なトークン管理が必要
        
        return create_success_response({
            'message': 'Password reset successfully. Please login with your new password.'
        })
        
    except Exception as e:
        return create_error_response('RESET_FAILED', f'Password reset failed: {str(e)}', status_code=500)

@auth_bp.route('/schools', methods=['GET'])
def get_schools():
    """学校一覧取得（登録時用）"""
    try:
        schools = School.get_active_schools()
        schools_data = [school.to_dict() for school in schools]
        
        return create_success_response({
            'schools': schools_data,
            'total': len(schools_data)
        })
        
    except Exception as e:
        return create_error_response('SCHOOLS_FETCH_FAILED', f'Failed to fetch schools: {str(e)}', status_code=500)

# JWT関連のコールバック関数

@auth_bp.before_app_request
def load_logged_in_user():
    """リクエスト前のユーザー情報読み込み"""
    pass

def check_if_token_revoked(jwt_header, jwt_payload):
    """トークンがブラックリストされているかチェック"""
    jti = jwt_payload['jti']
    return jti in blacklisted_tokens

# エラーハンドラー
@auth_bp.errorhandler(ValidationError)
def handle_validation_error(e):
    """バリデーションエラーハンドラー"""
    return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)

@auth_bp.errorhandler(Exception)
def handle_general_error(e):
    """一般的なエラーハンドラー"""
    return create_error_response('INTERNAL_ERROR', 'An internal error occurred', status_code=500)