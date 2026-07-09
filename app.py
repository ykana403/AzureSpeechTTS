import html
import ctypes
import os
import sys
import tkinter as tk
import threading
import traceback
from pathlib import Path
from tkinter import filedialog, messagebox


def get_app_dir() -> Path:
    """実行中の app.py または exe が置かれているフォルダを返します。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


def get_user_env_path() -> Path:
    """ユーザーごとの設定ファイル保存先を返します。"""
    appdata_dir = os.getenv("APPDATA")
    if appdata_dir:
        return Path(appdata_dir) / "AzureSpeechTTS" / ".env"

    return get_app_dir() / ".env"


def get_resource_path(relative_path: str) -> Path:
    """開発中と exe 実行中の両方で、同梱リソースの場所を返します。"""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS")) / relative_path

    return get_app_dir() / relative_path


import customtkinter as ctk
from dotenv import load_dotenv


# app.py または exe と同じフォルダの .env を読み込みます。
# さらに、ユーザーごとの保存先があればそちらを優先して読み込みます。
external_env_path = get_app_dir() / ".env"
user_env_path = get_user_env_path()

load_dotenv(external_env_path)
load_dotenv(user_env_path, override=True)


APP_TITLE = "Azure AI Speech TTS"
APP_USER_MODEL_ID = "Kanaya.AzureSpeechTTS.DesktopApp"
APP_ICON_PNG = "TTS_transparent_style_icon_2.png"
APP_ICON_ICO = "AzureSpeechTTS.ico"
APP_ICON_SMALL_PNG = "AzureSpeechTTS_32.png"
APP_ICON_HEADER_PNG = "AzureSpeechTTS_96.png"
UI_FONT_FAMILY = "Meiryo"
DEFAULT_GEOMETRY = "670x610+80+40"
DEFAULT_WINDOW_WIDTH = 670
TEXTBOX_CLOSED_HEIGHT = 610
TEXTBOX_OPEN_HEIGHT = 765
COMPACT_OUTER_PAD_X = 12
COMPACT_SECTION_PAD_X = 10
COMPACT_SECTION_GAP = 6
COMPACT_INNER_PAD_X = 8
COMPACT_INNER_PAD_Y = 6
SCROLLBAR_OVERFLOW_TOLERANCE = 40
VOICE_OPTIONS = [
    "ja-JP-NanamiNeural",
    "ja-JP-KeitaNeural",
    "ja-JP-AoiNeural",
    "ja-JP-DaichiNeural",
    "ja-JP-MayuNeural",
    "ja-JP-NaokiNeural",
    "ja-JP-ShioriNeural",
]


def ui_font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    """アプリ全体で使う日本語UIフォントを返します。"""
    return ctk.CTkFont(family=UI_FONT_FAMILY, size=size, weight=weight)


class AutoHideScrollableFrame(ctk.CTkFrame):
    """内容がはみ出した時だけ縦スクロールバーを表示するフレームです。"""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.scrollbar_visible = False
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(self, highlightthickness=0, borderwidth=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")

        self.scrollbar = ctk.CTkScrollbar(self, orientation="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self._set_scrollbar_position)

        self.content_frame = ctk.CTkFrame(self.canvas, fg_color="transparent")
        self.content_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor="nw")

        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.content_frame.bind("<Configure>", self._on_content_configure)
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)
        self.content_frame.bind("<Enter>", self._bind_mousewheel)
        self.content_frame.bind("<Leave>", self._unbind_mousewheel)

    def _set_scrollbar_position(self, first: str, last: str) -> None:
        """スクロールバー表示中だけ位置を更新します。"""
        if self.scrollbar_visible:
            self.scrollbar.set(first, last)

    def _on_canvas_configure(self, event) -> None:
        """内側フレームの幅を表示領域に合わせ、スクロール要否を再判定します。"""
        self.canvas.itemconfigure(self.content_window, width=event.width)
        self.after_idle(self._update_scrollbar_visibility)

    def _on_content_configure(self, _event) -> None:
        """内容の高さが変わった時にスクロール範囲を更新します。"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.after_idle(self._update_scrollbar_visibility)

    def _update_scrollbar_visibility(self) -> None:
        """内容が表示領域を超えた時だけスクロールバーを表示します。"""
        bbox = self.canvas.bbox("all")
        content_height = bbox[3] - bbox[1] if bbox else 0
        canvas_height = self.canvas.winfo_height()
        if canvas_height <= 1:
            return

        # DPI倍率やフォント描画差で数pxから数十pxの計測差が出るため、
        # 見た目で収まっている範囲ではスクロールバーを出さないよう余裕を持たせます。
        needs_scrollbar = content_height > canvas_height + SCROLLBAR_OVERFLOW_TOLERANCE

        if needs_scrollbar and not self.scrollbar_visible:
            self.scrollbar.grid(row=0, column=1, sticky="ns")
            self.scrollbar_visible = True
        elif not needs_scrollbar and self.scrollbar_visible:
            self.scrollbar.grid_remove()
            self.scrollbar_visible = False
            self.canvas.yview_moveto(0)

    def _bind_mousewheel(self, _event) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event) -> None:
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event) -> None:
        if self.scrollbar_visible:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def create_single_instance_mutex() -> int | None:
    """同じアプリがすでに起動している場合は None を返します。"""
    mutex_name = "Local\\AzureSpeechTTSDesktopAppSingleInstance"
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    mutex_handle = kernel32.CreateMutexW(None, False, mutex_name)
    already_exists = ctypes.get_last_error() == 183

    if already_exists:
        if mutex_handle:
            kernel32.CloseHandle(mutex_handle)
        return None

    return mutex_handle


