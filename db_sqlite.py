# Adaptador SQLite específico para o projeto: tables clients, products, carts.
# Fornece funções de nível CRUD usadas por main.py.
import sqlite3
from typing import Optional, List, Dict, Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    senha TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT NOT NULL,
    qtde_estoque INTEGER NOT NULL,
    valor REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS carts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    qtde INTEGER NOT NULL,
    valor_total REAL NOT NULL,
    FOREIGN KEY(cliente_id) REFERENCES clients(id),
    FOREIGN KEY(produto_id) REFERENCES products(id)
);
"""

class Database:
    def __init__(self, path: str = "app.db"):
        self.path = path
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._ensure_schema()

    def _ensure_schema(self):
        cur = self.conn.cursor()
        cur.executescript(SCHEMA)
        self.conn.commit()

    # ----------------- CLIENTS -----------------
    def list_clients(self) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, nome, email, senha FROM clients ORDER BY id")
        return [dict(row) for row in cur.fetchall()]

    def insert_client(self, client: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        cur.execute("INSERT INTO clients (nome, email, senha) VALUES (?, ?, ?)",
                    (client["nome"], client["email"], client["senha"]))
        self.conn.commit()
        return cur.lastrowid

    def delete_client(self, client_id: int) -> bool:
        cur = self.conn.cursor()
        cur.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def find_client_by_email_password(self, email: str, senha: str) -> Optional[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, nome, email, senha FROM clients WHERE email = ? AND senha = ?", (email, senha))
        row = cur.fetchone()
        return dict(row) if row else None

    # ----------------- PRODUCTS -----------------
    def list_products(self) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, descricao, qtde_estoque, valor FROM products ORDER BY id")
        return [dict(row) for row in cur.fetchall()]

    def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, descricao, qtde_estoque, valor FROM products WHERE id = ?", (product_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def insert_product(self, product: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        cur.execute("INSERT INTO products (descricao, qtde_estoque, valor) VALUES (?, ?, ?)",
                    (product["descricao"], int(product["qtde_estoque"]), float(product["valor"])))
        self.conn.commit()
        return cur.lastrowid

    def update_product_stock(self, product_id: int, new_stock: int) -> bool:
        cur = self.conn.cursor()
        cur.execute("UPDATE products SET qtde_estoque = ? WHERE id = ?", (int(new_stock), product_id))
        self.conn.commit()
        return cur.rowcount > 0

    def delete_product(self, product_id: int) -> bool:
        cur = self.conn.cursor()
        cur.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ----------------- CARTS -----------------
    def list_carts(self) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, cliente_id, produto_id, qtde, valor_total FROM carts ORDER BY id")
        return [dict(row) for row in cur.fetchall()]

    def get_cart(self, cart_id: int) -> Optional[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, cliente_id, produto_id, qtde, valor_total FROM carts WHERE id = ?", (cart_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def insert_cart(self, cart: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        cur.execute("INSERT INTO carts (cliente_id, produto_id, qtde, valor_total) VALUES (?, ?, ?, ?)",
                    (int(cart["cliente_id"]), int(cart["produto_id"]), int(cart["qtde"]), float(cart["valor_total"])))
        self.conn.commit()
        return cur.lastrowid

    def delete_cart(self, cart_id: int) -> bool:
        cur = self.conn.cursor()
        cur.execute("DELETE FROM carts WHERE id = ?", (cart_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ----------------- UTIL -----------------
    def close(self):
        try:
            self.conn.close()
        except Exception:
            pass

# Conveniência: instância singleton
_db_instance: Database = None

def get_db(path: str = "app.db") -> Database:
    global _db_instance
    if _db_instance is None or _db_instance.path != path:
        _db_instance = Database(path)
    return _db_instance