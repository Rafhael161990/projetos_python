import customtkinter as ctk
from PIL import Image
import math
import re
import os
import sys


def caminho_recurso(nome: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, nome)


ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# ==========================================
# ESTADO GLOBAL E FUNÇÕES MATEMÁTICAS
# ==========================================
memoria = 0.0
is_2nd = False
is_hyp = False
mostrando_historico = False
menu_aberto = False
acabou_de_calcular = False
modo_atual = "cientifica"  # "cientifica" ou "padrao"
historico = []
botoes_ref = {}
botoes_por_texto = {}
botoes_cientificos_widgets = []
mapa_posicoes_originais = []

display = None
lbl_memoria = None
frame_botoes = None
frame_hist = None
frame_hist_scroll = None
frame_menu_modo = None
btn_alternar_modo = None
btn_2nd = None
btn_hyp = None

math_funcs = {
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "sec": lambda x: 1 / math.cos(math.radians(x)),
    "csc": lambda x: 1 / math.sin(math.radians(x)),
    "cot": lambda x: 1 / math.tan(math.radians(x)),
    "asin": lambda x: math.degrees(math.asin(x)),
    "acos": lambda x: math.degrees(math.acos(x)),
    "atan": lambda x: math.degrees(math.atan(x)),
    "asec": lambda x: math.degrees(math.acos(1 / x)),
    "acsc": lambda x: math.degrees(math.asin(1 / x)),
    "acot": lambda x: math.degrees(math.atan(1 / x)),
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "sech": lambda x: 1 / math.cosh(x),
    "csch": lambda x: 1 / math.sinh(x),
    "coth": lambda x: 1 / math.tanh(x),
    "asinh": math.asinh,
    "acosh": math.acosh,
    "atanh": math.atanh,
    "asech": lambda x: math.acosh(1 / x),
    "acsch": lambda x: math.asinh(1 / x),
    "acoth": lambda x: math.atanh(1 / x),
    "log": math.log10,
    "ln": math.log,
    "sqrt": math.sqrt,
    "pi": math.pi,
    "e": math.e,
    "fact": math.factorial,
    "mod": math.fmod,
    "exp": math.exp,
    "abs": abs,
}

traducoes_funcoes = [
    ("sinh⁻¹", "asinh"),
    ("cosh⁻¹", "acosh"),
    ("tanh⁻¹", "atanh"),
    ("sech⁻¹", "asech"),
    ("csch⁻¹", "acsch"),
    ("coth⁻¹", "acoth"),
    ("sin⁻¹", "asin"),
    ("cos⁻¹", "acos"),
    ("tan⁻¹", "atan"),
    ("sec⁻¹", "asec"),
    ("csc⁻¹", "acsc"),
    ("cot⁻¹", "acot"),
]

# Layout compacto do modo Comum: (texto, linha_no_frame_botoes, coluna_no_frame_botoes)
# Operadores aritméticos ficam um abaixo do outro na coluna 3.
LAYOUT_PADRAO = [
    ("C", 0, 0), ("⌫", 0, 1), ("+/-", 0, 2), ("/", 0, 3),
    ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("*", 1, 3),
    ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("-", 2, 3),
    ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("+", 3, 3),
    ("0", 4, 0), (".", 4, 1), ("=", 4, 2),
]


def avaliar_expressao(expressao: str):
    preparada = expressao
    for visual, interno in traducoes_funcoes:
        preparada = preparada.replace(visual, interno)

    preparada = (
        preparada.replace("π", "pi")
        .replace("√", "sqrt")
        .replace("x²", "**2")
        .replace("^", "**")
    )
    preparada = re.sub(r"(\d+\.?\d*)!", r"fact(\1)", preparada)
    return eval(preparada, {"__builtins__": None}, math_funcs)


def escrever_visor(texto: str):
    display.delete(0, ctk.END)
    display.insert(0, texto)


