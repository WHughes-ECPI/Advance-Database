# SDC435
wilhug8130
Course work for SDC435 Advanced Databases
 
1.6 Guided Practice - file importDataset
 - This file will interact with a Redis database. It will import data from a JSON file and perform basic CRUD operations on the database.
 
1.8 Performance Assessment - file accessDatabase
 - This file accesses a Redis database. It will allow a user to manipulate data within the Redis key-value database, including
 - Creation of new sets
 - Set member retrieval from the database
 - Update set members
 - Deletion of specific set members
 - Deletion of all data from database
 - Exit command

3.5 Performance Assessment - file createCRUDKeyspace
This program is used to:
- Create the `Amazon` keyspace in Cassandra
- Create the `Reviews` table
- Create the `ProductCategories` table
- Import review data from a JSON file into both tables
- Display distinct product categories
- Count 4-star and higher reviews by product category
- Count 1-star reviews by product category
- Allow the user to run CQL `SELECT` statements
- Add and remove columns from the Cassandra tables
- Delete the `Reviews` and `ProductCategories` tables
- Delete the `Amazon` keyspace

The program uses a menu-driven interface so the user can choose which Cassandra database operation to perform.
