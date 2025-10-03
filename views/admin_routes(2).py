from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from marshmallow import Schema, fields, validates, ValidationError

from models import db
from models.school import School
from models.school_auth import SchoolAuth
from models.user import User
from models.textbook import Textbook
from models.category import Category
from models.order import Order
from utils.auth import admin_required, create_error_response, create_success_response

admin_bp = Blueprint('admin', __name__)

# スキーマ定義
class SchoolCreateSchema(Schema):
    """学校作成用スキーマ"""
    school_name = fields.Str(required=True)
    prefecture = fields.Str(required=True)
    city = fields.Str(required=True)
    address = fields.Str()
    phone = fields.Str()
    email = fields.Email()
    login_id = fields.Str(required=True)
    password = fields.Str(required=True)

class SchoolUpdateSchema(Schema):
    """学校更新用スキーマ"""
    school_name = fields.Str()
    prefecture = fields.Str()
    city = fields.Str()
    address = fields.Str()
    phone = fields.Str()
    email = fields.Email()
    is_active = fields.Bool()

class TextbookCreateSchema(Schema):
    """教科書作成用スキーマ"""
    category_id = fields.Int(required=True)
    title = fields.Str(required=True)
    price = fields.Decimal(required=True, as_string=True)
    stock_quantity = fields.Int(required=True)
    grade_level = fields.Str()
    subject = fields.Str()
    image_url = fields.Str()

school_create_schema = SchoolCreateSchema()
school_update_schema = SchoolUpdateSchema()
textbook_create_schema = TextbookCreateSchema()

# ==================== 学校管理 ====================

@admin_bp.route('/schools', methods=['GET'])
@admin_required
def get_schools(current_user):
    """学校一覧取得"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search')
        prefecture = request.args.get('prefecture')
        
        schools_query = School.search(query=search, prefecture=prefecture)
        
        pagination = schools_query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        schools_data = [school.to_dict() for school in pagination.items]
        
        return create_success_response({
            'schools': schools_data,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        })
        
    except Exception as e:
        return create_error_response('FETCH_FAILED', f'Failed to fetch schools: {str(e)}', status_code=500)

@admin_bp.route('/schools', methods=['POST'])
@admin_required
def create_school(current_user):
    """学校新規作成"""
    try:
        json_data = request.get_json()
        if not json_data:
            return create_error_response('INVALID_INPUT', 'No input data provided')
        
        data = school_create_schema.load(json_data)
        
    except ValidationError as e:
        return create_error_response('VALIDATION_ERROR', 'Validation failed', e.messages, 422)
    except Exception as e:
        return create_error_response('INVALID_INPUT', 'Invalid input data')
    
    try:
        # 学校作成
        school = School(
            school_name=data['school_name'],
            prefecture=data['prefecture'],
            city=data['city'],
            address=data.get('address'),
            phone=data.get('phone'),
            email=data.get('email')