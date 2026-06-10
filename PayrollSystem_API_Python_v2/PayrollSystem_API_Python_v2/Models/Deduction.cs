using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace PayrollSystem_API_Python_v2.Models
{
    public class Deduction
    {
        [Key]
        public int deduction_id { get; set; }
        public int employee_id { get; set; }
        [JsonIgnore]
        [ForeignKey(nameof(employee_id))]
        public Employee? Employee { get; set; }
        public string deduction_type { get; set; }
        public decimal deduction_amount { get; set; }
    }
}
