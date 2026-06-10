using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using PayrollSystem_API_Python_v2.Models;

namespace PayrollSystem_API_Python_v2.Controllers
{
    [ApiController]
    [Route("api/deduction")]
    public class DeductionController : Controller
    {
        private readonly AppDbContext _db;

        public DeductionController(AppDbContext db)
        {
            _db = db;
        }

        [HttpGet]
        public async Task<ActionResult<IEnumerable<Deduction>>> GetAllDeductions()
        {
            var deductions = await _db.DeductionTable.ToListAsync();
            return Ok(deductions);
        }

        [HttpGet("{id}")]
        public async Task<ActionResult<Deduction>> GetDeduction(int id)
        {
            var deduction = await _db.DeductionTable.FindAsync(id);

            if (deduction == null)
                return NotFound($"Deduction with ID {id} not found.");

            return Ok(deduction);
        }

        [HttpPost]
        public async Task<ActionResult<Deduction>> CreateDeduction(Deduction deduction)
        {
            _db.DeductionTable.Add(deduction);
            await _db.SaveChangesAsync();

            return CreatedAtAction(
                nameof(GetDeduction),
                new { id = deduction.deduction_id },
                deduction
            );
        }

        [HttpPut("{id}")]
        public async Task<IActionResult> UpdateDeduction(int id, Deduction deduction)
        {
            if (id != deduction.deduction_id)
                return BadRequest("Deduction ID mismatch.");

            var exists = await _db.DeductionTable.AnyAsync(d => d.deduction_id == id);
            if (!exists)
                return NotFound($"Deduction with ID {id} not found.");

            _db.Entry(deduction).State = EntityState.Modified;
            await _db.SaveChangesAsync();

            return NoContent(); // standard REST response
        }

        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteDeduction(int id)
        {
            var deduction = await _db.DeductionTable.FindAsync(id);

            if (deduction == null)
                return NotFound($"Deduction with ID {id} not found.");

            _db.DeductionTable.Remove(deduction);
            await _db.SaveChangesAsync();

            return NoContent();
        }

        [HttpGet("employee/{employeeId}")]
        public async Task<ActionResult<IEnumerable<Deduction>>> GetDeductionsByEmployee(int employeeId)
        {
            var deductions = await _db.DeductionTable
                .Where(d => d.employee_id == employeeId)
                .ToListAsync();

            return Ok(deductions);
        }
    }
}
