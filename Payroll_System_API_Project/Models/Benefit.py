class Benefit():
    def __init__(self, benefit_id, employee_id, benefit_type, benefit_amount):
        self.benefit_id = benefit_id
        self.employee_id = employee_id
        self.benefit_type = benefit_type
        self.benefit_amount = benefit_amount

class CalculatePayrollController:
    def AddBenefit(self, employee_id, benefit_type, benefit_amount):
        self.employee_id = employee_id
        self.benefit_type = benefit_type
        self.benefit_amount = benefit_amount
