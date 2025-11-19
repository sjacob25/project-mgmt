import os
import psycopg2
from pathlib import Path


class MigrationRunner:
    """Execute SQL migration scripts in order"""
    
    def __init__(self, database_url):
        """
        Initialize migration runner
        
        Args:
            database_url: PostgreSQL connection string
        """
        self.database_url = database_url
        self.migrations_dir = Path(__file__).parent
    
    def get_migration_files(self):
        """
        Get all SQL migration files sorted by filename
        
        Returns:
            List of Path objects for SQL files
        """
        sql_files = sorted(self.migrations_dir.glob('*.sql'))
        return sql_files
    
    def run_migration(self, filepath):
        """
        Execute a single migration file
        
        Args:
            filepath: Path to SQL file
        
        Returns:
            bool: True if successful
        """
        print(f"Running migration: {filepath.name}")
        
        with open(filepath, 'r') as f:
            sql_content = f.read()
        
        conn = psycopg2.connect(self.database_url)
        try:
            cursor = conn.cursor()
            cursor.execute(sql_content)
            conn.commit()
            cursor.close()
            print(f"✓ Successfully executed {filepath.name}")
            return True
        except Exception as e:
            conn.rollback()
            print(f"✗ Error executing {filepath.name}: {e}")
            raise
        finally:
            conn.close()
    
    def run_all_migrations(self):
        """
        Execute all migration files in order
        
        Returns:
            int: Number of migrations executed
        """
        migration_files = self.get_migration_files()
        
        if not migration_files:
            print("No migration files found")
            return 0
        
        print(f"Found {len(migration_files)} migration(s)")
        
        for migration_file in migration_files:
            self.run_migration(migration_file)
        
        print(f"\n✓ All {len(migration_files)} migration(s) completed successfully")
        return len(migration_files)


def run_migrations(database_url):
    """
    Convenience function to run all migrations
    
    Args:
        database_url: PostgreSQL connection string
    
    Returns:
        int: Number of migrations executed
    """
    runner = MigrationRunner(database_url)
    return runner.run_all_migrations()


if __name__ == '__main__':
    import sys
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    # Get database URL from environment or command line
    db_url = os.getenv('DATABASE_URL')
    if len(sys.argv) > 1:
        db_url = sys.argv[1]
    
    if not db_url:
        print("Error: DATABASE_URL not set")
        print("Usage: python migration_runner.py [DATABASE_URL]")
        sys.exit(1)
    
    try:
        run_migrations(db_url)
    except Exception as e:
        print(f"Migration failed: {e}")
        sys.exit(1)
