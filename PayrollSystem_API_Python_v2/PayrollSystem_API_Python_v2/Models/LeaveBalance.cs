using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace PayrollSystem_API_Python_v2.Models
{
    public class LeaveBalance
    {
        [Key]
        public int balance_id { get; set; }
        public int employee_id { get; set; }
        [JsonIgnore]
        [ForeignKey(nameof(employee_id))]
        public Employee? Employee { get; set; }
        public int year { get; set; }
        public int annual_leave { get; set; }
        public int used_leave { get; set; }
    }
}
