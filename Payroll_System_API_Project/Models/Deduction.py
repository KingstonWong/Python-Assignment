class Deduction():
    def __init__(self, deduction_id, employee_id, deduction_type, deduction_amount):
        self.deduction_id = deduction_id
        self.employee_id = employee_id
        self.deduction_type = deduction_type
        self.deduction_amount = deduction_amount

class CalculatePayrollController:
    def AddDeduction(self, employee_id, deduction_type, deduction_amount):
        self.employee_id = employee_id
        self.deduction_type = deduction_type
        self.deduction_amount = deduction_amount