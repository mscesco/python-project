"""
CRUD simples com FastAPI usando SQLite.

Este arquivo usa o módulo db_sqlite.py (SQLite) para persistência.
A lógica das rotas e templates foi preservada.

Observação de segurança: senhas continuam em texto claro para manter comportamento didático.
"""
import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from db_sqlite import get_db

app = FastAPI()

# Configura templates e static
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Caminho do DB SQLite
DB_PATH = "app.db"

# Sessão simples em memória
usuarios_logados = {}  # chave: request.client.host -> valor: cliente_id

def usuario_logado(request: Request):
    """Retorna o id do usuário logado (ou None)."""
    return usuarios_logados.get(request.client.host)

# ---------- Autenticação ----------
@app.get("/", response_class=HTMLResponse)
def login_get(request: Request):
    """Exibe a tela de login (primeira página)."""
    return templates.TemplateResponse("login.html", {"request": request, "mensagem": ""})

@app.post("/", response_class=HTMLResponse)
def login_post(request: Request, email: str = Form(...), senha: str = Form(...)):
    """Processa o login. Se válido, registra no dicionário de sessões e redireciona."""
    db = get_db(DB_PATH)
    usuario = db.find_client_by_email_password(email, senha)
    if usuario:
        usuarios_logados[request.client.host] = usuario["id"]
        return RedirectResponse(url="/clientes", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "mensagem": "Login inválido. Verifique email/senha."})

@app.get("/logout")
def logout(request: Request):
    """Desloga o usuário removendo a entrada do dicionário."""
    usuarios_logados.pop(request.client.host, None)
    return RedirectResponse(url="/")

# ---------- CLIENTES ----------
@app.get("/clientes", response_class=HTMLResponse)
def clientes(request: Request):
    """Lista clientes (página protegida)."""
    if not usuario_logado(request):
        return RedirectResponse(url="/")
    db = get_db(DB_PATH)
    clientes = db.list_clients()
    return templates.TemplateResponse("clientes.html", {"request": request, "clientes": clientes})

@app.post("/clientes", response_class=HTMLResponse)
def criar_cliente(request: Request, nome: str = Form(...), email: str = Form(...), senha: str = Form(...)):
    """Cria um cliente novo e salva no DB."""
    db = get_db(DB_PATH)
    db.insert_client({"nome": nome, "email": email, "senha": senha})
    return RedirectResponse(url="/clientes", status_code=302)

@app.get("/clientes/delete/{id}", response_class=HTMLResponse)
def del_cliente(request: Request, id: int):
    """Remove cliente (se estiver logado)."""
    if not usuario_logado(request):
        return RedirectResponse(url="/")
    db = get_db(DB_PATH)
    db.delete_client(id)
    return RedirectResponse(url="/clientes", status_code=302)

# ---------- PRODUTOS ----------
@app.get("/produtos", response_class=HTMLResponse)
def produtos(request: Request):
    """Lista produtos (página protegida)."""
    if not usuario_logado(request):
        return RedirectResponse(url="/")
    db = get_db(DB_PATH)
    produtos = db.list_products()
    return templates.TemplateResponse("produtos.html", {"request": request, "produtos": produtos})

@app.post("/produtos", response_class=HTMLResponse)
def criar_produto(request: Request, descricao: str = Form(...), qtde_estoque: int = Form(...), valor: float = Form(...)):
    """Cria produto novo e salva no DB."""
    db = get_db(DB_PATH)
    db.insert_product({"descricao": descricao, "qtde_estoque": int(qtde_estoque), "valor": float(valor)})
    return RedirectResponse(url="/produtos", status_code=302)

@app.get("/produtos/delete/{id}", response_class=HTMLResponse)
def del_produto(request: Request, id: int):
    """Remove produto (se estiver logado)."""
    if not usuario_logado(request):
        return RedirectResponse(url="/")
    db = get_db(DB_PATH)
    db.delete_product(id)
    return RedirectResponse(url="/produtos", status_code=302)

# ---------- CARRINHO ----------
@app.get("/carrinho", response_class=HTMLResponse)
def carrinho(request: Request):
    """Lista itens do carrinho e mostra formulários para adicionar."""
    if not usuario_logado(request):
        return RedirectResponse(url="/")
    db = get_db(DB_PATH)
    carrinhos = db.list_carts()
    clientes = db.list_clients()
    produtos = db.list_products()
    # Enriquecer cada item do carrinho com nomes para exibição
    for car in carrinhos:
        cliente = next((c for c in clientes if c["id"] == car["cliente_id"]), {})
        produto = next((p for p in produtos if p["id"] == car["produto_id"]), {})
        car["cliente_nome"] = cliente.get("nome", "")
        car["produto_desc"] = produto.get("descricao", "")
    return templates.TemplateResponse("carrinho.html", {"request": request, "carrinhos": carrinhos, "clientes": clientes, "produtos": produtos})

@app.post("/carrinho", response_class=HTMLResponse)
def criar_carrinho(request: Request, cliente_id: int = Form(...), produto_id: int = Form(...), qtde: int = Form(...)):
    """Adiciona item ao carrinho e diminui o estoque do produto."""
    db = get_db(DB_PATH)
    produto = db.get_product(produto_id)
    if produto and produto["qtde_estoque"] >= int(qtde):
        # diminui estoque
        new_stock = produto["qtde_estoque"] - int(qtde)
        db.update_product_stock(produto_id, new_stock)
        valor_total = produto["valor"] * int(qtde)
        db.insert_cart({"cliente_id": int(cliente_id), "produto_id": int(produto_id), "qtde": int(qtde), "valor_total": valor_total})
    # Se estoque insuficiente, apenas não faz nada
    return RedirectResponse(url="/carrinho", status_code=302)

@app.get("/carrinho/delete/{id}", response_class=HTMLResponse)
def del_carrinho(request: Request, id: int):
    """Remove item do carrinho e devolve o estoque ao produto."""
    if not usuario_logado(request):
        return RedirectResponse(url="/")
    db = get_db(DB_PATH)
    item = db.get_cart(id)
    if item:
        produto = db.get_product(item["produto_id"])
        if produto:
            db.update_product_stock(produto["id"], produto["qtde_estoque"] + item["qtde"])
        db.delete_cart(id)
    return RedirectResponse(url="/carrinho", status_code=302)

# ---------- INICIALIZAÇÃO ----------
@app.on_event("startup")
def startup():
    """Cria o banco e adiciona usuário admin padrão ao iniciar a aplicação."""
    db = get_db(DB_PATH)
    # Verifica se já existe algum cliente
    clientes = db.list_clients()
    if not clientes:
        # Adiciona usuário admin padrão
        db.insert_client({
            "nome": "admin",
            "email": "admin@local",
            "senha": "admin"
        })
        print("Usuário admin criado: admin@local / admin")