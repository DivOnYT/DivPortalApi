import os, base64

def get_images_base64():
    image_folder = "../Softwares/Pokémon/img/"
    images = [f for f in os.listdir(image_folder) if os.path.isfile(os.path.join(image_folder, f))]
    image_paths = [os.path.join(image_folder, img) for img in images]

    images_base64 = []
    for img_path in image_paths:
        with open(img_path, 'rb') as f:
            image_base64 = base64.b64encode(f.read()).decode('utf-8')
            images_base64.append(image_base64)

    return images_base64
test = get_images_base64()
print(test, len(test))