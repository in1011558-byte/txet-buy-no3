# 教科書販売・管理システム（改訂版）

学校ごとの共通アカウントで管理する教科書販売システム

## 主な変更点

### ユーザー向け機能
- ✅ 個別登録不要：学校ごとの共通ID/PWでログイン
- ✅ シンプル検索：カテゴリ・学年・科目のフィルターのみ
- ✅ 注文簡略化：支払方法選択なし
- ✅ モバイル対応：レスポンシブデザイン、3列グリッド表示

### 管理者向け機能
- ✅ 学校管理：登録・編集・削除機能
- ✅ 生徒管理：タグ表示、クリックで詳細表示
- ✅ 教科書管理：在庫管理、CRUD操作
- ✅ 注文管理：ステータス更新、詳細確認

## セットアップ手順（更新版）

### 1. データベースセットアップ
```bash
python setup_database.py
```

### 2. サーバー起動
```bash
python app.py
```

### 3. アクセス
- **API**: http://localhost:5000
- **フロントエンド**: ブラウザで`login.html`を開く

## サンプルアカウント（学校ログイン）

| 学校 | ログインID | パスワード |
|------|-----------|-----------|
| 東京高等学校 | tokyo_school | school123 |
| 大阪高等学校 | osaka_school | school123 |
| 名古屋高等学校 | nagoya_school | school123 |

### 管理者アカウント
- **Email**: admin@example.com
- **Password**: admin123

## APIエンドポイント（更新版）

### 学校認証
- `POST /api/v1/school-auth/login` - 学校ログイン
- `GET /api/v1/school-auth/schools` - 学校一覧

### 教科書（学生用）
- `GET /api/v1/textbooks` - 教科書一覧（フィルター付き）
- `GET /api/v1/textbooks/{id}` - 教科書詳細
- `GET /api/v1/textbooks/categories` - カテゴリ一覧
- `GET /api/v1/textbooks/filters` - フィルターオプション

### カート・注文
- `GET /api/v1/orders/cart` - カート取得
- `POST /api/v1/orders/cart` - カート追加
- `PUT /api/v1/orders/cart/{id}` - カート更新
- `DELETE /api/v1/orders/cart/{id}` - カート削除
- `POST /api/v1/orders` - 注文作成（支払方法なし）
- `GET /api/v1/orders` - 注文履歴
- `POST /api/v1/orders/{id}/cancel` - 注文キャンセル

### 管理者機能
- `GET /api/v1/admin/dashboard` - ダッシュボード統計
- `GET /api/v1/admin/schools` - 学校一覧
- `POST /api/v1/admin/schools` - 学校作成
- `PUT /api/v1/admin/schools/{id}` - 学校更新
- `DELETE /api/v1/admin/schools/{id}` - 学校削除
- `GET /api/v1/admin/students` - 生徒一覧（タグ表示用）
- `GET /api/v1/admin/students/{id}` - 生徒詳細
- `GET /api/v1/admin/textbooks` - 教科書管理
- `POST /api/v1/admin/textbooks` - 教科書作成
- `PUT /api/v1/admin/textbooks/{id}` - 教科書更新
- `DELETE /api/v1/admin/textbooks/{id}` - 教科書削除
- `GET /api/v1/admin/orders` - 全注文一覧
- `PUT /api/v1/admin/orders/{id}/status` - ステータス更新

## フロントエンドページ

### 学生向け
1. **login.html** - ログイン画面
2. **textbooks.html** - 教科書一覧（3列グリッド・モバイル対応）
3. **cart.html** - カート画面
4. **orders.html** - 注文履歴

### 管理者向け
1. **admin-login.html** - 管理者ログイン
2. **admin-dashboard.html** - ダッシュボード
3. **admin-schools.html** - 学校管理
4. **admin-students.html** - 生徒管理（タグ表示）
5. **admin-textbooks.html** - 教科書管理
6. **admin-orders.html** - 注文管理

## レスポンシブデザイン

### ブレークポイント
- **デスクトップ**: 992px以上 - 3列表示
- **タブレット**: 576px〜992px - 2列表示
- **モバイル**: 576px未満 - 1列表示

### モバイル最適化
- タッチしやすいボタンサイズ（最小44x44px）
- 指に優しいスペーシング
- スクロール可能な横並びメニュー
- 固定ヘッダーで常時アクセス可能なカート

## テスト手順

### 1. 学校ログインテスト
```bash
curl -X POST http://localhost:5000/api/v1/school-auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "login_id": "tokyo_school",
    "password": "school123"
  }'
```

### 2. 教科書一覧取得
```bash
curl -X GET "http://localhost:5000/api/v1/textbooks?category_id=1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 3. カート追加
```bash
curl -X POST http://localhost:5000/api/v1/orders/cart \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "textbook_id": 1,
    "quantity": 2
  }'
