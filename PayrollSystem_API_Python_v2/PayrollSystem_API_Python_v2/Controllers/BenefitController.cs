using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using PayrollSystem_API_Python_v2.Models;

namespace PayrollSystem_API_Python_v2.Controllers
{
    [ApiController]
    [Route("api/benefit")]
    public class BenefitController : Controller
    {
        private readonly AppDbContext _db;

        public BenefitController(AppDbContext db)
        {
            _db = db;
        }

        [HttpGet]
        public async Task<ActionResult<IEnumerable<Benefit>>> GetAllBenefits()
        {
            var benefits = await _db.BenefitTable.ToListAsync();
            return Ok(benefits);
        }

        [HttpGet("{id}")]
        public async Task<ActionResult<Benefit>> GetBenefit(int id)
        {
            var benefit = await _db.BenefitTable.FindAsync(id);

            if (benefit == null)
                return NotFound($"Benefit with ID {id} not found.");

            return Ok(benefit);
        }

        [HttpPost]
        public async Task<ActionResult<Benefit>> CreateBenefit(Benefit benefit)
        {
            _db.BenefitTable.Add(benefit);
            await _db.SaveChangesAsync();

            return CreatedAtAction(
                nameof(GetBenefit),
                new { id = benefit.benefit_id },
                benefit
            );
        }

        [HttpPut("{id}")]
        public async Task<IActionResult> UpdateBenefit(int id, Benefit benefit)
        {
            if (id != benefit.benefit_id)
                return BadRequest("Benefit ID mismatch.");

            var exists = await _db.BenefitTable.AnyAsync(b => b.benefit_id == id);
            if (!exists)
                return NotFound($"Benefit with ID {id} not found.");

            _db.Entry(benefit).State = EntityState.Modified;
            await _db.SaveChangesAsync();

            return NoContent(); // standard REST response
        }

        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteBenefit(int id)
        {
            var benefit = await _db.BenefitTable.FindAsync(id);

            if (benefit == null)
                return NotFound($"Benefit with ID {id} not found.");

            _db.BenefitTable.Remove(benefit);
            await _db.SaveChangesAsync();

            return NoContent();
        }

        [HttpGet("employee/{employeeId}")]
        public async Task<ActionResult<IEnumerable<Benefit>>> GetBenefitsByEmployee(int employeeId)
        {
            var benefits = await _db.BenefitTable
                .Where(b => b.employee_id == employeeId)
                .ToListAsync();

            return Ok(benefits);
        }
    }
}
