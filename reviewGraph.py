# Author: Will Hughes
# Date: 5/3/2026
# Assignment: 4.5 Performance Assessment Python - Neo4j Graph Database
# Objective: This program imports JSON review data and stores it in a Neo4j
# graph database. It creates Category, Product, Review, and Reviewer
# nodes, creates relationships between them, and allows the user to
# perform CRUD operations through a menu

import json
from neo4j import GraphDatabase


# Connection information for local database
URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "password1")

# Notify when script is starting
print("Connecting to local Neo4j database...")
driver = GraphDatabase.driver(URI, auth=AUTH)
session = driver.session()

# Create lists to hold each type of node and relationship data
categoryList = []
productList = []
reviewList = []
reviewerList = []

# Relationship lists
productCategoryList = [] #product to category relationship list
reviewerReviewList = [] #reviewer to review relationship list
productReviewList = [] #product to review relationsihp list

# Import data from JSON file
print("Importing data from file...")
for line in open('dataset_en_dev.json', 'r', encoding = 'utf-8'):
    dataSet = json.loads(line)

    categoryName = dataSet["product_category"]
    productName = dataSet["product_id"]
    reviewerName = dataSet["reviewer_id"]
    reviewTitle = dataSet["review_title"]
    reviewContent = dataSet["review_body"]
    reviewStars = dataSet["stars"]

    # Use review_id if it exists, otherwise create one from product and reviewer
    if "review_id" in dataSet:
        reviewID = dataSet["review_id"]
    else:
        reviewID = productName + "_" + reviewerName

    # Add data to node lists
    categoryList.append(categoryName)
    productList.append(productName)
    reviewerList.append(reviewerName)
    reviewList.append([reviewID, reviewTitle, reviewContent, reviewStars])

    # Add data to relationship lists
    productCategoryList.append([productName, categoryName])
    reviewerReviewList.append([reviewerName, reviewID])
    productReviewList.append([productName, reviewID])

# Filter out duplicate categories, products, reviewers, and reviews
categoryList = [*set(categoryList)]
productList = [*set(productList)]
reviewerList = [*set(reviewerList)]

# Remove duplicate reviews by review ID
uniqueReviewList = []
reviewIDs = []

for review in reviewList:
    if review[0] not in reviewIDs:
        reviewIDs.append(review[0])
        uniqueReviewList.append(review)

reviewList = uniqueReviewList


# Create a node for each category
print("Creating Category nodes...")
for category in categoryList:
    query = """MERGE (node:Category {name:$name})"""
    session.run(query, name=category)

# Create a node for each product
print("Creating product nodes...")
for product in productList:
    query = """MERGE (node:Product {name:$name})"""
    session.run(query, name=product)

# Create a node for each review
print("Creating review nodes...")
for review in reviewList:
    query = """
               MERGE (node:Review {id:$id})
               SET node.title = $title,
                   node.content = $content,
                   node.stars = $stars
            """
    session.run(query, id=review[0], title=review[1], content=[2], stars=review[3])

# Create a node for each reviewer
print("Creating reviewer nodes...")
for reviewer in reviewerList:
    query = """MERGE (node:Reviewer {name:$name})"""
    session.run(query, name=reviewer)

# Connect each product node to its matching category node
print("Connecting Products to Categories...")
for item in productCategoryList:
    query = """
               MATCH (product:Product {name:$productName})
               MATCH (category:Category {name:$categoryName})
               MERGE (product)-[:CLASSIFIED_AS]->(category)
            """
    session.run(query, productName=item[0], categoryName=item[1])

# Connect each reviewer node to its matching review node
print("Connecting Reviewers to Reviews...")
for reviewerReview in reviewerReviewList:
    query = """
               MATCH (reviewer:Reviewer {name:$reviewerName})
               MATCH (review:Review {id:$reviewID})
               MERGE (reviewer)-[:WROTE]->(review)
            """
    session.run(query, reviewerName=reviewerReview[0], reviewID=reviewerReview[1])

# Connect each product node to its matching review node
print("Connecting Reviews to Products...")
for productReview in productReviewList:
    query = """
               MATCH (product:Product {name:$productName})
               MATCH (review:Review {id:$reviewID})
               MERGE (product)-[:HAS_REVIEW]->(review)
            """
    session.run(query, productName=productReview[0], reviewID=productReview[1])


