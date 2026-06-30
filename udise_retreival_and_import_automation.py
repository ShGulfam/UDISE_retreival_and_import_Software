import pandas as pd
import time
import os
import sys
import threading
import webbrowser
from datetime import datetime

# GUI Imports
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

# Selenium Imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import (
    TimeoutException, 
    NoSuchElementException, 
    InvalidSessionIdException,
    StaleElementReferenceException,
    WebDriverException
)

# --- DYNAMIC BASE DIRECTORY CALCULATION ---
try:
    if getattr(sys, 'frozen', False):
        BASE_DIR = os.path.dirname(sys.executable)
    else:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except Exception:
    BASE_DIR = os.getcwd()

# --- DYNAMIC SELECTORS (FALLBACK DICTIONARY) ---
SELECTORS = {
    # Retrieval Selectors
    "GET_PEN_LINK": [
        (By.XPATH, "//a[@data-bs-target='#exampleModal' or contains(@href, 'exampleModal')]"),
        (By.XPATH, "//a[contains(text(), 'Get PEN') or contains(text(), 'DOB')]"),
        (By.XPATH, "/html/body/app-root/app-admin-dashboard/div[2]/div[2]/main/div/div/div/app-import-detail/div/div[1]/div[1]/div/div/div[2]/div/a")
    ],
    "AADHAR_INPUT": [
        (By.NAME, "aadhaar"),
        (By.XPATH, "//input[@name='aadhaar' or @formcontrolname='aadhaar' or contains(@placeholder, 'Aadhaar')]")
    ],
    "YEAR_INPUT": [
        (By.NAME, "dob"),
        (By.XPATH, "//input[@name='dob' or @formcontrolname='dob' or contains(@placeholder, 'Year')]")
    ],
    "SEARCH_BUTTON": [
        (By.XPATH, "//button[contains(@onclick, 'search') or contains(text(), 'Search') or contains(text(), 'Submit')]"),
        (By.XPATH, "//*[@id='exampleModal']//button[contains(text(), 'Search') or contains(@class, 'btn-primary')]"),
        (By.XPATH, '//*[@id="exampleModal"]/div/div/div[2]/div[1]/div/div/button')
    ],
    "PEN_RESULT": [
        (By.XPATH, "//*[@id='exampleModal']//table/tbody/tr/td[1]"),
        (By.XPATH, "//table[contains(@class, 'table')]//tr[1]/td[1]"),
        (By.XPATH, '//*[@id="exampleModal"]/div/div/div[2]/div[2]/table/tbody/tr/td[1]')
    ],
    "DOB_RESULT": [
        (By.XPATH, "//*[@id='exampleModal']//table/tbody/tr/td[2]"),
        (By.XPATH, "//table[contains(@class, 'table')]//tr[1]/td[2]"),
        (By.XPATH, '//*[@id="exampleModal"]/div/div/div[2]/div[2]/table/tbody/tr/td[2]')
    ],
    
    # Import Selectors
    "PEN_INPUT": [
        (By.XPATH, "//input[@placeholder='Enter PEN' or @formcontrolname='studentPen' or contains(@placeholder, 'PEN')]"),
        (By.ID, "mat-input-0"), 
        (By.XPATH, "//input[contains(@id, 'mat-input-')][1]")
    ],
    "DOB_INPUT": [
        (By.XPATH, "//input[@placeholder='DD/MM/YYYY' and (contains(@id, 'input') or contains(@class, 'mat-input'))]"),
        (By.XPATH, "//input[@formcontrolname='dob' or contains(@placeholder, 'DOB') or contains(@placeholder, 'Birth')]"),
        (By.ID, "mat-input-1"),
        (By.XPATH, "//input[contains(@id, 'mat-input-')][2]")
    ],
    "GO_BUTTON": [
        (By.XPATH, "//button[normalize-space()='Go' or contains(., 'Go') or @type='submit']"),
        (By.XPATH, "//button[contains(@class, 'btn') and contains(., 'Go')]")
    ],
    "STUDENT_DETAILS_CONTAINER": [
        (By.XPATH, "//div[contains(., 'Student Basic Details') or contains(@class, 'student-detail') or contains(., 'Student Profile')]")
    ],
    "ACTIVE_STATUS": [
        (By.XPATH, "//*[contains(@class, 'status') or contains(@class, 'badge')]//*[contains(text(), 'ACTIVE') or contains(text(), 'Active')]"),
        (By.XPATH, "//*[contains(text(), 'ACTIVE') or contains(text(), 'Already Imported')]"),
        (By.XPATH, "/html/body/app-root/app-admin-dashboard/div[2]/div[2]/main/div/div/div/app-import-detail/div/div[1]/div[3]/div/div[1]/h5[1]/span/span")
    ],
    "CLASS_DROPDOWN": [
        (By.XPATH, "//label[contains(text(), 'Import Class')]/following::select[1]"),
        (By.XPATH, "//select[option[contains(text(), 'Class') or @value='']]")
    ],
    "SECTION_DROPDOWN": [
        (By.XPATH, "//label[contains(text(), 'Import Section')]/following::select[1]"),
        (By.XPATH, "//select[option[contains(text(), 'Section') or @value='-1']]")
    ],
    "ADMISSION_DATE_INPUT": [
        (By.XPATH, "//label[contains(text(), 'Date of Admission')]/following::input[1]"),
        (By.XPATH, "//mat-form-field[contains(., 'Admission') or contains(., 'Date of')]//input")
    ],
    
    # Dialog Modals Selectors (Used by both)
    "IMPORT_BUTTON": [
        (By.XPATH, "//button[normalize-space()='IMPORT']"),
        (By.XPATH, "//button[contains(@class, 'btn-primary') and (normalize-space()='IMPORT' or contains(., 'IMPORT'))]")
    ],
    "CONFIRM_BUTTON": [
        (By.XPATH, "//button[contains(@class, 'confirm') or normalize-space()='Confirm' or normalize-space()='Yes' or contains(., 'Confirm')]"),
        (By.XPATH, "//div[contains(@class, 'swal2-actions')]//button[contains(@class, 'swal2-confirm') or contains(., 'Confirm')]")
    ],
    "OKAY_BUTTON": [
        (By.XPATH, "//button[contains(@class, 'confirm') or normalize-space()='Okay' or normalize-space()='OK' or normalize-space()='Close' or contains(., 'Okay') or contains(., 'OK')]"),
        (By.XPATH, "//div[contains(@class, 'swal2-actions')]//button[contains(., 'OK') or contains(., 'Okay')]")
    ],
    "CLOSE_BUTTON": [
        (By.XPATH, "//*[@id='exampleModal']//button[@class='btn-close' or @data-bs-dismiss='modal']")
    ]
}

def find_element_with_fallbacks(driver, wait, selector_key, timeout=10, condition_type="visible"):
    last_exception = None
    for strategy, locator in SELECTORS[selector_key]:
        try:
            if condition_type == "clickable":
                condition = EC.element_to_be_clickable((strategy, locator))
            elif condition_type == "present":
                condition = EC.presence_of_element_located((strategy, locator))
            else:
                condition = EC.visibility_of_element_located((strategy, locator))
                
            element = WebDriverWait(driver, timeout).until(condition)
            return element
        except Exception as e:
            last_exception = e
            continue
    raise NoSuchElementException(
        f"Failed to find element '{selector_key}' with condition '{condition_type}'. Last error: {last_exception}"
    )

def is_file_locked(filepath):
    if not os.path.exists(filepath):
        return False
    try:
        os.rename(filepath, filepath)
        return False
    except OSError:
        return True

def get_smart_defaults(index):
    section = 'A' if index < 50 else 'B'
    if index < 40:
        date = "07/04/2025"
    elif index < 80:
        date = "08/04/2025"
    elif index < 120:
        date = "09/04/2025"
    else:
        date = "11/04/2025"
    return section, date

