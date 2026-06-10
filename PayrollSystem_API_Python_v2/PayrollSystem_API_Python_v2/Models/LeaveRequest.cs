using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace PayrollSystem_API_Python_v2.Models
{
    public class LeaveRequest
    {
        [Key]
        public int leave_id { get; set; }
        public int employee_id { get; set; }
        [JsonIgnore]
        [ForeignKey(nameof(employee_id))]
        public Employee? Employee { get; set; }
        public string leave_type { get; set; }
        public DateOnly start_date { get; set; }
        public DateOnly end_date { get; set; }
        public int total_days { get; set; }
        public string reason { get; set; }
        public string status { get; set; } = "Pending";
    }
}
