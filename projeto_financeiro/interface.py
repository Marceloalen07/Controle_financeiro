import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

import financeiro


FONTE = "Segoe UI"
DICA = "Dica: selecione uma movimentação e pressione Delete para excluí-la."

# ======================================
# PALETAS DE CORES
# ======================================

TEMA_CLARO = {
    "fundo": "#f4f6fb", "painel": "#ffffff", "zebra": "#f7f8fd",
    "texto": "#1f2937", "sub": "#6b7280", "entrada": "#ffffff",
    "borda": "#e2e6ef", "botao": "#eceff6", "hover": "#dde2ee",
    "destaque": "#4f46e5", "destaque_hover": "#4338ca",
    "selecao": "#dfe3ff", "selecao_texto": "#1e1b4b",
    "ok": "#16a34a", "erro": "#dc2626"
}

TEMA_ESCURO = {
    "fundo": "#12131a", "painel": "#1c1e2b", "zebra": "#212334",
    "texto": "#e5e7eb", "sub": "#9ca3af", "entrada": "#262938",
    "borda": "#2f3245", "botao": "#2a2d3e", "hover": "#363a50",
    "destaque": "#6366f1", "destaque_hover": "#818cf8",
    "selecao": "#3b3f78", "selecao_texto": "#ffffff",
    "ok": "#4ade80", "erro": "#f87171"
}


def formatar_dinheiro(centavos):
    """Converte centavos para o formato monetário brasileiro."""
    valor = centavos / 100
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


