"""Interfaz de escritorio de SFN. Ejecutar con python gui_sfn_v5.py."""
import tkinter as tk
from tkinter import font
import customtkinter as ctk

from sfn import encrypt, decrypt
from key_expansion import key_expansion
from avalanche import avalanche_test, full_avalanche_test
from main import TEST_VECTORS

PETROLEO = "#156669"
TURQUESA = "#5BAEB2"
AGUA = "#C4E0E1"
CREMA = "#FBF6F1"
BLANCO = "#FFFFFF"
TINTA = "#113F41"
TITULOS = ("Cifrado y descifrado", "Expansión de claves", "Rondas",
           "Efecto avalancha", "Información")


class SFNApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Implementación SFN")
        self.geometry("1160x760")
        self.minsize(890, 570)
        self.configure(fg_color=CREMA)
        fonts = set(font.families(self))
        self.family = next((f for f in ("Raleway", "Segoe UI", "Arial") if f in fonts), "Helvetica")
        self.mono = "Consolas" if "Consolas" in fonts else "Courier"
        self.data = tk.StringVar(value=TEST_VECTORS[0][0])
        self.key = tk.StringVar(value=TEST_VECTORS[0][1])
        self.mode = tk.StringVar(value="Cifrar")
        self.av_data = tk.StringVar(value=TEST_VECTORS[0][0])
        self.bit = tk.StringVar(value="63")
        self.nav = []
        side = ctk.CTkFrame(self, width=225, fg_color=PETROLEO, corner_radius=0)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.label(side, "SFN", 46, CREMA, True).pack(anchor="w", padx=25, pady=(32, 0))
        self.label(side, "CRIPTOGRAFÍA LIGERA", 11, AGUA, True).pack(anchor="w", padx=27)
        ctk.CTkFrame(side, height=2, fg_color=TURQUESA).pack(fill="x", padx=25, pady=32)
        for i, name in enumerate(("Cifrado", "Subclaves", "Rondas", "Avalancha", "Información")):
            btn = ctk.CTkButton(side, text=f"  0{i+1}     {name}", anchor="w", height=45,
                                font=(self.family, 15, "bold"), corner_radius=12,
                                hover_color=TINTA, command=lambda j=i: self.show(j))
            btn.pack(fill="x", padx=14, pady=4)
            self.nav.append(btn)
        self.label(side, "64 bits por bloque\n96 bits de clave\n32 rondas", 14, AGUA,
                   justify="left").pack(side="bottom", anchor="w", padx=26, pady=32)
        self.page = None
        self.show(0)
        self.key.trace_add("write", self.invalidate)
        self.data.trace_add("write", self.invalidate)
        self.av_data.trace_add("write", self.invalidate)
        self.bit.trace_add("write", self.invalidate)

    def label(self, parent, text, size=15, color=PETROLEO, bold=False, mono=False, **kw):
        return ctk.CTkLabel(parent, text=text, text_color=color,
                            font=(self.mono if mono else self.family, size,
                                  "bold" if bold else "normal"), **kw)

    def button(self, parent, text, command, secondary=False):
        return ctk.CTkButton(parent, text=text, command=command, height=40, width=122,
                             corner_radius=12, font=(self.family, 14, "bold"),
                             fg_color=AGUA if secondary else PETROLEO,
                             hover_color=TURQUESA if secondary else TINTA,
                             text_color=TINTA if secondary else BLANCO)

    def box(self, parent, color=BLANCO):
        frame = ctk.CTkFrame(parent, fg_color=color, corner_radius=20)
        frame.pack(fill="x", padx=24, pady=8)
        return frame

    def show(self, index):
        self.index = index
        if self.page is not None:
            self.page.destroy()
        for i, btn in enumerate(self.nav):
            btn.configure(fg_color=AGUA if i == index else PETROLEO,
                          hover_color=AGUA if i == index else TINTA,
                          text_color=TINTA if i == index else CREMA)
        self.page = ctk.CTkScrollableFrame(self, fg_color=CREMA, corner_radius=0,
                                          scrollbar_button_color=TURQUESA)
        self.page.pack(fill="both", expand=True)
        self.label(self.page, f"IMPLEMENTACIÓN SFN     /     0{index+1}", 12, PETROLEO,
                   True).pack(anchor="w", padx=30, pady=(22, 0))
        self.label(self.page, TITULOS[index], 32, PETROLEO, True).pack(
            anchor="w", padx=28, pady=(0, 14))
        if index == 4:
            self.information()
            return
        if index == 0:
            self.home()
            return
        form = self.box(self.page)
        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", padx=22, pady=(18, 8))
        if index == 2:
            self.selector = ctk.CTkOptionMenu(row, values=["Cifrar", "Descifrar"],
                variable=self.mode, fg_color=PETROLEO, button_color=TINTA,
                button_hover_color=PETROLEO, dropdown_fg_color=CREMA,
                dropdown_text_color=PETROLEO, dropdown_hover_color=AGUA,
                command=lambda _: self.change_mode(), height=35)
            self.selector.pack(side="left")
        if index == 1:
            self.label(row, "Clave secreta  ·  96 bits", 16, bold=True).pack(side="left")
        self.vector_menu(row)
        if index != 1:
            title = "Texto cifrado" if index == 2 and self.mode.get()=="Descifrar" else "Texto plano"
            self.field(form, title + "   ·   16 dígitos hexadecimales", self.av_data if index == 3 else self.data)
        if index != 1:
            self.field(form, "Clave   ·   24 dígitos hexadecimales", self.key)
        if index == 3:
            self.field(form, "Bit que se invertirá   ·   0 a 63, de izquierda a derecha", self.bit)
        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", padx=22, pady=(16, 20))
        action = [self.mode.get(), "Generar subclaves", "Mostrar rondas",
                  "Cambiar un bit"][index]
        if index == 1:
            self.button(actions, action, self.run).pack(side="right", padx=(12, 0))
            entry = ctk.CTkEntry(actions, textvariable=self.key, font=(self.mono, 18),
                                 text_color=TINTA, fg_color=CREMA, height=42,
                                 border_color=AGUA, border_width=1, corner_radius=10)
            entry.pack(side="left", fill="x", expand=True)
            entry.bind("<Return>", lambda event: self.run())
        else:
            self.button(actions, action, self.run).pack(side="left")
        if index == 3:
            self.button(actions, "Probar los 64 bits", lambda: self.run(True), True).pack(side="left", padx=10)
        self.output = ctk.CTkFrame(self.page, fg_color="transparent")
        self.output.pack(fill="x", pady=(0, 20))
        self.reset()

    def home(self):
        bar = ctk.CTkFrame(self.page, fg_color="transparent")
        bar.pack(fill="x", padx=25, pady=(0, 10))
        for mode in ("Cifrar", "Descifrar"):
            active = self.mode.get() == mode
            btn = self.button(bar, mode, lambda m=mode: self.pick_mode(m), not active)
            btn.pack(side="left", padx=(0, 6))
        self.vector_menu(bar)
        entry = self.box(self.page)
        result = self.box(self.page, PETROLEO)
        enc = self.mode.get() == "Cifrar"
        self.label(entry, "Entrada", 21, bold=True).pack(anchor="w", padx=22, pady=(17, 1))
        self.field(entry, ("Texto plano" if enc else "Texto cifrado") + "   ·   16 dígitos hex", self.data)
        self.field(entry, "Clave   ·   24 dígitos hex", self.key)
        actions = ctk.CTkFrame(entry, fg_color="transparent")
        actions.pack(fill="x", padx=22, pady=20)
        self.button(actions, self.mode.get() + "   →", self.calculate).pack(side="left")
        self.button(actions, "Limpiar", self.clear, True).pack(side="left", padx=8)
        self.label(result, "Resultado", 21, CREMA, True).pack(anchor="w", padx=22, pady=(17, 8))
        self.label(result, "TEXTO CIFRADO" if enc else "TEXTO RECUPERADO",
                   12, AGUA, True).pack(anchor="w", padx=22)
        self.hex_display = self.label(result, "—", 26, BLANCO, True, True)
        self.hex_display.pack(anchor="w", padx=22, pady=(2, 8))
        ctk.CTkFrame(result, height=1, fg_color=TURQUESA).pack(fill="x", padx=22, pady=5)
        self.status = self.label(result, "", 14, CREMA, justify="left", anchor="w", wraplength=500)
        self.status.pack(fill="x", padx=22, pady=(4, 10))
        controls = ctk.CTkFrame(result, fg_color="transparent")
        controls.pack(side="bottom", fill="x", padx=22, pady=(5, 20))
        self.copy_btn = self.button(controls, "Copiar", self.copy_result, True)
        self.copy_btn.pack(side="left")
        self.reverse_btn = self.button(controls, "Descifrar resultado" if enc else "Volver a cifrar",
                                       lambda: self.reuse(self.answer), True)
        self.reverse_btn.pack(side="left", padx=(8, 0))
        self.round_btn = self.button(controls, "Rondas", self.open_rounds, True)
        self.round_btn.pack(side="left", padx=(8, 0))
        self.invalidate()
        for i, (pt, key, ct) in enumerate(TEST_VECTORS, 1):
            if self.key.get() == key and self.data.get() == (pt if enc else ct):
                self.choose.set(f"Vector {i}")
                break

    def invalidate(self, *_):
        if self.index == 4:
            return
        if self.index != 0:
            self.reset()
            self.choose.set("Cargar ejemplo")
            return
        self.choose.set("Cargar ejemplo")
        self.answer = None
        self.last_trace = ()
        self.round_btn.configure(state="disabled")
        self.hex_display.configure(text="—")
        self.status.configure(text=f"Pulsa {self.mode.get()} para ver el resultado.")
        self.copy_btn.configure(state="disabled", text="Copiar")
        self.reverse_btn.configure(state="disabled")

    def calculate(self):
        data, key = self.data.get().strip().upper(), self.key.get().strip().upper()
        enc = self.mode.get() == "Cifrar"
        try:
            self.answer, trace = (encrypt if enc else decrypt)(data, key)
            self.last_trace = tuple(trace)
            self.round_btn.configure(state="normal")
        except ValueError as exc:
            self.invalidate()
            self.status.configure(text=str(exc))
            return
        self.hex_display.configure(text=self.answer)
        self.copy_btn.configure(state="normal", text="Copiar")
        self.reverse_btn.configure(state="normal")
        message = "32 rondas completadas  ·  64 bits"
        self.choose.set("Cargar ejemplo")
        for i, (pt, k, ct) in enumerate(TEST_VECTORS, 1):
            if key == k and data == (pt if enc else ct):
                self.choose.set(f"Vector {i}")
                match = self.answer == (ct if enc else pt)
                message = f"Vector {i}  ·  " + ("Coincide con el artículo" if match else "Resultado distinto al esperado")
                break
        self.status.configure(text=message)

    def vector_menu(self, parent):
        choices = [f"Vector {n}" for n in range(1, len(TEST_VECTORS) + 1)]
        self.choose = ctk.CTkOptionMenu(
            parent, values=choices, width=170, height=38, corner_radius=11,
            fg_color=AGUA, button_color=AGUA, text_color=TINTA,
            button_hover_color=TURQUESA, dropdown_fg_color=BLANCO,
            dropdown_text_color=PETROLEO, dropdown_hover_color=AGUA,
            font=(self.family, 14, "bold"), command=self.load_vector)
        self.choose.pack(side="right")
        self.choose.set("Cargar ejemplo")

    def load_vector(self, name):
        pt, key, ct = TEST_VECTORS[int(name.split()[-1]) - 1]
        self.key.set(key)
        if self.index == 3:
            self.av_data.set(pt)
            self.bit.set("63")
        elif self.index in (0, 2):
            self.data.set(ct if self.mode.get() == "Descifrar" else pt)
        self.reset()
        self.choose.set(name)

    def information(self):
        intro = self.box(self.page, PETROLEO)
        for i, (number, name) in enumerate((
            ("64 bits", "Bloque"), ("96 bits", "Clave"),
            ("32", "Rondas"), ("33", "Subclaves"),
        )):
            intro.grid_columnconfigure(i, weight=1, uniform="stats")
            self.label(intro, number, 23, BLANCO, True).grid(row=0, column=i, pady=(13, 0))
            self.label(intro, name, 13, CREMA, True).grid(row=1, column=i, pady=(0, 10))

        def section(title):
            card = self.box(self.page)
            self.label(card, title, 18, PETROLEO, True).pack(
                anchor="w", padx=20, pady=(12, 6))
            return card

        def line(card, title, text, last=False):
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=(2, 13 if last else 2))
            self.label(row, title, 13, TINTA, True, width=108, height=28,
                       corner_radius=10, fg_color=AGUA).pack(side="left", anchor="n")
            self.label(row, text, 14, TINTA, anchor="w", justify="left",
                       wraplength=410).pack(side="left", padx=(12, 0))

        key = section("01   La clave secreta")
        line(key, "RK  ·  64 bits", "Subclave inicial RK⁰. Cada ronda genera la siguiente.")
        line(key, "CK  ·  32 bits", "Un bit por ronda elige la estructura de cifrado.", True)

        routes = section("02   Dos estructuras complementarias")
        grid = ctk.CTkFrame(routes, fg_color="transparent")
        grid.pack(fill="x", padx=18, pady=(0, 6))
        for col in range(3):
            grid.grid_columnconfigure(col, weight=1, uniform="routes")
        for r, values in enumerate((("Bit CK", "Cifrado", "Expansión"),
                                    ("0", "SP", "Feistel"), ("1", "Feistel", "SP"))):
            for col, value in enumerate(values):
                bg = PETROLEO if r == 0 else (CREMA if value == "Feistel" else "#EFF7F6")
                self.label(grid, value, 14, BLANCO if r == 0 else TINTA, True,
                           fg_color=bg, height=29).grid(row=r, column=col, sticky="ew")
        line(routes, "SP", "Sustituye valores y mezcla filas y columnas del bloque.")
        line(routes, "Feistel", "Transforma una mitad y la combina con la otra por XOR.", True)

        flow = section("03   Cifrado y descifrado")
        line(flow, "Cifrar", "Rondas 0 → 31. Después se intercambian las mitades y se aplica XOR con RK³².")
        line(flow, "Descifrar", "XOR con RK³², intercambio de mitades y rondas 31 → 0 en sentido inverso.", True)

        experiment = section("04   Efecto avalancha")
        line(experiment, "Prueba", "Cambia un bit del mensaje y conserva la misma clave.")
        line(experiment, "Medida", "Cuenta los bits distintos entre cifrados. Referencia media ideal: 32 de 64 (50 %).", True)
        self.label(self.page, "Li et al. (2018)  ·  SFN: A new lightweight block cipher",
                   12, PETROLEO).pack(pady=(0, 15))

    def open_rounds(self):
        if self.answer is None:
            return
        result, rows, example = self.answer, self.last_trace, self.choose.get()
        self.show(2)
        self.choose.set(example)
        self.round_results(result, rows)

    def round_results(self, result, rows):
        enc = self.mode.get() == "Cifrar"
        box = self.box(self.output, AGUA)
        title = "Texto cifrado" if enc else "Texto recuperado"
        self.label(box, title, 14, bold=True).pack(anchor="w", padx=22, pady=(12, 0))
        self.label(box, result, 23, TINTA, True, True).pack(side="left", padx=22, pady=(0, 15))
        self.button(box, "Descifrar resultado" if enc else "Volver a cifrar",
                    lambda: self.reuse(result)).pack(side="right", padx=(6, 18), pady=(0, 15))
        self.button(box, "Copiar", lambda: self.copy(result)).pack(side="right", pady=(0, 15))
        # La transformación con RK32 queda fuera de las 32 rondas.
        rows = list(rows)
        _, expansion = key_expansion(self.key.get().strip().upper())
        rk32 = expansion[-1][4]
        if not enc:
            self.boundary_step(self.data.get().strip().upper(), rows[0][3], rk32, False)
        self.paged_table(rows, "rounds")
        if enc:
            self.boundary_step(rows[-1][4], result, rk32, True)

    def boundary_step(self, source, expected, rk32, encrypting):
        """Mostrar la operación externa a la traza y verificar su continuidad."""
        def swap(block):
            return block[8:] + block[:8]

        def xor(block):
            return f"{int(block, 16) ^ int(rk32, 16):016X}"

        if encrypting:
            title = "Transformación final  ·  Después de la ronda 31"
            middle = swap(source)
            end = xor(middle)
            steps = (("Salida de la ronda 31", source),
                     ("1   Intercambio de mitades", middle),
                     ("Subclave RK³²", rk32),
                     ("2   XOR con RK³²  ·  Texto cifrado", end))
        else:
            title = "Transformación inicial  ·  Antes de la ronda 31"
            middle = xor(source)
            end = swap(middle)
            steps = (("Texto cifrado", source),
                     ("Subclave RK³²", rk32),
                     ("1   XOR con RK³²", middle),
                     ("2   Intercambio de mitades", end))
        box = self.box(self.output)
        self.label(box, title, 17, PETROLEO, True).pack(anchor="w", padx=20, pady=(13, 6))
        for i, (name, value) in enumerate(steps):
            line = ctk.CTkFrame(box, fg_color=AGUA if i == 3 else BLANCO, corner_radius=9)
            line.pack(fill="x", padx=15, pady=(0, 13 if i == 3 else 1))
            self.label(line, name, 14, TINTA, i == 3).pack(side="left", padx=10, pady=2)
            grouped = " ".join(value[k:k+4] for k in range(0, 16, 4))
            self.label(line, grouped, 15, PETROLEO, True, True).pack(side="right", padx=10)
        if end != expected.upper():
            self.message("Revisa la traza. La transformación con RK³² no coincide con el estado esperado.")


    def paged_table(self, rows, kind):
        """Mantener el orden de la traza, también al descifrar."""
        avalanche = kind == "avalanche"
        if avalanche:
            heading, unit = "64 pruebas de avalancha", "Bits"
            titles = ("Bit invertido", "Bits distintos", "Cambio")
            weights = (1, 1, 1)
        elif kind == "rounds":
            heading, unit = ("Cifrado" if self.mode.get() == "Cifrar" else "Descifrado"), "Rondas"
            titles = ("Ronda", "CK", "Estructura", "Entrada", "Salida")
            weights = (1, 1, 2, 4, 4)
        else:
            heading, unit = "33 subclaves", "RK"
            titles = ("Subclave", "CK", "Origen", "Ronda que la genera", "Valor hexadecimal")
            weights = (1, 1, 2, 4, 4)
        rows = list(rows)
        page_size = 10
        pages = (len(rows) + page_size - 1) // page_size
        if not rows:
            self.message("No hay rondas para mostrar.")
            return

        card = self.box(self.output)
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(14, 10))
        self.label(top, heading, 19, TINTA, True).pack(side="left")
        if kind == "keys":
            self.label(top, "RK inicial + 32 generadas", 13, PETROLEO).pack(side="left", padx=10)
        counter = self.label(top, "", 13, PETROLEO, True)
        counter.pack(side="right")

        grid = ctk.CTkFrame(card, fg_color=BLANCO, corner_radius=0)
        grid.pack(fill="x", padx=14)
        for j, (title, weight) in enumerate(zip(titles, weights)):
            grid.grid_columnconfigure(j, weight=weight)
            self.label(grid, title, 13, BLANCO, True, fg_color=PETROLEO,
                       height=35).grid(row=0, column=j, sticky="ew")

        cells = []
        for i in range(page_size):
            bg = BLANCO if i % 2 == 0 else "#EFF7F6"
            line = []
            for j in range(len(titles)):
                if j == 2:
                    wrap = ctk.CTkFrame(grid, fg_color=bg, corner_radius=0)
                    wrap.grid(row=i+1, column=j, sticky="nsew")
                    cell = self.label(wrap, "", 12, TINTA, True, width=78,
                                      height=23, corner_radius=11)
                    cell.pack(padx=5, pady=5, expand=True)
                else:
                    cell = self.label(grid, "", 14, PETROLEO if j == 4 else TINTA,
                                      j in (0, 4), j >= 3, height=33, fg_color=bg)
                    cell.grid(row=i+1, column=j, sticky="nsew")
                line.append(cell)
            cells.append(line)

        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.pack(fill="x", padx=16, pady=13)
        number = 0
        buttons = []

        def display(page):
            nonlocal number
            number = max(0, min(pages-1, page))
            start = page_size * number
            chunk = rows[start:start+page_size]
            counter.configure(text=f"{unit} {chunk[0][0]}–{chunk[-1][0]}   ·   Página {number+1} de {pages}")
            for i, line in enumerate(cells):
                for j, cell in enumerate(line):
                    wrapper = cell.master if j == 2 else cell
                    if i >= len(chunk):
                        wrapper.grid_remove()
                        continue
                    wrapper.grid(row=i+1, column=j, sticky="nsew")
                    value = chunk[i][j]
                    if j == 2 and avalanche:
                        cell.configure(text=value, fg_color=AGUA, text_color=TINTA)
                    elif j == 2 and value == "Inicial":
                        cell.configure(text=value, fg_color=PETROLEO, text_color=BLANCO)
                    elif kind == "keys" and j == 0:
                        cell.configure(text=f"RK{value}")
                    elif kind == "keys" and j == 3:
                        cell.configure(text=str(value))
                    elif j == 2:
                        cell.configure(text=value, fg_color=AGUA if value == "SP" else "#F5E9DC",
                                       text_color=TINTA if value == "SP" else "#754726")
                    elif j >= 3:
                        cell.configure(text=" ".join(value[k:k+4] for k in range(0, 16, 4)))
                    else:
                        cell.configure(text=f"{value:02d}" if j == 0 else str(value))
            for i, button in enumerate(buttons):
                button.configure(fg_color=PETROLEO if i == number else CREMA,
                                 text_color=BLANCO if i == number else TINTA,
                                 hover_color=TINTA if i == number else AGUA)
            prev_btn.configure(state="disabled" if number == 0 else "normal")
            next_btn.configure(state="disabled" if number == pages-1 else "normal")

        def control(parent, text, cmd, width):
            return ctk.CTkButton(parent, text=text, command=cmd, width=width, height=33,
                fg_color=CREMA, hover_color=AGUA, text_color=TINTA, corner_radius=10,
                text_color_disabled="#819A99", font=(self.family, 13, "bold"))

        prev_btn = control(footer, "‹   Anterior", lambda: display(number-1), 102)
        next_btn = control(footer, "Siguiente   ›", lambda: display(number+1), 102)
        prev_btn.pack(side="left")
        next_btn.pack(side="right")
        numbers = ctk.CTkFrame(footer, fg_color="transparent")
        numbers.pack()
        for i in range(pages):
            b = control(numbers, str(i+1), lambda n=i: display(n), 34)
            b.pack(side="left", padx=3)
            buttons.append(b)
        display(0)

    def pick_mode(self, mode):
        if self.mode.get() != mode:
            if self.answer is not None:
                self.data.set(self.answer)
            elif self.choose.get().startswith("Vector "):
                pt, _, ct = TEST_VECTORS[int(self.choose.get().split()[-1]) - 1]
                self.data.set(pt if mode == "Cifrar" else ct)
            self.mode.set(mode)
            self.show(0)

    def copy_result(self):
        if self.answer is not None:
            self.copy(self.answer)
            self.copy_btn.configure(text="Copiado")

    def field(self, parent, name, var):
        self.label(parent, name, 14, bold=True).pack(anchor="w", padx=23, pady=(7, 2))
        entry = ctk.CTkEntry(parent, textvariable=var, font=(self.mono, 18),
                             text_color=TINTA, fg_color=CREMA, height=42,
                             border_color=AGUA, border_width=1, corner_radius=10)
        entry.pack(fill="x", padx=22)
        if self.index == 0:
            return
        entry.bind("<Return>", lambda event: self.run())

    def change_mode(self):
        self.show(self.index)

    def clear(self):
        self.key.set("")
        self.data.set("")
        self.reset()

    def reset(self):
        if self.index == 0:
            self.invalidate()
            self.choose.set("Cargar ejemplo")
            return
        for child in self.output.winfo_children():
            child.destroy()

    def message(self, text):
        box = self.box(self.output, AGUA)
        self.label(box, text, 15, TINTA, True, wraplength=530).pack(padx=18, pady=16)

    def run(self, full=False):
        if self.index == 0:
            self.calculate()
            return
        for child in self.output.winfo_children():
            child.destroy()
        key, data = self.key.get().strip().upper(), self.data.get().strip().upper()
        try:
            if self.index == 1:
                _, expansion = key_expansion(key)
                rows = [(0, "—", "Inicial", "—", key[:16])]
                rows.extend((i+1, bit, structure, i, following)
                            for i, bit, structure, _, following in expansion)
                self.paged_table(rows, "keys")
            elif self.index == 3:
                self.avalanche(self.av_data.get().strip().upper(), key, full)
            else:
                fn = encrypt if self.mode.get() == "Cifrar" else decrypt
                result, rows = fn(data, key)
                self.round_results(result, rows)
        except ValueError as exc:
            self.message("Revisa los datos. " + str(exc))

    def copy(self, result):
        self.clipboard_clear()
        self.clipboard_append(result)

    def reuse(self, result):
        self.data.set(result)
        self.mode.set("Descifrar" if self.mode.get()=="Cifrar" else "Cifrar")
        self.show(self.index)
        self.run()

    def avalanche(self, data, key, full):
        if full:
            r = full_avalanche_test(data, key)
            self.message(f"Media de {r['total_experiments']} pruebas   ·   {r['average']:.2f} bits"
                         f"   ·   {r['average_percentage']:.2f} %\n"
                         f"Mínimo {r['minimum']}    /    Máximo {r['maximum']}")
            self.paged_table(
                       [(v["bit_position"], v["changed_bits"], f"{v['percentage']:.2f} %")
                        for v in r["results"]], "avalanche")
            return
        try:
            bit = int(self.bit.get())
        except ValueError:
            raise ValueError("Indica un bit del 0 al 63.") from None
        r = avalanche_test(data, key, bit)
        self.message(f"Cambian {r['changed_bits']} de 64 bits   ·   {r['percentage']:.2f} %")
        box = self.box(self.output)
        self.label(box, "Cifrados original y modificado  ·  Los cambios se resaltan en verde oscuro",
                   13, bold=True, wraplength=525).pack(pady=(13, 3))
        for name in ("original", "modified"):
            self.label(box, r[name+"_ciphertext"], 16, mono=True).pack(pady=(6, 0))
            grid = ctk.CTkFrame(box, fg_color="transparent")
            grid.pack(pady=(3, 10))
            for j, digit in enumerate(r[name+"_binary"]):
                changed = r["differences"][j]
                self.label(grid, digit, 13, BLANCO if changed else TINTA, True, True,
                           width=23, height=22, corner_radius=5,
                           fg_color=PETROLEO if changed else AGUA).grid(
                    row=j//16, column=j%16, padx=1, pady=1)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    SFNApp().mainloop()
