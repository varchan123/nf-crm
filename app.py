from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///companies.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    poc_name = db.Column(db.String(100), nullable=True)
    designation = db.Column(db.String(100), nullable=True)
    mobile = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(100), nullable=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search/<name>')
def search_company(name):
    companies = Company.query.filter(Company.name.ilike(f'%{name}%')).all()
    data = [{
        'id': c.id,
        'name': c.name,
        'poc_name': c.poc_name or 'N/A',
        'designation': c.designation or 'N/A',
        'mobile': c.mobile or 'N/A',
        'email': c.email or 'N/A'
    } for c in companies]
    return jsonify({'count': len(data), 'results': data})

# THIS IS THE MAGIC PART – IMPORTS DATA ONLY ON FIRST VISIT
with app.app_context():
    db.create_all()
    if Company.query.count() == 0:
        print("First run detected – importing Excel data...")
        try:
            import pandas as pd
            df = pd.read_excel("finalcleaned_NF'26_Varun_Chandar.xlsx", sheet_name="Sheet1")
            added = 0
            for _, row in df.iterrows():
                company = str(row['Company Name']).strip()
                if not company or company.lower() in ['company name', 'nan']:
                    continue
                db.session.add(Company(
                    name=company,
                    poc_name=str(row['Name of POC']) if pd.notna(row['Name of POC']) else 'Unknown',
                    designation=str(row['Designation']) if pd.notna(row['Designation']) else 'Unknown',
                    mobile=str(row['Phone number']) if pd.notna(row['Phone number']) else '',
                    email=str(row['Email']) if pd.notna(row['Email']) else ''
                ))
                added += 1
            db.session.commit()
            print(f"Successfully imported {added} contacts!")
        except Exception as e:
            print("Import failed:", e)

# Remove the if __name__ block – not needed on Render
# if __name__ == '__main__':  ← DELETE THIS AND BELOW

# For Render: use gunicorn in Start Command → gunicorn app:app
# If gunicorn fails, change Start Command to: python app.py
