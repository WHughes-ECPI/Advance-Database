# Author: Will Hughes
# Date: 5/9/2026
# Assignment: 5.7 Performance Assessment Python Application Accessing a Database
# Objective: This Python application connects to a MongoDB database
# named Amazon_EN_Reviews. It uses two collections, ReviewData and ProductData,
# to store Amazon review and product information.

import json
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure


# MongoDB Connection Setup
def connect_to_database():
    try:
        client = MongoClient("mongodb://localhost:27017/")
        client.admin.command("ping")

        db = client["Amazon_EN_Reviews"]
        review_collection = db["ReviewData"]
        product_collection = db["ProductData"]

        print("Connected to MongoDB successfully.")
        return review_collection, product_collection

    except ConnectionFailure:
        print("Could not connect to MongoDB. Make sure MongoDB is running.")
        exit()


# Helper function for importing JSON data
# Setup to handle differenct JSON data types
def get_value(record, possible_names, default=""):
    for name in possible_names:
        if name in record:
            return record[name]
    return default


# Import JSON data and sort it between ReviewData and ProductData
def import_json_data(review_collection, product_collection):
    file_path = "FinalPA-Dataset.json"

    try:
        review_count = 0
        product_count = 0
        
        with open(file_path, 'r') as file:
            for line in file:
                line =  line.strip()

                if not line:
                    continue

                record = json.loads(line)

                review_id = record.get("review_id", "")
                product_id = record.get("product_id", "")
                reviewer_id = record.get("reviewer_id", "")
                stars = record.get("stars", "0")
                review_body = record.get("review_body", "")
                review_title = record.get("review_title", "")
                language = record.get("language", "")
                product_category = record.get("product_category", "")

                # Convert stars to integer where possible
                try:
                    star_rating = int(stars)
                except:
                    star_rating = 0

                review_document = {
                    "review_id": review_id,
                    "product_id": product_id,
                    "reviewer_id": reviewer_id,
                    "star_rating": star_rating,
                    "review_body": review_body,
                    "review_title": review_title,
                    "language": language,
                    "product_category": product_category
                    }

                product_document = {
                    "product_id": product_id,
                    "product_category": product_category
                    }

                if review_id:
                    review_collection.update_one(
                        {"review_id": review_id},
                        {"$set": review_document},
                        upsert = True
                        )
                    review_count += 1

                if product_id:
                    product_collection.update_one(
                        {"product_id": product_id},
                        {"$set": product_document},
                        upsert = True
                        )
                    product_count += 1

        print("JSON import complete.")
        print(f"Review records processed: {review_count}")
        print(f"Product records processed: {product_count}")

    except FileNotFoundError:
        print("File not found. Check the file location and try again.")
    except json.JSONDecodeError:
        print("Invalid JSON format found in the file.")
    except Exception as e:
        print(f"An error occurred while importing JSON data: {e}")
        

# User Insert New Review
def insert_review(review_collection):
    review_id = input("Enter review ID: ").strip()
    product_id = input("Enter product ID: ").strip()
    product_title = input("Enter product title: ").strip()
    product_category = input("Enter product category: ").strip()

    try:
        star_rating = int(input("Enter star rating 1-5: ").strip())
    except:
        print("Invalid rating. Rating must be a number.")
        return

    review_title = input("Enter review title: ").strip()
    review_body = input("Enter review body: ").strip()
    reviewer_id = input("Enter reviewer_id: ").strip()
    review_date = input("Enter review_date: ").strip()

    review = {
        "review_id": review_id,
        "product_id": product_id,
        "product_title": product_title,
        "product_category": product_category,
        "star_rating": star_rating,
        "review_title": review_title,
        "review_body": review_body,
        "reviewer_id": reviewer_id,
        "review_date": review_date
        }

    review_collection.insert_one(review)
    print("Review inserted successfully!")


# User Insert New Product
def insert_product(product_collection):
    product_id = input("Enter product ID: ").strip()
    product_title = input("Enter product title: ").strip()
    product_category = input("Enter product category: ").strip()

    product = {
        "product_id": product_id,
        "product_title": product_title,
        "product_category": product_category
        }

    product_collection.insert_one(product)
    print("Product inserted successfully!")


# Display information for a user entered review_id
def display_review_by_id(review_collection):
    review_id = input("Enter review ID to search: ").strip()

    review = review_collection.find_one({"review_id": review_id})

    if review:
        print("\nReview Information:")
        print("---------------------")
        print(f"Review ID: {review.get('review_id')}")
        print(f"Product ID: {review.get('product_id')}")
        print(f"Product Title: {review.get('product_title')}")
        print(f"Product Category: {review.get('product_category')}")
        print(f"Star Rating: {review.get('star_rating')}")
        print(f"Review Title: {review.get('review_title')}")
        print(f"Review Body: {review.get('review_body')}")
        print(f"Reivewer ID: {review.get('reviewer_id')}")
        print(f"Review Date: {review.get('review_date')}")

    else:
        print("No review found with that review ID.")



