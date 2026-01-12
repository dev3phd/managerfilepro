import os, shutil, json, sqlite3, sys, tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import subprocess

# --- TEMA HACKER SOFT (Nyaman di Mata) ---
COLOR_BG      = "#121212"       # Hitam Soft
COLOR_FG      = "#50fa7b"       # Hijau Neon Lembut
COLOR_ACCENT  = "#f8f8f2"       # Putih Tulang
COLOR_SELECT  = "#282a36"       # Abu Gelap (Selection)
COLOR_WARN    = "#ff5555"       # Merah Soft
FONT_MAIN     = ("Consolas", 10)
FONT_BOLD     = ("Consolas", 10, "bold")
FONT_HEADER   = ("Consolas", 14, "bold")

# --- KONSTANTA VISUAL ---
ICON_FOLDER = "[DIR] "
ICON_OPEN   = "[OPEN]"
ICON_FILE   = "[FILE]"
CHECKED     = "[x]"   
UNCHECKED   = "[ ]"   
PREFIX_LEN  = 4 

class YunzhiTreeManager:
    def __init__(self, root):
        self.root = root
        self.root.title("YUNZHI_TERMINAL_MANAGER_V3.1 (Smart Unnester)")
        self.root.geometry("1300x950")
        self.root.configure(bg=COLOR_BG)
        
        # --- DETEKSI LOKASI UNTUK EXE ---
        # Jika dijalankan sebagai EXE (frozen), gunakan lokasi file EXE
        # Jika script biasa, gunakan lokasi script
        if getattr(sys, 'frozen', False):
            self.curr_dir = os.path.dirname(sys.executable)
        else:
            self.curr_dir = os.path.dirname(os.path.abspath(__file__))

        self.db_path = os.path.join(self.curr_dir, "history_tree.db")
        self.trash_dir = os.path.join(self.curr_dir, "_Yunzhi_Trash") 
        
        if not os.path.exists(self.trash_dir):
            os.makedirs(self.trash_dir)
        
        # Variabel
        self.source_path = tk.StringVar()
        self.dest_path = tk.StringVar()
        self.search_var = tk.StringVar()
        self.cleaner_target_path = tk.StringVar()
        self.flat_target_path = tk.StringVar()
        self.flat_filter_vars = {} 
        self.flat_custom_var = tk.StringVar()
        
        # Data
        self.tree_map = {}      
        self.checked_ids = set() 
        
        self.setup_style()
        self.setup_db()
        self.load_config()
        self.create_ui()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Treeview", 
                        background=COLOR_BG, foreground=COLOR_FG, 
                        fieldbackground=COLOR_BG, font=FONT_MAIN, 
                        borderwidth=0, rowheight=25)
        style.map("Treeview", 
                  background=[('selected', COLOR_SELECT)], 
                  foreground=[('selected', COLOR_ACCENT)])
        
        style.configure("Treeview.Heading", 
                        background="#1e1e1e", foreground=COLOR_FG, 
                        font=FONT_BOLD, relief="flat", padding=10)
        style.map("Treeview.Heading", background=[('active', "#2e2e2e")])
        
        style.configure("TNotebook", background=COLOR_BG, borderwidth=0)
        style.configure("TNotebook.Tab", 
                        background="#1e1e1e", foreground="#6272a4", 
                        padding=[15, 10], font=FONT_BOLD)
        style.map("TNotebook.Tab", 
                  background=[("selected", COLOR_BG)], 
                  foreground=[("selected", COLOR_FG)])
        
        style.configure("Vertical.TScrollbar", troughcolor=COLOR_BG, background="#44475a", borderwidth=0, arrowcolor=COLOR_FG)
        style.configure("Horizontal.TScrollbar", troughcolor=COLOR_BG, background="#44475a", borderwidth=0, arrowcolor=COLOR_FG)

    def setup_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS history 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                             filename TEXT, old_path TEXT, new_path TEXT, 
                             status TEXT, timestamp TEXT)''')

    def load_config(self):
        config_path = os.path.join(self.curr_dir, 'config.json')
        if os.path.exists(config_path):
            with open(config_path, 'r') as f: self.config = json.load(f)
        else:
            self.config = {}
            self.config["Empty_Ignore"] = ["Thumbs.db", "desktop.ini", ".DS_Store"]

    def create_ui(self):
        # HEADER
        header = tk.Frame(self.root, bg=COLOR_BG)
        header.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(header, text="> SYSTEM_READY... [USER: YUNZHI]", fg="#6272a4", bg=COLOR_BG, font=("Consolas", 9)).pack(anchor="w")
        tk.Label(header, text="COMMAND_CENTER :: ULTIMATE_FILE_MANAGER", fg=COLOR_FG, bg=COLOR_BG, font=FONT_HEADER).pack(anchor="w", pady=(0,5))
        tk.Frame(header, height=2, bg="#44475a").pack(fill=tk.X, pady=5)

        # TABS
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0,15))

        self.tab_tree = tk.Frame(self.notebook, bg=COLOR_BG)
        self.notebook.add(self.tab_tree, text="[1] SORTIR_TREE")
        
        self.tab_history = tk.Frame(self.notebook, bg=COLOR_BG)
        self.notebook.add(self.tab_history, text="[2] LOG_HISTORY")
        
        self.tab_clean = tk.Frame(self.notebook, bg=COLOR_BG)
        self.notebook.add(self.tab_clean, text="[3] CLEANER_BOT")

        # TAB BARU UNTUK FITUR BARU
        self.tab_flat = tk.Frame(self.notebook, bg=COLOR_BG)
        self.notebook.add(self.tab_flat, text="[4] UNNEST_TOOL (BONGKAR)")

        self.setup_tab_tree()
        self.setup_tab_history()
        self.setup_tab_cleaner()
        self.setup_tab_flattener() # Setup Tab Baru

    # --- HELPERS UI ---
    def create_hacker_btn(self, parent, text, cmd, color=COLOR_FG, width=None):
        f = tk.Frame(parent, bg=color, padx=1, pady=1)
        btn = tk.Button(f, text=text, command=cmd, 
                        bg="#1e1e1e", fg=color, 
                        activebackground=color, activeforeground="#1e1e1e",
                        font=FONT_BOLD, relief="flat", bd=0, width=width, cursor="hand2")
        btn.pack(fill=tk.BOTH, expand=True)
        return f

    def create_hacker_entry(self, parent, var):
        return tk.Entry(parent, textvariable=var, bg="#282a36", fg=COLOR_ACCENT, insertbackground=COLOR_FG, font=FONT_MAIN, relief="flat", bd=5)

    # ==========================================
    # ALAT 1: SORTIR TREE
    # ==========================================
    def setup_tab_tree(self):
        left_panel = tk.Frame(self.tab_tree, bg=COLOR_BG, width=380)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=15, pady=15)
        left_panel.pack_propagate(False)

        tk.Label(left_panel, text=">> CONFIGURATION", font=FONT_BOLD, fg=COLOR_ACCENT, bg=COLOR_BG).pack(anchor="w", pady=(0,10))

        tk.Label(left_panel, text="SOURCE_DIR:", font=FONT_MAIN, fg="#bd93f9", bg=COLOR_BG).pack(anchor="w")
        self.create_hacker_entry(left_panel, self.source_path).pack(fill=tk.X, pady=5)
        self.create_hacker_btn(left_panel, "BROWSE_INPUT", self.browse_source, color="#bd93f9").pack(fill=tk.X, pady=5)

        tk.Label(left_panel, text="TARGET_DIR:", font=FONT_MAIN, fg="#8be9fd", bg=COLOR_BG).pack(anchor="w", pady=(15,0))
        self.create_hacker_entry(left_panel, self.dest_path).pack(fill=tk.X, pady=5)
        self.create_hacker_btn(left_panel, "BROWSE_OUTPUT", self.browse_dest, color="#8be9fd").pack(fill=tk.X, pady=5)

        tk.Frame(left_panel, bg="#44475a", height=1).pack(fill=tk.X, pady=25)

        tk.Label(left_panel, text=">> EXECUTION", font=FONT_BOLD, fg=COLOR_ACCENT, bg=COLOR_BG).pack(anchor="w", pady=(0,10))
        self.create_hacker_btn(left_panel, "1. SCAN_SYSTEM", self.scan_tree).pack(fill=tk.X, pady=5)
        self.create_hacker_btn(left_panel, "2. EXECUTE_SORT", self.run_sortir, color="#f1fa8c").pack(fill=tk.X, pady=5)

        info_txt = "\n[SHORTCUTS]\nSPACE : Check/Uncheck Item\nRIGHT : Expand Folder\nLEFT  : Collapse Folder"
        tk.Label(left_panel, text=info_txt, font=("Consolas", 9), fg="#6272a4", bg=COLOR_BG, justify=tk.LEFT).pack(side=tk.BOTTOM, anchor="w")

        right_panel = tk.Frame(self.tab_tree, bg=COLOR_BG)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=15, pady=15)

        search_frm = tk.Frame(right_panel, bg=COLOR_BG)
        search_frm.pack(fill=tk.X, pady=(0,10))
        tk.Label(search_frm, text="SEARCH: ", fg=COLOR_FG, bg=COLOR_BG, font=FONT_MAIN).pack(side=tk.LEFT)
        self.create_hacker_entry(search_frm, self.search_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.create_hacker_btn(search_frm, "FIND", self.perform_search).pack(side=tk.LEFT)
        self.create_hacker_btn(search_frm, "CLR", self.reset_search, color="#6272a4").pack(side=tk.LEFT, padx=5)

        toolbar = tk.Frame(right_panel, bg=COLOR_BG)
        toolbar.pack(fill=tk.X, pady=(0,5))
        self.create_hacker_btn(toolbar, "[x] ALL", lambda: self.global_selection(True)).pack(side=tk.LEFT, padx=(0,5))
        self.create_hacker_btn(toolbar, "[ ] NONE", lambda: self.global_selection(False)).pack(side=tk.LEFT)

        tree_frame = tk.Frame(right_panel, bg=COLOR_BG, highlightbackground="#44475a", highlightthickness=1)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tree_frame, columns=("Type", "Size"), selectmode="browse")
        ysb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        xsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=ysb.set, xscroll=xsb.set)
        
        self.tree.heading("#0", text="ROOT_DIRECTORY", anchor="w")
        self.tree.heading("Type", text="TYPE"); self.tree.heading("Size", text="SIZE")
        self.tree.column("#0", width=500); self.tree.column("Type", width=100, anchor="center"); self.tree.column("Size", width=100, anchor="e")

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ysb.pack(side=tk.RIGHT, fill=tk.Y); xsb.pack(side=tk.BOTTOM, fill=tk.X)

        self.tree.bind("<Button-1>", self.on_click)          
        self.tree.bind("<space>", self.on_space_key)         
        self.tree.bind("<Right>", self.on_right_key)         
        self.tree.bind("<Left>", self.on_left_key)           

    # ==========================================
    # ALAT 2: LOG HISTORY
    # ==========================================
    def setup_tab_history(self):
        ctrl_frame = tk.Frame(self.tab_history, bg=COLOR_BG)
        ctrl_frame.pack(fill=tk.X, padx=15, pady=15)

        self.create_hacker_btn(ctrl_frame, "[x] ALL", lambda: self.history_global_selection(True)).pack(side=tk.LEFT, padx=(0,5))
        self.create_hacker_btn(ctrl_frame, "[ ] NONE", lambda: self.history_global_selection(False)).pack(side=tk.LEFT)
        
        self.create_hacker_btn(ctrl_frame, "UNDO_SELECTED", self.undo_history, color=COLOR_WARN).pack(side=tk.LEFT, padx=20)
        self.create_hacker_btn(ctrl_frame, "RESTORE_ALL_DATABASE", self.restore_all_history, color="#ffb86c").pack(side=tk.LEFT)
        self.create_hacker_btn(ctrl_frame, "REFRESH_LOG", self.refresh_history, color=COLOR_ACCENT).pack(side=tk.RIGHT)

        tree_frame = tk.Frame(self.tab_history, bg=COLOR_BG, highlightbackground="#44475a", highlightthickness=1)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0,15))

        self.tree_hist = ttk.Treeview(tree_frame, columns=("Check", "ID", "File", "Asal", "Tujuan", "Waktu"), show="headings", selectmode="extended")
        
        self.tree_hist.heading("Check", text="SEL"); self.tree_hist.column("Check", width=40, anchor="center")
        self.tree_hist.heading("ID", text="ID"); self.tree_hist.column("ID", width=40)
        self.tree_hist.heading("File", text="FILENAME"); self.tree_hist.column("File", width=200)
        self.tree_hist.heading("Asal", text="ORIGIN_PATH"); self.tree_hist.column("Asal", width=300)
        self.tree_hist.heading("Tujuan", text="CURRENT_PATH"); self.tree_hist.column("Tujuan", width=300)
        self.tree_hist.heading("Waktu", text="TIMESTAMP"); self.tree_hist.column("Waktu", width=150)
        
        ysb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_hist.yview)
        self.tree_hist.configure(yscroll=ysb.set)
        
        self.tree_hist.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ysb.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_hist.bind("<Button-1>", self.on_history_click)
        self.refresh_history()

    # ==========================================
    # ALAT 3: CLEANER BOT
    # ==========================================
    def setup_tab_cleaner(self):
        paned = tk.PanedWindow(self.tab_clean, orient=tk.VERTICAL, bg=COLOR_BG, sashwidth=4, sashrelief="flat")
        paned.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # -- ATAS: SCANNER --
        top_frame = tk.Frame(paned, bg=COLOR_BG)
        paned.add(top_frame, minsize=400)

        in_frm = tk.Frame(top_frame, bg=COLOR_BG)
        in_frm.pack(fill=tk.X, pady=(0,10))
        tk.Label(in_frm, text="TARGET_CLEAN_DIR:", fg=COLOR_FG, bg=COLOR_BG, font=FONT_MAIN).pack(anchor="w")
        self.create_hacker_entry(in_frm, self.cleaner_target_path).pack(fill=tk.X, pady=2)
        self.create_hacker_btn(in_frm, "SET_TARGET", self.browse_cleaner_target, color="#8be9fd").pack(fill=tk.X)

        btn_frm = tk.Frame(top_frame, bg=COLOR_BG)
        btn_frm.pack(fill=tk.X, pady=15)
        self.create_hacker_btn(btn_frm, "INITIATE_SCAN", self.scan_empty_folders).pack(side=tk.LEFT)
        self.create_hacker_btn(btn_frm, "FORCE_DELETE (PERMANENT)", lambda: self.delete_empty_folders(True), color=COLOR_WARN).pack(side=tk.RIGHT)
        self.create_hacker_btn(btn_frm, "MOVE_TO_TRASH (SAFE)", lambda: self.delete_empty_folders(False), color="#ffb86c").pack(side=tk.RIGHT, padx=10)

        sel_frm = tk.Frame(top_frame, bg=COLOR_BG)
        sel_frm.pack(fill=tk.X)
        self.create_hacker_btn(sel_frm, "[x]", lambda: self.cleaner_global_selection(True), width=5).pack(side=tk.LEFT, padx=(0,5))
        self.create_hacker_btn(sel_frm, "[ ]", lambda: self.cleaner_global_selection(False), width=5).pack(side=tk.LEFT)

        t_frame = tk.Frame(top_frame, bg=COLOR_BG, highlightbackground="#44475a", highlightthickness=1)
        t_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.tree_clean = ttk.Treeview(t_frame, columns=("Check", "Path"), show="headings")
        self.tree_clean.heading("Check", text="SEL"); self.tree_clean.column("Check", width=50, anchor="center")
        self.tree_clean.heading("Path", text="EMPTY_DIRECTORY_DETECTED"); self.tree_clean.column("Path", width=800)
        
        self.tree_clean.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ysb = ttk.Scrollbar(t_frame, orient="vertical", command=self.tree_clean.yview)
        self.tree_clean.configure(yscroll=ysb.set)
        ysb.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_clean.bind("<Button-1>", self.on_cleaner_click)

        # -- BAWAH: TRASH LOG --
        bot_frame = tk.Frame(paned, bg=COLOR_BG)
        paned.add(bot_frame, minsize=250)
        
        tk.Label(bot_frame, text=">> TRASH_BIN_LOGS (SAFE RESTORE)", fg=COLOR_ACCENT, bg=COLOR_BG, font=FONT_BOLD).pack(anchor="w", pady=(10,5))
        
        ctrl_bot = tk.Frame(bot_frame, bg=COLOR_BG)
        ctrl_bot.pack(fill=tk.X, pady=5)
        self.create_hacker_btn(ctrl_bot, "[x]", lambda: self.cleaner_hist_selection(True), width=5).pack(side=tk.LEFT, padx=(0,5))
        self.create_hacker_btn(ctrl_bot, "[ ]", lambda: self.cleaner_hist_selection(False), width=5).pack(side=tk.LEFT)
        self.create_hacker_btn(ctrl_bot, "RESTORE_SELECTED", self.undo_cleaner_history, color=COLOR_WARN).pack(side=tk.LEFT, padx=10)
        self.create_hacker_btn(ctrl_bot, "RESTORE_ALL_TRASH", self.restore_all_cleaner, color="#ffb86c").pack(side=tk.LEFT)
        self.create_hacker_btn(ctrl_bot, "OPEN_TRASH_DIR", self.open_trash_folder, color="#6272a4").pack(side=tk.RIGHT)

        t_frame2 = tk.Frame(bot_frame, bg=COLOR_BG, highlightbackground="#44475a", highlightthickness=1)
        t_frame2.pack(fill=tk.BOTH, expand=True)

        self.tree_clean_hist = ttk.Treeview(t_frame2, columns=("ID", "Folder", "Asal", "TrashLoc", "Waktu"), show="headings", selectmode="extended")
        self.tree_clean_hist.heading("ID", text="ID"); self.tree_clean_hist.column("ID", width=40)
        self.tree_clean_hist.heading("Folder", text="DIR_NAME"); self.tree_clean_hist.column("Folder", width=150)
        self.tree_clean_hist.heading("Asal", text="ORIGINAL_PATH"); self.tree_clean_hist.column("Asal", width=350)
        self.tree_clean_hist.heading("TrashLoc", text="STATUS"); self.tree_clean_hist.column("TrashLoc", width=150)
        self.tree_clean_hist.heading("Waktu", text="TIME"); self.tree_clean_hist.column("Waktu", width=120)
        
        self.tree_clean_hist.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ysb2 = ttk.Scrollbar(t_frame2, orient="vertical", command=self.tree_clean_hist.yview)
        self.tree_clean_hist.configure(yscroll=ysb2.set)
        ysb2.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_cleaner_history()

    # ==========================================
    # ALAT 4: UNNEST / FLATTENER (FITUR BARU)
    # ==========================================
    def setup_tab_flattener(self):
        paned = tk.PanedWindow(self.tab_flat, orient=tk.VERTICAL, bg=COLOR_BG, sashwidth=4, sashrelief="flat")
        paned.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # -- ATAS: KONTROL --
        top_frame = tk.Frame(paned, bg=COLOR_BG)
        paned.add(top_frame, minsize=200)

        # Header
        tk.Label(top_frame, text=">> FOLDER_UNNESTER (PENGURAI FOLDER)", font=FONT_BOLD, fg=COLOR_FG, bg=COLOR_BG).pack(anchor="w")
        tk.Label(top_frame, text="Info: Mengeluarkan file dari dalam sub-folder ke folder utama.", 
                 font=("Consolas", 9), fg="#6272a4", bg=COLOR_BG).pack(anchor="w", pady=(0,5))

        # Input Path
        in_frm = tk.Frame(top_frame, bg=COLOR_BG)
        in_frm.pack(fill=tk.X)
        tk.Label(in_frm, text="TARGET_FOLDER:", fg=COLOR_FG, bg=COLOR_BG, font=FONT_MAIN).pack(side=tk.LEFT)
        self.create_hacker_entry(in_frm, self.flat_target_path).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.create_hacker_btn(in_frm, "BROWSE...", self.browse_flat_target, width=10).pack(side=tk.LEFT)

        # -- FILTER SECTION --
        filter_frame = tk.LabelFrame(top_frame, text="FILTER TIPE FILE (YANG AKAN DIKELUARKAN)", bg=COLOR_BG, fg=COLOR_FG, font=("Consolas", 9, "bold"))
        filter_frame.pack(fill=tk.X, padx=5, pady=10)
        
        # Toolbar Filter (Select All / Input Manual)
        tool_filter = tk.Frame(filter_frame, bg=COLOR_BG)
        tool_filter.pack(fill=tk.X, padx=5, pady=2)
        
        # Tombol Toggle All
        self.create_hacker_btn(tool_filter, "[x] PILIH SEMUA / BATAL", self.toggle_all_filters, width=20, color=COLOR_ACCENT).pack(side=tk.LEFT)
        
        # Dropdown / Textbox Khusus
        tk.Label(tool_filter, text="  |  TIPE KHUSUS:", fg=COLOR_ACCENT, bg=COLOR_BG, font=FONT_MAIN).pack(side=tk.LEFT)
        
        # Kumpulkan semua ekstensi untuk autocomplete
        all_exts = []
        for v in self.config.values():
            if isinstance(v, list): all_exts.extend(v)
        all_exts = sorted(list(set(all_exts)))
        
        self.combo_ext = ttk.Combobox(tool_filter, textvariable=self.flat_custom_var, values=all_exts, width=15)
        self.combo_ext.pack(side=tk.LEFT, padx=5)
        tk.Label(tool_filter, text="(Cth: .docx, ppt, word)", fg="#777", bg=COLOR_BG, font=("Consolas", 8)).pack(side=tk.LEFT)

        # Checkbox Container
        chk_container = tk.Frame(filter_frame, bg=COLOR_BG)
        chk_container.pack(fill=tk.X, padx=5, pady=5)
        
        row = 0
        col = 0
        self.flat_filter_vars = {}
        
        for cat in self.config:
            if cat.startswith("__") or cat.startswith("App_") or cat.startswith("Empty_"): continue
            
            var = tk.BooleanVar(value=True) # Default checked
            self.flat_filter_vars[cat] = var
            
            cb = tk.Checkbutton(chk_container, text=cat, variable=var, 
                                bg=COLOR_BG, fg=COLOR_ACCENT, selectcolor="#333333", 
                                activebackground=COLOR_BG, activeforeground=COLOR_FG,
                                font=("Consolas", 8))
            cb.grid(row=row, column=col, sticky="w", padx=10, pady=2)
            
            col += 1
            if col > 3: # 4 columns
                col = 0
                row += 1

        # Main Actions
        act_frm = tk.Frame(top_frame, bg=COLOR_BG)
        act_frm.pack(fill=tk.X, pady=10)
        self.create_hacker_btn(act_frm, "1. SCAN_SUBFOLDERS (FILTERED)", self.scan_flatten_target, color="#8be9fd").pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,5))
        self.create_hacker_btn(act_frm, "2. EXECUTE_FLATTEN (MOVE TO ROOT)", self.run_flatten_execution, color="#f1fa8c").pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Undo Redo
        ur_frm = tk.Frame(top_frame, bg=COLOR_BG)
        ur_frm.pack(fill=tk.X)
        self.create_hacker_btn(ur_frm, "<< UNDO_FLATTEN (PUT BACK)", self.undo_flatten_logic, color=COLOR_WARN).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,5))
        self.create_hacker_btn(ur_frm, "REDO_FLATTEN (PULL OUT) >>", self.redo_flatten_logic, color="#ff79c6").pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # -- BAWAH: TREE VIEW (SELECT FILES) --
        bot_frame = tk.Frame(paned, bg=COLOR_BG)
        paned.add(bot_frame, minsize=400)

        # Toolbar
        tool_frm = tk.Frame(bot_frame, bg=COLOR_BG)
        tool_frm.pack(fill=tk.X, pady=(10,5))
        self.create_hacker_btn(tool_frm, "[x] ALL", lambda: self.flat_global_selection(True)).pack(side=tk.LEFT, padx=(0,5))
        self.create_hacker_btn(tool_frm, "[ ] NONE", lambda: self.flat_global_selection(False)).pack(side=tk.LEFT)
        tk.Label(tool_frm, text="FILES DETECTED IN SUBFOLDERS:", fg=COLOR_ACCENT, bg=COLOR_BG, font=FONT_BOLD).pack(side=tk.RIGHT)

        # Treeview
        tree_frame = tk.Frame(bot_frame, bg=COLOR_BG, highlightbackground="#44475a", highlightthickness=1)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree_flat = ttk.Treeview(tree_frame, columns=("Check", "Path", "Status"), show="headings", selectmode="extended")
        self.tree_flat.heading("Check", text="SEL"); self.tree_flat.column("Check", width=50, anchor="center")
        self.tree_flat.heading("Path", text="FILE_PATH_IN_SUBFOLDER"); self.tree_flat.column("Path", width=600)
        self.tree_flat.heading("Status", text="STATUS"); self.tree_flat.column("Status", width=150)

        ysb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_flat.yview)
        self.tree_flat.configure(yscroll=ysb.set)
        
        self.tree_flat.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ysb.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_flat.bind("<Button-1>", self.on_flat_click)
        self.tree_flat.bind("<space>", self.on_flat_space)

    # --- LOGIKA ALAT 4: FLATTENER ---
    def browse_flat_target(self):
        p = filedialog.askdirectory(); 
        if p: self.flat_target_path.set(p)

    def toggle_all_filters(self):
        if not self.flat_filter_vars: return
        first_val = list(self.flat_filter_vars.values())[0].get()
        new_val = not first_val
        for var in self.flat_filter_vars.values():
            var.set(new_val)

    def scan_flatten_target(self):
        src = self.flat_target_path.get()
        if not src or not os.path.exists(src): return
        
        for i in self.tree_flat.get_children(): self.tree_flat.delete(i)
        
        # 1. Build allowed extensions set from Checkboxes
        allowed_exts = set()
        for cat, var in self.flat_filter_vars.items():
            if var.get():
                allowed_exts.update(self.config.get(cat, []))
        
        # 2. Add Custom Input Extensions (Typo Correction & Aliases)
        custom_input = self.flat_custom_var.get().lower().strip()
        if custom_input:
            # Simple Aliases
            if "word" in custom_input: custom_input += ",.doc,.docx,.rtf"
            if "excel" in custom_input: custom_input += ",.xls,.xlsx,.csv"
            if "ppt" in custom_input: custom_input += ",.ppt,.pptx"
            if "video" in custom_input: custom_input += ",.mp4,.mkv,.avi"
            if "image" in custom_input or "foto" in custom_input: custom_input += ",.jpg,.jpeg,.png"
            
            parts = [x.strip() for x in custom_input.replace(" ", ",").split(",")]
            for p in parts:
                if not p: continue
                if not p.startswith("."): p = "." + p # Auto-fix missing dot
                allowed_exts.add(p)
        
        # Scan semua file di subfolder (bukan di root)
        for root, dirs, files in os.walk(src):
            if root == src: continue 
            
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                # Check filter
                if ext in allowed_exts:
                    full_path = os.path.join(root, f)
                    self.tree_flat.insert("", "end", values=(UNCHECKED, full_path, "DETECTED"))

    def run_flatten_execution(self):
        src = self.flat_target_path.get()
        items = [self.tree_flat.item(i, "values") for i in self.tree_flat.get_children() if self.tree_flat.item(i, "values")[0] == CHECKED]
        
        if not items: return
        if not messagebox.askyesno("CONFIRM", f"MOVE {len(items)} FILES TO ROOT FOLDER?"): return
        
        cnt = 0
        for val in items:
            old_path = val[1]
            if not os.path.exists(old_path): continue
            
            file_name = os.path.basename(old_path)
            new_path = self.get_unique_path(src, file_name) # Pindah ke Root
            
            try:
                shutil.move(old_path, new_path)
                # Gunakan status khusus untuk fitur ini
                self.log_history(file_name, old_path, new_path, "FLATTEN_MOVE")
                cnt += 1
            except Exception as e: print(e)
            
        self.scan_flatten_target()
        self.refresh_flatten_history() # Not used in UI but updates DB
        messagebox.showinfo("SUCCESS", f"{cnt} FILES FLATTENED.")

    def undo_flatten_logic(self):
        # Cari file dengan status FLATTEN_MOVE di DB
        if not messagebox.askyesno("UNDO", "RESTORE FILES BACK TO SUBFOLDERS? (Based on History)"): return
        
        with sqlite3.connect(self.db_path) as conn:
            # Cari history FLATTEN_MOVE yang file tujuannya (di root) masih ada
            cur = conn.execute("SELECT id, old_path, new_path FROM history WHERE status='FLATTEN_MOVE'")
            rows = cur.fetchall()
            
            cnt = 0
            for r in rows:
                db_id, old, new = r[0], r[1], r[2]
                if os.path.exists(new):
                    # Cek folder asal
                    d = os.path.dirname(old)
                    if not os.path.exists(d): os.makedirs(d)
                    try:
                        shutil.move(new, old)
                        # Ubah status jadi FLATTEN_UNDONE agar bisa Redo
                        conn.execute("UPDATE history SET status='FLATTEN_UNDONE' WHERE id=?", (db_id,))
                        cnt += 1
                    except: pass
            conn.commit()
        
        self.scan_flatten_target()
        messagebox.showinfo("UNDO", f"{cnt} FILES RESTORED TO SUBFOLDERS.")

    def redo_flatten_logic(self):
        if not messagebox.askyesno("REDO", "RE-FLATTEN FILES? (Undo the Undo)"): return
        
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute("SELECT id, old_path, new_path FROM history WHERE status='FLATTEN_UNDONE'")
            rows = cur.fetchall()
            
            cnt = 0
            for r in rows:
                db_id, old, new = r[0], r[1], r[2]
                if os.path.exists(old):
                    try:
                        shutil.move(old, new)
                        conn.execute("UPDATE history SET status='FLATTEN_MOVE' WHERE id=?", (db_id,))
                        cnt += 1
                    except: pass
            conn.commit()
            
        self.scan_flatten_target()
        messagebox.showinfo("REDO", f"{cnt} FILES RE-FLATTENED.")

    def flat_global_selection(self, val):
        mk = CHECKED if val else UNCHECKED
        for i in self.tree_flat.get_children():
            v = self.tree_flat.item(i, "values")
            self.tree_flat.item(i, values=(mk, v[1], v[2]))

    def on_flat_click(self, event):
        iid = self.tree_flat.identify_row(event.y)
        if iid: self.toggle_flat_check(iid)
    
    def on_flat_space(self, event):
        iid = self.tree_flat.focus()
        if iid: self.toggle_flat_check(iid)
    
    def toggle_flat_check(self, iid):
        curr = self.tree_flat.item(iid, "values")
        nk = CHECKED if curr[0] == UNCHECKED else UNCHECKED
        self.tree_flat.item(iid, values=(nk, curr[1], curr[2]))
        
    def refresh_flatten_history(self):
        pass # Logic shared with main history DB

    # --- FUNCTIONAL LOGIC (UPDATED WITH PRO FOLDER NAMES) ---
    def browse_source(self):
        p = filedialog.askdirectory(); 
        if p: self.source_path.set(p)
    def browse_dest(self):
        p = filedialog.askdirectory(); 
        if p: self.dest_path.set(p)
    def browse_cleaner_target(self):
        p = filedialog.askdirectory(); 
        if p: self.cleaner_target_path.set(p)

    def scan_tree(self):
        path = self.source_path.get()
        if not path or not os.path.exists(path): return
        self.tree.delete(*self.tree.get_children()); self.tree_map.clear(); self.checked_ids.clear()
        self.root.update()
        root_node = self.tree.insert("", "end", text=f"{UNCHECKED} {path}", open=True, values=("ROOT", ""))
        self.tree_map[root_node] = path
        self.populate_node(path, root_node)

    def populate_node(self, parent_path, parent_node_id):
        try:
            items = os.listdir(parent_path)
            items.sort(key=lambda x: (not os.path.isdir(os.path.join(parent_path, x)), x.lower()))
            for item in items:
                full_path = os.path.join(parent_path, item)
                if os.path.isdir(full_path):
                    node = self.tree.insert(parent_node_id, "end", text=f"{UNCHECKED} {ICON_FOLDER} {item}", values=("DIR", ""), open=False)
                    self.tree_map[node] = full_path
                    self.populate_node(full_path, node)
                else:
                    try: size = f"{os.path.getsize(full_path)/1024:.1f} KB"
                    except: size = "?"
                    node = self.tree.insert(parent_node_id, "end", text=f"{UNCHECKED} {ICON_FILE} {item}", values=("FILE", size))
                    self.tree_map[node] = full_path
        except: pass

    # --- CHECKBOX LOGIC (FIXED SLICING) ---
    def on_space_key(self, event):
        item_id = self.tree.focus(); 
        if item_id: self.toggle_check(item_id)
        return "break"
    def on_click(self, event):
        r = self.tree.identify("region", event.x, event.y)
        if r == "tree" or r == "cell":
            iid = self.tree.identify_row(event.y); 
            if iid: self.toggle_check(iid)
            
    def toggle_check(self, iid):
        curr = self.tree.item(iid, "text")
        if curr.startswith(UNCHECKED): 
            mk=CHECKED; self.checked_ids.add(iid); act="check"
            clean_text = curr[PREFIX_LEN:] 
        elif curr.startswith(CHECKED):
            mk=UNCHECKED; self.checked_ids.discard(iid); act="uncheck"
            clean_text = curr[PREFIX_LEN:] 
        else:
            mk=UNCHECKED; self.checked_ids.discard(iid); act="uncheck"
            clean_text = curr
            
        self.tree.item(iid, text=f"{mk} {clean_text}")
        self.prop_check(iid, act)

    def prop_check(self, pid, act):
        mk = CHECKED if act == "check" else UNCHECKED
        for c in self.tree.get_children(pid):
            curr = self.tree.item(c, "text")
            if curr.startswith(CHECKED) or curr.startswith(UNCHECKED): clean = curr[PREFIX_LEN:]
            else: clean = curr
            self.tree.item(c, text=f"{mk} {clean}")
            if act=="check": self.checked_ids.add(c)
            else: self.checked_ids.discard(c)
            self.prop_check(c, act)

    def global_selection(self, select_all):
        act = "check" if select_all else "uncheck"
        for r in self.tree.get_children(): self.toggle_check_force(r, act)

    def toggle_check_force(self, iid, act):
        mk = CHECKED if act == "check" else UNCHECKED
        curr = self.tree.item(iid, "text")
        if curr.startswith(CHECKED) or curr.startswith(UNCHECKED): clean = curr[PREFIX_LEN:]
        else: clean = curr
        self.tree.item(iid, text=f"{mk} {clean}")
        if act=="check": self.checked_ids.add(iid)
        else: self.checked_ids.discard(iid)
        for c in self.tree.get_children(iid): self.toggle_check_force(c, act)

    # --- SORTIR EXECUTION ---
    def run_sortir(self):
        dst = self.dest_path.get()
        if not dst or not self.checked_ids: return
        if not messagebox.askyesno("CONFIRMATION", f"EXECUTE SORT ON {len(self.checked_ids)} ITEMS?"): return
        
        cnt = 0; done_paths = set()
        to_move = sorted([(i, self.tree_map[i], self.tree.item(i,"values")[0]) for i in self.checked_ids if i in self.tree_map], key=lambda x: len(x[1]))
        
        for nid, path, typ in to_move:
            if any(path.startswith(p + os.sep) for p in done_paths) or not os.path.exists(path): continue
            try:
                if typ == "DIR":
                    base = os.path.join(dst, "[SELECTED_DIRECTORIES]") 
                    if not os.path.exists(base): os.makedirs(base)
                    final = self.get_unique_path(base, os.path.basename(path))
                    shutil.move(path, final)
                    done_paths.add(path)
                    self.log_history(os.path.basename(path), path, final, "DIR_ARCHIVE")
                    cnt += 1
                elif typ == "FILE":
                    ext = os.path.splitext(path)[1].lower()
                    cat = "[MISC_FILES]" 
                    for c, exts in self.config.items():
                        if not c.startswith("_") and ext in exts: cat = c; break
                    
                    tgl = datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m')
                    final_dir = os.path.join(dst, cat, tgl)
                    if not os.path.exists(final_dir): os.makedirs(final_dir)
                    final = self.get_unique_path(final_dir, os.path.basename(path))
                    shutil.move(path, final)
                    done_paths.add(path)
                    self.log_history(os.path.basename(path), path, final, "FILE_SORT")
                    cnt += 1
            except: pass
        self.scan_tree(); self.refresh_history()
        messagebox.showinfo("SYSTEM", f"OPERATION COMPLETE. MOVED {cnt} ITEMS.")

    # --- CLEANER LOGIC ---
    def scan_empty_folders(self):
        src = self.cleaner_target_path.get()
        if not src: return
        for i in self.tree_clean.get_children(): self.tree_clean.delete(i)
        
        ignore = self.config.get("Empty_Ignore", [])
        known_empty = set()
        
        for root, dirs, files in os.walk(src, topdown=False):
            has_file = False
            for f in files:
                if f not in ignore: has_file = True; break
            all_sub_empty = True
            for d in dirs:
                if os.path.join(root, d) not in known_empty: all_sub_empty = False; break
            if not has_file and all_sub_empty and root != src:
                known_empty.add(root)
                self.tree_clean.insert("", "end", values=(UNCHECKED, root))

    def on_cleaner_click(self, event):
        r = self.tree_clean.identify("region", event.x, event.y)
        if r == "tree" or r == "cell":
            iid = self.tree_clean.identify_row(event.y)
            if iid:
                curr = self.tree_clean.item(iid, "values")
                new = CHECKED if curr[0] == UNCHECKED else UNCHECKED
                self.tree_clean.item(iid, values=(new, curr[1]))

    def cleaner_global_selection(self, val):
        mk = CHECKED if val else UNCHECKED
        for i in self.tree_clean.get_children():
            self.tree_clean.item(i, values=(mk, self.tree_clean.item(i,"values")[1]))

    def delete_empty_folders(self, perm):
        sel = [self.tree_clean.item(i,"values")[1] for i in self.tree_clean.get_children() if self.tree_clean.item(i,"values")[0] == CHECKED]
        if not sel: return
        if not messagebox.askyesno("CONFIRM", f"DELETE {len(sel)} FOLDERS?"): return
        cnt = 0
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        trash_sess = os.path.join(self.trash_dir, ts)
        sel.sort(key=len, reverse=True) 
        for path in sel:
            try:
                name = os.path.basename(path)
                if perm:
                    shutil.rmtree(path)
                    self.log_history(name, path, "PERMANENT_DELETED", "CLEANER_DEL")
                else:
                    if not os.path.exists(trash_sess): os.makedirs(trash_sess)
                    dest = self.get_unique_path(trash_sess, name)
                    shutil.move(path, dest)
                    self.log_history(name, path, dest, "CLEANER_DEL")
                cnt += 1
            except: pass
        for i in self.tree_clean.get_children():
            if self.tree_clean.item(i, "values")[0] == CHECKED: self.tree_clean.delete(i)
        self.refresh_cleaner_history()
        messagebox.showinfo("SYSTEM", f"{cnt} FOLDERS PROCESSED.")

    # --- HISTORY LOGIC ---
    def refresh_history(self):
        for i in self.tree_hist.get_children(): self.tree_hist.delete(i)
        with sqlite3.connect(self.db_path) as c:
            cur = c.execute("SELECT id, filename, old_path, new_path, timestamp FROM history WHERE status!='CLEANER_DEL' ORDER BY id DESC")
            for r in cur: self.tree_hist.insert("", "end", values=(UNCHECKED, *r))
    
    def refresh_cleaner_history(self):
        for i in self.tree_clean_hist.get_children(): self.tree_clean_hist.delete(i)
        with sqlite3.connect(self.db_path) as c:
            cur = c.execute("SELECT id, filename, old_path, new_path, timestamp FROM history WHERE status='CLEANER_DEL' ORDER BY id DESC")
            for r in cur:
                stat = "PERMANENT" if r[3]=="PERMANENT_DELETED" else "TRASHED"
                self.tree_clean_hist.insert("", "end", values=(r[0], r[1], r[2], stat, r[4]))

    def on_history_click(self, event):
        iid = self.tree_hist.identify_row(event.y)
        if iid:
            c = self.tree_hist.item(iid, "values")
            n = CHECKED if c[0] == UNCHECKED else UNCHECKED
            self.tree_hist.item(iid, values=(n, *c[1:]))

    def history_global_selection(self, val):
        mk = CHECKED if val else UNCHECKED
        for i in self.tree_hist.get_children():
            c = self.tree_hist.item(i, "values")
            self.tree_hist.item(i, values=(mk, *c[1:]))
            
    def cleaner_hist_selection(self, val):
        if val: self.tree_clean_hist.selection_set(self.tree_clean_hist.get_children())
        else: self.tree_clean_hist.selection_remove(self.tree_clean_hist.get_children())

    def undo_history(self):
        sel = [self.tree_hist.item(i, "values") for i in self.tree_hist.get_children() if self.tree_hist.item(i, "values")[0] == CHECKED]
        if not sel: return
        if not messagebox.askyesno("UNDO", f"RESTORE {len(sel)} ITEMS?"): return
        self._batch_restore(sel, self.tree_hist)

    def restore_all_history(self):
        items = [self.tree_hist.item(i, "values") for i in self.tree_hist.get_children()]
        if not items: return
        if not messagebox.askyesno("RESTORE ALL", "RESTORE ALL SORTED FILES?"): return
        self._batch_restore(items, self.tree_hist)

    def undo_cleaner_history(self):
        sel_ids = self.tree_clean_hist.selection()
        if not sel_ids: return
        items = [self.tree_clean_hist.item(i, "values") for i in sel_ids]
        self._batch_restore_cleaner(items, self.tree_clean_hist, sel_ids)

    def restore_all_cleaner(self):
        all_ids = self.tree_clean_hist.get_children()
        items = [self.tree_clean_hist.item(i, "values") for i in all_ids]
        if not items: return
        if not messagebox.askyesno("RESTORE ALL", "RESTORE ALL TRASHED FOLDERS?"): return
        self._batch_restore_cleaner(items, self.tree_clean_hist, all_ids)

    def _batch_restore(self, val_list, tree_widget):
        cnt = 0
        for v in val_list:
            dbid, old, new = v[1], v[3], v[4]
            if os.path.exists(new):
                d = os.path.dirname(old)
                if not os.path.exists(d): os.makedirs(d)
                try:
                    shutil.move(new, self.get_unique_path(d, os.path.basename(old)))
                    with sqlite3.connect(self.db_path) as c: c.execute("DELETE FROM history WHERE id=?", (dbid,))
                    cnt += 1
                except: pass
        self.refresh_history()
        messagebox.showinfo("SYSTEM", f"RESTORED {cnt} ITEMS.")

    def _batch_restore_cleaner(self, val_list, tree_widget, iid_list):
        cnt = 0
        for i, v in enumerate(val_list):
            dbid, old, trash = v[0], v[2], v[3]
            if trash == "PERMANENT" or not os.path.exists(trash): continue
            d = os.path.dirname(old)
            if not os.path.exists(d): os.makedirs(d)
            try:
                shutil.move(trash, self.get_unique_path(d, os.path.basename(old)))
                with sqlite3.connect(self.db_path) as c: c.execute("DELETE FROM history WHERE id=?", (dbid,))
                tree_widget.delete(iid_list[i])
                cnt += 1
            except: pass
        messagebox.showinfo("SYSTEM", f"RESTORED {cnt} FOLDERS.")

    # --- UTILS ---
    def get_unique_path(self, parent, name):
        base, ext = os.path.splitext(name)
        c = 1; res = os.path.join(parent, name)
        while os.path.exists(res):
            res = os.path.join(parent, f"{base}_{c}{ext}" if ext else f"{base}_{c}")
            c += 1
        return res
    def log_history(self, fname, old, new, status):
        with sqlite3.connect(self.db_path) as c:
            c.execute("INSERT INTO history (filename, old_path, new_path, status, timestamp) VALUES (?,?,?,?,?)",
                      (fname, old, new, status, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    
    # --- SEARCH & NAV ---
    def on_right_key(self,e): 
        i=self.tree.focus(); 
        if i: self.tree.item(i,open=True)
    def on_left_key(self,e):
        i=self.tree.focus(); 
        if i: self.tree.item(i,open=False)
    def perform_search(self):
        q=self.search_var.get().lower(); 
        if not q: return
        found = [i for i,p in self.tree_map.items() if q in os.path.basename(p).lower()]
        if found: 
            f=found[0]; p=self.tree.parent(f)
            while p: self.tree.item(p,open=True); p=self.tree.parent(p)
            self.tree.selection_set(f); self.tree.focus(f); self.tree.see(f)
    def reset_search(self): self.search_var.set("")
    def open_trash_folder(self): 
        try: os.startfile(self.trash_dir)
        except: pass

if __name__ == "__main__":
    root = tk.Tk()
    app = YunzhiTreeManager(root)
    root.mainloop()