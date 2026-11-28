# CarePlus Hospital Management System

A Full Stack Hospital Management System built using Python and Django to simplify hospital operations and manage patients, doctors, appointments, billing, and staff.

## Features

- User Authentication and Role-Based Access
- Admin, Receptionist and Doctor Dashboards
- Patient Management (Add, View, Update, Delete)
- Doctor Management
- Appointment Booking and Management
- Appointment Calendar
- Billing and Invoice Generation
- Reports with PDF and Excel Export
- Real-Time Notifications using Django Channels
- Staff Management
- Search and Filter Functionality

## Technologies Used

- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript
- **Database:** Django-configured database
- **Real-Time Communication:** Django Channels, WebSockets
- **Other Tools:** Git, GitHub

## Project Structure

```text
CarePlus-Hospital-Management-System/
│
├── accounts/
├── appointments/
├── billing/
├── config/
├── doctors/
├── notifications/
├── patients/
├── static/
├── templates/
├── manage.py
├── requirements.txt
└── .gitignore
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/thakurprince72103-cpu/CarePlus-Hospital-Management-System.git
```

2. Open the project directory:

```bash
cd CarePlus-Hospital-Management-System
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
DEBUG=True
```

7. Configure your database settings in `config/settings.py`.

8. Run migrations:

```bash
python manage.py migrate
```

9. Create an admin account:

```bash
python manage.py createsuperuser
```

10. Start the development server:

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Security

- Keep your `.env` file private.
- Never upload secret keys or passwords to GitHub.
- Use `DEBUG=False` in production.

## Author

**Prince Thakur**

Full Stack Python Developer

GitHub: https://github.com/thakurprince72103-cpu