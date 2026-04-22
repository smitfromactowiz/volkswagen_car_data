import mysql.connector
import json

def connection():
    # create DB connection
    mydb = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="volkswagen"
    )
    mycursor = mydb.cursor()
    return mydb,mycursor

def create_table():
    # create table if not exists
    mydb,mycursor = connection()
    sql_query = """
   CREATE TABLE  IF NOT EXISTS cars1(
    id INT AUTO_INCREMENT PRIMARY KEY,
    car_type VARCHAR(255),
    car_name VARCHAR(255),
    sub_title TEXT,
    capacity VARCHAR(50),
    dealer_name VARCHAR(255),
    dealer_phone VARCHAR(50),
    dealer_address TEXT,
    fuel VARCHAR(50),
    color VARCHAR(50),
    price VARCHAR(50),
    price_unit VARCHAR(50),
    data JSON
);
    """
    mycursor.execute(sql_query)
    mydb.commit()
    mydb.close()

def insert_into_db(data):
    mydb,mycursor = connection()
    sql = """
    INSERT INTO cars1 (
        car_type, car_name, sub_title, capacity,
        dealer_name, dealer_phone, dealer_address,
        fuel, color, price, price_unit, data
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    dealer = data.get("delers", {})

    values = (
        data.get("car-type"),
        data.get("car_name"),
        data.get("sub_title"),
        data.get("capacity"),
        dealer.get("name"),
        dealer.get("phone"),
        dealer.get("address"),
        data.get("fule"),
        data.get("color"),
        data.get("price"),
        data.get("price_unit"),
        json.dumps(data)  # store full JSON also
    )

    mycursor.execute(sql, values)
    mydb.commit()
    mydb.close()

