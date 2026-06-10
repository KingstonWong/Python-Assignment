using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using PayrollSystem_API_Python_v2.Models;

namespace PayrollSystem_API_Python_v2.Controllers
{
    [ApiController]
    [Route("api/payslip")]
    public class PayslipController : Controller
    {
        private readonly AppDbContext _db;

        public PayslipController(AppDbContext db)
        {
            _db = db;
        }

        [HttpGet]
        public async Task<ActionResult<IEnumerable<Payslip>>> GetAllPayslips()
        {
            var payslips = await _db.PayslipTable
                .OrderByDescending(p => p.end_date)
                .ToListAsync();
            return Ok(payslips);
        }

        [HttpGet("{id:int}")]
        public async Task<ActionResult<Payslip>> GetPayslip(int id)
        {
            var payslip = await _db.PayslipTable.FindAsync(id);
            if (payslip == null)
                return NotFound($"Payslip with ID {id} not found.");

            return Ok(payslip);
        }

        [HttpGet("employee/{employeeId}")]
        public async Task<ActionResult<IEnumerable<Payslip>>> GetPayslipsByEmployee(int employeeId)
        {
            var payslips = await _db.PayslipTable
                .Where(p => p.employee_id == employeeId)
                .OrderByDescending(p => p.end_date)
                .ToListAsync();

            return Ok(payslips);
        }

        [HttpGet("employee/{employeeId}/period")]
        public async Task<ActionResult<IEnumerable<Payslip>>> GetPayslipsByPeriod(
            int employeeId,
            [FromQuery] DateOnly start,
            [FromQuery] DateOnly end)
        {
            var payslips = await _db.PayslipTable
                .Where(p => p.employee_id == employeeId &&
                            p.start_date >= start &&
                            p.end_date <= end)
                .OrderByDescending(p => p.end_date)
                .ToListAsync();

            return Ok(payslips);
        }

        [HttpPost]
        public async Task<ActionResult<Payslip>> CreatePayslip(Payslip payslip)
        {
            _db.PayslipTable.Add(payslip);
            await _db.SaveChangesAsync();

            return CreatedAtAction(
                nameof(GetPayslip),
                new { id = payslip.request_id },
                payslip
            );
        }

        [HttpPut("{id}")]
        public async Task<IActionResult> UpdatePayslip(int id, Payslip updatedPayslip)
        {
            if (id != updatedPayslip.request_id)
                return BadRequest("Payslip ID mismatch.");

            var exists = await _db.PayslipTable.AnyAsync(p => p.request_id == id);
            if (!exists)
                return NotFound($"Payslip with ID {id} not found.");

            _db.Entry(updatedPayslip).State = EntityState.Modified;
            await _db.SaveChangesAsync();

            return NoContent();
        }

        [HttpDelete("{id}")]
        public async Task<IActionResult> DeletePayslip(int id)
        {
            var payslip = await _db.PayslipTable.FindAsync(id);
            if (payslip == null)
                return NotFound($"Payslip with ID {id} not found.");

            _db.PayslipTable.Remove(payslip);
            await _db.SaveChangesAsync();

            return NoContent();
        }
    }
}
