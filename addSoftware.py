import sqlite3
import glob, os

def recuperer_fichiers_images(dossier):
    chemin_dossier = os.path.abspath(dossier)
    fichiers_images = []
    extensions_images = ['*.jpg', '*.jpeg', '*.png']  # Ajoutez les extensions d'image supplémentaires au besoin

    for extension in extensions_images:
        chemin_pattern = os.path.join(chemin_dossier, extension)
        fichiers_images.extend(glob.glob(chemin_pattern))

    return fichiers_images

name = input("Enter the name of the software : ")

path = input('Enter the path of the Software : ')

imagePath = input("Enter the path of the images : ")

imageCard = input("Enter the path of the ImageCard : ")

print(recuperer_fichiers_images(imagePath))

if  not imagePath:
    imagePath = f"Softwares/{name}/src/"

logoPath = input("Enter the Logo Path : ")

if not logoPath:
    logoPath = f"Softwares/{name}/logo.png"

softwareVersion = input("Enter the Software Version : ")

if not softwareVersion:
    softwareVersion = 1.0

SoftwareDescription = input("Enter the Software Description : ")

price = input("Enter the price of the product : ")

category = input("Enter a category for the software : ")


def get_category_id(category_name):
    db = sqlite3.connect('db_DivPortal.db')
    cursor = db.cursor()

    # Requête pour récupérer l'ID de la catégorie en fonction de son nom
    select_category_query = "SELECT id FROM Category WHERE Name = ?"
    cursor.execute(select_category_query, (category_name,))
    category_id = cursor.fetchone()

    cursor.close()
    db.close()

    return category_id[0] if category_id else None


# Récupérez l'ID de la catégorie en fonction de son nom
category_id = get_category_id(category)

# Si la catégorie existe, insérez les données dans la table Software avec l'ID de la catégorie
if category_id:
    db = sqlite3.connect('db_DivPortal.db')
    cursor = db.cursor()

    insert_software_data = '''
    INSERT INTO Software (SoftwarePath, ImagesPath, ImageCard, Logo, Name, Version, Description, Price, IdCategory) 
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    '''
    software_data = (path, imagePath, imageCard, logoPath, name, softwareVersion, SoftwareDescription, price, category_id)

    cursor.execute(insert_software_data, software_data)
    db.commit()

    cursor.close()
    db.close()
else:
    print("Category does not exist.")