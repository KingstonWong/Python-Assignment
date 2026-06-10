import requests
import urllib3
from prettytable import PrettyTable
from colorama import Fore, Back, Style
from Controller import EmployeeController

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
url = 'https://localhost:7215/'

def ManualDeductionMenu():
    while True:
        print(f"{Fore.LIGHTBLUE_EX}{Back.LIGHTBLACK_EX}======= Manage Deductions CRUD =======")
        print(f"{Fore.LIGHTBLUE_EX}| 1 | Add Manual Deduction           |")
        print(f"{Fore.LIGHTBLUE_EX}| 2 | View Manual Deductions         |")
        print(f"{Fore.LIGHTBLUE_EX}| 3 | Update Manual Deduction        |")
        print(f"{Fore.LIGHTBLUE_EX}| 4 | Delete Manual Deduction        |")
        print(f"{Fore.LIGHTBLUE_EX}| 0 | Back                           |")
        print(f"{Fore.LIGHTBLUE_EX}======================================")

        choice = input("Select option: ").strip()

        if choice == "1":
            AddManualDeduction()
        elif choice == "2":
            ViewAllManualDeductions()
        elif choice == "3":
            UpdateManualDeduction()
        elif choice == "4":
            DeleteManualDeduction()
        elif choice == "0":
            return
        else:
            print(f"{Fore.RED}Invalid option.")
            input("\nPress Enter to continue...")

def AddManualDeduction():
    employees = EmployeeController.GetEmployees()
    if not employees:
        print(f"{Fore.YELLOW}No employees available.")
        return

    try:
        employee_id = int(input("Enter Employee ID: "))
    except ValueError:
        print(f"{Fore.RED}Invalid Employee ID.")
        return

    if not any(e["employee_id"] == employee_id for e in employees):
        print(f"{Fore.RED}Employee ID does not exist.")
        return

    deduction_type = input("Enter Deduction Type (Loan, Others, etc.): ").strip()
    if not deduction_type:
        print(f"{Fore.RED}Deduction type cannot be empty.")
        return

    try:
        amount = float(input("Enter Amount: "))
        if amount <= 0:
            print(f"{Fore.RED}Amount must be positive.")
            return
    except ValueError:
        print(f"{Fore.RED}Invalid amount.")
        return

    payload = {
        "employee_id": employee_id,
        "deduction_type": deduction_type,
        "deduction_amount": amount,
        "is_standard": False
    }

    response = requests.post(url + "api/deduction", json=payload, verify=False)
    if response.status_code in (200, 201):
        print(f"{Fore.GREEN}{deduction_type} added for Employee {employee_id}")
    else:
        print(f"{Fore.RED}Failed to add deduction ({response.status_code}): {response.text}")

def ViewAllManualDeductions():
    try:
        response = requests.get(url + "api/deduction", verify=False)
        if response.status_code != 200:
            print(f"{Fore.RED}Failed to fetch deductions ({response.status_code})")
            return

        deductions = response.json()
        manual = [d for d in deductions if not d.get("is_standard", False)]
        if not manual:
            print(f"{Fore.YELLOW}No manual deductions found.")
            return

        employees = EmployeeController.GetEmployees()
        employee_lookup = {e["employee_id"]: (e["first_name"], e["last_name"]) for e in employees}

        table = PrettyTable()
        table.field_names = ["Deduction ID", "Employee ID", "First Name", "Last Name", "Deduction Type", "Amount (RM)"]

        for d in manual:
            first, last = employee_lookup.get(d["employee_id"], ("Unknown", "Unknown"))
            table.add_row([
                d["deduction_id"],
                d["employee_id"],
                first,
                last,
                d["deduction_type"],
                f"{d['deduction_amount']:.2f}"
            ])

        print("\nMANUAL DEDUCTIONS")
        print(table)

    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}API error: {e}")

def UpdateManualDeduction():
    try:
        deduction_id = int(input("Enter Deduction ID to update: "))
        response = requests.get(url + f"api/deduction/{deduction_id}", verify=False)
        if response.status_code != 200:
            print(f"{Fore.RED}Deduction not found ({response.status_code})")
            return

        existing = response.json()

        if existing.get("is_standard", False):
            print(f"{Fore.RED}Cannot update standard deduction.")
            return

        print(f"Current Deduction Type   : {existing['deduction_type']}")
        print(f"Current Deduction Amount : RM {existing['deduction_amount']:.2f}")
        print(f"Employee ID              : {existing['employee_id']}")

        new_type = input("New Deduction Type (leave blank to keep current): ").strip()
        new_amount_input = input("New Amount (leave blank to keep current): ").strip()

        try:
            new_amount = float(new_amount_input) if new_amount_input else existing["deduction_amount"]
            if new_amount <= 0:
                print(f"{Fore.RED}Amount must be positive.")
                return
        except ValueError:
            print(f"{Fore.RED}Invalid amount.")
            return

        payload = {
            "deduction_id": deduction_id,
            "employee_id": existing["employee_id"],
            "deduction_type": new_type or existing["deduction_type"],
            "deduction_amount": new_amount,
            "is_standard": False
        }

        update_response = requests.put(url + f"api/deduction/{deduction_id}", json=payload, verify=False)
        if update_response.status_code in (200, 204):
            print(f"{Fore.GREEN}Deduction updated successfully.")
        else:
            print(f"{Fore.RED}Update failed ({update_response.status_code}): {update_response.text}")

    except ValueError:
        print(f"{Fore.RED}Invalid input.")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}API error: {e}")

def DeleteManualDeduction():
    try:
        deduction_id = int(input("Enter Deduction ID to delete: "))
        confirm = input("Confirm delete? (Y/N): ").upper()

        if confirm != "Y":
            print("Cancelled.")
            return

        response = requests.delete(url + f"api/deduction/{deduction_id}", verify=False)
        if response.status_code in (200, 204):
            print(f"{Fore.GREEN}Deduction deleted successfully.")
        else:
            print(f"{Fore.RED}Delete failed ({response.status_code}): {response.text}")

    except ValueError:
        print(f"{Fore.RED}Invalid Deduction ID.")
