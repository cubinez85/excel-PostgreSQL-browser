from flask import Flask, render_template, request, jsonify
from models import db, Salary, Sale
from config import Config
from utils.excel_loader import load_all
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Создание таблиц при запуске
with app.app_context():
    db.create_all()
    load_all()  # первоначальная загрузка

@app.route('/')
def index():
    salaries = Salary.query.all()
    sales = Sale.query.all()
    last_update = "Данные загружены при старте"
    return render_template('index.html', salaries=salaries, sales=sales, last_update=last_update)

@app.route('/reload', methods=['POST'])
def reload_data():
    success = load_all(force=True)
    return jsonify({"status": "success" if success else "no_change"})

if __name__ == '__main__':
    app.run(debug=True)
