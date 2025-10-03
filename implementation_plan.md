# 技術実装計画・開発ガイド

## 開発環境構成

### バックエンド (Flask)
```
textbook_system/
├── app.py                  # アプリケーションエントリーポイント
├── config.py              # 設定ファイル
├── requirements.txt       # Python依存関係
├── models/                # データベースモデル
│   ├── __init__.py
│   ├── user.py
│   ├── school.py
│   ├── textbook.py
│   ├── order.py
│   └── cart.py
├── views/                 # ビュー（ルート）
│   ├── __init__.py
│   ├── auth.py
│   ├── textbooks.py
│   ├── orders.py
│   ├── admin.py
│   └── reports.py
├── utils/                 # ユーティリティ
│   ├── __init__.py
│   ├── auth.py           # JWT認証
│   ├── decorators.py     # デコレーター
│   └── helpers.py        # ヘルパー関数
├── static/               # 静的ファイル
│   ├── css/
│   ├── js/
│   └── images/
├── templates/            # HTMLテンプレート
│   ├── base.html
│   ├── auth/
│   ├── student/
│   └── admin/
└── tests/                # テストファイル
    ├── __init__.py
    ├── test_auth.py
    ├── test_textbooks.py
    └── test_orders.py
```

## 主要技術スタック

### バックエンド
- **Flask 2.3+**: Webフレームワーク
- **SQLAlchemy**: ORM
- **PostgreSQL**: データベース
- **Flask-JWT-Extended**: JWT認証
- **Flask-Mail**: メール送信
- **Flask-CORS**: CORS対応
- **bcrypt**: パスワードハッシュ化
- **Marshmallow**: シリアライゼーション
- **Celery**: 非同期処理（オプション）

### フロントエンド
- **HTML5/CSS3/JavaScript (ES6+)**
- **Bootstrap 5**: CSSフレームワーク
- **Chart.js**: グラフ表示
- **SweetAlert2**: アラート・モーダル
- **DataTables**: テーブル機能強化

### インフラ・デプロイ
- **Render.com**: ホスティング
- **PostgreSQL**: データベース（Render提供）
- **Cloudinary**: 画像アップロード（オプション）

## フェーズ別実装計画

### Phase 1: 基盤構築 (2-3週間)

#### Week 1: データベース・認証基盤
1. **プロジェクトセットアップ**
   ```bash
   mkdir textbook_system
   cd textbook_system
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install flask flask-sqlalchemy flask-jwt-extended bcrypt
   ```

2. **データベースモデル実装**
   - PostgreSQL接続設定
   - 全テーブルのモデル作成
   - マイグレーション設定

3. **認証システム**
   - JWT認証実装
   - ユーザー登録・ログイン
   - パスワードリセット機能

#### Week 2-3: コアAPI実装
1. **教科書関連API**
   - CRUD操作
   - 検索・フィルター機能
   - 画像アップロード

2. **カート・注文API**
   - カート操作
   - 注文作成・管理
   - 在庫管理

### Phase 2: フロントエンド開発 (3-4週間)

#### Week 4-5: 学生向け画面
1. **認証画面**
   - ログイン・登録フォーム
   - レスポンシブ対応

2. **教科書閲覧機能**
   - 一覧・詳細表示
   - 検索・フィルター

3. **カート・注文機能**
   - カート操作
   - 注文フロー

#### Week 6-7: 管理者向け画面
1. **管理ダッシュボード**
   - 売上・在庫サマリー
   - グラフ表示

2. **各種管理機能**
   - 教科書・ユーザー・学校管理
   - 注文処理

### Phase 3: 高度機能・最適化 (2週間)

#### Week 8-9: 完成・デプロイ
1. **レポート機能**
   - CSVエクスポート
   - グラフィカルレポート

2. **テスト・デバッグ**
   - 単体テスト
   - 結合テスト

3. **デプロイ・公開**
   - Render.com設定
   - 本番環境テスト

## 重要な実装ポイント

### 1. セキュリティ対策
```python
# JWT認証デコレーター例
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity

def auth_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        verify_jwt_in_request()
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        verify_jwt_in_request()
        current_user = get_jwt_identity()
        if not current_user or current_user.get('role') != 'admin':
            return {'error': 'Admin access required'}, 403
        return f(*args, **kwargs)
    return decorated_function
```

