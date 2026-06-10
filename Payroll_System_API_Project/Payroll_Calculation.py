def calculate_payroll(basic_salary, total_benefits=0):
    # ---------- Gross Pay ----------
    gross_pay = basic_salary + total_benefits

    # ---------- EPF ----------
    EPF_EMPLOYEE_RATE = 0.11
    EPF_EMPLOYER_RATE = 0.12
    epf_employee = gross_pay * EPF_EMPLOYEE_RATE
    epf_employer = gross_pay * EPF_EMPLOYER_RATE

    # ---------- SOCSO & EIS Salary Cap ----------
    socso_base = min(gross_pay, 6000)
    eis_base = min(gross_pay, 6000)

    # ---------- SOCSO ----------
    SOCSO_EMPLOYEE_RATE = 0.005      # 0.5%
    SOCSO_EMPLOYER_RATE = 0.0175     # 1.75%

    socso_employee = socso_base * SOCSO_EMPLOYEE_RATE
    socso_employer = socso_base * SOCSO_EMPLOYER_RATE

    # ---------- EIS ----------
    EIS_EMPLOYEE_RATE = 0.002        # 0.2%
    EIS_EMPLOYER_RATE = 0.002        # 0.2%

    eis_employee = eis_base * EIS_EMPLOYEE_RATE
    eis_employer = eis_base * EIS_EMPLOYER_RATE

    # ---------- Employee Deductions ----------
    total_deduction = epf_employee + socso_employee + eis_employee

    # ---------- Net Pay ----------
    net_pay = gross_pay - total_deduction

    # ---------- Employer Contributions ----------
    total_employer_contribution = epf_employer + socso_employer + eis_employer
    total_company_cost = gross_pay + total_employer_contribution

    return {
        "gross_pay": round(gross_pay, 2),
        "total_deduction": round(total_deduction, 2),
        "net_pay": round(net_pay, 2),
        "epf_employee": round(epf_employee, 2),
        "epf_employer": round(epf_employer, 2),
        "socso_employee": round(socso_employee, 2),
        "socso_employer": round(socso_employer, 2),
        "eis_employee": round(eis_employee, 2),
        "eis_employer": round(eis_employer, 2),
        "total_employer_contribution": round(total_employer_contribution, 2),
        "total_company_cost": round(total_company_cost, 2)
    }
