import os
import csv
import sqlite3

csv_path = r"C:\Users\gondh\.cache\kagglehub\datasets\mirzayasirabdullah07\customer-support-tickets-dataset-200k-records\versions\1\customer_support_tickets_200k.csv"
db_path = r"d:\AntiGravity\Project\CustomerSupportAgent\customer_support.db"

def clean_column_name(name):
    # Convert to lowercase and replace spaces/hyphens/special chars with underscores
    clean = name.strip().lower()
    clean = "".join([c if c.isalnum() else "_" for c in clean])
    # Remove consecutive underscores
    while "__" in clean:
        clean = clean.replace("__", "_")
    clean = clean.strip("_")
    return clean

def main():
    if not os.path.exists(csv_path):
        print(f"CSV file not found at: {csv_path}")
        return

    print("Reading CSV headers...")
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
        
    cleaned_headers = [clean_column_name(h) for h in headers]
    print("CSV Headers:", headers)
    print("Cleaned Database Columns:", cleaned_headers)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Drop existing table if exists
    cursor.execute("DROP TABLE IF EXISTS tickets")

    # Create table SQL
    columns_sql = []
    for col in cleaned_headers:
        if col in ["ticket_id", "customer_age", "customer_satisfaction_rating"]:
            columns_sql.append(f"{col} INTEGER")
        else:
            columns_sql.append(f"{col} TEXT")
            
    create_table_query = f"CREATE TABLE tickets ({', '.join(columns_sql)})"
    print("Running query:", create_table_query)
    cursor.execute(create_table_query)

    print("Ingesting up to 10,000 rows...")
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        batch = []
        count = 0
        for row in reader:
            # Map original row values to cleaned columns
            mapped_row = {}
            for original_header, cleaned_header in zip(headers, cleaned_headers):
                mapped_row[cleaned_header] = row.get(original_header, "")
            
            placeholders = ", ".join([f":{col}" for col in cleaned_headers])
            insert_query = f"INSERT INTO tickets ({', '.join(cleaned_headers)}) VALUES ({placeholders})"
            
            batch.append(mapped_row)
            count += 1
            if count >= 10000:
                break
                
        cursor.executemany(insert_query, batch)
        conn.commit()

    # Create indexes for fast search and analytics
    print("Creating indexes...")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_status ON tickets (status)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_priority ON tickets (priority)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON tickets (category)")
    conn.commit()

    # Verify count
    cursor.execute("SELECT COUNT(*) FROM tickets")
    total_rows = cursor.fetchone()[0]
    print(f"Successfully ingested {total_rows} rows into sqlite database: {db_path}")

    conn.close()

if __name__ == "__main__":
    main()
