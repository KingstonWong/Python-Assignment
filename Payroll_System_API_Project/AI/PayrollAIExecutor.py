import pyodbc
from prettytable import PrettyTable
from colorama import Fore

def execute_sql(query):
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost;"
        "DATABASE=Payroll_System_Python;"
        "Trusted_Connection=yes;"
    )

    cursor = conn.cursor()
    cursor.execute(query)

    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

    table = PrettyTable()
    table.field_names = columns

    for row in rows:
        table.add_row(row)

    print(f"{Fore.CYAN}AI Result:")
    print(table)

    conn.close()
