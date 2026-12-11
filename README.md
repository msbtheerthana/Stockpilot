# StockPilot – Inventory & Supplier Management System

StockPilot is a web-based inventory and supplier management application developed using Django and MySQL.

It helps small businesses manage products, monitor stock levels, maintain supplier information, process sales, and track inventory activities efficiently.

The application is designed for small electronics shops to reduce manual paperwork and simplify daily inventory operations.

## Features

- **Dashboard:** Overview of products, stock levels, sales, and inventory activities.
- **Product Management:** Add, view, edit, delete, and search products.
- **Stock Management:** Record stock-in operations, adjust stock quantities, and view stock history.
- **Supplier Management:** Maintain supplier details and assign products to suppliers.
- **Purchase Orders:** Create purchase orders and update inventory when orders are received.
- **Sales Management:** Record sales, manage invoices, and track payment details.
- **Product Returns:** Record returned products and manage return information.
- **Reports:** View inventory and sales-related reports.
- **Role-Based Access:** Separate Owner and Worker access permissions.

## Technologies Used

**Backend**
- Python
- Django

**Frontend**
- HTML
- CSS
- Bootstrap
- JavaScript

**Database**
- MySQL

**Tools**
- Visual Studio Code
- Git
- GitHub

## User Roles

- **Owner:** Can manage products, suppliers, purchase orders, sales, stock, and reports.
- **Worker:** Can access permitted operational features while restricted from owner-only pages.


## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/msbtheerthana/Stockpilot.git
cd Stockpilot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root directory using `.env.example` as a reference.

Add your own Django secret key and MySQL database credentials.

### 6. Create the MySQL database

Create a database named `stockpilot` in MySQL.

### 7. Apply migrations

```bash
python manage.py migrate
```

### 8. Create an admin user

```bash
python manage.py createsuperuser
```

### 9. Start the development server

```bash
python manage.py runserver 8001
```

Open the application:

http://127.0.0.1:8001/login/


## Project Structure

```text
Stockpilot/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── inventory/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
│
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Demo Application

**Business Name:** Kathirvelan Electronics

**Project Type:** Full Stack Web Application

**Framework:** Django

**Database:** MySQL

## Future Enhancements

- **Barcode Scanning in Billing:** Integrate barcode scanning to identify products, automatically add them to customer bills, and simplify the billing process.
- **Dashboard Analytics:** Add visual charts and advanced business insights.
- **Inventory Notifications:** Improve low-stock and out-of-stock alerts.
- **Report Export:** Allow users to download sales and stock reports.

## Developer

**Theerthana**

GitHub: https://github.com/msbtheerthana

---

*StockPilot – Simplifying Inventory Management.*

## Application Screenshots

### Login Page
![Login Page](screenshots/Login.png)

### Dashboard
![Dashboard](screenshots/Dashboard.png)

### Product Management
![Product Management](screenshots/Products.png)

### Supplier Management
![Supplier Management](screenshots/Suppliers.png)

### Sales & Billing
![Sales and Billing](screenshots/Billing.png)