def set_windows_app_user_model_id() -> None:
    """タスクバー上でこのアプリ用のアイコンが使われやすいようにします。"""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except Exception:
        # Windows以外や制限環境では失敗してもアプリ本体には影響しません。
        pass


class TextToSpeechApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title(APP_TITLE)
        self._set_window_icon()
        self.geometry(DEFAULT_GEOMETRY)
        self.minsize(640, 500)
        self.resizable(False, False)
        self.lift()
        self.attributes("-topmost", True)
        self.after(1000, lambda: self.attributes("-topmost", False))

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")
        self.option_add("*Font", f"{UI_FONT_FAMILY} 9")

        self.save_path_var = ctk.StringVar(value="")
        self.batch_folder_var = ctk.StringVar(value="")
        self.voice_var = ctk.StringVar(value=VOICE_OPTIONS[0])
        self.format_var = ctk.StringVar(value="mp3")
        self.rate_var = ctk.IntVar(value=0)
        self.pitch_var = ctk.IntVar(value=0)
        self.volume_var = ctk.IntVar(value=0)
        self.status_var = ctk.StringVar(value="待機中")
        self.speech_key_var = ctk.StringVar(value=os.getenv("AZURE_SPEECH_KEY", "").strip())
        self.speech_region_var = ctk.StringVar(value=os.getenv("AZURE_SPEECH_REGION", "japaneast").strip())
        self.textbox_visible = False

        self._build_ui()

    def _set_window_icon(self) -> None:
        """ウィンドウ左上とタスクバーに表示するアイコンを設定します。"""
        try:
            ico_path = get_resource_path(f"icon/{APP_ICON_ICO}")
            if ico_path.exists():
                self.iconbitmap(str(ico_path))

            png_path = get_resource_path(f"icon/{APP_ICON_SMALL_PNG}")
            if png_path.exists():
                self.app_icon_image = tk.PhotoImage(file=str(png_path))
                self.iconphoto(True, self.app_icon_image)
        except Exception:
            # アイコンだけで起動不能になるのを避けるため、失敗時は既定アイコンで続行します。
            self.app_icon_image = None

    def _resize_window_height(self, target_height: int) -> None:
        """現在の位置を保ったまま、幅は固定して高さだけ変更します。"""
        self.update_idletasks()
        x = self.winfo_x()
        y = self.winfo_y()
        # 画面下から少し余白を残し、ウィンドウが画面外へ出過ぎないようにします。
        max_height = max(500, self.winfo_screenheight() - y - 40)
        height = min(target_height, max_height)
        self.geometry(f"{DEFAULT_WINDOW_WIDTH}x{height}+{x}+{y}")

    def _build_ui(self) -> None:
        """画面部品を作成します。"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.grid(row=0, column=0, padx=COMPACT_OUTER_PAD_X, pady=(8, 2), sticky="w")

        self.header_icon_image = None
        header_icon_path = get_resource_path(f"icon/{APP_ICON_HEADER_PNG}")
        if header_icon_path.exists():
            self.header_icon_image = tk.PhotoImage(file=str(header_icon_path))
            header_icon_label = ctk.CTkLabel(title_frame, text="", image=self.header_icon_image, width=96, height=96)
            header_icon_label.grid(row=0, column=0, padx=(0, 14), sticky="w")

        title_label = ctk.CTkLabel(
            title_frame,
            text="Azure AI Speech TTS",
            font=ui_font(size=20, weight="bold"),
        )
        title_label.grid(row=0, column=1, sticky="w")

        scroll_area = AutoHideScrollableFrame(self)
        scroll_area.grid(row=1, column=0, padx=COMPACT_OUTER_PAD_X, pady=(4, 8), sticky="nsew")
        self.scroll_area = scroll_area
        main_frame = scroll_area.content_frame
        self.main_frame = main_frame
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(2, weight=0)

        text_header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        text_header_frame.grid(row=1, column=0, padx=COMPACT_SECTION_PAD_X, pady=(COMPACT_SECTION_GAP, 4), sticky="ew")
        text_header_frame.grid_columnconfigure(0, weight=1)
        text_header_frame.grid_columnconfigure(4, minsize=18)

        credential_frame = ctk.CTkFrame(main_frame)
        credential_frame.grid(row=0, column=0, padx=COMPACT_SECTION_PAD_X, pady=(COMPACT_SECTION_GAP, 0), sticky="ew")
        credential_frame.grid_columnconfigure(0, weight=1)
        credential_frame.grid_columnconfigure(1, weight=0)

        key_label = ctk.CTkLabel(credential_frame, text="Azure Speech キー", font=ui_font())
        key_label.grid(row=0, column=0, padx=COMPACT_INNER_PAD_X, pady=(COMPACT_INNER_PAD_Y, 2), sticky="w")

        self.key_entry = ctk.CTkEntry(
            credential_frame,
            textvariable=self.speech_key_var,
            show="*",
            placeholder_text="キー 1 または キー 2 を入力",
            font=ui_font(),
        )
        self.key_entry.grid(row=1, column=0, padx=(COMPACT_INNER_PAD_X, 6), pady=(0, COMPACT_INNER_PAD_Y), sticky="ew")

        region_label = ctk.CTkLabel(credential_frame, text="リージョン", font=ui_font())
        region_label.grid(row=0, column=1, padx=6, pady=(COMPACT_INNER_PAD_Y, 2), sticky="w")

        self.region_entry = ctk.CTkEntry(
            credential_frame,
            textvariable=self.speech_region_var,
            placeholder_text="例: japaneast",
            width=150,
            font=ui_font(),
        )
        self.region_entry.grid(row=1, column=1, padx=6, pady=(0, COMPACT_INNER_PAD_Y), sticky="ew")

        save_credentials_button = ctk.CTkButton(
            credential_frame,
            text="設定を保存",
            command=self.save_credentials,
            width=110,
            font=ui_font(),
        )
        save_credentials_button.grid(row=1, column=2, padx=(6, COMPACT_INNER_PAD_X), pady=(0, COMPACT_INNER_PAD_Y), sticky="e")

        text_label = ctk.CTkLabel(text_header_frame, text="読み上げテキスト", font=ui_font(size=15, weight="bold"))
        text_label.grid(row=0, column=0, sticky="w")

        load_text_button = ctk.CTkButton(
            text_header_frame,
            text="テキストファイル読込",
            command=self.load_text_file,
            width=160,
            font=ui_font(),
        )
        load_text_button.grid(row=0, column=1, padx=(8, 0), sticky="e")

        show_text_button = ctk.CTkButton(
            text_header_frame,
            text="テキスト入力",
            command=self.show_textbox,
            width=120,
            font=ui_font(),
        )
        show_text_button.grid(row=0, column=2, padx=(8, 0), sticky="e")

        close_text_button = ctk.CTkButton(
            text_header_frame,
            text="閉じる",
            command=self.hide_textbox,
            width=80,
            font=ui_font(),
        )
        close_text_button.grid(row=0, column=3, padx=(8, 0), sticky="e")

        self.textbox = ctk.CTkTextbox(main_frame, height=145, wrap="word", font=ui_font())
        self.textbox.grid(row=2, column=0, padx=COMPACT_SECTION_PAD_X, pady=(0, COMPACT_SECTION_GAP), sticky="nsew")
        self.textbox.grid_remove()

        settings_frame = ctk.CTkFrame(main_frame)
        settings_frame.grid(row=3, column=0, padx=COMPACT_SECTION_PAD_X, pady=(0, COMPACT_SECTION_GAP), sticky="ew")
        settings_frame.grid_columnconfigure((0, 1), weight=1)

        voice_label = ctk.CTkLabel(settings_frame, text="音声モデル", font=ui_font())
        voice_label.grid(row=0, column=0, padx=COMPACT_INNER_PAD_X, pady=(COMPACT_INNER_PAD_Y, 2), sticky="w")
        voice_menu = ctk.CTkOptionMenu(settings_frame, values=VOICE_OPTIONS, variable=self.voice_var, font=ui_font(), dropdown_font=ui_font())
        voice_menu.grid(row=1, column=0, padx=COMPACT_INNER_PAD_X, pady=(0, COMPACT_INNER_PAD_Y), sticky="ew")

        format_label = ctk.CTkLabel(settings_frame, text="保存形式", font=ui_font())
        format_label.grid(row=0, column=1, padx=COMPACT_INNER_PAD_X, pady=(COMPACT_INNER_PAD_Y, 2), sticky="w")
        format_menu = ctk.CTkSegmentedButton(settings_frame, values=["mp3", "wav"], variable=self.format_var, font=ui_font())
        format_menu.grid(row=1, column=1, padx=COMPACT_INNER_PAD_X, pady=(0, COMPACT_INNER_PAD_Y), sticky="ew")

        sliders_frame = ctk.CTkFrame(main_frame)
        sliders_frame.grid(row=4, column=0, padx=COMPACT_SECTION_PAD_X, pady=(0, COMPACT_SECTION_GAP), sticky="ew")
        sliders_frame.grid_columnconfigure(1, weight=1)

        self._add_slider(sliders_frame, row=0, label="話速", variable=self.rate_var, from_=-50, to=50)
        self._add_slider(sliders_frame, row=1, label="ピッチ", variable=self.pitch_var, from_=-20, to=20)
        self._add_slider(sliders_frame, row=2, label="音量", variable=self.volume_var, from_=-50, to=50)

        save_frame = ctk.CTkFrame(main_frame)
        save_frame.grid(row=5, column=0, padx=COMPACT_SECTION_PAD_X, pady=(0, COMPACT_SECTION_GAP), sticky="ew")
        save_frame.grid_columnconfigure(0, weight=1)

        self.save_entry = ctk.CTkEntry(save_frame, textvariable=self.save_path_var, placeholder_text="保存先を選択してください", font=ui_font())
        self.save_entry.grid(row=0, column=0, padx=(COMPACT_INNER_PAD_X, 6), pady=COMPACT_INNER_PAD_Y, sticky="ew")

        browse_button = ctk.CTkButton(save_frame, text="保存先選択", command=self.select_save_path, width=120, font=ui_font())
        browse_button.grid(row=0, column=1, padx=(0, COMPACT_INNER_PAD_X), pady=COMPACT_INNER_PAD_Y)

        batch_frame = ctk.CTkFrame(main_frame)
        batch_frame.grid(row=6, column=0, padx=COMPACT_SECTION_PAD_X, pady=(0, COMPACT_SECTION_GAP), sticky="ew")
        batch_frame.grid_columnconfigure(0, weight=1)

        self.batch_folder_entry = ctk.CTkEntry(
            batch_frame,
            textvariable=self.batch_folder_var,
            placeholder_text="行ごと生成の保存フォルダを選択してください",
            font=ui_font(),
        )
        self.batch_folder_entry.grid(row=0, column=0, padx=(COMPACT_INNER_PAD_X, 6), pady=COMPACT_INNER_PAD_Y, sticky="ew")

        batch_folder_button = ctk.CTkButton(
            batch_frame,
            text="フォルダ選択",
            command=self.select_batch_folder,
            width=120,
            font=ui_font(),
        )
        batch_folder_button.grid(row=0, column=1, padx=(0, COMPACT_INNER_PAD_X), pady=COMPACT_INNER_PAD_Y)

        action_frame = ctk.CTkFrame(main_frame)
        action_frame.grid(row=7, column=0, padx=COMPACT_SECTION_PAD_X, pady=(0, COMPACT_SECTION_GAP), sticky="ew")
        action_frame.grid_columnconfigure((0, 1), weight=1)

        self.generate_button = ctk.CTkButton(
            action_frame,
            text="音声生成",
            command=self.start_synthesis,
            height=34,
            font=ui_font(size=14, weight="bold"),
        )
        self.generate_button.grid(row=0, column=0, padx=(COMPACT_INNER_PAD_X, 4), pady=(COMPACT_INNER_PAD_Y, 4), sticky="ew")

        self.batch_generate_button = ctk.CTkButton(
            action_frame,
            text="行ごと音声生成",
            command=self.start_batch_synthesis,
            height=34,
            font=ui_font(size=14, weight="bold"),
        )
        self.batch_generate_button.grid(row=0, column=1, padx=(4, COMPACT_INNER_PAD_X), pady=(COMPACT_INNER_PAD_Y, 4), sticky="ew")

        self.progress = ctk.CTkProgressBar(action_frame, mode="indeterminate")
        self.progress.grid(row=1, column=0, columnspan=2, padx=COMPACT_INNER_PAD_X, pady=(0, 4), sticky="ew")
        self.progress.stop()

        status_label = ctk.CTkLabel(action_frame, textvariable=self.status_var, anchor="w", font=ui_font())
        status_label.grid(row=2, column=0, columnspan=2, padx=COMPACT_INNER_PAD_X, pady=(0, COMPACT_INNER_PAD_Y), sticky="ew")

    def _add_slider(self, parent: ctk.CTkFrame, row: int, label: str, variable: ctk.IntVar, from_: int, to: int) -> None:
        """ラベル、スライダー、現在値をまとめて追加します。"""
        value_label = ctk.CTkLabel(parent, text=f"{variable.get():+d}%", width=58, font=ui_font())

        def update_value(value: float) -> None:
            rounded_value = int(round(value))
            variable.set(rounded_value)
            value_label.configure(text=f"{rounded_value:+d}%")

        name_label = ctk.CTkLabel(parent, text=label, width=70, anchor="w", font=ui_font())
        name_label.grid(row=row, column=0, padx=(COMPACT_INNER_PAD_X, 6), pady=5, sticky="w")

        slider = ctk.CTkSlider(parent, from_=from_, to=to, number_of_steps=to - from_, command=update_value)
        slider.set(variable.get())
        slider.grid(row=row, column=1, padx=6, pady=5, sticky="ew")

        value_label.grid(row=row, column=2, padx=(6, COMPACT_INNER_PAD_X), pady=5)

    def show_textbox(self) -> None:
        """テキスト入力欄を表示します。"""
        if self.textbox_visible:
            return

        self.main_frame.grid_rowconfigure(2, weight=1)
        self.textbox.grid()
        self.textbox_visible = True
        self._resize_window_height(TEXTBOX_OPEN_HEIGHT)
        self.textbox.focus_set()

    def hide_textbox(self) -> None:
        """テキスト入力欄を非表示にします。入力内容は残します。"""
        if not self.textbox_visible:
            return

        self.textbox.grid_remove()
        self.main_frame.grid_rowconfigure(2, weight=0)
        self.textbox_visible = False
        self._resize_window_height(TEXTBOX_CLOSED_HEIGHT)

    def select_save_path(self) -> None:
        """保存先ファイルを選択します。"""
        file_format = self.format_var.get()
        default_extension = f".{file_format}"
        filetypes = [("MP3 ファイル", "*.mp3"), ("WAV ファイル", "*.wav")]

        selected_path = filedialog.asksaveasfilename(
            title="音声ファイルの保存先を選択",
            defaultextension=default_extension,
            filetypes=filetypes,
            initialfile=f"tts_output{default_extension}",
        )

        if selected_path:
            self.save_path_var.set(selected_path)

    def select_batch_folder(self) -> None:
        """行ごと音声生成の保存フォルダを選択します。"""
        selected_folder = filedialog.askdirectory(title="行ごと音声生成の保存フォルダを選択")

        if selected_folder:
            self.batch_folder_var.set(selected_folder)

    def save_credentials(self) -> None:
        """Azure Speech のキーとリージョンをユーザーごとの設定ファイルへ保存します。"""
        speech_key = self.speech_key_var.get().strip()
        speech_region = self.speech_region_var.get().strip()

        try:
            self._validate_credentials(speech_key, speech_region)
            user_env_path = get_user_env_path()
            user_env_path.parent.mkdir(parents=True, exist_ok=True)
            user_env_path.write_text(
                f"AZURE_SPEECH_KEY={speech_key}\nAZURE_SPEECH_REGION={speech_region}\n",
                encoding="utf-8",
            )
        except Exception as exc:
            messagebox.showerror("設定保存エラー", str(exc))
            self.status_var.set(f"設定保存エラー: {exc}")
            return

        os.environ["AZURE_SPEECH_KEY"] = speech_key
        os.environ["AZURE_SPEECH_REGION"] = speech_region
        self.status_var.set(f"設定を保存しました: {user_env_path}")
        messagebox.showinfo("設定保存", "Azure Speech の設定を保存しました。")

    def load_text_file(self) -> None:
        """テキストファイルを読み込み、入力欄に反映します。"""
        selected_path = filedialog.askopenfilename(
            title="読み込むテキストファイルを選択",
            filetypes=[
                ("テキストファイル", "*.txt"),
                ("すべてのファイル", "*.*"),
            ],
        )

        if not selected_path:
            return

        try:
            text = self._read_text_file(Path(selected_path))
        except Exception as exc:
            messagebox.showerror("読込エラー", f"テキストファイルを読み込めませんでした。\n{exc}")
            self.status_var.set(f"読込エラー: {exc}")
            return

        if not text.strip():
            messagebox.showwarning("読込エラー", "選択したテキストファイルは空です。")
            self.status_var.set("読込エラー: テキストファイルが空です。")
            return

        self.textbox.delete("1.0", "end")
        self.textbox.insert("1.0", text)
        self.show_textbox()
        self.status_var.set(f"読込完了: {selected_path}")

    def _read_text_file(self, path: Path) -> str:
        """文字コードを順番に試してテキストファイルを読み込みます。"""
        encodings = ["utf-8-sig", "utf-8", "cp932", "shift_jis"]
        last_error: UnicodeDecodeError | None = None

        for encoding in encodings:
            try:
                return path.read_text(encoding=encoding)
            except UnicodeDecodeError as exc:
                last_error = exc

        if last_error:
            raise ValueError("UTF-8 または Shift-JIS として読み込めませんでした。") from last_error

        raise ValueError("テキストファイルを読み込めませんでした。")

    def start_synthesis(self) -> None:
        """入力チェックを行い、音声生成を別スレッドで開始します。"""
        text = self.textbox.get("1.0", "end").strip()
        save_path = self.save_path_var.get().strip()

        if not text:
            messagebox.showwarning("入力エラー", "読み上げるテキストを入力してください。")
            return

        if not save_path:
            messagebox.showwarning("保存先エラー", "保存先を選択してください。")
            return

        self._set_processing_state(True)
        # Tkinter の画面部品はメインスレッドで扱う必要があるため、
        # 音声生成に必要な値はここでまとめて取り出してから別スレッドへ渡します。
        synthesis_options = {
            "speech_key": self.speech_key_var.get().strip(),
            "speech_region": self.speech_region_var.get().strip(),
            "voice": self.voice_var.get(),
            "format": self.format_var.get(),
            "rate": self.rate_var.get(),
            "pitch": self.pitch_var.get(),
            "volume": self.volume_var.get(),
        }

        thread = threading.Thread(target=self._synthesize_worker, args=(text, save_path, synthesis_options), daemon=True)
        thread.start()

    def start_batch_synthesis(self) -> None:
        """入力テキストを改行ごとに分け、複数の音声ファイル生成を開始します。"""
        text = self.textbox.get("1.0", "end")
        output_folder = self.batch_folder_var.get().strip()
        lines = self._split_text_lines(text)

        if not lines:
            messagebox.showwarning("入力エラー", "行ごとに生成するテキストを入力してください。")
            return

        if not output_folder:
            messagebox.showwarning("保存先エラー", "行ごと生成の保存フォルダを選択してください。")
            return

        synthesis_options = {
            "speech_key": self.speech_key_var.get().strip(),
            "speech_region": self.speech_region_var.get().strip(),
            "voice": self.voice_var.get(),
            "format": self.format_var.get(),
            "rate": self.rate_var.get(),
            "pitch": self.pitch_var.get(),
            "volume": self.volume_var.get(),
        }

        self._set_processing_state(True)
        thread = threading.Thread(
            target=self._batch_synthesize_worker,
            args=(lines, Path(output_folder), synthesis_options),
            daemon=True,
        )
        thread.start()

    def _split_text_lines(self, text: str) -> list[str]:
        """テキストを改行ごとに分け、空行を除外します。"""
        return [line.strip() for line in text.splitlines() if line.strip()]

    def _batch_synthesize_worker(self, lines: list[str], output_folder: Path, options: dict[str, str | int]) -> None:
        """複数行のテキストを1行ずつ音声ファイルへ変換します。"""
        try:
            speech_key = str(options["speech_key"]).strip()
            speech_region = str(options["speech_region"]).strip()
            selected_format = str(options["format"])

            self._validate_credentials(speech_key, speech_region)
            output_folder.mkdir(parents=True, exist_ok=True)

            total = len(lines)
            for index, line in enumerate(lines, start=1):
                output_path = output_folder / f"{index:03d}_{self._safe_filename(line)}.{selected_format}"
                self.after(0, self.status_var.set, f"行ごと音声生成中: {index}/{total}")
                self._synthesize_to_file(line, output_path, options)

            self.after(0, self._show_batch_success, output_folder, total)

        except Exception as exc:
            self.after(0, self._show_error, str(exc))
        finally:
            self.after(0, self._set_processing_state, False)

    def _safe_filename(self, text: str) -> str:
        """テキストの先頭をファイル名に使える文字へ整えます。"""
        invalid_chars = '<>:"/\\|?*'
        cleaned = "".join("_" if char in invalid_chars else char for char in text)
        cleaned = "_".join(cleaned.split())
        cleaned = cleaned[:30].strip("._")
        return cleaned or "line"

    def _synthesize_worker(self, text: str, save_path: str, options: dict[str, str | int]) -> None:
        """Azure Speech の REST API を使って音声ファイルを生成します。"""
        try:
            speech_key = str(options["speech_key"]).strip()
            speech_region = str(options["speech_region"]).strip()

            self._validate_credentials(speech_key, speech_region)
            self._ensure_save_extension(save_path, str(options["format"]))

            self._synthesize_to_file(text, Path(save_path), options)
            self.after(0, self._show_success, save_path)

        except Exception as exc:
            self.after(0, self._show_error, str(exc))
        finally:
            self.after(0, self._set_processing_state, False)

    def _synthesize_to_file(self, text: str, save_path: Path, options: dict[str, str | int]) -> None:
        """1つのテキストを1つの音声ファイルとして保存します。"""
        try:
            import truststore

            truststore.inject_into_ssl()
        except Exception:
            # truststore が使えない環境では requests 標準の証明書検証を使います。
            pass

        import requests

        output_formats = {
            "mp3": "audio-24khz-160kbitrate-mono-mp3",
            "wav": "riff-24khz-16bit-mono-pcm",
        }

        speech_key = str(options["speech_key"]).strip()
        speech_region = str(options["speech_region"]).strip()
        selected_format = str(options["format"])

        ssml = self._build_ssml(text, options)
        endpoint = f"https://{speech_region}.tts.speech.microsoft.com/cognitiveservices/v1"
        headers = {
            "Ocp-Apim-Subscription-Key": speech_key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": output_formats[selected_format],
            "User-Agent": APP_TITLE,
        }

        response = requests.post(endpoint, headers=headers, data=ssml.encode("utf-8"), timeout=120)

        if response.status_code != 200:
            details = response.text.strip() or response.reason
            raise RuntimeError(f"Azure Speech API エラー: HTTP {response.status_code} {details}")

        save_path.write_bytes(response.content)

    def _validate_credentials(self, speech_key: str, speech_region: str) -> None:
        """API キーとリージョンが設定されているか確認します。"""
        if not speech_key or speech_key == "your_key_here":
            raise ValueError("Azure Speech キーを入力してください。")

        if not speech_region:
            raise ValueError("リージョンを入力してください。例: japaneast")

    def _ensure_save_extension(self, save_path: str, selected_format: str) -> None:
        """選択した保存形式とファイル拡張子の不一致を防ぎます。"""
        suffix = Path(save_path).suffix.lower().lstrip(".")

        if suffix != selected_format:
            raise ValueError(f"保存形式が {selected_format} の場合、拡張子は .{selected_format} にしてください。")

    def _build_ssml(self, text: str, options: dict[str, str | int]) -> str:
        """SSML を作成し、話速・ピッチ・音量を Azure Speech に渡します。"""
        voice = str(options["voice"])
        rate = int(options["rate"])
        pitch = int(options["pitch"])
        volume = int(options["volume"])
        escaped_text = html.escape(text)

        return f"""<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ja-JP">
    <voice name="{voice}">
        <prosody rate="{rate:+d}%" pitch="{pitch:+d}%" volume="{volume:+d}%">
            {escaped_text}
        </prosody>
    </voice>
