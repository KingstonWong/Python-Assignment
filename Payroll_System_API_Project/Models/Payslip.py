class Payslip():
    def __init__(self, request_id, employee_id, start_date, end_date, gross_pay, deductions, benefit, net_pay, pay):
        self.request_id = request_id
        self.employee_id = employee_id
        self.start_date = start_date
        self.end_date = end_date
        self.gross_pay = gross_pay
        self.deductions = deductions
        self.benefit = benefit
        self.net_pay = net_pay
        self.pay = pay