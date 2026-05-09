# Author: Will Hughes
# Date: 5/8/2026
# Assignment: SQLite CRUD Review Data Application
# Objective: This program creates an SQLite Database named EN_ReviewData
# It imports product review data from a JSON file, stores the data
# in related tables, and allows the user to perform CRUD operations
# using a text menu.


import sqlite3
import json
import os


# Database and JSON file paths
DATABASE_NAME = "EN_ReviewData.db"
JSON_PATH = "dataset_en_dev.json"


# Connect to the SQLite Database
# If the database does not exist, create it automatically
def connect_database():
	connection = sqlite3.connect(DATABASE_NAME)
	connection.execute("PRAGMA foreign_keys = ON")
	return connection


# Create the database tables
# Assign primary and foreign keys for relational interactions
def create_tables(connection):
	cursor = connection.cursor()

	cursor.execute( '''
			  CREATE TABLE IF NOT EXISTS Reviewers
			  (reviewer_id TEXT PRIMARY KEY)
			'''
                       )

	cursor.execute( '''
                           CREATE TABLE IF NOT EXISTS Categories
                           (product_category TEXT PRIMARY KEY)
                        '''
                       )

	cursor.execute( '''
                           CREATE TABLE IF NOT EXISTS Products
                           (product_id TEXT PRIMARY KEY,
                            product_category TEXT NOT NULL,
                            FOREIGN KEY (product_category)
                                REFERENCES Categories(product_category)
                           )
                        '''
                       )

	cursor.execute( '''
                           CREATE TABLE IF NOT EXISTS Reviews
                           (review_id TEXT PRIMARY KEY,
                            product_id TEXT NOT NULL,
                            reviewer_id TEXT NOT NULL,
                            stars INTEGER,
                            review_body TEXT,
                            review_title TEXT,
                            FOREIGN KEY (product_id)
                                REFERENCES Products(product_id),
                            FOREIGN KEY (reviewer_id)
                                REFERENCES Reviewers(reviewer_id)
                           )
                        '''
                       )

	connection.commit()


# Load the JSON file
def load_json_data():
        records = []

        with open(JSON_PATH, 'r') as file:
                for line in file:
                        line = line.strip()

                        if line:
                                records.append(json.loads(line))
                                
        return records


# Insert data from JSON file into all four tables
# INSERT OR IGNORE prevents duplicate primary key errors
def import_json_to_database(connection):
        records = load_json_data()

        if not records:
                print("No records were imported.")
                return

        cursor = connection.cursor()

        for record in records:
                review_id = record.get("review_id")
                product_id = record.get("product_id")
                reviewer_id = record.get("reviewer_id")
                product_category = record.get("product_category")
                stars = record.get("stars")
                review_body = record.get("review_body")
                review_title = record.get("review_title")

                # Skip records that are missing required IDs
                if not review_id or not product_id or not reviewer_id or not product_category:
                        continue

                # Convert stars to an integer when possible
                try:
                     stars = int(stars)
                except:
                     stars = None

                # Insert category
                cursor.execute( '''
                                   INSERT OR IGNORE INTO Categories (product_category)
                                   VALUES (?)
                                ''', (product_category,))

                # Insert reviewer
                cursor.execute( '''
                                   INSERT OR IGNORE INTO Reviewers (reviewer_id)
                                   VALUES (?)
                                ''', (reviewer_id,))

                # Insert product
                cursor.execute( '''
                                   INSERT OR IGNORE INTO Products (product_id, product_category)
                                   VALUES (?, ?)
                                ''', (product_id, product_category,))

                # Insert review
                cursor.execute( '''
                                   INSERT OR IGNORE INTO Reviews (review_id, product_id, reviewer_id, stars, review_body, review_title)
                                   VALUES (?, ?, ?, ?, ?, ?)
                                ''', (review_id, product_id, reviewer_id, stars, review_body, review_title,))

        connection.commit()
        print()
        print("JSON data imported successfully.")


# Create the database, create the tables, and import the JSON data
# This function will build the database
def setup_database(connection):
        create_tables(connection)
        import_json_to_database(connection)


