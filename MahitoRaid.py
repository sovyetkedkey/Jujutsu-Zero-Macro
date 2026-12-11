import json
import os
import ctypes
from ctypes import wintypes
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pynput import keyboard, mouse

APP_NAME = "JUJUTSU:ZERO Macro"
VERSION = "3.5"

# UI language options follow the 16 languages listed for Jujutsu: Zero.
LANGUAGES = {
    "English": "en", "Deutsch": "de", "Español": "es", "Français": "fr",
    "Bahasa Indonesia": "id", "Italiano": "it", "日本語": "ja", "한국어": "ko",
    "Polski": "pl", "Português": "pt", "Русский": "ru", "ไทย": "th",
    "Türkçe": "tr", "Tiếng Việt": "vi", "简体中文": "zh-CN", "繁體中文": "zh-TW"
}
# Compact UI glossary. Untranslated technical/error text safely falls back to English.
I18N = {
'en': {'Macro':'Macro','Settings':'Settings','Recording controls':'Recording controls','Start recording':'Start recording','Stop recording':'Stop recording','Clear recording':'Clear recording','Save JSON':'Save JSON','Load JSON':'Load JSON','Recording options':'Recording options','Mouse movement (X/Y)':'Mouse movement (X/Y)','Left/right/middle click':'Left/right/middle click','Mouse wheel':'Mouse wheel','Keyboard keys':'Keyboard keys','Playback':'Playback','Infinite loop':'Infinite loop','Playback speed:':'Playback speed:','Play macro':'Play macro','Stop playback':'Stop playback','Hotkeys: F1 record / F2 stop / F5 play / F6 halt':'Hotkeys: F1 record / F2 stop / F5 play / F6 halt','Mouse movement speed:':'Mouse movement speed:','Status':'Status','Actions':'Actions','Assigned key':'Assigned key','Change':'Change','Reset default keys':'Reset default keys','Game key binds':'Game key binds','Language:':'Language:','Ready':'Ready','Not yet loaded':'No recording loaded','Record started':'Recording started','Recording cleared':'Recording cleared','Playback started':'Macro is playing','Stopped':'Stopped','Playback finished':'Playback completed / stopped','Start by creating a recording first.':'Create a recording first.','No recording to play. Record or load a JSON file first.':'No recording to play. Record or load a JSON file first.','This setting changes only the playback speed of recorded mouse movement. It does not change physical mouse DPI.':'This setting changes only the playback speed of recorded mouse movement. It does not change physical mouse DPI.'},
'es': {'Macro':'Macro','Settings':'Ajustes','Recording controls':'Controles de grabación','Start recording':'Iniciar grabación','Stop recording':'Detener grabación','Clear recording':'Borrar grabación','Save JSON':'Guardar JSON','Load JSON':'Cargar JSON','Recording options':'Opciones de grabación','Mouse movement (X/Y)':'Movimiento del ratón (X/Y)','Left/right/middle click':'Clic izquierdo/derecho/central','Mouse wheel':'Rueda del ratón','Keyboard keys':'Teclas del teclado','Playback':'Reproducción','Infinite loop':'Bucle infinito','Playback speed:':'Velocidad de reproducción:','Play macro':'Reproducir macro','Stop playback':'Detener reproducción','Mouse movement speed:':'Velocidad del movimiento del ratón:','Status':'Estado','Actions':'Acciones','Assigned key':'Tecla asignada','Change':'Cambiar','Reset default keys':'Restablecer teclas predeterminadas','Game key binds':'Asignaciones de teclas del juego','Language:':'Idioma:','Ready':'Listo','Not yet loaded':'No hay grabación cargada'},
'pt': {'Macro':'Macro','Settings':'Configurações','Recording controls':'Controles de gravação','Start recording':'Iniciar gravação','Stop recording':'Parar gravação','Clear recording':'Limpar gravação','Save JSON':'Salvar JSON','Load JSON':'Carregar JSON','Recording options':'Opções de gravação','Mouse movement (X/Y)':'Movimento do mouse (X/Y)','Left/right/middle click':'Clique esquerdo/direito/meio','Mouse wheel':'Roda do mouse','Keyboard keys':'Teclas do teclado','Playback':'Reprodução','Infinite loop':'Repetição infinita','Playback speed:':'Velocidade de reprodução:','Play macro':'Reproduzir macro','Stop playback':'Parar reprodução','Mouse movement speed:':'Velocidade do movimento do mouse:','Status':'Status','Actions':'Ações','Assigned key':'Tecla atribuída','Change':'Alterar','Reset default keys':'Restaurar teclas padrão','Game key binds':'Teclas do jogo','Language:':'Idioma:','Ready':'Pronto','Not yet loaded':'Nenhuma gravação carregada'},
'fr': {'Macro':'Macro','Settings':'Paramètres','Recording controls':'Commandes d’enregistrement','Start recording':'Démarrer l’enregistrement','Stop recording':'Arrêter l’enregistrement','Clear recording':'Effacer l’enregistrement','Save JSON':'Enregistrer JSON','Load JSON':'Charger JSON','Recording options':'Options d’enregistrement','Mouse movement (X/Y)':'Mouvement de la souris (X/Y)','Left/right/middle click':'Clic gauche/droit/central','Mouse wheel':'Molette de la souris','Keyboard keys':'Touches du clavier','Playback':'Lecture','Infinite loop':'Boucle infinie','Playback speed:':'Vitesse de lecture :','Play macro':'Lancer la macro','Stop playback':'Arrêter la lecture','Mouse movement speed:':'Vitesse du mouvement de la souris :','Status':'État','Actions':'Actions','Assigned key':'Touche attribuée','Change':'Modifier','Reset default keys':'Rétablir les touches par défaut','Game key binds':'Raccourcis du jeu','Language:':'Langue :','Ready':'Prêt','Not yet loaded':'Aucun enregistrement chargé'},
'de': {'Macro':'Makro','Settings':'Einstellungen','Recording controls':'Aufnahmesteuerung','Start recording':'Aufnahme starten','Stop recording':'Aufnahme stoppen','Clear recording':'Aufnahme löschen','Save JSON':'JSON speichern','Load JSON':'JSON laden','Recording options':'Aufnahmeoptionen','Mouse movement (X/Y)':'Mausbewegung (X/Y)','Left/right/middle click':'Linker/rechter/mittlerer Klick','Mouse wheel':'Mausrad','Keyboard keys':'Tastaturtasten','Playback':'Wiedergabe','Infinite loop':'Endlosschleife','Playback speed:':'Wiedergabegeschwindigkeit:','Play macro':'Makro abspielen','Stop playback':'Wiedergabe stoppen','Mouse movement speed:':'Mausbewegungsgeschwindigkeit:','Status':'Status','Actions':'Aktionen','Assigned key':'Zugewiesene Taste','Change':'Ändern','Reset default keys':'Standardtasten zurücksetzen','Game key binds':'Spiel-Tastenbelegung','Language:':'Sprache:','Ready':'Bereit','Not yet loaded':'Keine Aufnahme geladen'},
'id': {'Macro':'Makro','Settings':'Pengaturan','Recording controls':'Kontrol rekaman','Start recording':'Mulai merekam','Stop recording':'Berhenti merekam','Clear recording':'Hapus rekaman','Save JSON':'Simpan JSON','Load JSON':'Muat JSON','Recording options':'Opsi rekaman','Mouse movement (X/Y)':'Gerakan mouse (X/Y)','Left/right/middle click':'Klik kiri/kanan/tengah','Mouse wheel':'Roda mouse','Keyboard keys':'Tombol keyboard','Playback':'Pemutaran','Infinite loop':'Pengulangan tanpa henti','Playback speed:':'Kecepatan pemutaran:','Play macro':'Jalankan makro','Stop playback':'Hentikan pemutaran','Mouse movement speed:':'Kecepatan gerakan mouse:','Status':'Status','Actions':'Aksi','Assigned key':'Tombol yang ditetapkan','Change':'Ubah','Reset default keys':'Atur ulang tombol bawaan','Game key binds':'Pemetaan tombol game','Language:':'Bahasa:','Ready':'Siap','Not yet loaded':'Belum ada rekaman'},
'it': {'Macro':'Macro','Settings':'Impostazioni','Recording controls':'Controlli registrazione','Start recording':'Avvia registrazione','Stop recording':'Ferma registrazione','Clear recording':'Cancella registrazione','Save JSON':'Salva JSON','Load JSON':'Carica JSON','Recording options':'Opzioni registrazione','Mouse movement (X/Y)':'Movimento mouse (X/Y)','Left/right/middle click':'Clic sinistro/destro/centrale','Mouse wheel':'Rotellina del mouse','Keyboard keys':'Tasti della tastiera','Playback':'Riproduzione','Infinite loop':'Ciclo infinito','Playback speed:':'Velocità di riproduzione:','Play macro':'Avvia macro','Stop playback':'Ferma riproduzione','Mouse movement speed:':'Velocità movimento mouse:','Status':'Stato','Actions':'Azioni','Assigned key':'Tasto assegnato','Change':'Modifica','Reset default keys':'Ripristina tasti predefiniti','Game key binds':'Tasti del gioco','Language:':'Lingua:','Ready':'Pronto','Not yet loaded':'Nessuna registrazione caricata'},
'ja': {'Macro':'マクロ','Settings':'設定','Recording controls':'録画コントロール','Start recording':'録画開始','Stop recording':'録画停止','Clear recording':'録画を消去','Save JSON':'JSONを保存','Load JSON':'JSONを読み込む','Recording options':'録画オプション','Mouse movement (X/Y)':'マウス移動 (X/Y)','Left/right/middle click':'左/右/中央クリック','Mouse wheel':'マウスホイール','Keyboard keys':'キーボードキー','Playback':'再生','Infinite loop':'無限ループ','Playback speed:':'再生速度:','Play macro':'マクロを再生','Stop playback':'再生停止','Mouse movement speed:':'マウス移動速度:','Status':'状態','Actions':'アクション','Assigned key':'割り当てキー','Change':'変更','Reset default keys':'既定のキーに戻す','Game key binds':'ゲームキー設定','Language:':'言語:','Ready':'準備完了','Not yet loaded':'録画が読み込まれていません'},
'ko': {'Macro':'매크로','Settings':'설정','Recording controls':'녹화 제어','Start recording':'녹화 시작','Stop recording':'녹화 중지','Clear recording':'녹화 삭제','Save JSON':'JSON 저장','Load JSON':'JSON 불러오기','Recording options':'녹화 옵션','Mouse movement (X/Y)':'마우스 이동 (X/Y)','Left/right/middle click':'왼쪽/오른쪽/가운데 클릭','Mouse wheel':'마우스 휠','Keyboard keys':'키보드 키','Playback':'재생','Infinite loop':'무한 반복','Playback speed:':'재생 속도:','Play macro':'매크로 재생','Stop playback':'재생 중지','Mouse movement speed:':'마우스 이동 속도:','Status':'상태','Actions':'동작','Assigned key':'지정된 키','Change':'변경','Reset default keys':'기본 키 재설정','Game key binds':'게임 키 설정','Language:':'언어:','Ready':'준비','Not yet loaded':'녹화가 없습니다'},
'pl': {'Macro':'Makro','Settings':'Ustawienia','Recording controls':'Sterowanie nagrywaniem','Start recording':'Rozpocznij nagrywanie','Stop recording':'Zatrzymaj nagrywanie','Clear recording':'Wyczyść nagranie','Save JSON':'Zapisz JSON','Load JSON':'Wczytaj JSON','Recording options':'Opcje nagrywania','Mouse movement (X/Y)':'Ruch myszy (X/Y)','Left/right/middle click':'Kliknięcie lewym/prawym/środkowym','Mouse wheel':'Kółko myszy','Keyboard keys':'Klawisze','Playback':'Odtwarzanie','Infinite loop':'Pętla bez końca','Playback speed:':'Prędkość odtwarzania:','Play macro':'Odtwórz makro','Stop playback':'Zatrzymaj odtwarzanie','Mouse movement speed:':'Prędkość ruchu myszy:','Status':'Status','Actions':'Akcje','Assigned key':'Przypisany klawisz','Change':'Zmień','Reset default keys':'Przywróć domyślne klawisze','Game key binds':'Klawisze gry','Language:':'Język:','Ready':'Gotowe','Not yet loaded':'Brak wczytanego nagrania'},
'ru': {'Macro':'Макрос','Settings':'Настройки','Recording controls':'Управление записью','Start recording':'Начать запись','Stop recording':'Остановить запись','Clear recording':'Очистить запись','Save JSON':'Сохранить JSON','Load JSON':'Загрузить JSON','Recording options':'Параметры записи','Mouse movement (X/Y)':'Движение мыши (X/Y)','Left/right/middle click':'Левая/правая/средняя кнопка','Mouse wheel':'Колесо мыши','Keyboard keys':'Клавиши клавиатуры','Playback':'Воспроизведение','Infinite loop':'Бесконечный цикл','Playback speed:':'Скорость воспроизведения:','Play macro':'Запустить макрос','Stop playback':'Остановить воспроизведение','Mouse movement speed:':'Скорость движения мыши:','Status':'Статус','Actions':'Действия','Assigned key':'Назначенная клавиша','Change':'Изменить','Reset default keys':'Сбросить клавиши','Game key binds':'Клавиши игры','Language:':'Язык:','Ready':'Готово','Not yet loaded':'Запись не загружена'},
'th': {'Macro':'มาโคร','Settings':'การตั้งค่า','Recording controls':'ควบคุมการบันทึก','Start recording':'เริ่มบันทึก','Stop recording':'หยุดบันทึก','Clear recording':'ล้างการบันทึก','Save JSON':'บันทึก JSON','Load JSON':'โหลด JSON','Recording options':'ตัวเลือกการบันทึก','Mouse movement (X/Y)':'การเคลื่อนเมาส์ (X/Y)','Left/right/middle click':'คลิกซ้าย/ขวา/กลาง','Mouse wheel':'ล้อเมาส์','Keyboard keys':'ปุ่มคีย์บอร์ด','Playback':'เล่นซ้ำ','Infinite loop':'วนซ้ำไม่สิ้นสุด','Playback speed:':'ความเร็วการเล่น:','Play macro':'เล่นมาโคร','Stop playback':'หยุดเล่น','Mouse movement speed:':'ความเร็วเมาส์:','Status':'สถานะ','Actions':'การกระทำ','Assigned key':'ปุ่มที่กำหนด','Change':'เปลี่ยน','Reset default keys':'คืนค่าปุ่มเริ่มต้น','Game key binds':'ปุ่มควบคุมเกม','Language:':'ภาษา:','Ready':'พร้อม','Not yet loaded':'ยังไม่มีการบันทึก'},
'tr': {'Macro':'Makro','Settings':'Ayarlar','Recording controls':'Kayıt işlemleri','Start recording':'Kaydı Başlat','Stop recording':'Kaydı Bitir','Clear recording':'Kaydı Temizle','Save JSON':'JSON Kaydet','Load JSON':'JSON Yükle','Recording options':'Kayıt seçenekleri','Mouse movement (X/Y)':'Fare hareketleri (X/Y)','Left/right/middle click':'Sol/sağ/orta tıklama','Mouse wheel':'Fare tekerleği','Keyboard keys':'Klavye tuşları','Playback':'Oynatma','Infinite loop':'Sonsuz döngü','Playback speed:':'Oynatma hızı:','Play macro':'Makroyu Oynat','Stop playback':'Oynatmayı Durdur','Mouse movement speed:':'Fare hareket hızı:','Status':'Durum','Actions':'Aksiyon','Assigned key':'Atanan tuş','Change':'Değiştir','Reset default keys':'Varsayılan tuşlara dön','Game key binds':'Oyun tuşları','Language:':'Dil:','Ready':'Hazır','Not yet loaded':'Henüz kayıt yüklenmedi'},
'vi': {'Macro':'Macro','Settings':'Cài đặt','Recording controls':'Điều khiển ghi','Start recording':'Bắt đầu ghi','Stop recording':'Dừng ghi','Clear recording':'Xóa bản ghi','Save JSON':'Lưu JSON','Load JSON':'Tải JSON','Recording options':'Tùy chọn ghi','Mouse movement (X/Y)':'Di chuyển chuột (X/Y)','Left/right/middle click':'Nhấp trái/phải/giữa','Mouse wheel':'Con lăn chuột','Keyboard keys':'Phím bàn phím','Playback':'Phát lại','Infinite loop':'Lặp vô hạn','Playback speed:':'Tốc độ phát:','Play macro':'Chạy macro','Stop playback':'Dừng phát','Mouse movement speed:':'Tốc độ di chuyển chuột:','Status':'Trạng thái','Actions':'Thao tác','Assigned key':'Phím đã gán','Change':'Thay đổi','Reset default keys':'Đặt lại phím mặc định','Game key binds':'Phím trong game','Language:':'Ngôn ngữ:','Ready':'Sẵn sàng','Not yet loaded':'Chưa tải bản ghi'},
'zh-CN': {'Macro':'宏','Settings':'设置','Recording controls':'录制控制','Start recording':'开始录制','Stop recording':'停止录制','Clear recording':'清除录制','Save JSON':'保存 JSON','Load JSON':'加载 JSON','Recording options':'录制选项','Mouse movement (X/Y)':'鼠标移动 (X/Y)','Left/right/middle click':'左键/右键/中键','Mouse wheel':'鼠标滚轮','Keyboard keys':'键盘按键','Playback':'回放','Infinite loop':'无限循环','Playback speed:':'回放速度：','Play macro':'播放宏','Stop playback':'停止回放','Mouse movement speed:':'鼠标移动速度：','Status':'状态','Actions':'操作','Assigned key':'已分配按键','Change':'更改','Reset default keys':'恢复默认按键','Game key binds':'游戏按键绑定','Language:':'语言：','Ready':'就绪','Not yet loaded':'尚未加载录制'},
'zh-TW': {'Macro':'巨集','Settings':'設定','Recording controls':'錄製控制','Start recording':'開始錄製','Stop recording':'停止錄製','Clear recording':'清除錄製','Save JSON':'儲存 JSON','Load JSON':'載入 JSON','Recording options':'錄製選項','Mouse movement (X/Y)':'滑鼠移動 (X/Y)','Left/right/middle click':'左鍵/右鍵/中鍵','Mouse wheel':'滑鼠滾輪','Keyboard keys':'鍵盤按鍵','Playback':'播放','Infinite loop':'無限循環','Playback speed:':'播放速度：','Play macro':'播放巨集','Stop playback':'停止播放','Mouse movement speed:':'滑鼠移動速度：','Status':'狀態','Actions':'動作','Assigned key':'已指派按鍵','Change':'變更','Reset default keys':'重設預設按鍵','Game key binds':'遊戲按鍵設定','Language:':'語言：','Ready':'就緒','Not yet loaded':'尚未載入錄製'}
}

