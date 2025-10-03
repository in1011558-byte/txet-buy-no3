# 認証API テストガイド

## 目次
1. [セットアップ](#セットアップ)
2. [APIエンドポイント](#apiエンドポイント)
3. [テストシナリオ](#テストシナリオ)
4. [cURLコマンド例](#curlコマンド例)

## セットアップ

### 1. サーバー起動
```bash
# 環境変数設定
export FLASK_APP=app.py
export FLASK_ENV=development

# データベース初期化
python setup_database.py

# サーバー起動
python app.py
```

サーバーは `http://localhost:5000` で起動します。

### 2. ヘルスチェック
```bash
curl http://localhost:5000/health
```

## APIエンドポイント

### 認証関連

| メソッド | エンドポイント | 説明 | 認証 |
|---------|--------------|------|-----|
| POST | `/api/v1/auth/register` | ユーザー登録 | 不要 |
| POST | `/api/v1/auth/login` | ログイン | 不要 |
| POST | `/api/v1/auth/logout` | ログアウト | 必要 |
| POST | `/api/v1/auth/refresh` | トークンリフレッシュ | 必要(Refresh) |
| GET | `/api/v1/auth/me` | プロフィール取得 | 必要 |
| PUT | `/api/v1/auth/me` | プロフィール更新 | 必要 |
| POST | `/api/v1/auth/change-password` | パスワード変更 | 必要 |
| POST | `/api/v1/auth/forgot-password` | パスワードリセット要求 | 不要 |
| GET | `/api/v1/auth/schools` | 学校一覧取得 | 不要 |

## テストシナリオ

### シナリオ1: 新規ユーザー登録からログインまで

#### 1. 学校一覧を取得
```bash
curl -X GET http://localhost:5000/api/v1/auth/schools
```

#### 2. ユーザー登録
```bash
curl -X POST http://localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newstudent",
    "email": "newstudent@example.com",
    "password": "password123",
    "first_name": "新規",
    "last_name": "学生",
    "school_id": 1,
    "student_id": "S2024100",
    "grade": "1年",
    "class_name": "A組"
  }'
```

**期待されるレスポンス:**
```json
{
  "message": "User registered successfully",
  "user": {
    "user_id": 4,
    "username": "newstudent",
    "email": "newstudent@example.com",
    "role": "student",
    ...
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### 3. ログイン
```bash
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newstudent@example.com",
    "password": "password123"
  }'
```

### シナリオ2: プロフィール管理

#### 1. プロフィール取得
```bash
curl -X GET http://localhost:5000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### 2. プロフィール更新
```bash
curl -X PUT http://localhost:5000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "090-1234-5678",
    "address": "東京都渋谷区..."
  }'
```

#### 3. パスワード変更
```bash
curl -X POST http://localhost:5000/api/v1/auth/change-password \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "password123",
    "new_password": "newpassword456",
    "confirm_password": "newpassword456"
  }'
```

### シナリオ3: トークン管理

#### 1. トークンリフレッシュ
```bash
curl -X POST http://localhost:5000/api/v1/auth/refresh \
  -H "Authorization: Bearer YOUR_REFRESH_TOKEN"
```

#### 2. ログアウト
```bash
curl -X POST http://localhost:5000/api/v1/auth/logout \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## cURLコマンド例

### 既存アカウントでログイン（管理者）
```bash
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "admin123"
  }'
```

### 既存アカウントでログイン（学生）
```bash
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student001@example.com",
    "password": "student123"
  }'
```

## エラーレスポンス例

### バリデーションエラー
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": {
      "email": ["Email already registered"],
      "password": ["Length must be at least 6"]
    }
  }
}
```

### 認証エラー
```json
{
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Invalid email or password"
  }
}
```

### トークンエラー
```json
{
  "error": {
    "code": "MISSING_TOKEN",
    "message": "Authentication token is required"
  }
}
```

## Postman / Insomnia用

### 環境変数設定
```
BASE_URL: http://localhost:5000
ACCESS_TOKEN: (ログイン後に設定)
REFRESH_TOKEN: (ログイン後に設定)
```

### 認証ヘッダー設定
```
Authorization: Bearer {{ACCESS_TOKEN}}
```

## 自動テスト実行

```bash
# 全テスト実行
python -m pytest tests/test_auth_api.py -v

# 特定テスト実行
python -m pytest tests/test_auth_api.py::AuthAPITestCase::test_user_login_success -v

# カバレッジ付き実行
python -m pytest tests/test_auth_api.py --cov=views.auth --cov-report=html
```

## トラブルシューティング

### よくあるエラー

1. **データベース接続エラー**
   ```
   解決策: PostgreSQLが起動しているか確認
   ```

2. **トークン期限切れ**
   ```
   解決策: /auth/refresh エンドポイントで新しいトークンを取得
   ```

3. **CORS エラー**
   ```
   解決策: config.pyのCORS設定を確認
   ```

## セキュリティ注意事項

1. **本番環境では:**
   - SECRET_KEYとJWT_SECRET_KEYを強力なランダム文字列に変更
   - HTTPSを使用
   - レート制限を実装
   - トークンブラックリストにRedisを使用

2. **パスワードポリシー:**
   - 最小6文字（本番では8文字以上推奨）
   - 英数字を含む
   - 定期的な変更を推奨

3. **トークン管理:**
   - アクセストークン: 24時間有効
   - リフレッシュトークン: 30日間有効
   - 適切に保管（LocalStorage推奨）