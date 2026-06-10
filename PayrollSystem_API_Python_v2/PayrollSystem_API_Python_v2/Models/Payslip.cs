using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace PayrollSystem_API_Python_v2.Models
{
    public class Payslip
    {
        [Key]
        public int request_id { get; set; }
        public int employee_id { get; set; }
        [JsonIgnore]
        [ForeignKey(nameof(employee_id))]
        public Employee? Employee { get; set; }
        public DateOnly start_date { get; set; }
        public DateOnly end_date { get; set; }
        public decimal gross_pay { get; set; }
        public decimal deductions { get; set; } // Total deductions
        public string benefit { get; set; } //Type of benefit (e.g. Bonus, OT)
        public decimal net_pay { get; set; }
        public string pay { get; set; } // Pending, Paid, Fail
    }
}
