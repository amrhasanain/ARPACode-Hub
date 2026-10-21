
import psycopg
from psycopg.rows import dict_row


DATABASE_URL = "postgresql://neondb_owner:npg_DzXWar1xRP6F@ep-cold-bar-b9jhcpzj-pooler.c-7.eu-central-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"



def init_db():
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)


def get_db():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)