# ==========================================
# FUNÇÕES DA CALCULADORA
# ==========================================
def clicar_botao(valor):
    global acabou_de_calcular
    valor_str = str(valor)

    if acabou_de_calcular and valor_str == "0":
        acabou_de_calcular = False
        limpar_tela()
        return

    acabou_de_calcular = False
    atual = display.get()
    operadores_continuacao = {"+", "-", "*", "/", ".", "^", "mod", "!", ")"}

    if atual == "Erro" or (atual == "0" and valor_str not in operadores_continuacao):
        escrever_visor(valor_str)
    else:
        escrever_visor(atual + valor_str)


def limpar_tela():
    global acabou_de_calcular
    acabou_de_calcular = False
    escrever_visor("0")


def apagar_ultimo():
    global acabou_de_calcular
    acabou_de_calcular = False
    atual = display.get()
    escrever_visor(atual[:-1] if len(atual) > 1 else "0")


def calcular():
    global acabou_de_calcular
    conta_original = display.get()
    if conta_original == "0":
        return

    try:
        resultado = avaliar_expressao(conta_original)
        if isinstance(resultado, float) and resultado.is_integer():
            resultado = int(resultado)
        else:
            resultado = round(resultado, 8)

        escrever_visor(str(resultado))
        historico.append(f"{conta_original} = {resultado}")
        acabou_de_calcular = True
    except Exception:
        escrever_visor("Erro")
        acabou_de_calcular = False


def alternar_sinal():
    global acabou_de_calcular
    acabou_de_calcular = False
    atual = display.get()
    if atual in ("0", "Erro"):
        return
    escrever_visor(atual[1:] if atual.startswith("-") else "-" + atual)


def processar_tecla(evento):
    tecla = evento.char
    nome_tecla = evento.keysym

    if nome_tecla in ("Return", "KP_Enter"):
        calcular()
    elif nome_tecla == "BackSpace":
        apagar_ultimo()
    elif nome_tecla in ("Escape", "Delete"):
        limpar_tela()
    elif tecla in "0123456789+-*/().^":
        clicar_botao(tecla)
    elif tecla.lower() == "e":
        clicar_botao("e")

    return "break"


# ==========================================
# NAVEGAÇÃO, MENU HAMBÚRGUER E MODOS
# ==========================================
def fechar_menu_modo():
    global menu_aberto
    menu_aberto = False
    frame_menu_modo.place_forget()


def atualizar_opcao_menu():
    if btn_alternar_modo is None:
        return
    if modo_atual == "cientifica":
        btn_alternar_modo.configure(text="Comum", command=lambda: selecionar_modo("padrao"))
    else:
        btn_alternar_modo.configure(text="Científica", command=lambda: selecionar_modo("cientifica"))


def toggle_menu_modo():
    global menu_aberto
    atualizar_opcao_menu()
    menu_aberto = not menu_aberto
    if menu_aberto:
        frame_menu_modo.place(x=8, y=42)
        frame_menu_modo.lift()
    else:
        fechar_menu_modo()


def selecionar_modo(novo_modo: str):
    global modo_atual, is_2nd, is_hyp
    modo_atual = novo_modo

    if modo_atual == "padrao":
        is_2nd = False
        is_hyp = False
        atualizar_botoes()

    aplicar_visibilidade_botoes()
    atualizar_opcao_menu()
    fechar_menu_modo()


def aplicar_visibilidade_botoes():
    for botao in botoes_por_texto.values():
        botao.grid_remove()

    if modo_atual == "cientifica":
        for i in range(5):
            frame_botoes.grid_columnconfigure(i, weight=1)
        for i in range(9):
            frame_botoes.grid_rowconfigure(i, weight=1)
        for botao, linha_orig, col_orig in mapa_posicoes_originais:
            botao.configure(font=("Roboto", 13, "bold"))
            botao.grid(row=linha_orig - 1, column=col_orig, sticky="nsew", padx=2, pady=1)
    else:
        for i in range(4):
            frame_botoes.grid_columnconfigure(i, weight=1)
        frame_botoes.grid_columnconfigure(4, weight=0)

        for i in range(5):
            frame_botoes.grid_rowconfigure(i, weight=1)
        for i in range(5, 9):
            frame_botoes.grid_rowconfigure(i, weight=0)

        for texto, linha, col in LAYOUT_PADRAO:
            botao = botoes_por_texto[texto]
            botao.configure(font=("Roboto", 15, "bold"))
            botao.grid(row=linha, column=col, sticky="nsew", padx=3, pady=3)