# User Insert New Record
# This allows the user to insert a row into any table
def insert_new_record(connection):
        cursor =connection.cursor()

        print("\nChoose the table to insert into:")
        print("1. Reviewers")
        print("2. Categories")
        print("3. Products")
        print("4. Reviews")

        choice = input("Enter table option: ")

        try:
            if choice == "1":
                    reviewer_id = input("Enter reviewer_id: ")

                    cursor.execute( '''
                                        INSERT INTO Reviewers (reviewer_id)
                                        VALUES (?)
                                    ''', (reviewer_id,))
            elif choice == "2":
                    product_category = input("Enter product_category: ")

                    cursor.execute( '''
                                        INSERT INTO Categories (product_category)
                                        VALUES (?)
                                    ''', (product_category,))
            elif choice == "3":
                    product_id = input("Enter product_id: ")
                    product_category = input("Enter product_category: ")

                    cursor.execute( '''
                                        INSERT INTO Products (product_id, product_category)
                                        VALUES (?, ?)
                                    ''', (product_id, product_category))
            elif choice == "4":
                    review_id = input("Enter review_id: ")
                    product_id = input("Enter product_id: ")
                    reviewer_id = input("Enter reviewer_id: ")
                    stars = int(input("Enter stars: "))
                    review_body = input("Enter review_body: ")
                    review_title = input("Enter review_title: ")

                    cursor.execute( '''
                                        INSERT INTO Reviews (review_id, product_id, reviewer_id, stars, review_body, review_title)
                                        VALUES (?, ?, ?, ?, ?, ?)
                                     ''', (review_id, product_id, reviewer_id, stars, review_body, review_title))

            else:
                    print("Invalid table option.")
                    return

            connection.commit()
            print("Record inserted successfully.")

        except sqlite3.IntegrityError as error:
                print("Database integrity error:", error)

        except ValueError:
                print("Invalid number entered for stars.")

        except Exception as error:
                print("Error inserting record:", error)


# Display categories by user entered count minimum
def display_product_count_per_category(connection):
        cursor = connection.cursor()

        print()
        try:
            minimum_count = int(input("What is the minimum product count? \n"))
        except ValueError:
                print("Please enter a valid number.")
                return

        cursor.execute( '''
                           SELECT product_category, COUNT(*) AS product_count
                           FROM Products
                           GROUP BY product_category
                           HAVING COUNT(*) >= ?
                           ORDER BY product_category
                        ''', (minimum_count,))

        rows = cursor.fetchall()

        print()
        print("Displaying Categories with " + str(minimum_count) + "+ products:")

        if rows:
            for row in rows:
                    print(row)
        else:
             print("No categories matched that minimum product count.")


# User Query Entry
# Allow the user to type and execute SQL SELECT statments
# Limiting to SELECT statements for database integrity safety
def enter_select_query(connection):
        cursor = connection.cursor()

        print()
        print("Enter a SQL SELECT statement:")
        print("Example:")
        print("SELECT * FROM Reviews LIMIT 5;")
        print()

        query = input("SQL>")

        if not query.strip().lower().startswith("select"):
                print("Only SELECT statements are allowed in this option.")
                return

        try:
            cursor.execute(query)
            rows = cursor.fetchall()

            print()
            print("Query Results: ")

            if rows:
                    for row in rows:
                            print(row)
            else:
                    print("No records found.")

        except Exception as error:
                print("SQL error:", error)



# Delete reviews from a category
# Allow the user to delete all reviews from a choosen category
def delete_reviews_from_category(connection):
        cursor = connection.cursor()

        print()
        product_category = input("Enter product_categoryy to delete reviews from: ")

        cursor.execute( '''
                           DELETE FROM Reviews
                           WHERE product_id IN (
                                   SELECT product_id
                                   FROM Products
                                   WHERE product_category = ?
                                 )
                        ''', (product_category,))

        connection.commit()

        print()
        print(cursor.rowcount, "review records deleted from category: ", product_category)


# Delete All Tables
# Allow user to delete all tables
# It drops child tables first to avoid foreign key issues
def delete_all_tables(connection):
        cursor = connection.cursor()

        print()
        confirm = input("Are you sure you want to delete all tables? Type YES to continue: ")

        if confirm != "YES":
                print("Deletion cancelled.")
                return

        cursor.execute("DROP TABLE IF EXISTS Reviews")
        cursor.execute("DROP TABLE IF EXISTS Products")
        cursor.execute("DROP TABLE IF EXISTS Categories")
        cursor.execute("DROP TABLE IF EXISTS Reviewers")

        connection.commit()

        print("All tables were deleted.")



# Display menu options
def display_menu():
        print()
        print("Type in a number to execute the menu option: ")
        print("1. Insert a new record")
        print("2. Display product count per category")
        print("3. Enter a query")
        print("4. Delete reviews from a category")
        print("5. Delete all tables")
        print("6. Exit program")


# Main Program loop
def main():
        connection = connect_database()

        # Create tables and import JSON data when the program starts
        setup_database(connection)

        while True:
              display_menu()

              choice = input()

              if choice == "1":
                      insert_new_record(connection)

              elif choice == "2":
                      display_product_count_per_category(connection)

              elif choice == "3":
                      enter_select_query(connection)

              elif choice == "4":
                      delete_reviews_from_category(connection)

              elif choice == "5":
                      delete_all_tables(connection)

              elif choice == "6":
                      print("Exiting the program.")
                      break

              else:
                      print("Invalid menu option. Please try again.")

        connection.close()


# Run the program
if __name__ == "__main__":
        main()
