import unittest
import json
from app import create_app, db
from models.school import School
from models.user import User

class AuthAPITestCase(unittest.TestCase):
    """認証API のテストケース"""
    
    def setUp(self):
        """テスト前の準備"""
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client()
        
        db.create_all()
        
        # テスト用学校データ
        self.school = School(
            school_name='テスト高校',
            prefecture='東京都',
            city='渋谷区',
            address='テスト住所1-1-1',
            phone='03-1234-5678',
            email='test@school.ac.jp'
        )
        self.school.save()
        
        # テスト用ユーザーデータ
        self.test_user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123',
            'first_name': '太郎',
            'last_name': 'テスト',
            'school_id': self.school.school_id,
            'student_id': 'S2024999',
            'grade': '1年',
            'class_name': 'テスト組'
        }
        
    def tearDown(self):
        """テスト後のクリーンアップ"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_user_registration_success(self):
        """ユーザー登録成功テスト"""
        response = self.client.post('/api/v1/auth/register',
                                   data=json.dumps(self.test_user_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        
        self.assertIn('message', data)
        self.assertIn('user', data)
        self.assertIn('access_token', data)
        self.assertIn('refresh_token', data)
        self.assertEqual(data['user']['username'], 'testuser')
        self.assertEqual(data['user']['email'], 'test@example.com')
        self.assertEqual(data['user']['role'], 'student')
    
    def test_user_registration_duplicate_email(self):
        """重複メールアドレスでの登録テスト"""
        # 最初の登録
        self.client.post('/api/v1/auth/register',
                        data=json.dumps(self.test_user_data),
                        content_type='application/json')
        
        # 同じメールアドレスで再登録
        duplicate_data = self.test_user_data.copy()
        duplicate_data['username'] = 'testuser2'
        
        response = self.client.post('/api/v1/auth/register',
                                   data=json.dumps(duplicate_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 422)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code'], 'VALIDATION_ERROR')
    
    def test_user_login_success(self):
        """ログイン成功テスト"""
        # ユーザー登録
        self.client.post('/api/v1/auth/register',
                        data=json.dumps(self.test_user_data),
                        content_type='application/json')
        
        # ログイン
        login_data = {
            'email': 'test@example.com',
            'password': 'password123'
        }
        
        response = self.client.post('/api/v1/auth/login',
                                   data=json.dumps(login_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('message', data)
        self.assertIn('user', data)
        self.assertIn('access_token', data)
        self.assertIn('refresh_token', data)
        self.assertEqual(data['user']['email'], 'test@example.com')
    
    def test_user_login_invalid_credentials(self):
        """無効な認証情報でのログインテスト"""
        # ユーザー登録
        self.client.post('/api/v1/auth/register',
                        data=json.dumps(self.test_user_data),
                        content_type='application/json')
        
        # 間違ったパスワードでログイン
        login_data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        
        response = self.client.post('/api/v1/auth/login',
                                   data=json.dumps(login_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code'], 'INVALID_CREDENTIALS')
    
    def test_user_login_nonexistent_user(self):
        """存在しないユーザーでのログインテスト"""
        login_data = {
            'email': 'nonexistent@example.com',
            'password': 'password123'
        }
        
        response = self.client.post('/api/v1/auth/login',
                                   data=json.dumps(login_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code'], 'INVALID_CREDENTIALS')
    
    def test_get_profile_success(self):
        """プロフィール取得成功テスト"""
        # ユーザー登録
        reg_response = self.client.post('/api/v1/auth/register',
                                       data=json.dumps(self.test_user_data),
                                       content_type='application/json')
        
        reg_data = json.loads(reg_response.data)
        access_token = reg_data['access_token']
        
        # プロフィール取得
        response = self.client.get('/api/v1/auth/me',
                                  headers={'Authorization': f'Bearer {access_token}'})
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('user', data)
        self.assertEqual(data['user']['username'], 'testuser')
        self.assertEqual(data['user']['email'], 'test@example.com')
    
    def test_get_profile_without_token(self):
        """トークンなしでのプロフィール取得テスト"""
        response = self.client.get('/api/v1/auth/me')
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code'], 'MISSING_TOKEN')
    
    def test_get_profile_with_invalid_token(self):
        """無効なトークンでのプロフィール取得テスト"""
        response = self.client.get('/api/v1/auth/me',
                                  headers={'Authorization': 'Bearer invalid_token'})
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
    
    def test_update_profile_success(self):
        """プロフィール更新成功テスト"""
        # ユーザー登録
        reg_response = self.client.post('/api/v1/auth/register',
                                       data=json.dumps(self.test_user_data),
                                       content_type='application/json')
        
        reg_data = json.loads(reg_response.data)
        access_token = reg_data['access_token']
        
        # プロフィール更新
        update_data = {
            'first_name': '次郎',
            'phone': '090-1234-5678'
        }
        
        response = self.client.put('/api/v1/auth/me',
                                  data=json.dumps(update_data),
                                  content_type='application/json',
                                  headers={'Authorization': f'Bearer {access_token}'})
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('message', data)
        self.assertIn('user', data)
        self.assertEqual(data['user']['first_name'], '次郎')
        self.assertEqual(data['user']['phone'], '090-1234-5678')
    
    def test_change_password_success(self):
        """パスワード変更成功テスト"""
        # ユーザー登録
        reg_response = self.client.post('/api/v1/auth/register',
                                       data=json.dumps(self.test_user_data),
                                       content_type='application/json')
        
        reg_data = json.loads(reg_response.data)
        access_token = reg_data['access_token']
        
        # パスワード変更
        password_data = {
            'current_password': 'password123',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post('/api/v1/auth/change-password',
                                   data=json.dumps(password_data),
                                   content_type='application/json',
                                   headers={'Authorization': f'Bearer {access_token}'})
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('message', data)
        
        # 新しいパスワードでログインできることを確認
        login_data = {
            'email': 'test@example.com',
            'password': 'newpassword123'
        }
        
        login_response = self.client.post('/api/v1/auth/login',
                                         data=json.dumps(login_data),
                                         content_type='application/json')
        
        self.assertEqual(login_response.status_code, 200)
    
    def test_change_password_wrong_current(self):
        """間違った現在のパスワードでの変更テスト"""
        # ユーザー登録
        reg_response = self.client.post('/api/v1/auth/register',
                                       data=json.dumps(self.test_user_data),
                                       content_type='application/json')
        
        reg_data = json.loads(reg_response.data)
        access_token = reg_data['access_token']
        
        # 間違った現在のパスワード
        password_data = {
            'current_password': 'wrongpassword',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }
        
        response = self.client.post('/api/v1/auth/change-password',
                                   data=json.dumps(password_data),
                                   content_type='application/json',
                                   headers={'Authorization': f'Bearer {access_token}'})
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code'], 'INVALID_PASSWORD')
    
    def test_change_password_mismatch(self):
        """パスワード確認不一致テスト"""
        # ユーザー登録
        reg_response = self.client.post('/api/v1/auth/register',
                                       data=json.dumps(self.test_user_data),
                                       content_type='application/json')
        
        reg_data = json.loads(reg_response.data)
        access_token = reg_data['access_token']
        
        # パスワード不一致
        password_data = {
            'current_password': 'password123',
            'new_password': 'newpassword123',
            'confirm_password': 'differentpassword'
        }
        
        response = self.client.post('/api/v1/auth/change-password',
                                   data=json.dumps(password_data),
                                   content_type='application/json',
                                   headers={'Authorization': f'Bearer {access_token}'})
        
        self.assertEqual(response.status_code, 422)
    
    def test_logout_success(self):
        """ログアウト成功テスト"""
        # ユーザー登録
        reg_response = self.client.post('/api/v1/auth/register',
                                       data=json.dumps(self.test_user_data),
                                       content_type='application/json')
        
        reg_data = json.loads(reg_response.data)
        access_token = reg_data['access_token']
        
        # ログアウト
        response = self.client.post('/api/v1/auth/logout',
                                   headers={'Authorization': f'Bearer {access_token}'})
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('message', data)
    
    def test_token_refresh_success(self):
        """トークンリフレッシュ成功テスト"""
        # ユーザー登録
        reg_response = self.client.post('/api/v1/auth/register',
                                       data=json.dumps(self.test_user_data),
                                       content_type='application/json')
        
        reg_data = json.loads(reg_response.data)
        refresh_token = reg_data['refresh_token']
        
        # トークンリフレッシュ
        response = self.client.post('/api/v1/auth/refresh',
                                   headers={'Authorization': f'Bearer {refresh_token}'})
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('access_token', data)
    
    def test_get_schools_list(self):
        """学校一覧取得テスト"""
        response = self.client.get('/api/v1/auth/schools')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('schools', data)
        self.assertIn('total', data)
        self.assertTrue(len(data['schools']) > 0)
        self.assertEqual(data['schools'][0]['school_name'], 'テスト高校')
    
    def test_inactive_user_login(self):
        """無効化されたユーザーのログインテスト"""
        # ユーザー登録
        self.client.post('/api/v1/auth/register',
                        data=json.dumps(self.test_user_data),
                        content_type='application/json')
        
        # ユーザーを無効化
        user = User.find_by_email('test@example.com')
        user.is_active = False
        user.save()
        
        # ログイン試行
        login_data = {
            'email': 'test@example.com',
            'password': 'password123'
        }
        
        response = self.client.post('/api/v1/auth/login',
                                   data=json.dumps(login_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code'], 'USER_INACTIVE')


if __name__ == '__main__':
    unittest.main()'], 'VALIDATION_ERROR')
    
    def test_user_registration_invalid_email(self):
        """無効メールアドレスでの登録テスト"""
        invalid_data = self.test_user_data.copy()
        invalid_data['email'] = 'invalid-email'
        
        response = self.client.post('/api/v1/auth/register',
                                   data=json.dumps(invalid_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 422)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code'], 'VALIDATION_ERROR')
    
    def test_user_registration_short_password(self):
        """短いパスワードでの登録テスト"""
        invalid_data = self.test_user_data.copy()
        invalid_data['password'] = '123'
        
        response = self.client.post('/api/v1/auth/register',
                                   data=json.dumps(invalid_data),
                                   content_type='application/json')
        
        self.assertEqual(response.status_code, 422)
        data = json.loads(response.data)
        
        self.assertIn('error', data)
        self.assertEqual(data['error']['code