</speak>"""

    def _set_processing_state(self, is_processing: bool) -> None:
        """処理中表示とボタン状態を切り替えます。"""
        if is_processing:
            self.generate_button.configure(state="disabled", text="生成中...")
            self.batch_generate_button.configure(state="disabled", text="生成中...")
            self.progress.start()
            self.status_var.set("音声を生成しています。しばらくお待ちください。")
        else:
            self.generate_button.configure(state="normal", text="音声生成")
            self.batch_generate_button.configure(state="normal", text="行ごと音声生成")
            self.progress.stop()
            if self.status_var.get() == "音声を生成しています。しばらくお待ちください。":
                self.status_var.set("待機中")

    def _show_success(self, save_path: str) -> None:
        """生成完了メッセージを表示します。"""
        self.status_var.set(f"生成完了: {save_path}")
        messagebox.showinfo("生成完了", f"音声ファイルを保存しました。\n{save_path}")

    def _show_batch_success(self, output_folder: Path, total: int) -> None:
        """行ごと音声生成の完了メッセージを表示します。"""
        self.status_var.set(f"行ごと生成完了: {total}ファイル")
        messagebox.showinfo("生成完了", f"{total}個の音声ファイルを保存しました。\n{output_folder}")

    def _show_error(self, message: str) -> None:
        """エラー内容を画面に表示します。"""
        self.status_var.set(f"エラー: {message}")
        messagebox.showerror("エラー", message)


if __name__ == "__main__":
    try:
        set_windows_app_user_model_id()
        single_instance_mutex = create_single_instance_mutex()
        if single_instance_mutex is None:
            sys.exit(0)

        app = TextToSpeechApp()
        try:
            app.mainloop()
        finally:
            ctypes.WinDLL("kernel32", use_last_error=True).CloseHandle(single_instance_mutex)
    except Exception as exc:
        error_path = get_app_dir() / "startup_error.txt"
        error_path.write_text(traceback.format_exc(), encoding="utf-8")
        messagebox.showerror("起動エラー", f"アプリを起動できませんでした。\n{exc}\n\n詳細: {error_path}")