```

### 4. 注文作成
```bash
curl -X POST http://localhost:5000/api/v1/orders \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "東京都渋谷区...",
    "notes": "午前中配送希望"
  }'
```

### 5. 管理者：学校作成
```bash
curl -X POST http://localhost:5000/api/v1/admin/schools \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "school_name": "福岡高等学校",
    "prefecture": "福岡県",
    "city": "福岡市",
    "address": "福岡市中央区...",
    "phone": "092-1234-5678",
    "email": "info@fukuoka-hs.ac.jp",
    "login_id": "fukuoka_school",
    "password": "school123"
  }'
```

## データベーススキーマ（追加）

### school_auths テーブル
```sql
CREATE TABLE school_auths (
    auth_id SERIAL PRIMARY KEY,
    school_id INTEGER UNIQUE NOT NULL REFERENCES schools(school_id) ON DELETE CASCADE,
    login_id VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 開発時の注意点

### セキュリティ
1. 本番環境では必ずHTTPSを使用
2. JWT_SECRET_KEYを強力なものに変更
3. CORS設定を本番ドメインに限定
4. レート制限の実装推奨

### パフォーマンス
1. 画像は適切なサイズに最適化
2. ページネーションで大量データに対応
3. データベースインデックスの活用
4. キャッシュ戦略（Redis推奨）

### ユーザビリティ
1. ローディング状態を明確に表示
2. エラーメッセージをわかりやすく
3. 成功フィードバックを即座に表示
4. タッチターゲットを十分に大きく

## トラブルシューティング

### ログインできない
1. データベースが初期化されているか確認
2. 正しいログインID/パスワードを使用しているか確認
3. ブラウザのコンソールでエラーを確認

### 教科書が表示されない
1. サンプルデータが投入されているか確認
2. アクセストークンが有効か確認
3. CORS設定を確認

### カートに追加できない
1. 在庫があるか確認
2. トークンが有効か確認
3. ネットワークタブでAPIレスポンスを確認

### 管理者機能にアクセスできない
1. 管理者アカウントでログインしているか確認
2. ロール（role）が'admin'になっているか確認
3. トークンに管理者権限が含まれているか確認

## 本番環境デプロイ（Render.com）

### 1. 環境変数設定
```
FLASK_CONFIG=production
SECRET_KEY=<生成した強力なキー>
JWT_SECRET_KEY=<生成した強力なキー>
DATABASE_URL=<PostgreSQL接続文字列>
```

### 2. 必要なファイル
- `requirements.txt` - 依存関係
- `Procfile` - `web: gunicorn app:app`
- `render.yaml` - Render設定ファイル

### 3. データベース初期化
```bash
# Renderのシェルで実行
python setup_database.py
```

## 今後の拡張案

### 機能追加
- [ ] メール通知機能
- [ ] 注文のCSVエクスポート
- [ ] 在庫アラート自動通知
- [ ] 注文統計グラフ表示
- [ ] 画像アップロード機能
- [ ] パスワードリセット機能（学校管理者向け）

### UI/UX改善
- [ ] ダークモード対応
- [ ] アニメーション強化
- [ ] オフライン対応（PWA化）
- [ ] 音声検索対応
- [ ] バーコードスキャン機能

### 管理機能強化
- [ ] ユーザーアクティビティログ
- [ ] 詳細なレポート機能
- [ ] 在庫予測機能
- [ ] 一括操作機能
- [ ] データバックアップ機能

## ライセンス

MIT License

## サポート

問題が発生した場合：
1. GitHubのIssuesで報告
2. ドキュメントを確認
3. サンプルデータで動作確認

---

**重要な変更点まとめ**

1. ✅ 学校ごとの共通ログイン方式に変更
2. ✅ キーワード検索を削除、フィルターのみに
3. ✅ 支払方法選択を削除
4. ✅ 学校の登録・削除機能追加
5. ✅ 生徒をタグ表示、クリックで詳細表示
6. ✅ 3列グリッドレイアウト（レスポンシブ対応）
7. ✅ モバイルフレンドリーなUI設計# 教科書販売・管理システム

学校内で使用される教科書の販売および管理を効率化するためのウェブアプリケーション

## 機能概要

### 学生向け機能
- ユーザー登録・ログイン
- 教科書の検索・閲覧
- ショッピングカート機能
- 注文処理・履歴確認

### 管理者向け機能
- 教科書管理（追加・編集・削除・在庫管理）
- 注文管理
- ユーザー管理
- 学校管理
- 売上レポート

## 技術スタック

- **Backend**: Flask 2.3+ (Python)
- **Database**: PostgreSQL
- **Authentication**: JWT (Flask-JWT-Extended)
- **ORM**: SQLAlchemy
- **Migration**: Flask-Migrate
- **Frontend**: HTML/CSS/JavaScript + Bootstrap

## 開発環境セットアップ

### 前提条件
- Python 3.8+
- PostgreSQL 12+
- pip (Python package manager)

### 1. プロジェクトのクローン
```bash
git clone <repository-url>
cd textbook_system
```

### 2. 仮想環境の作成と有効化
```bash
# 仮想環境作成
python -m venv venv

# 有効化 (Windows)
venv\Scripts\activate

# 有効化 (macOS/Linux)
source venv/bin/activate
```

### 3. 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 4. 環境変数の設定
```bash
# .envファイルを作成
cp .env.example .env

# .envファイルを編集
# DATABASE_URL=postgresql://username:password@localhost/textbook_system_dev
```

### 5. PostgreSQLデータベースの準備
```bash
# PostgreSQLにログイン
psql -U postgres

# データベース作成
CREATE DATABASE textbook_system_dev;
CREATE DATABASE textbook_system_test;

# ユーザー作成（必要に応じて）
CREATE USER textbook_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE textbook_system_dev TO textbook_user;
GRANT ALL PRIVILEGES ON DATABASE textbook_system_test TO textbook_user;
```

### 6. データベースのセットアップ
```bash
# データベース初期化とサンプルデータ投入
python setup_database.py
```

### 7. アプリケーションの起動
```bash
# 開発サーバー起動
python app.py

# または
flask run
```

アプリケーションは `http://localhost:5000` でアクセスできます。

## サンプルアカウント

セットアップ完了後、以下のアカウントでログインできます：

### 管理者アカウント
- **Email**: admin@example.com
- **Password**: admin123

### 学生アカウント
- **Email**: student001@example.com
- **Password**: student123
- **Email**: student002@example.com
- **Password**: student123

## データベース構成

### 主要テーブル
- `schools` - 学校情報
- `users` - ユーザー情報（学生・管理者）
- `categories` - 教科書カテゴリ
- `textbooks` - 教科書情報
- `carts` - ショッピングカート
- `orders` - 注文情報
- `order_items` - 注文詳細

## API エンドポイント

### 認証
- `POST /api/v1/auth/register` - ユーザー登録
- `POST /api/v1/auth/login` - ログイン
- `POST /api/v1/auth/logout` - ログアウト

### 教科書
- `GET /api/v1/textbooks` - 教科書一覧取得
- `GET /api/v1/textbooks/{id}` - 教科書詳細取得
- `POST /api/v1/textbooks` - 教科書作成（管理者のみ）
- `PUT /api/v1/textbooks/{id}` - 教科書更新（管理者のみ）

### カート
- `GET /api/v1/cart` - カート内容取得
- `POST /api/v1/cart` - カートに追加
- `PUT /api/v1/cart/{id}` - カートアイテム更新
- `DELETE /api/v1/cart/{id}` - カートアイテム削除

### 注文
- `GET /api/v1/orders` - 注文履歴取得
- `POST /api/v1/orders` - 注文作成
- `GET /api/v1/orders/{id}` - 注文詳細取得

## テスト実行

```bash
# 全テスト実行
python -m pytest tests/

# 特定のテスト実行
python -m pytest tests/test_models.py

# カバレッジ付きテスト実行
python -m pytest --cov=models tests/
```

## 開発時のTips

### データベースリセット
```bash
# 全データを削除して再セットアップ
python setup_database.py --drop
```

### マイグレーション
```bash
# マイグレーション初期化
flask db init

# マイグレーション作成
flask db migrate -m "Add new column"

# マイグレーション適用
flask db upgrade
```

### デバッグモード
```bash
# 環境変数設定
export FLASK_ENV=development
export FLASK_DEBUG=1
flask run
```

## トラブルシューティング

### データベース接続エラー
1. PostgreSQLが起動しているか確認
2. データベース認証情報が正しいか確認
3. データベースが存在するか確認

### パッケージインストールエラー
```bash
# pipの更新
pip install --upgrade pip

# 特定パッケージの再インストール
pip uninstall package_name
pip install package_name
```

### マイグレーションエラー
```bash
# マイグレーション履歴の確認
flask db history

# マイグレーションリセット
rm -rf migrations/
flask db init
flask db migrate
flask db upgrade
```

## 本番環境デプロイ

### Render.com デプロイ
1. GitHubリポジトリにプッシュ
2. Render.comでWebサービス作成
3. 環境変数設定
4. PostgreSQLアドオン追加
5. デプロイ実行

### 環境変数（本番環境）
```bash
FLASK_CONFIG=production
SECRET_KEY=<secure-random-key>
JWT_SECRET_KEY=<secure-jwt-key>
DATABASE_URL=<postgresql-connection-string>
```

## ライセンス

MIT License

## 開発チーム

- Backend Developer: [Your Name]
- Frontend Developer: [Your Name]
- Database Designer: [Your Name]