def toggle_historico():
    global mostrando_historico
    fechar_menu_modo()
    mostrando_historico = not mostrando_historico

    if mostrando_historico:
        frame_botoes.grid_remove()
        frame_hist.grid(row=2, column=0, columnspan=5, sticky="nsew")

        for widget in frame_hist_scroll.winfo_children():
            widget.destroy()

        if not historico:
            ctk.CTkLabel(frame_hist_scroll, text="Nenhum cálculo ainda.", font=("Roboto", 14)).pack(pady=20)
        else:
            for item in reversed(historico):
                ctk.CTkLabel(frame_hist_scroll, text=item, font=("Roboto", 14), anchor="w").pack(fill="x", pady=5)
    else:
        frame_hist.grid_remove()
        frame_botoes.grid(row=2, column=0, columnspan=5, sticky="nsew")


# ==========================================
# MEMÓRIA E FUNÇÕES CIENTÍFICAS
# ==========================================
def alterar_memoria(sinal: int):
    global memoria
    try:
        valor = avaliar_expressao(display.get())
        memoria += sinal * valor
        lbl_memoria.configure(text="M+" if sinal > 0 else "M-")
    except Exception:
        pass


def memoria_mostrar():
    global acabou_de_calcular
    acabou_de_calcular = False
    escrever_visor(str(memoria))


def memoria_limpar():
    global memoria
    memoria = 0.0
    lbl_memoria.configure(text="")


def toggle_2nd():
    global is_2nd
    is_2nd = not is_2nd
    atualizar_botoes()


def toggle_hyp():
    global is_hyp
    is_hyp = not is_hyp
    atualizar_botoes()


def atualizar_botoes():
    for base, btn in botoes_ref.items():
        novo_texto = base
        tamanho_fonte = 13

        if base in {"sin", "cos", "tan", "sec", "csc", "cot"}:
            if is_2nd and is_hyp:
                novo_texto, tamanho_fonte = f"{base}h⁻¹", 10
            elif is_2nd:
                novo_texto, tamanho_fonte = f"{base}⁻¹", 11
            elif is_hyp:
                novo_texto, tamanho_fonte = f"{base}h", 12
        elif base == "log":
            novo_texto = "10^" if is_2nd else "log"
        elif base == "ln":
            novo_texto = "e^" if is_2nd else "ln"

        btn.configure(text=novo_texto, font=("Roboto", tamanho_fonte, "bold"))

    if btn_2nd:
        btn_2nd.configure(fg_color="#ff9f0a" if is_2nd else "#444444")
    if btn_hyp:
        btn_hyp.configure(fg_color="#ff9f0a" if is_hyp else "#444444")


# ==========================================
# INTERFACE GRÁFICA
# ==========================================
LARGURA, ALTURA = 320, 580

janela = ctk.CTk()
janela.title("Calculadora")
janela.resizable(False, False)

try:
    janela.iconbitmap(caminho_recurso("calculadora.ico"))
except Exception:
    pass

janela.grid_rowconfigure(0, weight=1)
janela.grid_columnconfigure(0, weight=1)
janela.bind("<Key>", processar_tecla)
janela.focus_set()

frame_teclado = ctk.CTkFrame(janela, fg_color="transparent")
frame_teclado.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
frame_teclado.grid_rowconfigure(0, weight=0)  # Barra superior (menu + histórico)
frame_teclado.grid_rowconfigure(1, weight=0)  # Visor
frame_teclado.grid_rowconfigure(2, weight=1)  # Grade de botões / Histórico

for i in range(5):
    frame_teclado.grid_columnconfigure(i, weight=1)

# --- BARRA SUPERIOR (HAMBÚRGUER À ESQUERDA / HISTÓRICO À DIREITA) ---
barra_topo = ctk.CTkFrame(frame_teclado, fg_color="transparent", height=34)
barra_topo.grid(row=0, column=0, columnspan=5, sticky="ew", pady=(0, 4))
barra_topo.grid_columnconfigure(1, weight=1)

