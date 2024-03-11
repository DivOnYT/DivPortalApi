import sqlite3

# Connexion à la base de données SQLite
db = sqlite3.connect('db_DivPortal.db')

# Création d'un curseur pour exécuter des requêtes SQL
cursor = db.cursor()

# Création de la table Users
create_users_table_query = '''
CREATE TABLE IF NOT EXISTS Users (
    UserId INTEGER PRIMARY KEY AUTOINCREMENT,
    Username VARCHAR(50),
    Email VARCHAR(50),
    Password VARCHAR(256),
    DateCreation DATETIME,
    LastConnexion DATETIME,
    LastIp VARCHAR(50)
);
'''
#DateInscription DATETIME

cursor.execute(create_users_table_query)
db.commit()

# Fermeture du curseur et de la connexion à la base de données
cursor.close()
db.close()
