import os
from app.db.connection import get_connection

def seed_unit_configs():
    """Seed initial tier configurations and resource mappings"""
    
    tiers_data = [
        {
            'tier_name': 'Storage Tier 1',
            'description': 'Basic storage tier with HDFS and S3',
            'resources': {'HDFS': 10, 'S3': 1}
        },
        {
            'tier_name': 'Storage Tier 2', 
            'description': 'Advanced storage tier with more HDFS and S3',
            'resources': {'HDFS': 20, 'S3': 5}
        },
        {
            'tier_name': 'Compute Tier 1',
            'description': 'Basic compute tier with CPU and memory',
            'resources': {'CPU': 2, 'Memory': 4}
        },
        {
            'tier_name': 'Compute Tier 2',
            'description': 'Advanced compute tier with more CPU and memory', 
            'resources': {'CPU': 8, 'Memory': 16}
        }
    ]
    
    with get_connection() as conn:
        with conn.cursor() as cursor:
            for tier in tiers_data:
                # Check if tier already exists
                cursor.execute(
                    "SELECT id FROM unit_configs WHERE tier_name = %s",
                    (tier['tier_name'],)
                )
                existing = cursor.fetchone()
                
                if not existing:
                    # Insert tier config
                    cursor.execute(
                        """
                        INSERT INTO unit_configs (tier_name, description)
                        VALUES (%s, %s)
                        RETURNING id
                        """,
                        (tier['tier_name'], tier['description'])
                    )
                    unit_config_id = cursor.fetchone()[0]
                    
                    # Insert resource mappings
                    for resource_type, quantity in tier['resources'].items():
                        cursor.execute(
                            """
                            INSERT INTO unit_resource_mappings (unit_config_id, resource_type, quantity)
                            VALUES (%s, %s, %s)
                            """,
                            (unit_config_id, resource_type, quantity)
                        )
                    
                    print(f"Created tier: {tier['tier_name']}")
                else:
                    print(f"Tier already exists: {tier['tier_name']}")
        
        conn.commit()
        print("Seed data completed successfully!")

if __name__ == '__main__':
    from app.db.connection import init_db_pool
    
    # Initialize database connection
    database_url = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/tenancy_db')
    init_db_pool(database_url)
    
    seed_unit_configs()
