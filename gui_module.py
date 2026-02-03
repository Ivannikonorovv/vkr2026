# -*- coding: utf-8 -*-
"""
Графический интерфейс для системы защищённого обмена данными
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime
import os
from database import Database
from crypto_module import GOSTCrypto


class SecureExchangeGUI:
    """Главное окно приложения"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Система защищённого обмена данными (ГОСТ)")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Инициализация модулей
        self.db = Database()
        self.crypto = GOSTCrypto()
        
        # Текущий пользователь
        self.current_user = None
        self.current_user_id = None
        
        # Настройка стиля
        self.setup_style()
        
        # Показать окно авторизации
        self.show_login_screen()
    
    def setup_style(self):
        """Настройка стиля интерфейса"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Настройка цветов
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#2c3e50')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), foreground='#34495e')
        style.configure('Info.TLabel', font=('Arial', 10), foreground='#7f8c8d')
        style.configure('TButton', font=('Arial', 10), padding=5)
        style.configure('Primary.TButton', font=('Arial', 10, 'bold'), padding=5)
    
    def clear_window(self):
        """Очистка окна"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_login_screen(self):
        """Отображение экрана авторизации"""
        self.clear_window()
        
        # Главный фрейм
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill='both')
        
        # Заголовок
        title_label = ttk.Label(main_frame, 
                               text="Система защищённого обмена данными",
                               style='Title.TLabel')
        title_label.pack(pady=20)
        
        subtitle_label = ttk.Label(main_frame, 
                                   text="ГОСТ Р 34.12-2015 (Кузнечик) | ГОСТ Р 34.10-2018 (ЭЦП)",
                                   style='Info.TLabel')
        subtitle_label.pack(pady=5)
        
        # Фрейм формы
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=30)
        
        # Поля ввода
        ttk.Label(form_frame, text="Имя пользователя:", font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5)
        username_entry = ttk.Entry(form_frame, width=30, font=('Arial', 10))
        username_entry.grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(form_frame, text="Пароль:", font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5)
        password_entry = ttk.Entry(form_frame, width=30, show='*', font=('Arial', 10))
        password_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # Фрейм кнопок
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        def login():
            username = username_entry.get().strip()
            password = password_entry.get()
            
            if not username or not password:
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            
            success, result = self.db.authenticate_user(username, password)
            if success:
                self.current_user_id = result
                user_info = self.db.get_user_info(result)
                self.current_user = user_info
                
                # Если у пользователя нет ключей - генерируем
                if not user_info['public_key'] or not user_info['private_key']:
                    keys = self.crypto.generate_key_pair()
                    self.db.update_user_keys(result, keys['public'], keys['private'])
                    self.current_user['public_key'] = keys['public']
                    self.current_user['private_key'] = keys['private']
                
                messagebox.showinfo("Успех", f"Добро пожаловать, {username}!")
                self.show_main_screen()
            else:
                messagebox.showerror("Ошибка", result)
        
        def register():
            username = username_entry.get().strip()
            password = password_entry.get()
            
            if not username or not password:
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            
            if len(password) < 6:
                messagebox.showerror("Ошибка", "Пароль должен быть не менее 6 символов")
                return
            
            success, result = self.db.register_user(username, password)
            if success:
                messagebox.showinfo("Успех", "Регистрация успешна! Теперь войдите в систему.")
                username_entry.delete(0, tk.END)
                password_entry.delete(0, tk.END)
            else:
                messagebox.showerror("Ошибка", result)
        
        # Кнопки
        login_btn = ttk.Button(button_frame, text="Войти", command=login, style='Primary.TButton', width=15)
        login_btn.pack(side='left', padx=5)
        
        register_btn = ttk.Button(button_frame, text="Регистрация", command=register, width=15)
        register_btn.pack(side='left', padx=5)
        
        # Bind Enter key
        password_entry.bind('<Return>', lambda e: login())
        
        # Информация внизу
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(side='bottom', pady=20)
        
        info_text = """
        Выпускная квалификационная работа
        Тема: Разработка программного средства защищённого обмена данными
        в облачной инфраструктуре с применением алгоритмов ГОСТ
        """
        info_label = ttk.Label(info_frame, text=info_text, 
                              style='Info.TLabel', justify='center')
        info_label.pack()
    
    def show_main_screen(self):
        """Отображение главного экрана приложения"""
        self.clear_window()
        
        # Создание notebook (вкладки)
        notebook = ttk.Notebook(self.root)
        notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Вкладка отправки сообщений
        send_frame = ttk.Frame(notebook)
        notebook.add(send_frame, text='Отправить сообщение')
        self.create_send_tab(send_frame)
        
        # Вкладка просмотра сообщений
        inbox_frame = ttk.Frame(notebook)
        notebook.add(inbox_frame, text='Входящие сообщения')
        self.create_inbox_tab(inbox_frame)
        
        # Вкладка файлов
        files_frame = ttk.Frame(notebook)
        notebook.add(files_frame, text='Файлы')
        self.create_files_tab(files_frame)
        
        # Вкладка настроек
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text='Настройки и ключи')
        self.create_settings_tab(settings_frame)
        
        # Строка состояния
        status_frame = ttk.Frame(self.root)
        status_frame.pack(side='bottom', fill='x', padx=10, pady=5)
        
        status_text = f"Пользователь: {self.current_user['username']} | ID: {self.current_user_id}"
        ttk.Label(status_frame, text=status_text, style='Info.TLabel').pack(side='left')
        
        logout_btn = ttk.Button(status_frame, text="Выход", command=self.logout)
        logout_btn.pack(side='right')
    
    def create_send_tab(self, parent):
        """Создание вкладки отправки сообщений"""
        # Заголовок
        ttk.Label(parent, text="Отправка зашифрованного сообщения", 
                 style='Header.TLabel').pack(pady=10)
        
        # Выбор получателя
        recipient_frame = ttk.Frame(parent)
        recipient_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(recipient_frame, text="Получатель:", font=('Arial', 10)).pack(side='left', padx=5)
        
        recipient_var = tk.StringVar()
        recipient_combo = ttk.Combobox(recipient_frame, textvariable=recipient_var, 
                                       state='readonly', width=30, font=('Arial', 10))
        recipient_combo.pack(side='left', padx=5)
        
        # Загрузка списка пользователей
        users = self.db.get_all_users(except_user_id=self.current_user_id)
        user_dict = {f"{u['username']} (ID: {u['id']})": u['id'] for u in users}
        recipient_combo['values'] = list(user_dict.keys())
        
        # Поле сообщения
        message_frame = ttk.Frame(parent)
        message_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        ttk.Label(message_frame, text="Сообщение:", font=('Arial', 10)).pack(anchor='w')
        
        message_text = scrolledtext.ScrolledText(message_frame, height=15, 
                                                 font=('Arial', 10), wrap=tk.WORD)
        message_text.pack(fill='both', expand=True, pady=5)
        
        # Кнопки
        button_frame = ttk.Frame(parent)
        button_frame.pack(pady=10)
        
        def send_message():
            recipient_str = recipient_var.get()
            message = message_text.get('1.0', tk.END).strip()
            
            if not recipient_str:
                messagebox.showerror("Ошибка", "Выберите получателя")
                return
            
            if not message:
                messagebox.showerror("Ошибка", "Введите сообщение")
                return
            
            recipient_id = user_dict[recipient_str]
            
            try:
                # Шифрование сообщения алгоритмом Кузнечик
                encrypted_data, key = self.crypto.encrypt_kuznechik(message)
                
                # Подпись сообщения
                signature = self.crypto.sign_data(message, self.current_user['private_key'])
                
                # Сохранение в БД (в реальной системе ключ передаётся отдельно)
                # Для демонстрации сохраняем зашифрованные данные и ключ вместе
                data_to_save = f"{encrypted_data}||KEY||{key}"
                
                if self.db.save_message(self.current_user_id, recipient_id, 
                                       data_to_save, signature):
                    messagebox.showinfo("Успех", "Сообщение отправлено и зашифровано!")
                    message_text.delete('1.0', tk.END)
                    recipient_combo.set('')
                else:
                    messagebox.showerror("Ошибка", "Не удалось отправить сообщение")
                    
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка шифрования: {str(e)}")
        
        # Фрейм для работы с файлами
        file_frame = ttk.LabelFrame(parent, text="Отправка файла", padding=10)
        file_frame.pack(fill='x', padx=20, pady=10)
        
        selected_file_var = tk.StringVar(value="Файл не выбран")
        ttk.Label(file_frame, textvariable=selected_file_var, font=('Arial', 9)).pack(side='left', padx=5)
        
        def select_file():
            file_path = filedialog.askopenfilename(
                title="Выберите файл для отправки",
                filetypes=[("Все файлы", "*.*")]
            )
            if file_path:
                selected_file_var.set(f"Файл: {os.path.basename(file_path)}")
                select_file.file_path = file_path
        
        select_file.file_path = None
        
        def send_file():
            if not select_file.file_path:
                messagebox.showerror("Ошибка", "Выберите файл")
                return
            
            recipient_str = recipient_var.get()
            if not recipient_str:
                messagebox.showerror("Ошибка", "Выберите получателя")
                return
            
            recipient_id = user_dict[recipient_str]
            
            try:
                # Чтение файла
                with open(select_file.file_path, 'rb') as f:
                    file_bytes = f.read()
                
                # Шифрование файла
                encrypted_bytes, encryption_key = self.crypto.encrypt_file_bytes(file_bytes)
                
                # Создание подписи
                signature = self.crypto.sign_data(file_bytes, self.current_user['private_key'])
                
                # Сохранение зашифрованного файла
                files_dir = "encrypted_files"
                os.makedirs(files_dir, exist_ok=True)
                
                import uuid
                encrypted_filename = f"{uuid.uuid4()}.encrypted"
                encrypted_file_path = os.path.join(files_dir, encrypted_filename)
                
                with open(encrypted_file_path, 'wb') as f:
                    f.write(encrypted_bytes)
                
                # Сохранение информации о файле
                original_filename = os.path.basename(select_file.file_path)
                file_size = len(file_bytes)
                file_type = "application/octet-stream"
                
                # Сохранение сообщения
                message_id = self.db.save_message(
                    self.current_user_id,
                    recipient_id,
                    f"FILE:{original_filename}",
                    signature,
                    message_type='file'
                )
                
                if not message_id:
                    error_msg = "Не удалось сохранить сообщение в БД"
                    print(f"Ошибка: {error_msg}")
                    messagebox.showerror("Ошибка", error_msg)
                    return
                
                # Сохранение информации о файле
                file_id = self.db.save_file(
                    message_id,
                    self.current_user_id,
                    recipient_id,
                    original_filename,
                    encrypted_filename,
                    file_size,
                    file_type,
                    encryption_key,
                    signature
                )
                
                if not file_id:
                    error_msg = "Не удалось сохранить информацию о файле в БД"
                    print(f"Ошибка: {error_msg}")
                    messagebox.showerror("Ошибка", error_msg)
                    return
                
                # Успех!
                messagebox.showinfo("Успех", f"Файл '{original_filename}' зашифрован и отправлен!")
                selected_file_var.set("Файл не выбран")
                select_file.file_path = None
                    
            except Exception as e:
                import traceback
                error_details = traceback.format_exc()
                print(f"Полная ошибка:\n{error_details}")  # Для отладки в консоли
                messagebox.showerror("Ошибка", f"Ошибка отправки файла: {str(e)}\n\nПроверьте консоль для деталей.")
        
        ttk.Button(file_frame, text="Выбрать файл", command=select_file).pack(side='left', padx=5)
        ttk.Button(file_frame, text="Отправить файл", command=send_file, style='Primary.TButton').pack(side='left', padx=5)
        
        # Кнопки для текстовых сообщений
        ttk.Button(button_frame, text="Отправить зашифрованное сообщение", 
                  command=send_message, style='Primary.TButton').pack(side='left', padx=5)
        
        ttk.Button(button_frame, text="Очистить", 
                  command=lambda: message_text.delete('1.0', tk.END)).pack(side='left', padx=5)
    
    def create_inbox_tab(self, parent):
        """Создание вкладки входящих сообщений"""
        # Заголовок
        ttk.Label(parent, text="Входящие и отправленные сообщения", 
                 style='Header.TLabel').pack(pady=10)
        
        # Список сообщений
        list_frame = ttk.Frame(parent)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Treeview для списка сообщений
        columns = ('От', 'Кому', 'Время', 'Статус')
        tree = ttk.Treeview(list_frame, columns=columns, show='tree headings', height=8)
        
        tree.column('#0', width=0, stretch=tk.NO)
        tree.column('От', width=150)
        tree.column('Кому', width=150)
        tree.column('Время', width=200)
        tree.column('Статус', width=100)
        
        tree.heading('От', text='От')
        tree.heading('Кому', text='Кому')
        tree.heading('Время', text='Время')
        tree.heading('Статус', text='Статус')
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Панель просмотра
        view_frame = ttk.LabelFrame(parent, text="Просмотр сообщения", padding=10)
        view_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        message_display = scrolledtext.ScrolledText(view_frame, height=10, 
                                                    font=('Arial', 10), wrap=tk.WORD)
        message_display.pack(fill='both', expand=True)
        
        # Загрузка сообщений
        messages = self.db.get_user_messages(self.current_user_id)
        message_data = {}
        
        for msg in messages:
            direction = "Входящее" if msg['recipient_id'] == self.current_user_id else "Исходящее"
            item_id = tree.insert('', 'end', values=(
                msg['sender'],
                msg['recipient'],
                msg['timestamp'],
                direction
            ))
            message_data[item_id] = msg
        
        def on_select(event):
            selection = tree.selection()
            if selection:
                item_id = selection[0]
                msg = message_data[item_id]
                
                message_display.delete('1.0', tk.END)
                
                try:
                    # Разделение данных и ключа
                    parts = msg['encrypted_data'].split('||KEY||')
                    if len(parts) == 2:
                        encrypted_data, key = parts
                        
                        # Расшифровка
                        decrypted_message = self.crypto.decrypt_kuznechik(encrypted_data, key)
                        
                        # Проверка подписи
                        sender_info = self.db.get_user_info(msg['sender_id'])
                        if sender_info and sender_info['public_key']:
                            is_valid = self.crypto.verify_signature(
                                decrypted_message, 
                                msg['signature'], 
                                sender_info['public_key']
                            )
                            signature_status = "✓ Подпись верна" if is_valid else "✗ Подпись неверна"
                        else:
                            signature_status = "? Невозможно проверить подпись"
                        
                        # Отображение
                        display_text = f"[{signature_status}]\n\n{decrypted_message}"
                        message_display.insert('1.0', display_text)
                    else:
                        message_display.insert('1.0', "Ошибка: неверный формат данных")
                        
                except Exception as e:
                    message_display.insert('1.0', f"Ошибка расшифровки: {str(e)}")
        
        tree.bind('<<TreeviewSelect>>', on_select)
        
        # Кнопка обновления
        ttk.Button(parent, text="Обновить список", 
                  command=lambda: self.create_inbox_tab(parent)).pack(pady=5)
    
    def create_files_tab(self, parent):
        """Создание вкладки для работы с файлами"""
        # Заголовок
        ttk.Label(parent, text="Зашифрованные файлы", 
                 style='Header.TLabel').pack(pady=10)
        
        # Список файлов
        list_frame = ttk.Frame(parent)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Treeview для списка файлов
        columns = ('От', 'Кому', 'Имя файла', 'Размер', 'Время')
        tree = ttk.Treeview(list_frame, columns=columns, show='tree headings', height=10)
        
        tree.column('#0', width=0, stretch=tk.NO)
        tree.column('От', width=120)
        tree.column('Кому', width=120)
        tree.column('Имя файла', width=200)
        tree.column('Размер', width=100)
        tree.column('Время', width=180)
        
        tree.heading('От', text='От')
        tree.heading('Кому', text='Кому')
        tree.heading('Имя файла', text='Имя файла')
        tree.heading('Размер', text='Размер')
        tree.heading('Время', text='Время')
        
        tree.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side='right', fill='y')
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Загрузка файлов
        files = self.db.get_user_files(self.current_user_id)
        file_data = {}
        
        def format_size(size):
            """Форматирование размера файла"""
            for unit in ['Б', 'КБ', 'МБ', 'ГБ']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} ТБ"
        
        for file_info in files:
            item_id = tree.insert('', 'end', values=(
                file_info['sender'],
                file_info['recipient'],
                file_info['original_filename'],
                format_size(file_info['file_size']),
                file_info['timestamp']
            ))
            file_data[item_id] = file_info
        
        # Панель действий
        action_frame = ttk.LabelFrame(parent, text="Действия", padding=10)
        action_frame.pack(fill='x', padx=20, pady=10)
        
        info_label = ttk.Label(action_frame, text="Выберите файл из списка для скачивания", 
                              font=('Arial', 9))
        info_label.pack(side='left', padx=5)
        
        def download_file():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Предупреждение", "Выберите файл из списка")
                return
            
            item_id = selection[0]
            file_info = file_data[item_id]
            
            try:
                # Чтение зашифрованного файла
                encrypted_file_path = os.path.join("encrypted_files", file_info['encrypted_filename'])
                
                if not os.path.exists(encrypted_file_path):
                    messagebox.showerror("Ошибка", "Зашифрованный файл не найден")
                    return
                
                with open(encrypted_file_path, 'rb') as f:
                    encrypted_bytes = f.read()
                
                # Расшифрование
                decrypted_bytes = self.crypto.decrypt_file_bytes(
                    encrypted_bytes, 
                    file_info['encrypted_key']
                )
                
                # Проверка подписи
                sender_info = self.db.get_user_info(file_info['sender_id'])
                if sender_info and sender_info['public_key']:
                    is_valid = self.crypto.verify_signature(
                        decrypted_bytes,
                        file_info['signature'],
                        sender_info['public_key']
                    )
                    if not is_valid:
                        messagebox.showwarning("Предупреждение", 
                                              "Подпись файла не прошла проверку!\nФайл мог быть изменён.")
                
                # Сохранение расшифрованного файла
                save_path = filedialog.asksaveasfilename(
                    title="Сохранить файл",
                    initialfile=file_info['original_filename'],
                    defaultextension=""
                )
                
                if save_path:
                    with open(save_path, 'wb') as f:
                        f.write(decrypted_bytes)
                    
                    messagebox.showinfo("Успех", f"Файл '{file_info['original_filename']}' расшифрован и сохранён!")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка скачивания файла: {str(e)}")
        
        ttk.Button(action_frame, text="Скачать и расшифровать", 
                  command=download_file, style='Primary.TButton').pack(side='right', padx=5)
        
        # Кнопка обновления
        ttk.Button(parent, text="Обновить список", 
                  command=lambda: self.create_files_tab(parent)).pack(pady=5)
    
    def create_settings_tab(self, parent):
        """Создание вкладки настроек"""
        # Заголовок
        ttk.Label(parent, text="Информация о пользователе и ключах", 
                 style='Header.TLabel').pack(pady=10)
        
        info_frame = ttk.LabelFrame(parent, text="Данные пользователя", padding=10)
        info_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(info_frame, text=f"Имя пользователя: {self.current_user['username']}", 
                 font=('Arial', 10)).pack(anchor='w', pady=5)
        ttk.Label(info_frame, text=f"ID пользователя: {self.current_user_id}", 
                 font=('Arial', 10)).pack(anchor='w', pady=5)
        
        # Публичный ключ
        pub_key_frame = ttk.LabelFrame(parent, text="Публичный ключ (для ЭЦП)", padding=10)
        pub_key_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        pub_key_text = scrolledtext.ScrolledText(pub_key_frame, height=5, 
                                                 font=('Courier', 8), wrap=tk.WORD)
        pub_key_text.pack(fill='both', expand=True)
        pub_key_text.insert('1.0', self.current_user['public_key'] or "Не установлен")
        pub_key_text.configure(state='disabled')
        
        # Приватный ключ
        priv_key_frame = ttk.LabelFrame(parent, text="Приватный ключ (НЕ ПЕРЕДАВАЙТЕ НИКОМУ!)", 
                                       padding=10)
        priv_key_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        priv_key_text = scrolledtext.ScrolledText(priv_key_frame, height=5, 
                                                  font=('Courier', 8), wrap=tk.WORD)
        priv_key_text.pack(fill='both', expand=True)
        priv_key_text.insert('1.0', self.current_user['private_key'] or "Не установлен")
        priv_key_text.configure(state='disabled')
        
        # Кнопка генерации новых ключей
        def regenerate_keys():
            if messagebox.askyesno("Подтверждение", 
                                  "Вы уверены? Старые ключи будут удалены!"):
                keys = self.crypto.generate_key_pair()
                if self.db.update_user_keys(self.current_user_id, keys['public'], keys['private']):
                    self.current_user['public_key'] = keys['public']
                    self.current_user['private_key'] = keys['private']
                    messagebox.showinfo("Успех", "Ключи успешно обновлены!")
                    self.show_main_screen()
        
        ttk.Button(parent, text="Сгенерировать новые ключи", 
                  command=regenerate_keys).pack(pady=10)
    
    def logout(self):
        """Выход из системы"""
        self.current_user = None
        self.current_user_id = None
        self.show_login_screen()
    
    def run(self):
        """Запуск приложения"""
        self.root.mainloop()


if __name__ == "__main__":
    app = SecureExchangeGUI()
    app.run()


