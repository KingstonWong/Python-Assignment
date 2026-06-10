import csv
from prettytable import PrettyTable
import requests
import urllib3
from colorama import Fore
from Controller import EmployeeController
from Payroll_Calculation import calculate_payroll
from Controller import CalculatePayrollController
from tqdm import tqdm
from datetime import datetime
import time
from openpyxl import Workbook
from openpyxl.styles import Font

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
url = 'https://localhost:7215/'



def GetPayslipsByPeriod(start_date, end_date):
    response = requests.get(url + "api/payslip/", verify=False)
    if response.status_code != 200:
        print(f"{Fore.RED}Failed to fetch payslips")
        return []

    payslips = response.json()

    start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

    return [
        p for p in payslips
        if start_date <= datetime.strptime(p["start_date"], "%Y-%m-%d").date() <= end_date
    ]

def GetDeductionsByEmployee(employee_id):
    response = requests.get(url + f"api/deduction/employee/{employee_id}", verify=False)
    return response.json() if response.status_code == 200 else []

def GetBenefitsByEmployee(employee_id):
    response = requests.get(url + f"api/benefit/employee/{employee_id}", verify=False)
    return response.json() if response.status_code == 200 else []

def ExportToCSV(filename, headers, rows):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in tqdm(rows, desc="Writing CSV", unit="row"):
            writer.writerow(row)
            time.sleep(0.03)

def ExportToExcel(filename, rows, start_date, end_date):
    wb = Workbook()
    ws = wb.active
    ws.title = "Payroll Report"

    # Title
    ws["A1"] = "DETAILED PAYROLL REPORT"
    ws["A1"].font = Font(bold=True)
    ws["A2"] = f"Period: {start_date} → {end_date}"


    # MERGED HEADERS
    ws.merge_cells("A4:A5")
    ws.merge_cells("B4:B5")
    ws.merge_cells("C4:C5")
    ws.merge_cells("D4:F4")  # Standard Deductions
    ws.merge_cells("G4:G5")  # Other Deduction
    ws.merge_cells("H4:I4")  # Benefits (Bonus + OT)
    ws.merge_cells("J4:J5")  # Other Benefits
    ws.merge_cells("K4:K5")  # Net Pay

    ws["A4"] = "Employee ID"
    ws["B4"] = "Name"
    ws["C4"] = "Gross Pay"
    ws["D4"] = "Standard Deductions"
    ws["G4"] = "Other Deduction"
    ws["H4"] = "Benefits"
    ws["J4"] = "Other Benefit"
    ws["K4"] = "Net Pay"

    for cell in ["A4","B4","C4","D4","G4","H4","J4","K4"]:
        ws[cell].font = Font(bold=True)

    # Subheaders row 5
    sub_headers = ["","","","EPF","SOCSO","EIS","","Bonus","OT","",""]
    for col, header in enumerate(sub_headers, start=1):
        if header:
            ws.cell(row=5, column=col, value=header).font = Font(bold=True)


    # DATA ROWS
    row_cursor = 6
    for row in rows:
        for col, value in enumerate(row, start=1):
            ws.cell(row=row_cursor, column=col, value=value)
        row_cursor += 1

    wb.save(filename)

def GeneratePayrollReport():
    start_date, end_date = CalculatePayrollController.get_valid_date_range()
    if not start_date:
        return

    start_date = str(start_date)
    end_date = str(end_date)

    payslips = GetPayslipsByPeriod(start_date, end_date)
    if not payslips:
        print(f"{Fore.YELLOW}No payroll data found for this period.")
        return

    employees = EmployeeController.GetEmployees()
    employee_dict = {e["employee_id"]: e for e in employees}

    table_field_names = [
        "Employee ID", "Name", "Gross Pay",
        "EPF", "SOCSO", "EIS",
        "Other Deduction", "Bonus", "OT",
        "Other Benefit", "Net Pay"
    ]

    table = PrettyTable()
    table.field_names = table_field_names
    export_rows = []

    for p in payslips:
        emp_id = p["employee_id"]
        employee = employee_dict.get(emp_id)
        if not employee:
            continue

        name = f"{employee['first_name']} {employee['last_name']}"
        gross_pay = p["gross_pay"]

        # Standard statutory calculation
        payroll = calculate_payroll(gross_pay, 0)
        epf = payroll["epf_employee"]
        socso = payroll["socso_employee"]
        eis = payroll["eis_employee"]

        # Fetch all benefits/deductions
        benefits = GetBenefitsByEmployee(emp_id)
        deductions = GetDeductionsByEmployee(emp_id)

        # Standard Benefits
        bonus = sum(b["benefit_amount"] for b in benefits if b["benefit_type"].lower() == "bonus")
        ot = sum(b["benefit_amount"] for b in benefits if b["benefit_type"].lower() == "ot")

        # Other Benefits
        other_benefits_list = [
            f"{b['benefit_type']}: RM {b['benefit_amount']:.2f}"
            for b in benefits if b["benefit_type"].lower() not in ["bonus","ot"]
        ]
        other_benefits_total = sum(b["benefit_amount"] for b in benefits if b["benefit_type"].lower() not in ["bonus","ot"])

        # Other Deductions
        other_deductions_list = [
            f"{d['deduction_type']}: RM {d['deduction_amount']:.2f}"
            for d in deductions if d["deduction_type"] not in ["EPF","SOCSO","EIS"]
        ]
        other_deductions_total = sum(d["deduction_amount"] for d in deductions if d["deduction_type"] not in ["EPF","SOCSO","EIS"])

        # Net Pay
        net_pay = gross_pay - (epf + socso + eis + other_deductions_total) + bonus + ot + other_benefits_total

        row = [
            emp_id,
            name,
            f"RM {gross_pay:.2f}",
            f"RM {epf:.2f}",
            f"RM {socso:.2f}",
            f"RM {eis:.2f}",
            ", ".join(other_deductions_list) if other_deductions_list else "None",
            f"RM {bonus:.2f}",
            f"RM {ot:.2f}",
            ", ".join(other_benefits_list) if other_benefits_list else "None",
            f"RM {net_pay:.2f}"
        ]

        table.add_row(row)
        export_rows.append([
            emp_id, name, gross_pay, epf, socso, eis,
            ", ".join(other_deductions_list) if other_deductions_list else "None",
            bonus, ot,
            ", ".join(other_benefits_list) if other_benefits_list else "None",
            net_pay
        ])

    print("\nDETAILED PAYROLL REPORT")
    print(f"Period: {start_date} → {end_date}")
    print(table)

    # EXPORT MENU
    print("\nExport Options:")
    print("1. CSV (.csv)")
    print("2. Excel (.xlsx)")
    print("3. Both CSV & Excel")
    print("4. Cancel")

    choice = input("Select option (1-4): ").strip()

    if choice == "1":
        ExportToCSV(f"Detailed_Payroll_Report_{start_date}_to_{end_date}.csv",
                    table_field_names, export_rows)
        print(f"{Fore.GREEN}CSV export completed.")

    elif choice == "2":
        ExportToExcel(f"Detailed_Payroll_Report_{start_date}_to_{end_date}.xlsx",
                      export_rows, start_date, end_date)
        print(f"{Fore.GREEN}Excel export completed.")

    elif choice == "3":
        ExportToCSV(f"Detailed_Payroll_Report_{start_date}_to_{end_date}.csv",
                    table_field_names, export_rows)
        ExportToExcel(f"Detailed_Payroll_Report_{start_date}_to_{end_date}.xlsx",
                      export_rows, start_date, end_date)
        print(f"{Fore.GREEN}CSV & Excel export completed.")

    else:
        print("Export cancelled.")
