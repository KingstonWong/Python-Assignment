import urllib3
import json
import requests
from prettytable import PrettyTable
import colorama
from colorama import Fore, Back, Style

from AdminPortal import AdminPortal
import StaffPortal

colorama.init(autoreset=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

url = 'https://localhost:7215/'  # API base URL
mytable = PrettyTable()

# Staff session variables
staff_token = None
staff_id = None
staff_name = None

def MainMenu():
    while True:
        print(f"{Fore.LIGHTBLUE_EX}{Back.LIGHTBLACK_EX}======= Payroll System =======")
        print(f"{Fore.LIGHTBLUE_EX}| 1 | Admin Login / Portal   |")
        print(f"{Fore.LIGHTBLUE_EX}| 2 | Staff Login / Portal   |")
        print(f"{Fore.LIGHTBLUE_EX}| 0 | Exit                   |")
        print(f"{Fore.LIGHTBLUE_EX}==============================")

        choice = input(f"{Fore.LIGHTMAGENTA_EX}Select role: ").strip()

        if choice == '1':
            # Admin portal does not require login for now
            AdminPortal()
        elif choice == '2':
            if StaffPortal.StaffLogin():
                StaffPortal.StaffPortalMenu()
        elif choice == '0':
            print(f"{Fore.GREEN}Exiting Payroll System...")
            break
        else:
            print(f"{Fore.RED}Invalid option!")
        input("Press Enter to continue...")

if __name__ == '__main__':
    print(f"{Fore.LIGHTGREEN_EX}Welcome to Payroll System")
    MainMenu()
