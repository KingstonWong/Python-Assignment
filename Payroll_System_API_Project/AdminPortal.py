import urllib3
import json
import requests
from prettytable import PrettyTable #Console Table
import colorama
from colorama import Fore, Back, Style

from Controller import EmployeeController
from Controller import CalculatePayrollController
from Controller import GeneratePayrollReportController
from Controller import GeneratePayrollReportCompanyController
from Controller import BenefitController
from Controller import DeductionController
from Controller import LeaveController

from AI.PayrollAI import ask_ai_payroll
from AI.PayrollAIExecutor import execute_sql
from AI.HRPolicyAI import ask_hr_policy

colorama.init(autoreset=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

url = 'https://localhost:7215/'
mytable = PrettyTable()

def api_Get_Request(url):
    data = requests.get(url).text
    data = json.loads(data)
    return data

def Payroll_System_Menu():
    print(f'{Fore.LIGHTBLUE_EX}{Back.LIGHTBLACK_EX}{Style.BRIGHT}================= Admin Payroll System =================')
    print(f'{Fore.LIGHTBLUE_EX}| 1 | Manage Employee CRUD                             |')
    print(f'{Fore.LIGHTBLUE_EX}========================================================')
    print(f'{Fore.LIGHTBLUE_EX}| 2 | Manage Benefits CRUD                             |')
    print(f'{Fore.LIGHTBLUE_EX}| 3 | Manage Deductions CRUD                           |')
    print(f'{Fore.LIGHTBLUE_EX}========================================================')
    print(f'{Fore.LIGHTBLUE_EX}| 4 | Calculate Payroll                                |')
    print(f'{Fore.LIGHTBLUE_EX}| 5 | Generate Payroll Report / Monthly Salary Report  |')
    print(f'{Fore.LIGHTBLUE_EX}| 6 | Generate Company Payroll Report - EPF SOCSO      |')
    print(f'{Fore.LIGHTBLUE_EX}========================================================')
    print(f'{Fore.LIGHTBLUE_EX}| 7 | Employee Leave Management                        |')
    print(f'{Fore.LIGHTBLUE_EX}========================================================')
    print(f'{Fore.LIGHTBLUE_EX}| A | AI Payroll Query (Natural Language)              |')
    print(f'{Fore.LIGHTBLUE_EX}| B | HR Policy Assistant (RAG)                        |')
    print(f'{Fore.LIGHTBLUE_EX}========================================================')
    print(f'{Fore.LIGHTBLUE_EX}| 0 | Exit                                             |')
    print(f'{Fore.LIGHTBLUE_EX}========================================================')

def AdminLogin():
    """Simple hardcoded admin login"""
    HARD_USERNAME = "admin"
    HARD_PASSWORD = "123"  # you can change this

    print(f"{Fore.LIGHTBLUE_EX}========= Admin Login =========")
    username = input("Enter username: ").strip()
    password = input("Enter password: ").strip()

    if username == HARD_USERNAME and password == HARD_PASSWORD:
        print(f"{Fore.GREEN}Login successful! Welcome, {username}.\n")
        return True
    else:
        print(f"{Fore.RED}Invalid username or password.\n")
        return False

def AdminPortal():
    if not AdminLogin():
        return  # exit if login failed

    while True:
        Payroll_System_Menu()
        option = input(f'{Fore.LIGHTMAGENTA_EX}Please Select Your Option: ')

        if option == '1':
            EmployeeController.EmployeeMenu()

        elif option == '2':
            BenefitController.ManualBenefitMenu()

        elif option == '3':
            DeductionController.ManualDeductionMenu()

        elif option == '4':
            CalculatePayrollController.CalculatePayroll()
            input("Please Enter to Continue...")

        elif option == '5':
            GeneratePayrollReportController.GeneratePayrollReport()
            input("Please Enter to Continue...")

        elif option == '6':
            GeneratePayrollReportCompanyController.GeneratePayrollReport_Company()
            input("Please Enter to Continue...")

        elif option == '7':
            LeaveController.EmployeeLeaveMenu()
            input("Please Enter to Continue...")

        elif option.lower() == 'a':
            question = input("Ask Payroll AI: ")
            ai_response = ask_ai_payroll(question)

            if ai_response.get("action") == "SQL":
                sql = ai_response["query"]
                print(f"\nGenerated SQL:\n{sql}\n")
                execute_sql(sql)
            else:
                print("AI could not understand the request.")

            input("Press Enter to continue...")

        elif option == 'b':
            question = input("Ask HR Policy: ")
            answer = ask_hr_policy(question)
            print(f"\nHR Policy Answer:\n{answer}")
            input("\nPress Enter to continue...")

        elif option == '0':
            print(f"{Fore.GREEN}Goodbye! Exiting...")
            break
        else:
            print(f"{Fore.RED}Invalid Option... Please try again!")
            input("Please Enter to Continue...")

