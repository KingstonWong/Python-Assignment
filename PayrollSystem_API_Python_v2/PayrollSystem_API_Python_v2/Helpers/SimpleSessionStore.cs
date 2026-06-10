using System.Collections.Concurrent;

namespace PayrollSystem_API_Python_v2.Helpers
{
    public static class SimpleSessionStore
    {
        // Token => employee_id
        private static ConcurrentDictionary<string, int> sessions = new();

        // Add a new session
        public static string AddSession(int employeeId)
        {
            string token = Guid.NewGuid().ToString();
            sessions[token] = employeeId;
            return token;
        }

        // Get employee_id by token
        public static int? GetEmployeeId(string token)
        {
            if (sessions.TryGetValue(token, out int employeeId))
                return employeeId;
            return null;
        }

        // Remove a session
        public static void RemoveSession(string token)
        {
            sessions.TryRemove(token, out _);
        }
    }
}
