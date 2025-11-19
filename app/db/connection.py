import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager


class DatabasePool:
    """Database connection pool manager using psycopg2 ThreadedConnectionPool"""
    
    def __init__(self, minconn=1, maxconn=10, **kwargs):
        """
        Initialize the connection pool
        
        Args:
            minconn: Minimum number of connections to maintain
            maxconn: Maximum number of connections allowed
            **kwargs: Database connection parameters (dsn or individual params)
        """
        self.pool = psycopg2.pool.ThreadedConnectionPool(
            minconn, maxconn, **kwargs
        )
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for getting a connection from the pool
        Automatically commits on success or rolls back on error
        
        Yields:
            psycopg2 connection object
        """
        conn = self.pool.getconn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.pool.putconn(conn)
    
    @contextmanager
    def get_cursor(self, commit=True):
        """
        Context manager for getting a cursor with RealDictCursor factory
        Returns results as dictionaries for easier handling
        
        Args:
            commit: Whether to commit after cursor operations (default: True)
        
        Yields:
            psycopg2 cursor object with RealDictCursor factory
        """
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            try:
                yield cursor
                if commit:
                    conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()
    
    def close_all(self):
        """Close all connections in the pool"""
        if self.pool:
            self.pool.closeall()


# Global pool instance
db_pool = None


def init_db_pool(database_url, minconn=2, maxconn=20):
    """
    Initialize the global database connection pool
    
    Args:
        database_url: PostgreSQL connection string
        minconn: Minimum connections (default: 2)
        maxconn: Maximum connections (default: 20)
    
    Returns:
        DatabasePool instance
    """
    global db_pool
    db_pool = DatabasePool(
        minconn=minconn,
        maxconn=maxconn,
        dsn=database_url
    )
    return db_pool


def get_db_pool():
    """
    Get the global database pool instance
    
    Returns:
        DatabasePool instance
    
    Raises:
        RuntimeError: If pool has not been initialized
    """
    if db_pool is None:
        raise RuntimeError("Database pool not initialized. Call init_db_pool() first.")
    return db_pool
