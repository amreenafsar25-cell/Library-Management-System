# Library Management System

 Library Management System made using Python Flask, HTML, CSS, Bootstrap and SQLite.

## Features
- Dashboard with book and issue counts
- Add and search books
- Check available copies
- Issue books to students
- Return books
- Automatic late fine calculation (₹5 per day after the 14-day return period)
- Issue and return history

## Requirements
- Python 3.9 or above
- VS Code (recommended)
- Internet connection for Bootstrap CDN styling

## How to run the project

1. Download or clone this repository.
2. Open the project folder in VS Code.
3. Open the terminal in the project folder.
4. Create a virtual environment (recommended):

   ```bash
   python -m venv venv
   ```

5. Activate it:

   Windows:
   ```bash
   venv\\Scripts\\activate
   ```

   macOS / Linux:
   ```bash
   source venv/bin/activate
   ```

6. Install Flask:

   ```bash
   pip install -r requirements.txt
   ```

7. Start the application:

   ```bash
   python app.py
   ```

8. Open this address in your browser:

   `http://127.0.0.1:5000`

The SQLite database file `library.db` is created automatically the first time the app runs.

## Database tables
- `books`: stores book title, author, category and quantity.
- `issues`: stores student name, book issue date, due date, return date and fine.