# --- HOVER STYLE BINDING INTERACTION ---
def bind_hover_effect(widget, normal_bg, hover_bg):
    widget.bind("<Enter>", lambda e: widget.config(background=hover_bg))
    widget.bind("<Leave>", lambda e: widget.config(background=normal_bg))

# --- GUI LOGGING REDIRECTOR ---
class TabLogger:
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, message):
        self.text_widget.configure(state='normal')
        self.text_widget.insert(tk.END, message)
        self.text_widget.see(tk.END)
        self.text_widget.configure(state='disabled')

    def flush(self):
        pass

class LogRedirector:
    def __init__(self, retrieval_logger, import_logger):
        self.retrieval_logger = retrieval_logger
        self.import_logger = import_logger
        self.active_logger = retrieval_logger

    def set_active(self, mode):
        if mode == "retrieval":
            self.active_logger = self.retrieval_logger
        else:
            self.active_logger = self.import_logger

    def write(self, message):
        self.active_logger.write(message)

    def flush(self):
        pass

# --- MAIN APPLICATION DASHBOARD ---
class UDISEAutomationStudio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("UDISE+ Student Management Automation Suite")
        self.geometry("980x680")
        self.configure(bg="#f1f5f9")

        # Global Thread Variables
        self.automation_thread = None
        self.driver = None
        self.resume_event = threading.Event()
        self.is_running = False

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TLabel", background="#f1f5f9", font=("Segoe UI", 9))
        self.style.configure("Header.TLabel", background="#f1f5f9", font=("Segoe UI", 10, "bold"), foreground="#1e293b")
        self.style.configure("TEntry", fieldbackground="#ffffff", bordercolor="#cbd5e1")
        self.style.configure("Horizontal.TProgressbar", thickness=10, troughcolor="#e2e8f0", background="#4f46e5")
        self.style.configure("TNotebook", background="#f1f5f9", borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#e2e8f0", foreground="#475569", font=("Segoe UI", 9, "bold"), padding=(15, 6))
        self.style.map("TNotebook.Tab", background=[("selected", "#1e293b")], foreground=[("selected", "#ffffff")])

        self.create_widgets()

        # Wire Terminal Logging to dynamic redirectors
        self.r_logger = TabLogger(self.txt_retrieval_logs)
        self.i_logger = TabLogger(self.txt_import_logs)
        self.redirector = LogRedirector(self.r_logger, self.i_logger)
        
        sys.stdout = self.redirector
        sys.stderr = self.redirector

    def create_widgets(self):
        # Premium Slate Header
        header_frame = tk.Frame(self, bg="#1e293b", height=45)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        
        lbl_title = tk.Label(header_frame, text="UDISE+ INTEGRATED AUTOMATION STUDIO", font=("Segoe UI", 11, "bold"), fg="#ffffff", bg="#1e293b")
        lbl_title.pack(pady=10, padx=15, side=tk.LEFT)
        
        lbl_ver = tk.Label(header_frame, text="v1.0", font=("Segoe UI", 8, "bold"), fg="#38bdf8", bg="#1e293b")
        lbl_ver.pack(pady=10, padx=15, side=tk.RIGHT)

        # Tabbed Notebook Layout
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=8)

        # Create Tab Frames
        self.tab_guidance = tk.Frame(self.notebook, bg="#f1f5f9")
        self.tab_retrieval = tk.Frame(self.notebook, bg="#f1f5f9")
        self.tab_import = tk.Frame(self.notebook, bg="#f1f5f9")

        self.notebook.add(self.tab_guidance, text="📋 Help & Manifest Center")
        self.notebook.add(self.tab_retrieval, text="🔍 Retrieval (PEN & DOB)")
        self.notebook.add(self.tab_import, text="🚀 Import (Section Allocation)")

        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

        self.build_guidance_tab()
        self.build_retrieval_tab()
        self.build_import_tab()

        # Dynamic Interactive Footer
        footer_frame = tk.Frame(self, bg="#1e293b", height=28)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        lbl_foot_ver = tk.Label(footer_frame, text="Engine Build: v1.0", font=("Segoe UI", 8), fg="#94a3b8", bg="#1e293b")
        lbl_foot_ver.pack(pady=4, padx=15, side=tk.LEFT)
        
        lbl_branding = tk.Label(footer_frame, text="Developed by Sheikh Gulfam, ", font=("Segoe UI", 8), fg="#94a3b8", bg="#1e293b")
        lbl_branding.pack(pady=4, side=tk.RIGHT)
        
        lbl_hyperlink = tk.Label(footer_frame, text="Next Life Technologies", font=("Segoe UI", 8, "bold"), fg="#38bdf8", bg="#1e293b", cursor="hand2")
        lbl_hyperlink.pack(pady=4, padx=(0, 15), side=tk.RIGHT)
        
        # Hyperlink bindings
        lbl_hyperlink.bind("<Button-1>", lambda e: webbrowser.open_new_tab("https://nexliftech.netlify.app/"))
        lbl_hyperlink.bind("<Enter>", lambda e: lbl_hyperlink.config(font=("Segoe UI", 8, "bold", "underline"), fg="#ffffff"))
        lbl_hyperlink.bind("<Leave>", lambda e: lbl_hyperlink.config(font=("Segoe UI", 8, "bold"), fg="#38bdf8"))

    def on_tab_changed(self, event):
        active_tab_text = self.notebook.tab(self.notebook.select(), "text")
        if "Retrieval" in active_tab_text:
            self.redirector.set_active("retrieval")
        elif "Import" in active_tab_text:
            self.redirector.set_active("import")

    # --- GUIDANCE TAB ---
    def build_guidance_tab(self):
        wrapper = tk.Frame(self.tab_guidance, bg="#f1f5f9", padx=15, pady=10)
        wrapper.pack(fill=tk.BOTH, expand=True)

        # Title Card
        title_card = tk.Frame(wrapper, bg="#ffffff", bd=1, relief=tk.SOLID, padx=15, pady=10)
        title_card.pack(fill=tk.X, pady=(0, 10))
        tk.Label(title_card, text="UDISE+ Dynamic Template & Guide Center", font=("Segoe UI", 12, "bold"), fg="#1e293b", bg="#ffffff").pack(anchor="w")
        tk.Label(title_card, text="Follow the guidelines below to successfully retrieve and import student directories.", font=("Segoe UI", 9), fg="#64748b", bg="#ffffff").pack(anchor="w", pady=(2, 0))

        # Two-column layout for guides
        guides_frame = tk.Frame(wrapper, bg="#f1f5f9")
        guides_frame.pack(fill=tk.BOTH, expand=True)
        guides_frame.columnconfigure(0, weight=1)
        guides_frame.columnconfigure(1, weight=1)

        # Left Column: Retrieval Guide
        card_l = tk.LabelFrame(guides_frame, text=" 🔍 Credential Discovery Guidelines ", font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#4f46e5", padx=10, pady=8, bd=1, relief=tk.SOLID)
        card_l.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        retr_rules = (
            "1. Generate your blank templates below to obtain valid header structures.\n"
            "2. Fill in the 'Aadhar No.' and 'Year of Birth' columns.\n"
            "3. Standard Mode runs fast exact lookup matching.\n"
            "4. Offset Mode searches ±1 Year of Birth specifically for failed entries.\n"
            "5. Process results are written back directly into the same workbook."
        )
        tk.Label(card_l, text=retr_rules, font=("Segoe UI", 9), bg="#ffffff", fg="#334155", justify="left", anchor="nw").pack(fill=tk.BOTH, expand=True)

        # Right Column: Import Guide
        card_r = tk.LabelFrame(guides_frame, text=" 🚀 Section Allocation Guidelines ", font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#10b981", padx=10, pady=8, bd=1, relief=tk.SOLID)
        card_r.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        imp_rules = (
            "1. Requires 'Student PEN' and 'DOB' (DD/MM/YYYY) coordinates.\n"
            "2. Ensure Section ('A'/'B') and Admission Date are filled or use defaults.\n"
            "3. The robot dynamically extracts the eligible class from the profile details.\n"
            "4. Post-Login Headless mode saves cookies and runs fully in the background.\n"
            "5. Active entries are checked instantly and bypassed to prevent duplicates."
        )
        tk.Label(card_r, text=imp_rules, font=("Segoe UI", 9), bg="#ffffff", fg="#334155", justify="left", anchor="nw").pack(fill=tk.BOTH, expand=True)

        # Template Generation Panel
        template_panel = tk.LabelFrame(wrapper, text=" 📁 Manifest Template Bootstrapper ", font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#1e293b", padx=15, pady=10, bd=1, relief=tk.SOLID)
        template_panel.pack(fill=tk.X, pady=(10, 0))

        tk.Label(template_panel, text="Initialize blank Excel templates styled with correct header structures directly in your script execution directory:", font=("Segoe UI", 9), fg="#475569", bg="#ffffff").pack(anchor="w", pady=(0, 8))
        
        btn_gen_templates = tk.Button(template_panel, text="⚡ Generate Clean Automation Templates", command=self.generate_templates, font=("Segoe UI", 9, "bold"), fg="#ffffff", bg="#4f46e5", relief=tk.FLAT, bd=0, padx=18, pady=8, cursor="hand2")
        btn_gen_templates.pack(side=tk.LEFT)
        bind_hover_effect(btn_gen_templates, "#4f46e5", "#3730a3")

    def generate_templates(self):
        retrieval_path = os.path.join(BASE_DIR, "data_8 oct 25.xlsx")
        import_path = os.path.join(BASE_DIR, "data_import.xlsx")

        try:
            # Generate Retrieval template
            df_retrieval = pd.DataFrame(columns=['Aadhar No.', 'Year of Birth', 'Student PEN', 'DOB', 'Status'])
            with pd.ExcelWriter(retrieval_path) as writer:
                df_retrieval.to_excel(writer, sheet_name='Sheet1', index=False)

            # Generate Import template
            df_import = pd.DataFrame(columns=['Student PEN', 'DOB', 'Import_Section', 'Admission_Date', 'Import_Status'])
            df_import.to_excel(import_path, index=False)

            print(f"[✓] Retrieval manifest written: {retrieval_path}")
            print(f"[✓] Import manifest written: {import_path}")

            prompt_text = (
                "Blank Excel manifests generated successfully in your script directory!\n\n"
                f"1. Retrieval Manifest: data_8 oct 25.xlsx\n"
                f"2. Import Manifest: data_import.xlsx\n\n"
                "Would you like to open this directory in Windows Explorer?"
            )
            response = messagebox.askyesno("Templates Ready", prompt_text)
            if response:
                os.startfile(BASE_DIR)

        except Exception as e:
            messagebox.showerror("Generation Error", f"Failed to bootstrap Excel manifests: {e}")

    # --- RETRIEVAL TAB ---
    def build_retrieval_tab(self):
        wrapper = tk.Frame(self.tab_retrieval, bg="#f1f5f9", padx=12, pady=8)
        wrapper.pack(fill=tk.BOTH, expand=True)

        config_group = tk.LabelFrame(wrapper, text=" Config Details ", font=("Segoe UI", 8, "bold"), bg="#f1f5f9", fg="#475569", padx=8, pady=4, bd=1, relief=tk.SOLID)
        config_group.pack(fill=tk.X, pady=(0, 4))
        config_group.columnconfigure(1, weight=1)

        ttk.Label(config_group, text="📁 Manifest Spreadsheet:").grid(row=0, column=0, sticky="w", padx=2, pady=1)
        self.ent_retrieval_manifest = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_retrieval_manifest.grid(row=0, column=1, sticky="ew", padx=2, pady=1)
        self.ent_retrieval_manifest.insert(0, os.path.join(BASE_DIR, "data_8 oct 25.xlsx"))
        btn_b1 = tk.Button(config_group, text="Browse", command=self.browse_retrieval_manifest, font=("Segoe UI", 8, "bold"), fg="#ffffff", bg="#64748b", relief=tk.FLAT, bd=0, padx=6, pady=1, cursor="hand2")
        btn_b1.grid(row=0, column=2, padx=2, pady=1)
        bind_hover_effect(btn_b1, "#64748b", "#475569")

        ttk.Label(config_group, text="📸 Screenshots Folder:").grid(row=1, column=0, sticky="w", padx=2, pady=1)
        self.ent_retrieval_screenshots = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_retrieval_screenshots.grid(row=1, column=1, sticky="ew", padx=2, pady=1)
        self.ent_retrieval_screenshots.insert(0, os.path.join(BASE_DIR, "error reports"))
        btn_b2 = tk.Button(config_group, text="Browse", command=self.browse_retrieval_screenshots, font=("Segoe UI", 8, "bold"), fg="#ffffff", bg="#64748b", relief=tk.FLAT, bd=0, padx=6, pady=1, cursor="hand2")
        btn_b2.grid(row=1, column=2, padx=2, pady=1)
        bind_hover_effect(btn_b2, "#64748b", "#475569")

        ttk.Label(config_group, text="🌐 Portal Login URL:").grid(row=2, column=0, sticky="w", padx=2, pady=1)
        self.ent_retrieval_login_url = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_retrieval_login_url.grid(row=2, column=1, columnspan=2, sticky="ew", padx=2, pady=1)
        self.ent_retrieval_login_url.insert(0, "https://sdms.udiseplus.gov.in/p0/v1/login")

        ttk.Label(config_group, text="🎯 Target Import URL:").grid(row=3, column=0, sticky="w", padx=2, pady=1)
        self.ent_retrieval_target_url = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_retrieval_target_url.grid(row=3, column=1, columnspan=2, sticky="ew", padx=2, pady=1)
        self.ent_retrieval_target_url.insert(0, "https://sdms.udiseplus.gov.in/g0/#/school/1010348/importDetail")

        dashboard = tk.Frame(wrapper, bg="#f1f5f9")
        dashboard.pack(fill=tk.X, pady=4)

        controls = tk.Frame(dashboard, bg="#f1f5f9")
        controls.pack(side=tk.LEFT, fill=tk.Y)

        self.btn_r_launch = tk.Button(controls, text="🚀 Launch Pipeline", command=lambda: self.start_worker("retrieval"), font=("Segoe UI", 9, "bold"), fg="#ffffff", bg="#10b981", relief=tk.FLAT, bd=0, padx=10, pady=6, cursor="hand2")
        self.btn_r_launch.pack(side=tk.LEFT, padx=1)
        bind_hover_effect(self.btn_r_launch, "#10b981", "#059669")

        self.btn_r_resume = tk.Button(controls, text="✅ Resume after Login", command=self.signal_resume, font=("Segoe UI", 9, "bold"), fg="#ffffff", bg="#3b82f6", relief=tk.FLAT, bd=0, padx=10, pady=6, cursor="hand2", state=tk.DISABLED)
        self.btn_r_resume.pack(side=tk.LEFT, padx=1)
        bind_hover_effect(self.btn_r_resume, "#3b82f6", "#2563eb")

        self.btn_r_stop = tk.Button(controls, text="🛑 Abort Run", command=self.stop_retrieval_flow, font=("Segoe UI", 9, "bold"), fg="#ffffff", bg="#ef4444", relief=tk.FLAT, bd=0, padx=10, pady=6, cursor="hand2", state=tk.DISABLED)
        self.btn_r_stop.pack(side=tk.LEFT, padx=1)
        bind_hover_effect(self.btn_r_stop, "#ef4444", "#dc2626")

        options_card = tk.LabelFrame(dashboard, text=" Retrieval Options ", font=("Segoe UI", 8, "bold"), bg="#e0e7ff", fg="#312e81", padx=8, pady=1, bd=1, relief=tk.SOLID)
        options_card.pack(side=tk.LEFT, padx=10)
        self.val_offset_mode = tk.BooleanVar(value=False)
        chk_offset = tk.Checkbutton(options_card, text=" Selective ±1 Year DOB Offset Mode ", variable=self.val_offset_mode, font=("Segoe UI", 9, "bold"), bg="#e0e7ff", fg="#312e81", activebackground="#e0e7ff", activeforeground="#312e81", bd=0, cursor="hand2")
        chk_offset.pack(pady=1)

        kpis = tk.Frame(dashboard, bg="#f1f5f9")
        kpis.pack(side=tk.RIGHT, fill=tk.Y)

        self.card_r_suc = tk.Frame(kpis, bg="#ecfdf5", highlightbackground="#a7f3d0", highlightthickness=1, padx=8, pady=3)
        self.card_r_suc.pack(side=tk.LEFT, padx=3)
        self.lbl_success = tk.Label(self.card_r_suc, text="Processed: 0", font=("Segoe UI", 9, "bold"), fg="#047857", bg="#ecfdf5")
        self.lbl_success.pack()

        self.card_r_skp = tk.Frame(kpis, bg="#fffbeb", highlightbackground="#fde68a", highlightthickness=1, padx=8, pady=3)
        self.card_r_skp.pack(side=tk.LEFT, padx=3)
        self.lbl_skips = tk.Label(self.card_r_skp, text="Not Found: 0", font=("Segoe UI", 9, "bold"), fg="#b45309", bg="#fffbeb")
        self.lbl_skips.pack()

        self.card_r_err = tk.Frame(kpis, bg="#fef2f2", highlightbackground="#fca5a5", highlightthickness=1, padx=8, pady=3)
        self.card_r_err.pack(side=tk.LEFT, padx=3)
        self.lbl_fails = tk.Label(self.card_r_err, text="Errors: 0", font=("Segoe UI", 9, "bold"), fg="#b91c1c", bg="#fef2f2")
        self.lbl_fails.pack()

        status_panel = tk.Frame(wrapper, bg="#ffffff", bd=1, relief=tk.SOLID)
        status_panel.pack(fill=tk.X, pady=3, ipady=4)

        self.lbl_progress = ttk.Label(status_panel, text="Suite Ready: Press Launch to connect browser.", style="Header.TLabel", background="#ffffff")
        self.lbl_progress.pack(anchor="w", padx=10, pady=1)
        self.pb_r_bar = ttk.Progressbar(status_panel, orient="horizontal", mode="determinate", style="Horizontal.TProgressbar")
        self.pb_r_bar.pack(fill=tk.X, padx=10, pady=1)

        self.txt_retrieval_logs = ScrolledText(wrapper, height=12, bg="#0f172a", fg="#e2e8f0", insertbackground="#38bdf8", font=("Consolas", 8), state='disabled', wrap=tk.WORD, bd=0, highlightthickness=1, highlightbackground="#334155")
        self.txt_retrieval_logs.pack(fill=tk.BOTH, expand=True)

    def browse_retrieval_manifest(self):
        path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        if path:
            self.ent_retrieval_manifest.delete(0, tk.END)
            self.ent_retrieval_manifest.insert(0, path)

    def browse_retrieval_screenshots(self):
        path = filedialog.askdirectory()
        if path:
            self.ent_retrieval_screenshots.delete(0, tk.END)
            self.ent_retrieval_screenshots.insert(0, path)

    def stop_retrieval_flow(self):
        if not self.is_running:
            return
        print("\n[🛑] Abort Request Triggered. Cleaning up driver sessions...")
        self.is_running = False
        self.resume_event.set()
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
        self.reset_r_buttons()

    def reset_r_buttons(self):
        self.btn_r_launch.configure(state=tk.NORMAL, bg="#10b981", fg="#ffffff", cursor="hand2")
        bind_hover_effect(self.btn_r_launch, "#10b981", "#059669")
        
        self.btn_r_resume.configure(state=tk.DISABLED, bg="#94a3b8", fg="#ffffff", cursor="arrow")
        self.btn_r_resume.bind("<Enter>", lambda e: None)
        self.btn_r_resume.bind("<Leave>", lambda e: None)
        
        self.btn_r_stop.configure(state=tk.DISABLED, bg="#94a3b8", fg="#ffffff", cursor="arrow")
        self.btn_r_stop.bind("<Enter>", lambda e: None)
        self.btn_r_stop.bind("<Leave>", lambda e: None)
        
        self.is_running = False

    def update_r_metrics(self, processed, not_found, errors, progress_text, progress_percentage):
        self.lbl_r_success.configure(text=f"Processed: {processed}")
        self.lbl_r_skips.configure(text=f"Not Found: {not_found}")
        self.lbl_r_fails.configure(text=f"Errors: {errors}")
        self.lbl_r_progress.configure(text=progress_text)
        self.pb_r_bar['value'] = progress_percentage
        self.update_idletasks()

    # --- IMPORT TAB ---
    def build_import_tab(self):
        wrapper = tk.Frame(self.tab_import, bg="#f1f5f9", padx=12, pady=8)
        wrapper.pack(fill=tk.BOTH, expand=True)

        config_group = tk.LabelFrame(wrapper, text=" Config Details ", font=("Segoe UI", 8, "bold"), bg="#f1f5f9", fg="#475569", padx=8, pady=4, bd=1, relief=tk.SOLID)
        config_group.pack(fill=tk.X, pady=(0, 4))
        config_group.columnconfigure(1, weight=1)

        ttk.Label(config_group, text="📁 Initial Excel:").grid(row=0, column=0, sticky="w", padx=2, pady=1)
        self.ent_import_manifest = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_import_manifest.grid(row=0, column=1, sticky="ew", padx=2, pady=1)
        self.ent_import_manifest.insert(0, os.path.join(BASE_DIR, "data_import.xlsx"))
        btn_b3 = tk.Button(config_group, text="Browse", command=self.browse_import_manifest, font=("Segoe UI", 8, "bold"), fg="#ffffff", bg="#64748b", relief=tk.FLAT, bd=0, padx=6, pady=1, cursor="hand2")
        btn_b3.grid(row=0, column=2, padx=2, pady=1)
        bind_hover_effect(btn_b3, "#64748b", "#475569")

        ttk.Label(config_group, text="📁 Status Output:").grid(row=1, column=0, sticky="w", padx=2, pady=1)
        self.ent_import_status_file = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_import_status_file.grid(row=1, column=1, sticky="ew", padx=2, pady=1)
        self.ent_import_status_file.insert(0, os.path.join(BASE_DIR, "data_import_status.xlsx"))
        btn_b4 = tk.Button(config_group, text="Browse", command=self.browse_import_status, font=("Segoe UI", 8, "bold"), fg="#ffffff", bg="#64748b", relief=tk.FLAT, bd=0, padx=6, pady=1, cursor="hand2")
        btn_b4.grid(row=1, column=2, padx=2, pady=1)
        bind_hover_effect(btn_b4, "#64748b", "#475569")

        ttk.Label(config_group, text="🌐 Portal Login URL:").grid(row=2, column=0, sticky="w", padx=2, pady=1)
        self.ent_import_login_url = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_import_login_url.grid(row=2, column=1, columnspan=2, sticky="ew", padx=2, pady=1)
        self.ent_import_login_url.insert(0, "https://sdms.udiseplus.gov.in/p0/v1/login")

        ttk.Label(config_group, text="🎯 Target Import URL:").grid(row=3, column=0, sticky="w", padx=2, pady=1)
        self.ent_import_target_url = ttk.Entry(config_group, font=("Segoe UI", 9))
        self.ent_import_target_url.grid(row=3, column=1, columnspan=2, sticky="ew", padx=2, pady=1)
        self.ent_import_target_url.insert(0, "https://sdms.udiseplus.gov.in/g0/#/school/1010348/importDetail")

        dashboard = tk.Frame(wrapper, bg="#f1f5f9")
        dashboard.pack(fill=tk.X, pady=4)

        controls = tk.Frame(dashboard, bg="#f1f5f9")
        controls.pack(side=tk.LEFT, fill=tk.Y)

        self.btn_i_launch = tk.Button(controls, text="🚀 Launch Pipeline", command=lambda: self.start_worker("import"), font=("Segoe UI", 9, "bold"), fg="#ffffff", bg="#10b981", relief=tk.FLAT, bd=0, padx=10, pady=6, cursor="hand2")
        self.btn_i_launch.pack(side=tk.LEFT, padx=1)
        bind_hover_effect(self.btn_i_launch, "#10b981", "#059669")

        self.btn_i_resume = tk.Button(controls, text="✅ Resume after Login", command=self.signal_resume, font=("Segoe UI", 9, "bold"), fg="#ffffff", bg="#3b82f6", relief=tk.FLAT, bd=0, padx=10, pady=6, cursor="hand2", state=tk.DISABLED)
        self.btn_i_resume.pack(side=tk.LEFT, padx=1)
        bind_hover_effect(self.btn_i_resume, "#3b82f6", "#2563eb")

        self.btn_i_stop = tk.Button(controls, text="🛑 Abort Run", command=self.stop_import_flow, font=("Segoe UI", 9, "bold"), fg="#ffffff", bg="#ef4444", relief=tk.FLAT, bd=0, padx=10, pady=6, cursor="hand2", state=tk.DISABLED)
        self.btn_i_stop.pack(side=tk.LEFT, padx=1)
        bind_hover_effect(self.btn_i_stop, "#ef4444", "#dc2626")

        options_card = tk.LabelFrame(dashboard, text=" Automation Engine Mode ", font=("Segoe UI", 8, "bold"), bg="#e0e7ff", fg="#312e81", padx=8, pady=1, bd=1, relief=tk.SOLID)
        options_card.pack(side=tk.LEFT, padx=10)
        self.val_headless_mode = tk.BooleanVar(value=False)
        chk_headless = tk.Checkbutton(options_card, text=" Headless Engine Mode (Post-Login) ", variable=self.val_headless_mode, font=("Segoe UI", 9, "bold"), bg="#e0e7ff", fg="#312e81", activebackground="#e0e7ff", activeforeground="#312e81", bd=0, cursor="hand2")
        chk_headless.pack(pady=1)

        kpis = tk.Frame(dashboard, bg="#f1f5f9")
        kpis.pack(side=tk.RIGHT, fill=tk.Y)

        self.card_i_suc = tk.Frame(kpis, bg="#ecfdf5", highlightbackground="#a7f3d0", highlightthickness=1, padx=10, pady=4)
        self.card_i_suc.pack(side=tk.LEFT, padx=3)
        self.lbl_import_success = tk.Label(self.card_i_suc, text="Successes: 0", font=("Segoe UI", 8, "bold"), fg="#047857", bg="#ecfdf5")
        self.lbl_import_success.pack()

        self.card_i_skp = tk.Frame(kpis, bg="#fffbeb", highlightbackground="#fde68a", highlightthickness=1, padx=10, pady=4)
        self.card_i_skp.pack(side=tk.LEFT, padx=3)
        self.lbl_import_skips = tk.Label(self.card_i_skp, text="Skips: 0", font=("Segoe UI", 8, "bold"), fg="#b45309", bg="#fffbeb")
        self.lbl_import_skips.pack()

        self.card_i_err = tk.Frame(kpis, bg="#fef2f2", highlightbackground="#fca5a5", highlightthickness=1, padx=10, pady=4)
        self.card_i_err.pack(side=tk.LEFT, padx=3)
        self.lbl_import_fails = tk.Label(self.card_i_err, text="Failures: 0", font=("Segoe UI", 8, "bold"), fg="#b91c1c", bg="#fef2f2")
        self.lbl_import_fails.pack()

        status_panel = tk.Frame(wrapper, bg="#ffffff", bd=1, relief=tk.SOLID)
        status_panel.pack(fill=tk.X, pady=(2, 4), ipady=2)
        self.lbl_i_progress = ttk.Label(status_panel, text="Pipeline offline. Press 'Launch Pipeline' to deploy driver window.", style="Header.TLabel", background="#ffffff")
        self.lbl_i_progress.pack(anchor="w", padx=10, pady=1)
        self.pb_i_bar = ttk.Progressbar(status_panel, orient="horizontal", mode="determinate", style="Horizontal.TProgressbar")
        self.pb_i_bar.pack(fill=tk.X, padx=10, pady=1)

        self.txt_import_logs = ScrolledText(wrapper, height=12, bg="#0f172a", fg="#e2e8f0", insertbackground="#38bdf8", font=("Consolas", 8), state='disabled', wrap=tk.WORD, bd=0, highlightthickness=1, highlightbackground="#334155")
        self.txt_import_logs.pack(fill=tk.BOTH, expand=True)

    def browse_import_manifest(self):
        path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        if path:
            self.ent_import_manifest.delete(0, tk.END)
            self.ent_import_manifest.insert(0, path)

    def browse_import_status(self):
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")])
        if path:
            self.ent_import_status_file.delete(0, tk.END)
            self.ent_import_status_file.insert(0, path)

    def stop_import_flow(self):
        if not self.is_running:
            return
        print("\n[🛑] Abort Request Triggered. Cleaning up driver sessions...")
        self.is_running = False
        self.resume_event.set()
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
        self.reset_i_buttons()

    def reset_i_buttons(self):
        self.btn_i_launch.configure(state=tk.NORMAL, bg="#10b981", fg="#ffffff", cursor="hand2")
        bind_hover_effect(self.btn_i_launch, "#10b981", "#059669")
        
        self.btn_i_resume.configure(state=tk.DISABLED, bg="#94a3b8", fg="#ffffff", cursor="arrow")
        self.btn_i_resume.bind("<Enter>", lambda e: None)
        self.btn_i_resume.bind("<Leave>", lambda e: None)
        
        self.btn_i_stop.configure(state=tk.DISABLED, bg="#94a3b8", fg="#ffffff", cursor="arrow")
        self.btn_i_stop.bind("<Enter>", lambda e: None)
        self.btn_i_stop.bind("<Leave>", lambda e: None)
        
        self.is_running = False

    def update_i_metrics(self, successes, skips, failures, progress_text, progress_percentage):
        self.lbl_import_success.configure(text=f"Successes: {successes}")
        self.lbl_import_skips.configure(text=f"Skips: {skips}")
        self.lbl_import_fails.configure(text=f"Failures: {failures}")
        self.lbl_i_progress.configure(text=progress_text)
        self.pb_i_bar['value'] = progress_percentage
        self.update_idletasks()

    # --- WORKER LAUNCH COORDINATION ---
    def start_worker(self, pipeline_type):
        if self.is_running:
            return

        self.is_running = True

        if pipeline_type == "retrieval":
            self.btn_r_launch.configure(state=tk.DISABLED, bg="#94a3b8")
            self.btn_r_stop.configure(state=tk.NORMAL, bg="#ef4444", cursor="hand2")
            bind_hover_effect(self.btn_r_stop, "#ef4444", "#dc2626")
            
            config = {
                "manifest_file": self.ent_retrieval_manifest.get(),
                "error_dir": self.ent_retrieval_screenshots.get(),
                "login_url": self.ent_retrieval_login_url.get(),
                "target_url": self.ent_retrieval_target_url.get(),
                "offset_mode": self.val_offset_mode.get()
            }
            self.automation_thread = threading.Thread(target=self.run_retrieval, args=(config,), daemon=True)
            
        else: # import
            self.btn_i_launch.configure(state=tk.DISABLED, bg="#94a3b8")
            self.btn_i_stop.configure(state=tk.NORMAL, bg="#ef4444", cursor="hand2")
            bind_hover_effect(self.btn_i_stop, "#ef4444", "#dc2626")
            
            config = {
                "initial_file": self.ent_import_manifest.get(),
                "status_file": self.ent_import_status_file.get(),
                "login_url": self.ent_import_login_url.get(),
                "target_url": self.ent_import_target_url.get(),
                "headless_mode": self.val_headless_mode.get()
            }
            self.automation_thread = threading.Thread(target=self.run_import, args=(config,), daemon=True)

        self.resume_event.clear()
        self.automation_thread.start()

    def signal_resume(self):
        print("\n[~] Ready instruction captured. Re-aligning driver operations...")
        self.resume_event.set()
        
        self.btn_r_resume.configure(state=tk.DISABLED, bg="#94a3b8")
        self.btn_i_resume.configure(state=tk.DISABLED, bg="#94a3b8")

    def is_browser_alive(self):
        if not self.driver:
            return False
        try:
            _ = self.driver.window_handles
            return True
        except Exception:
            return False

    # --- SESSION RECOVERY ENGINE ---
    def reconnect_and_sync(self, config, pipeline_type):
        print("\n[⚠️] Server/Browser socket disruption detected. Initializing clean environment...")
        self.after(0, lambda: self.lbl_r_progress.configure(text="Offline Alert: Relaunching selenium controller window..."))
        self.after(0, lambda: self.lbl_i_progress.configure(text="Offline Alert: Relaunching selenium controller window..."))
        
        try:
            if self.driver:
                self.driver.quit()
        except Exception:
            pass

        try:
            options = webdriver.ChromeOptions()
            options.page_load_strategy = 'eager'
            self.driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
            self.driver.maximize_window()
            self.driver.get(config["login_url"])
            print("[✓] Recovery browser instance initialized.")
        except Exception as e:
            print(f"[✗] FATAL: Failed to restore selenium driver context: {e}")
            return False

        print("\n" + "!" * 55)
        print(" [⚠️] BROKEN SOCKS SESSION RECOVERY:")
        print(" 1. Please execute your manual login/auth verification.")
        print(f" 2. Re-locate target directory: {config['target_url']}")
        print(" 3. Click the blue 'Resume Engine after Login' button inside your app.")
        print("!" * 55 + "\n")

        if pipeline_type == "retrieval":
            self.after(0, lambda: self.btn_r_resume.configure(state=tk.NORMAL, bg="#3b82f6"))
            self.after(0, lambda: self.lbl_r_progress.configure(text="Recovery Action Needed: Complete login, then click Resume."))
        else:
            self.after(0, lambda: self.btn_i_resume.configure(state=tk.NORMAL, bg="#3b82f6"))
            self.after(0, lambda: self.lbl_i_progress.configure(text="Recovery Action Needed: Complete login, then click Resume."))

        self.resume_event.clear()
        self.resume_event.wait()

        if not self.is_running:
            return False

        print("[*] Re-checking connection scope...")
        try:
            self.driver.minimize_window()
        except Exception:
            pass

        wait = WebDriverWait(self.driver, 25)
        try:
            find_element_with_fallbacks(self.driver, wait, "GET_PEN_LINK", timeout=40)
            print("[✓] Grid synchronization successful! Resuming processing pipeline.")
            return True
        except TimeoutException:
            print("[✗] Recovery failed. Reconnection loop was unable to locate portal targets.")
            return False

    # --- RETRIEVAL ENGINE CORE ---
    def run_retrieval(self, config):
        while is_file_locked(config["manifest_file"]):
            print(f"[⚠️] EXCEL FILE LOCKED: Close '{os.path.basename(config['manifest_file'])}' to begin.")
            self.after(0, lambda: self.lbl_r_progress.configure(text="Conflict: Close the active Excel spreadsheet to proceed!"))
            time.sleep(3)
            if not self.is_running:
                self.after(0, self.reset_r_buttons)
                return

        if os.path.exists(config["manifest_file"]):
            print(f"[i] Loading session state from existing manifest: '{config['manifest_file']}'")
            working_file = config["manifest_file"]
        else:
            print("[✗] Error: manifest template target does not exist. Generating a clean copy...")
            self.after(0, self.reset_r_buttons)
            return

        print("[*] Launching browser driver instances...")
        try:
            options = webdriver.ChromeOptions()
            options.page_load_strategy = 'eager'
            self.driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
            self.driver.maximize_window()
            print("[✓] Browser initialization complete.")
        except Exception as e:
            print(f"[✗] FATAL: Failed configuring browser session: {e}")
            self.after(0, self.reset_r_buttons)
            return

        self.driver.get(config["login_url"])

        self.after(0, lambda: self.btn_r_resume.configure(state=tk.NORMAL, bg="#3b82f6"))
        self.after(0, lambda: self.lbl_r_progress.configure(text="Action Required: Complete login sequence, then click Resume."))

        self.resume_event.wait()
        self.resume_event.clear()

        if not self.is_running:
            return

        print("[*] Aligning page configurations...")
        try:
            self.driver.minimize_window()
        except Exception:
            pass

        wait = WebDriverWait(self.driver, 20)
        try:
            find_element_with_fallbacks(self.driver, wait, "GET_PEN_LINK", timeout=40)
            print("[✓] Portal grid synced successfully.")
        except TimeoutException:
            print("[✗] PIPELINE TIMEOUT: Failed to locate 'Get PEN & DOB' link on portal.")
            self.driver.quit()
            self.after(0, self.reset_r_buttons)
            return

        try:
            df = pd.read_excel(working_file, sheet_name='Sheet1', dtype=str)
            df.columns = df.columns.str.strip()
            
            required_cols = ['Aadhar No.', 'Year of Birth']
            for col in required_cols:
                if col not in df.columns:
                    raise KeyError(f"Missing required spreadsheet column: {col}")

            if 'Status' not in df.columns:
                df['Status'] = ''
            df['Status'] = df['Status'].fillna('')
            total_rows = len(df)
            print(f"[✓] manifest verified. Ready to process {total_rows} entries.")
        except Exception as e:
            print(f"[✗] FATAL: Error reading workbook contents: {e}")
            self.driver.quit()
            self.after(0, self.reset_r_buttons)
            return

        for index, row in df.iterrows():
            if not self.is_running:
                break

            processed = df['Status'].eq('processed').sum()
            not_found = df['Status'].eq('Not Found').sum()
            errors = df['Status'].eq('Error').sum()

            pct = (index / total_rows) * 100
            msg = f"Task Matrix Tracking: Parsing Row {index + 1} of {total_rows}"
            self.after(0, lambda p=processed, n=not_found, er=errors, m=msg, pt=pct: self.update_r_metrics(p, n, er, m, pt))

            current_status = str(row.get('Status')).strip().lower()

            if config["offset_mode"]:
                if current_status != 'not found':
                    continue
            else:
                if current_status in ['processed', 'not found']:
                    continue

            print(f"\n» [{index + 2}] Processing Target Matrix...")
            aadhar_no = str(row['Aadhar No.']).strip() if pd.notna(row['Aadhar No.']) else ""
            year_of_birth = str(row['Year of Birth']).strip() if pd.notna(row['Year of Birth']) else ""

            try:
                base_year = int(float(year_of_birth))
                if config["offset_mode"]:
                    years_to_try = [str(base_year + 1), str(base_year - 1)]
                else:
                    years_to_try = [str(base_year)]
            except (ValueError, TypeError):
                print(f"  [✗] Error: Invalid birth year data: '{year_of_birth}'.")
                df.loc[index, 'Status'] = 'Error'
                df.to_excel(config["manifest_file"], index=False)
                continue

            found = False
            row_completed = False

            while not row_completed and self.is_running:
                try:
                    for attempt_year in years_to_try:
                        if found or not self.is_running:
                            break
                        print(f"  [~] Searching using Birth Year: {attempt_year}")

                        try:
                            get_pen_link = find_element_with_fallbacks(self.driver, wait, "GET_PEN_LINK")
                            self.driver.execute_script("arguments[0].click();", get_pen_link)

                            aadhar_input = find_element_with_fallbacks(self.driver, wait, "AADHAR_INPUT")
                            year_input = find_element_with_fallbacks(self.driver, wait, "YEAR_INPUT")

                            aadhar_input.clear()
                            aadhar_input.send_keys(aadhar_no)
                            year_input.clear()
                            year_input.send_keys(attempt_year)

                            search_btn = find_element_with_fallbacks(self.driver, wait, "SEARCH_BUTTON")
                            self.driver.execute_script("arguments[0].click();", search_btn)
                            time.sleep(2.0)

                            pen_res = find_element_with_fallbacks(self.driver, wait, "PEN_RESULT", timeout=6)
                            dob_res = find_element_with_fallbacks(self.driver, wait, "DOB_RESULT", timeout=3)

                            student_pen = str(pen_res.text).strip()
                            student_dob = str(dob_res.text).strip()

                            if student_pen:
                                print(f"  [✓] SUCCESS: Record located successfully.")
                                df.loc[index, 'Student PEN'] = student_pen
                                df.loc[index, 'DOB'] = student_dob
                                df.loc[index, 'Status'] = 'processed'
                                found = True

                        except (TimeoutException, NoSuchElementException) as e:
                            if not self.is_browser_alive():
                                raise InvalidSessionIdException()

                            print(f"  [i] Record not matched for birth year context: {attempt_year}")
                            try:
                                okay_btn = find_element_with_fallbacks(self.driver, wait, "OKAY_BUTTON", timeout=2)
                                okay_btn.click()
                                wait.until(EC.invisibility_of_element_located((By.CLASS_NAME, "swal2-popup")))
                                
                                modal_body = self.driver.find_element(By.ID, "exampleModal")
                                screen_path = os.path.join(config["error_dir"], f"row_{index+2}_failed_at_{attempt_year}.png")
                                modal_body.screenshot(screen_path)
                            except Exception:
                                pass

                        finally:
                            try:
                                if found or not self.is_running:
                                    pass
                                else:
                                    close_btn = find_element_with_fallbacks(self.driver, wait, "CLOSE_BUTTON", timeout=3)
                                    close_btn.click()
                                    wait.until(EC.invisibility_of_element_located((By.ID, "exampleModal")))
                            except Exception:
                                if self.is_running:
                                    if self.is_browser_alive():
                                        print("  [!] Layout realignment refresh initialized...")
                                        self.driver.refresh()
                                        find_element_with_fallbacks(self.driver, wait, "GET_PEN_LINK")
                                    else:
                                        raise InvalidSessionIdException()

                    if not found and self.is_running:
                        print(f"  [!] No matching student coordinates found. Registering as Not Found.")
                        if pd.isna(df.loc[index, 'Student PEN']) or str(df.loc[index, 'Student PEN']).strip() == "":
                            df.loc[index, 'Student PEN'] = 'Not Found'
                            df.loc[index, 'DOB'] = 'Not Found'
                        df.loc[index, 'Status'] = 'Not Found'

                    row_completed = True

                except (WebDriverException, InvalidSessionIdException, TimeoutException) as net_err:
                    if self.is_browser_alive():
                        print(f"  [~] Transient interactability issue: {net_err.__class__.__name__}. Realignment refresh...")
                        try:
                            self.driver.refresh()
                            time.sleep(1.5)
                            find_element_with_fallbacks(self.driver, wait, "GET_PEN_LINK")
                        except Exception:
                            pass
                    else:
                        recovered = self.reconnect_and_sync(config, "retrieval")
                        if recovered:
                            wait = WebDriverWait(self.driver, 20)
                        else:
                            df.loc[index, 'Status'] = 'Error'
                            row_completed = True
                            break

            try:
                df.to_excel(config["manifest_file"], index=False)
            except Exception as e:
                print(f"[⚠️] WRITEBACK FAILURE: Excel workbook is locked or inaccessible: {e}")

            time.sleep(0.5)

        processed = df['Status'].eq('processed').sum()
        not_found = df['Status'].eq('Not Found').sum()
        errors = df['Status'].eq('Error').sum()
        self.after(0, lambda p=processed, n=not_found, er=errors: self.update_r_metrics(p, n, er, "Retrieval Workflow Concluded!", 100))

        if self.driver:
            self.driver.quit()
        self.after(0, self.reset_r_buttons)

    # --- IMPORT ENGINE CORE ---
    def run_import(self, config):
        if os.path.exists(config["status_file"]):
            print(f"[i] Loading progress state from output file: '{config['status_file']}'")
            working_file = config["status_file"]
        elif os.path.exists(config["initial_file"]):
            print(f"[i] Loading initial progress manifest: '{config['initial_file']}'")
            working_file = config["initial_file"]
        else:
            print("[✗] Error: manifest template target does not exist.")
            self.after(0, self.reset_i_buttons)
            return

        print("[*] Launching browser driver instances...")
        try:
            options = webdriver.ChromeOptions()
            options.page_load_strategy = 'eager'
            self.driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
            self.driver.maximize_window()
            print("[✓] Browser initialization complete.")
        except Exception as e:
            print(f"[✗] FATAL: Failed configuring browser session: {e}")
            self.after(0, self.reset_i_buttons)
            return

        self.driver.get(config["login_url"])

        self.after(0, lambda: self.btn_i_resume.configure(state=tk.NORMAL, bg="#3b82f6"))
        self.after(0, lambda: self.lbl_i_progress.configure(text="Action Required: Complete login sequence, then click Resume."))

        self.resume_event.wait()
        self.resume_event.clear()

        if not self.is_running:
            return

        if config.get("headless_mode"):
            print("\n[~] Headless mode selected. Transferring validated credentials...")
            try:
                cookies = self.driver.get_cookies()
                local_storage = self.driver.execute_script("return { ...localStorage };")
                session_storage = self.driver.execute_script("return { ...sessionStorage };")

                self.driver.quit()

                options = webdriver.ChromeOptions()
                options.add_argument("--headless=new")
                options.add_argument("--disable-gpu")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--window-size=1920,1080")
                options.add_argument("--blink-settings=imagesEnabled=false")
                options.page_load_strategy = 'eager'

                self.driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
                self.driver.get(config["login_url"])
                self.driver.delete_all_cookies()

                for c in cookies:
                    self.driver.add_cookie(c)

                self.driver.get(config["target_url"])
                
                for k, v in local_storage.items():
                    self.driver.execute_script("window.localStorage.setItem(arguments[0], arguments[1]);", k, v)
                for k, v in session_storage.items():
                    self.driver.execute_script("window.sessionStorage.setItem(arguments[0], arguments[1]);", k, v)

                self.driver.get(config["target_url"])
                print("[✓] Headless migration successful. Executing in background!")
            except Exception as e:
                print(f"[✗] Headless migration failed: {e}. Reverting to standard headed execution.")

        try:
            df = pd.read_excel(working_file, dtype=str)
            df.columns = df.columns.str.strip()
            
            for col in ['Student PEN', 'DOB']:
                if col not in df.columns:
                    raise ValueError(f"Missing expected spreadsheet column: {col}")

            if 'Import_Status' not in df.columns:
                df['Import_Status'] = ''
            
            total_rows = len(df)
            print(f"[✓] manifest verified. Ready to process {total_rows} entries.")
        except Exception as e:
            print(f"[✗] FATAL: Error reading workbook contents: {e}")
            self.driver.quit()
            self.after(0, self.reset_i_buttons)
            return

        wait = WebDriverWait(self.driver, 10)

        for index, row in df.iterrows():
            if not self.is_running:
                break

            successes = df['Import_Status'].eq('Success').sum()
            skips = df['Import_Status'].isin(['Already Active', 'Skipped - No PEN']).sum()
            failures = df['Import_Status'].str.startswith('Failed').sum()
            
            pct = (index / total_rows) * 100
            msg = f"Import Process Tracking: Processed Row {index + 1} of {total_rows}"
            self.after(0, lambda s=successes, sk=skips, f=failures, m=msg, p=pct: self.update_i_metrics(s, sk, f, m, p))

            current_status = row.get('Import_Status')
            if current_status in ['Success', 'Already Active']:
                continue

            student_pen = str(row['Student PEN']).strip() if pd.notna(row['Student PEN']) else ""
            dob = str(row['DOB']).strip() if pd.notna(row['DOB']) else ""

            print(f"\n» [{index + 2}] Processing Target -> PEN: {student_pen} | DOB: {dob}")

            if not student_pen or student_pen in ['Not Found', 'Error Popup', 'nan', '']:
                print(f"  [!] Record Skipped: Found invalid/empty PEN entry.")
                df.loc[index, 'Import_Status'] = 'Skipped - No PEN'
                df.to_excel(config["status_file"], index=False)
                continue

            attempts = 3
            while attempts > 0 and self.is_running:
                try:
                    pen_input = find_element_with_fallbacks(self.driver, wait, "PEN_INPUT", timeout=5)
                    dob_input = find_element_with_fallbacks(self.driver, wait, "DOB_INPUT", timeout=3)

                    pen_input.clear()
                    pen_input.send_keys(student_pen)
                    dob_input.clear()
                    dob_input.send_keys(dob)

                    go_button = find_element_with_fallbacks(self.driver, wait, "GO_BUTTON", timeout=3)
                    go_button.click()

                    find_element_with_fallbacks(self.driver, wait, "STUDENT_DETAILS_CONTAINER", timeout=6)
                    time.sleep(0.3)

                    is_active = False
                    try:
                        status_elem = find_element_with_fallbacks(self.driver, wait, "ACTIVE_STATUS", timeout=2)
                        if "ACTIVE" in status_elem.text.upper() or "IMPORT" in status_elem.text.upper():
                            is_active = True
                    except (NoSuchElementException, TimeoutException):
                        page_source = self.driver.page_source.upper()
                        if "STUDENT IS CURRENTLY ACTIVE" in page_source or "ALREADY IMPORTED IN SCHOOL" in page_source:
                            is_active = True

                    if is_active:
                        print("  [i] Student status reports already ACTIVE. Skipping Import transaction.")
                        df.loc[index, 'Import_Status'] = 'Already Active'
                        self.driver.refresh()
                        find_element_with_fallbacks(self.driver, wait, "PEN_INPUT", timeout=5)
                        break

                    WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Import To')]"))
                    )

                    try:
                        eligible_class_elem = find_element_with_fallbacks(self.driver, wait, "ACTIVE_STATUS", timeout=3)
                        eligible_class_text = eligible_class_elem.text.strip()
                    except Exception:
                        eligible_class_text = ""

                    if eligible_class_text:
                        print(f"  [~] Dynamic class matching extracted -> Class: '{eligible_class_text}'")
                        class_dropdown = find_element_with_fallbacks(self.driver, wait, "CLASS_DROPDOWN", timeout=3)
                        try:
                            Select(class_dropdown).select_by_visible_text(eligible_class_text)
                        except Exception:
                            Select(class_dropdown).select_by_index(1)
                    else:
                        class_dropdown = find_element_with_fallbacks(self.driver, wait, "CLASS_DROPDOWN", timeout=3)
                        Select(class_dropdown).select_by_index(1)
                    time.sleep(0.2)

                    section = row.get('Import_Section')
                    admission_date = row.get('Admission_Date')

                    default_section, default_date = get_smart_defaults(index)
                    section = str(section).strip() if (pd.notna(section) and str(section).strip() != "") else default_section
                    admission_date = str(admission_date).strip() if (pd.notna(admission_date) and str(admission_date).strip() != "") else default_date

                    print(f"  [~] Selecting Section option: '{section}'")
                    section_dropdown = find_element_with_fallbacks(self.driver, wait, "SECTION_DROPDOWN", timeout=3)
                    Select(section_dropdown).select_by_visible_text(section)
                    time.sleep(0.2)

                    date_input = find_element_with_fallbacks(self.driver, wait, "ADMISSION_DATE_INPUT", timeout=3)
                    print(f"  [~] Setting Admission Date string: '{admission_date}'")
                    date_input.click()
                    time.sleep(0.1)
                    
                    date_input.send_keys(Keys.CONTROL + "a")
                    date_input.send_keys(Keys.BACKSPACE)
                    time.sleep(0.1)
                    date_input.send_keys(admission_date)
                    time.sleep(0.1)
                    date_input.send_keys(Keys.ESCAPE)
                    date_input.send_keys(Keys.TAB)
                    time.sleep(0.2)

                    print("  [~] Clicking UDISE+ IMPORT button...")
                    import_btn = find_element_with_fallbacks(self.driver, wait, "IMPORT_BUTTON", timeout=3)
                    self.driver.execute_script("arguments[0].click();", import_btn)

                    confirm_btn = find_element_with_fallbacks(self.driver, wait, "CONFIRM_BUTTON", timeout=4)
                    confirm_btn.click()

                    okay_btn = find_element_with_fallbacks(self.driver, wait, "OKAY_BUTTON", timeout=4)
                    okay_btn.click()

                    print(f"  [✓] Complete: Successfully imported Student PEN {student_pen}.")
                    df.loc[index, 'Import_Status'] = 'Success'
                    time.sleep(0.3)
                    break

                except StaleElementReferenceException:
                    print("  [!] Stale DOM component detected. Refreshing elements...")
                    attempts -= 1
                    time.sleep(0.2)
                except InvalidSessionIdException:
                    print("\n[✗] Browser connection broken.")
                    df.loc[index, 'Import_Status'] = 'Failed: Browser Closed'
                    df.to_excel(config["status_file"], index=False)
                    self.after(0, self.reset_ui_buttons)
                    return
                except Exception as e:
                    if self.is_browser_alive():
                        print(f"  [~] Transient interactability issue: {e.__class__.__name__}. Realignment refresh...")
                        attempts -= 1
                        self.driver.refresh()
                        time.sleep(2)
                    else:
                        recovered = self.reconnect_and_sync(config, "import")
                        if recovered:
                            wait = WebDriverWait(self.driver, 20)
                        else:
                            df.loc[index, 'Import_Status'] = 'Failed: Disconnection'
                            attempts = 0
                            break

            df.to_excel(config["status_file"], index=False)

        successes = df['Import_Status'].eq('Success').sum()
        skips = df['Import_Status'].isin(['Already Active', 'Skipped - No PEN']).sum()
        failures = df['Import_Status'].str.startswith('Failed').sum()
        self.after(0, lambda s=successes, sk=skips, f=failures: self.update_i_metrics(s, sk, f, "Automation Cycle: Complete!", 100))

        print("\n" + "=" * 70)
        print(" AUTOMATION WORKFLOW CONCLUDED.")
        print(f" Summary log registry updated at: '{config['status_file']}'")
        print("=" * 70)

        if self.driver:
            self.driver.quit()
        self.after(0, self.reset_ui_buttons)


if __name__ == "__main__":
    app = UDISEAutomationStudio()
    app.mainloop()