import { useQuery } from "@tanstack/react-query";
import api from "../services/api";
import type { AuthUser } from "../types/auth";

export default function AdminPage() {
  const { data, isPending, isError } = useQuery({
    queryKey: ["admin-users"],
    queryFn: async () => {
      const response = await api.get<AuthUser[]>(
        "/admin/users",
      );

      return response.data;
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">
          User Administration
        </h1>

        <p className="mt-1 text-sm text-slate-500">
          Registered platform users and assigned roles.
        </p>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white p-5">
        {isPending && <p>Loading users...</p>}

        {isError && <p>Unable to load users.</p>}

        {data && (
          <table className="w-full text-left text-sm">
            <thead className="border-b text-slate-500">
              <tr>
                <th className="p-3">Name</th>
                <th className="p-3">Email</th>
                <th className="p-3">Roles</th>
                <th className="p-3">Status</th>
              </tr>
            </thead>

            <tbody>
              {data.map((user) => (
                <tr
                  key={user.id}
                  className="border-b border-slate-100"
                >
                  <td className="p-3 font-medium">
                    {user.full_name}
                  </td>

                  <td className="p-3">{user.email}</td>

                  <td className="p-3">
                    {user.roles.join(", ")}
                  </td>

                  <td className="p-3">
                    <span className="rounded-full bg-emerald-50 px-3 py-1 text-emerald-700">
                      {user.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
