import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
import json
import os
from datetime import datetime
from abc import ABC, abstractmethod

# ==============================
# KELAS UTAMA: MAHASISWA
# ==============================
class Mahasiswa:
    def __init__(self, nim="", nama="", hobi=""):
        self._nim = nim
        self._nama = nama
        self._hobi = hobi
    
    # Enkapsulasi: Getter dan Setter
    @property
    def nim(self):
        return self._nim
    
    @nim.setter
    def nim(self, value):
        if self.validasi_nim(value):
            self._nim = value
        else:
            raise ValueError("NIM tidak valid! Harus 10-12 digit angka")
    
    @property
    def nama(self):
        return self._nama
    
    @nama.setter
    def nama(self, value):
        if self.validasi_nama(value):
            self._nama = value
        else:
            raise ValueError("Nama tidak valid! Hanya boleh huruf, spasi, dan tanda hubung")
    
    @property
    def hobi(self):
        return self._hobi
    
    @hobi.setter
    def hobi(self, value):
        if self.validasi_hobi(value):
            self._hobi = value
        else:
            raise ValueError("Hobi tidak valid! Hanya boleh huruf, angka, spasi, dan tanda baca dasar")
    
    # Validasi menggunakan Regex
    @staticmethod
    def validasi_nim(nim):
        pattern = r'^\d{10,12}$'
        return re.match(pattern, nim) is not None
    
    @staticmethod
    def validasi_nama(nama):
        pattern = r'^[A-Za-z\s\-\.]+$'
        return re.match(pattern, nama) is not None
    
    @staticmethod
    def validasi_hobi(hobi):
        pattern = r'^[A-Za-z0-9\s\-\.,!]+$'
        return re.match(pattern, hobi) is not None
    
    def to_dict(self):
        return {
            'nim': self._nim,
            'nama': self._nama,
            'hobi': self._hobi
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(data['nim'], data['nama'], data['hobi'])
    
    def __str__(self):
        return f"{self.nim} - {self.nama} - {self.hobi}"

# ==============================
# KELAS ABSTRAK: STRATEGI PENCARIAN
# ==============================
class SearchStrategy(ABC):
    @abstractmethod
    def search(self, data, key, attribute='nim'):
        pass

class LinearSearch(SearchStrategy):
    def search(self, data, key, attribute='nim'):
        """Linear Search: O(n)"""
        results = []
        for i, mahasiswa in enumerate(data):
            if getattr(mahasiswa, attribute, "").lower().find(key.lower()) != -1:
                results.append((i, mahasiswa))
        return results

class BinarySearch(SearchStrategy):
    def search(self, data, key, attribute='nim'):
        """Binary Search: O(log n) - Hanya untuk data terurut"""
        # Data harus diurutkan terlebih dahulu
        sorted_data = sorted(data, key=lambda x: getattr(x, attribute, "").lower())
        
        def binary_search_recursive(arr, low, high):
            if high >= low:
                mid = (high + low) // 2
                mid_value = getattr(arr[mid], attribute, "").lower()
                
                if mid_value == key.lower():
                    # Cari semua kemungkinan yang sama
                    results = []
                    # Cari ke kiri
                    i = mid
                    while i >= 0 and getattr(arr[i], attribute, "").lower() == key.lower():
                        original_index = data.index(arr[i])
                        results.append((original_index, arr[i]))
                        i -= 1
                    # Cari ke kanan
                    i = mid + 1
                    while i < len(arr) and getattr(arr[i], attribute, "").lower() == key.lower():
                        original_index = data.index(arr[i])
                        results.append((original_index, arr[i]))
                        i += 1
                    return results
                elif mid_value > key.lower():
                    return binary_search_recursive(arr, low, mid - 1)
                else:
                    return binary_search_recursive(arr, mid + 1, high)
            else:
                return []
        
        return binary_search_recursive(sorted_data, 0, len(sorted_data) - 1)

# ==============================
# KELAS ABSTRAK: STRATEGI PENGURUTAN
# ==============================
class SortStrategy(ABC):
    @abstractmethod
    def sort(self, data, attribute='nim'):
        pass

class BubbleSort(SortStrategy):
    def sort(self, data, attribute='nim'):
        """Bubble Sort: O(n²)"""
        n = len(data)
        arr = data.copy()
        for i in range(n-1):
            for j in range(0, n-i-1):
                if getattr(arr[j], attribute, "").lower() > getattr(arr[j+1], attribute, "").lower():
                    arr[j], arr[j+1] = arr[j+1], arr[j]
        return arr

class SelectionSort(SortStrategy):
    def sort(self, data, attribute='nim'):
        """Selection Sort: O(n²)"""
        arr = data.copy()
        n = len(arr)
        
        for i in range(n):
            min_idx = i
            for j in range(i+1, n):
                if getattr(arr[j], attribute, "").lower() < getattr(arr[min_idx], attribute, "").lower():
                    min_idx = j
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
        return arr

class InsertionSort(SortStrategy):
    def sort(self, data, attribute='nim'):
        """Insertion Sort: O(n²)"""
        arr = data.copy()
        for i in range(1, len(arr)):
            key = arr[i]
            j = i-1
            while j >= 0 and getattr(arr[j], attribute, "").lower() > getattr(key, attribute, "").lower():
                arr[j+1] = arr[j]
                j -= 1
            arr[j+1] = key
        return arr

# ==============================
# KELAS: MANAJER DATA MAHASISWA
# ==============================
class DataMahasiswaManager:
    def __init__(self):
        self.data_mahasiswa = []
        self.search_strategy = LinearSearch()
        self.sort_strategy = BubbleSort()
        self.file_path = "data_mahasiswa.json"
        self.load_data()
    
    def tambah_mahasiswa(self, mahasiswa):
        """Tambah mahasiswa baru: O(1)"""
        try:
            # Cek duplikasi NIM
            for mhs in self.data_mahasiswa:
                if mhs.nim == mahasiswa.nim:
                    raise ValueError(f"NIM {mahasiswa.nim} sudah terdaftar!")
            
            self.data_mahasiswa.append(mahasiswa)
            self.simpan_data()
            return True
        except Exception as e:
            raise e
    
    def edit_mahasiswa(self, index, mahasiswa_baru):
        """Edit data mahasiswa: O(1)"""
        try:
            # Cek apakah NIM sudah digunakan oleh mahasiswa lain
            for i, mhs in enumerate(self.data_mahasiswa):
                if i != index and mhs.nim == mahasiswa_baru.nim:
                    raise ValueError(f"NIM {mahasiswa_baru.nim} sudah terdaftar!")
            
            self.data_mahasiswa[index] = mahasiswa_baru
            self.simpan_data()
            return True
        except Exception as e:
            raise e
    
    def hapus_mahasiswa(self, index):
        """Hapus data mahasiswa: O(n)"""
        if 0 <= index < len(self.data_mahasiswa):
            del self.data_mahasiswa[index]
            self.simpan_data()
            return True
        return False
    
    def cari_mahasiswa(self, keyword, attribute='nim'):
        """Pencarian data: O(n) untuk Linear, O(log n) untuk Binary"""
        return self.search_strategy.search(self.data_mahasiswa, keyword, attribute)
    
    def urutkan_mahasiswa(self, attribute='nim'):
        """Pengurutan data: O(n²) untuk Bubble/Selection/Insertion"""
        return self.sort_strategy.sort(self.data_mahasiswa, attribute)
    
    def simpan_data(self):
        """Simpan data ke file: O(n)"""
        try:
            data_to_save = [mhs.to_dict() for mhs in self.data_mahasiswa]
            with open(self.file_path, 'w') as file:
                json.dump(data_to_save, file, indent=4)
            return True
        except Exception as e:
            raise e
    
    def load_data(self):
        """Muat data dari file: O(n)"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r') as file:
                    data = json.load(file)
                    self.data_mahasiswa = [Mahasiswa.from_dict(item) for item in data]
            else:
                # Data default jika file tidak ada
                self.data_mahasiswa = self.data_default()
                self.simpan_data()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memuat data: {str(e)}")
            self.data_mahasiswa = self.data_default()
    
    def data_default(self):
        """Data mahasiswa default"""
        data_mahasiswa = [
            ("24101140099", "Azka Insan Robbani", "Basket"),
            ("241011401958", "Bagus ardiansyah", "gambar"),
            ("241011401713", "Fathur Rachman", "Badminton"),
            ("241011400087", "Tumpal Sinaga", "Musik"),
            ("241011401650", "Vina Aulia", "baca novel"),
            ("241011400103", "Satria Apriza Fajar", "main pubg"),
            ("241011400085", "Davrielle saddad", "musik"),
            ("241012402295", "JANDRI HARTAT GEA", "musik"),
            ("241011400094", "Walman pangaribuan", "berenang"),
            ("24011400075", "Rafli", "MEMASAK"),
            ("241011401866", "Jason Cornelius Chandra", "Sepedaan"),
            ("241011402663", "Ahmad Rasyid", "bola"),
            ("241011400068", "Ferda Ayi Sukaesih Sutanto", "masak"),
            ("241011402896", "M. Ikram Maulana", "Eksplor"),
            ("241011400091", "Nazril Supriyadi", "sepak bola"),
            ("241011402829", "Ade jahwa aulia", "dancing"),
            ("241011400092", "Maulana ikhsan fadhillah", "mancing"),
            ("241011400089", "Dea Amellya", "mendengarkan musik"),
            ("241011402427", "Risqi Eko Trianto", "Badminton"),
            ("241011400098", "Rizki Ramadani", "Discussion"),
            ("241011402197", "muhammad alif fajriansyah", "ngeliatin orang berangkat kerja"),
            ("241011400097", "dzaki ramadhan", "badminton"),
            ("241011400076", "Servatius Hasta Kristanto", "Masak"),
            ("241011401761", "Ahmad Firdaus", "mancing di roblox"),
            ("241011402338", "Ade sofyan", "mulung"),
            ("241011402835", "Dimas Ahmad", "gacha"),
            ("241011401470", "Adam Darmansyah", "Main Ayam"),
            ("241011400079", "Muhammad Noer Alam P", "mandi lumpur"),
            ("241011403269", "Azmi Al Fahriza", "ternak lele"),
            ("241011402053", "Ahmad Irfan", "makan batu"),
            ("241011402382", "Gregorius Gilbert Ieli Sarjana", "Musik")
        ]
        
        return [Mahasiswa(nim, nama, hobi) for nim, nama, hobi in data_mahasiswa]

# ==============================
# KELAS GUI UTAMA
# ==============================
class AplikasiManajemenMahasiswa:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Manajemen Data Mahasiswa - Jandri Gea")
        self.root.geometry("1200x700")
        
        # Inisialisasi manajer data
        self.manager = DataMahasiswaManager()
        
        # Variabel untuk login
        self.is_logged_in = False
        
        # Warna tema
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#34495e',
            'accent': '#3498db',
            'success': '#27ae60',
            'danger': '#e74c3c',
            'warning': '#f39c12',
            'light': '#ecf0f1',
            'dark': '#2c3e50',
            'purple': '#9b59b6'
        }
        
        # Tampilkan halaman login terlebih dahulu
        self.tampilkan_halaman_login()
    
    # ==============================
    # HALAMAN LOGIN
    # ==============================
    def tampilkan_halaman_login(self):
        # Hapus semua widget yang ada
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Set background warna solid
        self.root.configure(bg=self.colors['accent'])
        
        # Frame utama login
        login_frame = tk.Frame(self.root, bg='white', relief=tk.RAISED, bd=3)
        login_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Header dengan gradient effect
        header_frame = tk.Frame(login_frame, bg=self.colors['primary'], height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Judul - Tambahkan Selamat Datang Jandri Gea
        welcome_label = tk.Label(header_frame, text="SELAMAT DATANG", 
                                font=('Arial', 16, 'bold'), bg=self.colors['primary'], fg='white')
        welcome_label.pack(pady=(15, 0))
        
        name_label = tk.Label(header_frame, text="JANDRI HARTAT GEA", 
                             font=('Arial', 18, 'bold'), bg=self.colors['primary'], fg='#3498db')
        name_label.pack(pady=(0, 15))
        
        # Form login
        form_frame = tk.Frame(login_frame, bg='white', padx=40, pady=30)
        form_frame.pack()
        
        # Username
        tk.Label(form_frame, text="Username:", font=('Arial', 12, 'bold'), 
                bg='white', fg=self.colors['dark']).grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.username_entry = tk.Entry(form_frame, font=('Arial', 12), width=30, 
                                      bg=self.colors['light'], relief=tk.SUNKEN, bd=2)
        self.username_entry.grid(row=1, column=0, columnspan=2, pady=(0, 15))
        self.username_entry.insert(0, "jandri gea")
        
        # Password
        tk.Label(form_frame, text="Password:", font=('Arial', 12, 'bold'), 
                bg='white', fg=self.colors['dark']).grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.password_entry = tk.Entry(form_frame, font=('Arial', 12), width=30, show="*",
                                      bg=self.colors['light'], relief=tk.SUNKEN, bd=2)
        self.password_entry.grid(row=3, column=0, columnspan=2, pady=(0, 30))
        self.password_entry.insert(0, "jandri123")
        
        # Tombol Login
        login_btn = tk.Button(form_frame, text="MASUK KE SISTEM", font=('Arial', 12, 'bold'), 
                             bg=self.colors['accent'], fg='white', width=25, height=2,
                             relief=tk.RAISED, bd=2, activebackground='#2980b9',
                             command=self.proses_login)
        login_btn.grid(row=4, column=0, columnspan=2, pady=(0, 15))
        
        # Footer info
        footer_frame = tk.Frame(login_frame, bg=self.colors['light'], pady=10)
        footer_frame.pack(fill=tk.X)
        
        info_label = tk.Label(footer_frame, text="Default: jandri gea / jandri123", 
                             font=('Arial', 10, 'italic'), bg=self.colors['light'], fg='#7f8c8d')
        info_label.pack()
        
        # Tambahkan styling untuk hover effect
        login_btn.bind("<Enter>", lambda e: login_btn.config(bg='#2980b9', cursor='hand2'))
        login_btn.bind("<Leave>", lambda e: login_btn.config(bg=self.colors['accent'], cursor=''))
    
    def proses_login(self):
        """Proses login sederhana"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        # Validasi sederhana
        if username == "jandri gea" and password == "jandri123":
            self.is_logged_in = True
            self.tampilkan_halaman_utama()
        else:
            messagebox.showerror("Login Gagal", "Username atau password salah!")
    
    # ==============================
    # HALAMAN UTAMA
    # ==============================
    def tampilkan_halaman_utama(self):
        # Hapus semua widget yang ada
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Frame header
        header_frame = tk.Frame(self.root, bg=self.colors['primary'], height=120)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Judul aplikasi dengan Selamat Datang
        title_frame = tk.Frame(header_frame, bg=self.colors['primary'])
        title_frame.pack(expand=True)
        
        welcome_label = tk.Label(title_frame, text="SELAMAT DATANG", 
                                font=('Arial', 16, 'bold'), bg=self.colors['primary'], fg='white')
        welcome_label.pack()
        
        name_label = tk.Label(title_frame, text="JANDRI HARTAT GEA", 
                             font=('Arial', 20, 'bold'), bg=self.colors['primary'], fg='#3498db')
        name_label.pack()
        
        system_label = tk.Label(title_frame, text="SISTEM MANAJEMEN DATA MAHASISWA", 
                               font=('Arial', 14), bg=self.colors['primary'], fg='white')
        system_label.pack()
        
        # Frame untuk tombol header
        button_frame = tk.Frame(header_frame, bg=self.colors['primary'])
        button_frame.pack(side=tk.RIGHT, padx=20)
        
        # Tombol logout
        logout_btn = tk.Button(button_frame, text="Logout", font=('Arial', 10, 'bold'), 
                              bg=self.colors['danger'], fg='white', width=12,
                              relief=tk.RAISED, bd=2, activebackground='#c0392b',
                              command=self.tampilkan_halaman_login)
        logout_btn.pack(pady=5)
        
        # Efek hover untuk tombol
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg='#c0392b', cursor='hand2'))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg=self.colors['danger'], cursor=''))
        
        # Frame konten utama
        main_frame = tk.Frame(self.root, bg=self.colors['light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame sidebar (kiri)
        sidebar_frame = tk.Frame(main_frame, bg=self.colors['secondary'], width=250, 
                                relief=tk.RAISED, bd=2)
        sidebar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar_frame.pack_propagate(False)
        
        # Frame konten (kanan)
        content_frame = tk.Frame(main_frame, bg='white', relief=tk.SUNKEN, bd=2)
        content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # ==============================
        # SIDEBAR MENU
        # ==============================
        menu_title = tk.Label(sidebar_frame, text="MENU UTAMA", font=('Arial', 14, 'bold'), 
                             bg=self.colors['primary'], fg='white', pady=15)
        menu_title.pack(fill=tk.X)
        
        # Daftar menu dengan ikon
        menus = [
            ("📊 Tampilkan Data", self.tampilkan_data),
            ("➕ Tambah Data", self.tampilkan_form_tambah),
            ("✏️ Edit Data", self.tampilkan_form_edit),
            ("🗑️ Hapus Data", self.tampilkan_form_hapus),
            ("🔍 Pencarian", self.tampilkan_pencarian),
            ("📈 Pengurutan", self.tampilkan_pengurutan),
            ("💾 Simpan ke File", self.simpan_ke_file),
            ("📂 Muat dari File", self.muat_dari_file)
        ]
        
        for text, command in menus:
            btn = tk.Button(sidebar_frame, text=text, font=('Arial', 11), 
                           bg=self.colors['secondary'], fg='white', anchor=tk.W,
                           relief=tk.FLAT, padx=20, pady=12,
                           command=command)
            btn.pack(fill=tk.X)
            # Efek hover
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=self.colors['primary'], cursor='hand2'))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=self.colors['secondary'], cursor=''))
        
        # Info tentang data
        info_frame = tk.Frame(sidebar_frame, bg=self.colors['primary'], pady=15)
        info_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        count_label = tk.Label(info_frame, text=f"Total Mahasiswa: {len(self.manager.data_mahasiswa)}", 
                              font=('Arial', 10, 'bold'), bg=self.colors['primary'], fg='white')
        count_label.pack(pady=5)
        
        # Informasi developer
        dev_label = tk.Label(info_frame, text="Developer: Jandri Hartat Gea", 
                            font=('Arial', 9, 'italic'), bg=self.colors['primary'], fg='#bdc3c7')
        dev_label.pack(pady=5)
        
        # ==============================
        # KONTEN UTAMA (Default: Tampilkan Data)
        # ==============================
        self.content_area = content_frame
        self.tampilkan_data()
    
    # ==============================
    # FUNGSI-FUNGSI UTAMA
    # ==============================
    def clear_content_area(self):
        """Hapus konten di area konten utama"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    def tampilkan_data(self):
        """Menampilkan data mahasiswa dalam tabel"""
        self.clear_content_area()
        
        # Judul dengan frame khusus
        title_frame = tk.Frame(self.content_area, bg=self.colors['accent'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="📋 DATA MAHASISWA", 
                              font=('Arial', 16, 'bold'), bg=self.colors['accent'], fg='white', pady=10)
        title_label.pack()
        
        # Frame untuk tabel dengan scrollbar
        table_container = tk.Frame(self.content_area, bg='white')
        table_container.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(table_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Tabel (Treeview) dengan styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=self.colors['light'],
                       foreground=self.colors['dark'],
                       rowheight=25,
                       fieldbackground=self.colors['light'])
        style.map('Treeview', background=[('selected', self.colors['accent'])])
        
        columns = ("No", "NIM", "Nama", "Hobi")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", 
                                yscrollcommand=scrollbar.set, height=20)
        
        # Konfigurasi kolom
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150 if col != "Nama" else 250)
        
        # Tambahkan data ke tabel
        for i, mahasiswa in enumerate(self.manager.data_mahasiswa, 1):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tree.insert("", tk.END, values=(i, mahasiswa.nim, mahasiswa.nama, mahasiswa.hobi), tags=(tag,))
        
        # Konfigurasi warna baris
        self.tree.tag_configure('oddrow', background='white')
        self.tree.tag_configure('evenrow', background=self.colors['light'])
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree.yview)
        
        # Frame tombol aksi
        action_frame = tk.Frame(self.content_area, bg='white', pady=20)
        action_frame.pack(fill=tk.X)
        
        # Informasi jumlah data
        info_label = tk.Label(action_frame, text=f"Total: {len(self.manager.data_mahasiswa)} data mahasiswa", 
                             font=('Arial', 11), bg='white', fg=self.colors['dark'])
        info_label.pack(side=tk.LEFT, padx=20)
    
    def tampilkan_form_tambah(self):
        """Form untuk menambah data mahasiswa"""
        self.clear_content_area()
        
        # Judul
        title_frame = tk.Frame(self.content_area, bg=self.colors['success'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="➕ TAMBAH DATA MAHASISWA", 
                              font=('Arial', 16, 'bold'), bg=self.colors['success'], fg='white', pady=10)
        title_label.pack()
        
        # Frame form dengan border
        form_frame = tk.Frame(self.content_area, bg='white', relief=tk.GROOVE, bd=2)
        form_frame.pack(pady=20, padx=50, fill=tk.BOTH, expand=True)
        
        # Input NIM
        tk.Label(form_frame, text="NIM (10-12 digit angka):", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=0, column=0, sticky=tk.W, pady=15, padx=20)
        nim_entry = tk.Entry(form_frame, font=('Arial', 12), width=35,
                            bg=self.colors['light'], relief=tk.SUNKEN, bd=1)
        nim_entry.grid(row=0, column=1, pady=15, padx=20)
        nim_entry.focus()
        
        # Input Nama
        tk.Label(form_frame, text="Nama Lengkap:", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=1, column=0, sticky=tk.W, pady=15, padx=20)
        nama_entry = tk.Entry(form_frame, font=('Arial', 12), width=35,
                             bg=self.colors['light'], relief=tk.SUNKEN, bd=1)
        nama_entry.grid(row=1, column=1, pady=15, padx=20)
        
        # Input Hobi
        tk.Label(form_frame, text="Hobi:", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=2, column=0, sticky=tk.W, pady=15, padx=20)
        hobi_entry = tk.Entry(form_frame, font=('Arial', 12), width=35,
                             bg=self.colors['light'], relief=tk.SUNKEN, bd=1)
        hobi_entry.grid(row=2, column=1, pady=15, padx=20)
        
        # Frame tombol
        button_frame = tk.Frame(self.content_area, bg='white')
        button_frame.pack(pady=30)
        
        def simpan_data():
            """Fungsi untuk menyimpan data baru"""
            try:
                nim = nim_entry.get().strip()
                nama = nama_entry.get().strip()
                hobi = hobi_entry.get().strip()
                
                # Validasi input
                if not nim or not nama or not hobi:
                    raise ValueError("Semua field harus diisi!")
                
                # Buat objek mahasiswa
                mahasiswa_baru = Mahasiswa(nim, nama, hobi)
                
                # Tambah ke manajer data
                self.manager.tambah_mahasiswa(mahasiswa_baru)
                
                messagebox.showinfo("Sukses", "✅ Data mahasiswa berhasil ditambahkan!")
                self.tampilkan_data()
                
            except ValueError as e:
                messagebox.showerror("Error Input", f"⚠️ {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ Terjadi kesalahan: {str(e)}")
        
        # Tombol simpan dan batal
        tk.Button(button_frame, text="💾 Simpan Data", font=('Arial', 12, 'bold'), 
                 bg=self.colors['success'], fg='white', width=20, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#229954',
                 command=simpan_data).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="↩️ Kembali", font=('Arial', 12), 
                 bg=self.colors['secondary'], fg='white', width=15, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#2c3e50',
                 command=self.tampilkan_data).pack(side=tk.LEFT, padx=10)
    
    def tampilkan_form_edit(self):
        """Form untuk mengedit data mahasiswa"""
        self.clear_content_area()
        
        # Judul
        title_frame = tk.Frame(self.content_area, bg=self.colors['accent'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="✏️ EDIT DATA MAHASISWA", 
                              font=('Arial', 16, 'bold'), bg=self.colors['accent'], fg='white', pady=10)
        title_label.pack()
        
        # Pilih mahasiswa yang akan diedit
        select_frame = tk.Frame(self.content_area, bg='white')
        select_frame.pack(pady=(0, 20))
        
        tk.Label(select_frame, text="Pilih Mahasiswa:", font=('Arial', 12, 'bold'), 
                bg='white', fg=self.colors['dark']).pack(side=tk.LEFT, padx=(0, 10))
        
        # Combobox untuk memilih mahasiswa
        mahasiswa_list = [f"{mhs.nim} - {mhs.nama}" for mhs in self.manager.data_mahasiswa]
        selected_mahasiswa = tk.StringVar()
        combobox = ttk.Combobox(select_frame, textvariable=selected_mahasiswa, 
                               values=mahasiswa_list, font=('Arial', 12), width=50, state="readonly")
        combobox.pack(side=tk.LEFT)
        
        # Frame form
        form_frame = tk.Frame(self.content_area, bg='white', relief=tk.GROOVE, bd=2)
        form_frame.pack(pady=10, padx=50, fill=tk.BOTH, expand=True)
        
        # Input NIM
        tk.Label(form_frame, text="NIM (10-12 digit):", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=0, column=0, sticky=tk.W, pady=15, padx=20)
        nim_entry = tk.Entry(form_frame, font=('Arial', 12), width=35,
                            bg=self.colors['light'], relief=tk.SUNKEN, bd=1)
        nim_entry.grid(row=0, column=1, pady=15, padx=20)
        
        # Input Nama
        tk.Label(form_frame, text="Nama:", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=1, column=0, sticky=tk.W, pady=15, padx=20)
        nama_entry = tk.Entry(form_frame, font=('Arial', 12), width=35,
                             bg=self.colors['light'], relief=tk.SUNKEN, bd=1)
        nama_entry.grid(row=1, column=1, pady=15, padx=20)
        
        # Input Hobi
        tk.Label(form_frame, text="Hobi:", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=2, column=0, sticky=tk.W, pady=15, padx=20)
        hobi_entry = tk.Entry(form_frame, font=('Arial', 12), width=35,
                             bg=self.colors['light'], relief=tk.SUNKEN, bd=1)
        hobi_entry.grid(row=2, column=1, pady=15, padx=20)
        
        def load_mahasiswa_data(event=None):
            """Memuat data mahasiswa yang dipilih ke form"""
            selection = selected_mahasiswa.get()
            if selection:
                nim = selection.split(" - ")[0]
                for i, mhs in enumerate(self.manager.data_mahasiswa):
                    if mhs.nim == nim:
                        self.selected_index = i
                        nim_entry.delete(0, tk.END)
                        nim_entry.insert(0, mhs.nim)
                        nama_entry.delete(0, tk.END)
                        nama_entry.insert(0, mhs.nama)
                        hobi_entry.delete(0, tk.END)
                        hobi_entry.insert(0, mhs.hobi)
                        break
        
        combobox.bind("<<ComboboxSelected>>", load_mahasiswa_data)
        
        # Frame tombol
        button_frame = tk.Frame(self.content_area, bg='white')
        button_frame.pack(pady=30)
        
        def update_data():
            """Fungsi untuk memperbarui data"""
            try:
                nim = nim_entry.get().strip()
                nama = nama_entry.get().strip()
                hobi = hobi_entry.get().strip()
                
                # Validasi input
                if not nim or not nama or not hobi:
                    raise ValueError("Semua field harus diisi!")
                
                if not hasattr(self, 'selected_index'):
                    raise ValueError("Pilih mahasiswa terlebih dahulu!")
                
                # Buat objek mahasiswa baru
                mahasiswa_baru = Mahasiswa(nim, nama, hobi)
                
                # Update data
                self.manager.edit_mahasiswa(self.selected_index, mahasiswa_baru)
                
                messagebox.showinfo("Sukses", "✅ Data mahasiswa berhasil diupdate!")
                self.tampilkan_data()
                
            except ValueError as e:
                messagebox.showerror("Error Input", f"⚠️ {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ Terjadi kesalahan: {str(e)}")
        
        # Tombol update dan batal
        tk.Button(button_frame, text="🔄 Update Data", font=('Arial', 12, 'bold'), 
                 bg=self.colors['accent'], fg='white', width=20, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#2980b9',
                 command=update_data).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="↩️ Kembali", font=('Arial', 12), 
                 bg=self.colors['secondary'], fg='white', width=15, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#2c3e50',
                 command=self.tampilkan_data).pack(side=tk.LEFT, padx=10)
    
    def tampilkan_form_hapus(self):
        """Form untuk menghapus data mahasiswa"""
        self.clear_content_area()
        
        # Judul
        title_frame = tk.Frame(self.content_area, bg=self.colors['danger'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="🗑️ HAPUS DATA MAHASISWA", 
                              font=('Arial', 16, 'bold'), bg=self.colors['danger'], fg='white', pady=10)
        title_label.pack()
        
        # Frame untuk tabel
        table_frame = tk.Frame(self.content_area, bg='white')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Tabel (Treeview)
        style = ttk.Style()
        style.configure("Red.Treeview", background='white')
        
        columns = ("No", "NIM", "Nama", "Hobi")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", 
                           yscrollcommand=scrollbar.set, height=15, style="Red.Treeview")
        
        # Konfigurasi kolom
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150 if col != "Nama" else 250)
        
        # Tambahkan data ke tabel
        for i, mahasiswa in enumerate(self.manager.data_mahasiswa, 1):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            tree.insert("", tk.END, values=(i, mahasiswa.nim, mahasiswa.nama, mahasiswa.hobi), 
                       tags=(tag,))
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=tree.yview)
        
        # Frame tombol
        button_frame = tk.Frame(self.content_area, bg='white')
        button_frame.pack(pady=20)
        
        def hapus_data():
            """Fungsi untuk menghapus data yang dipilih"""
            try:
                selection = tree.selection()
                if not selection:
                    messagebox.showwarning("Peringatan", "⚠️ Pilih data yang akan dihapus!")
                    return
                
                # Dapatkan data yang dipilih
                item = tree.item(selection[0])
                values = item['values']
                nim_to_delete = values[1]
                nama_to_delete = values[2]
                
                # Konfirmasi hapus
                confirm = messagebox.askyesno("Konfirmasi Hapus", 
                    f"Apakah Anda yakin ingin menghapus data:\n\n"
                    f"NIM: {nim_to_delete}\n"
                    f"Nama: {nama_to_delete}\n\n"
                    f"Data yang dihapus tidak dapat dikembalikan!")
                
                if not confirm:
                    return
                
                # Cari index data berdasarkan NIM
                index_to_delete = -1
                for i, mhs in enumerate(self.manager.data_mahasiswa):
                    if mhs.nim == nim_to_delete:
                        index_to_delete = i
                        break
                
                if index_to_delete >= 0:
                    # Hapus data
                    self.manager.hapus_mahasiswa(index_to_delete)
                    messagebox.showinfo("Sukses", "✅ Data mahasiswa berhasil dihapus!")
                    self.tampilkan_form_hapus()  # Refresh form
                else:
                    messagebox.showerror("Error", "❌ Data tidak ditemukan!")
                    
            except Exception as e:
                messagebox.showerror("Error", f"❌ Terjadi kesalahan: {str(e)}")
        
        # Tombol hapus dan batal
        tk.Button(button_frame, text="🗑️ Hapus Data Terpilih", font=('Arial', 12, 'bold'), 
                 bg=self.colors['danger'], fg='white', width=25, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#c0392b',
                 command=hapus_data).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="↩️ Kembali", font=('Arial', 12), 
                 bg=self.colors['secondary'], fg='white', width=15, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#2c3e50',
                 command=self.tampilkan_data).pack(side=tk.LEFT, padx=10)
    
    def tampilkan_pencarian(self):
        """Fitur pencarian data"""
        self.clear_content_area()
        
        # Judul
        title_frame = tk.Frame(self.content_area, bg=self.colors['warning'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="🔍 PENCARIAN DATA MAHASISWA", 
                              font=('Arial', 16, 'bold'), bg=self.colors['warning'], fg='white', pady=10)
        title_label.pack()
        
        # Frame pencarian
        search_frame = tk.Frame(self.content_area, bg='white', relief=tk.GROOVE, bd=2)
        search_frame.pack(pady=10, padx=30)
        
        # Input pencarian
        tk.Label(search_frame, text="Kata Kunci Pencarian:", font=('Arial', 12, 'bold'), 
                bg='white', fg=self.colors['dark']).grid(row=0, column=0, sticky=tk.W, pady=15, padx=20)
        keyword_entry = tk.Entry(search_frame, font=('Arial', 12), width=35,
                                bg=self.colors['light'], relief=tk.SUNKEN, bd=1)
        keyword_entry.grid(row=0, column=1, pady=15, padx=20)
        
        # Pilihan atribut
        tk.Label(search_frame, text="Cari berdasarkan:", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=1, column=0, sticky=tk.W, pady=15, padx=20)
        attribute_var = tk.StringVar(value="nim")
        attribute_menu = ttk.Combobox(search_frame, textvariable=attribute_var, 
                                     values=["nim", "nama", "hobi"], 
                                     font=('Arial', 12), width=33, state="readonly")
        attribute_menu.grid(row=1, column=1, pady=15, padx=20)
        
        # Pilihan algoritma
        tk.Label(search_frame, text="Algoritma Pencarian:", font=('Arial', 12), 
                bg='white', fg=self.colors['dark']).grid(row=2, column=0, sticky=tk.W, pady=15, padx=20)
        algorithm_var = tk.StringVar(value="Linear Search")
        algorithm_menu = ttk.Combobox(search_frame, textvariable=algorithm_var, 
                                     values=["Linear Search", "Binary Search"], 
                                     font=('Arial', 12), width=33, state="readonly")
        algorithm_menu.grid(row=2, column=1, pady=15, padx=20)
        
        # Frame untuk hasil
        result_frame = tk.Frame(self.content_area, bg='white')
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=20)
        
        # Label untuk hasil
        self.result_label = tk.Label(result_frame, text="🔎 Hasil pencarian akan muncul di sini", 
                                    font=('Arial', 12), bg='white', fg=self.colors['secondary'])
        self.result_label.pack(pady=10)
        
        # Frame untuk tabel hasil
        self.table_frame = tk.Frame(result_frame, bg='white')
        self.table_frame.pack(fill=tk.BOTH, expand=True)
        
        def perform_search():
            """Fungsi untuk melakukan pencarian"""
            try:
                keyword = keyword_entry.get().strip()
                attribute = attribute_var.get()
                algorithm = algorithm_var.get()
                
                if not keyword:
                    raise ValueError("Masukkan kata kunci pencarian!")
                
                # Set strategi pencarian
                if algorithm == "Linear Search":
                    self.manager.search_strategy = LinearSearch()
                    algo_text = "Linear Search (O(n))"
                else:  # Binary Search
                    self.manager.search_strategy = BinarySearch()
                    algo_text = "Binary Search (O(log n))"
                
                # Lakukan pencarian
                results = self.manager.cari_mahasiswa(keyword, attribute)
                
                # Hapus konten tabel sebelumnya
                for widget in self.table_frame.winfo_children():
                    widget.destroy()
                
                if results:
                    self.result_label.config(
                        text=f"✅ Ditemukan {len(results)} hasil untuk '{keyword}' ({attribute}) - {algo_text}",
                        fg=self.colors['success']
                    )
                    
                    # Buat tabel untuk hasil
                    columns = ("No", "NIM", "Nama", "Hobi")
                    tree = ttk.Treeview(self.table_frame, columns=columns, show="headings", 
                                       height=min(10, len(results)))
                    
                    for col in columns:
                        tree.heading(col, text=col)
                        tree.column(col, width=150 if col != "Nama" else 250)
                    
                    for i, (idx, mhs) in enumerate(results, 1):
                        tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                        tree.insert("", tk.END, values=(i, mhs.nim, mhs.nama, mhs.hobi), tags=(tag,))
                    
                    tree.pack(fill=tk.BOTH, expand=True)
                else:
                    self.result_label.config(
                        text=f"❌ Tidak ditemukan hasil untuk '{keyword}' di {attribute}",
                        fg=self.colors['danger']
                    )
                    
            except ValueError as e:
                messagebox.showerror("Error Input", f"⚠️ {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ Terjadi kesalahan: {str(e)}")
        
        # Frame tombol
        button_frame = tk.Frame(self.content_area, bg='white')
        button_frame.pack(pady=10)
        
        # Tombol cari dan reset
        tk.Button(button_frame, text="🔍 Cari Data", font=('Arial', 12, 'bold'), 
                 bg=self.colors['warning'], fg='white', width=20, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#d68910',
                 command=perform_search).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="🔄 Reset", font=('Arial', 12), 
                 bg=self.colors['secondary'], fg='white', width=15, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#2c3e50',
                 command=self.tampilkan_pencarian).pack(side=tk.LEFT, padx=10)
    
    def tampilkan_pengurutan(self):
        """Fitur pengurutan data"""
        self.clear_content_area()
        
        # Judul
        title_frame = tk.Frame(self.content_area, bg=self.colors['purple'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="📈 PENGURUTAN DATA MAHASISWA", 
                              font=('Arial', 16, 'bold'), bg=self.colors['purple'], fg='white', pady=10)
        title_label.pack()
        
        # Frame pengurutan
        sort_frame = tk.Frame(self.content_area, bg='white', relief=tk.GROOVE, bd=2)
        sort_frame.pack(pady=10, padx=30)
        
        # Pilihan atribut
        tk.Label(sort_frame, text="Urutkan berdasarkan:", font=('Arial', 12, 'bold'), 
                bg='white', fg=self.colors['dark']).grid(row=0, column=0, sticky=tk.W, pady=15, padx=20)
        attribute_var = tk.StringVar(value="nim")
        attribute_menu = ttk.Combobox(sort_frame, textvariable=attribute_var, 
                                     values=["nim", "nama", "hobi"], 
                                     font=('Arial', 12), width=33, state="readonly")
        attribute_menu.grid(row=0, column=1, pady=15, padx=20)
        
        # Pilihan algoritma
        tk.Label(sort_frame, text="Algoritma Pengurutan:", font=('Arial', 12, 'bold'), 
                bg='white', fg=self.colors['dark']).grid(row=1, column=0, sticky=tk.W, pady=15, padx=20)
        algorithm_var = tk.StringVar(value="Bubble Sort")
        algorithm_menu = ttk.Combobox(sort_frame, textvariable=algorithm_var, 
                                     values=["Bubble Sort", "Selection Sort", "Insertion Sort"], 
                                     font=('Arial', 12), width=33, state="readonly")
        algorithm_menu.grid(row=1, column=1, pady=15, padx=20)
        
        # Frame untuk hasil
        result_frame = tk.Frame(self.content_area, bg='white')
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=20)
        
        # Label untuk hasil
        self.sort_result_label = tk.Label(result_frame, text="📊 Hasil pengurutan akan muncul di sini", 
                                         font=('Arial', 12), bg='white', fg=self.colors['secondary'])
        self.sort_result_label.pack(pady=10)
        
        # Frame untuk tabel hasil
        self.sort_table_frame = tk.Frame(result_frame, bg='white')
        self.sort_table_frame.pack(fill=tk.BOTH, expand=True)
        
        def perform_sort():
            """Fungsi untuk melakukan pengurutan"""
            try:
                attribute = attribute_var.get()
                algorithm = algorithm_var.get()
                
                # Set strategi pengurutan
                if algorithm == "Bubble Sort":
                    self.manager.sort_strategy = BubbleSort()
                    algo_text = "Bubble Sort (O(n²))"
                elif algorithm == "Selection Sort":
                    self.manager.sort_strategy = SelectionSort()
                    algo_text = "Selection Sort (O(n²))"
                else:  # Insertion Sort
                    self.manager.sort_strategy = InsertionSort()
                    algo_text = "Insertion Sort (O(n²))"
                
                # Lakukan pengurutan
                sorted_data = self.manager.urutkan_mahasiswa(attribute)
                
                # Hapus konten tabel sebelumnya
                for widget in self.sort_table_frame.winfo_children():
                    widget.destroy()
                
                if sorted_data:
                    self.sort_result_label.config(
                        text=f"✅ Data berhasil diurutkan berdasarkan {attribute} menggunakan {algo_text}",
                        fg=self.colors['success']
                    )
                    
                    # Buat tabel untuk hasil
                    columns = ("No", "NIM", "Nama", "Hobi")
                    tree = ttk.Treeview(self.sort_table_frame, columns=columns, show="headings", height=15)
                    
                    for col in columns:
                        tree.heading(col, text=col)
                        tree.column(col, width=150 if col != "Nama" else 250)
                    
                    for i, mhs in enumerate(sorted_data, 1):
                        tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                        tree.insert("", tk.END, values=(i, mhs.nim, mhs.nama, mhs.hobi), tags=(tag,))
                    
                    tree.pack(fill=tk.BOTH, expand=True)
                    
            except Exception as e:
                messagebox.showerror("Error", f"❌ Terjadi kesalahan: {str(e)}")
        
        # Frame tombol
        button_frame = tk.Frame(self.content_area, bg='white')
        button_frame.pack(pady=10)
        
        # Tombol urutkan dan reset
        tk.Button(button_frame, text="📈 Urutkan Data", font=('Arial', 12, 'bold'), 
                 bg=self.colors['purple'], fg='white', width=20, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#8e44ad',
                 command=perform_sort).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="↩️ Kembali ke Data Asli", font=('Arial', 12), 
                 bg=self.colors['secondary'], fg='white', width=20, height=2,
                 relief=tk.RAISED, bd=2, activebackground='#2c3e50',
                 command=self.tampilkan_pengurutan).pack(side=tk.LEFT, padx=10)
    
    def simpan_ke_file(self):
        """Menyimpan data ke file eksternal"""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")],
                initialfile=f"data_mahasiswa_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
            
            if file_path:
                # Simpan data ke file yang dipilih
                data_to_save = [mhs.to_dict() for mhs in self.manager.data_mahasiswa]
                with open(file_path, 'w', encoding='utf-8') as file:
                    json.dump(data_to_save, file, indent=4, ensure_ascii=False)
                
                messagebox.showinfo("Sukses", f"✅ Data berhasil disimpan ke:\n{file_path}\n\n"
                                            f"Jumlah data: {len(data_to_save)} mahasiswa")
                
        except Exception as e:
            messagebox.showerror("Error", f"❌ Gagal menyimpan data: {str(e)}")
    
    def muat_dari_file(self):
        """Memuat data dari file eksternal"""
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
            )
            
            if file_path:
                # Muat data dari file
                with open(file_path, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                
                # Konfirmasi sebelum mengganti data
                confirm = messagebox.askyesno("Konfirmasi", 
                    f"Memuat data dari file akan mengganti {len(self.manager.data_mahasiswa)} data saat ini "
                    f"dengan {len(data)} data baru.\n\n"
                    f"Lanjutkan?")
                
                if confirm:
                    self.manager.data_mahasiswa = [Mahasiswa.from_dict(item) for item in data]
                    self.manager.simpan_data()  # Simpan ke file default
                    messagebox.showinfo("Sukses", f"✅ Data berhasil dimuat dari:\n{file_path}\n\n"
                                                f"Jumlah data: {len(data)} mahasiswa")
                    self.tampilkan_data()  # Refresh tampilan
                    
        except json.JSONDecodeError:
            messagebox.showerror("Error", "❌ File tidak valid! Pastikan file berformat JSON yang benar.")
        except Exception as e:
            messagebox.showerror("Error", f"❌ Gagal memuat data: {str(e)}")

# ==============================
# FUNGSI UTAMA
# ==============================
def main():
    root = tk.Tk()
    app = AplikasiManajemenMahasiswa(root)
    
    # Tambahkan informasi tentang kompleksitas waktu
    info_text = """
    ============================================
    SISTEM MANAJEMEN DATA MAHASISWA
    ============================================
    Developer: Jandri Hartat Gea
    NIM: 241012402295
    
    ESTIMASI TIME COMPLEXITY:
    -------------------------
    1. Tambah Data: O(1)
    2. Edit Data: O(1)
    3. Hapus Data: O(n)
    4. Linear Search: O(n)
    5. Binary Search: O(log n)
    6. Bubble Sort: O(n²)
    7. Selection Sort: O(n²)
    8. Insertion Sort: O(n²)
    9. Simpan/Muat File: O(n)
    ============================================
    """
    
    print(info_text)
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()