# Display all distinct product categories
def display_distinct_categories(product_collection):
    categories = product_collection.distinct("product_category")

    print("\nDistinct Product Categories")
    print("-----------------------------")

    if categories:
        for category in sorted(categories):
            if category:
                print(category)
    else:
        print("No categories found.")


# Count 4+ star ratings for a category
def count_high_star_reviews(review_collection):
    category = input("Enter product category: ").strip()

    count = review_collection.count_documents({
        "product_category": {"$regex": f"^{category}$", "$options": "i"},
        "star_rating": {"$in": [4, 5]}
        })

    print(f"There are {count} reviews with 4 or 5 stars in the '{category}' category.")



# Count 1 and 2 star ratings for a category
def count_low_star_reviews(review_collection):
    category = input("Enter product category: ").strip()
    
    count = review_collection.count_documents({
        "product_category": {"$regex": f"^{category}$", "$options": "i"},
        "star_rating": {"$in": [1, 2]}
        })

    print(f"There are {count} reviews with 1 or 2 stars in the '{category}' category.")


# Word search in Review Titles
def search_reviews_by_title(review_collection):
    word = input("Enter word to search for in review titles: ").strip()

    results = review_collection.find({
        "review_title": {"$regex": word, "$options": "i"}
        })

    found = False

    print("\nReviews Matching Title Search:")
    print("--------------------------------")

    for review in results:
        found = True
        print(f"Review ID: {review.get('review_id')}")
        print(f"Product Title: {review.get('product_title')}")
        print(f"Category: {review.get('product_category')}")
        print(f"Rating: {review.get('star_rating')}")
        print(f"Title: {review.get('review_title')}")
        print("-" * 40)

    if not found:
        print("No reviews found with that word in the title.")


# Word search in Review Body
def search_reviews_by_body(review_collection):
    word = input("Enter word to search for in review bodies: ").strip()

    results = review_collection.find({
        "review_body": {"$regex": word, "$options": "i"}
        })

    found = False

    print("\nReviews Matching Body Search:")
    print("--------------------------------")

    for review in results:
        found = True
        print(f"Review ID: {review.get('review_id')}")
        print(f"Product Title: {review.get('product_title')}")
        print(f"Category: {review.get('product_category')}")
        print(f"Rating: {review.get('star_rating')}")
        print(f"Title: {review.get('review_title')}")
        print(f"Body: {review.get('review_body')}")
        print("-" * 40)

    if not found:
        print("No reviews found with that word in the body.")


# Delete a single review by review_id
def delete_review(review_collection):
    review_id = input("Enter review ID to delete: ").strip()

    result = review_collection.delete_one({"review_id": review_id})

    if result.deleted_count > 0:
        print("Review deleted successfully.")
    else:
        print("No review found with that review ID.")


# Delete ReviewData and ProductData collections
def delete_collections(review_collection, product_collection):
    confirm = input("Are you sure you want to delete all collections? Type YES to confirm: ")

    if confirm == "YES":
        review_collection.drop()
        product_collection.drop()
        print("ReviewData and ProductData collections deleted successfully.")
    else:
        print("Delete operation cancelled.")


# Main Menu
def display_menu():
    print("\nAmazon Reviews MongoDB Menu:")
    print("------------------------------")
    print("1. Import JSON Data and sort into collections")
    print("2. Insert new review into ReviewData")
    print("3. Insert new product into ProductData")
    print("4. Display review information by Review_ID")
    print("5. Display all distinct products by Category")
    print("6. Count 4 and 5 star ratings by Category")
    print("7. Count 1 and 2 star ratings by Category")
    print("8. Search reviews by word in Title")
    print("9. Search reviews by word in Body")
    print("10. Delete a review")
    print("11. Delete all collections")
    print("12. Exit Program")


# Main Program Loop
def main():
    review_collection, product_collection = connect_to_database()

    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            import_json_data(review_collection, product_collection)

        elif choice == "2":
            insert_review(review_collection)

        elif choice == "3":
            insert_product(product_collection)

        elif choice == "4":
            display_review_by_id(review_collection)

        elif choice == "5":
            display_distinct_categories(product_collection)

        elif choice == "6":
            count_high_star_reviews(review_collection)

        elif choice == "7":
            count_low_star_reviews(review_collection)

        elif choice == "8":
            search_reviews_by_title(review_collection)

        elif choice == "9":
            search_reviews_by_body(review_collection)

        elif choice == "10":
            delete_review(review_collection)

        elif choice == "11":
            delete_collections(review_collection, product_collection)

        elif choice == "12":
            print("Exiting program. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 12.")


# Run the program
if __name__ == "__main__":
    main()
