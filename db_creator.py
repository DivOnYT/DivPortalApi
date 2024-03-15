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

create_downloadable_soft_table_query = '''
CREATE TABLE IF NOT EXISTS DownloadedSoftwares (
    IdDownloadedSoftware INTEGER PRIMARY KEY AUTOINCREMENT,
    IdDownloaded INTEGER REFERENCES Software(IdSoftware),
    IdUser INTEGER REFERENCES Users(UserId),
    Rating FLOAT,
    Comment TEXT NULL
);
'''

cursor.execute(create_downloadable_soft_table_query)
db.commit()

create_software_table_query = '''
CREATE TABLE IF NOT EXISTS Software (
    IdSoftware INTEGER PRIMARY KEY AUTOINCREMENT,
    SoftwarePath TEXT,
    ImagesPath TEXT,
    Rating FLOAT,
    Logo TEXT,
    Name VARCHAR(50),
    Version VARCHAR(20),
    Description TEXT(2500),
    Price FLOAT,
    IdSoftwareStripe VARCHAR(50),
    IdUser INTEGER REFERENCES Users(UserId)
);
'''

cursor.execute(create_software_table_query)
db.commit()

# Fermeture du curseur et de la connexion à la base de données
cursor.close()
db.close()
