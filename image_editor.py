"""
╔══════════════════════════════════════════════════════════════╗
║        PIXEL STUDIO — Python Image Editor                    ║
║        Built with Pillow + Tkinter · By Nyoh Leonard         ║
╚══════════════════════════════════════════════════════════════╝

How to use:
  1. Click OPEN IMAGE to load any photo
  2. Use sliders to adjust brightness, contrast, blur, sharpness
  3. Click filter buttons for instant effects
  4. Add text on your image
  5. Click SAVE to export the edited image
"""

import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont, ImageTk
import os

# ─────────────────────────────────────────────
#  COLORS
# ─────────────────────────────────────────────
C_BG      = "#0d0d0d"
C_PANEL   = "#141414"
C_CARD    = "#1a1a1a"
C_BORDER  = "#2a2a2a"
C_CYAN    = "#00f5ff"
C_GREEN   = "#39ff14"
C_ORANGE  = "#ff6b00"
C_PINK    = "#ff0080"
C_WHITE   = "#ffffff"
C_GRAY    = "#888888"
C_DIM     = "#444444"

CANVAS_W  = 680
CANVAS_H  = 480
PANEL_W   = 280

W = CANVAS_W + PANEL_W
H = CANVAS_H + 60


# ─────────────────────────────────────────────
#  APP
# ─────────────────────────────────────────────
class PixelStudio:

    def __init__(self, root):
        self.root = root
        root.title("PIXEL STUDIO — Python Image Editor")
        root.configure(bg=C_BG)
        root.resizable(False, False)

        # Center on screen
        root.update_idletasks()
        xo = (root.winfo_screenwidth()  - W) // 2
        yo = (root.winfo_screenheight() - H) // 2
        root.geometry(f"{W}x{H}+{xo}+{yo}")

        self.original_image  = None   # original PIL image
        self.working_image   = None   # current edited PIL image
        self.display_photo   = None   # Tkinter PhotoImage
        self.text_color      = "#ffffff"
        self.active_filter   = None

        self._build_ui()

    # ─────────────────────────────────────────
    #  UI BUILD
    # ─────────────────────────────────────────
    def _build_ui(self):
        root = self.root

        # ── Top bar
        topbar = tk.Frame(root, bg="#080808", height=48)
        topbar.pack(fill="x", side="top")
        topbar.pack_propagate(False)

        tk.Label(topbar, text="PIXEL STUDIO",
                 bg="#080808", fg=C_CYAN,
                 font=("Courier", 16, "bold")).pack(side="left", padx=16, pady=10)
        tk.Label(topbar, text="Image Editor · Python + Pillow",
                 bg="#080808", fg=C_DIM,
                 font=("Courier", 9)).pack(side="left", pady=10)

        # Save button top right
        self._btn(topbar, "💾  SAVE IMAGE", self._save,
                  C_GREEN, side="right", padx=12, pady=8)
        self._btn(topbar, "📂  OPEN IMAGE", self._open,
                  C_CYAN, side="right", padx=4, pady=8)

        # ── Main area
        main = tk.Frame(root, bg=C_BG)
        main.pack(fill="both", expand=True)

        # ── Canvas area (left)
        canvas_frame = tk.Frame(main, bg="#0a0a0a",
                                width=CANVAS_W, height=CANVAS_H,
                                highlightthickness=1,
                                highlightbackground=C_BORDER)
        canvas_frame.pack(side="left", padx=(10,5), pady=10)
        canvas_frame.pack_propagate(False)

        self.canvas = tk.Canvas(canvas_frame,
                                width=CANVAS_W, height=CANVAS_H,
                                bg="#0a0a0a", highlightthickness=0)
        self.canvas.pack()
        self._draw_placeholder()

        # ── Right panel
        panel = tk.Frame(main, bg=C_PANEL, width=PANEL_W)
        panel.pack(side="right", fill="y", padx=(5,10), pady=10)
        panel.pack_propagate(False)

        # Scrollable panel
        scroll_canvas = tk.Canvas(panel, bg=C_PANEL,
                                  width=PANEL_W-4, highlightthickness=0)
        scrollbar = tk.Scrollbar(panel, orient="vertical",
                                 command=scroll_canvas.yview)
        scroll_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        scroll_canvas.pack(side="left", fill="both", expand=True)

        self.panel_inner = tk.Frame(scroll_canvas, bg=C_PANEL)
        scroll_canvas.create_window((0, 0), window=self.panel_inner, anchor="nw")
        self.panel_inner.bind("<Configure>",
            lambda e: scroll_canvas.configure(
                scrollregion=scroll_canvas.bbox("all")))

        self._build_panel()

        # ── Status bar
        self.status_var = tk.StringVar(value="Open an image to get started")
        status = tk.Label(root, textvariable=self.status_var,
                          bg="#080808", fg=C_GRAY,
                          font=("Courier", 9), anchor="w")
        status.pack(fill="x", side="bottom", padx=16, pady=4)

    def _build_panel(self):
        p = self.panel_inner

        # ── ADJUSTMENTS
        self._section(p, "ADJUSTMENTS")

        self.brightness_var = tk.DoubleVar(value=1.0)
        self.contrast_var   = tk.DoubleVar(value=1.0)
        self.sharpness_var  = tk.DoubleVar(value=1.0)
        self.blur_var       = tk.DoubleVar(value=0.0)

        self._slider(p, "Brightness", self.brightness_var, 0.1, 3.0)
        self._slider(p, "Contrast",   self.contrast_var,   0.1, 3.0)
        self._slider(p, "Sharpness",  self.sharpness_var,  0.0, 3.0)
        self._slider(p, "Blur",       self.blur_var,        0.0, 8.0)

        self._btn_full(p, "↺  APPLY ADJUSTMENTS", self._apply_adjustments, C_CYAN)

        # ── FILTERS
        self._section(p, "FILTERS")

        filters = [
            ("Grayscale",   C_GRAY,   self._f_grayscale),
            ("Sepia",       C_ORANGE, self._f_sepia),
            ("Invert",      C_PINK,   self._f_invert),
            ("Warm",        "#ff9900",self._f_warm),
            ("Cool",        "#00aaff",self._f_cool),
            ("Sketch",      C_WHITE,  self._f_sketch),
            ("Emboss",      C_DIM,    self._f_emboss),
            ("Posterize",   C_GREEN,  self._f_posterize),
        ]
        grid = tk.Frame(p, bg=C_PANEL)
        grid.pack(fill="x", padx=8, pady=4)
        for i, (name, color, cmd) in enumerate(filters):
            btn = tk.Button(grid, text=name, command=cmd,
                            bg=C_CARD, fg=color,
                            font=("Courier", 8, "bold"),
                            bd=0, padx=6, pady=6,
                            relief="flat", cursor="hand2",
                            highlightthickness=1,
                            highlightbackground=color,
                            activebackground=color,
                            activeforeground=C_BG)
            btn.grid(row=i//2, column=i%2, padx=3, pady=3, sticky="ew")
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        self._btn_full(p, "↺  RESET ALL FILTERS", self._reset_filters, C_DIM)

        # ── TEXT OVERLAY
        self._section(p, "ADD TEXT")

        tk.Label(p, text="Text to add:", bg=C_PANEL, fg=C_GRAY,
                 font=("Courier", 8)).pack(anchor="w", padx=10)
        self.text_var = tk.StringVar()
        tk.Entry(p, textvariable=self.text_var,
                 bg=C_CARD, fg=C_WHITE, insertbackground=C_WHITE,
                 font=("Courier", 10), bd=0,
                 highlightthickness=1, highlightbackground=C_BORDER
                 ).pack(fill="x", padx=10, pady=(2,6), ipady=5)

        # Text position
        tk.Label(p, text="Position:", bg=C_PANEL, fg=C_GRAY,
                 font=("Courier", 8)).pack(anchor="w", padx=10)
        self.text_pos = tk.StringVar(value="bottom")
        pos_frame = tk.Frame(p, bg=C_PANEL)
        pos_frame.pack(fill="x", padx=10, pady=(2,6))
        for pos in ["top", "center", "bottom"]:
            tk.Radiobutton(pos_frame, text=pos.capitalize(),
                           variable=self.text_pos, value=pos,
                           bg=C_PANEL, fg=C_GRAY,
                           selectcolor=C_CARD,
                           activebackground=C_PANEL,
                           font=("Courier", 8)).pack(side="left", padx=4)

        # Font size
        tk.Label(p, text="Font size:", bg=C_PANEL, fg=C_GRAY,
                 font=("Courier", 8)).pack(anchor="w", padx=10)
        self.fontsize_var = tk.IntVar(value=36)
        tk.Scale(p, variable=self.fontsize_var, from_=10, to=120,
                 orient="horizontal", bg=C_PANEL, fg=C_WHITE,
                 troughcolor=C_BORDER, highlightthickness=0,
                 font=("Courier", 7), sliderlength=16
                 ).pack(fill="x", padx=10, pady=(0,6))

        # Text color
        color_row = tk.Frame(p, bg=C_PANEL)
        color_row.pack(fill="x", padx=10, pady=(0,6))
        tk.Label(color_row, text="Text color:", bg=C_PANEL, fg=C_GRAY,
                 font=("Courier", 8)).pack(side="left")
        self.color_preview = tk.Label(color_row, bg=self.text_color,
                                      width=4, height=1,
                                      cursor="hand2",
                                      relief="flat",
                                      highlightthickness=1,
                                      highlightbackground=C_BORDER)
        self.color_preview.pack(side="right", padx=4)
        self.color_preview.bind("<Button-1>", self._pick_color)

        self._btn_full(p, "✎  ADD TEXT TO IMAGE", self._add_text, C_ORANGE)

        # ── TRANSFORM
        self._section(p, "TRANSFORM")

        tr_frame = tk.Frame(p, bg=C_PANEL)
        tr_frame.pack(fill="x", padx=8, pady=4)
        transforms = [
            ("↺ Rotate L",  lambda: self._rotate(-90)),
            ("↻ Rotate R",  lambda: self._rotate(90)),
            ("↔ Flip H",    self._flip_h),
            ("↕ Flip V",    self._flip_v),
        ]
        for i, (name, cmd) in enumerate(transforms):
            tk.Button(tr_frame, text=name, command=cmd,
                      bg=C_CARD, fg=C_CYAN,
                      font=("Courier", 8, "bold"),
                      bd=0, padx=6, pady=6, relief="flat",
                      cursor="hand2",
                      highlightthickness=1,
                      highlightbackground=C_BORDER,
                      activebackground=C_CYAN,
                      activeforeground=C_BG
                      ).grid(row=i//2, column=i%2, padx=3, pady=3,
                             in_=tr_frame, sticky="ew")
        tr_frame.columnconfigure(0, weight=1)
        tr_frame.columnconfigure(1, weight=1)

        # ── BACKGROUND COLOR
        self._section(p, "BACKGROUND COLOR")

        tk.Label(p, text="Works best on images with a\nclear subject (PNG recommended)",
                 bg=C_PANEL, fg=C_DIM,
                 font=("Courier", 7), justify="left").pack(anchor="w", padx=10, pady=(0,6))

        # Tolerance slider
        tk.Label(p, text="Tolerance:", bg=C_PANEL, fg=C_GRAY,
                 font=("Courier", 8)).pack(anchor="w", padx=10)
        self.tolerance_var = tk.IntVar(value=40)
        tk.Scale(p, variable=self.tolerance_var, from_=1, to=120,
                 orient="horizontal", bg=C_PANEL, fg=C_WHITE,
                 troughcolor=C_BORDER, highlightthickness=0,
                 font=("Courier", 7), sliderlength=16
                 ).pack(fill="x", padx=10, pady=(0,6))

        # Color picker row
        bg_row = tk.Frame(p, bg=C_PANEL)
        bg_row.pack(fill="x", padx=10, pady=(0,6))
        tk.Label(bg_row, text="New background:", bg=C_PANEL, fg=C_GRAY,
                 font=("Courier", 8)).pack(side="left")
        self.bg_color = "#ffffff"
        self.bg_preview = tk.Label(bg_row, bg=self.bg_color,
                                   width=4, height=1,
                                   cursor="hand2", relief="flat",
                                   highlightthickness=1,
                                   highlightbackground=C_BORDER)
        self.bg_preview.pack(side="right", padx=4)
        self.bg_preview.bind("<Button-1>", self._pick_bg_color)

        # Quick color buttons
        quick = tk.Frame(p, bg=C_PANEL)
        quick.pack(fill="x", padx=10, pady=(0,8))
        quick_colors = [
            ("White",  "#ffffff"),
            ("Black",  "#000000"),
            ("Red",    "#ff0000"),
            ("Blue",   "#0057ff"),
            ("Green",  "#00c853"),
            ("Yellow", "#ffd600"),
        ]
        for i, (name, col) in enumerate(quick_colors):
            tk.Button(quick, text=name,
                      bg=col,
                      fg="#000000" if col in ("#ffffff","#ffd600","#00c853") else "#ffffff",
                      font=("Courier", 7, "bold"),
                      bd=0, padx=4, pady=4,
                      cursor="hand2", relief="flat",
                      command=lambda c=col: self._set_bg_color(c)
                      ).grid(row=i//3, column=i%3, padx=2, pady=2, sticky="ew")
        quick.columnconfigure(0, weight=1)
        quick.columnconfigure(1, weight=1)
        quick.columnconfigure(2, weight=1)

        self._btn_full(p, "🎨  CHANGE BACKGROUND", self._change_background, C_GREEN)

        # ── RESET
        self._section(p, "RESET")
        self._btn_full(p, "⟳  RESTORE ORIGINAL", self._restore, C_PINK)

        # Footer
        tk.Label(p, text="Built by Nyoh Leonard · Python + Pillow",
                 bg=C_PANEL, fg="#333333",
                 font=("Courier", 7)).pack(pady=(20, 8))

    # ─────────────────────────────────────────
    #  UI HELPERS
    # ─────────────────────────────────────────
    def _section(self, parent, title):
        f = tk.Frame(parent, bg=C_PANEL)
        f.pack(fill="x", padx=8, pady=(14, 4))
        tk.Label(f, text=title, bg=C_PANEL, fg=C_CYAN,
                 font=("Courier", 9, "bold")).pack(side="left")
        tk.Frame(f, bg=C_BORDER, height=1).pack(
            side="left", fill="x", expand=True, padx=8, pady=6)

    def _slider(self, parent, label, variable, from_, to):
        row = tk.Frame(parent, bg=C_PANEL)
        row.pack(fill="x", padx=10, pady=2)
        tk.Label(row, text=f"{label}:", bg=C_PANEL, fg=C_GRAY,
                 font=("Courier", 8), width=11, anchor="w").pack(side="left")
        tk.Scale(row, variable=variable, from_=from_, to=to,
                 resolution=0.05, orient="horizontal",
                 bg=C_PANEL, fg=C_WHITE, troughcolor=C_BORDER,
                 highlightthickness=0, font=("Courier", 7),
                 sliderlength=14, showvalue=True,
                 length=150).pack(side="right")

    def _btn(self, parent, text, cmd, color,
             side="left", padx=4, pady=4):
        tk.Button(parent, text=text, command=cmd,
                  bg=C_BG, fg=color,
                  activebackground=color, activeforeground=C_BG,
                  font=("Courier", 9, "bold"),
                  bd=0, padx=10, pady=pady,
                  cursor="hand2",
                  highlightthickness=1,
                  highlightbackground=color
                  ).pack(side=side, padx=padx, pady=pady)

    def _btn_full(self, parent, text, cmd, color):
        tk.Button(parent, text=text, command=cmd,
                  bg=C_CARD, fg=color,
                  activebackground=color, activeforeground=C_BG,
                  font=("Courier", 9, "bold"),
                  bd=0, padx=10, pady=8,
                  cursor="hand2",
                  highlightthickness=1,
                  highlightbackground=color
                  ).pack(fill="x", padx=10, pady=4)

    def _draw_placeholder(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 0, CANVAS_W, CANVAS_H,
                                     fill="#0a0a0a", outline="")
        # Grid
        for x in range(0, CANVAS_W, 40):
            self.canvas.create_line(x, 0, x, CANVAS_H, fill="#111111")
        for y in range(0, CANVAS_H, 40):
            self.canvas.create_line(0, y, CANVAS_W, y, fill="#111111")
        # Center text
        cx, cy = CANVAS_W//2, CANVAS_H//2
        self.canvas.create_text(cx, cy-20,
            text="📂", font=("Courier", 40), fill=C_DIM)
        self.canvas.create_text(cx, cy+40,
            text="Click  OPEN IMAGE  to load a photo",
            font=("Courier", 12), fill=C_DIM)

    # ─────────────────────────────────────────
    #  CORE ACTIONS
    # ─────────────────────────────────────────
    def _open(self):
        path = filedialog.askopenfilename(
            title="Open Image",
            filetypes=[("Image files",
                        "*.jpg *.jpeg *.png *.bmp *.gif *.webp *.tiff"),
                       ("All files", "*.*")]
        )
        if not path:
            return
        img = Image.open(path).convert("RGB")
        self.original_image = img.copy()
        self.working_image  = img.copy()
        self.active_filter  = None
        self._reset_sliders()
        self._update_canvas()
        name = os.path.basename(path)
        self._status(f"Opened: {name}  ({img.width} × {img.height} px)")

    def _save(self):
        if self.working_image is None:
            messagebox.showwarning("No Image", "Open an image first!")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"),
                       ("BMP", "*.bmp"), ("All files", "*.*")]
        )
        if not path:
            return
        self.working_image.save(path)
        self._status(f"Saved: {os.path.basename(path)}")
        messagebox.showinfo("Saved!", f"Image saved to:\n{path}")

    def _restore(self):
        if self.original_image is None:
            return
        self.working_image = self.original_image.copy()
        self.active_filter = None
        self._reset_sliders()
        self._update_canvas()
        self._status("Image restored to original")

    def _reset_sliders(self):
        self.brightness_var.set(1.0)
        self.contrast_var.set(1.0)
        self.sharpness_var.set(1.0)
        self.blur_var.set(0.0)

    # ─────────────────────────────────────────
    #  ADJUSTMENTS
    # ─────────────────────────────────────────
    def _apply_adjustments(self):
        if self.original_image is None:
            return
        img = self.original_image.copy()

        # Re-apply active filter first
        if self.active_filter:
            img = self.active_filter(img)

        img = ImageEnhance.Brightness(img).enhance(self.brightness_var.get())
        img = ImageEnhance.Contrast(img).enhance(self.contrast_var.get())
        img = ImageEnhance.Sharpness(img).enhance(self.sharpness_var.get())
        blur = self.blur_var.get()
        if blur > 0:
            img = img.filter(ImageFilter.GaussianBlur(radius=blur))

        self.working_image = img
        self._update_canvas()
        self._status(f"Adjustments applied — Brightness:{self.brightness_var.get():.2f}  "
                     f"Contrast:{self.contrast_var.get():.2f}  "
                     f"Sharpness:{self.sharpness_var.get():.2f}  "
                     f"Blur:{self.blur_var.get():.1f}")

    # ─────────────────────────────────────────
    #  FILTERS
    # ─────────────────────────────────────────
    def _apply_filter(self, fn, name):
        if self.original_image is None:
            messagebox.showwarning("No Image", "Open an image first!")
            return
        self.active_filter = fn
        self.working_image = fn(self.original_image.copy())
        self._update_canvas()
        self._status(f"Filter applied: {name}")

    def _f_grayscale(self):
        self._apply_filter(
            lambda img: img.convert("L").convert("RGB"), "Grayscale")

    def _f_sepia(self):
        def sepia(img):
            img = img.convert("L").convert("RGB")
            r, g, b = img.split()
            import struct
            def _sp(ch, rf, gf, bf):
                return ch.point(lambda p: min(255, int(p*rf)))
            nr = r.point(lambda p: min(255, int(p*1.1)))
            ng = g.point(lambda p: min(255, int(p*0.9)))
            nb = b.point(lambda p: min(255, int(p*0.7)))
            return Image.merge("RGB", (nr, ng, nb))
        self._apply_filter(sepia, "Sepia")

    def _f_invert(self):
        from PIL import ImageChops
        self._apply_filter(
            lambda img: ImageChops.invert(img), "Invert")

    def _f_warm(self):
        def warm(img):
            r, g, b = img.split()
            r = r.point(lambda p: min(255, p + 30))
            b = b.point(lambda p: max(0,   p - 20))
            return Image.merge("RGB", (r, g, b))
        self._apply_filter(warm, "Warm")

    def _f_cool(self):
        def cool(img):
            r, g, b = img.split()
            r = r.point(lambda p: max(0,   p - 20))
            b = b.point(lambda p: min(255, p + 30))
            return Image.merge("RGB", (r, g, b))
        self._apply_filter(cool, "Cool")

    def _f_sketch(self):
        def sketch(img):
            gray = img.convert("L")
            inv  = gray.point(lambda p: 255 - p)
            blur = inv.filter(ImageFilter.GaussianBlur(radius=10))
            from PIL import ImageChops
            result = ImageChops.dodge(gray, blur)
            return result.convert("RGB")
        self._apply_filter(sketch, "Sketch")

    def _f_emboss(self):
        self._apply_filter(
            lambda img: img.filter(ImageFilter.EMBOSS), "Emboss")

    def _f_posterize(self):
        from PIL import ImageOps
        self._apply_filter(
            lambda img: ImageOps.posterize(img, 3), "Posterize")

    def _reset_filters(self):
        if self.original_image is None:
            return
        self.active_filter = None
        self.working_image = self.original_image.copy()
        self._reset_sliders()
        self._update_canvas()
        self._status("All filters removed — back to original")

    # ─────────────────────────────────────────
    #  TEXT OVERLAY
    # ─────────────────────────────────────────
    def _pick_color(self, event=None):
        color = colorchooser.askcolor(title="Pick text color",
                                      initialcolor=self.text_color)
        if color and color[1]:
            self.text_color = color[1]
            self.color_preview.configure(bg=self.text_color)

    def _add_text(self):
        if self.working_image is None:
            messagebox.showwarning("No Image", "Open an image first!")
            return
        text = self.text_var.get().strip()
        if not text:
            messagebox.showwarning("No Text", "Type some text first!")
            return

        img  = self.working_image.copy()
        draw = ImageDraw.Draw(img)
        iw, ih = img.size
        fs = self.fontsize_var.get()

        try:
            font = ImageFont.truetype("arial.ttf", fs)
        except:
            try:
                font = ImageFont.truetype("DejaVuSans.ttf", fs)
            except:
                font = ImageFont.load_default()

        # Get text size
        bbox = draw.textbbox((0, 0), text, font=font)
        tw   = bbox[2] - bbox[0]
        th   = bbox[3] - bbox[1]
        x    = (iw - tw) // 2

        pos = self.text_pos.get()
        if pos == "top":
            y = 20
        elif pos == "center":
            y = (ih - th) // 2
        else:  # bottom
            y = ih - th - 20

        # Shadow
        shadow_col = "#000000"
        for dx, dy in [(-2,-2),(2,-2),(-2,2),(2,2)]:
            draw.text((x+dx, y+dy), text, font=font, fill=shadow_col)

        draw.text((x, y), text, font=font, fill=self.text_color)

        self.working_image = img
        self._update_canvas()
        self._status(f"Text added: \"{text}\" — {pos} · size {fs} · color {self.text_color}")

    # ─────────────────────────────────────────
    #  TRANSFORM
    # ─────────────────────────────────────────
    def _rotate(self, angle):
        if self.working_image is None:
            return
        self.working_image = self.working_image.rotate(
            angle, expand=True)
        self._update_canvas()
        self._status(f"Rotated {abs(angle)}° {'left' if angle < 0 else 'right'}")

    def _flip_h(self):
        if self.working_image is None:
            return
        self.working_image = self.working_image.transpose(
            Image.FLIP_LEFT_RIGHT)
        self._update_canvas()
        self._status("Flipped horizontally")

    def _flip_v(self):
        if self.working_image is None:
            return
        self.working_image = self.working_image.transpose(
            Image.FLIP_TOP_BOTTOM)
        self._update_canvas()
        self._status("Flipped vertically")

    # ─────────────────────────────────────────
    #  BACKGROUND COLOR
    # ─────────────────────────────────────────
    def _pick_bg_color(self, event=None):
        color = colorchooser.askcolor(title="Pick background color",
                                      initialcolor=self.bg_color)
        if color and color[1]:
            self._set_bg_color(color[1])

    def _set_bg_color(self, color):
        self.bg_color = color
        self.bg_preview.configure(bg=color)

    def _change_background(self):
        if self.working_image is None:
            messagebox.showwarning("No Image", "Open an image first!")
            return

        img       = self.working_image.convert("RGBA")
        iw, ih    = img.size
        tolerance = self.tolerance_var.get()

        # Sample the corner pixels to detect background color
        corners = [
            img.getpixel((0, 0)),
            img.getpixel((iw-1, 0)),
            img.getpixel((0, ih-1)),
            img.getpixel((iw-1, ih-1)),
        ]
        # Average corner color as background reference
        bg_r = sum(c[0] for c in corners) // 4
        bg_g = sum(c[1] for c in corners) // 4
        bg_b = sum(c[2] for c in corners) // 4

        # Parse new background color
        hex_col = self.bg_color.lstrip("#")
        nr = int(hex_col[0:2], 16)
        ng = int(hex_col[2:4], 16)
        nb = int(hex_col[4:6], 16)

        # Replace pixels similar to background
        pixels = img.load()
        for y in range(ih):
            for x in range(iw):
                r, g, b, a = pixels[x, y]
                dist = (abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)) / 3
                if dist < tolerance:
                    pixels[x, y] = (nr, ng, nb, 255)

        self.working_image = img.convert("RGB")
        self._update_canvas()
        self._status(f"Background changed to {self.bg_color} "
                     f"(tolerance: {tolerance})")

    # ─────────────────────────────────────────
    #  CANVAS UPDATE
    # ─────────────────────────────────────────
    def _update_canvas(self):
        if self.working_image is None:
            return
        img = self.working_image.copy()
        # Fit to canvas keeping aspect ratio
        img.thumbnail((CANVAS_W, CANVAS_H), Image.LANCZOS)
        # Center on canvas
        cw, ch = CANVAS_W, CANVAS_H
        iw, ih = img.size
        x = (cw - iw) // 2
        y = (ch - ih) // 2
        # Black background
        bg = Image.new("RGB", (cw, ch), (10, 10, 10))
        bg.paste(img, (x, y))
        self.display_photo = ImageTk.PhotoImage(bg)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw",
                                  image=self.display_photo)

    def _status(self, msg):
        self.status_var.set(msg)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
def main():
    # Check Pillow is installed
    try:
        from PIL import Image
    except ImportError:
        import subprocess, sys
        print("Installing Pillow...")
        subprocess.check_call([sys.executable, "-m", "pip",
                               "install", "Pillow"])
        print("Done. Please run the script again.")
        return

    root = tk.Tk()
    app  = PixelStudio(root)
    root.mainloop()

if __name__ == "__main__":
    main()