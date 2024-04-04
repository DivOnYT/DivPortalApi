import sqlite3, hashlib, datetime

# Connexion à la base de données SQLite
db = sqlite3.connect('db_DivPortal.db')

# Création d'un curseur pour exécuter des requêtes SQL
cursor = db.cursor()

# Insertion d'un utilisateur
insert_user_data = '''
INSERT INTO Users (Username, Email, Password, DateCreation, LastConnexion, LastIp) VALUES (?, ?, ?, ?, ?, ?)
'''
password = hashlib.sha256("password".encode()).hexdigest()
user_data = ('Côme', 'comedhe83@gmail.com', password, datetime.datetime.utcnow(), datetime.datetime.utcnow(), "127.0.0.1")
print(datetime.datetime.utcnow())
cursor.execute(insert_user_data, user_data)

# Commit des changements dans la base de données
db.commit()

insert_category = '''
INSERT INTO Category (Name) VALUES (?)
'''
cursor.execute(insert_category, ("Recommended For you",))

# Commit des changements dans la base de données
db.commit()

# Fermeture du curseur et de la connexion à la base de données
cursor.close()
db.close()
