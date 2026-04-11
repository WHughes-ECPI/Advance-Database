'''
Author: Will Hughes
Date: 4/11/2026
Assigment: 1.8 Performance Assessment Python Application Accessing a Key-Value Database
Purpose: This program connects to a Redis database using the redis-py library
         and allows the user to create, read, update, and delete Redis sets
         through a menu-driven interface.
'''

import redis

# Create a connection to the Redis server
def connect_redis():
    '''
    Connect to the local Redis server.
    decode_responses=True makes Redis return strings instead of bytes.
    '''
    try:
        r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
        r.ping()
        return r
    except redis.ConnectionError:
        print("\nError: Could not connect to Redis.")
        return None


# Create a new set in the database
def create_set(r):
    '''
    Prompt the user for a set name and members, then add them to Redis.
    '''
    key = input("\nEnter the key you wish to add: ").strip()

    if not key:
        print("Set name cannot be empty.")
        return

    try:
        count = int(input("Enter how many members will this set have: "))
        if count <= 0:
            print("You must enter at least 1 member.")
            return
    except ValueError:
        print("Invalid number entered.")
        return

    members = []
    for i in range(count):
        member = input(f"Enter member value #{i + 1}: ").strip()
        if member:
            members.append(member)

    if not members:
        print("No valid members were entered.")
        return

    r.sadd(key, *members)
    print(f"Set '{key}' created successfully.")


# Retrieve the members of a specific set
def read_set(r):
    '''
    Prompt the user for a set name and display all members in the set.
    '''
    key = input("\nEnter the key of the set you wish to query: ").strip()

    if not r.exists(key):
        print("That set does not exist.")
        return

    members = r.smembers(key)

    if members:
        print(f"\nMembers of set '{key}':")
        for member in sorted(members):
            print(member)
    else:
        print("The set exists, but it has no members.")


# Update the members of a specific set
def update_set(r):
    '''
    Allow the user to add memebers, remove a member, or remove all members from a set.
    '''
    key = input("\nEnter the key of the set you wish to update: ").strip()

    if not r.exists(key):
        print("That set does not exist.")
        return

    while True:
        print("\nPlease type in a number and press enter to execute the menu option.")
        print("1. Add new member")
        print("2. Remove member")
        print("3. Remove all members")
        print("4. Exit Update Menu")

        choice = input().strip()

        if choice == "1":
            member = input("Enter the new member to add: ").strip()
            if member:
                r.sadd(key, member)
                print(f"Member '{member}' add to set '{key}'.")
            else:
                print("Member value cannot be empty.")

        elif choice == "2":
            member = input("Enter the member to remove: ").strip()
            if r.sismember(key, member):
                r.srem(key, member)
                print(f"Member '{member}' removed from set '{key}'.")
            else:
                print("That member was not found in the set.")

        elif choice == "3":
            members = r.smembers(key)
            if members:
                print("Removing all set members...")
                for member in members:
                    print(f"Removing Members: '{member}'...")
                    r.srem(key, member)
                print("All members removed.")
            else:
                print("The set is already empty.")

            print("The cardinality of the set is now:")
            print(r.scard(key))

        elif choice == "4":
            break

        else:
            print("Invalid menu option. Please try again.")


# Delete a specific set from the database
def delete_set(r):
    '''
    Prompt the user for a set name and delete that set from Redis.
    '''
    key = input("\nEnter the key of the set you wish to delete: ").strip()

    if r.delete(key) == 1:
        print(f"Set '{key}' was deleted successfully.")
    else:
        print("That set does not exist.")


# Delete all data from the database
def delete_all_data(r):
    '''
    Remove all keys from the current Redis database.
    '''
    confirm = input("\nAre you sure you want to delete all data from the database? This cannot be undone. Y/N")

    if confirm == "Y":
        r.flushdb()
        print("All data has been deleted from the database.")
    else:
        print("Operation cancelled.")


# Display the main menu
def display_menu():
    '''
    Print the main menu options
    '''
    print("\nType in a number and press enter to execute the menu option.")
    print("1. Query for set members")
    print("2. Add a new set")
    print("3. Update members of a set")
    print("4. Delete a set")
    print("5. Delete all data from the database")
    print("6. Exit the program")


# Main program driver
def main():
    '''
    Connect to Redis and run the menu loop until the user exist.
    '''
    r = connect_redis()

    if r is None:
        return

    while True:
        display_menu()
        choice = input().strip()

        if choice == "1":
            read_set(r)
        elif choice == "2":
            create_set(r)
        elif choice == "3":
            update_set(r)
        elif choice == "4":
            delete_set(r)
        elif choice == "5":
            delete_all_data(r)
        elif choice == "6":
            print("\nExiting the program.")
            break
        else:
            print("Invalid menu option. Please try again.")


# Start the program
if __name__ == "__main__":
    main()
