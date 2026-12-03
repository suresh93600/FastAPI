import pymysql

conn = pymysql.connect(
    host='127.0.0.1',
    port=3306,
    user='root',
    password='manoj',
    db='todoapplicationsdatabase'
)
cur = conn.cursor()
cur.execute("""
    INSERT INTO todo (title, description, priority, complete, owner_id)
    VALUES
        ('Demo title', 'Not complete', 3, 0, 3),
        ('Demo title', 'Complete item', 3, 1, 3)
""")
conn.commit()
cur.execute("SELECT id, title, complete, owner_id FROM todo WHERE owner_id = 3")
print("codingwithruby todos:", cur.fetchall())
conn.close()
