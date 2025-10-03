import unittest
from datetime import datetime
from decimal import Decimal
from app import create_app, db
from models.school import School
from models.user import User
from models.category import Category
from models.textbook import Textbook
from models.cart import Cart
from models.order import Order, OrderItem

class ModelTestCase(unittest.TestCase):
    """モデルのテストケース"""
    
    def setUp(self):
        """テスト前の準備"""
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # テストデータの作成
        self.school = School(
            school_name='テスト高校',
            prefecture='東京都',
            city='渋谷区',
            address='テスト住所1-1-1',
            phone='03-1234-5678',
            email='test@school.ac.jp'
        )
        self.school.save()
        
        self.category = Category(
            category_name='数学',
            description='数学関連の教科書'
        )
        self.category.save()
    
    def tearDown(self):
        """テスト後のクリーンアップ"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_school_model(self):
        """Schoolモデルのテスト"""
        # 基本的な属性テスト
        self.assertEqual(self.school.school_name, 'テスト高校')
        self.assertEqual(self.school.prefecture, '東京都')
        self.assertTrue(self.school.is_active)
        
        # to_dictメソッドテスト
        school_dict = self.school.to_dict()
        self.assertEqual(school_dict['school_name'], 'テスト高校')
        self.assertIn('school_id', school_dict)
        self.assertIn('users_count', school_dict)
        
        # 検索メソッドテスト
        schools = School.search(query='テスト').all()
        self.assertEqual(len(schools), 1)
        self.assertEqual(schools[0].school_name, 'テスト高校')
    
    def test_user_model(self):
        """Userモデルのテスト"""
        # ユーザー作成
        user = User(
            school_id=self.school.school_id,
            username='testuser',
            email='test@example.com',
            first_name='太郎',
            last_name='テスト',
            student_id='S2024001',
            grade='1年',
            class_name='A組'
        )
        user.set_password('password123')
        user.save()
        
        # パスワード検証テスト
        self.assertTrue(user.check_password('password123'))
        self.assertFalse(user.check_password('wrongpassword'))
        
        # プロパティテスト
        self.assertEqual(user.full_name, 'テスト 太郎')
        self.assertTrue(user.is_student)
        self.assertFalse(user.is_admin)
        
        # 検索メソッドテスト
        found_user = User.find_by_email('test@example.com')
        self.assertEqual(found_user.username, 'testuser')
        
        found_user = User.find_by_username('testuser')
        self.assertEqual(found_user.email, 'test@example.com')
    
    def test_user_validation(self):
        """Userモデルのバリデーションテスト"""
        user = User(
            school_id=self.school.school_id,
            username='test',
            email='invalid-email',
            first_name='太郎',
            last_name='テスト'
        )
        
        # 無効なメールアドレス
        with self.assertRaises(ValueError):
            user.email = 'invalid-email'
        
        # 短すぎるパスワード
        with self.assertRaises(ValueError):
            user.set_password('123')
        
        # 無効なユーザー名
        with self.assertRaises(ValueError):
            user.username = 'test user'  # スペースを含む
    
    def test_textbook_model(self):
        """Textbookモデルのテスト"""
        textbook = Textbook(
            category_id=self.category.category_id,
            title='高校数学I',
            price=Decimal('1200.00'),
            stock_quantity=50,
            grade_level='1年',
            subject='数学I'
        )
        textbook.save()
        
        # 基本プロパティテスト
        self.assertTrue(textbook.is_in_stock)
        self.assertFalse(textbook.is_low_stock)
        self.assertEqual(textbook.price_formatted, '¥1,200')
        
        # 在庫操作テスト
        self.assertTrue(textbook.can_order(10))
        self.assertFalse(textbook.can_order(100))
        
        # 在庫減算テスト
        textbook.reduce_stock(10)
        self.assertEqual(textbook.stock_quantity, 40)
        
        # 在庫増加テスト
        textbook.increase_stock(5)
        self.assertEqual(textbook.stock_quantity, 45)
        
        # 検索テスト
        textbooks = Textbook.search(query='数学').all()
        self.assertEqual(len(textbooks), 1)
        self.assertEqual(textbooks[0].title, '高校数学I')
    
    def test_cart_model(self):
        """Cartモデルのテスト"""
        # ユーザーと教科書の作成
        user = User(
            school_id=self.school.school_id,
            username='cartuser',
            email='cart@example.com',
            first_name='カート',
            last_name='テスト'
        )
        user.set_password('password123')
        user.save()
        
        textbook = Textbook(
            category_id=self.category.category_id,
            title='テスト教科書',
            price=Decimal('1000.00'),
            stock_quantity=20
        )
        textbook.save()
        
        # カートアイテム作成テスト
        cart_item = Cart.add_or_update_item(
            user.user_id, 
            textbook.textbook_id, 
            2
        )
        
        self.assertEqual(cart_item.quantity, 2)
        self.assertEqual(cart_item.subtotal, Decimal('2000.00'))
        
        # カート合計テスト
        total = Cart.get_cart_total(user.user_id)
        self.assertEqual(total, Decimal('2000.00'))
        
        # カートアイテム数テスト
        count = Cart.get_cart_item_count(user.user_id)
        self.assertEqual(count, 1)
        
        # 数量更新テスト
        updated_item = Cart.update_quantity(
            cart_item.cart_id, 
            user.user_id, 
            3
        )
        self.assertEqual(updated_item.quantity, 3)
        
        # 在庫不足テスト
        with self.assertRaises(ValueError):
            Cart.add_or_update_item(user.user_id, textbook.textbook_id, 25)
    
    def test_order_model(self):
        """Orderモデルのテスト"""
        # 必要なデータの準備
        user = User(
            school_id=self.school.school_id,
            username='orderuser',
            email='order@example.com',
            first_name='注文',
            last_name='テスト'
        )
        user.set_password('password123')
        user.save()
        
        textbook1 = Textbook(
            category_id=self.category.category_id,
            title='教科書1',
            price=Decimal('1000.00'),
            stock_quantity=10
        )
        textbook1.save()
        
        textbook2 = Textbook(
            category_id=self.category.category_id,
            title='教科書2',
            price=Decimal('1500.00'),
            stock_quantity=5
        )
        textbook2.save()
        
        # カートに追加
        Cart.add_or_update_item(user.user_id, textbook1.textbook_id, 2)
        Cart.add_or_update_item(user.user_id, textbook2.textbook_id, 1)
        
        # 注文作成テスト
        order = Order.create_from_cart(
            user.user_id,
            payment_method='bank_transfer',
            shipping_address='テスト住所',
            notes='テスト注文'
        )
        
        # 注文基本情報テスト
        self.assertEqual(order.total_amount, Decimal('3500.00'))
        self.assertEqual(order.status, 'pending')
        self.assertEqual(order.items_count, 2)
        self.assertTrue(order.can_cancel)
        
        # 注文詳細テスト
        order_items = list(order.order_items)
        self.assertEqual(len(order_items), 2)
        
        # 在庫減算確認
        textbook1.refresh_from_db = lambda: db.session.refresh(textbook1)
        textbook1.refresh_from_db()
        self.assertEqual(textbook1.stock_quantity, 8)
        
        # カートクリア確認
        cart_count = Cart.get_cart_item_count(user.user_id)
        self.assertEqual(cart_count, 0)
        
        # ステータス更新テスト
        order.update_status('processing', 'Processing order')
        self.assertEqual(order.status, 'processing')
        
        # 注文キャンセルテスト
        order.cancel_order('Customer request')
        self.assertEqual(order.status, 'cancelled')
        self.assertFalse(order.can_cancel)
        
        # 在庫復元確認
        textbook1.refresh_from_db()
        self.assertEqual(textbook1.stock_quantity, 10)
    
    def test_order_validation(self):
        """注文のバリデーションテスト"""
        user = User(
            school_id=self.school.school_id,
            username='validuser',
            email='valid@example.com',
            first_name='バリデ',
            last_name='テスト'
        )
        user.set_password('password123')
        user.save()
        
        # 空のカートから注文作成を試行
        with self.assertRaises(ValueError):
            Order.create_from_cart(user.user_id)
        
        # 在庫不足の商品をカートに追加して注文作成を試行
        textbook = Textbook(
            category_id=self.category.category_id,
            title='在庫少教科書',
            price=Decimal('1000.00'),
            stock_quantity=1
        )
        textbook.save()
        
        Cart.add_or_update_item(user.user_id, textbook.textbook_id, 2)
        
        with self.assertRaises(ValueError):
            Order.create_from_cart(user.user_id)


if __name__ == '__main__':
    unittest.main()