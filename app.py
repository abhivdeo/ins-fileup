import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

# --- CONFIGURATION ---
# Replace with your actual Neon connection string
DB_URL = "postgresql://neondb_owner:npg_9Srxqcfdwzb5@ep-icy-tooth-a8n05fm0-pooler.eastus2.azure.neon.tech/neondb?sslmode=require&channel_binding=require"
REQUIRED_COLUMNS = ["Exp. Date","Cell Type"]  # Define your expected columns here
TABLE_NAME = "uploaded_data"

st.title("CSV to PostgreSQL Uploader")

# 1. File Uploader
uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

if uploaded_file is not None:
    # Read CSV
    df = pd.read_csv(uploaded_file)
    st.write("### Preview of Uploaded Data")
    st.dataframe(df.head())

    # 2. Validation Logic
    actual_columns = list(df.columns)
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in actual_columns]

    if missing_cols:
        st.error(f"Validation Failed! Missing columns: {', '.join(missing_cols)}")
    else:
        st.success("Validation Successful! All required columns are present.")
        
        if st.button("Insert into Database"):
            try:
                # 3. Database Connection & Insertion
                engine = create_engine(DB_URL)
                
                # Insert data (appends to existing table)
                df.to_sql(TABLE_NAME, engine, if_exists='append', index=False)
                
                st.success(f"Successfully uploaded {len(df)} rows to '{TABLE_NAME}'!")
                
                # 4. Display First 5 Rows from Database
                st.write("### Verified Data from Database (First 5 Rows)")
                with engine.connect() as conn:
                    db_df = pd.read_sql(f"SELECT * FROM {TABLE_NAME} LIMIT 5", conn)
                    st.table(db_df)
                    
            except Exception as e:
                st.error(f"An error occurred: {e}")
