using Microsoft.EntityFrameworkCore;
using PayrollSystem_API_Python_v2.Models;

namespace PayrollSystem_API_Python_v2
{
    public class AppDbContext : DbContext
    {
        public AppDbContext(DbContextOptions option) : base(option)
        {

        }

        public DbSet<Employee> EmployeeTable { get; set; } 
        public DbSet<Deduction> DeductionTable { get; set; } 
        public DbSet<Benefit> BenefitTable { get; set; } 
        public DbSet<Payslip> PayslipTable { get; set; }

        public DbSet<LeaveRequest> LeaveRequestTable { get; set; }
        public DbSet<LeaveBalance> LeaveBalanceTable { get; set; } 
    }
}
