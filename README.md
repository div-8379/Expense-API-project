# Expense Tracker API

This is my first backend project using Python, FastAPI, and SQLite. I built it to practice CRUD routes, request validation with Pydantic, and writing raw SQL queries without an ORM.

## Tech used
- Python 3
- FastAPI
- Pydantic
- SQLite (`sqlite3`)
- Uvicorn

## What it does
- Creates the `Expense_Tracker` table automatically when the server starts using FastAPI `lifespan`.
- Validates input at two levels: Pydantic models (`CheckPost` and `CheckPut`) and SQLite `CHECK` constraints.
- Restricts categories and payment methods to fixed values so invalid entries don't get stored.
- Generates `Created_At` automatically on the server and leaves it unchanged during updates.
- Uses `sqlite3.Row` to return JSON objects with column names instead of plain tuples.
- Closes the SQLite connection inside `finally` after every query.

## Routes
- `GET /` - basic home route
- `GET /wholedata` - returns all saved expenses
- `GET /onedata/{id}` - returns one expense by ID (`id > 0`)
- `GET /filterdata?filter_by=...&value=...` - filters expenses by `Category` or `Payment_Method`
- `POST /adddata` - inserts a new expense
- `PUT /changedata/{id}` - updates only the fields sent in the request
- `DELETE /deletedata/{id}` - deletes an expense by ID

Allowed categories:
`Food & Dining`, `Groceries`, `Transport & Fuel`, `Bills & Utilities`, `Shopping & Clothing`, `Health & Medical`, `Entertainment`, `Education`, `Others`

Allowed payment methods:
`UPI`, `Cash`, `Card`, `NetBanking`

## Example POST body (`/adddata`)
```json
{
  "Title": "Grocery Shopping",
  "Expenditure": 500,
  "Category": "Groceries",
  "Payment_Method": "UPI",
  "Date": "2026-12-28",
  "Is_recurring": false
}
```

## How to run locally
```bash
git clone [https://github.com/div-8379/Expense-API-project.git](https://github.com/div-8379/Expense-API-project.git)
cd Expense-API-project
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn first:app --reload
```

Once the server is running, open `http://127.0.0.1:8000/docs` or test the routes with `curl`.

## Testing with `curl` (Windows CMD)

General format:
```cmd
curl -i -X <METHOD> "<URL>" -H "Content-Type: application/json" -d "<JSON_DATA>"
```
