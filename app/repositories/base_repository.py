"""
Base repository class providing common database operations
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from app.db.connection import get_db_pool


class BaseRepository:
    """
    Base repository class with common database operations
    
    Provides methods for executing queries, single-row queries, and transactions
    with proper error handling and connection management.
    """
    
    def __init__(self):
        """Initialize repository with database pool"""
        self.db_pool = get_db_pool()
    
    def execute_query(self, query, params=None, fetch=True):
        """
        Execute a query and return results
        
        Args:
            query: SQL query string with parameter placeholders
            params: Tuple or dict of parameters for the query
            fetch: Whether to fetch and return results (default: True)
        
        Returns:
            List of dict rows if fetch=True, otherwise row count
        
        Raises:
            psycopg2.Error: On database errors
        """
        with self.db_pool.get_cursor() as cursor:
            cursor.execute(query, params or ())
            if fetch:
                return cursor.fetchall()
            return cursor.rowcount
    
    def execute_one(self, query, params=None):
        """
        Execute a query and return a single result
        
        Args:
            query: SQL query string with parameter placeholders
            params: Tuple or dict of parameters for the query
        
        Returns:
            Single dict row or None if no results
        
        Raises:
            psycopg2.Error: On database errors
        """
        with self.db_pool.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchone()
    
    def execute_transaction(self, operations):
        """
        Execute multiple operations in a single atomic transaction
        
        All operations succeed together or all fail together (ACID compliance).
        Automatically commits on success or rolls back on any error.
        
        Args:
            operations: List of tuples (query, params) to execute in order
        
        Returns:
            List of results for each operation that returns data
        
        Raises:
            psycopg2.Error: On database errors (transaction is rolled back)
        
        Example:
            operations = [
                ("UPDATE budgets SET balance = balance - %s WHERE id = %s", (100, 1)),
                ("UPDATE budgets SET balance = balance + %s WHERE id = %s", (100, 2)),
                ("INSERT INTO budget_transactions (budget_id, amount) VALUES (%s, %s)", (1, 100))
            ]
            results = repo.execute_transaction(operations)
        """
        with self.db_pool.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            try:
                results = []
                for query, params in operations:
                    cursor.execute(query, params)
                    # Only fetch results if the query returns data (SELECT, INSERT...RETURNING, etc.)
                    if cursor.description:
                        results.append(cursor.fetchall())
                conn.commit()
                return results
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()
