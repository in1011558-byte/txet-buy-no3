# 教科書販売・管理サイト API設計

## ベースURL
```
https://your-app.render.com/api/v1
```

## 認証
- JWT (JSON Web Token) を使用
- `Authorization: Bearer <token>` ヘッダーで認証

## 1. 認証関連API

### POST /auth/register
新規ユーザー登録
```json
// Request Body
{
    "username": "student001",
    "email": "student@example.com",
    "password": "password123",
    "first_name": "太郎",
    "last_name": "田中",
    "school_id": 1,
    "student_id": "S2024001",
    "grade": "1年",
    "class_name": "A組"
}

// Response
{
    "message": "User registered successfully",
    "user_id": 123,
    "token": "jwt_token_here"
}
```

### POST /auth/login
ログイン
```json
// Request Body
{
    "email": "student@example.com",
    "password": "password123"
}

// Response
{
    "message": "Login successful",
    "token": "jwt_token_here",
    "user": {
        "user_id": 123,
        "username": "student001",
        "email": "student@example.com",
        "role": "student",
        "school_id": 1
    }
}
```

### POST /auth/refresh
トークンリフレッシュ

### POST /auth/logout
ログアウト

### POST /auth/password-reset
パスワードリセット要求

## 2. 学校管理API

### GET /schools
学校一覧取得（管理者のみ）
```json
// Response
{
    "schools": [
        {
            "school_id": 1,
            "school_name": "東京高等学校",
            "prefecture": "東京都",
            "city": "渋谷区",
            "is_active": true
        }
    ],
    "total": 10,
    "page": 1,
    "per_page": 20
}
```

### POST /schools
学校新規作成（管理者のみ）
```json
// Request Body
{
    "school_name": "大阪高等学校",
    "prefecture": "大阪府",
    "city": "大阪市",
    "address": "大阪市中央区1-1-1",
    "phone": "06-1234-5678",
    "email": "info@osaka-hs.ac.jp"
}
```

### GET /schools/{school_id}
学校詳細取得

### PUT /schools/{school_id}
学校情報更新（管理者のみ）

### DELETE /schools/{school_id}
学校削除（管理者のみ）

## 3. ユーザー管理API

### GET /users
ユーザー一覧取得（管理者のみ）
```json
// Query Parameters
// ?school_id=1&role=student&page=1&per_page=20&search=田中

// Response
{
    "users": [
        {
            "user_id": 123,
            "username": "student001",
            "email": "student@example.com",
            "first_name": "太郎",
            "last_name": "田中",
            "school_name": "東京高等学校",
            "role": "student",
            "is_active": true,
            "last_login": "2024-03-15T10:30:00Z"
        }
    ],
    "total": 50,
    "page": 1,
    "per_page": 20
}
```

### GET /users/{user_id}
ユーザー詳細取得

### PUT /users/{user_id}
ユーザー情報更新

### PUT /users/{user_id}/status
ユーザーのアクティブ状態変更（管理者のみ）

### GET /users/me
自分のプロフィール取得

### PUT /users/me
自分のプロフィール更新

## 4. カテゴリ管理API

### GET /categories
カテゴリ一覧取得

### POST /categories
カテゴリ作成（管理者のみ）

### PUT /categories/{category_id}
カテゴリ更新（管理者のみ）

### DELETE /categories/{category_id}
カテゴリ削除（管理者のみ）

## 5. 教科書管理API

### GET /textbooks
教科書一覧取得
```json
// Query Parameters
// ?category_id=1&grade_level=1年&subject=数学&search=algebra&page=1&per_page=20

// Response
{
    "textbooks": [
        {
            "textbook_id": 1,
            "title": "高校数学I",
            "category_name": "数学",
            "price": 1200.00,
            "stock_quantity": 50,
            "grade_level": "1年",
            "subject": "数学",
            "image_url": "/images/textbook1.jpg",
            "is_active": true
        }
    ],
    "total": 100,
    "page": 1,
    "per_page": 20
}
```

### GET /textbooks/{textbook_id}
教科書詳細取得

### POST /textbooks
教科書新規作成（管理者のみ）
```json
// Request Body
{
    "title": "高校化学II",
    "category_id": 2,
    "price": 1500.00,
    "stock_quantity": 30,
    "grade_level": "2年",
    "subject": "化学",
    "image_url": "/images/chemistry2.jpg"
}
```

