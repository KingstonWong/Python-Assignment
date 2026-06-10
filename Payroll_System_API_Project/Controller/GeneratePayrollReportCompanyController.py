from openpyxl import Workbook
from openpyxl.styles import Font
from prettytable import PrettyTable
from colorama import Fore
from Controller import CalculatePayrollController
import Payroll_Calculation
from Controller import EmployeeController, GeneratePayrollReportController
import csv


def ExportPayrollToExcel(filename, emp_headers, emp_rows, employer_headers, employer_rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "Payroll Report Company"

    row_cursor = 1

    # ---------- Employee Table ----------
    ws.cell(row=row_cursor, column=1, value="DETAILED PAYROLL REPORT - Employee").font = Font(bold=True)
    row_cursor += 1
    ws.cell(row=row_cursor, column=1, value=f"Period: {start_date} → {end_date}")
    row_cursor += 1

    for col, header in enumerate(emp_headers, start=1):
        ws.cell(row=row_cursor, column=col, value=header).font = Font(bold=True)
    row_cursor += 1

    for row in emp_rows:
        for col, value in enumerate(row, start=1):
            ws.cell(row=row_cursor, column=col, value=value)
        row_cursor += 1

    row_cursor += 2

    # Employer Table
    ws.cell(row=row_cursor, column=1, value="DETAILED PAYROLL REPORT - Employer").font = Font(bold=True)
    row_cursor += 1
    ws.cell(row=row_cursor, column=1, value=f"Period: {start_date} → {end_date}")
    row_cursor += 1

    for col, header in enumerate(employer_headers, start=1):
        ws.cell(row=row_cursor, column=col, value=header).font = Font(bold=True)
    row_cursor += 1

    for row in employer_rows:
        for col, value in enumerate(row, start=1):
            ws.cell(row=row_cursor, column=col, value=value)
        row_cursor += 1

    row_cursor += 2

    # Summary
    ws.cell(row=row_cursor, column=1, value="EMPLOYER CONTRIBUTION SUMMARY").font = Font(bold=True)
    row_cursor += 1

    summary = [
        ("Total EPF (Employer)", total_epf_employer),
        ("Total SOCSO (Employer)", total_socso_employer),
        ("Total EIS (Employer)", total_eis_employer),
        ("Total Company Cost", total_company_cost)
    ]

    for label, value in summary:
        ws.cell(row=row_cursor, column=1, value=label)
        ws.cell(row=row_cursor, column=2, value=value)
        row_cursor += 1

    wb.save(filename)

def ExportPayrollToCSV(filename, emp_headers, emp_rows, employer_headers, employer_rows):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow(["DETAILED PAYROLL REPORT - Employee"])
        writer.writerow([f"Period: {start_date} → {end_date}"])
        writer.writerow(emp_headers)
        writer.writerows(emp_rows)

        writer.writerow([])

        writer.writerow(["DETAILED PAYROLL REPORT - Employer"])
        writer.writerow([f"Period: {start_date} → {end_date}"])
        writer.writerow(employer_headers)
        writer.writerows(employer_rows)

        writer.writerow([])

        writer.writerow(["EMPLOYER CONTRIBUTION SUMMARY"])
        writer.writerow(["Total EPF (Employer)", total_epf_employer])
        writer.writerow(["Total SOCSO (Employer)", total_socso_employer])
        writer.writerow(["Total EIS (Employer)", total_eis_employer])
        writer.writerow(["Total Company Cost", total_company_cost])

def GeneratePayrollReport_Company():
    global start_date, end_date
    global total_epf_employer, total_socso_employer, total_eis_employer, total_company_cost

    start_date, end_date = CalculatePayrollController.get_valid_date_range()
    if not start_date:
        return

    start_date = str(start_date)
    end_date = str(end_date)

    payslips = GeneratePayrollReportController.GetPayslipsByPeriod(start_date, end_date)
    if not payslips:
        print(f"{Fore.YELLOW}No payroll data found.")
        return

    employees = EmployeeController.GetEmployees()
    employee_dict = {e["employee_id"]: e for e in employees}

    emp_table = PrettyTable()
    emp_table.field_names = ["Employee ID", "Name", "Gross Pay", "EPF", "SOCSO", "EIS", "Net Pay"]
    emp_rows = []

    employer_table = PrettyTable()
    employer_table.field_names = emp_table.field_names
    employer_rows = []

    total_epf_employer = 0
    total_socso_employer = 0
    total_eis_employer = 0
    total_company_cost = 0

    for p in payslips:
        emp = employee_dict.get(p["employee_id"])
        if not emp:
            continue

        payroll = Payroll_Calculation.calculate_payroll(p["gross_pay"], 0)

        emp_table.add_row([
            emp["employee_id"],
            f"{emp['first_name']} {emp['last_name']}",
            f"RM {payroll['gross_pay']:.2f}",
            f"RM {payroll['epf_employee']:.2f}",
            f"RM {payroll['socso_employee']:.2f}",
            f"RM {payroll['eis_employee']:.2f}",
            f"RM {payroll['net_pay']:.2f}"
        ])

        emp_rows.append([
            emp["employee_id"],
            f"{emp['first_name']} {emp['last_name']}",
            payroll["gross_pay"],
            payroll["epf_employee"],
            payroll["socso_employee"],
            payroll["eis_employee"],
            payroll["net_pay"]
        ])

        employer_table.add_row([
            emp["employee_id"],
            f"{emp['first_name']} {emp['last_name']}",
            f"RM {payroll['gross_pay']:.2f}",
            f"RM {payroll['epf_employer']:.2f}",
            f"RM {payroll['socso_employer']:.2f}",
            f"RM {payroll['eis_employer']:.2f}",
            f"RM {payroll['net_pay']:.2f}"
        ])

        employer_rows.append([
            emp["employee_id"],
            f"{emp['first_name']} {emp['last_name']}",
            payroll["gross_pay"],
            payroll["epf_employer"],
            payroll["socso_employer"],
            payroll["eis_employer"],
            payroll["net_pay"]
        ])

        total_epf_employer += payroll["epf_employer"]
        total_socso_employer += payroll["socso_employer"]
        total_eis_employer += payroll["eis_employer"]
        total_company_cost += payroll["total_company_cost"]

    print("\nDETAILED PAYROLL REPORT - Employee")
    print(emp_table)

    print("\nDETAILED PAYROLL REPORT - Employer")
    print(employer_table)

    print("\nEMPLOYER CONTRIBUTION SUMMARY")
    print(f"Total EPF (Employer)   : RM {total_epf_employer:.2f}")
    print(f"Total SOCSO (Employer) : RM {total_socso_employer:.2f}")
    print(f"Total EIS (Employer)   : RM {total_eis_employer:.2f}")
    print(f"Total Company Cost     : RM {total_company_cost:.2f}")

    # =========================
    # EXPORT MENU
    # =========================
    print("\nExport Options:")
    print("1. CSV (.csv)")
    print("2. Excel (.xlsx)")
    print("3. Both CSV & Excel")
    print("4. Cancel")

    choice = input("Select export option (1-4): ").strip()

    if choice == "1":
        ExportPayrollToCSV(
            f"Payroll_Report_Company_{start_date}_to_{end_date}.csv",
            emp_table.field_names, emp_rows,
            employer_table.field_names, employer_rows
        )
        print(f"{Fore.GREEN}CSV exported successfully.")

    elif choice == "2":
        ExportPayrollToExcel(
            f"Payroll_Report_Company_{start_date}_to_{end_date}.xlsx",
            emp_table.field_names, emp_rows,
            employer_table.field_names, employer_rows
        )
        print(f"{Fore.GREEN}Excel exported successfully.")

    elif choice == "3":
        ExportPayrollToCSV(
            f"Payroll_Report_Company_{start_date}_to_{end_date}.csv",
            emp_table.field_names, emp_rows,
            employer_table.field_names, employer_rows
        )
        ExportPayrollToExcel(
            f"Payroll_Report_Company_{start_date}_to_{end_date}.xlsx",
            emp_table.field_names, emp_rows,
            employer_table.field_names, employer_rows
        )
        print(f"{Fore.GREEN}CSV & Excel exported successfully.")

    else:
        print("Export cancelled.")
