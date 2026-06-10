import urllib3
import json
import requests
from prettytable import PrettyTable
import colorama
from colorama import Fore, Back, Style

colorama.init(autoreset=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

url = 'https://localhost:7215/'  # Your API base URL
mytable = PrettyTable()

# ADMIN LEAVE FUNCTIONS

def ViewAllLeaves():

    # Fetch all leave requests
    response = requests.get(url + "api/leave", verify=False)
    if response.status_code != 200:
        print(Fore.RED + "Failed to fetch leave requests.")
        return
    leaves = response.json()
    if not leaves:
        print(Fore.YELLOW + "No leave requests found.")
        return

    # Fetch all employees to map employee_id → full name
    response_emp = requests.get(url + "api/employee", verify=False)
    if response_emp.status_code != 200:
        print(Fore.RED + "Failed to fetch employee data.")
        return
    employees = response_emp.json()

    # Build mapping dictionary
    emp_map = {e["employee_id"]: f"{e['first_name']} {e['last_name']}" for e in employees}

    # Build the table
    table = PrettyTable()
    table.field_names = [
        "Leave ID", "Employee ID", "Employee Name", "Type",
        "Start Date", "End Date", "Total Days",
        "Reason", "Status"
    ]

    for l in leaves:
        employee_name = emp_map.get(l["employee_id"], "Unknown")
        table.add_row([
            l["leave_id"],
            l["employee_id"],
            employee_name,
            l["leave_type"],
            l["start_date"],
            l["end_date"],
            l.get("total_days", "-"),
            l["reason"],
            l["status"]
        ])

    # Print table
    print("\nALL LEAVE REQUESTS")
    print(table)

def ViewPendingLeaves():

    # Fetch pending leave requests
    response = requests.get(url + "api/leave/pending", verify=False)
    if response.status_code != 200:
        print(Fore.RED + "Failed to fetch pending leave requests.")
        return

    leaves = response.json()
    if not leaves:
        print(Fore.YELLOW + "No pending leave requests.")
        return

    # Fetch all employees
    response_emp = requests.get(url + "api/employee", verify=False)
    if response_emp.status_code != 200:
        print(Fore.RED + "Failed to fetch employee data.")
        return
    employees = response_emp.json()

    # Map employee_id → full name
    emp_map = {
        e["employee_id"]: f"{e['first_name']} {e['last_name']}"
        for e in employees
    }

    # Build table
    table = PrettyTable()
    table.field_names = [
        "Leave ID", "Employee ID", "Employee Name",
        "Type", "Start Date", "End Date",
        "Total Days", "Reason", "Status"
    ]

    for l in leaves:
        table.add_row([
            l["leave_id"],
            l["employee_id"],
            emp_map.get(l["employee_id"], "Unknown"),
            l["leave_type"],
            l["start_date"],
            l["end_date"],
            l.get("total_days", "-"),
            l["reason"],
            l["status"]
        ])

    print("\nPENDING LEAVE REQUESTS")
    print(table)


def ApproveLeave():
    leave_id = int(input("Enter Leave Request ID to approve: "))
    response = requests.post(url + f"api/leave/{leave_id}/approve", verify=False)

    if response.status_code == 200:
        print(Fore.GREEN + response.text)
    else:
        print(Fore.RED + response.text)

def RejectLeave():
    leave_id = int(input("Enter Leave Request ID to reject: "))
    response = requests.post(url + f"api/leave/{leave_id}/reject", verify=False)

    if response.status_code == 200:
        print(Fore.GREEN + response.text)
    else:
        print(Fore.RED + response.text)

def EmployeeLeaveMenu():
    while True:
        print(f"{Fore.LIGHTBLUE_EX}{Back.LIGHTBLACK_EX}======= Employee Leave Management =======")
        print(f"{Fore.LIGHTBLUE_EX}| 1 | View All Leave Requests           |")
        print(f"{Fore.LIGHTBLUE_EX}| 2 | View Pending Leave Requests       |")
        print(f"{Fore.LIGHTBLUE_EX}| 3 | Approve Leave Request             |")
        print(f"{Fore.LIGHTBLUE_EX}| 4 | Reject Leave Request              |")
        print(f"{Fore.LIGHTBLUE_EX}| 0 | Return to Main Menu               |")
        print(f"{Fore.LIGHTBLUE_EX}=========================================")

        choice = input(f"{Fore.LIGHTMAGENTA_EX}Select an option: ").strip()

        if choice == '1':
            ViewAllLeaves()
        elif choice == '2':
            ViewPendingLeaves()
        elif choice == '3':
            ApproveLeave()
        elif choice == '4':
            RejectLeave()
        elif choice == '0':
            break
        else:
            print(Fore.RED + "Invalid option! Please try again.")

        input("Press Enter to continue...")
