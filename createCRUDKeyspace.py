# Author: Will Hughes
# Date: 4/25/2026
# Assignment: SDC425 Cassandra CRUD Assessment
# Purpose: This program uses a local Cassandra database to create, read,
# update, and delete Amazon review data imported from a JSON file.

import json
from cassandra.cluster import Cluster


# Global session variable
session = None


# *** CONNECTION SECTION ***
def connect_to_cassandra():
    """Connect to the local Cassandra cluster."""
    global session

    print("Connecting to local Cassandra database...")

    cluster = Cluster()
    session = cluster.connect()

    print("Connected successfully!")


# *** CREATE SECTION ***
def create_keyspace():
    """Create the Amazon keyspace."""
    query = """
            CREATE KEYSPACE IF NOT EXISTS Amazon
            WITH replication = {
                'class': 'SimpleStrategy',
                'replication_factor': 1
            };
            """

    session.execute(query)
    session.execute("USE Amazon;")

    print("Amazon keyspace created and selected successfully!")


def create_reviews_table():
    """Create the Reviews table."""
    session.execute("USE Amazon;")

    query = """
            CREATE TABLE IF NOT EXISTS Reviews (
                review_id text PRIMARY KEY,
                product_id text,
                reviewer_id text,
                stars int,
                review_body text,
                review_title text,
                product_category text
            );
            """

    session.execute(query)

    print("Reviews table created successfully!")


def create_product_categories_table():
    """Create the ProductCategories table."""
    session.execute("USE Amazon;")

    query = """
            CREATE TABLE IF NOT EXISTS ProductCategories (
                product_category text,
                stars int,
                product_id text,
                language text,
                PRIMARY KEY ((product_category), stars, product_id)
            );
            """

    session.execute(query)

    print("ProductCategories table created successfully!")


def create_database_objects():
    """Create the keyspace and both required tables."""
    create_keyspace()
    create_reviews_table()
    create_product_categories_table()


def import_json_data():
    """Insert data from the JSON file into both Cassandra tables."""
    session.execute("USE Amazon;")

    file_name = input("Enter JSON file name, such as dataset_en_dev.json: ")

    count = 0

    try:
        print("Importing data from JSON file...")

        with open(file_name, "r", encoding="utf-8") as file:
            for line in file:
                data = json.loads(line)

                # Insert review data into the Reviews table
                insert_reviews = """
                                 INSERT INTO Reviews (
                                     review_id,
                                     product_id,
                                     reviewer_id,
                                     stars,
                                     review_body,
                                     review_title,
                                     product_category
                                 )
                                 VALUES (%s, %s, %s, %s, %s, %s, %s);
                                 """

                session.execute(insert_reviews, [
                    data["review_id"],
                    data["product_id"],
                    data["reviewer_id"],
                    int(data["stars"]),
                    data["review_body"],
                    data["review_title"],
                    data["product_category"]
                ])

                # Insert product category data into the ProductCategories table
                insert_categories = """
                                    INSERT INTO ProductCategories (
                                        product_category,
                                        stars,
                                        product_id,
                                        language
                                    )
                                    VALUES (%s, %s, %s, %s);
                                    """

                session.execute(insert_categories, [
                    data["product_category"],
                    int(data["stars"]),
                    data["product_id"],
                    data["language"]
                ])

                count += 1

        print(str(count) + " records imported successfully!")

    except FileNotFoundError:
        print("Error: The JSON file was not found.")
    except KeyError as error:
        print("Error: Missing expected JSON field:", error)
    except Exception as error:
        print("An error occurred while importing data:", error)


# *** READ SECTION ***
def display_distinct_categories():
    """Display all distinct product categories from ProductCategories."""
    session.execute("USE Amazon;")

    query = "SELECT DISTINCT product_category FROM ProductCategories;"

    try:
        results = session.execute(query)

        print("\nDistinct Product Categories:")
        print("----------------------------")

        for row in results:
            print(row.product_category)

    except Exception as error:
        print("Error displaying categories:", error)


def count_four_star_or_higher():
    """Display the count of 4-star and higher reviews for a user-entered category."""
    session.execute("USE Amazon;")

    category = input("Enter product category: ")

    query = """
            SELECT COUNT(*)
            FROM ProductCategories
            WHERE product_category = %s
            AND stars >= 4
            ALLOW FILTERING;
            """

    try:
        result = session.execute(query, [category])
        count = result.one()[0]

        print("Number of 4-star and higher reviews for " + category + ": " + str(count))

    except Exception as error:
        print("Error counting reviews:", error)


