import kivy
kivy.require('2.0.1')

from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp

from kivymd.app import MDApp
from kivymd.uix.toolbar import MDToolbar
from kivymd.uix.button import MDRaisedButton, MDRectangleFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.list import MDList
from kivymd.uix.navigationdrawer import MDNavigationDrawer
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.dialog import MDDialog
from kivymd.uix.filemanager import MDFileManager
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.switch import MDSwitch
from kivymd.uix.selectioncontrol import MDCheckbox

import requests
import json
import os
import threading
import base64
from datetime import datetime

# ============ КОНФИГ ============
SERVER_URL = "https://artmessage-1.onrender.com"
UPDATE_INTERVAL = 1.5  # ОБНОВЛЕНИЕ КАЖДЫЕ 1.5 СЕКУНДЫ

# ============ ЭКРАН ВХОДА ============
class LoginScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        
        if os.path.exists('session.json'):
            with open('session.json', 'r') as f:
                session = json.load(f)
                try:
                    resp = requests.get(f"{SERVER_URL}/check_session", params={"token": session['token']}, timeout=5)
                    if resp.status_code == 200:
                        self.manager.current = 'main'
                        Clock.schedule_once(lambda dt: self.manager.get_screen('main').load_data(), 0.5)
                        return
                except:
                    pass
        
        main_box = MDBoxLayout(
            orientation='vertical',
            spacing=dp(15),
            padding=dp(30),
            adaptive_height=True,
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            size_hint=(0.9, None),
        )
        
        main_box.add_widget(MDLabel(text="ArtMessage", font_style="H2", halign="center", theme_text_color="Primary", bold=True))
        main_box.add_widget(MDLabel(text="Войдите в аккаунт", font_style="Subtitle1", halign="center", theme_text_color="Secondary"))
        main_box.add_widget(MDLabel(text="", height=dp(10)))
        
        self.login_field = MDTextField(hint_text="Логин", mode="rectangle", icon_left="account", size_hint_x=1)
        main_box.add_widget(self.login_field)
        
        self.password_field = MDTextField(hint_text="Пароль", mode="rectangle", password=True, icon_left="lock", size_hint_x=1)
        main_box.add_widget(self.password_field)
        
        main_box.add_widget(MDLabel(text="", height=dp(10)))
        
        btn_layout = MDBoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        btn_layout.add_widget(MDRaisedButton(text="Войти", on_release=self.login, size_hint_x=0.6))
        btn_layout.add_widget(MDRectangleFlatButton(text="Регистрация", on_release=lambda x: setattr(self.manager, 'current', 'register'), size_hint_x=0.4))
        main_box.add_widget(btn_layout)
        
        self.add_widget(main_box)
    
    def login(self, *args):
        login = self.login_field.text.strip()
        password = self.password_field.text.strip()
        
        if not login or not password:
            self.show_dialog("Ошибка", "Заполните все поля")
            return
        
        self.login_field.hint_text = "Вход..."
        
        def do_login():
            try:
                resp = requests.post(f"{SERVER_URL}/login", params={"login": login, "password": password}, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    with open('session.json', 'w') as f:
                        json.dump(data, f)
                    Clock.schedule_once(lambda dt: self.go_to_main(), 0.1)
                else:
                    Clock.schedule_once(lambda dt: self.show_dialog("Ошибка", "Неверный логин или пароль"), 0.1)
            except Exception as e:
                Clock.schedule_once(lambda dt: self.show_dialog("Ошибка", f"Нет связи с сервером: {str(e)}"), 0.1)
            finally:
                Clock.schedule_once(lambda dt: setattr(self.login_field, 'hint_text', 'Логин'), 0.1)
        
        threading.Thread(target=do_login, daemon=True).start()
    
    def go_to_main(self):
        self.manager.current = 'main'
        self.manager.get_screen('main').load_data()
    
    def show_dialog(self, title, text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()

# ============ ЭКРАН РЕГИСТРАЦИИ ============
class RegisterScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        
        main_box = MDBoxLayout(
            orientation='vertical',
            spacing=dp(15),
            padding=dp(30),
            adaptive_height=True,
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            size_hint=(0.9, None),
        )
        
        main_box.add_widget(MDLabel(text="ArtMessage", font_style="H3", halign="center", theme_text_color="Primary", bold=True))
        main_box.add_widget(MDLabel(text="Создайте аккаунт", font_style="Subtitle1", halign="center", theme_text_color="Secondary"))
        main_box.add_widget(MDLabel(text="", height=dp(5)))
        
        self.login_field = MDTextField(hint_text="Логин", mode="rectangle", icon_left="account", size_hint_x=1)
        main_box.add_widget(self.login_field)
        
        self.username_field = MDTextField(hint_text="Юзернейм (будет @username)", mode="rectangle", icon_left="at", size_hint_x=1)
        main_box.add_widget(self.username_field)
        
        self.password_field = MDTextField(hint_text="Пароль (мин. 8 символов)", mode="rectangle", password=True, icon_left="lock", size_hint_x=1)
        main_box.add_widget(self.password_field)
        
        main_box.add_widget(MDLabel(text="", height=dp(10)))
        
        btn_layout = MDBoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        btn_layout.add_widget(MDRectangleFlatButton(text="Назад", on_release=lambda x: setattr(self.manager, 'current', 'login'), size_hint_x=0.3))
        btn_layout.add_widget(MDRaisedButton(text="Зарегистрироваться", on_release=self.register, size_hint_x=0.7))
        main_box.add_widget(btn_layout)
        
        self.add_widget(main_box)
    
    def register(self, *args):
        login = self.login_field.text.strip()
        username = self.username_field.text.strip()
        password = self.password_field.text.strip()
        
        if not login or not username or not password:
            self.show_dialog("Ошибка", "Заполните все поля")
            return
        if len(password) < 8:
            self.show_dialog("Ошибка", "Пароль должен быть минимум 8 символов")
            return
        
        self.password_field.hint_text = "Отправка..."
        
        def do_register():
            try:
                resp = requests.post(
                    f"{SERVER_URL}/register",
                    params={"login": login, "username": username, "password": password},
                    timeout=10
                )
                if resp.status_code == 200:
                    Clock.schedule_once(lambda dt: self.show_dialog("Успех", "Регистрация успешна! Теперь войдите.", go_back=True), 0.1)
                else:
                    error = resp.json().get('detail', 'Ошибка регистрации')
                    Clock.schedule_once(lambda dt: self.show_dialog("Ошибка", error), 0.1)
            except:
                Clock.schedule_once(lambda dt: self.show_dialog("Ошибка", "Нет связи с сервером"), 0.1)
            finally:
                Clock.schedule_once(lambda dt: setattr(self.password_field, 'hint_text', 'Пароль (мин. 8 символов)'), 0.1)
        
        threading.Thread(target=do_register, daemon=True).start()
    
    def show_dialog(self, title, text, go_back=False):
        if self.dialog:
            self.dialog.dismiss()
        
        def on_ok(*args):
            self.dialog.dismiss()
            if go_back:
                self.manager.current = 'login'
        
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", on_release=on_ok)]
        )
        self.dialog.open()

# ============ ГЛАВНЫЙ ЭКРАН ============
class MainScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.chats = []
        self.current_user_id = None
        self.current_username = None
        self.chat_menu = None
        self.selected_chat = None
        self.dialog = None
        self.update_event = None
        self.is_chat_open = False
        
        # Навигационное меню
        self.nav_drawer = MDNavigationDrawer()
        self.nav_drawer.width = Window.width * 0.5
        
        nav_content = MDBoxLayout(orientation='vertical', spacing=dp(10), padding=dp(20), size_hint_y=None)
        nav_content.bind(minimum_height=nav_content.setter('height'))
        
        self.nav_avatar = Image(source='default.png', size_hint=(1, None), height=dp(100))
        nav_content.add_widget(self.nav_avatar)
        
        self.nav_username = MDLabel(text="Загрузка...", font_style="H6", halign="center", bold=True)
        nav_content.add_widget(self.nav_username)
        
        self.nav_user = MDLabel(text="", font_style="Subtitle2", halign="center", theme_text_color="Secondary")
        nav_content.add_widget(self.nav_user)
        
        nav_content.add_widget(MDLabel(text="", height=dp(20)))
        
        menu_buttons = [
            ("👤 Профиль", self.open_profile),
            ("⚙️ Настройки", self.open_settings),
            ("🚪 Выйти", self.logout),
            ("🗑️ Удалить все чаты", self.delete_all_chats)
        ]
        for text, callback in menu_buttons:
            btn = MDRectangleFlatButton(
                text=text,
                on_release=lambda x, cb=callback: cb(),
                size_hint_y=None,
                height=dp(45)
            )
            nav_content.add_widget(btn)
        
        self.nav_drawer.add_widget(nav_content)
        
        # Основной контент
        main_layout = MDBoxLayout(orientation='vertical')
        
        self.toolbar = MDToolbar(
            title="ArtMessage",
            left_action_items=[["menu", lambda x: self.nav_drawer.set_state("open")]],
            right_action_items=[["account-search", lambda x: self.open_search()]]
        )
        main_layout.add_widget(self.toolbar)
        
        self.chat_list = MDList()
        scroll = MDScrollView()
        scroll.add_widget(self.chat_list)
        main_layout.add_widget(scroll)
        
        self.add_widget(self.nav_drawer)
        self.add_widget(main_layout)
    
    def on_enter(self):
        if os.path.exists('session.json'):
            self.load_data()
    
    def load_data(self):
        if not os.path.exists('session.json'):
            self.manager.current = 'login'
            return
        
        with open('session.json', 'r') as f:
            session = json.load(f)
            self.current_user_id = session.get('user_id')
            self.current_username = session.get('username', 'User')
        
        self.nav_username.text = self.current_username
        self.load_profile()
        self.load_chats()
        
        # Запускаем периодическое обновление
        self.start_updates()
    
    def start_updates(self):
        if self.update_event:
            self.update_event.cancel()
        self.update_event = Clock.schedule_interval(self.update_data, UPDATE_INTERVAL)
    
    def update_data(self, dt):
        if self.manager.current == 'main':
            self.load_chats()
        elif self.manager.current == 'chat':
            self.load_chats()
            self.manager.get_screen('chat').load_messages()
    
    def load_profile(self):
        try:
            resp = requests.get(f"{SERVER_URL}/profile/{self.current_user_id}", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                self.nav_user.text = f"@{data.get('username', '')}"
        except:
            pass
    
    def load_chats(self):
        try:
            resp = requests.get(f"{SERVER_URL}/chats/{self.current_user_id}", timeout=5)
            if resp.status_code == 200:
                self.chats = resp.json()
                self.update_chat_list()
        except Exception as e:
            print(f"Load chats error: {e}")
    
    def update_chat_list(self):
        self.chat_list.clear_widgets()
        if not self.chats:
            self.chat_list.add_widget(
                MDLabel(
                    text="📭 Нет чатов\nНайдите нового друга через поиск!",
                    halign="center",
                    theme_text_color="Secondary",
                    font_style="Subtitle1"
                )
            )
            return
        
        for chat in self.chats:
            card = MDCard(
                size_hint_y=None,
                height=dp(70),
                padding=dp(10),
                spacing=dp(10),
                ripple_behavior=True,
                on_release=lambda x, c=chat: self.open_chat(c)
            )
            
            layout = MDBoxLayout(spacing=dp(10))
            
            avatar_source = chat.get('avatar', 'default.png')
            if not os.path.exists(avatar_source) and avatar_source != 'default.png':
                avatar_source = 'default.png'
            avatar = Image(source=avatar_source, size_hint=(None, None), size=(dp(50), dp(50)))
            layout.add_widget(avatar)
            
            info = MDBoxLayout(orientation='vertical', spacing=dp(2))
            
            name_layout = MDBoxLayout()
            name_layout.add_widget(MDLabel(text=chat['username'], font_style="Subtitle1", bold=True, size_hint_x=0.7))
            status_text = "🟢 Онлайн" if chat.get('is_online') else f"⚪ {chat.get('last_seen', '')[:16]}"
            name_layout.add_widget(MDLabel(text=status_text, font_style="Caption", theme_text_color="Secondary", halign="right", size_hint_x=0.3))
            info.add_widget(name_layout)
            
            last_msg = chat.get('last_message', 'Нет сообщений')
            if len(last_msg) > 50:
                last_msg = last_msg[:50] + '...'
            info.add_widget(MDLabel(text=last_msg, font_style="Caption", theme_text_color="Secondary", size_hint_y=None, height=dp(20)))
            
            if chat.get('pinned'):
                info.add_widget(MDLabel(text="📌", font_style="Caption", halign="right", size_hint_y=None, height=dp(15)))
            
            layout.add_widget(info)
            card.add_widget(layout)
            card.bind(on_touch_down=lambda touch, c=chat: self.on_chat_long_press(touch, c))
            
            self.chat_list.add_widget(card)
    
    def on_chat_long_press(self, touch, chat):
        if touch.is_double_tap:
            self.show_chat_menu(chat)
            return True
        return False
    
    def show_chat_menu(self, chat):
        self.selected_chat = chat
        
        menu_items = [
            {"text": "📌 Закрепить", "on_release": lambda x: self.pin_chat()},
            {"text": "📌 Открепить", "on_release": lambda x: self.unpin_chat()},
            {"text": "🗑️ Удалить чат", "on_release": lambda x: self.delete_chat()},
            {"text": "👤 Профиль", "on_release": lambda x: self.open_user_profile(chat['contact_id'])}
        ]
        
        self.chat_menu = MDDropdownMenu(
            caller=None,
            items=menu_items,
            width_mult=4,
            max_height=dp(200)
        )
        self.chat_menu.open()
    
    def pin_chat(self):
        if not self.selected_chat:
            return
        try:
            requests.put(f"{SERVER_URL}/pin_chat", params={"user_id": self.current_user_id, "contact_id": self.selected_chat['contact_id']})
            self.load_chats()
        except:
            pass
        self.chat_menu.dismiss()
    
    def unpin_chat(self):
        if not self.selected_chat:
            return
        try:
            requests.put(f"{SERVER_URL}/unpin_chat", params={"user_id": self.current_user_id, "contact_id": self.selected_chat['contact_id']})
            self.load_chats()
        except:
            pass
        self.chat_menu.dismiss()
    
    def delete_chat(self):
        if not self.selected_chat:
            return
        dialog = MDDialog(
            title="Удалить чат?",
            text="Переписка будет удалена для обоих пользователей",
            buttons=[
                MDRectangleFlatButton(text="Отмена", on_release=lambda x: dialog.dismiss()),
                MDRaisedButton(text="Удалить", on_release=lambda x: self.confirm_delete_chat(dialog))
            ]
        )
        dialog.open()
        self.chat_menu.dismiss()
    
    def confirm_delete_chat(self, dialog):
        dialog.dismiss()
        try:
            requests.delete(
                f"{SERVER_URL}/delete_chat",
                params={"user_id": self.current_user_id, "contact_id": self.selected_chat['contact_id']}
            )
            self.load_chats()
        except:
            pass
        self.selected_chat = None
    
    def delete_all_chats(self):
        dialog = MDDialog(
            title="Подтверждение",
            text="Удалить все чаты и переписки?",
            buttons=[
                MDRectangleFlatButton(text="Отмена", on_release=lambda x: dialog.dismiss()),
                MDRaisedButton(text="Удалить всё", on_release=lambda x: self.confirm_delete_all(dialog))
            ]
        )
        dialog.open()
    
    def confirm_delete_all(self, dialog):
        dialog.dismiss()
        try:
            requests.delete(f"{SERVER_URL}/delete_all_chats/{self.current_user_id}")
            self.load_chats()
        except:
            pass
    
    def open_chat(self, chat):
        self.manager.current = 'chat'
        self.manager.get_screen('chat').load_chat(chat['contact_id'], chat['username'])
    
    def open_search(self):
        self.manager.current = 'search'
    
    def open_settings(self):
        self.manager.current = 'settings'
    
    def open_profile(self):
        self.manager.current = 'my_profile'
        self.manager.get_screen('my_profile').load_profile()
    
    def open_user_profile(self, user_id):
        self.manager.current = 'user_profile'
        self.manager.get_screen('user_profile').load_profile(user_id)
    
    def logout(self):
        try:
            with open('session.json', 'r') as f:
                token = json.load(f)['token']
            requests.post(f"{SERVER_URL}/logout", params={"token": token})
        except:
            pass
        if os.path.exists('session.json'):
            os.remove('session.json')
        if self.update_event:
            self.update_event.cancel()
        self.manager.current = 'login'

# ============ ЭКРАН ЧАТА ============
class ChatScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.contact_id = None
        self.contact_name = ""
        self.messages = []
        self.current_user_id = None
        self.file_manager = None
        self.dialog = None
        self.update_event = None
        
        layout = MDBoxLayout(orientation='vertical')
        
        self.toolbar = MDToolbar(
            title="Чат",
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            right_action_items=[["account", lambda x: self.open_contact_profile()]]
        )
        layout.add_widget(self.toolbar)
        
        self.messages_list = MDList()
        scroll = MDScrollView()
        scroll.add_widget(self.messages_list)
        layout.add_widget(scroll)
        
        input_layout = MDBoxLayout(spacing=dp(5), padding=dp(5), size_hint_y=None, height=dp(55))
        
        self.message_field = MDTextField(
            hint_text="Сообщение...",
            mode="rectangle",
            size_hint_x=0.7,
            multiline=False,
            on_text_validate=self.send_message
        )
        input_layout.add_widget(self.message_field)
        
        input_layout.add_widget(MDIconButton(icon="attachment", on_release=self.attach_file, size_hint_x=0.15))
        input_layout.add_widget(MDIconButton(icon="send", on_release=self.send_message, size_hint_x=0.15))
        
        layout.add_widget(input_layout)
        self.add_widget(layout)
    
    def load_chat(self, contact_id, username):
        self.contact_id = contact_id
        self.contact_name = username
        self.toolbar.title = username
        
        if os.path.exists('session.json'):
            with open('session.json', 'r') as f:
                self.current_user_id = json.load(f)['user_id']
        
        self.load_messages()
    
    def load_messages(self):
        try:
            resp = requests.get(
                f"{SERVER_URL}/messages/{self.current_user_id}/{self.contact_id}",
                timeout=5
            )
            if resp.status_code == 200:
                self.messages = resp.json()
                self.update_messages()
        except Exception as e:
            print(f"Load messages error: {e}")
    
    def update_messages(self):
        self.messages_list.clear_widgets()
        
        if not self.messages:
            self.messages_list.add_widget(
                MDLabel(
                    text="Начните общение!",
                    halign="center",
                    theme_text_color="Secondary"
                )
            )
            return
        
        for msg in self.messages:
            is_mine = msg.get('from_user_id') == self.current_user_id
            
            card = MDCard(
                size_hint_y=None,
                padding=dp(10),
                spacing=dp(5),
                orientation='vertical',
                radius=[dp(10)]
            )
            
            # Определяем высоту карточки
            text_lines = 1
            if msg.get('text'):
                text_lines = max(1, len(msg['text']) // 30)
            card.height = dp(40 + text_lines * 20)
            
            if is_mine:
                card.pos_hint = {'right': 1}
                card.size_hint_x = 0.7
                card.md_bg_color = (0.2, 0.6, 1, 1)
                text_color = (1, 1, 1, 1)
            else:
                card.pos_hint = {'left': 0}
                card.size_hint_x = 0.7
                card.md_bg_color = (0.9, 0.9, 0.9, 1)
                text_color = (0, 0, 0, 1)
            
            if msg.get('file_path'):
                file_label = MDLabel(
                    text=f"📎 Файл: {msg['file_path'].split('/')[-1] if msg['file_path'] else 'вложение'}",
                    font_style="Body2",
                    size_hint_y=None,
                    height=dp(20),
                    theme_text_color="Custom",
                    text_color=text_color
                )
                card.add_widget(file_label)
            else:
                text_label = MDLabel(
                    text=msg.get('text', ''),
                    font_style="Body2",
                    size_hint_y=None,
                    height=dp(20 + text_lines * 15),
                    theme_text_color="Custom",
                    text_color=text_color,
                    text_size=(Window.width * 0.6, None)
                )
                card.add_widget(text_label)
            
            if is_mine:
                status = ""
                if msg.get('status') == 'sending':
                    status = "⏳"
                elif msg.get('status') == 'sent':
                    status = "✓"
                elif msg.get('status') == 'read':
                    status = "✓✓"
                if status:
                    status_label = MDLabel(
                        text=status,
                        font_style="Caption",
                        halign="right",
                        size_hint_y=None,
                        height=dp(15),
                        theme_text_color="Custom",
                        text_color=text_color
                    )
                    card.add_widget(status_label)
            
            if msg.get('timestamp'):
                try:
                    t = datetime.fromisoformat(msg['timestamp'].replace('Z', '+00:00'))
                    time_str = t.strftime("%H:%M")
                    time_label = MDLabel(
                        text=time_str,
                        font_style="Caption",
                        size_hint_y=None,
                        height=dp(15),
                        theme_text_color="Custom",
                        text_color=text_color if is_mine else (0.5, 0.5, 0.5, 1)
                    )
                    card.add_widget(time_label)
                except:
                    pass
            
            self.messages_list.add_widget(card)
    
    def send_message(self, *args):
        text = self.message_field.text.strip()
        if not text:
            return
        
        self.message_field.text = ""
        
        try:
            with open('session.json', 'r') as f:
                session = json.load(f)
            
            # Отправляем через API
            def do_send():
                try:
                    resp = requests.post(
                        f"{SERVER_URL}/send_message",
                        params={
                            "from_user_id": session['user_id'],
                            "to_user_id": self.contact_id,
                            "text": text
                        },
                        timeout=5
                    )
                    if resp.status_code == 200:
                        Clock.schedule_once(lambda dt: self.load_messages(), 0.5)
                except:
                    pass
            
            threading.Thread(target=do_send, daemon=True).start()
            
            # Локально добавляем сообщение
            self.messages.append({
                'from_user_id': session['user_id'],
                'to_user_id': self.contact_id,
                'text': text,
                'status': 'sending',
                'timestamp': datetime.now().isoformat()
            })
            self.update_messages()
            
        except Exception as e:
            print(f"Send error: {e}")
    
    def attach_file(self, *args):
        self.file_manager = MDFileManager(
            exit_manager=self.exit_file_manager,
            select_path=self.select_file,
            preview=True,
            ext=['.jpg', '.jpeg', '.png', '.gif', '.mp4', '.avi', '.mp3', '.wav']
        )
        self.file_manager.show('/')
    
    def select_file(self, path):
        self.exit_file_manager()
        
        try:
            with open(path, 'rb') as f:
                file_data = base64.b64encode(f.read()).decode('utf-8')
            
            file_name = os.path.basename(path)
            file_type = path.split('.')[-1].lower()
            
            with open('session.json', 'r') as f:
                session = json.load(f)
            
            def do_upload():
                try:
                    resp = requests.post(
                        f"{SERVER_URL}/send_file",
                        json={
                            "from_user_id": session['user_id'],
                            "to_user_id": self.contact_id,
                            "file_data": file_data,
                            "file_name": file_name,
                            "file_type": file_type
                        },
                        timeout=10
                    )
                    if resp.status_code == 200:
                        Clock.schedule_once(lambda dt: self.load_messages(), 0.5)
                except Exception as e:
                    print(f"Upload error: {e}")
            
            threading.Thread(target=do_upload, daemon=True).start()
            
            self.messages.append({
                'from_user_id': session['user_id'],
                'to_user_id': self.contact_id,
                'text': f'📎 {file_name}',
                'file_path': file_name,
                'status': 'sending',
                'timestamp': datetime.now().isoformat()
            })
            self.update_messages()
            
        except Exception as e:
            print(f"File read error: {e}")
            self.show_dialog("Ошибка", f"Не удалось загрузить файл: {str(e)}")
    
    def exit_file_manager(self, *args):
        if self.file_manager:
            self.file_manager.close()
            self.file_manager = None
    
    def open_contact_profile(self):
        if self.contact_id:
            self.manager.current = 'user_profile'
            self.manager.get_screen('user_profile').load_profile(self.contact_id)
    
    def go_back(self):
        self.manager.current = 'main'
        self.manager.get_screen('main').load_chats()
    
    def on_leave(self):
        if self.update_event:
            self.update_event.cancel()
    
    def show_dialog(self, title, text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()

# ============ ЭКРАН ПОИСКА ============
class SearchScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.results = []
        self.dialog = None
        
        main_layout = MDBoxLayout(orientation='vertical')
        
        self.toolbar = MDToolbar(
            title="Поиск",
            left_action_items=[["arrow-left", lambda x: self.go_back()]]
        )
        main_layout.add_widget(self.toolbar)
        
        content = MDBoxLayout(orientation='vertical', padding=dp(20), spacing=dp(10))
        
        self.search_field = MDTextField(
            hint_text="Введите юзернейм...",
            mode="rectangle",
            on_text_validate=self.search,
            icon_left="magnify"
        )
        content.add_widget(self.search_field)
        
        self.results_list = MDList()
        scroll = MDScrollView()
        scroll.add_widget(self.results_list)
        content.add_widget(scroll)
        
        main_layout.add_widget(content)
        self.add_widget(main_layout)
    
    def search(self, *args):
        query = self.search_field.text.strip()
        if not query:
            return
        
        try:
            with open('session.json', 'r') as f:
                user_id = json.load(f)['user_id']
            
            resp = requests.get(
                f"{SERVER_URL}/search/{query}",
                params={"user_id": user_id},
                timeout=5
            )
            if resp.status_code == 200:
                self.results = resp.json()
                self.update_results()
        except Exception as e:
            print(f"Search error: {e}")
            self.show_dialog("Ошибка", "Не удалось выполнить поиск")
    
    def update_results(self):
        self.results_list.clear_widgets()
        
        if not self.results:
            self.results_list.add_widget(
                MDLabel(
                    text="Пользователи не найдены",
                    halign="center",
                    theme_text_color="Secondary"
                )
            )
            return
        
        for user in self.results:
            card = MDCard(
                size_hint_y=None,
                height=dp(60),
                padding=dp(10),
                ripple_behavior=True,
                on_release=lambda x, u=user: self.open_chat(u)
            )
            
            layout = MDBoxLayout(spacing=dp(10))
            
            avatar_source = user.get('avatar', 'default.png')
            if not os.path.exists(avatar_source) and avatar_source != 'default.png':
                avatar_source = 'default.png'
            avatar = Image(source=avatar_source, size_hint=(None, None), size=(dp(40), dp(40)))
            layout.add_widget(avatar)
            
            info = MDBoxLayout(orientation='vertical')
            info.add_widget(MDLabel(text=user['username'], font_style="Subtitle1", bold=True))
            status_text = "🟢 Онлайн" if user.get('is_online') else f"⚪ Был(а): {user.get('last_seen', '')[:16]}"
            info.add_widget(MDLabel(text=status_text, font_style="Caption", theme_text_color="Secondary"))
            
            layout.add_widget(info)
            card.add_widget(layout)
            self.results_list.add_widget(card)
    
    def open_chat(self, user):
        self.manager.current = 'chat'
        self.manager.get_screen('chat').load_chat(user['id'], user['username'])
    
    def go_back(self):
        self.manager.current = 'main'
    
    def show_dialog(self, title, text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()

# ============ ЭКРАН НАСТРОЕК ============
class SettingsScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        self.current_user_id = None
        self.dark_theme = False
        
        main_layout = MDBoxLayout(orientation='vertical')
        
        self.toolbar = MDToolbar(
            title="Настройки",
            left_action_items=[["arrow-left", lambda x: self.go_back()]]
        )
        main_layout.add_widget(self.toolbar)
        
        content = MDBoxLayout(orientation='vertical', padding=dp(20), spacing=dp(20))
        content.size_hint_y = None
        content.bind(minimum_height=content.setter('height'))
        
        # Тёмная тема
        theme_layout = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))
        theme_layout.add_widget(MDLabel(text="Тёмная тема", font_style="Body1"))
        self.theme_switch = MDSwitch()
        self.theme_switch.bind(active=self.on_theme_change)
        theme_layout.add_widget(self.theme_switch)
        content.add_widget(theme_layout)
        
        # Язык
        lang_layout = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(50))
        lang_layout.add_widget(MDLabel(text="Язык", font_style="Body1"))
        self.lang_menu = MDDropdownMenu(
            caller=None,
            items=[
                {"text": "Русский", "on_release": lambda x="ru": self.set_language(x)},
                {"text": "English", "on_release": lambda x="en": self.set_language(x)}
            ],
            width_mult=3
        )
        lang_btn = MDRectangleFlatButton(text="Русский", on_release=lambda x: self.lang_menu.open())
        lang_layout.add_widget(lang_btn)
        content.add_widget(lang_layout)
        
        content.add_widget(MDLabel(text="Смена пароля", font_style="H6"))
        
        self.old_password_field = MDTextField(hint_text="Старый пароль", mode="rectangle", password=True)
        content.add_widget(self.old_password_field)
        
        self.new_password_field = MDTextField(hint_text="Новый пароль (мин. 8 символов)", mode="rectangle", password=True)
        content.add_widget(self.new_password_field)
        
        content.add_widget(MDRaisedButton(text="Сменить пароль", on_release=self.change_password, size_hint_x=0.5))
        
        main_layout.add_widget(content)
        self.add_widget(main_layout)
    
    def on_enter(self):
        if os.path.exists('session.json'):
            with open('session.json', 'r') as f:
                self.current_user_id = json.load(f)['user_id']
    
    def on_theme_change(self, switch, value):
        app = MDApp.get_running_app()
        if value:
            app.theme_cls.theme_style = "Dark"
        else:
            app.theme_cls.theme_style = "Light"
    
    def set_language(self, lang):
        self.lang_menu.dismiss()
        self.show_dialog("Язык", f"Выбран язык: {lang}")
    
    def change_password(self, *args):
        old = self.old_password_field.text.strip()
        new = self.new_password_field.text.strip()
        
        if not old or not new:
            self.show_dialog("Ошибка", "Заполните все поля")
            return
        if len(new) < 8:
            self.show_dialog("Ошибка", "Новый пароль должен быть минимум 8 символов")
            return
        
        try:
            resp = requests.put(
                f"{SERVER_URL}/update_password",
                params={"user_id": self.current_user_id, "old_password": old, "new_password": new},
                timeout=5
            )
            if resp.status_code == 200:
                self.show_dialog("Успех", "Пароль успешно изменён!")
                self.old_password_field.text = ""
                self.new_password_field.text = ""
            else:
                error = resp.json().get('detail', 'Ошибка')
                self.show_dialog("Ошибка", error)
        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось подключиться: {str(e)}")
    
    def go_back(self):
        self.manager.current = 'main'
    
    def show_dialog(self, title, text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()

# ============ ЭКРАН МОЕГО ПРОФИЛЯ ============
class MyProfileScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_user_id = None
        self.dialog = None
        self.file_manager = None
        
        main_layout = MDBoxLayout(orientation='vertical')
        
        self.toolbar = MDToolbar(
            title="Мой профиль",
            left_action_items=[["arrow-left", lambda x: self.go_back()]]
        )
        main_layout.add_widget(self.toolbar)
        
        content = MDBoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        content.size_hint_y = None
        content.bind(minimum_height=content.setter('height'))
        
        avatar_layout = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(100))
        self.avatar_image = Image(source='default.png', size_hint=(None, None), size=(dp(80), dp(80)))
        avatar_layout.add_widget(self.avatar_image)
        avatar_layout.add_widget(MDRaisedButton(text="Сменить аватар", on_release=self.change_avatar, size_hint_x=0.3))
        content.add_widget(avatar_layout)
        
        self.username_label = MDLabel(text="Юзернейм: загрузка...", font_style="Body1")
        content.add_widget(self.username_label)
        
        self.login_label = MDLabel(text="Логин: загрузка...", font_style="Body1")
        content.add_widget(self.login_label)
        
        self.id_label = MDLabel(text="ID: загрузка...", font_style="Body1")
        content.add_widget(self.id_label)
        
        self.reg_date_label = MDLabel(text="Дата регистрации: загрузка...", font_style="Body1")
        content.add_widget(self.reg_date_label)
        
        content.add_widget(MDLabel(text="", height=dp(10)))
        content.add_widget(MDLabel(text="Редактировать профиль", font_style="H6"))
        
        self.edit_username_field = MDTextField(hint_text="Новый юзернейм", mode="rectangle")
        content.add_widget(self.edit_username_field)
        content.add_widget(MDRaisedButton(text="Сменить юзернейм", on_release=self.change_username, size_hint_x=0.5))
        
        self.edit_desc_field = MDTextField(hint_text="Описание", mode="rectangle", multiline=True)
        content.add_widget(self.edit_desc_field)
        content.add_widget(MDRaisedButton(text="Обновить описание", on_release=self.change_description, size_hint_x=0.5))
        
        content.add_widget(MDLabel(text="", height=dp(20)))
        content.add_widget(MDRaisedButton(text="❌ Удалить аккаунт", on_release=self.delete_account, md_bg_color=(1, 0, 0, 1)))
        
        main_layout.add_widget(content)
        self.add_widget(main_layout)
    
    def on_enter(self):
        if os.path.exists('session.json'):
            with open('session.json', 'r') as f:
                self.current_user_id = json.load(f)['user_id']
            self.load_profile()
    
    def load_profile(self):
        try:
            resp = requests.get(f"{SERVER_URL}/profile/{self.current_user_id}", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                self.username_label.text = f"Юзернейм: @{data.get('username', '')}"
                self.login_label.text = f"Логин: {data.get('login', '')}"
                self.id_label.text = f"ID: {data.get('id', '')}"
                self.reg_date_label.text = f"Дата регистрации: {data.get('registered_at', '')[:16]}"
                self.edit_desc_field.text = data.get('description', '')
        except Exception as e:
            print(f"Load profile error: {e}")
    
    def change_avatar(self, *args):
        self.file_manager = MDFileManager(
            exit_manager=self.exit_file_manager,
            select_path=self.select_avatar,
            preview=True,
            ext=['.jpg', '.jpeg', '.png', '.gif']
        )
        self.file_manager.show('/')
    
    def select_avatar(self, path):
        self.exit_file_manager()
        try:
            with open(path, 'rb') as f:
                file_data = base64.b64encode(f.read()).decode('utf-8')
            
            with open('session.json', 'r') as f:
                session = json.load(f)
            
            def do_upload():
                try:
                    resp = requests.post(
                        f"{SERVER_URL}/update_avatar",
                        json={
                            "user_id": session['user_id'],
                            "avatar_data": file_data
                        },
                        timeout=10
                    )
                    if resp.status_code == 200:
                        Clock.schedule_once(lambda dt: self.show_dialog("Успех", "Аватарка обновлена!"), 0.1)
                except Exception as e:
                    Clock.schedule_once(lambda dt: self.show_dialog("Ошибка", f"Не удалось загрузить: {str(e)}"), 0.1)
            
            threading.Thread(target=do_upload, daemon=True).start()
            
        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось загрузить: {str(e)}")
    
    def exit_file_manager(self, *args):
        if self.file_manager:
            self.file_manager.close()
            self.file_manager = None
    
    def change_username(self, *args):
        new_username = self.edit_username_field.text.strip()
        if not new_username:
            self.show_dialog("Ошибка", "Введите новый юзернейм")
            return
        
        try:
            resp = requests.put(
                f"{SERVER_URL}/update_username",
                params={"user_id": self.current_user_id, "new_username": new_username},
                timeout=5
            )
            if resp.status_code == 200:
                self.show_dialog("Успех", "Юзернейм обновлён!")
                self.edit_username_field.text = ""
                self.load_profile()
                if os.path.exists('session.json'):
                    with open('session.json', 'r') as f:
                        session = json.load(f)
                    session['username'] = new_username
                    with open('session.json', 'w') as f:
                        json.dump(session, f)
                self.manager.get_screen('main').nav_username.text = new_username
            else:
                error = resp.json().get('detail', 'Ошибка')
                self.show_dialog("Ошибка", error)
        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось подключиться: {str(e)}")
    
    def change_description(self, *args):
        description = self.edit_desc_field.text.strip()
        try:
            resp = requests.put(
                f"{SERVER_URL}/update_description",
                params={"user_id": self.current_user_id, "description": description},
                timeout=5
            )
            if resp.status_code == 200:
                self.show_dialog("Успех", "Описание обновлено!")
            else:
                self.show_dialog("Ошибка", "Не удалось обновить описание")
        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось подключиться: {str(e)}")
    
    def delete_account(self, *args):
        dialog = MDDialog(
            title="Удалить аккаунт?",
            text="Это действие необратимо. Все данные будут удалены.",
            buttons=[
                MDRectangleFlatButton(text="Отмена", on_release=lambda x: dialog.dismiss()),
                MDRaisedButton(text="Удалить", on_release=lambda x: self.confirm_delete(dialog))
            ]
        )
        dialog.open()
    
    def confirm_delete(self, dialog):
        dialog.dismiss()
        try:
            resp = requests.delete(f"{SERVER_URL}/delete_account/{self.current_user_id}", timeout=5)
            if resp.status_code == 200:
                if os.path.exists('session.json'):
                    os.remove('session.json')
                self.show_dialog("Аккаунт удалён", "Вы будете перенаправлены на экран входа")
                Clock.schedule_once(lambda dt: self.go_to_login(), 2)
            else:
                self.show_dialog("Ошибка", "Не удалось удалить аккаунт")
        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось подключиться: {str(e)}")
    
    def go_to_login(self):
        self.manager.current = 'login'
    
    def go_back(self):
        self.manager.current = 'main'
    
    def show_dialog(self, title, text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()

# ============ ЭКРАН ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ============
class UserProfileScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_id = None
        self.dialog = None
        
        main_layout = MDBoxLayout(orientation='vertical')
        
        self.toolbar = MDToolbar(
            title="Профиль",
            left_action_items=[["arrow-left", lambda x: self.go_back()]]
        )
        main_layout.add_widget(self.toolbar)
        
        content = MDBoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        content.size_hint_y = None
        content.bind(minimum_height=content.setter('height'))
        
        self.avatar_image = Image(source='default.png', size_hint=(1, None), height=dp(100))
        content.add_widget(self.avatar_image)
        
        self.username_label = MDLabel(text="Юзернейм: загрузка...", font_style="H5")
        content.add_widget(self.username_label)
        
        self.status_label = MDLabel(text="Статус: загрузка...", font_style="Body1")
        content.add_widget(self.status_label)
        
        self.id_label = MDLabel(text="ID: загрузка...", font_style="Body1")
        content.add_widget(self.id_label)
        
        self.reg_date_label = MDLabel(text="Дата регистрации: загрузка...", font_style="Body1")
        content.add_widget(self.reg_date_label)
        
        self.desc_label = MDLabel(text="Описание: загрузка...", font_style="Body1")
        content.add_widget(self.desc_label)
        
        content.add_widget(MDRaisedButton(text="Написать сообщение", on_release=self.start_chat))
        
        main_layout.add_widget(content)
        self.add_widget(main_layout)
    
    def load_profile(self, user_id):
        self.user_id = user_id
        try:
            resp = requests.get(f"{SERVER_URL}/profile/{user_id}", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                self.username_label.text = f"@{data.get('username', '')}"
                self.id_label.text = f"ID: {data.get('id', '')}"
                self.reg_date_label.text = f"Дата регистрации: {data.get('registered_at', '')[:16]}"
                self.desc_label.text = f"Описание: {data.get('description', 'Не указано')}"
                
                if data.get('is_online'):
                    self.status_label.text = "🟢 В сети"
                else:
                    last = data.get('last_seen', '')
                    self.status_label.text = f"⚪ Был(а): {last[:16] if last else 'неизвестно'}"
        except Exception as e:
            print(f"Load user profile error: {e}")
            self.show_dialog("Ошибка", "Не удалось загрузить профиль")
    
    def start_chat(self, *args):
        if self.user_id:
            self.manager.current = 'chat'
            self.manager.get_screen('chat').load_chat(self.user_id, self.username_label.text.replace('@', ''))
    
    def go_back(self):
        self.manager.current = 'main'
    
    def show_dialog(self, title, text):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", on_release=lambda x: self.dialog.dismiss())]
        )
        self.dialog.open()

# ============ ПРИЛОЖЕНИЕ ============
class ArtMessageApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Light"
        self.title = "ArtMessage"
        
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(RegisterScreen(name='register'))
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(ChatScreen(name='chat'))
        sm.add_widget(SearchScreen(name='search'))
        sm.add_widget(SettingsScreen(name='settings'))
        sm.add_widget(MyProfileScreen(name='my_profile'))
        sm.add_widget(UserProfileScreen(name='user_profile'))
        
        return sm

if __name__ == "__main__":
    ArtMessageApp().run()
