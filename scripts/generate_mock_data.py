#!/usr/bin/env python
"""
Generate Mock Data Script
Generates over 10,000 records of realistic business data.
Exposes functions for both raw SQL file output and Pandas DataFrames seeding.
"""

import os
import random
import datetime
import pandas as pd

# Seed for reproducibility
random.seed(42)

# Configuration
NUM_CUSTOMERS = 800
NUM_PRODUCTS = 120
NUM_ORDERS = 7500
# Each order will have between 1 and 3 sales line items, yielding ~12,000+ total sales rows.

def escape_string(val):
    """Escapes string for SQL insert."""
    if val is None:
        return "NULL"
    return "'" + str(val).replace("'", "''") + "'"

def generate_all_data_dicts():
    """
    Generates realistic business datasets and returns list of dictionaries for each table.
    """
    # 1. GENERATE CUSTOMERS
    first_names = [
        'James', 'John', 'Robert', 'Michael', 'William', 'David', 'Richard', 'Joseph', 'Thomas', 'Charles',
        'Christopher', 'Daniel', 'Matthew', 'Anthony', 'Mark', 'Donald', 'Steven', 'Paul', 'Andrew', 'Joshua',
        'Kenneth', 'Kevin', 'Brian', 'George', 'Timothy', 'Mary', 'Patricia', 'Jennifer', 'Linda', 'Elizabeth',
        'Barbara', 'Susan', 'Jessica', 'Sarah', 'Karen', 'Lisa', 'Nancy', 'Betty', 'Sandra', 'Margaret',
        'Ashley', 'Kimberly', 'Emily', 'Donna', 'Michelle', 'Carol', 'Amanda', 'Melissa', 'Deborah', 'Stephanie'
    ]
    
    last_names = [
        'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
        'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin',
        'Lee', 'Perez', 'Thompson', 'White', 'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson',
        'Walker', 'Young', 'Allen', 'King', 'Wright', 'Scott', 'Torres', 'Nguyen', 'Hill', 'Flores',
        'Green', 'Adams', 'Nelson', 'Baker', 'Hall', 'Rivera', 'Campbell', 'Mitchell', 'Carter', 'Roberts'
    ]
    
    cities_by_state = {
        'New York': [('New York City', '10001'), ('Buffalo', '14201'), ('Rochester', '14601'), ('Syracuse', '13201')],
        'California': [('Los Angeles', '90001'), ('San Francisco', '94101'), ('San Diego', '92101'), ('San Jose', '95101')],
        'Texas': [('Houston', '77001'), ('Austin', '78701'), ('Dallas', '75201'), ('San Antonio', '78201')],
        'Florida': [('Miami', '33101'), ('Orlando', '32801'), ('Tampa', '33601'), ('Jacksonville', '32201')],
        'Illinois': [('Chicago', '60601'), ('Naperville', '60540'), ('Rockford', '61101')],
        'Washington': [('Seattle', '98101'), ('Tacoma', '98401'), ('Spokane', '99201')],
        'Massachusetts': [('Boston', '02101'), ('Worcester', '01601'), ('Springfield', '01101')],
        'Georgia': [('Atlanta', '30301'), ('Savannah', '31401'), ('Augusta', '30901')],
        'Colorado': [('Denver', '80201'), ('Colorado Springs', '80901'), ('Boulder', '80301')],
        'North Carolina': [('Charlotte', '28201'), ('Raleigh', '27601'), ('Greensboro', '27401')]
    }
    
    segments = ['Consumer', 'Corporate', 'Home Office']
    segment_weights = [0.55, 0.30, 0.15]
    
    customers = []
    used_emails = set()
    
    for i in range(1, NUM_CUSTOMERS + 1):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        email = f"{fn.lower()}.{ln.lower()}{random.randint(10, 99)}@example.com"
        while email in used_emails:
            email = f"{fn.lower()}.{ln.lower()}{random.randint(100, 999)}@example.com"
        used_emails.add(email)
        
        state = random.choice(list(cities_by_state.keys()))
        city, zip_code = random.choice(cities_by_state[state])
        
        phone = f"555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        segment = random.choices(segments, weights=segment_weights)[0]
        
        customers.append({
            'customer_id': i,
            'first_name': fn,
            'last_name': ln,
            'email': email,
            'phone': phone,
            'city': city,
            'state': state,
            'postal_code': zip_code,
            'segment': segment
        })
        
    # 2. GENERATE PRODUCTS
    categories = {
        'Technology': {
            'Phones': [('iPhone 15 Pro', 999.00), ('Samsung Galaxy S24', 899.00), ('Google Pixel 8', 699.00), ('OnePlus 12', 799.00)],
            'Accessories': [('Wireless Charger', 39.99), ('USB-C Cable 2m', 19.99), ('Bluetooth Earbuds', 149.99), ('Phone Case', 24.99), ('Laptop Stand', 49.99)],
            'Machines': [('Laser Printer Multi', 299.99), ('Document Scanner', 199.99), ('3D Printer Starter', 399.99)],
            'Copiers': [('Canon ImageRunner', 1899.99), ('HP LaserJet Copier', 1499.99)]
        },
        'Furniture': {
            'Chairs': [('Ergonomic Office Chair', 249.99), ('Executive Leather Chair', 349.99), ('Mesh Task Chair', 129.99), ('Stacking Guest Chair', 79.99)],
            'Tables': [('Conference Table 8ft', 799.99), ('Adjustable Standing Desk', 499.99), ('Wood Dining Table', 599.99)],
            'Bookcases': [('5-Shelf Wood Bookcase', 199.99), ('Metal Utility Shelving', 119.99), ('Corner Bookshelf', 89.99)],
            'Furnishings': [('Desk Lamp LED', 34.99), ('Anti-Fatigue Floor Mat', 45.00), ('Wall Clock Modern', 29.99), ('Office Wastebasket', 15.99)]
        },
        'Office Supplies': {
            'Paper': [('Multipurpose Copy Paper', 45.00), ('Premium Cardstock', 18.50), ('Colored Construction Paper', 12.99)],
            'Art': [('Fine Tip Markers 24pk', 15.99), ('Colored Pencils 50pk', 22.50), ('Sketchbook Hardcover', 14.99), ('Scissors Heavy Duty', 8.99)],
            'Binders': [('3-Ring Binder 2-inch', 6.99), ('Pocket Folders 25pk', 11.50), ('Sheet Protectors 100pk', 9.99)],
            'Storage': [('Plastic Storage Bin 30L', 14.99), ('Heavy Duty Filing Box', 24.99), ('Desktop Organizer', 19.99)],
            'Appliances': [('Compact Refrigerator', 189.99), ('Single Serve Coffee Maker', 89.99), ('Microwave Oven 700W', 79.99), ('Desk Fan 12in', 29.99)],
            'Fasteners': [('Paper Clips 1000pk', 4.99), ('Stapler with Staples', 14.99), ('Rubber Bands Asst', 5.49), ('Push Pins 200pk', 3.99)]
        }
    }
    
    products = []
    prod_id = 1
    
    for category, subcats in categories.items():
        for subcat, items in subcats.items():
            for name, price in items:
                variations = ["Standard", "Pro", "Elite", "Essentials", "Eco-Friendly"]
                if NUM_PRODUCTS > len(products):
                    for var in variations[:3]:
                        v_name = f"{name} - {var}"
                        v_price = round(price * random.uniform(0.85, 1.25), 2)
                        margin = random.uniform(0.35, 0.60) if category == 'Office Supplies' else random.uniform(0.15, 0.40)
                        v_cost = round(v_price * (1 - margin), 2)
                        
                        products.append({
                            'product_id': prod_id,
                            'product_name': v_name,
                            'category': category,
                            'sub_category': subcat,
                            'unit_price': v_price,
                            'unit_cost': v_cost
                        })
                        prod_id += 1
                else:
                    margin = random.uniform(0.35, 0.60) if category == 'Office Supplies' else random.uniform(0.15, 0.40)
                    cost = round(price * (1 - margin), 2)
                    products.append({
                        'product_id': prod_id,
                        'product_name': name,
                        'category': category,
                        'sub_category': subcat,
                        'unit_price': price,
                        'unit_cost': cost
                    })
                    prod_id += 1
                    
    products = products[:NUM_PRODUCTS]
    
    # 3. GENERATE ORDERS
    start_date = datetime.date(2023, 1, 1)
    end_date = datetime.date(2026, 6, 30)
    date_delta = (end_date - start_date).days
    
    ship_modes = ['Standard Class', 'Second Class', 'First Class', 'Same Day']
    ship_mode_weights = [0.60, 0.20, 0.15, 0.05]
    
    orders = []
    sales = []
    sales_id = 1
    
    for order_id in range(1, NUM_ORDERS + 1):
        customer = random.choice(customers)
        order_days = random.randint(0, date_delta)
        order_date = start_date + datetime.timedelta(days=order_days)
        
        ship_mode = random.choices(ship_modes, weights=ship_mode_weights)[0]
        if ship_mode == 'Same Day':
            ship_days = 0
        elif ship_mode == 'First Class':
            ship_days = random.randint(1, 2)
        elif ship_mode == 'Second Class':
            ship_days = random.randint(2, 4)
        else: # Standard Class
            ship_days = random.randint(4, 7)
            
        ship_date = order_date + datetime.timedelta(days=ship_days)
        
        orders.append({
            'order_id': order_id,
            'customer_id': customer['customer_id'],
            'order_date': order_date,
            'ship_date': ship_date,
            'ship_mode': ship_mode
        })
        
        num_items = random.choices([1, 2, 3], weights=[0.5, 0.35, 0.15])[0]
        order_products = random.sample(products, num_items)
        
        for prod in order_products:
            qty = random.choices(list(range(1, 11)), weights=[0.4, 0.3, 0.15, 0.07, 0.04, 0.015, 0.01, 0.005, 0.005, 0.005])[0]
            u_price = prod['unit_price']
            u_cost = prod['unit_cost']
            discount = random.choices([0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50], weights=[0.70, 0.08, 0.07, 0.05, 0.05, 0.03, 0.02])[0]
            
            sales.append({
                'sales_id': sales_id,
                'order_id': order_id,
                'product_id': prod['product_id'],
                'quantity': qty,
                'unit_price': u_price,
                'unit_cost': u_cost,
                'discount': discount
            })
            sales_id += 1
            
    return customers, products, orders, sales