### 2. データバリデーション
```python
from marshmallow import Schema, fields, validate

class TextbookSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    price = fields.Decimal(required=True, validate=validate.Range(min=0))
    stock_quantity = fields.Int(required=True, validate=validate.Range(min=0))
    category_id = fields.Int(required=True)
    grade_level = fields.Str(validate=validate.Length(max=20))
    subject = fields.Str(validate=validate.Length(max=100))
```

### 3. エラーハンドリング
```python
@app.errorhandler(404)
def not_found(error):
    return {
        'error': {
            'code': 'NOT_FOUND',
            'message': 'Resource not found'
        }
    }, 404

@app.errorhandler(ValidationError)
def handle_validation_error(error):
    return {
        'error': {
            'code': 'VALIDATION_ERROR',
            'message': 'Validation failed',
            'details': error.messages
        }
    }, 422
```

### 4. 在庫管理ロジック
```python
def create_order(user_id, cart_items):
    try:
        # トランザクション開始
        with db.session.begin():
            # 在庫チェック
            for item in cart_items:
                textbook = Textbook.query.get(item['textbook_id'])
                if textbook.stock_quantity < item['quantity']:
                    raise InsufficientStockError(
                        f"Insufficient stock for {textbook.title}"
                    )
            
            # 注文作成
            order = Order(user_id=user_id, ...)
            db.session.add(order)
            
            # 在庫減算
            for item in cart_items:
                textbook = Textbook.query.get(item['textbook_id'])
                textbook.stock_quantity -= item['quantity']
                
                order_item = OrderItem(
                    order_id=order.id,
                    textbook_id=item['textbook_id'],
                    quantity=item['quantity'],
                    unit_price=textbook.price
                )
                db.session.add(order_item)
            
            # カートクリア
            Cart.query.filter_by(user_id=user_id).delete()
            
        return order
    
    except Exception as e:
        db.session.rollback()
        raise e
```

## パフォーマンス最適化

### 1. データベース最適化
- 適切なインデックス設定
- クエリの最適化（N+1問題対策）
- ページネーション実装

### 2. フロントエンド最適化
- 画像の遅延読み込み
- JavaScriptの最小化
- キャッシュ戦略

### 3. APIレスポンス最適化
```python
# ページネーション例
def paginate_query(query, page, per_page=20):
    items = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    return {
        'items': [item.to_dict() for item in items.items],
        'total': items.total,
        'page': page,
        'per_page': per_page,
        'pages': items.pages
    }
```

## テスト戦略

### 1. 単体テスト
```python
import unittest
from app import create_app, db
from models.user import User

class UserModelTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_password_hashing(self):
        user = User(username='test', email='test@example.com')
        user.set_password('password')
        self.assertTrue(user.check_password('password'))
        self.assertFalse(user.check_password('wrongpassword'))
```

### 2. APIテスト
```python
class AuthAPITest(unittest.TestCase):
    def test_user_registration(self):
        response = self.client.post('/api/v1/auth/register', 
            json={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'password123',
                'school_id': 1
            })
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('token', data)
```

## デプロイメント設定

### Render.com設定例
```yaml
# render.yaml
services:
  - type: web
    name: textbook-system
    env: python
    buildCommand: "pip install -r requirements.txt"
    startCommand: "gunicorn app:app"
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: textbook-db
          property: connectionString
      - key: SECRET_KEY
        generateValue: true
      - key: JWT_SECRET_KEY
        generateValue: true

databases:
  - name: textbook-db
    databaseName: textbook_system
    user: admin
```

### 環境変数設定
```python
# config.py
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'postgresql://localhost/textbook_system'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'postgresql://localhost/textbook_system_dev'

class ProductionConfig(Config):
    DEBUG = False
    # 本番環境固有の設定
```

## ドキュメント作成

### 1. API仕様書
- OpenAPI/Swagger形式
- リクエスト・レスポンス例
- エラーコード一覧

### 2. 使用説明書
- 学生向け操作マニュアル
- 管理者向け操作マニュアル
- FAQ・トラブルシューティング

### 3. 開発者向け文書
- セットアップガイド
- コーディング規約
- デプロイメント手順