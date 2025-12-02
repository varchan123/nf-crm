# import_once.py – run this ONLY ONCE after first deploy
import pandas as pd
from app import app, db, Company

with app.app_context():
    db.create_all()
    if Company.query.count() > 100:
        print("Data already imported – nothing to do!")
        exit()

    print("Starting import...")
    df = pd.read_excel("finalcleaned_NF'26_Varun_Chandar.xlsx", sheet_name="Sheet1")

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

    db.session.commit()
    print("Successfully imported all contacts!")
