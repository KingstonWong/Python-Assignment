using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace PayrollSystem_API_Python_v2.Migrations
{
    /// <inheritdoc />
    public partial class _01 : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "EmployeeTable",
                columns: table => new
                {
                    employee_id = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    first_name = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    last_name = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    address = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    city = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    state = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    zipcode = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    phone_number = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    email = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    hire_date = table.Column<DateOnly>(type: "date", nullable: false),
                    job_title = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    salary = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
                    bank_accountno = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    password_hash = table.Column<string>(type: "nvarchar(max)", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_EmployeeTable", x => x.employee_id);
                });

            migrationBuilder.CreateTable(
                name: "BenefitTable",
                columns: table => new
                {
                    benefit_id = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    employee_id = table.Column<int>(type: "int", nullable: false),
                    benefit_type = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    benefit_amount = table.Column<decimal>(type: "decimal(18,2)", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_BenefitTable", x => x.benefit_id);
                    table.ForeignKey(
                        name: "FK_BenefitTable_EmployeeTable_employee_id",
                        column: x => x.employee_id,
                        principalTable: "EmployeeTable",
                        principalColumn: "employee_id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.CreateTable(
                name: "DeductionTable",
                columns: table => new
                {
                    deduction_id = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    employee_id = table.Column<int>(type: "int", nullable: false),
                    deduction_type = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    deduction_amount = table.Column<decimal>(type: "decimal(18,2)", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_DeductionTable", x => x.deduction_id);
                    table.ForeignKey(
                        name: "FK_DeductionTable_EmployeeTable_employee_id",
                        column: x => x.employee_id,
                        principalTable: "EmployeeTable",
                        principalColumn: "employee_id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.CreateTable(
                name: "LeaveBalanceTable",
                columns: table => new
                {
                    balance_id = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    employee_id = table.Column<int>(type: "int", nullable: false),
                    year = table.Column<int>(type: "int", nullable: false),
                    annual_leave = table.Column<int>(type: "int", nullable: false),
                    used_leave = table.Column<int>(type: "int", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_LeaveBalanceTable", x => x.balance_id);
                    table.ForeignKey(
                        name: "FK_LeaveBalanceTable_EmployeeTable_employee_id",
                        column: x => x.employee_id,
                        principalTable: "EmployeeTable",
                        principalColumn: "employee_id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.CreateTable(
                name: "LeaveRequestTable",
                columns: table => new
                {
                    leave_id = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    employee_id = table.Column<int>(type: "int", nullable: false),
                    leave_type = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    start_date = table.Column<DateOnly>(type: "date", nullable: false),
                    end_date = table.Column<DateOnly>(type: "date", nullable: false),
                    total_days = table.Column<int>(type: "int", nullable: false),
                    reason = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    status = table.Column<string>(type: "nvarchar(max)", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_LeaveRequestTable", x => x.leave_id);
                    table.ForeignKey(
                        name: "FK_LeaveRequestTable_EmployeeTable_employee_id",
                        column: x => x.employee_id,
                        principalTable: "EmployeeTable",
                        principalColumn: "employee_id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.CreateTable(
                name: "PayslipTable",
                columns: table => new
                {
                    request_id = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    employee_id = table.Column<int>(type: "int", nullable: false),
                    start_date = table.Column<DateOnly>(type: "date", nullable: false),
                    end_date = table.Column<DateOnly>(type: "date", nullable: false),
                    gross_pay = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
                    deductions = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
                    benefit = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    net_pay = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
                    pay = table.Column<string>(type: "nvarchar(max)", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_PayslipTable", x => x.request_id);
                    table.ForeignKey(
                        name: "FK_PayslipTable_EmployeeTable_employee_id",
                        column: x => x.employee_id,
                        principalTable: "EmployeeTable",
                        principalColumn: "employee_id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.CreateIndex(
                name: "IX_BenefitTable_employee_id",
                table: "BenefitTable",
                column: "employee_id");

            migrationBuilder.CreateIndex(
                name: "IX_DeductionTable_employee_id",
                table: "DeductionTable",
                column: "employee_id");

            migrationBuilder.CreateIndex(
                name: "IX_LeaveBalanceTable_employee_id",
                table: "LeaveBalanceTable",
                column: "employee_id");

            migrationBuilder.CreateIndex(
                name: "IX_LeaveRequestTable_employee_id",
                table: "LeaveRequestTable",
                column: "employee_id");

            migrationBuilder.CreateIndex(
                name: "IX_PayslipTable_employee_id",
                table: "PayslipTable",
                column: "employee_id");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "BenefitTable");

            migrationBuilder.DropTable(
                name: "DeductionTable");

            migrationBuilder.DropTable(
                name: "LeaveBalanceTable");

            migrationBuilder.DropTable(
                name: "LeaveRequestTable");

            migrationBuilder.DropTable(
                name: "PayslipTable");

            migrationBuilder.DropTable(
                name: "EmployeeTable");
        }
    }
}