btn_menu = ctk.CTkButton(
    barra_topo,
    text="☰",
    width=38,
    height=32,
    font=("Roboto", 16, "bold"),
    fg_color="#333333",
    hover_color="#555555",
    corner_radius=8,
    command=toggle_menu_modo,
)
btn_menu.grid(row=0, column=0, sticky="w")

btn_historico = ctk.CTkButton(
    barra_topo,
    text="🕒",
    width=38,
    height=32,
    font=("Roboto", 16, "bold"),
    fg_color="#ff453a",
    hover_color="#555555",
    corner_radius=8,
    command=toggle_historico,
)
btn_historico.grid(row=0, column=2, sticky="e")

# --- VISOR ---
display_frame = ctk.CTkFrame(frame_teclado, corner_radius=10, fg_color="#343638", height=85)
display_frame.grid(row=1, column=0, columnspan=5, padx=2, pady=(0, 6), sticky="nsew")
display_frame.grid_propagate(False)

lbl_memoria = ctk.CTkLabel(display_frame, text="", font=("Roboto", 12, "bold"), text_color="#ff9f0a")
lbl_memoria.pack(side="left", padx=(10, 0))

display = ctk.CTkEntry(
    display_frame, font=("Roboto", 24), justify="right", border_width=0, fg_color="transparent"
)
display.insert(0, "0")
display.pack(side="right", fill="both", expand=True)

# --- GRADE DE BOTÕES ---
frame_botoes = ctk.CTkFrame(frame_teclado, fg_color="transparent")
frame_botoes.grid(row=2, column=0, columnspan=5, sticky="nsew")

botoes = [
    ("MC", 1, 0), ("MR", 1, 1), ("M+", 1, 2), ("M-", 1, 3), ("+/-", 1, 4),
    ("2nd", 2, 0), ("hyp", 2, 1), ("sec", 2, 2), ("csc", 2, 3), ("cot", 2, 4),
    ("sin", 3, 0), ("cos", 3, 1), ("tan", 3, 2), ("log", 3, 3), ("ln", 3, 4),
    ("1/x", 4, 0), ("|x|", 4, 1), ("n!", 4, 2), ("exp", 4, 3), ("mod", 4, 4),
    ("√", 5, 0), ("x²", 5, 1), ("^", 5, 2), ("(", 5, 3), (")", 5, 4),
    ("π", 6, 0), ("7", 6, 1), ("8", 6, 2), ("9", 6, 3), ("/", 6, 4),
    ("e", 7, 0), ("4", 7, 1), ("5", 7, 2), ("6", 7, 3), ("*", 7, 4),
    ("C", 8, 0), ("1", 8, 1), ("2", 8, 2), ("3", 8, 3), ("-", 8, 4),
    ("⌫", 9, 0), ("0", 9, 1), (".", 9, 2), ("=", 9, 3), ("+", 9, 4),
]

COR_CIENTIFICA = "#5e5ce6"
COR_NUMERO = "#333333"
COR_OPERADOR = "#ff9f0a"
COR_ACAO = "#ff453a"
COR_IGUAL = "#30d158"
COR_MEMORIA = "#1c1c1e"
COR_MODO = "#444444"

acoes_especiais = {
    "C": (limpar_tela, COR_ACAO),
    "⌫": (apagar_ultimo, COR_ACAO),
    "=": (calcular, COR_IGUAL),
    "M+": (lambda: alterar_memoria(1), COR_MEMORIA),
    "M-": (lambda: alterar_memoria(-1), COR_MEMORIA),
    "MR": (memoria_mostrar, COR_MEMORIA),
    "MC": (memoria_limpar, COR_MEMORIA),
    "+/-": (alternar_sinal, COR_MEMORIA),
    "2nd": (toggle_2nd, COR_MODO),
    "hyp": (toggle_hyp, COR_MODO),
    "n!": (lambda: clicar_botao("!"), COR_CIENTIFICA),
    "mod": (lambda: clicar_botao("mod"), COR_MODO),
    "1/x": (lambda: clicar_botao("1/"), COR_CIENTIFICA),
    "exp": (lambda: clicar_botao("exp("), COR_MODO),
    "|x|": (lambda: clicar_botao("abs("), COR_CIENTIFICA),
}

