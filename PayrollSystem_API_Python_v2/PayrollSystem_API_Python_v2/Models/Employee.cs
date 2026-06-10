using System.ComponentModel.DataAnnotations;

namespace PayrollSystem_API_Python_v2.Models
{
    public class Employee
    {
        [Key]
        public int employee_id { get; set; }
        public string first_name { get; set; }
        public string last_name { get; set; }
        public string address { get; set; }
        public string city { get; set; }
        public string state { get; set; }
        public string zipcode { get; set; }
        public string phone_number { get; set; }
        public string email { get; set; }
        public DateOnly hire_date { get; set; }
        public string job_title { get; set; }
        public decimal salary { get; set; }
        public string bank_accountno { get; set; }

        // New property
        public string password_hash { get; set; }  // store hashed password

        // Navigation collections 
        public ICollection<Benefit> Benefits { get; set; } 
        public ICollection<Deduction> Deductions { get; set; } 
        public ICollection<Payslip> Payslips { get; set; } 
        public ICollection<LeaveRequest> LeaveRequests { get; set; }
        public ICollection<LeaveBalance> LeaveBalances { get; set; }
    }
}
