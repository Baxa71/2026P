import psycopg2
from config import DB_CONFIG


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def init_db():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id       SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS game_sessions (
                id            SERIAL PRIMARY KEY,
                player_id     INTEGER REFERENCES players(id) ON DELETE CASCADE,
                score         INTEGER   NOT NULL,
                level_reached INTEGER   NOT NULL,
                played_at     TIMESTAMP DEFAULT NOW()
            );
        """)


def get_or_create_player(username):
    clean = username.strip() or "Player"
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO players (username) VALUES (%s) ON CONFLICT (username) DO NOTHING;",
            (clean,),
        )
        cur.execute("SELECT id FROM players WHERE username = %s;", (clean,))
        return cur.fetchone()[0]


def get_personal_best(username):
    clean = username.strip() or "Player"
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT COALESCE(MAX(gs.score), 0)
            FROM game_sessions gs
            JOIN players p ON gs.player_id = p.id
            WHERE p.username = %s;
            """,
            (clean,),
        )
        return cur.fetchone()[0]


def save_session(username, score, level_reached):
    player_id = get_or_create_player(username)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO game_sessions (player_id, score, level_reached) VALUES (%s, %s, %s);",
            (player_id, int(score), int(level_reached)),
        )


def get_top_10():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT p.username, gs.score, gs.level_reached, TO_CHAR(gs.played_at, 'YYYY-MM-DD HH24:MI')
            FROM game_sessions gs
            JOIN players p ON gs.player_id = p.id
            ORDER BY gs.score DESC, gs.level_reached DESC, gs.played_at ASC
            LIMIT 10;
            """
        )
        return cur.fetchall()