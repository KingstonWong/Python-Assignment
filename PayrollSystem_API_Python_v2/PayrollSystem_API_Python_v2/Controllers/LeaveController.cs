using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using PayrollSystem_API_Python_v2.Models;

namespace PayrollSystem_API_Python_v2.Controllers
{
    [ApiController]
    [Route("api/leave")]
    public class LeaveController : Controller
    {
        private readonly AppDbContext _db;

        public LeaveController(AppDbContext db)
        {
            _db = db;
        }

        [HttpGet]
        public async Task<ActionResult<IEnumerable<LeaveRequest>>> GetAllLeaves()
        {
            var leaves = await _db.LeaveRequestTable
                .OrderByDescending(l => l.start_date)
                .ToListAsync();
            return Ok(leaves);
        }

        [HttpGet("{id}")]
        public async Task<ActionResult<LeaveRequest>> GetLeave(int id)
        {
            var leave = await _db.LeaveRequestTable.FindAsync(id);
            if (leave == null)
                return NotFound($"Leave request with ID {id} not found.");

            return Ok(leave);
        }

        [HttpGet("employee/{employeeId}")]
        public async Task<ActionResult<IEnumerable<LeaveRequest>>> GetLeavesByEmployee(int employeeId)
        {
            var leaves = await _db.LeaveRequestTable
                .Where(l => l.employee_id == employeeId)
                .OrderByDescending(l => l.start_date)
                .ToListAsync();

            return Ok(leaves);
        }

        [HttpGet("employee/{employeeId}/balance")]
        public async Task<ActionResult> GetLeaveBalance(int employeeId)
        {
            int currentYear = DateTime.Now.Year;

            var balance = await _db.LeaveBalanceTable
                .FirstOrDefaultAsync(b => b.employee_id == employeeId && b.year == currentYear);

            if (balance == null)
            {
                balance = new LeaveBalance
                {
                    employee_id = employeeId,
                    year = currentYear,
                    annual_leave = 12,
                    used_leave = 0
                };
                _db.LeaveBalanceTable.Add(balance);
                await _db.SaveChangesAsync();
            }

            // Return remaining_leave as a computed property
            return Ok(new
            {
                balance.annual_leave,
                balance.used_leave,
                remaining_leave = balance.annual_leave - balance.used_leave
            });
        }

        [HttpPost]
        public async Task<ActionResult<LeaveRequest>> CreateLeaveRequest(LeaveRequest request)
        {
            DateOnly today = DateOnly.FromDateTime(DateTime.Today);

            if (request.start_date > request.end_date)
                return BadRequest("End date cannot be before start date.");

            // ANNUAL LEAVE RULES
            if (request.leave_type?.ToLower() == "annual")
            {
                if (request.start_date < today)
                    return BadRequest("Annual leave cannot be applied for past dates.");

                if (request.start_date.Year != request.end_date.Year)
                    return BadRequest("Annual leave must be taken within the same year.");

                if (request.start_date.Year != DateTime.Now.Year)
                    return BadRequest($"Annual leave can only be taken in {DateTime.Now.Year}.");
            }

            // SICK LEAVE RULES
            if (request.leave_type?.ToLower() == "sick")
            {
                if (request.start_date < today)
                    return BadRequest("Sick leave cannot be applied for past dates.");
                // Crossing years is allowed
            }

            request.status ??= "Pending";

            _db.LeaveRequestTable.Add(request);
            await _db.SaveChangesAsync();

            return CreatedAtAction(nameof(GetLeave), new { id = request.leave_id }, request);
        }

        [HttpPut("{id}")]
        public async Task<IActionResult> UpdateLeaveRequest(int id, LeaveRequest updatedRequest)
        {
            if (id != updatedRequest.leave_id)
                return BadRequest("Leave ID mismatch.");

            var leave = await _db.LeaveRequestTable.FindAsync(id);
            if (leave == null)
                return NotFound($"Leave request with ID {id} not found.");

            // Only allow updating certain fields if still pending
            if (leave.status != "Pending")
                return BadRequest("Only pending leave requests can be updated.");

            leave.leave_type = updatedRequest.leave_type;
            leave.start_date = updatedRequest.start_date;
            leave.end_date = updatedRequest.end_date;
            leave.reason = updatedRequest.reason;

            await _db.SaveChangesAsync();
            return NoContent();
        }

        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteLeave(int id)
        {
            var leave = await _db.LeaveRequestTable.FindAsync(id);
            if (leave == null)
                return NotFound($"Leave request with ID {id} not found.");

            _db.LeaveRequestTable.Remove(leave);
            await _db.SaveChangesAsync();

            return NoContent();
        }

        [HttpPost("{id}/approve")]
        public async Task<IActionResult> ApproveLeave(int id)
        {
            var leave = await _db.LeaveRequestTable.FindAsync(id);
            if (leave == null)
                return NotFound($"Leave request with ID {id} not found.");

            if (leave.status != "Pending")
                return BadRequest("Only pending leave requests can be approved.");

            int currentYear = DateTime.Now.Year;
            var balance = await _db.LeaveBalanceTable
                .FirstOrDefaultAsync(b => b.employee_id == leave.employee_id && b.year == currentYear);

            // Auto-create balance if missing
            if (balance == null)
            {
                balance = new LeaveBalance
                {
                    employee_id = leave.employee_id,
                    year = currentYear,
                    annual_leave = 12,
                    used_leave = 0
                };
                _db.LeaveBalanceTable.Add(balance);
                await _db.SaveChangesAsync();
            }

            int requestedDays = leave.end_date.DayNumber - leave.start_date.DayNumber + 1;
            int remaining = balance.annual_leave - balance.used_leave;

            if (requestedDays > remaining)
            {
                leave.status = "Rejected";
                await _db.SaveChangesAsync();
                return BadRequest("Rejected: Not enough leave balance.");
            }

            leave.total_days = requestedDays;
            leave.status = "Approved";
            balance.used_leave += requestedDays;

            await _db.SaveChangesAsync();
            return Ok("Leave approved successfully.");
        }

        [HttpPost("{id}/reject")]
        public async Task<IActionResult> RejectLeave(int id)
        {
            var leave = await _db.LeaveRequestTable.FindAsync(id);
            if (leave == null)
                return NotFound($"Leave request with ID {id} not found.");

            leave.status = "Rejected";
            await _db.SaveChangesAsync();
            return Ok("Leave rejected successfully.");
        }

        [HttpGet("pending")]
        public async Task<ActionResult<IEnumerable<LeaveRequest>>> GetPendingLeaves()
        {
            var pendingLeaves = await _db.LeaveRequestTable
                .Where(l => l.status == "Pending")
                .OrderBy(l => l.start_date)
                .ToListAsync();

            return Ok(pendingLeaves);
        }
    }
}
