using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using PayrollSystem_API_Python_v2.DTO;
using PayrollSystem_API_Python_v2.Helpers;
using PayrollSystem_API_Python_v2.Models;
using System.Security.Cryptography;
using System.Text;

namespace PayrollSystem_API_Python_v2.Controllers
{
    [ApiController]
    [Route("api/employee")]
    public class EmployeeController : Controller
    {
        private readonly AppDbContext _db;

        public EmployeeController(AppDbContext db)
        {
            _db = db;
        }

        // Helper to hash password
        private string HashPassword(string password)
        {
            using (var sha256 = SHA256.Create())
            {
                var bytes = sha256.ComputeHash(Encoding.UTF8.GetBytes(password));
                return Convert.ToBase64String(bytes);
            }
        }

        [HttpGet]
        public async Task<ActionResult<IEnumerable<Employee>>> GetAllEmployees()
        {
            var employees = await _db.EmployeeTable.ToListAsync();
            return Ok(employees);
        }

        [HttpGet("{id}")]
        public async Task<ActionResult<Employee>> GetEmployee(int id)
        {
            var employee = await _db.EmployeeTable.FindAsync(id);
            if (employee == null)
                return NotFound($"Employee with ID {id} not found.");

            return Ok(employee);
        }

        [HttpPost]
        public async Task<ActionResult<Employee>> CreateEmployee(Employee employee)
        {
            string passwordToHash;

            if (string.IsNullOrWhiteSpace(employee.password_hash))
            {
                passwordToHash = "Welcome123"; 
            }
            else
            {
                passwordToHash = employee.password_hash; 
            }

            // Always hash before saving
            employee.password_hash = HashPassword(passwordToHash);

            _db.EmployeeTable.Add(employee);
            await _db.SaveChangesAsync();

            return CreatedAtAction(
                nameof(GetEmployee),
                new { id = employee.employee_id },
                employee
            );
        }


        [HttpPut("{id}")]
        public async Task<IActionResult> UpdateEmployee(int id, Employee updatedEmployee)
        {
            if (id != updatedEmployee.employee_id)
                return BadRequest("Employee ID mismatch.");

            var employee = await _db.EmployeeTable.FindAsync(id);
            if (employee == null)
                return NotFound($"Employee with ID {id} not found.");

            // Update fields (do NOT change password unless explicitly)
            employee.first_name = updatedEmployee.first_name;
            employee.last_name = updatedEmployee.last_name;
            employee.address = updatedEmployee.address;
            employee.city = updatedEmployee.city;
            employee.state = updatedEmployee.state;
            employee.zipcode = updatedEmployee.zipcode;
            employee.phone_number = updatedEmployee.phone_number;
            employee.email = updatedEmployee.email;
            employee.job_title = updatedEmployee.job_title;
            employee.bank_accountno = updatedEmployee.bank_accountno;
            employee.hire_date = updatedEmployee.hire_date;
            employee.salary = updatedEmployee.salary;

            await _db.SaveChangesAsync();
            return NoContent();
        }

        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteEmployee(int id)
        {
            var employee = await _db.EmployeeTable.FindAsync(id);
            if (employee == null)
                return NotFound($"Employee with ID {id} not found.");

            _db.EmployeeTable.Remove(employee);
            await _db.SaveChangesAsync();

            return NoContent();
        }

        [HttpPut("UpdatePersonalInfo/{id}")]
        public async Task<IActionResult> UpdatePersonalInfo(int id, [FromBody] UpdatePersonalInfoDTO updated)
        {
            var employee = await _db.EmployeeTable.FindAsync(id);
            if (employee == null) return NotFound();

            employee.address = updated.Address;
            employee.city = updated.City;
            employee.state = updated.State;
            employee.zipcode = updated.Zipcode;
            employee.phone_number = updated.Phone_Number;
            employee.bank_accountno = updated.Bank_AccountNo;
            employee.email = updated.Email;

            await _db.SaveChangesAsync();
            return NoContent();
        }

        [HttpPost("ChangePassword")]
        public async Task<IActionResult> ChangePassword([FromHeader] string token, [FromBody] ChangePasswordRequest request)
        {
            var employeeId = SimpleSessionStore.GetEmployeeId(token);
            if (employeeId == null)
                return Unauthorized("Invalid or expired token.");

            var employee = await _db.EmployeeTable.FindAsync(employeeId.Value);
            if (employee == null)
                return NotFound("Employee not found.");

            if (!PasswordHelper.VerifyPassword(request.CurrentPassword, employee.password_hash))
                return BadRequest("Current password is incorrect.");

            employee.password_hash = PasswordHelper.HashPassword(request.NewPassword);
            await _db.SaveChangesAsync();

            return Ok("Password changed successfully.");
        }

        [HttpPost("Login")]
        public async Task<IActionResult> Login([FromBody] DTO.LoginRequest request)
        {
            var employee = await _db.EmployeeTable.FirstOrDefaultAsync(e => e.email == request.Email);
            if (employee == null)
                return NotFound("Employee not found.");

            if (employee.password_hash != HashPassword(request.Password))
                return BadRequest("Incorrect password.");

            // Generate a temporary token
            string token = SimpleSessionStore.AddSession(employee.employee_id);

            return Ok(new
            {
                Message = "Login successful",
                EmployeeId = employee.employee_id,
                Name = employee.first_name + " " + employee.last_name,
                Token = token
            });
        }

        // Reset password to default
        [HttpPost("{id}/reset-password")]
        public async Task<IActionResult> ResetPassword(int id)
        {
            var employee = await _db.EmployeeTable.FindAsync(id);
            if (employee == null)
                return NotFound($"Employee with ID {id} not found.");

            string defaultPassword = "Welcome123"; // default password
            employee.password_hash = HashPassword(defaultPassword);

            await _db.SaveChangesAsync();
            return Ok("Password has been reset to default: " + defaultPassword);
        }
    }
}
