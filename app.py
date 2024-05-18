from flask import Flask, request, jsonify, session
from flask_restful import Resource, Api
from werkzeug.local import Local
from flask_cors import CORS
from decouple import config
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect, generate_csrf, validate_csrf
import sqlite3, datetime, hashlib, wraps, jwt, base64, os


app = Flask(__name__)
app.config['SECRET_KEY'] = config('SECRET_KEY', default='0dc005d0b80a4522a1d2ae5747ed91ee')
database_uri = config('DATABASE_URI', default='db_DivPortal.db')

csrf = CSRFProtect(app)
csrf.init_app(app)

api = Api(app, decorators=[csrf.exempt])
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})

# Dossier de stockage des fichiers téléchargés
UPLOAD_FOLDER = './uploads'
app.config['PROPAGATE_EXCEPTIONS'] = True


limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
)

db = Local()


@app.after_request
def add_security_headers(response):
    # Adjust the following line based on your needs
    response.headers['Content-Security-Policy'] = "default-src 'self' http://127.0.0.1:5000"
    return response


def token_required(func):
    @wraps(func)
    def decorated(*args, **kwargs):
        token = request.args.get('token')
        if not token:
            return jsonify({'Alert!': "Token is missing !"}), 401  # Return a response here
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'])
        except jwt.ExpiredSignatureError:
            return jsonify({"Alert!": 'Expired Token'}), 401  # Handle expired token
        except jwt.InvalidTokenError:
            return jsonify({"Alert!": 'Invalid Token'}), 401  # Handle invalid token
        return func(*args, **kwargs)
    return decorated

def get_db():
    if not hasattr(db, 'sqlite_db'):
        db.sqlite_db = sqlite3.connect(database_uri)
    return db.sqlite_db


def close_db(e=None):
    db = getattr(g, 'sqlite_db', None)
    if db is not None:
        db.close()

def read_image(image_path: str) -> str:
    with open(image_path, 'rb') as f:
        image_base64 = base64.b64encode(f.read()).decode('utf-8')
    return image_base64

@limiter.request_filter
def rate_limit_exceeded():
    return jsonify({"error": "Rate limit exceeded"}), 429


class RegisterResource(Resource):
    @csrf.exempt
    def put(self):
        data = request.get_json()

        if data['email'] != '' and data['password'] != '' and data['username']:
            db = get_db()
            cursor = db.cursor()

            # Use parameterized query to prevent SQL injection
            request_query = 'SELECT Email FROM Users WHERE Email = ?'
            cursor.execute(request_query, (data['email'],))

            email = cursor.fetchone()

            print(email)

            if not email:
                request_query1 = 'SELECT Username FROM Users WHERE Username = ?'
                cursor.execute(request_query1, (data['username'],))

                username = cursor.fetchone()
                print(username)

                if not username:

                    request_query2 = 'INSERT INTO Users (Username, Email, Password, DateCreation, LastConnexion, LastIp) VALUES (?, ?, ?, ?, ?, ?)'

                    #try:
                    hashed_password = hashlib.sha256(data['password'].encode()).hexdigest()
                    user_data = (data['username'], data['email'], hashed_password, datetime.datetime.utcnow(), datetime.datetime.utcnow(), request.remote_addr)

                    cursor.execute(request_query2, user_data)
                    db.commit()
                    cursor.close()
                    db.close()

                    session['logged_in'] = True

                        # Validate CSRF token
                    client_csrf_token = session['csrf_token'] = generate_csrf()

                        # Validate CSRF token (using Flask's built-in support)
                    if 'csrf_token' not in session or client_csrf_token != session['csrf_token']:
                        return {
                                "message": "CSRF token validation failed"
                            }, 400

                    token = jwt.encode({
                            'user': username,
                            'expiration': str(datetime.datetime.utcnow() + datetime.timedelta(seconds=120))
                        }, app.config['SECRET_KEY'])

                    return jsonify({
                            "message": "Account created Successfully",
                            "token": token,
                            'CSRFToken': client_csrf_token,
                        })
                    """except:
                        return {
                            "message": "Error In The Account Creation"
                        }, 400"""

                else:
                    return {
                        "message": "Username already linked to an account"
                    }, 404
            else:
                return {
                    "message": "Email already linked to an account"
                }, 404

        return {
            "message": "Invalid data"
        }, 400

