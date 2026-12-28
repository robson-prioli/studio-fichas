from pathlib import Path
from tkinter import messagebox
import customtkinter as ctk
from openpyxl import load_workbook


PASTA_ALUNOS = Path(__file__).parent / "Alunos"


abertas = {}


COLUNAS = ["series", "repeticoes", "descanso", "peso"]



def listar_alunos():
    alunos = []
    for pasta in PASTA_ALUNOS.iterdir():
        if pasta.is_dir():
            alunos.append(pasta.name)
    return sorted(alunos)


def ler_ficha(arquivo):
    planilha = load_workbook(arquivo)
    aba = planilha.active
    ficha = []

    for linha in aba.iter_rows(min_row=2, values_only=True):
        item = {
            "exercicio": linha[0],
            "series": linha[1],
            "repeticoes": linha[2],
            "descanso": linha[3],
            "peso": linha[4],
        }
        ficha.append(item)

    return ficha


def listar_treinos(aluno):
    pasta = PASTA_ALUNOS / aluno
    return sorted(pasta.glob("treino_*.xlsx"))


def limpar(area):
    for peca in area.winfo_children():
        peca.destroy()


def atualizar(caixas, total):
    feitos = 0

    for caixa in caixas:
        if caixa.get():
            feitos = feitos + 1
            caixa.configure(text_color="#4caf50")
        else:
            caixa.configure(text_color="white")

    if feitos == len(caixas):
        total.configure(text="Treino concluído!")
    else:
        total.configure(text=f"Concluídos: {feitos} de {len(caixas)}")


def criar_cabecalho(tabela):
    titulos = ["Exercício", "Séries", "Repetições", "Descanso", "Peso (kg)"]
    for coluna, texto in enumerate(titulos):
        rotulo = ctk.CTkLabel(tabela, text=texto, font=("Segoe UI", 13, "bold"))
        rotulo.grid(row=0, column=coluna, padx=5, pady=6)


def abrir_aluno(aluno):
    limpar(area_treinos)

    treinos = listar_treinos(aluno)
    titulo.configure(text=f"Aluno: {aluno} (Treinos {len(treinos)})")

    for arquivo in treinos:
        botao = ctk.CTkButton(area_treinos, text=arquivo.stem.replace("_", " "), width=80, command=lambda a=arquivo: abrir_treino(a))
        botao.pack(side="left", padx=4)

    if not treinos:
        texto = ctk.CTkLabel(area_treinos, text="Nenhum treino encontrado")
        texto.pack()


def mostrar_lista(event=None):
    limpar(lista)
    termo = busca.get().lower()

    encontrados = 0
    for aluno in listar_alunos():
        if termo in aluno.lower():
            botao = ctk.CTkButton(lista, text=aluno, command=lambda a=aluno: abrir_aluno(a))
            botao.pack(fill="x", pady=4)
            encontrados = 1
    
    if encontrados == 0:
        texto = ctk.CTkLabel(lista, text="Nenhum aluno encontrado", anchor="w")
        texto.pack(fill="x", padx=10, pady=4)


def organizar():
    for posicao, card in enumerate(abertas.values()):
        card.grid(row=posicao // 2, column=posicao % 2, sticky="nsew", padx=8, pady=8)
    mostrar_abertas()   # novo


def mostrar_abertas():
    limpar(area_abertas)

    contagem = {}
    for arquivo in abertas:
        aluno = arquivo.parent.name
        contagem[aluno] = contagem.get(aluno, 0) + 1

    for aluno, quantidade in contagem.items():
        texto = ctk.CTkLabel(area_abertas, text=f"{aluno} ({quantidade})", anchor="w")
        texto.pack(fill="x", padx=5, pady=4)


def fechar_todas():
    if messagebox.askyesno("Fechar fichas", "Fechar todas as fichas abertas?"):
        for card in abertas.values():
            card.destroy()
        abertas.clear()
        organizar()


def fechar_ficha(arquivo):
    card = abertas.pop(arquivo)
    card.destroy()
    organizar()


def abrir_treino(arquivo):
    if arquivo in abertas:
        return

    ficha = ler_ficha(arquivo)
    caixas = []

    card = ctk.CTkFrame(area_ficha)
    abertas[arquivo] = card

    nome = ctk.CTkLabel(card, text=f"{arquivo.parent.name} - {arquivo.stem.replace('_', ' ')}", font=("Segoe UI", 16, "bold"))
    nome.pack(pady=8)

    tabela = ctk.CTkFrame(card)
    tabela.pack(fill="x", padx=10, pady=10)
    tabela.grid_columnconfigure(0, weight=1)
    criar_cabecalho(tabela)

    for linha, item in enumerate(ficha, start=1):
        caixa = ctk.CTkCheckBox(tabela, text=item["exercicio"], command=lambda: atualizar(caixas, total))
        caixa.grid(row=linha, column=0, sticky="w", padx=10, pady=6)
        caixas.append(caixa)

        for coluna, campo in enumerate(COLUNAS, start=1):
            celula = ctk.CTkLabel(tabela, text=item[campo] or "-")
            celula.grid(row=linha, column=coluna, padx=5, pady=6)

    total = ctk.CTkLabel(card, text="", anchor="w")
    total.pack(fill="x", padx=10, pady=4)
    atualizar(caixas, total)

    fechar = ctk.CTkButton(card, text="Fechar ficha", fg_color="#7f2020", hover_color="#c62828", command=lambda: fechar_ficha(arquivo))
    fechar.pack(padx=10, pady=10)

    organizar()


ctk.set_appearance_mode("dark")

janela = ctk.CTk()
janela.title("Studio de Fichas")
janela.geometry("1500x800")

painel_direito = ctk.CTkFrame(janela)
painel_direito.pack(side="right", fill="y")

titulo_abertas = ctk.CTkLabel(painel_direito, text="FICHAS ABERTAS", font=("Segoe UI", 13, "bold"))
titulo_abertas.pack(pady=10)

area_abertas = ctk.CTkScrollableFrame(painel_direito, width=180)
area_abertas.pack(fill="both", expand=True)

botao_todas = ctk.CTkButton(painel_direito, text="Fechar todas", fg_color="#7f2020", hover_color="#c62828", command=fechar_todas)
botao_todas.pack(padx=10, pady=10)

painel = ctk.CTkFrame(janela)
painel.pack(side="left", fill="y")

busca = ctk.CTkEntry(painel, placeholder_text="Buscar aluno...")
busca.pack(fill="x", padx=10, pady=10)
busca.bind("<KeyRelease>", mostrar_lista)

lista = ctk.CTkScrollableFrame(painel, width=250)
lista.pack(fill="both", expand=True)

titulo = ctk.CTkLabel(janela, text="Escolha um aluno", font=("Segoe UI", 24))
titulo.pack(pady=20)

area_treinos = ctk.CTkFrame(janela, height=30, fg_color="transparent")
area_treinos.pack()

area_ficha = ctk.CTkScrollableFrame(janela)
area_ficha.pack(fill="both", expand=True, padx=20, pady=20)
area_ficha.grid_columnconfigure((0, 1), weight=1)

mostrar_lista()

janela.after(100, lambda: janela.state("zoomed"))
janela.mainloop()