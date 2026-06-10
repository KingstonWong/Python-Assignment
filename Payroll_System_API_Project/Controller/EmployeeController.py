import urllib3
import json
import requests
import colorama
from prettytable import PrettyTable # Console Table
from colorama import Fore, Back, Style
from datetime import datetime

colorama.init(autoreset=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

url = 'https://localhost:7215/'
mytable = PrettyTable()

def EmployeeMenu():
    while True:
        print(f"{Fore.LIGHTBLUE_EX}{Back.LIGHTBLACK_EX}======= Manage Employees CRUD =======")
        print(f"{Fore.LIGHTBLUE_EX}| 1 | Employee List                 |")
        print(f"{Fore.LIGHTBLUE_EX}| 2 | Add New Employee              |")
        print(f"{Fore.LIGHTBLUE_EX}| 3 | Update Employee               |")
        print(f"{Fore.LIGHTBLUE_EX}| 4 | Delete Employee               |")
        print(f"{Fore.LIGHTBLUE_EX}| 5 | Search Employee               |")
        print(f"{Fore.LIGHTBLUE_EX}| 6 | Reset Employee Password       |")
        print(f"{Fore.LIGHTBLUE_EX}| 0 | Back                          |")
        print(f"{Fore.LIGHTBLUE_EX}=====================================")

        choice = input("Select option: ").strip()

        if choice == "1":
            employees = GetEmployees()
            PrintEmployeesTable(employees)
        elif choice == "2":
            AddNewEmployee()
        elif choice == "3":
            UpdateEmployee()
        elif choice == "4":
            DeleteEmployee()
        elif choice == "5":
            SearchEmployee()
        elif choice == "6":
            ResetEmployeePassword()
        elif choice == "0":
            return
        else:
            print(f"{Fore.RED}Invalid option.")
            input("\nPress Enter to continue...")

def api_Get_Request(url):
    data = requests.get(url).text
    data = json.loads(data)
    return data

def AddNewEmployee():
    def get_required_input(prompt):
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print(f'{Fore.RED}This field is required.')

    first_name = get_required_input("Enter First Name: ")
    last_name = get_required_input("Enter Last Name: ")
    address = get_required_input("Enter Address: ")
    city = get_required_input("Enter City: ")
    state = get_required_input("Enter State: ")
    zipcode = get_required_input("Enter Zip Code: ")
    phone_number = get_required_input("Enter Phone Number: ")
    email = get_required_input("Enter Email: ")

    while True:
        hire_date_input = input('Enter Hire Date (YYYY-MM-DD): ').strip()
        try:
            hire_date = datetime.strptime(hire_date_input, '%Y-%m-%d').date().isoformat()
            break
        except ValueError:
            print(f'{Fore.RED}Invalid date format. Use YYYY-MM-DD.')

    job_title = get_required_input("Enter Job Title: ")

    while True:
        try:
            salary = float(get_required_input("Enter Salary: "))
            break
        except ValueError:
            print(f"{Fore.RED}Salary must be a number.")

    bank_accountno = get_required_input("Enter Bank Account Number: ")

    # Default password
    default_password = "Welcome123"

    # Prepare data for API
    data = {
        'first_name': first_name,
        'last_name': last_name,
        'address': address,
        'city': city,
        'state': state,
        'zipcode': zipcode,
        'phone_number': phone_number,
        'email': email,
        'hire_date': hire_date,
        'job_title': job_title,
        'salary': salary,
        'bank_accountno': bank_accountno,
        'password_hash': default_password,  # match API property
        # Optional: send empty lists for navigation collections
        'Benefits': [],
        'Deductions': [],
        'Payslips': [],
        'LeaveRequests': [],
        'LeaveBalances': []
    }

    try:
        response = requests.post(
            url + "api/employee",
            json=data,
            headers={"Accept": "application/json"},
            timeout=10,
            verify=False
        )

        if response.status_code in (200, 201):
            print(f"{Fore.LIGHTGREEN_EX}Employee created successfully!")
            print(f"{Fore.LIGHTGREEN_EX}Default password: {default_password}")
        else:
            print(f"{Fore.RED}Failed to create employee ({response.status_code})")
            print(response.text)

    except requests.exceptions.ConnectionError:
        print(f"{Fore.RED}Cannot connect to API. Is the server running?")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def GetEmployees():
    try:
        response = requests.get(
            url + 'api/employee',
            timeout=10,
            verify=False,
            headers={"Accept": "application/json"}
        )
        if response.status_code == 200:
            return response.json()
        else:
            print(f"{Fore.RED}Server returned:", response.status_code)
            print(response.text)
            return []

    except requests.exceptions.ConnectionError:
        print(f"{Fore.RED}Cannot connect to API. Is it running?")
        return []
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}API Error:", e)
        return []

def PrintEmployeesTable(employees):
    if not employees:
        print(f"{Fore.YELLOW}No employees found.")
        return

    table = PrettyTable()
    table.field_names = [
        "Employee ID", "First Name", "Last Name", "Address", "City", "State",
        "Zip Code", "Phone Number", "Email", "Hire Date", "Job Title", "Salary", "Bank Account No."
    ]

    for emp in employees:
        table.add_row([
            emp.get("employee_id"),
            emp.get("first_name"),
            emp.get("last_name"),
            emp.get("address"),
            emp.get("city"),
            emp.get("state"),
            emp.get("zipcode"),
            emp.get("phone_number"),
            emp.get("email"),
            emp.get("hire_date"),
            emp.get("job_title"),
            emp.get("salary"),
            emp.get("bank_accountno"),
        ])

    print(table)

