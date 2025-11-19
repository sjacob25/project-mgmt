import os
import sys
from app.db.connection import init_db_pool, get_connection

def run_migrations():
    """Run database migration scripts"""
    migrations_dir = 'app/db/migrations'
    migration_files = [
        '001_initial_schema.sql',
        '002_add_indexes.sql'
    ]
    
    print("Running database migrations...")
    
    with get_connection() as conn:
        with conn.cursor() as cursor:
            for migration_file in migration_files:
                file_path = os.path.join(migrations_dir, migration_file)
                if os.path.exists(file_path):
                    print(f"Executing {migration_file}...")
                    with open(file_path, 'r') as f:
                        sql_content = f.read()
                        cursor.execute(sql_content)
                    print(f"✓ {migration_file} completed")
                else:
                    print(f"⚠ Migration file not found: {file_path}")
        
        conn.commit()
    
    print("Database migrations completed!")

def run_seed_data():
    """Run seed data script"""
    print("Running seed data...")
    from seed_data import seed_unit_configs
    seed_unit_configs()

def validate_database_connection():
    """Validate database connection"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                if result[0] == 1:
                    print("✓ Database connection validated")
                    return True
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False

def main():
    """Main setup function"""
    print("=== Tenancy Management Setup ===")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Initialize database connection
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("Error: DATABASE_URL environment variable not set")
        sys.exit(1)
    
    init_db_pool(database_url)
    
    # Validate connection
    if not validate_database_connection():
        sys.exit(1)
    
    try:
        # Run migrations
        run_migrations()
        
        # Run seed data
        run_seed_data()
        
        print("\n✓ Setup completed successfully!")
        print("You can now start the application with: python run.py")
        
    except Exception as e:
        print(f"\n✗ Setup failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