cientificos_padrao = {"sin", "cos", "tan", "sec", "csc", "cot", "log", "ln", "√", "x²", "^", "π", "e", "(", ")"}

for texto, linha, coluna in botoes:
    if texto in acoes_especiais:
        cmd, cor = acoes_especiais[texto]
    elif texto in {"/", "*", "-", "+"}:
        cmd, cor = (lambda t=texto: clicar_botao(t)), COR_OPERADOR
    elif texto in cientificos_padrao:
        cmd, cor = (lambda t=texto: clicar_botao(t)), COR_CIENTIFICA
    else:
        cmd, cor = (lambda t=texto: clicar_botao(t)), COR_NUMERO

    botao = ctk.CTkButton(
        frame_botoes,
        text=texto,
        font=("Roboto", 13, "bold"),
        command=cmd,
        fg_color=cor,
        hover_color="#555555",
        corner_radius=10,
        height=32,
    )
    botao.grid(row=linha - 1, column=coluna, sticky="nsew", padx=2, pady=1)
    mapa_posicoes_originais.append((botao, linha, coluna))
    botoes_por_texto[texto] = botao

    if texto == "2nd":
        btn_2nd = botao
    elif texto == "hyp":
        btn_hyp = botao
    elif texto in {"sin", "cos", "tan", "sec", "csc", "cot", "log", "ln"}:
        botoes_ref[texto] = botao

for i in range(5):
    frame_botoes.grid_columnconfigure(i, weight=1)
for i in range(9):
    frame_botoes.grid_rowconfigure(i, weight=1)

# --- MENU SUSPENSO (HAMBÚRGUER) ---
frame_menu_modo = ctk.CTkFrame(janela, fg_color="#252528", border_width=1, border_color="#555555", corner_radius=10)
ctk.CTkLabel(frame_menu_modo, text="Alternar modo", font=("Roboto", 12, "bold"), text_color="#aaaaaa").pack(
    anchor="w", padx=12, pady=(8, 4)
)
btn_alternar_modo = ctk.CTkButton(
    frame_menu_modo,
    text="Comum",
    anchor="w",
    fg_color="transparent",
    hover_color="#3a3a3f",
    command=lambda: selecionar_modo("padrao"),
)
btn_alternar_modo.pack(fill="x", padx=6, pady=(2, 8))

# ==========================================
# HISTÓRICO E TELA DE ABERTURA
# ==========================================
frame_hist = ctk.CTkFrame(frame_teclado, fg_color="transparent")
frame_hist.grid_columnconfigure(0, weight=1)
frame_hist.grid_rowconfigure(1, weight=1)

ctk.CTkLabel(frame_hist, text="Histórico de Cálculos", font=("Roboto", 20, "bold")).grid(row=0, column=0, pady=15)
frame_hist_scroll = ctk.CTkScrollableFrame(frame_hist, fg_color="#2b2b2b", corner_radius=10)
frame_hist_scroll.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")

frame_teclado.grid_remove()
frame_splash = ctk.CTkFrame(janela, fg_color="#1a1a1a", corner_radius=0)
frame_splash.grid(row=0, column=0, sticky="nsew")

try:
    img_calculadora = ctk.CTkImage(light_image=Image.open(caminho_recurso("calculadora.jpg")), size=(200, 300))
    ctk.CTkLabel(frame_splash, text="", image=img_calculadora).pack(expand=True)
except Exception as e:
    print(f"Erro ao carregar imagem: {e}")
    ctk.CTkLabel(
        frame_splash, text="Calculadora\nCarregando...", font=("Roboto", 24, "bold"), text_color="white"
    ).pack(expand=True)


def iniciar_calculadora():
    frame_splash.destroy()
    frame_teclado.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)


janela.after(2000, iniciar_calculadora)

janela.update_idletasks()
x = (janela.winfo_screenwidth() // 2) - (LARGURA // 2)
y = (janela.winfo_screenheight() // 2) - (ALTURA // 2)
janela.geometry(f"{LARGURA}x{ALTURA}+{x}+{y}")

janela.mainloop()