### PUT /textbooks/{textbook_id}
教科書情報更新（管理者のみ）

### DELETE /textbooks/{textbook_id}
教科書削除（管理者のみ）

### PUT /textbooks/{textbook_id}/stock
在庫数更新（管理者のみ）

## 6. カート機能API

### GET /cart
カート内容取得
```json
// Response
{
    "cart_items": [
        {
            "cart_id": 1,
            "textbook_id": 1,
            "textbook_title": "高校数学I",
            "price": 1200.00,
            "quantity": 2,
            "subtotal": 2400.00,
            "added_at": "2024-03-15T10:00:00Z"
        }
    ],
    "total_amount": 2400.00,
    "total_items": 1
}
```

### POST /cart
カートに教科書追加
```json
// Request Body
{
    "textbook_id": 1,
    "quantity": 2
}
```

### PUT /cart/{cart_id}
カート内アイテムの数量変更

### DELETE /cart/{cart_id}
カートからアイテム削除

### DELETE /cart
カート全体クリア

## 7. 注文管理API

### GET /orders
注文履歴取得
```json
// Query Parameters (管理者の場合)
// ?user_id=123&status=pending&start_date=2024-01-01&end_date=2024-03-31

// Response
{
    "orders": [
        {
            "order_id": 1,
            "user_name": "田中太郎",
            "total_amount": 2400.00,
            "status": "pending",
            "ordered_at": "2024-03-15T11:00:00Z",
            "items_count": 2
        }
    ],
    "total": 25,
    "page": 1,
    "per_page": 20
}
```

### GET /orders/{order_id}
注文詳細取得
```json
// Response
{
    "order_id": 1,
    "user": {
        "user_id": 123,
        "name": "田中太郎",
        "email": "student@example.com"
    },
    "total_amount": 2400.00,
    "status": "pending",
    "payment_method": "bank_transfer",
    "shipping_address": "東京都渋谷区...",
    "notes": "午前中配送希望",
    "ordered_at": "2024-03-15T11:00:00Z",
    "items": [
        {
            "textbook_id": 1,
            "textbook_title": "高校数学I",
            "quantity": 2,
            "unit_price": 1200.00,
            "total_price": 2400.00
        }
    ]
}
```

### POST /orders
注文作成
```json
// Request Body
{
    "payment_method": "bank_transfer",
    "shipping_address": "東京都渋谷区1-1-1",
    "notes": "午前中配送希望"
}

// Response
{
    "message": "Order created successfully",
    "order_id": 1,
    "total_amount": 2400.00
}
```

### PUT /orders/{order_id}/status
注文ステータス更新（管理者のみ）
```json
// Request Body
{
    "status": "shipped",
    "notes": "佐川急便で発送済み"
}
```

### DELETE /orders/{order_id}
注文キャンセル

## 8. レポート機能API

### GET /reports/sales
売上レポート（管理者のみ）
```json
// Query Parameters
// ?start_date=2024-01-01&end_date=2024-03-31&group_by=month

// Response
{
    "summary": {
        "total_sales": 150000.00,
        "total_orders": 125,
        "average_order_value": 1200.00
    },
    "data": [
        {
            "period": "2024-01",
            "sales": 45000.00,
            "orders": 35
        }
    ]
}
```

### GET /reports/inventory
在庫レポート（管理者のみ）

### GET /reports/users
ユーザーレポート（管理者のみ）

### GET /reports/export/{report_type}
レポートCSVエクスポート（管理者のみ）

## エラーレスポンス形式

```json
{
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Validation failed",
        "details": [
            {
                "field": "email",
                "message": "Invalid email format"
            }
        ]
    },
    "timestamp": "2024-03-15T12:00:00Z"
}
```

## HTTPステータスコード

- `200 OK`: 成功
- `201 Created`: 作成成功
- `400 Bad Request`: リクエストエラー
- `401 Unauthorized`: 認証エラー
- `403 Forbidden`: 権限エラー
- `404 Not Found`: リソースが見つからない
- `409 Conflict`: 競合エラー（重複など）
- `422 Unprocessable Entity`: バリデーションエラー
- `500 Internal Server Error`: サーバーエラー