class AplicativoFinanceiro:

    def __init__(self, janela):
        self.janela = janela
        self.tema_escuro = False
        self.saldo_atual = 0
        self.tabela = None
        self.cartoes = {}
        self.combos = []
        self.id_aviso = None

        self.janela.title("Controle Financeiro Pessoal")
        self.janela.geometry("1000x720")
        self.janela.minsize(860, 640)

        self.configurar_estilo()
        self.aplicar_tema()
        self.criar_interface()
        self.aplicar_tema()  # recolore os widgets criados agora
        self.atualizar_tela()

    # ======================================
    # TEMA
    # ======================================

    def configurar_estilo(self):
        self.estilo = ttk.Style()
        self.estilo.theme_use("clam")

        # Remove a borda padrão da tabela
        self.estilo.layout(
            "Treeview", [("Treeview.treearea", {"sticky": "nswe"})]
        )

    def estilizar_botao(self, nome, bg, hover, fg="#ffffff",
                        fonte=(FONTE, 10), padding=(14, 8)):
        e = self.estilo
        e.configure(
            nome, background=bg, foreground=fg, bordercolor=bg,
            lightcolor=bg, darkcolor=bg, focuscolor=bg,
            borderwidth=0, relief="flat", font=fonte, padding=padding
        )
        estados = [("pressed", hover), ("active", hover)]
        e.map(
            nome, background=estados, bordercolor=estados,
            lightcolor=estados, darkcolor=estados,
            foreground=[("active", fg)]
        )

    def aplicar_tema(self):

        c = TEMA_ESCURO if self.tema_escuro else TEMA_CLARO
        self.cores = c
        e = self.estilo

        self.janela.configure(bg=c["fundo"])

        # Base
        e.configure(
            ".", font=(FONTE, 10), background=c["fundo"],
            foreground=c["texto"], bordercolor=c["borda"]
        )
        e.configure("TFrame", background=c["fundo"])
        e.configure(
            "Card.TFrame", background=c["painel"], relief="solid",
            borderwidth=1, bordercolor=c["borda"],
            lightcolor=c["borda"], darkcolor=c["borda"]
        )
        e.configure("Plain.TFrame", background=c["painel"])

        # Textos
        e.configure("TLabel", background=c["fundo"], foreground=c["texto"])
        e.configure("Titulo.TLabel", font=(FONTE, 22, "bold"))
        e.configure("Sub.TLabel", foreground=c["sub"])
        e.configure(
            "CardTitle.TLabel", background=c["painel"],
            font=(FONTE, 11, "bold")
        )
        e.configure(
            "CardSub.TLabel", background=c["painel"], foreground=c["sub"]
        )

        # Botões
        self.estilizar_botao("TButton", c["botao"], c["hover"], c["texto"])
        self.estilizar_botao(
            "Primary.TButton", c["destaque"], c["destaque_hover"],
            fonte=(FONTE, 10, "bold")
        )
        self.estilizar_botao(
            "Excluir.TButton", "#dc2626", "#b91c1c",
            fonte=(FONTE, 10, "bold"), padding=(18, 10)
        )

        # Campos de texto
        foco = [("focus", c["destaque"])]
        e.configure(
            "TEntry", fieldbackground=c["entrada"], foreground=c["texto"],
            insertcolor=c["texto"], bordercolor=c["borda"],
            lightcolor=c["borda"], darkcolor=c["borda"], padding=6
        )
        e.map("TEntry", bordercolor=foco, lightcolor=foco, darkcolor=foco)

        e.configure(
            "TCombobox", fieldbackground=c["entrada"],
            background=c["botao"], foreground=c["texto"],
            arrowcolor=c["texto"], bordercolor=c["borda"],
            lightcolor=c["borda"], darkcolor=c["borda"], padding=5
        )
        e.map(
            "TCombobox",
            fieldbackground=[("readonly", c["entrada"])],
            foreground=[("readonly", c["texto"])],
            selectbackground=[("readonly", c["entrada"])],
            selectforeground=[("readonly", c["texto"])],
            background=[("active", c["hover"])],
            bordercolor=foco, lightcolor=foco, darkcolor=foco
        )

        # Lista suspensa dos comboboxes
        self.janela.option_add("*TCombobox*Listbox.font", (FONTE, 10))
        self.janela.option_add("*TCombobox*Listbox.background", c["entrada"])
        self.janela.option_add("*TCombobox*Listbox.foreground", c["texto"])
        self.janela.option_add(
            "*TCombobox*Listbox.selectBackground", c["selecao"]
        )
        self.janela.option_add(
            "*TCombobox*Listbox.selectForeground", c["selecao_texto"]
        )
        for combo in self.combos:
            try:
                self.janela.tk.eval(
                    f"[ttk::combobox::PopdownWindow {combo}].f.l configure"
                    f" -background {c['entrada']} -foreground {c['texto']}"
                    f" -selectbackground {c['selecao']}"
                    f" -selectforeground {c['selecao_texto']}"
                )
            except tk.TclError:
                pass

        # Tabela
        e.configure(
            "Treeview", rowheight=36, font=(FONTE, 10),
            background=c["painel"], fieldbackground=c["painel"],
            foreground=c["texto"], borderwidth=0
        )
        e.map(
            "Treeview",
            background=[("selected", c["selecao"])],
            foreground=[("selected", c["selecao_texto"])]
        )
        e.configure(
            "Treeview.Heading", font=(FONTE, 10, "bold"), padding=10,
            background=c["botao"], foreground=c["texto"], relief="flat",
            bordercolor=c["borda"], lightcolor=c["botao"],
            darkcolor=c["botao"]
        )
        e.map("Treeview.Heading", background=[("active", c["hover"])])

        e.configure(
            "Vertical.TScrollbar", background=c["botao"],
            troughcolor=c["painel"], bordercolor=c["painel"],
            arrowcolor=c["texto"], lightcolor=c["botao"],
            darkcolor=c["botao"]
        )
        e.map("Vertical.TScrollbar", background=[("active", c["hover"])])

        # Cartões de resumo (widgets tk comuns)
        cor_saldo = c["ok"] if self.saldo_atual >= 0 else c["erro"]
        cor_valor = {
            "receitas": c["ok"], "despesas": c["erro"], "saldo": cor_saldo
        }
        cor_barra = {
            "receitas": c["ok"], "despesas": c["erro"],
            "saldo": c["destaque"]
        }

        for chave, w in self.cartoes.items():
            w["quadro"].config(bg=c["painel"], highlightbackground=c["borda"])
            w["barra"].config(bg=cor_barra[chave])
            w["valor"].config(bg=c["painel"], fg=cor_valor[chave])
            w["titulo"].config(bg=c["painel"], fg=c["sub"])

        # Cores das linhas da tabela
        if self.tabela is not None:
            self.tabela.tag_configure("par", background=c["painel"])
            self.tabela.tag_configure("impar", background=c["zebra"])
            self.tabela.tag_configure("receita", foreground=c["ok"])
            self.tabela.tag_configure("despesa", foreground=c["erro"])

    def alternar_tema(self):

        self.tema_escuro = not self.tema_escuro
        self.aplicar_tema()
        self.limpar_aviso()

        self.botao_tema.config(
            text="☀ Modo claro" if self.tema_escuro else "🌙 Modo escuro"
        )

    # ======================================
    # AVISOS (substituem o pop-up de sucesso)
    # ======================================

    def mostrar_aviso(self, texto):

        if self.id_aviso:
            self.janela.after_cancel(self.id_aviso)

        self.label_aviso.config(
            text=f"✔  {texto}", foreground=self.cores["ok"]
        )
        self.id_aviso = self.janela.after(4000, self.limpar_aviso)

    def limpar_aviso(self):

        if self.id_aviso:
            self.janela.after_cancel(self.id_aviso)
            self.id_aviso = None

        self.label_aviso.config(text=DICA, foreground=self.cores["sub"])

    # ======================================
    # INTERFACE
    # ======================================

    def criar_interface(self):

        # CABEÇALHO

        cabecalho = ttk.Frame(self.janela)
        cabecalho.pack(fill="x", padx=25, pady=(18, 8))

        bloco = ttk.Frame(cabecalho)
        bloco.pack(side="left")

        ttk.Label(
            bloco, text="Controle Financeiro Pessoal",
            style="Titulo.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            bloco,
            text=f"Hoje, {date.today().strftime('%d/%m/%Y')}  ·  "
                 "acompanhe suas receitas e despesas",
            style="Sub.TLabel"
        ).pack(anchor="w")

        self.botao_tema = ttk.Button(
            cabecalho, text="🌙 Modo escuro", command=self.alternar_tema,
            cursor="hand2"
        )
        self.botao_tema.pack(side="right")

        # INDICADORES

        frame_cards = ttk.Frame(self.janela)
        frame_cards.pack(fill="x", padx=20, pady=6)

        for chave, titulo in [
            ("receitas", "▲  Receitas"),
            ("despesas", "▼  Despesas"),
            ("saldo", "●  Saldo atual")
        ]:
            quadro = tk.Frame(frame_cards, highlightthickness=1, bd=0)
            quadro.pack(side="left", fill="both", expand=True, padx=5)

            barra = tk.Frame(quadro, width=5)
            barra.pack(side="left", fill="y")

            rotulo = tk.Label(
                quadro, text=titulo, font=(FONTE, 10), anchor="w"
            )
            rotulo.pack(anchor="w", padx=14, pady=(10, 0))

            valor = tk.Label(
                quadro, text="R$ 0,00", font=(FONTE, 22, "bold"), anchor="w"
            )
            valor.pack(anchor="w", padx=14, pady=(0, 10))

            self.cartoes[chave] = {
                "quadro": quadro, "barra": barra,
                "valor": valor, "titulo": rotulo
            }

        # RODAPÉ
        # IMPORTANTE: tudo que fica no rodapé é posicionado ANTES da
        # tabela, para que o espaço dos botões fique sempre reservado.

        barra_status = ttk.Frame(self.janela)
        barra_status.pack(side="bottom", fill="x", padx=25, pady=(0, 10))

        self.label_aviso = ttk.Label(
            barra_status, text=DICA, style="Sub.TLabel"
        )
        self.label_aviso.pack(side="left")

        ttk.Button(
            barra_status, text="✗  Excluir selecionada",
            command=self.excluir, style="Excluir.TButton", cursor="hand2"
        ).pack(side="right")

        # FORMULÁRIO

        formulario = ttk.Frame(self.janela, style="Card.TFrame", padding=14)
        formulario.pack(fill="x", padx=25, pady=8)

        ttk.Label(
            formulario, text="Nova movimentação", style="CardTitle.TLabel"
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        # Tipo
        ttk.Label(formulario, text="Tipo", style="CardSub.TLabel").grid(
            row=1, column=0, sticky="w", padx=6
        )
        self.tipo = ttk.Combobox(
            formulario, values=["Receita", "Despesa"],
            state="readonly", font=(FONTE, 10)
        )
        self.tipo.set("Despesa")
        self.tipo.grid(row=2, column=0, padx=6, pady=(2, 8), sticky="ew")

        # Descrição
        ttk.Label(formulario, text="Descrição", style="CardSub.TLabel").grid(
            row=1, column=1, sticky="w", padx=6
        )
        self.descricao = ttk.Entry(formulario, font=(FONTE, 11))
        self.descricao.grid(row=2, column=1, padx=6, pady=(2, 8), sticky="ew")

        # Valor
        ttk.Label(formulario, text="Valor (R$)", style="CardSub.TLabel").grid(
            row=1, column=2, sticky="w", padx=6
        )
        self.valor = ttk.Entry(formulario, font=(FONTE, 11))
        self.valor.grid(row=2, column=2, padx=6, pady=(2, 8), sticky="ew")

        # Categoria
        ttk.Label(formulario, text="Categoria", style="CardSub.TLabel").grid(
            row=3, column=0, sticky="w", padx=6
        )
        self.categoria = ttk.Combobox(
            formulario,
            values=[
                "Alimentação", "Transporte", "Moradia", "Estudos",
                "Lazer", "Trabalho", "Saúde", "Outros"
            ],
            font=(FONTE, 10)
        )
        self.categoria.grid(row=4, column=0, padx=6, pady=(2, 0), sticky="ew")

        # Data
        ttk.Label(
            formulario, text="Data (DD/MM/AAAA)", style="CardSub.TLabel"
        ).grid(row=3, column=1, sticky="w", padx=6)
        self.data = ttk.Entry(formulario, font=(FONTE, 11))
        self.data.insert(0, date.today().strftime("%d/%m/%Y"))
        self.data.grid(row=4, column=1, padx=6, pady=(2, 0), sticky="ew")

        # Botão de adicionar
        ttk.Button(
            formulario, text="＋  Adicionar", command=self.adicionar,
            style="Primary.TButton", cursor="hand2"
        ).grid(row=4, column=2, padx=6, pady=(2, 0), sticky="ew")

        formulario.columnconfigure(0, weight=1, uniform="col")
        formulario.columnconfigure(1, weight=2, uniform="col2")
        formulario.columnconfigure(2, weight=1, uniform="col")

        self.combos.extend([self.tipo, self.categoria])

        for campo in (self.descricao, self.valor, self.data):
            campo.bind("<Return>", lambda e: self.adicionar())

        # HISTÓRICO

        card_tabela = ttk.Frame(self.janela, style="Card.TFrame", padding=14)
        card_tabela.pack(fill="both", expand=True, padx=25, pady=6)

        self.label_historico = ttk.Label(
            card_tabela, text="Histórico de movimentações",
            style="CardTitle.TLabel"
        )
        self.label_historico.pack(anchor="w", pady=(0, 8))

        tabela_frame = ttk.Frame(card_tabela, style="Plain.TFrame")
        tabela_frame.pack(fill="both", expand=True)

        colunas = ("data", "tipo", "descricao", "categoria", "valor")

        self.tabela = ttk.Treeview(
            tabela_frame, columns=colunas, show="headings",
            selectmode="browse", height=4
        )

        configuracao = {
            "data": ("Data", 110, "center"),
            "tipo": ("Tipo", 110, "center"),
            "descricao": ("Descrição", 280, "w"),
            "categoria": ("Categoria", 150, "center"),
            "valor": ("Valor", 140, "e")
        }

        for coluna in colunas:
            titulo, largura, alinhamento = configuracao[coluna]
            self.tabela.heading(coluna, text=titulo)
            self.tabela.column(
                coluna, width=largura, minwidth=80, anchor=alinhamento
            )

        barra = ttk.Scrollbar(
            tabela_frame, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=barra.set)

        self.tabela.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        # Mensagem exibida quando ainda não há movimentações
        self.label_vazio = ttk.Label(
            tabela_frame, text="Nenhuma movimentação cadastrada ainda.",
            style="CardSub.TLabel", font=(FONTE, 11)
        )

        self.tabela.bind("<Delete>", lambda e: self.excluir())

    # ======================================
    # AÇÕES
    # ======================================

    def adicionar(self):
        try:
            tipo = self.tipo.get()
            descricao = self.descricao.get()
            categoria = self.categoria.get()

            texto_valor = (
                self.valor.get()
                .strip()
                .replace(" ", "")
                .replace(",", ".")
            )

            try:
                valor_decimal = float(texto_valor)
            except ValueError:
                raise ValueError("Informe um valor válido, como 25,90.")

            if not 0 < valor_decimal < 1e12:
                raise ValueError(
                    "O valor deve ser maior que zero."
                )

            valor_centavos = round(valor_decimal * 100)

            try:
                data_obj = datetime.strptime(
                    self.data.get().strip(), "%d/%m/%Y"
                ).date()
            except ValueError:
                raise ValueError(
                    "Informe uma data válida no formato DD/MM/AAAA."
                )

            financeiro.adicionar_movimentacao(
                tipo,
                descricao,
                valor_centavos,
                categoria,
                data_obj.isoformat()
            )

            self.descricao.delete(0, tk.END)
            self.valor.delete(0, tk.END)

            self.atualizar_tela()
            self.mostrar_aviso("Movimentação adicionada!")
            self.descricao.focus_set()

        except ValueError as erro:
            messagebox.showerror(
                "Dados inválidos",
                str(erro) or "Informe um valor válido.",
                parent=self.janela
            )

        except OSError as erro:
            messagebox.showerror(
                "Erro ao salvar",
                f"Não foi possível salvar os dados:\n{erro}",
                parent=self.janela
            )

    def atualizar_tela(self):
        movimentacoes = financeiro.carregar_movimentacoes()
        resumo = financeiro.calcular_resumo(movimentacoes)

        self.saldo_atual = resumo["saldo"]

        self.cartoes["receitas"]["valor"].config(
            text=formatar_dinheiro(resumo["receitas"])
        )
        self.cartoes["despesas"]["valor"].config(
            text=formatar_dinheiro(resumo["despesas"])
        )
        self.cartoes["saldo"]["valor"].config(
            text=formatar_dinheiro(resumo["saldo"])
        )

        # O saldo muda de cor (verde ou vermelho) conforme o valor
        self.aplicar_tema()

        # Limpa a tabela antes de atualizar.
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        # Exibe as movimentações mais recentes primeiro.
        ordenadas = sorted(
            movimentacoes,
            key=lambda item: (item["data"], item["id"]),
            reverse=True
        )

        for posicao, movimento in enumerate(ordenadas):
            data_formatada = datetime.strptime(
                movimento["data"], "%Y-%m-%d"
            ).strftime("%d/%m/%Y")

            if movimento["tipo"] == "Receita":
                tipo = "▲ Receita"
                valor = "+ " + formatar_dinheiro(movimento["valor_centavos"])
                tag_tipo = "receita"
            else:
                tipo = "▼ Despesa"
                valor = "- " + formatar_dinheiro(movimento["valor_centavos"])
                tag_tipo = "despesa"

            # Linhas alternadas (zebra) + cor do tipo
            tags = ("impar" if posicao % 2 else "par", tag_tipo)

            self.tabela.insert(
                "", "end", iid=str(movimento["id"]), tags=tags,
                values=(
                    data_formatada,
                    tipo,
                    movimento["descricao"],
                    movimento["categoria"],
                    valor
                )
            )

        total = len(ordenadas)
        self.label_historico.config(
            text=f"Histórico de movimentações ({total})"
        )

        if total:
            self.label_vazio.place_forget()
        else:
            self.label_vazio.place(relx=0.5, rely=0.5, anchor="center")

    def excluir(self):
        selecionados = self.tabela.selection()

        if not selecionados:
            messagebox.showwarning(
                "Atenção",
                "Selecione uma movimentação para excluir.",
                parent=self.janela
            )
            return

        valores = self.tabela.item(selecionados[0], "values")

        confirmar = messagebox.askyesno(
            "Confirmar exclusão",
            "Deseja realmente excluir esta movimentação?\n\n"
            f"{valores[2]}  ({valores[4]})",
            parent=self.janela
        )

        if confirmar:
            try:
                financeiro.excluir_movimentacao(
                    int(selecionados[0])
                )
                self.atualizar_tela()
                self.mostrar_aviso("Movimentação excluída!")

            except (ValueError, OSError) as erro:
                messagebox.showerror(
                    "Erro",
                    str(erro),
                    parent=self.janela
                )