using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace PayrollSystem_API_Python_v2.Models
{
    public class Benefit
    {
        [Key]
        public int benefit_id { get; set; }
        public int employee_id { get; set; }
        [JsonIgnore]
        [ForeignKey(nameof(employee_id))]
        public Employee? Employee { get; set; }
        public string benefit_type { get; set; }
        public decimal benefit_amount { get; set; }
    }
}