DEFAULT_BINDS = {
    "Dash": "Q", "Block": "G", "Skill 1": "R", "Skill 2": "V",
    "Skill 3": "F", "Cursed Technique 1": "1",
    "Cursed Technique 2": "2", "Normal Attack": "M1"
}

# Windows SendInput mouse support. Some games do not accept pynput mouse events.
ULONG_PTR = ctypes.c_size_t
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG),
                ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]
class INPUT_UNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT)]
class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", INPUT_UNION)]

def win_mouse_input(flags, mouse_data=0):
    inp = INPUT()
    inp.type = 0  # INPUT_MOUSE
    inp.mi = MOUSEINPUT(0, 0, mouse_data, flags, 0, 0)
    sent = ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
    if sent != 1:
        raise ctypes.WinError()


class MacroApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{VERSION}")
        self.root.geometry("900x720")
        self.root.minsize(780, 620)
        try:
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass
        self._configure_theme()
        self.binds = self._load_binds()
        self.language = tk.StringVar(value=self._load_language())

        self.events = []
        self.recording = False
        self.playing = False
        self.loop_enabled = tk.BooleanVar(value=True)
        self.move_enabled = tk.BooleanVar(value=True)
        self.keyboard_enabled = tk.BooleanVar(value=True)
        self.mouse_buttons_enabled = tk.BooleanVar(value=True)
        self.scroll_enabled = tk.BooleanVar(value=True)
        self.speed = tk.DoubleVar(value=1.0)
        self.mouse_move_speed = tk.DoubleVar(value=4.0)
        self.move_interval = tk.DoubleVar(value=0.015)
        self.stop_event = threading.Event()
        self.lock = threading.Lock()
        self.last_move_time = 0.0
        self.last_move_pos = None
        self.k_controller = keyboard.Controller()
        self.m_controller = mouse.Controller()
        self.k_listener = None
        self.m_listener = None
        self.worker = None
        self.status = tk.StringVar(value="Ready")
        self.file_label = tk.StringVar(value="No recording loaded")

        self._build_ui()
        self.root.title(f"{APP_NAME} v{VERSION}")
        self._start_listeners()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _configure_theme(self):
        # Visual language inspired by Roblox Jujutsu: Zero's in-game RPG menus:
        # dark metallic panels, silver borders, muted gold and cursed-energy accents.
        self.root.configure(bg="#0d1118")
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background="#171d27", foreground="#e8ebf0",
                        fieldbackground="#222b37", bordercolor="#596575",
                        font=("Segoe UI", 10))
        style.configure("TFrame", background="#171d27")
        style.configure("TLabel", background="#171d27", foreground="#e8ebf0")
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"),
                        foreground="#f4f1e8", background="#111720")
        style.configure("Sub.TLabel", foreground="#aeb7c3", background="#111720")
        style.configure("TLabelframe", background="#1a222d", foreground="#d7bd7a",
                        bordercolor="#697585", relief="solid")
        style.configure("TLabelframe.Label", background="#1a222d",
                        foreground="#d7bd7a", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", background="#303b49", foreground="#f1f2f4",
                        padding=(12, 8), borderwidth=1, bordercolor="#667383")
        style.map("TButton", background=[("active", "#46566a"), ("disabled", "#252c36")],
                  foreground=[("disabled", "#87909d")])
        style.configure("Accent.TButton", background="#68518b", foreground="#ffffff",
                        font=("Segoe UI", 10, "bold"), bordercolor="#a38bc6")
        style.map("Accent.TButton", background=[("active", "#8065a8")])
        style.configure("TCheckbutton", background="#1a222d", foreground="#e8ebf0")
        style.map("TCheckbutton", background=[("active", "#1a222d")],
                  foreground=[("disabled", "#87909d")])
        style.configure("TNotebook", background="#0d1118", borderwidth=0)
        style.configure("TNotebook.Tab", background="#252f3b", foreground="#c8d0da",
                        padding=(20, 10), borderwidth=1)
        style.map("TNotebook.Tab", background=[("selected", "#68518b"), ("active", "#3a4655")],
                  foreground=[("selected", "#ffffff")])
        style.configure("TScale", background="#1a222d", troughcolor="#303b49")
        style.configure("TSeparator", background="#566272")

    def _config_path(self):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        folder = os.path.join(base, "JujutsuZeroMacro")
        os.makedirs(folder, exist_ok=True)
        return os.path.join(folder, "settings.json")

    def _load_binds(self):
        data = dict(DEFAULT_BINDS)
        try:
            with open(self._config_path(), "r", encoding="utf-8") as f:
                saved = json.load(f).get("binds", {})
            legacy_names = {"Skill 1": "Yetenek 1", "Skill 2": "Yetenek 2",
                            "Skill 3": "Yetenek 3", "Cursed Technique 1": "Birinci lanetli teknik",
                            "Cursed Technique 2": "İkinci lanetli teknik", "Normal Attack": "Normal saldırı"}
            for name in data:
                value = saved.get(name, saved.get(legacy_names.get(name, "")))
                if isinstance(value, str) and value.strip(): data[name] = value.upper()
        except Exception: pass
        return data

    def _load_language(self):
        try:
            with open(self._config_path(), "r", encoding="utf-8") as f:
                code = json.load(f).get("language", "en")
            return next((name for name, value in LANGUAGES.items() if value == code), "English")
        except Exception:
            return "English"

    def _save_settings(self):
        path = self._config_path()
        try:
            current = {}
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f: current = json.load(f)
            current["binds"] = self.binds
            current["language"] = LANGUAGES.get(self.language.get(), "en")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(current, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Settings error", str(e))

    def tr(self, text):
        code = LANGUAGES.get(self.language.get(), "en")
        return I18N.get(code, I18N["en"]).get(text, I18N["en"].get(text, text))

    def _apply_language(self, *_):
        self._save_settings()
        code = LANGUAGES.get(self.language.get(), "en")
        translations = I18N.get(code, I18N["en"])
        def walk(widget):
            original = getattr(widget, "_i18n_original_text", None)
            try:
                if original is None:
                    original = widget.cget("text")
                    widget._i18n_original_text = original
                if original and original in translations:
                    widget.configure(text=translations[original])
            except Exception:
                pass
            try:
                for child in widget.winfo_children(): walk(child)
            except Exception:
                pass
        walk(self.root)
        self.root.title(f"{APP_NAME} v{VERSION} — {self.language.get()}")
        try:
            tabs = self.root.winfo_children()[0].winfo_children()[2]
            tabs.tab(0, text=f"  {translations.get('Macro', 'Macro')}  ")
            tabs.tab(1, text=f"  {translations.get('Settings', 'Settings')}  ")
        except Exception:
            pass

    def _save_binds(self):
        self._save_settings()

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        language_bar = ttk.Frame(outer)
        language_bar.pack(fill="x", pady=(0, 8))
        ttk.Label(language_bar, text="Language:").pack(side="left", padx=(2, 8))
        language_box = ttk.Combobox(language_bar, textvariable=self.language, values=list(LANGUAGES.keys()),
                                    state="readonly", width=22)
        language_box.pack(side="left")
        language_box.bind("<<ComboboxSelected>>", self._apply_language)

        # Compact title banner echoing the game's metallic RPG menu panels.
        banner = tk.Canvas(outer, height=104, bg="#111720", highlightthickness=1,
                           highlightbackground="#647181", bd=0)
        banner.pack(fill="x", pady=(0, 15))
        banner.create_rectangle(0, 0, 8, 104, fill="#9b7bc2", outline="")
        banner.create_line(20, 82, 880, 82, fill="#6c7786", width=1)
        banner.create_polygon(30, 26, 44, 12, 58, 26, 44, 40,
                              fill="#8d6bb4", outline="#d7bd7a", width=2)
        banner.create_text(76, 33, anchor="w", text="JUJUTSU: ZERO",
                           fill="#f2efe7", font=("Segoe UI", 22, "bold"))
        banner.create_text(78, 62, anchor="w", text="COMBAT MACRO  /  RAID CONTROL",
                           fill="#b4bdc9", font=("Segoe UI", 9, "bold"))
        banner.create_text(858, 32, anchor="e", text=f"v{VERSION}",
                           fill="#d7bd7a", font=("Segoe UI", 10, "bold"))
        banner.create_text(858, 61, anchor="e", text="FAN-MADE TOOL",
                           fill="#8e9aaa", font=("Segoe UI", 8))
        tabs = ttk.Notebook(outer)
        tabs.pack(fill="both", expand=True)
        main = ttk.Frame(tabs, padding=14); settings = ttk.Frame(tabs, padding=14)
        tabs.add(main, text="  Macro  "); tabs.add(settings, text="  Settings  ")

        actions = ttk.LabelFrame(main, text="Recording controls", padding=12); actions.pack(fill="x", pady=(0, 10))
        row = ttk.Frame(actions); row.pack(fill="x")
        ttk.Button(row, text="Start recording", style="Accent.TButton", command=self.start_recording).pack(side="left", padx=(0, 7))
        ttk.Button(row, text="Stop recording", command=self.stop_recording).pack(side="left", padx=4)
        ttk.Button(row, text="Clear recording", command=self.clear_recording).pack(side="left", padx=4)
        ttk.Button(row, text="Save JSON", command=self.save_file).pack(side="left", padx=4)
        ttk.Button(row, text="Load JSON", command=self.load_file).pack(side="left", padx=4)

        opts = ttk.LabelFrame(main, text="Recording options", padding=12); opts.pack(fill="x", pady=5)
        grid = ttk.Frame(opts); grid.pack(fill="x")
        for i, (label, var) in enumerate([
            ("Mouse movement (X/Y)", self.move_enabled), ("Left/right/middle click", self.mouse_buttons_enabled),
            ("Mouse wheel", self.scroll_enabled), ("Keyboard keys", self.keyboard_enabled)]):
            ttk.Checkbutton(grid, text=label, variable=var).grid(row=i//2, column=i%2, sticky="w", padx=8, pady=5)

        playback = ttk.LabelFrame(main, text="Playback", padding=12); playback.pack(fill="x", pady=10)
        r1 = ttk.Frame(playback); r1.pack(fill="x")
        ttk.Checkbutton(r1, text="Infinite loop", variable=self.loop_enabled).pack(side="left")
        ttk.Label(r1, text="Playback speed:").pack(side="left", padx=(24, 8))
        ttk.Scale(r1, from_=0.25, to=3.0, variable=self.speed, orient="horizontal", length=210).pack(side="left")
        self.speed_label = ttk.Label(r1, text="1.00x"); self.speed_label.pack(side="left", padx=8)
        self.speed.trace_add("write", self._update_speed_label)
        r2 = ttk.Frame(playback); r2.pack(fill="x", pady=(12, 0))
        ttk.Button(r2, text="Play macro", style="Accent.TButton", command=self.start_playback).pack(side="left", padx=(0, 7))
        ttk.Button(r2, text="Stop playback", command=self.stop_playback).pack(side="left", padx=4)
        ttk.Label(r2, text="Hotkeys: F1 record / F2 stop / F5 play / F6 stop", style="Sub.TLabel").pack(side="left", padx=15)
        r3 = ttk.Frame(playback); r3.pack(fill="x", pady=(14, 0))
        ttk.Label(r3, text="Mouse movement speed:").pack(side="left")
        ttk.Scale(r3, from_=0.5, to=10.0, variable=self.mouse_move_speed, orient="horizontal", length=250).pack(side="left", padx=(8, 6))
        self.mouse_speed_label = ttk.Label(r3, text="4.00x")
        self.mouse_speed_label.pack(side="left")
        self.mouse_move_speed.trace_add("write", self._update_mouse_speed_label)
        ttk.Label(playback, text="This setting changes only the playback speed of recorded mouse movement. It does not change physical mouse DPI.", style="Sub.TLabel", wraplength=760).pack(anchor="w", pady=(8, 0))

        info = ttk.LabelFrame(main, text="Status", padding=12); info.pack(fill="both", expand=True, pady=(5, 0))
        ttk.Label(info, textvariable=self.file_label).pack(anchor="w")
        self.count_label = ttk.Label(info, text="Events: 0"); self.count_label.pack(anchor="w", pady=5)
        ttk.Label(info, textvariable=self.status, foreground="#c9a7ff").pack(anchor="w", pady=4)
        ttk.Label(info, text="Recordings are saved as JSON. Mouse coordinates may be affected if the game window position or resolution changes.", style="Sub.TLabel", wraplength=780).pack(anchor="w", pady=(8, 0))

        ttk.Label(settings, text="Game key binds", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(settings, text="To change an action key, select Change beside it. Changes are saved automatically and applied during playback.", style="Sub.TLabel", wraplength=760).pack(anchor="w", pady=(5, 14))
        self.bind_rows = {}
        table = ttk.Frame(settings); table.pack(fill="x")
        ttk.Label(table, text="ACTIONS", foreground="#aab3c5").grid(row=0, column=0, sticky="w", padx=8, pady=7)
        ttk.Label(table, text="ASSIGNED KEY", foreground="#aab3c5").grid(row=0, column=1, sticky="w", padx=8, pady=7)
        ttk.Label(table, text="", foreground="#aab3c5").grid(row=0, column=2)
        for i, name in enumerate(DEFAULT_BINDS, start=1):
            ttk.Separator(table).grid(row=i*2-1, column=0, columnspan=3, sticky="ew", pady=2)
            ttk.Label(table, text=name).grid(row=i*2, column=0, sticky="w", padx=8, pady=7)
            val = tk.StringVar(value=self.binds[name]); self.bind_rows[name] = val
            ttk.Label(table, textvariable=val, font=("Segoe UI", 11, "bold"), foreground="#d4baff").grid(row=i*2, column=1, sticky="w", padx=8)
            ttk.Button(table, text="Change", command=lambda n=name: self._change_bind(n)).grid(row=i*2, column=2, padx=8, pady=4)
        ttk.Button(settings, text="Reset default keys", command=self._reset_binds).pack(anchor="w", pady=18)
        ttk.Label(settings, text="Note: Normal Attack M1 uses the left mouse button by default. Other actions use keyboard keys. Macro control hotkeys are never recorded.", style="Sub.TLabel", wraplength=760).pack(anchor="w")

    def _change_bind(self, action):
        current = self.binds[action]
        prompt = "Enter a new key (e.g. E, Space, Shift, M1, M2 or M3):"
        value = simpledialog.askstring("Assign key", f"{action}\nCurrent: {current}\n\n{prompt}", parent=self.root)
        if value is None: return
        value = value.strip().upper()
        allowed = {"SPACE", "SHIFT", "CTRL", "ALT", "TAB", "M1", "M2", "M3"}
        if action == "Normal Attack":
            if value not in ("M1", "M2", "M3"):
                messagebox.showwarning("Invalid key", "Choose M1, M2 or M3 for Normal Attack.")
                return
        elif not ((len(value) == 1 and value.isalnum()) or value in {"SPACE", "SHIFT", "CTRL", "ALT", "TAB"}):
            messagebox.showwarning("Invalid key", "Use a single character or Space, Shift, Ctrl, Alt or Tab.")
            return
        for other, assigned in self.binds.items():
            if other != action and assigned == value:
                messagebox.showwarning("Key already assigned", f"{value} is already assigned to {other}.")
                return
        self.binds[action] = value; self.bind_rows[action].set(value)
        try: self._save_binds()
        except Exception as e: messagebox.showerror("Could not save settings", str(e))

    def _reset_binds(self):
        self.binds = dict(DEFAULT_BINDS)
        for name, value in self.binds.items(): self.bind_rows[name].set(value)
        self._save_binds()

    def _update_speed_label(self, *_):
        self.speed_label.config(text=f"{self.speed.get():.2f}x")

    def _update_mouse_speed_label(self, *_):
        self.mouse_speed_label.config(text=f"{self.mouse_move_speed.get():.2f}x")

    def _set_status(self, msg):
        self.root.after(0, self.status.set, self.tr(msg))

    def _refresh_count(self):
        self.root.after(0, self.count_label.config, {"text": f"Events: {len(self.events)}"})

    def _start_listeners(self):
        self.k_listener = keyboard.Listener(on_press=self._on_key_press, on_release=self._on_key_release)
        self.m_listener = mouse.Listener(on_move=self._on_move, on_click=self._on_click, on_scroll=self._on_scroll)
        self.k_listener.start()
        self.m_listener.start()

    def _stamp(self, kind, **data):
        if not self.recording:
            return
        with self.lock:
            self.events.append({"t": max(0.0, time.perf_counter() - self.record_start),
                                "type": kind, **data})
        self._refresh_count()

    @staticmethod
    def _key_name(key):
        try:
            if isinstance(key, keyboard.KeyCode):
                return {"kind": "char", "value": key.char}
            return {"kind": "special", "value": key.name}
        except Exception:
            return None

    @staticmethod
    def _key_from_data(data):
        if data["kind"] == "char":
            return data["value"]
        return getattr(keyboard.Key, data["value"], None)

    def _on_key_press(self, key):
        # Global control keys are deliberately intercepted and never enter the macro.
        hotkeys = {
            keyboard.Key.f1: self.start_recording,
            keyboard.Key.f2: self.stop_recording,
            keyboard.Key.f5: self.start_playback,
            keyboard.Key.f6: self.stop_playback,
        }
        action = hotkeys.get(key)
        if action is not None:
            self.root.after(0, action)
            return
        if self.recording and self.keyboard_enabled.get():
            data = self._key_name(key)
            if data and data.get("value") not in ("f1", "f2", "f5", "f6"):
                self._stamp("key_down", key=data)

    def _on_key_release(self, key):
        # Never record any of the four global control keys, including key-up.
        if key in (keyboard.Key.f1, keyboard.Key.f2, keyboard.Key.f5, keyboard.Key.f6):
            return
        if self.recording and self.keyboard_enabled.get():
            data = self._key_name(key)
            if data and data.get("value") not in ("f1", "f2", "f5", "f6"):
                self._stamp("key_up", key=data)

    def _on_move(self, x, y):
        if not self.recording or not self.move_enabled.get():
            return
        now = time.perf_counter()
        interval = max(0.005, float(self.move_interval.get()))
        pos = (int(x), int(y))
        if now - self.last_move_time < interval and self.last_move_pos is not None:
            if abs(pos[0]-self.last_move_pos[0]) + abs(pos[1]-self.last_move_pos[1]) < 4:
                return
        self.last_move_time = now
        self.last_move_pos = pos
        self._stamp("move", x=pos[0], y=pos[1])

    def _on_click(self, x, y, button, pressed):
        if self.recording and self.mouse_buttons_enabled.get():
            self._stamp("click", x=int(x), y=int(y), button=str(button).split(".")[-1],
                        pressed=bool(pressed))

    def _on_scroll(self, x, y, dx, dy):
        if self.recording and self.scroll_enabled.get():
            self._stamp("scroll", x=int(x), y=int(y), dx=int(dx), dy=int(dy))

    def start_recording(self):
        if self.playing:
            self.stop_playback()
        with self.lock:
            self.events = []
            self.record_start = time.perf_counter()
            self.last_move_time = 0.0
            self.last_move_pos = None
        self.recording = True
        self.file_label.set("New recording (not saved yet)")
        self._set_status("Recording started")
        self._refresh_count()

    def stop_recording(self):
        if self.recording:
            self.recording = False
            self._set_status(f"Recording complete: {len(self.events)} events")
            self._refresh_count()

    def clear_recording(self):
        self.stop_recording()
        self.stop_playback()
        self.events = []
        self.file_label.set("No recording loaded")
        self._refresh_count()
        self._set_status("Recording cleared")

    def save_file(self):
        if not self.events:
            messagebox.showinfo("Information", "Create a recording first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json",
                    filetypes=[("MahitoRaid kayıtları", "*.json")], initialfile="mahito_raid_macro.json")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"version": VERSION, "events": self.events}, f, ensure_ascii=False, indent=2)
            self.file_label.set(os.path.basename(path))
            self._set_status("Recording saved to JSON")
        except Exception as e:
            messagebox.showerror("Recording error", str(e))

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("MahitoRaid kayıtları", "*.json"), ("Tüm dosyalar", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            events = data.get("events", [])
            if not isinstance(events, list):
                raise ValueError("JSON içinde events listesi bulunamadı.")
            for event in events:
                if "t" not in event or "type" not in event:
                    raise ValueError("Kayıt dosyasının biçimi geçersiz.")
            self.events = events
            self.file_label.set(os.path.basename(path))
            self._refresh_count()
            self._set_status("Recording loaded")
        except Exception as e:
            messagebox.showerror("Loading error", str(e))

    def start_playback(self):
        if self.recording:
            self.stop_recording()
        if not self.events:
            messagebox.showinfo("Information", "No recording to play. Record or load a JSON file first.")
            return
        if self.playing:
            return
        self.stop_event.clear()
        self.playing = True
        self.worker = threading.Thread(target=self._play_worker, daemon=True)
        self.worker.start()
        self._set_status("Macro is playing")

    def stop_playback(self):
        self.stop_event.set()
        self.playing = False
        self._set_status("Stopped")

    def _play_worker(self):
        """Play events against absolute deadlines so input-call overhead cannot accumulate.

        The previous implementation slept for each event interval and only then
        executed the event. Windows input calls and dense mouse paths therefore
        added extra time repeatedly, making long mouse movements progressively
        slower than the recording. This version keeps a cumulative target time.
        """
        try:
            while not self.stop_event.is_set():
                start = time.perf_counter()
                prev_t = 0.0
                scheduled_elapsed = 0.0
                overall_speed = max(0.05, float(self.speed.get()))
                mouse_speed = max(0.1, float(self.mouse_move_speed.get()))
                events = list(self.events)
                for event in events:
                    if self.stop_event.is_set():
                        break
                    t = max(prev_t, float(event.get("t", prev_t)))
                    interval = max(0.0, t - prev_t)
                    # Compress only intervals leading to mouse-move events.
                    if event.get("type") == "move":
                        interval /= mouse_speed
                    scheduled_elapsed += interval / overall_speed
                    deadline = start + scheduled_elapsed
                    remaining = deadline - time.perf_counter()
                    if remaining > 0 and self.stop_event.wait(remaining):
                        break
                    if self.stop_event.is_set():
                        break
                    self._execute_event(event)
                    prev_t = t
                if not self.loop_enabled.get() or self.stop_event.is_set():
                    break
                # Prevent a tight loop for empty or zero-duration recordings.
                if scheduled_elapsed < 0.01:
                    self.stop_event.wait(0.01)
        except Exception as e:
            self._set_status(f"Playback error: {e}")
        finally:
            self.playing = False
            self._set_status("Playback completed / stopped")

    def _mapped_key_data(self, data):
        if data.get("kind") == "char":
            original = str(data.get("value", "")).upper()
            reverse = {v: k for k, v in DEFAULT_BINDS.items() if v != "M1"}
            action = reverse.get(original)
            if action and self.binds.get(action):
                return {"kind": "char", "value": self.binds[action].lower()}
        if data.get("kind") == "special":
            original = str(data.get("value", "")).upper()
            reverse = {v: k for k, v in DEFAULT_BINDS.items() if v != "M1"}
            action = reverse.get(original)
            if action:
                target = self.binds.get(action, "").lower()
                special = {"space": "space", "shift": "shift", "ctrl": "ctrl", "alt": "alt", "tab": "tab"}
                if target in special: return {"kind": "special", "value": special[target]}
        return data

    def _execute_event(self, e):
        typ = e.get("type")
        if typ == "move":
            x, y = int(e["x"]), int(e["y"])
            try:
                ctypes.windll.user32.SetCursorPos(x, y)
            except Exception:
                self.m_controller.position = (x, y)
        elif typ == "click":
            x, y = int(e["x"]), int(e["y"])
            button_name = e.get("button", "left")
            if self.binds.get("Normal Attack", "M1") in ("M1", "M2", "M3") and button_name == "left":
                button_name = {"M1": "left", "M2": "right", "M3": "middle"}[self.binds["Normal Attack"]]
            try:
                if not ctypes.windll.user32.SetCursorPos(x, y):
                    raise ctypes.WinError()
                flags = {
                    ("left", True): 0x0002, ("left", False): 0x0004,
                    ("right", True): 0x0008, ("right", False): 0x0010,
                    ("middle", True): 0x0020, ("middle", False): 0x0040,
                }
                win_mouse_input(flags[(button_name, bool(e.get("pressed")))])
            except Exception:
                # Compatibility fallback for systems where SendInput is unavailable.
                self.m_controller.position = (x, y)
                btn = {"left": mouse.Button.left, "right": mouse.Button.right,
                       "middle": mouse.Button.middle}.get(button_name, mouse.Button.left)
                if e.get("pressed"):
                    self.m_controller.press(btn)
                else:
                    self.m_controller.release(btn)
        elif typ == "scroll":
            x, y = int(e["x"]), int(e["y"])
            try:
                ctypes.windll.user32.SetCursorPos(x, y)
                delta = int(e.get("dy", 0)) * 120
                win_mouse_input(0x0800, delta & 0xFFFFFFFF)
            except Exception:
                self.m_controller.position = (x, y)
                self.m_controller.scroll(int(e.get("dx", 0)), int(e.get("dy", 0)))
        elif typ in ("key_down", "key_up"):
            key = self._key_from_data(self._mapped_key_data(e["key"]))
            if key is not None:
                if typ == "key_down":
                    self.k_controller.press(key)
                else:
                    self.k_controller.release(key)

    def close(self):
        self.recording = False
        self.stop_event.set()
        try:
            if self.k_listener: self.k_listener.stop()
            if self.m_listener: self.m_listener.stop()
        finally:
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    # ttk fontleri _configure_theme() içinde tanımlanır.
    app = MacroApp(root)
    root.mainloop()
