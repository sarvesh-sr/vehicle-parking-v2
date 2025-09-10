from flask import Flask

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'secretKey'


from models import *
db.init_app(app)

@app.route("/")
def home():
    return "hello"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
    app.run(debug=True)