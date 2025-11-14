import os
import hashlib
import pandas as pd
from datetime import datetime
from models import db, Salary, Sale

def file_hash(filepath):
    if not os.path.exists(filepath):
        return None
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        buf = f.read()
        hasher.update(buf)
    return hasher.hexdigest()

def load_salaries(filepath, force=False):
    from app import app
    cache_file = filepath + '.hash'
    current_hash = file_hash(filepath)

    if not force and os.path.exists(cache_file):
        with open(cache_file, 'r') as f:
            old_hash = f.read().strip()
        if old_hash == current_hash:
            return False  # не обновлять

    df = pd.read_excel(filepath)
    with app.app_context():
        Salary.query.delete()
        for _, row in df.iterrows():
            s = Salary(
                year=row['Год'],
                month=row['Месяц'],
                position=row['Должность'],
                salary=row['Зарплата']
            )
            db.session.add(s)
        db.session.commit()

    with open(cache_file, 'w') as f:
        f.write(current_hash)
    return True

def load_sales(filepath, force=False):
    from app import app
    cache_file = filepath + '.hash'
    current_hash = file_hash(filepath)

    if not force and os.path.exists(cache_file):
        with open(cache_file, 'r') as f:
            old_hash = f.read().strip()
        if old_hash == current_hash:
            return False

    df = pd.read_excel(filepath)
    with app.app_context():
        Sale.query.delete()
        for _, row in df.iterrows():
            s = Sale(
                sale_date=row['Дата продажи'],
                category=row['Категория'],
                subcategory=row['Подкатегория'],
                unit_price=row['Цена за единицу'],
                quantity=row['Количество'],
                region=row['Регион'],
                payment_method=row['Способ оплаты'],
                delivery_days=row['Время доставки (дни)'],
                rating=row['Рейтинг товара'],
                total_amount=row['Общая сумма']
            )
            db.session.add(s)
        db.session.commit()

    with open(cache_file, 'w') as f:
        f.write(current_hash)
    return True

def load_all(force=False):
    from dotenv import load_dotenv
    load_dotenv()
    salaries_path = os.getenv('EXCEL_SALARIES_PATH')
    sales_path = os.getenv('EXCEL_SALES_PATH')
    updated1 = load_salaries(salaries_path, force)
    updated2 = load_sales(sales_path, force)
    return updated1 or updated2
