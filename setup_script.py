#!/usr/bin/env python3
"""
データベースセットアップスクリプト
開発環境でのデータベース初期化とサンプルデータ投入
"""

import os
import sys
from app import create_app, db, seed_database
from flask_migrate import upgrade

def setup_database(drop_existing=False):
    """データベースのセットアップ"""
    app = create_app('development')
    
    with app.app_context():
        try:
            if drop_existing:
                print("Dropping existing tables...")
                db.drop_all()
            
            print("Creating database tables...")
            db.create_all()
            
            print("Running database migrations...")
            try:
                upgrade()
            except Exception as e:
                print(f"Migration warning (this is normal for first setup): {e}")
            
            print("Inserting sample data...")
            seed_database()
            
            print("\n" + "="*50)
            print("DATABASE SETUP COMPLETE!")
            print("="*50)
            print("Sample accounts created:")
            print("- Admin: admin@example.com / admin123")
            print("- Student 1: student001@example.com / student123")
            print("- Student 2: student002@example.com / student123")
            print("="*50)
            
        except Exception as e:
            print(f"Error during database setup: {e}")
            sys.exit(1)

def check_database_connection():
    """データベース接続をテスト"""
    app = create_app('development')
    
    with app.app_context():
        try:
            # 簡単なクエリでテスト
            result = db.engine.execute('SELECT 1')
            result.fetchone()
            print("✓ Database connection successful")
            return True
        except Exception as e:
            print(f"✗ Database connection failed: {e}")
            return False

def main():
    """メイン処理"""
    if len(sys.argv) > 1 and sys.argv[1] == '--drop':
        confirm = input("This will delete all existing data. Continue? (y/N): ")
        if confirm.lower() != 'y':
            print("Operation cancelled.")
            sys.exit(0)
        setup_database(drop_existing=True)
    else:
        print("Checking database connection...")
        if not check_database_connection():
            print("Please check your database configuration and ensure PostgreSQL is running.")
            sys.exit(1)
        
        setup_database(drop_existing=False)

if __name__ == '__main__':
    main()