def get_mock_data_dataframes() -> dict:
    """Generates mock data and loads it into a dictionary of clean Pandas DataFrames."""
    customers, products, orders, sales = generate_all_data_dicts()
    
    cust_df = pd.DataFrame(customers)
    cust_df['country'] = 'United States'
    
    prod_df = pd.DataFrame(products)
    
    ord_df = pd.DataFrame(orders)
    ord_df['order_date'] = pd.to_datetime(ord_df['order_date'])
    ord_df['ship_date'] = pd.to_datetime(ord_df['ship_date'])
    
    sales_df = pd.DataFrame(sales)
    
    return {
        'customers': cust_df,
        'products': prod_df,
        'orders': ord_df,
        'sales': sales_df
    }

def generate_data():
    """Generates the data and writes the SQL insert statements file."""
    print("Starting mock data generation...")
    customers, products, orders, sales = generate_all_data_dicts()
    
    print(f"Generated data statistics:")
    print(f"  - Customers: {len(customers)}")
    print(f"  - Products: {len(products)}")
    print(f"  - Orders: {len(orders)}")
    print(f"  - Sales Line Items (Transactions): {len(sales)}")
    
    os.makedirs('sql', exist_ok=True)
    sql_file_path = os.path.join('sql', 'insert_data.sql')
    print(f"Writing SQL statements to {sql_file_path}...")
    
    with open(sql_file_path, 'w', encoding='utf-8') as f:
        f.write("-- Automated SQL Data Reporting and Email System Seed Data\n")
        f.write("-- Generated programmatically to provide a realistic and complex dataset\n\n")
        f.write("USE sales_reporting;\n\n")
        
        # 1. Write Customers
        f.write("-- Inserting Customers...\n")
        cust_chunks = [customers[x:x+100] for x in range(0, len(customers), 100)]
        for chunk in cust_chunks:
            values = []
            for c in chunk:
                values.append(f"({c['customer_id']}, {escape_string(c['first_name'])}, {escape_string(c['last_name'])}, {escape_string(c['email'])}, {escape_string(c['phone'])}, {escape_string(c['city'])}, {escape_string(c['state'])}, 'United States', {escape_string(c['postal_code'])}, {escape_string(c['segment'])})")
            f.write(f"INSERT INTO customers (customer_id, first_name, last_name, email, phone, city, state, country, postal_code, segment) VALUES\n" + ",\n".join(values) + ";\n\n")
            
        # 2. Write Products
        f.write("-- Inserting Products...\n")
        prod_chunks = [products[x:x+100] for x in range(0, len(products), 100)]
        for chunk in prod_chunks:
            values = []
            for p in chunk:
                values.append(f"({p['product_id']}, {escape_string(p['product_name'])}, {escape_string(p['category'])}, {escape_string(p['sub_category'])}, {p['unit_price']}, {p['unit_cost']})")
            f.write(f"INSERT INTO products (product_id, product_name, category, sub_category, unit_price, unit_cost) VALUES\n" + ",\n".join(values) + ";\n\n")
            
        # 3. Write Orders
        f.write("-- Inserting Orders...\n")
        order_chunks = [orders[x:x+200] for x in range(0, len(orders), 200)]
        for chunk in order_chunks:
            values = []
            for o in chunk:
                values.append(f"({o['order_id']}, {o['customer_id']}, '{o['order_date']}', '{o['ship_date']}', {escape_string(o['ship_mode'])})")
            f.write(f"INSERT INTO orders (order_id, customer_id, order_date, ship_date, ship_mode) VALUES\n" + ",\n".join(values) + ";\n\n")
            
        # 4. Write Sales
        f.write("-- Inserting Sales (Transactions)...\n")
        sales_chunks = [sales[x:x+300] for x in range(0, len(sales), 300)]
        for chunk in sales_chunks:
            values = []
            for s in chunk:
                values.append(f"({s['sales_id']}, {s['order_id']}, {s['product_id']}, {s['quantity']}, {s['unit_price']}, {s['unit_cost']}, {s['discount']})")
            f.write(f"INSERT INTO sales (sales_id, order_id, product_id, quantity, unit_price, unit_cost, discount) VALUES\n" + ",\n".join(values) + ";\n\n")
            
    print(f"Data generation complete! Saved database seed script at {sql_file_path}")

if __name__ == '__main__':
    generate_data()
