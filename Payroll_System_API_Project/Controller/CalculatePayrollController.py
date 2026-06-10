from datetime import datetime
from prettytable import PrettyTable
from Payroll_Calculation import calculate_payroll
from Controller import EmployeeController
import requests
import urllib3
from colorama import Fore
import calendar

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
url = 'https://localhost:7215/'

def GetBenefitsByEmployee(employee_id):
    response = requests.get(url + f"api/benefit/employee/{employee_id}", verify=False)
    return response.json() if response.status_code == 200 else []

def GetDeductionsByEmployee(employee_id):
    response = requests.get(url + f"api/deduction/employee/{employee_id}", verify=False)
    return response.json() if response.status_code == 200 else []

def PayslipExists(employee_id, start_date, end_date):
    response = requests.get(url + "api/payslip", verify=False)
    if response.status_code != 200:
        return False

    for p in response.json():
        if p["employee_id"] != employee_id:
            continue

        existing_start = datetime.strptime(p["start_date"], "%Y-%m-%d").date()
        existing_end = datetime.strptime(p["end_date"], "%Y-%m-%d").date()

        # OVERLAP CHECK
        if existing_start <= end_date and existing_end >= start_date:
            return True

    return False

# Prorated Salary Function
def calculate_prorated_salary(monthly_salary, hire_date, start_date, end_date):
    if hire_date > end_date:
        return 0, 0

    days_in_month = calendar.monthrange(start_date.year, start_date.month)[1]
    payable_start = max(hire_date, start_date)
    payable_days = (end_date - payable_start).days + 1

    daily_rate = monthly_salary / days_in_month
    return round(daily_rate * payable_days, 2), payable_days

# Correct date format → YYYY-MM-DD
# End date cannot be earlier than start date
def get_valid_date_range():
    start_input = input("Enter Start Date (YYYY-MM-DD): ").strip()
    end_input = input("Enter End Date (YYYY-MM-DD): ").strip()

    try:
        start_date = datetime.strptime(start_input, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_input, "%Y-%m-%d").date()
    except ValueError:
        print(f"{Fore.RED} Invalid date format. Please use YYYY-MM-DD.")
        return None, None

    if end_date < start_date:
        print(f"{Fore.RED} End date cannot be earlier than start date.")
        return None, None

    return start_date, end_date


def CalculatePayroll():
    start_date, end_date = get_valid_date_range()
    if not start_date:
        return

    employees = EmployeeController.GetEmployees()
    if not employees:
        print(f"{Fore.RED}No employees found.")
        return

    table = PrettyTable()
    table.field_names = [
        "Employee ID", "Name", "Payable Days",
        "Gross Pay", "Standard Deductions",
        "Manual Deductions", "Net Pay", "Benefits"
    ]

    payroll_results = []

    for employee in employees:
        employee_id = employee["employee_id"]
        hire_date = datetime.strptime(employee["hire_date"], "%Y-%m-%d").date()

        gross_pay, payable_days = calculate_prorated_salary(
            employee["salary"], hire_date, start_date, end_date
        )

        if gross_pay == 0:
            continue

        if PayslipExists(employee_id, start_date, end_date):
            print(f"{Fore.YELLOW}Payslip already exists for Employee {employee_id}. Skipping...")
            continue

        # Fetch all benefits and deductions for the employee
        benefits = GetBenefitsByEmployee(employee_id)
        deductions = GetDeductionsByEmployee(employee_id)

        # include all manual benefits/deductions regardless of date
        manual_benefits = [b for b in benefits if not b.get("is_standard", False)]
        manual_deductions = [d for d in deductions if not d.get("is_standard", False)]

        total_manual_benefits = sum(b["benefit_amount"] for b in manual_benefits)
        total_manual_deductions = sum(d["deduction_amount"] for d in manual_deductions)

        benefit_types = ", ".join(b["benefit_type"] for b in manual_benefits) or "None"
        deduction_types = ", ".join(d["deduction_type"] for d in manual_deductions) or "None"

        # Standard statutory deductions
        payroll = calculate_payroll(gross_pay, 0)
        standard_deductions = (
            payroll["epf_employee"]
            + payroll["socso_employee"]
            + payroll["eis_employee"]
        )

        net_pay = gross_pay + total_manual_benefits - (standard_deductions + total_manual_deductions)

        table.add_row([
            employee_id,
            f"{employee['first_name']} {employee['last_name']}",
            payable_days,
            f"RM {gross_pay:.2f}",
            f"RM {standard_deductions:.2f}",
            f"RM {total_manual_deductions:.2f}",
            f"RM {net_pay:.2f}",
            benefit_types
        ])

        payroll_results.append({
            "employee_id": employee_id,
            "start_date": str(start_date),
            "end_date": str(end_date),
            "gross_pay": gross_pay,
            "deductions": standard_deductions + total_manual_deductions,
            "benefit": benefit_types,
            "net_pay": net_pay,
            "pay": "Pending"
        })

    print("\nPAYROLL PREVIEW")
    print(f"Period: {start_date} → {end_date}")
    print(table)

    confirm = input("\nConfirm generate payslips? (Y/N): ").strip().upper()
    if confirm != "Y":
        print("Payroll cancelled.")
        return

    # Save payslips to API
    for p in payroll_results:
        requests.post(url + "api/payslip", json=p, verify=False)

    print(f"{Fore.GREEN}Payroll successfully generated.")


