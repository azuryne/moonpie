import psycopg

conn = psycopg.connect("postgresql://postgres:postgres@localhost:5433/llm_chat")
print("DB size:", conn.execute("SELECT pg_size_pretty(pg_database_size('llm_chat'))").fetchone()[0])
print("Checkpoints:", conn.execute("SELECT COUNT(*) FROM checkpoints").fetchone()[0])
print("Blobs:", conn.execute("SELECT COUNT(*) FROM checkpoint_blobs").fetchone()[0])
print("Writes:", conn.execute("SELECT COUNT(*) FROM checkpoint_writes").fetchone()[0])
conn.close()