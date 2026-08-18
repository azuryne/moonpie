import logging

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool

from app.config import settings

logger =logging.getLogger(__name__)

pool: AsyncConnectionPool | None = None
checkpointer: AsyncPostgresSaver | None = None
checkpointer: AsyncPostgresSaver | None = None

async def init_db():
    """
    Initializes connection pool and checkpointer. Called once at startup
    """
    global pool, checkpointer
    try: 
        pool = AsyncConnectionPool(
            conninfo=settings.DATABASE_URL,
            min_size=2,
            max_size=10,
            max_idle=300.0,
            open=False,
            kwargs={"autocommit": True},
        )
        await pool.open()

        checkpointer = AsyncPostgresSaver(pool)
        await checkpointer.setup()

        logger.info("Database connected and checkpointer ready.")
        
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        raise


async def close_db():
    """Close connection pool. Called on shutdown."""
    global pool
    if pool:
        try:
            await pool.close()
            logger.info("Database connection pool closed.")
        except Exception as e:
            logger.error(f"Error closing database pool: {e}")


def get_checkpointer() -> AsyncPostgresSaver:
    if checkpointer is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return checkpointer

