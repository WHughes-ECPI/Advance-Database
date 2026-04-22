# Author: Will Hughes
# Date: 4/19/2026
# Assignment: SDC 2.5 Performance Assessment Python Accessing a Document Database
# This program allows a user to create, read, update, and delete review
# documents in a MongoDB database using the PyMongo library

import json
import pymongo

# *** DATABASE CONNECTION ***
print("Connecting to Amazon Mongo database")

# Connection string to Amazon MongoDB
myClient = pymongo.MongoClient("mongodb://localhost:27017/")

# Create connection to the database
db = myClient["Amazon"]

# Connect to the collection
myCollection = db["ReviewData"]

print("Connected Successfully!")
print("Database in use: ", db.name)
print("Collection in use: ", myCollection.name)

# *** IMPORT DATA FROM JSON FILE ***
def import_data():
    print("\nImporting data from JSON file...")
    file_path = input("Enter the path to the JSON file: ").strip()

    try:
        with open(file_path, 'r') as file:
            data = json.load(file)

            # If the JSON file contains a single document, insert it as a dictionary
            if isinstance(data, dict):
                data = [data]  # Convert to a list for insert_many

            # Make sure stars are stored as integers
            for doc in data:
                if 'stars' in doc:
                    try:
                        doc['stars'] = int(doc['stars'])
                    except (ValueError, TypeError):
                        pass

            if len(data) == 1:
                result = myCollection.insert_one(data[0])
                print("1 document inserted.")
                print("Inserted document ID: ", result.inserted_id)
            else:
                result = myCollection.insert_many(data)
                print(f"{len(result.inserted_ids)} documents inserted.")
                print("Inserted document IDs: ", result.inserted_ids)

    except FileNotFoundError:
        print("File not found. Please check the path and try again.")
    except json.JSONDecodeError:
        print("Error decoding JSON. Please check the file format and try again.")
    except Exception as e:
        print("An error occurred: ", str(e))


# *** CREATE SECTION ***
def create_document():
    print("\nEnter new review information: ")
    review_id = input("Review ID: ").strip()
    product_id = input("Product ID: ").strip()
    reviewer_id = input("Reviewer ID: ").strip()
    
    try:
        stars = int(input("Stars: ")).strip()
    except ValueError:
        print("Invalid input for stars. Please enter an integer value.")
        return
    
    review_body = input("Review Body: ").strip()
    review_title = input("Review Title: ").strip()
    language = input("Language: ").strip()
    product_category = input("Product Category: ").strip()

    newData = {
        "review_id": review_id,
        "product_id": product_id,
        "reviewer_id": reviewer_id,
        "stars": stars,
        "review_body": review_body,
        "review_title": review_title,
        "language": language,
        "product_category": product_category
        }

    myCollection.insert_one(newData)
    print("New document inserted.")


# *** READ SECTION ***
def find_one_document():
    review_id = input("\nEnter the review id to search for: ").strip()
    query = {"review_id": review_id}
    matches = myCollection.count_documents(query)
    print("Matching documents found:", matches)
    data = myCollection.find_one(query, {"_id": 0})

    if data:
        print("Document found: ")
        print(data)
    else:
        print("No document found.")

def find_documents():
    print("\nFind Options")
    print("1. Stars greater than or equal to a value")
    print("2. Stars less than a value")
    print("3. Word in review title")
    print("4. Word in review body")
    choice = input("Enter your choice: ")

    if choice == "1":
        try:
            stars = int(input("Enter minimum stars: ").strip())
        except ValueError:
            print("Invalid input for stars. Please enter an integer value.")
            return
        query = {"stars": {"$gte": stars}}

    elif choice == "2":
        try:
            stars = int(input("Enter maximum stars: ").strip())
        except ValueError:
            print("Invalid input for stars. Please enter an integer value.")
            return
        query = {"stars": {"$lt": stars}}
        

    elif choice == "3":
        word = input("Enter word to search in the review title: ")
        query = {"review_title": {"$regex": word, "$options": "i"}}
        

    elif choice == "4":
        word = input("Enter word to search in the review body: ")
        query = {"review_body": {"$regex": word, "$options": "i"}}
        
    else:
        print("Invalid choice")
        return
    
    data = myCollection.find(query, {"_id": 0}).limit(10)
    print("Matching documents found: ", myCollection.count_documents(query))
    found_any = False
    for doc in data:
        print(doc)
        print()
        found_any = True

    if not found_any:
        print("No matching documents found.")


# *** UPDATE SECTION ***
def update_documents():
    review_id = input("\nEnter the review id of the document to update: ")
    field_name = input("Enter the field to update: ")
    new_value = input("Enter the new value: ")

    query = {"review_id": review_id}
    updateData = {"$set": {field_name: new_value}}

    result = myCollection.update_one(query, updateData)

    if result.modified_count > 0:
        print("Document updated successfully.")
        print("Updated document: ")
        print(myCollection.find_one({"review_id": review_id}))
    else:
        print("No document updated.")


# *** DELETE SECTION ***
def delete_one_document():
    review_id = input("\nEnter the review id of the document to delete: ")
    before_count = myCollection.count_documents({})

    query = {"review_id": review_id}   
    result = myCollection.delete_one(query)
    
    
    if result.deleted_count > 0:
        print("Document deleted successfully.")
        print("Number of documents before: ", before_count)
        after_count = myCollection.count_documents({})
        print("Number of documents after: ", after_count)
    else:
        print("No document found to delete.")

def delete_all_documents():
    confirm = input("\nAre you sure you want to delete all documents? yes/no: ")

    if confirm.lower() == "yes":
        result = myCollection.delete_many({})
        print("Number of documents deleted: ", result.deleted_count)
    else:
        print("Delete cancelled.")

def delete_collection():
    confirm = input("\nAre you sure you want to delete the collection? yes/no: ")

    if confirm.lower() == "yes":
        myCollection.drop()
        print("Collection deleted.")
    else:
        print("Delete cancelled.")


# *** MENU SECTION ***
def menu():
    while True:
        print("\nMongoDB CRUD Menu")
        print("1. Create a new document")
        print("2. Find one document")
        print("3. Find documents with advanced queries")
        print("4. Update a document")
        print("5. Delete one document")
        print("6. Delete all documents")
        print("7. Delete collection")
        print("8. Exit Program")

        choice = input("Enter your choice: ")
        if choice == "1":
            create_document()
        elif choice == "2":
            find_one_document()
        elif choice == "3":
            find_documents()
        elif choice == "4":
            update_documents()
        elif choice == "5":
            delete_one_document()
        elif choice == "6":
            delete_all_documents()
        elif choice == "7":
            delete_collection()
        elif choice == "8":
            print("Program is terminated!")
            break
        else:
            print("Invalid choice. Try Again.")


# *** START PROGRAM ***
menu()
