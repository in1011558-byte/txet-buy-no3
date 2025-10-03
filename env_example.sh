# Flask設定
FLASK_APP=app.py
FLASK_CONFIG=development
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here

# データベース設定
DATABASE_URL=postgresql://username:password@localhost/textbook_system_dev
TEST_DATABASE_URL=postgresql://username:password@localhost/textbook_system_test

# メール設定（本番環境で使用）
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# 本番環境設定（Render.com等）
# DATABASE_URL=postgresql://user:password@hostname:port/database