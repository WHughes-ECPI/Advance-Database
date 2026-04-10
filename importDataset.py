import json

import redis

# ***CREATE SECTION***
# Notify when script is starting
print("Connecting to local Redis database...")

r = redis.StrictRedis(host='127.0.0.1', port=6379, db=0)
print("Importing data from file")

# Read in JSON data line by line into dataSet
for line in open('dataset_en_dev.json', 'r'):
    dataSet = json.loads(line)

# Define set key
key = "ReviewID:" + dataSet["review_id"] + ":ReviewerID:" + dataSet["reviewer_id"] + ":ProductID:" + dataSet["product_id"]

# Add member values to set
r.sadd(key, "Stars:" + dataSet["stars"])
r.sadd(key, "ReviewBody:" + dataSet["review_body"])
r.sadd(key, "ReviewTitle:" + dataSet["review_title"])
r.sadd(key, "Language:" + dataSet["language"])
r.sadd(key, "ProductCategory:" + dataSet["product_category"])

# Notify when data import is complete
print("Data imported sucessfully")


# ***READ SECTION***
# Display the key of the last set entered
print("A sample key value:")
print(key)

# Display the cardinality of the last set
print("The cardinality of the sample set:")
print(r.scard(key))

# Display the member values of the last set
print("The member values of the sample set:")
print(r.smembers(key))


# ***UPDATE SECTION***
# Add a member element to the last set
print("\nUpdating the sample set")
print("Adding a \'price range\' member to the sample set...")
r.sadd(key, "PriceRange:$10-15")

# Display the cardinality and member values after adding an element to the last set
print("The cardinality of the sample set after the update is:")
print(r.scard(key))

print("The member values of the sample set have changed to:")
print(r.smembers(key))


# Remove a member element from the last set
print("\n\nRemoving the \'language\' element from the sample set...")
r.srem(key, "Language:en")

# Display the cardinality and member values after removing an element from the last set
print("The new cardinality of the sample set")
print(r.scard(key))

print("The member values of the sample set are now:")
print(r.smembers(key))


# Remove all member elements from a set
print("\nStart Process: Remove All Elements")
while(r.scard(key) > 0):
    print("Removing Member: {}...".format(r.spop(key)))

# Display the cardinality after removing all elements from the last set
print("\nThe cardinality of the sample set is now:")
print(r.scard(key))


# ***DELETE SECTION***
# Delete the last set from the database
print("\n\nRemoving the sample set from the database...")
r.delete(key)
print("Set removed.")

# Delete all sets from the database
print("\n\nRemoving all sets from the database...")
r.flushdb()
print("All sets removed.")

# Display end of program message
print("\n\nProgram has ended!")
