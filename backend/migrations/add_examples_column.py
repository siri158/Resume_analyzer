from sqlalchemy import text
from app.database import engine, Base
# Ensure model classes are imported so table metadata is registered
import app.models  # noqa: F401


def ensure_examples_column():
    dialect = engine.dialect.name
    # Ensure tables exist (create_all will be a no-op if they do)
    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        if dialect == "sqlite":
            res = conn.execute(text("PRAGMA table_info('feedback')")).fetchall()
            cols = [r[1] for r in res] if res else []
            if 'examples' in cols:
                print('examples column already exists')
                return
            print('Adding examples column to feedback table (TEXT)')
            conn.execute(text("ALTER TABLE feedback ADD COLUMN examples TEXT"))
            print('Column added')
        else:
            # Postgres or other DBs
            res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='feedback' AND column_name='examples'"))
            if res.first():
                print('examples column already exists')
                return
            print('Adding examples column to feedback table (JSONB)')
            conn.execute(text("ALTER TABLE feedback ADD COLUMN examples JSONB"))
            print('Column added')


if __name__ == '__main__':
    ensure_examples_column()
