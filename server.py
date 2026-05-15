from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import json
import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
DB_PATH = os.path.join(BASE_DIR, "inventory.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS localizacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                descricao TEXT
            );

            CREATE TABLE IF NOT EXISTS responsaveis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                cargo TEXT,
                contato TEXT
            );

            CREATE TABLE IF NOT EXISTS equipamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patrimonio TEXT NOT NULL UNIQUE,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                marca TEXT,
                modelo TEXT,
                numero_serie TEXT,
                localizacao_id INTEGER NOT NULL,
                responsavel_id INTEGER,
                estado_uso TEXT NOT NULL DEFAULT 'Bom',
                status TEXT NOT NULL DEFAULT 'Ativo',
                data_cadastro TEXT NOT NULL,
                data_baixa TEXT,
                motivo_baixa TEXT,
                observacoes TEXT,
                FOREIGN KEY (localizacao_id) REFERENCES localizacoes(id),
                FOREIGN KEY (responsavel_id) REFERENCES responsaveis(id)
            );
            """
        )

        if conn.execute("SELECT COUNT(*) AS total FROM localizacoes").fetchone()["total"] == 0:
            conn.executemany(
                "INSERT INTO localizacoes (nome, descricao) VALUES (?, ?)",
                [
                    ("Laboratório de Informática", "Sala usada para aulas práticas"),
                    ("Secretaria", "Setor administrativo"),
                    ("Sala dos Professores", "Área de apoio pedagógico"),
                    ("Depósito de TI", "Local para itens em estoque ou manutenção"),
                ],
            )

        if conn.execute("SELECT COUNT(*) AS total FROM responsaveis").fetchone()["total"] == 0:
            conn.executemany(
                "INSERT INTO responsaveis (nome, cargo, contato) VALUES (?, ?, ?)",
                [
                    ("Equipe de Suporte", "Suporte técnico", "suporte@escola.local"),
                    ("Coordenação", "Coordenação pedagógica", "coordenacao@escola.local"),
                    ("Secretaria Escolar", "Administrativo", "secretaria@escola.local"),
                ],
            )

        if conn.execute("SELECT COUNT(*) AS total FROM equipamentos").fetchone()["total"] == 0:
            now = datetime.now().isoformat(timespec="seconds")
            conn.executemany(
                """
                INSERT INTO equipamentos
                (patrimonio, nome, tipo, marca, modelo, numero_serie, localizacao_id, responsavel_id, estado_uso, status, data_cadastro, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    ("MON-001", "Monitor 21 polegadas", "Monitor", "Dell", "P2219H", "SN001", 1, 1, "Bom", "Ativo", now, "Equipamento em uso no laboratório."),
                    ("CAB-001", "Cabo HDMI", "Cabo", "Genérico", "HDMI 2m", "", 4, 1, "Bom", "Ativo", now, "Item disponível para substituição."),
                    ("MOU-001", "Mouse USB", "Periférico", "Logitech", "M90", "SN003", 2, 3, "Manutenção", "Ativo", now, "Botão esquerdo com falha intermitente."),
                ],
            )


def rows_to_dicts(rows):
    return [dict(row) for row in rows]


def read_json(handler):
    length = int(handler.headers.get("Content-Length", 0))
    if length == 0:
        return {}
    raw_body = handler.rfile.read(length).decode("utf-8")
    try:
        return json.loads(raw_body)
    except json.JSONDecodeError:
        raise ValueError("Corpo da requisição não é um JSON válido.")


def send_json(handler, payload, status=200):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def require_fields(data, fields):
    missing = [field for field in fields if not str(data.get(field, "")).strip()]
    if missing:
        raise ValueError("Campos obrigatórios ausentes: " + ", ".join(missing))


class InventoryHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def log_message(self, format, *args):
        # Keeps terminal output small during classroom demos.
        return

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            return send_json(self, {"status": "ok"})
        if parsed.path == "/api/localizacoes":
            return self.get_localizacoes()
        if parsed.path == "/api/responsaveis":
            return self.get_responsaveis()
        if parsed.path == "/api/equipamentos":
            return self.get_equipamentos(parse_qs(parsed.query))
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/equipamentos":
                return self.create_equipamento()
            if parsed.path.startswith("/api/equipamentos/") and parsed.path.endswith("/baixa"):
                equipamento_id = int(parsed.path.split("/")[3])
                return self.baixar_equipamento(equipamento_id)
            send_json(self, {"erro": "Endpoint não encontrado."}, 404)
        except ValueError as exc:
            send_json(self, {"erro": str(exc)}, 400)
        except sqlite3.IntegrityError as exc:
            send_json(self, {"erro": f"Erro de integridade dos dados: {exc}"}, 409)
        except Exception as exc:
            send_json(self, {"erro": f"Erro inesperado: {exc}"}, 500)

    def do_PUT(self):
        parsed = urlparse(self.path)
        try:
            if parsed.path.startswith("/api/equipamentos/"):
                equipamento_id = int(parsed.path.split("/")[3])
                return self.update_equipamento(equipamento_id)
            send_json(self, {"erro": "Endpoint não encontrado."}, 404)
        except ValueError as exc:
            send_json(self, {"erro": str(exc)}, 400)
        except sqlite3.IntegrityError as exc:
            send_json(self, {"erro": f"Erro de integridade dos dados: {exc}"}, 409)
        except Exception as exc:
            send_json(self, {"erro": f"Erro inesperado: {exc}"}, 500)

    def get_localizacoes(self):
        with get_connection() as conn:
            rows = conn.execute("SELECT id, nome, descricao FROM localizacoes ORDER BY nome").fetchall()
        send_json(self, rows_to_dicts(rows))

    def get_responsaveis(self):
        with get_connection() as conn:
            rows = conn.execute("SELECT id, nome, cargo, contato FROM responsaveis ORDER BY nome").fetchall()
        send_json(self, rows_to_dicts(rows))

    def get_equipamentos(self, params):
        query = """
            SELECT
                e.id,
                e.patrimonio,
                e.nome,
                e.tipo,
                e.marca,
                e.modelo,
                e.numero_serie,
                e.estado_uso,
                e.status,
                e.data_cadastro,
                e.data_baixa,
                e.motivo_baixa,
                e.observacoes,
                e.localizacao_id,
                l.nome AS localizacao_nome,
                e.responsavel_id,
                r.nome AS responsavel_nome
            FROM equipamentos e
            JOIN localizacoes l ON l.id = e.localizacao_id
            LEFT JOIN responsaveis r ON r.id = e.responsavel_id
            WHERE 1 = 1
        """
        values = []

        q = params.get("q", [""])[0].strip()
        status = params.get("status", [""])[0].strip()
        tipo = params.get("tipo", [""])[0].strip()
        localizacao_id = params.get("localizacao_id", [""])[0].strip()

        if q:
            query += " AND (e.patrimonio LIKE ? OR e.nome LIKE ? OR e.tipo LIKE ? OR e.marca LIKE ? OR e.modelo LIKE ?)"
            like = f"%{q}%"
            values.extend([like, like, like, like, like])
        if status:
            query += " AND e.status = ?"
            values.append(status)
        if tipo:
            query += " AND e.tipo = ?"
            values.append(tipo)
        if localizacao_id:
            query += " AND e.localizacao_id = ?"
            values.append(localizacao_id)

        query += " ORDER BY e.status, e.tipo, e.nome"

        with get_connection() as conn:
            rows = conn.execute(query, values).fetchall()
        send_json(self, rows_to_dicts(rows))

    def create_equipamento(self):
        data = read_json(self)
        require_fields(data, ["patrimonio", "nome", "tipo", "localizacao_id", "estado_uso"])
        now = datetime.now().isoformat(timespec="seconds")

        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO equipamentos
                (patrimonio, nome, tipo, marca, modelo, numero_serie, localizacao_id, responsavel_id, estado_uso, status, data_cadastro, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Ativo', ?, ?)
                """,
                (
                    data["patrimonio"].strip(),
                    data["nome"].strip(),
                    data["tipo"].strip(),
                    data.get("marca", "").strip(),
                    data.get("modelo", "").strip(),
                    data.get("numero_serie", "").strip(),
                    int(data["localizacao_id"]),
                    int(data["responsavel_id"]) if str(data.get("responsavel_id", "")).strip() else None,
                    data["estado_uso"].strip(),
                    now,
                    data.get("observacoes", "").strip(),
                ),
            )
            equipamento_id = cursor.lastrowid

        send_json(self, {"mensagem": "Equipamento cadastrado com sucesso.", "id": equipamento_id}, 201)

    def update_equipamento(self, equipamento_id):
        data = read_json(self)
        require_fields(data, ["patrimonio", "nome", "tipo", "localizacao_id", "estado_uso"])

        with get_connection() as conn:
            existing = conn.execute("SELECT id FROM equipamentos WHERE id = ?", (equipamento_id,)).fetchone()
            if not existing:
                return send_json(self, {"erro": "Equipamento não encontrado."}, 404)

            conn.execute(
                """
                UPDATE equipamentos
                SET patrimonio = ?, nome = ?, tipo = ?, marca = ?, modelo = ?, numero_serie = ?,
                    localizacao_id = ?, responsavel_id = ?, estado_uso = ?, observacoes = ?
                WHERE id = ?
                """,
                (
                    data["patrimonio"].strip(),
                    data["nome"].strip(),
                    data["tipo"].strip(),
                    data.get("marca", "").strip(),
                    data.get("modelo", "").strip(),
                    data.get("numero_serie", "").strip(),
                    int(data["localizacao_id"]),
                    int(data["responsavel_id"]) if str(data.get("responsavel_id", "")).strip() else None,
                    data["estado_uso"].strip(),
                    data.get("observacoes", "").strip(),
                    equipamento_id,
                ),
            )

        send_json(self, {"mensagem": "Equipamento atualizado com sucesso."})

    def baixar_equipamento(self, equipamento_id):
        data = read_json(self)
        require_fields(data, ["motivo_baixa"])
        now = datetime.now().isoformat(timespec="seconds")

        with get_connection() as conn:
            existing = conn.execute("SELECT status FROM equipamentos WHERE id = ?", (equipamento_id,)).fetchone()
            if not existing:
                return send_json(self, {"erro": "Equipamento não encontrado."}, 404)
            if existing["status"] == "Baixado":
                return send_json(self, {"erro": "Este equipamento já foi baixado."}, 409)

            conn.execute(
                """
                UPDATE equipamentos
                SET status = 'Baixado', data_baixa = ?, motivo_baixa = ?
                WHERE id = ?
                """,
                (now, data["motivo_baixa"].strip(), equipamento_id),
            )

        send_json(self, {"mensagem": "Baixa registrada com sucesso."})


if __name__ == "__main__":
    init_db()
    server_address = ("", 8000)
    httpd = ThreadingHTTPServer(server_address, InventoryHandler)
    print("Sistema de Inventário de TI rodando em http://localhost:8000")
    httpd.serve_forever()
