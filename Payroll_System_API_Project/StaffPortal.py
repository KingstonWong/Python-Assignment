import urllib3
import requests
from prettytable import PrettyTable
import colorama
from colorama import Fore, Back
from datetime import datetime

colorama.init(autoreset=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

url = 'https://localhost:7215/'  # Your API base URL
mytable = PrettyTable()

staff_token = None
staff_id = None
staff_name = None

def StaffLogin():
    global staff_token, staff_id, staff_name

    print(f"{Fore.LIGHTBLUE_EX}========= Staff Login =========")
    email = input("Enter your email: ").strip()
    password = input("Enter your password: ").strip()

    data = {"Email": email, "Password": password}

    try:
        response = requests.post(
            url + "api/Employee/Login",
            json=data,
            verify=False,
            headers={"Accept": "application/json"}
        )
        if response.status_code == 200:
            data = response.json()
            staff_token = data.get('token')  # <- correct
            staff_name = data.get('name')  # <- correct
            staff_id = data.get('employeeId')  # <- correct

            if staff_token:
                print(f"{Fore.GREEN}Login successful! Welcome {staff_name}")
                return True
            else:
                print(f"{Fore.RED}Login failed: no token received.")
                return False
        elif response.status_code == 404:
            print(f"{Fore.RED}Login failed: Employee not found.")
        elif response.status_code == 400:
            print(f"{Fore.RED}Login failed: Incorrect password.")
        else:
            print(f"{Fore.RED}Login failed: HTTP {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

    return False

def ViewPayslip():
    if not staff_token:
        print(f"{Fore.RED}Please login first!")
        return

    start_date = input("Enter start date (YYYY-MM-DD): ").strip()
    end_date = input("Enter end date (YYYY-MM-DD): ").strip()

    headers = {'Accept': 'application/json', 'token': staff_token}
    try:
        response = requests.get(
            f"{url}api/Payslip/employee/{staff_id}/period?start={start_date}&end={end_date}",
            headers=headers,
            verify=False
        )
        if response.status_code == 200:
            payslips = response.json()
            if not payslips:
                print(f"{Fore.YELLOW}No payslips found for this period.")
                return

            mytable.clear()
            mytable.field_names = ["Request ID", "Start Date", "End Date", "Gross Pay", "Deductions", "Benefit", "Net Pay", "Status"]
            for p in payslips:
                mytable.add_row([p["request_id"], p["start_date"], p["end_date"],
                                 p["gross_pay"], p["deductions"], p["benefit"],
                                 p["net_pay"], p["pay"]])
            print(mytable)
        else:
            print(f"{Fore.RED}Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def ViewPaymentHistory():
    if not staff_token:
        print(f"{Fore.RED}Please login first!")
        return

    headers = {'Accept': 'application/json', 'token': staff_token}
    try:
        response = requests.get(f"{url}api/Payslip/employee/{staff_id}", headers=headers, verify=False)
        if response.status_code == 200:
            payslips = response.json()
            if not payslips:
                print(f"{Fore.YELLOW}No payment history found.")
                return

            mytable.clear()
            mytable.field_names = ["Request ID", "Start Date", "End Date", "Gross Pay", "Deductions", "Benefit", "Net Pay", "Status"]
            for p in payslips:
                mytable.add_row([p["request_id"], p["start_date"], p["end_date"],
                                 p["gross_pay"], p["deductions"], p["benefit"],
                                 p["net_pay"], p["pay"]])
            print(mytable)
        else:
            print(f"{Fore.RED}Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def UpdatePersonalInfo():
    global staff_id, staff_token
    if not staff_token:
        print(f"{Fore.RED}Please login first!")
        return

    # 1. Get current employee data
    try:
        response = requests.get(
            f"{url}api/Employee/{staff_id}",
            headers={"Accept": "application/json", "token": staff_token},
            verify=False
        )
        if response.status_code != 200:
            print(f"{Fore.RED}Error fetching your data: {response.text}")
            return

        employee = response.json()

        print("Enter new information (leave blank to keep current):")

        # Helper function to prompt for new value
        def prompt(field_name, current_value):
            value = input(f"{field_name} [{current_value}]: ").strip()
            return value if value else current_value

        # Only allowed fields for UpdatePersonalInfo endpoint
        payload = {
            "address": prompt("Address", employee.get("address", "")),
            "city": prompt("City", employee.get("city", "")),
            "state": prompt("State", employee.get("state", "")),
            "zipcode": prompt("Zipcode", employee.get("zipcode", "")),
            "phone_number": prompt("Phone number", employee.get("phone_number", "")),
            "bank_accountno": prompt("Bank account number", employee.get("bank_accountno", "")),
            "email": prompt("Email", employee.get("email", ""))
        }

        # 2. Send PUT request to UpdatePersonalInfo endpoint
        response = requests.put(
            f"{url}api/Employee/UpdatePersonalInfo/{staff_id}",
            json=payload,
            headers={"Accept": "application/json", "token": staff_token},
            verify=False
        )

        if response.status_code in [200, 204]:
            print(f"{Fore.GREEN}Personal information updated successfully!")
        else:
            print(f"{Fore.RED}Error: {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def ChangePassword():
    if not staff_token:
        print(f"{Fore.RED}Please login first!")
        return

    current_password = input("Enter current password: ").strip()
    new_password = input("Enter new password: ").strip()

    headers = {'Accept': 'application/json', 'token': staff_token}
    data = {"CurrentPassword": current_password, "NewPassword": new_password}

    try:
        response = requests.post(f"{url}api/Employee/ChangePassword", headers=headers, json=data, verify=False)
        if response.status_code == 200:
            print(f"{Fore.GREEN}Password changed successfully!")
        else:
            print(f"{Fore.RED}Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def RequestLeave():
    if not staff_token:
        print(Fore.RED + "Please login first!")
        return

    leave_type = input("Leave Type (Annual/Sick): ").strip()
    start_date_str = input("Start Date (YYYY-MM-DD): ").strip()
    end_date_str = input("End Date (YYYY-MM-DD): ").strip()
    reason = input("Reason: ").strip()

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()

        if end_date < start_date:
            print(Fore.RED + "End date cannot be before start date.")
            return

        today = datetime.now().date()

        # ANNUAL LEAVE RULES
        if leave_type.lower() == "annual":
            if start_date.year != end_date.year:
                print(Fore.RED + "Annual leave must be taken within the same year.")
                return

            if start_date.year != today.year:
                print(Fore.RED + f"Annual leave can only be taken in {today.year}.")
                return

            if start_date < today:
                print(Fore.RED + "Annual leave cannot start in the past.")
                return

        # SICK LEAVE RULES
        elif leave_type.lower() == "sick":
            if start_date < today:
                print(Fore.RED + "Sick leave cannot be applied for past dates.")
                return

    except ValueError:
        print(Fore.RED + "Invalid date format. Use YYYY-MM-DD.")
        return

    headers = {'Accept': 'application/json', 'token': staff_token}

    try:
        # Check overlapping leave
        response = requests.get(
            f"{url}api/Leave/employee/{staff_id}",
            headers=headers,
            verify=False
        )

        if response.status_code != 200:
            print(Fore.RED + "Failed to fetch your leave requests.")
            return

        existing_leaves = response.json()

        for leave in existing_leaves:
            if leave["status"].lower() in ["pending", "approved"]:
                existing_start = datetime.strptime(leave["start_date"], "%Y-%m-%d").date()
                existing_end = datetime.strptime(leave["end_date"], "%Y-%m-%d").date()

                if start_date <= existing_end and end_date >= existing_start:
                    print(
                        Fore.YELLOW +
                        f"You already have a {leave['status']} leave "
                        f"from {leave['start_date']} to {leave['end_date']}."
                    )
                    return

        payload = {
            "employee_id": staff_id,
            "leave_type": leave_type,
            "start_date": start_date_str,
            "end_date": end_date_str,
            "reason": reason
        }

        response = requests.post(
            f"{url}api/Leave",
            headers=headers,
            json=payload,
            verify=False
        )

        if response.status_code in [200, 201]:
            print(Fore.GREEN + "Leave request submitted successfully.")
        else:
            print(Fore.RED + response.text)

    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def ViewLeaveBalance():
    if not staff_token:
        print(Fore.RED + "Please login first!")
        return

    headers = {'Accept': 'application/json', 'token': staff_token}
    try:
        response = requests.get(
            f"{url}api/Leave/employee/{staff_id}/balance",
            headers=headers,
            verify=False
        )

        if response.status_code != 200:
            print(Fore.RED + "Failed to fetch leave balance.")
            return

        data = response.json()

        annual = data.get('annual_leave', 0)
        used = data.get('used_leave', 0)
        remaining = data.get('remaining_leave', annual - used)  # fallback calculation

        print("\nLEAVE BALANCE")
        print(f"Annual Leave   : {annual}")
        print(f"Used Leave     : {used}")
        print(f"Remaining Leave: {remaining}")

    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def ViewMyLeaveRequests():
    if not staff_token:
        print(Fore.RED + "Please login first!")
        return

    headers = {'Accept': 'application/json', 'token': staff_token}
    try:
        response = requests.get(f"{url}api/Leave/employee/{staff_id}", headers=headers, verify=False)
        if response.status_code != 200:
            print(Fore.RED + "Failed to fetch leave requests.")
            return

        leaves = response.json()
        if not leaves:
            print(Fore.YELLOW + "No leave requests found.")
            return

        table = PrettyTable()
        table.field_names = ["Leave ID", "Type", "Start Date", "End Date", "Total Days", "Reason", "Status"]
        for l in leaves:
            table.add_row([l["leave_id"], l["leave_type"], l["start_date"], l["end_date"],
                           l.get("total_days", ""), l["reason"], l["status"]])
        print("\nMY LEAVE REQUESTS")
        print(table)

    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}Request error:", e)

def StaffPortalMenu():
    while True:
        print(f"{Fore.LIGHTBLUE_EX}{Back.LIGHTBLACK_EX}======= Staff Payroll System =======")
        print(f"{Fore.LIGHTBLUE_EX}| 1 | View Payslip by Date Period  |")
        print(f"{Fore.LIGHTBLUE_EX}| 2 | View Payment History         |")
        print(f"{Fore.LIGHTBLUE_EX}====================================")
        print(f"{Fore.LIGHTBLUE_EX}| 3 | Update Personal Information  |")
        print(f"{Fore.LIGHTBLUE_EX}| 4 | Change Password              |")
        print(f"{Fore.LIGHTBLUE_EX}====================================")
        print(f"{Fore.LIGHTBLUE_EX}| 5 | Request Leave                |")
        print(f"{Fore.LIGHTBLUE_EX}| 6 | View Leave Balance           |")
        print(f"{Fore.LIGHTBLUE_EX}| 7 | View My Leave Request        |")
        print(f"{Fore.LIGHTBLUE_EX}====================================")
        print(f"{Fore.LIGHTBLUE_EX}| 0 | Logout / Exit                |")
        print(f"{Fore.LIGHTBLUE_EX}====================================")

        choice = input(f"{Fore.LIGHTMAGENTA_EX}Please select an option: ").strip()

        if choice == '1':
            ViewPayslip()
        elif choice == '2':
            ViewPaymentHistory()
        elif choice == '3':
            UpdatePersonalInfo()
        elif choice == '4':
            ChangePassword()
        elif choice == '5':
            RequestLeave()
        elif choice == '6':
            ViewLeaveBalance()
        elif choice == '7':
            ViewMyLeaveRequests()
        elif choice == '0':
            print(f"{Fore.GREEN}Logging out...")
            break
        else:
            print(f"{Fore.RED}Invalid option!")
        input("Press Enter to continue...")

if __name__ == '__main__':
    print(f"{Fore.LIGHTGREEN_EX}Welcome to Staff Payroll System")
    if StaffLogin():
        StaffPortalMenu()
