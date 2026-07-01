import os
import requests
from bs4 import BeautifulSoup
import pandas as pd
import sqlite3
from datetime import datetime

url = 'https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks'
csv_url = 'https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-PY0221EN-Coursera/labs/v2/exchange_rate.csv'
csv_path = './Largest_banks_data.csv'
db_name = 'Banks.db'
table_name = 'Largest_banks'
log_file = 'code_log.txt'

def log_progress(message):
   
    timestamp_format = '%Y-%m-%d %H:%M:%S'
    now = datetime.now()
    timestamp = now.strftime(timestamp_format)
    with open(log_file, "a") as f:
        f.write(f"{timestamp} : {message}\n")

def extract(url):

    log_progress("Extraction process started")
    html_page = requests.get(url).text
    data = BeautifulSoup(html_page, 'html.parser')
    
    df = pd.DataFrame(columns=["Name", "MC_USD_Billion"])
    

    tables = data.find_all('tbody')
    rows = tables[0].find_all('tr')
    
    count = 0
    for row in rows:
        col = row.find_all('td')
        if len(col) != 0:
           
            bank_name = col[1].find_all('a')[1].text.strip() if len(col[1].find_all('a')) > 1 else col[1].text.strip()
            market_cap = float(col[2].text.strip())
            
            df.loc[count] = [bank_name, market_cap]
            count += 1
            if count == 10: 
                break
                
    log_progress("Extraction process completed")
    return df

def transform(df, csv_url):
  
    log_progress("Transformation process started")
    
    rates_df = pd.read_csv(csv_url)
    
  
    exchange_dict = rates_df.set_index('Currency').to_dict()['Rate']
    

    df['MC_GBP_Billion'] = [round(x * exchange_dict['GBP'], 2) for x in df['MC_USD_Billion']]
    df['MC_EUR_Billion'] = [round(x * exchange_dict['EUR'], 2) for x in df['MC_USD_Billion']]
    df['MC_INR_Billion'] = [round(x * exchange_dict['INR'], 2) for x in df['MC_USD_Billion']]
    
    log_progress("Transformation process completed")
    return df

def load_to_csv(df, csv_path):
    log_progress("Saving data to CSV file")
    df.to_csv(csv_path, index=False)
    log_progress("Data saved to CSV file")

def load_to_db(df, sql_connection, table_name):
    
    log_progress("Loading data to Database")
    df.to_sql(table_name, sql_connection, if_exists='replace', index=False)
    log_progress("Data loaded to Database successfully")

def run_queries(query_statement, sql_connection):
   
    log_progress(f"Running query: {query_statement}")
    query_output = pd.read_sql(query_statement, sql_connection)
    print(query_statement)
    print(query_output)
    print("-" * 50)
    log_progress("Query execution completed")


if __name__ == '__main__':
    log_progress("Preliminaries complete. Initiating ETL process")
    
    
    df = extract(url)
    
   
    df = transform(df, csv_url)
    
   
    load_to_csv(df, csv_path)
    
   
    sql_connection = sqlite3.connect(db_name)
    load_to_db(df, sql_connection, table_name)
   
    query_1 = f"SELECT * FROM {table_name}"
    run_queries(query_1, sql_connection)
    
    query_2 = f"SELECT AVG(MC_GBP_Billion) FROM {table_name}"
    run_queries(query_2, sql_connection)
    
    query_3 = f"SELECT Name from {table_name} LIMIT 5"
    run_queries(query_3, sql_connection)
    
  
    sql_connection.close()
    log_progress("ETL Process Complete.")
