import requests
import urllib3
from prettytable import PrettyTable
from colorama import Fore, Back, Style
from Controller import EmployeeController

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
url = 'https://localhost:7215/'

def ManualBenefitMenu():
    while True:
        print(f"{Fore.LIGHTBLUE_EX}{Back.LIGHTBLACK_EX}======= Manage Benefits CRUD =======")
        print(f"{Fore.LIGHTBLUE_EX}| 1 | Add Manual Benefit           |")
        print(f"{Fore.LIGHTBLUE_EX}| 2 | View Manual Benefit          |")
        print(f"{Fore.LIGHTBLUE_EX}| 3 | Update Manual Benefit        |")
        print(f"{Fore.LIGHTBLUE_EX}| 4 | Delete Manual Benefit        |")
        print(f"{Fore.LIGHTBLUE_EX}| 0 | Back                         |")
        print(f"{Fore.LIGHTBLUE_EX}====================================")

        choice = input("Select option: ").strip()

        if choice == "1":
            AddManualBenefit()
        elif choice == "2":
            ViewAllManualBenefits()
        elif choice == "3":
            UpdateManualBenefit()
        elif choice == "4":
            DeleteManualBenefit()
        elif choice == "0":
            return
        else:
            print(f"{Fore.RED}Invalid option.")
            input("\nPress Enter to continue...")

def AddManualBenefit():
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

    benefit_type = input("Enter Benefit Type (Bonus, OT, etc.): ").strip()
    if not benefit_type:
        print(f"{Fore.RED}Benefit type cannot be empty.")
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
        "benefit_type": benefit_type,
        "benefit_amount": amount,
        "is_standard": False  # Manual benefit
    }

    response = requests.post(url + "api/benefit", json=payload, verify=False)
    if response.status_code in (200, 201):
        print(f"{Fore.GREEN}{benefit_type} added for Employee {employee_id}")
    else:
        print(f"{Fore.RED}Failed to add benefit ({response.status_code}): {response.text}")

def ViewAllManualBenefits():
    try:
        response = requests.get(url + "api/benefit", verify=False)
        if response.status_code != 200:
            print(f"{Fore.RED}Failed to fetch benefits ({response.status_code})")
            return

        benefits = response.json()
        manual = [b for b in benefits if not b.get("is_standard", False)]
        if not manual:
            print(f"{Fore.YELLOW}No manual benefits found.")
            return

        employees = EmployeeController.GetEmployees()
        employee_lookup = {e["employee_id"]: (e["first_name"], e["last_name"]) for e in employees}

        table = PrettyTable()
        table.field_names = ["Benefit ID", "Employee ID", "First Name", "Last Name", "Benefit Type", "Amount (RM)"]

        for b in manual:
            first, last = employee_lookup.get(b["employee_id"], ("Unknown", "Unknown"))
            table.add_row([
                b["benefit_id"],
                b["employee_id"],
                first,
                last,
                b["benefit_type"],
                f"{b['benefit_amount']:.2f}"
            ])

        print("\nMANUAL BENEFITS")
        print(table)

    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}API error: {e}")

def UpdateManualBenefit():
    try:
        benefit_id = int(input("Enter Benefit ID to update: "))
        response = requests.get(url + f"api/benefit/{benefit_id}", verify=False)
        if response.status_code != 200:
            print(f"{Fore.RED}Benefit not found ({response.status_code})")
            return

        existing = response.json()

        if existing.get("is_standard", False):  # Only manual benefits can be updated
            print(f"{Fore.RED}Cannot update standard benefit.")
            return

        print(f"Current Benefit Type   : {existing['benefit_type']}")
        print(f"Current Benefit Amount : RM {existing['benefit_amount']:.2f}")
        print(f"Employee ID            : {existing['employee_id']}")

        new_type = input("New Benefit Type (leave blank to keep current): ").strip()
        new_amount_input = input("New Amount (leave blank to keep current): ").strip()

        try:
            new_amount = float(new_amount_input) if new_amount_input else existing["benefit_amount"]
            if new_amount <= 0:
                print(f"{Fore.RED}Amount must be positive.")
                return
        except ValueError:
            print(f"{Fore.RED}Invalid amount.")
            return

        payload = {
            "benefit_id": benefit_id,
            "employee_id": existing["employee_id"],
            "benefit_type": new_type or existing["benefit_type"],
            "benefit_amount": new_amount,
            "is_standard": False
        }

        update_response = requests.put(url + f"api/benefit/{benefit_id}", json=payload, verify=False)
        if update_response.status_code in (200, 204):
            print(f"{Fore.GREEN}Benefit updated successfully.")
        else:
            print(f"{Fore.RED}Update failed ({update_response.status_code}): {update_response.text}")

    except ValueError:
        print(f"{Fore.RED}Invalid input.")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}API error: {e}")

def DeleteManualBenefit():
    try:
        benefit_id = int(input("Enter Benefit ID to delete: "))
        confirm = input("Confirm delete? (Y/N): ").upper()
        if confirm != "Y":
            print("Cancelled.")
            return

        response = requests.delete(url + f"api/benefit/{benefit_id}", verify=False)
        if response.status_code in (200, 204):
            print(f"{Fore.GREEN}Benefit deleted successfully.")
        else:
            print(f"{Fore.RED}Delete failed ({response.status_code}): {response.text}")

    except ValueError:
        print(f"{Fore.RED}Invalid Benefit ID.")