class LoginResource(Resource):
    def post(self):
        data = request.get_json()

        if data['email'] != '' and data['password'] != '':
            db = get_db()
            cursor = db.cursor()

            # Use parameterized query to prevent SQL injection
            request_query = 'SELECT Email, Password FROM Users WHERE Email = ?'
            cursor.execute(request_query, (data['email'],))

            user = cursor.fetchone()

            if user:
                hashed_password = hashlib.sha256(data['password'].encode()).hexdigest()

                if hashed_password == user[1]:
                    request_query_2 = 'SELECT id, Username FROM Users WHERE Email = ? AND Password = ?'
                    cursor.execute(request_query_2, (data['email'], hashed_password))

                    nom = cursor.fetchone()

                    if nom:

                        session['logged_in'] = True

                        # Validate CSRF token
                        client_csrf_token = session['csrf_token'] = generate_csrf()

                        # Validate CSRF token (using Flask's built-in support)
                        if 'csrf_token' not in session or client_csrf_token != session['csrf_token']:
                            return {
                                "message": "CSRF token validation failed"
                            }, 400

                        token = jwt.encode({
                            'user': nom[1],
                            'expiration': str(datetime.datetime.utcnow() + datetime.timedelta(seconds=120))
                        }, app.config['SECRET_KEY'])

                        request_update = "UPDATE Users SET LastConnexion = ?, LastIp = ? WHERE id = ?"
                        user_data = (datetime.datetime.utcnow(), request.remote_addr, nom[0])
                        print(user_data)
                        cursor.execute(request_update, user_data)
                        db.commit()

                        print(f"[LOGIN] - {nom[1]} connected {user[0]}")

                        return jsonify({
                            "message": "Login successful",
                            "token": token,
                            'CSRFToken': client_csrf_token,
                        })

                    else:
                        return {
                            "message": "User not found"
                        }, 404

                else:
                    return {
                        "message": "Incorrect password"
                    }, 401
            else:
                return {
                    "message": "User not found"
                }, 404

        return {
            "message": "Invalid data"
        }, 400

class LoadResource(Resource):
    def get(self):
        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT Software.ImageCard, Software.Name, Software.Price, Category.Name FROM Software JOIN Category ON Software.IdCategory = Category.id")
        software_data = cursor.fetchall()

        data_by_category = {}
        count = 0
        for software in software_data:
            image_card, name, price, category_name = software
            if category_name not in data_by_category:
                data_by_category[category_name] = []
            data_by_category[category_name].append({
                "id": count,
                "imageCard": image_card,
                "Name": name,
                "Price": price,
                "Stars": 5,
                "category": category_name
            })
            count += 1
        data = [
            {
                "id": count,
                "data": {
                    "Category": category,
                    "cards": software_list
                }
            }
            for count, (category, software_list) in enumerate(data_by_category.items(), start=0)
        ]

        cursor.close()
        db.close()

        return jsonify(data)
    def post(self):
        data = request.get_json()
        print(data)
        if isinstance(data, int):
            db = get_db()
            cursor = db.cursor()
            request_ex = "SELECT s.IdSoftware, s.ImagesPath, s.Logo, s.Name, s. Description, s.Price, IFNULL(AVG(ds.Rating), 0) AS AverageRating, COUNT(ds.Rating) AS NumberOfRatings FROM Software AS s LEFT JOIN DownloadedSoftwares ds ON s.IdSoftware = ds.idDownloaded WHERE IdSoftware = ?"
            cursor.execute(request_ex, (data+1,))

            software = cursor.fetchone()

            cursor.close()
            db.close()
            print(f"[SOFTWARE] - Software {software[5]} : {software[0]} Loaded ...")

            print(software)

            image_folder = software[1]
            images = [f for f in os.listdir(image_folder) if os.path.isfile(os.path.join(image_folder, f))]
            image_paths = [os.path.join(image_folder, img) for img in images]

            images_base64 = []
            for img_path in image_paths:
                images_base64.append(read_image(img_path))

            if software:
                data = {
                    "id": software[0],
                    "images" : images_base64,
                    "logo": read_image(software[2]),
                    "name": software[3],
                    "description": software[4],
                    "price" : software[5],
                    "moyenne": software[6],
                    "total" : software[7]
                }
                return jsonify(data)
            else:
                return {"error": "Software not found."}, 404
        else:
            return {"error": "Invalid request body."}, 400


api.add_resource(LoginResource, '/login')
api.add_resource(RegisterResource, '/register')
api.add_resource(LoadResource, '/load')

if __name__ == '__main__':
    app.run(debug=True)