def count_one_star_reviews():
    """Display the count of 1-star reviews for a user-entered category."""
    session.execute("USE Amazon;")

    category = input("Enter product category: ")

    query = """
            SELECT COUNT(*)
            FROM ProductCategories
            WHERE product_category = %s
            AND stars = 1;
            """

    try:
        result = session.execute(query, [category])
        count = result.one()[0]

        print("Number of 1-star reviews for " + category + ": " + str(count))

    except Exception as error:
        print("Error counting 1-star reviews:", error)


def execute_select_statement():
    """Allow the user to type and execute a CQL SELECT statement."""
    session.execute("USE Amazon;")

    print("\nExample:")
    print("SELECT * FROM Reviews LIMIT 5;")

    user_query = input("\nEnter a CQL SELECT statement: ")

    if not user_query.strip().lower().startswith("select"):
        print("Only SELECT statements are allowed in this menu option.")
        return

    try:
        results = session.execute(user_query)

        print("\nQuery Results:")
        print("--------------")

        for row in results:
            print(row)

    except Exception as error:
        print("Error executing SELECT statement:", error)


# *** UPDATE SECTION ***
def add_column():
    """Allow the user to add a column to Reviews or ProductCategories."""
    session.execute("USE Amazon;")

    table_name = input("Enter table name, Reviews or ProductCategories: ")
    column_name = input("Enter new column name: ")
    data_type = input("Enter data type, such as text, int, or boolean: ")

    if table_name not in ["Reviews", "ProductCategories"]:
        print("Invalid table name.")
        return

    query = "ALTER TABLE " + table_name + " ADD " + column_name + " " + data_type + ";"

    try:
        session.execute(query)
        print("Column added successfully!")

    except Exception as error:
        print("Error adding column:", error)


def remove_column():
    """Allow the user to remove a column from Reviews or ProductCategories."""
    session.execute("USE Amazon;")

    table_name = input("Enter table name, Reviews or ProductCategories: ")
    column_name = input("Enter column name to remove: ")

    if table_name not in ["Reviews", "ProductCategories"]:
        print("Invalid table name.")
        return

    query = "ALTER TABLE " + table_name + " DROP " + column_name + ";"

    try:
        session.execute(query)
        print("Column removed successfully!")

    except Exception as error:
        print("Error removing column:", error)


# *** DELETE SECTION ***
def delete_tables():
    """Delete the Reviews and ProductCategories tables."""
    session.execute("USE Amazon;")

    confirm = input("Are you sure you want to delete both tables? Type yes to continue: ")

    if confirm.lower() == "yes":
        session.execute("DROP TABLE IF EXISTS Reviews;")
        session.execute("DROP TABLE IF EXISTS ProductCategories;")

        print("Reviews and ProductCategories tables deleted successfully!")
    else:
        print("Delete canceled.")


def delete_keyspace():
    """Delete the Amazon keyspace."""
    confirm = input("Are you sure you want to delete the Amazon keyspace? Type yes to continue: ")

    if confirm.lower() == "yes":
        session.execute("DROP KEYSPACE IF EXISTS Amazon;")

        print("Amazon keyspace deleted successfully!")
    else:
        print("Delete canceled.")


# *** MENU SECTION ***
def display_menu():
    """Display the application menu."""
    print("\nAmazon Cassandra CRUD Menu")
    print("--------------------------")
    print("1. Create Amazon keyspace and tables")
    print("2. Import JSON data into tables")
    print("3. Display distinct product categories")
    print("4. Count 4-star and higher reviews by category")
    print("5. Count 1-star reviews by category")
    print("6. Execute a CQL SELECT statement")
    print("7. Add a column to a table")
    print("8. Remove a column from a table")
    print("9. Delete Reviews and ProductCategories tables")
    print("10. Delete Amazon keyspace")
    print("11. Exit")


def main():
    """Main program loop."""
    connect_to_cassandra()

    while True:
        display_menu()

        choice = input("Enter your menu choice: ")

        if choice == "1":
            create_database_objects()

        elif choice == "2":
            import_json_data()

        elif choice == "3":
            display_distinct_categories()

        elif choice == "4":
            count_four_star_or_higher()

        elif choice == "5":
            count_one_star_reviews()

        elif choice == "6":
            execute_select_statement()

        elif choice == "7":
            add_column()

        elif choice == "8":
            remove_column()

        elif choice == "9":
            delete_tables()

        elif choice == "10":
            delete_keyspace()

        elif choice == "11":
            print("Exiting program. Goodbye!")
            break

        else:
            print("Invalid choice. Please select a valid menu option.")


# Start the program
main()