# Main menu loop
while True:
    print("\nType in a number to execute the menu option:")
    print("1. Create a new node")
    print("2. Create a new relationship")
    print("3. Count Products per Category")
    print("4. Count Reviews per Reviewer")
    print("5. Delete a category")
    print("6. Delete all relationships")
    print("7. Delete all nodes")
    print("8. Exit the program")

    menuChoice = input("\nEnter menu option: ")

    # Create a new node choice
    if menuChoice == "1":
        print("\nChoose a node label to create: ")
        print("1. Category")
        print("2. Product")
        print("3. Review")
        print("4. Reviwer")

        nodeChoice = input("Enter node option: ")

        if nodeChoice == "1":
            name = input("Enter a category name: ")
            query = """CREATE (node:Category {name:$name})"""
            session.run(query, name=name)
            print("Category node created.")
        elif nodeChoice == "2":
            name = input("Enter a product name: ")
            query = """CREATE (node:Product {name:$name})"""
            session.run(query, name=name)
            print("Product node created.")
        elif nodeChoice == "3":
            title = input("Enter review title: ")
            content = input("Enter review content: ")
            stars = input("Enter stars rating: ")
            query = """CREATE (node:Review {title:$title, content:$content, stars:$stars})"""
            session.run(query, title=title, content=content, stars=stars)
            print("Review node created.")
        elif nodeChoice == "4":
            name = input("Enter reviewer name or reviewer_id: ")
            query = """CREATE (node:Reviewer {name:$name})"""
            session.run(query, name=name)
            print("Reviewer node created.")
        else:
            print("Invalid node option.")

    # Create a new relationship
    elif menuChoice == "2":
        print("\nChoose a relationship to create: ")
        print("1. Product to Category")
        print("2. Product to Review")

        relationshipChoice = input("Enter relationship option: ")

        if relationshipChoice == "1":
            productName = input("Enter Product name: ")
            categoryName = input("Enter Category name: ")

            query = """
                       MATCH (product:Product {name:$productName})
                       MATCH (category:Category {name:$categoryName})
                       MERGE (product)-[:CLASSIFIED_AS]->(category)
                    """
            session.run(query, productName=productName, categoryName=categoryName)
            print("Product to Category relationship created.")
            
        elif relationshipChoice == "2":
            productName = input("Enter Product name: ")
            reviewTitle = input("Enter Review title: ")

            query = """
                       MATCH (product:Product {name:$productName})
                       MATCH (review:Review {name:$reviewTitle})
                       MERGE (product)-[:HAS_REVIEW]->(review)
                    """
            session.run(query, productName=productName, reviewTitle=reviewTitle)
            print("Product to Review relationship created.")

        else:
            print("Invalid relationship option.")

    # Count products per category
    elif menuChoice == "3":
        print("\nAvailable categories: ")
        query = """
                   MATCH (category:Category)
                   RETURN category.name
                   ORDER BY category.name
                """
        result = session.run(query)
        categories = result.value()

        for category in categories:
            print("- " + category)
        
        categoryName = input("Enter category name: ")
        query = """
                   MATCH (product:Product)-[:CLASSIFIED_AS]->(category:Category {name:$categoryName})
                   RETURN count(product)
                """
        result = session.run(query, categoryName=categoryName)
        print(categoryName + " has " + str(result.value()[0]) + " products!")

    # Count reviews per reviewer
    elif menuChoice == "4":

        print("\n Available reviewers: ")
        query = """
                   MATCH (reviewer:Reviewer)
                   RETURN reviewer.name
                   ORDER BY reviewer.name
                   LIMIT 15
                """
        result = session.run(query)
        reviewers = result.value()

        for reviewer in reviewers:
            print("- " + reviewer)

            
        reviewerName = input("Enter reviewer name or reviewer_id: ")
        query = """
                   MATCH (reviewer:Reviewer {name:$reviewerName})-[:WROTE]->(review:Review)
                   RETURN count(review)
                """
        result = session.run(query, reviewerName=reviewerName)
        print(reviewerName + " has written " + str(result.value()[0]) + " reviews!")

    # Delete a category
    elif menuChoice == "5":
        categoryName = input("Enter category name to delete: ")
        query = """
                   MATCH (category:Category {name:$categoryName})
                   DETACH DELETE category
                """
        session.run(query, categoryName=categoryName)
        print(categoryName + " category removed.")

    # Delete all relationships
    elif menuChoice == "6":
        query = """
                   MATCH ()-[r]-() DELETE r
                """
        session.run(query)
        print("All relationships removed.")

    # Delete all nodes
    elif menuChoice == "7":
        query = """
                   MATCH (node) DELETE node
                """
        session.run(query)
        print("All nodes removed.")

    # Exit the program
    elif menuChoice == "8":
        print("Exiting program.")
        break

    # Invalid menu option
    else:
        print("Invalid menu option. Please try again.")

# Close the session and driver
session.close()
driver.close()
