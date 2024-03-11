import sqlite3, hashlib, datetime

# Connexion à la base de données SQLite
db = sqlite3.connect('db_DivPortal.db')

# Création d'un curseur pour exécuter des requêtes SQL
cursor = db.cursor()

# Insertion d'un utilisateur
insert_user_data = '''
UPDATE Users SET LastConnexion = ? WHERE Userid = ?
'''
user_data = (datetime.datetime.utcnow(), 1)

cursor.execute(insert_user_data, user_data)

request_query_2 = 'SELECT UserId, Username FROM Users WHERE Email = ? AND Password = ?'

password = hashlib.sha256("password".encode()).hexdigest()
user_data = ('comedhe83@gmail.com', password)

cursor.execute(request_query_2, user_data)

print(cursor.fetchone())

# Commit des changements dans la base de données
db.commit()

# Fermeture du curseur et de la connexion à la base de données
cursor.close()
db.close()
