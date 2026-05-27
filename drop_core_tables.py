import MySQLdb
from staffhub_project.settings import DATABASES

db_config = DATABASES['default']
db = MySQLdb.connect(
    host=db_config['HOST'],
    user=db_config['USER'],
    passwd=db_config['PASSWORD'],
    db=db_config['NAME'],
    port=int(db_config['PORT'])
)
cursor = db.cursor()

# Get all tables starting with 'core_'
cursor.execute("SHOW TABLES")
tables = [t[0] for t in cursor.fetchall() if t[0].startswith('core_')]

# Drop tables with foreign key checks off
cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
for table in tables:
    print(f"Dropping {table}")
    cursor.execute(f"DROP TABLE {table}")
cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

db.commit()
db.close()
print("All core tables dropped.")