def UpdateEmployee():
    while True:
        employee_id_input = input("Enter Employee ID: ").strip()
        if employee_id_input.isdigit():
            employee_id = int(employee_id_input)
            break
        print(f"{Fore.RED}Employee ID is required!")

    # Fetch all employees and find the one to update
    employees = GetEmployees()
    employee = next((e for e in employees if e["employee_id"] == employee_id), None)
    if not employee:
        print(f"{Fore.RED}Employee not found.")
        return

    print(f"{Fore.LIGHTCYAN_EX}====== Leave blank to keep current value ======{Style.RESET_ALL}")

    def prompt(field_name, current_value):
        value = input(f"{field_name} [{current_value}]: ").strip()
        return value if value else current_value

    # Update fields
    first_name = prompt("First Name", employee["first_name"])
    last_name = prompt("Last Name", employee["last_name"])
    address = prompt("Address", employee["address"])
    city = prompt("City", employee["city"])
    state = prompt("State", employee["state"])
    zipcode = prompt("Zip Code", employee["zipcode"])
    phone_number = prompt("Phone Number", employee["phone_number"])
    email = prompt("Email", employee["email"])
    job_title = prompt("Job Title", employee["job_title"])
    bank_accountno = prompt("Bank Account Number", employee["bank_accountno"])

    # Salary as float
    while True:
        salary_input = prompt("Salary", employee["salary"])
        try:
            salary = float(salary_input)
            break
        except ValueError:
            print(f"{Fore.RED}Salary must be a number.")

    # Hire date as YYYY-MM-DD
    while True:
        hire_date_input = prompt("Hire Date", employee["hire_date"])
        try:
            hire_date = datetime.strptime(str(hire_date_input), "%Y-%m-%d").date().isoformat()
            break
        except ValueError:
            print(f"{Fore.RED}Invalid date format. Use YYYY-MM-DD.")

    # Prepare payload
    data = {
        "employee_id": employee_id,
        "first_name": first_name,
        "last_name": last_name,
        "address": address,
        "city": city,
        "state": state,
        "zipcode": zipcode,
        "phone_number": phone_number,
        "email": email,
        "job_title": job_title,
        "bank_accountno": bank_accountno,
        "salary": salary,
        "hire_date": hire_date,
        "password_hash": employee["password_hash"],
        "Benefits": [],
        "Deductions": [],
        "Payslips": [],
        "LeaveRequests": [],
        "LeaveBalances": []
    }

    try:
        response = requests.put(
            url + f"api/employee/{employee_id}",
            json=data,
            headers={"Accept": "application/json"},
            timeout=10,
            verify=False
        )
        if response.status_code in (200, 204):
            print(f"{Fore.LIGHTGREEN_EX}Employee updated successfully!")
        else:
            print(f"{Fore.RED}Failed to update employee ({response.status_code})")
            print(response.text)
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def DeleteEmployee():
    employee_id = input("Enter Employee ID: ")
    if not employee_id:
        print(f'{Fore.RED}Employee ID is required.')
        return

    confirm = input(f'{Fore.RED}Are you sure you want to delete employee {employee_id}? (y/n): ').lower()
    if confirm != 'y':
        print(f'{Fore.RED}Delete Cancelled.')
        return

    try:
        response = requests.delete(
            url + f"api/employee/{employee_id}",
            headers={"Accept": "application/json"},
            timeout=10,
            verify=False
        )
        if response.status_code in (200, 204):
            print(f"{Fore.LIGHTGREEN_EX}Employee deleted successfully!")
        else:
            print(f"{Fore.RED}Failed to delete employee ({response.status_code})")
            print(response.text)
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def SearchEmployee():
    keyword = input("Search by Employee ID or Name: ").strip()
    if not keyword:
        print(f"{Fore.RED}Search keyword is required.")
        return

    employees = GetEmployees()
    if not employees:
        print(f"{Fore.YELLOW}No employee data found.")
        return

    results = []
    for emp in employees:
        if keyword.isdigit() and emp["employee_id"] == int(keyword):
            results.append(emp)
        elif keyword.lower() in emp["first_name"].lower() or keyword.lower() in emp["last_name"].lower():
            results.append(emp)

    if not results:
        print(f"{Fore.YELLOW}No matching employee found.")
        return

    PrintEmployeesTable(results)

def ResetEmployeePassword():
    employee_id = input("Enter Employee ID to reset password: ").strip()
    if not employee_id.isdigit():
        print(f"{Fore.RED}Employee ID must be a number.")
        return

    # Call the API without asking for a password
    try:
        response = requests.post(
            url + f"api/employee/{employee_id}/reset-password",
            headers={"Accept": "application/json"},
            verify=False,
            timeout=10
        )

        if response.status_code == 200:
            print(f"{Fore.LIGHTGREEN_EX}Password reset to default successfully!")
            print(f"{Fore.YELLOW}Default password is: Welcome123")
        else:
            print(f"{Fore.RED}Failed to reset password ({response.status_code})")
            print(response.text)

    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)


