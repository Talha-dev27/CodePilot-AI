from psycopg_pool import ConnectionPool
from app.config import settings

pool = ConnectionPool(
    settings.database_url,
    min_size=0,
    max_size=2,
    kwargs={"prepare_threshold": None},
    open=False,
)


def save_token(github_id: int, login: str, encrypted: bytes):
    with pool.connection() as conn:
        conn.execute("""INSERT INTO github_tokens (github_user_id, login, token_ciphertext)
        VALUES (%s, %s, %s) ON CONFLICT (github_user_id) DO UPDATE
        SET login = EXCLUDED.login, token_ciphertext = EXCLUDED.token_ciphertext, updated_at = now()""",
                     (github_id, login, encrypted))


def load_token(github_id: int):
    with pool.connection() as conn:
        row = conn.execute("SELECT token_ciphertext FROM github_tokens WHERE github_user_id = %s", (github_id,)).fetchone()
    return bytes(row[0]) if row else None
