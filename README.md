# CRUD FastAPI com JSON local – Clientes, Produtos e Carrinho

Este repositório contém uma aplicação simples em FastAPI que usa arquivos JSON locais como "banco de dados".

Resumo:
- Backend: FastAPI
- "Banco": arquivos JSON (clientes.json, produtos.json, carrinhos.json)
- Frontend: HTML com Jinja2 templates e CSS simples
- Entrada principal: página de login ("/") — não há tela de início separada

---

## Estrutura do projeto

```
crud_json/
├── main.py
├── clientes.json
├── produtos.json
├── carrinhos.json
├── requirements.txt
├── templates/
│   ├── login.html
│   ├── clientes.html
│   ├── produtos.html
│   └── carrinho.html
└── static/
    └── style.css
```

---

## Arquivos principais e o que cada um faz

- `main.py`:
  - Contém todas as rotas (login, logout, CRUD de clientes, produtos e carrinho).
  - Lê e grava os arquivos JSON através de funções `ler_json(path)` e `salvar_json(path, dados)`.
  - Mantém uma "sessão" muito simples em memória (`usuarios_logados`) indexada pelo IP do cliente.
  - Renderiza templates Jinja2 para as páginas HTML.

- `clientes.json`, `produtos.json`, `carrinhos.json`:
  - Cada um armazena uma lista JSON com os registros correspondentes.
  - Exemplo de registro de cliente:
    ```json
    { "id": 1, "nome": "admin", "email": "admin@local", "senha": "admin" }
    ```
  - `clientes.json` já vem com um usuário padrão (veja seção "Credenciais padrão").

- `templates/*.html`:
  - Páginas para login e para as páginas protegidas (clientes, produtos, carrinho).
  - Os formulários enviam dados por POST e os dados são salvos nos JSONs.

- `static/style.css`:
  - Estilização básica para deixá-las apresentáveis.

---

## Credenciais de teste (já inclusas)

Para facilitar os testes e o primeiro acesso, eu incluí um usuário padrão no `clientes.json`. Use:
- Email: `admin@local`
- Senha: `admin`

Você pode:
- Fazer login com essas credenciais.
- Ir em "Clientes" e criar novos usuários.
- Alterar o `clientes.json` manualmente se preferir (apenas editar o arquivo enquanto a aplicação está parada).

---

## Como rodar localmente

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

2. Inicie o servidor:
   ```bash
   uvicorn main:app --reload
   ```

3. Abra no navegador:
   ```
   http://localhost:8000
   ```
   A página inicial é o formulário de login.

---

## Fluxo de uso básico

1. Acesse `http://localhost:8000` e faça login com as credenciais de teste (ou com um usuário que você cadastrou manualmente).
2. Depois do login, você será encaminhado para `/clientes` onde pode ver, criar e excluir clientes.
3. Navegue até `/produtos` para criar/remover produtos.
4. Em `/carrinho`, selecione um cliente e um produto para adicionar itens ao carrinho — o sistema vai decrementar o estoque do produto automaticamente.
5. Ao excluir um item do carrinho, o estoque do produto é devolvido automaticamente.

---

## Importante - limitações e segurança

- Senhas em texto claro: por simplicidade didática. Em produção, sempre use hashing (bcrypt/passlib) e HTTPS.
- Sessão baseada no IP: simples e insegura. Em produção, use cookies seguros, JWT ou mecanismos de sessão do framework.
- Arquivos JSON não são concorrência-friendly nem otimizados para muitos acessos. Úteis apenas para estudo.

---

## Se quiser alterar o primeiro usuário

- Pare o servidor (se estiver rodando).
- Abra `clientes.json` e edite ou adicione um registro.
- Reinicie o servidor para ver as mudanças.

---

## Troubleshooting rápido

- Se o login falhar e você tiver certeza que usou as credenciais corretas, abra `clientes.json` e confirme que o e-mail e senha existem.
- Se um arquivo JSON estiver corrompido (erro de JSON), pode apagar o conteúdo e colocar `[]` para resetar.
