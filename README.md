# Restaurant Management System

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Django](https://img.shields.io/badge/Django-Web%20Framework-green)
![MySQL](https://img.shields.io/badge/MySQL-Database-orange)
![D3.js](https://img.shields.io/badge/D3.js-Data%20Visualization-red)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

A full-stack **Restaurant Management System** built using **Django and MySQL** to streamline restaurant operations and reduce manual errors. The system supports **role-based access control**, allowing staff to efficiently manage orders, kitchen workflows, billing, and business analytics.

---

## Project Highlights

* Role-based access control (Manager, Waiter, Cashier, Kitchen)
* Real-time order workflow between waiters and kitchen
* Analytics dashboard using **D3.js**
* Sales reports with **date-based filters**
* **CSV export** for business analysis
* **Normalized MySQL database design**

---

## Key Features

### Role-Based Access Control

The system provides four user roles with different permissions.

**Manager**

* Monitor restaurant performance
* View analytics dashboard
* Export sales reports in CSV format

**Waiter**

* Create and update customer orders
* Assign tables to customers

**Kitchen Staff**

* View incoming orders instantly
* Update order preparation status

**Cashier**

* Handle billing and payment processing

This separation ensures **secure and efficient restaurant workflow management**.

---

## Manager Analytics Dashboard

One of the key highlights of the system is the **analytics dashboard implemented using D3.js**.

The dashboard provides visual insights such as:

* Total sales revenue
* Top selling menu items
* Total items sold
* Sales trends over time

### Date-Based Filters

Managers can analyze sales data using:

* Today's sales
* Last 5 days sales
* Custom date range

These insights help managers **monitor restaurant performance and make data-driven decisions.**

---

## Tech Stack

### Backend

* Python
* Django

### Frontend

* HTML
* CSS
* JavaScript

### Database

* MySQL

### Data Visualization

* D3.js

---

## System Architecture

The system follows a **three-tier web architecture** consisting of:

1. **Client Layer**
2. **Application Layer**
3. **Data Layer**

Users interact with the system through a web browser. The frontend communicates with the **Django backend**, which processes business logic and interacts with the **MySQL database using Django ORM**.

Sales analytics data is processed by the backend and visualized in the **manager dashboard using D3.js**.

![System Architecture](screenshots/system_architecture.png)

---

## Database Schema

The system uses a **normalized relational database design** to maintain data integrity and efficient querying.

Main entities include:

* User
* Employee Profile
* Category
* Menu Item
* Restaurant Table
* Orders
* Order Item

Relationships allow:

* One order to contain multiple items
* Menu items to belong to categories
* Orders to be associated with restaurant tables

![Database Schema](screenshots/database_schema.png)

---

## Project Structure

```
restaurant/        # Main Django application (models, views, urls, business logic)
rms_project/       # Django project configuration and settings
templates/         # HTML templates
static/            # CSS and image assets
screenshots/       # Images used in README
manage.py
requirements.txt
README.md
```

---

## Installation

Clone the repository

```
git clone https://github.com/nagasai23-dev/restaurant-management-system.git
```

Navigate into the project folder

```
cd restaurant-management-system
```

Install dependencies

```
pip install -r requirements.txt
```

Apply database migrations

```
python manage.py migrate
```

Run the development server

```
python manage.py runserver
```

Open the application in your browser

```
http://127.0.0.1:8000/
```

---

## Screenshots

### Dashboard

![Dashboard](screenshots/2dashboard1.png)

### Menu Management

![Menu](screenshots/menu.png)

### Order Management

![Orders](screenshots/orders.png)

### Kitchen Dashboard

![Kitchen](screenshots/kitchen.png)

---

## Future Improvements

* Online ordering system
* Inventory management
* Payment gateway integration
* Mobile application support

---

## Author

**Naga Venkata Sai Kumar**
