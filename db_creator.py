import sqlite3

# Connexion à la base de données SQLite
db = sqlite3.connect('db_DivPortal.db')

# Création d'un curseur pour exécuter des requêtes SQL
cursor = db.cursor()

# Création de la table Users
create_users_table_query = '''
CREATE TABLE IF NOT EXISTS Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    Username VARCHAR(50),
    Email VARCHAR(50),
    Password VARCHAR(256),
    DateCreation DATETIME,
    LastConnexion DATETIME,
    LastIp VARCHAR(50)
);
'''

cursor.execute(create_users_table_query)
db.commit()

# Création de la table Software
create_software_table_query = '''
CREATE TABLE IF NOT EXISTS Software (
    IdSoftware INTEGER PRIMARY KEY AUTOINCREMENT,
    SoftwarePath TEXT,
    ImagesPath TEXT,
    ImageCard TEXT,
    Logo TEXT,
    Name VARCHAR(50),
    Version VARCHAR(20),
    Description TEXT(2500),
    Price FLOAT,
    IdCategory INTEGER REFERENCES Category(id),
    IdSoftwareStripe VARCHAR(50),
    IdUser INTEGER REFERENCES Users(id)
);
'''

cursor.execute(create_software_table_query)
db.commit()

# Création de la table DownloadedSoftwares
create_downloadable_soft_table_query = '''
CREATE TABLE IF NOT EXISTS DownloadedSoftwares (
    idDownloadedSoftware INTEGER PRIMARY KEY AUTOINCREMENT,
    idDownloaded INTEGER REFERENCES Software(IdSoftware),
    idUser INTEGER REFERENCES Users(id),
    Rating FLOAT,
    Comment TEXT
);
'''

cursor.execute(create_downloadable_soft_table_query)
db.commit()

# Création de la table Images
create_images_table_query = '''
CREATE TABLE IF NOT EXISTS Images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path INTEGER
);
'''

cursor.execute(create_images_table_query)
db.commit()

# Création de la table Rating
create_rating_table_query = '''
CREATE TABLE IF NOT EXISTS Rating (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    idUser INTEGER REFERENCES Users(id),
    Comment TEXT(250),
    Rating INTEGER
);
'''

cursor.execute(create_rating_table_query)
db.commit()

# Création de la table Category
create_rating_table_query = '''
CREATE TABLE IF NOT EXISTS Category (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT
);
'''

cursor.execute(create_rating_table_query)
db.commit()

# Fermeture du curseur et de la connexion à la base de données
cursor.close()
db.close()
