import { useMutation, useQueryClient } from "@tanstack/react-query";

import {
  deleteTicket,
  errorMessage,
  STATUSES,
  updateStatus,
  type Status,
  type Ticket,
} from "../api";

interface Props {
  tickets: Ticket[];
  isAdmin: boolean;
  authHeader: string | null;
  onError: (msg: string) => void;
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString("ru-RU");
}

export function TicketTable({ tickets, isAdmin, authHeader, onError }: Props) {
  const queryClient = useQueryClient();

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: Status }) =>
      updateStatus(id, status),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ["tickets"] }),
    onError: (err) => onError(errorMessage(err)),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => deleteTicket(id, authHeader!),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ["tickets"] }),
    onError: (err) => onError(errorMessage(err)),
  });

  return (
    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>Заголовок</th>
          <th>Приоритет</th>
          <th>Статус</th>
          <th>Создана</th>
          {isAdmin && <th></th>}
        </tr>
      </thead>
      <tbody>
        {tickets.map((t) => {
          const isDone = t.status === "done";
          return (
            <tr key={t.id}>
              <td>{t.id}</td>
              <td>
                <strong>{t.title}</strong>
                {t.description && (
                  <div style={{ color: "#6b7280", fontSize: 13 }}>
                    {t.description}
                  </div>
                )}
              </td>
              <td>
                <span className={`badge ${t.priority}`}>{t.priority}</span>
              </td>
              <td>
                <select
                  value={t.status}
                  // Заявку в done нельзя редактировать, поэтому блокируем смену статуса.
                  disabled={isDone || statusMutation.isPending}
                  title={isDone ? "Заявка завершена и не редактируется" : ""}
                  onChange={(e) =>
                    statusMutation.mutate({
                      id: t.id,
                      status: e.target.value as Status,
                    })
                  }
                >
                  {STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </td>
              <td>{formatDate(t.created_at)}</td>
              {isAdmin && (
                <td>
                  <button
                    className="danger"
                    // done удалять нельзя даже админу.
                    disabled={isDone || deleteMutation.isPending}
                    title={isDone ? "Завершённую заявку нельзя удалить" : ""}
                    onClick={() => deleteMutation.mutate(t.id)}
                  >
                    Удалить
                  </button>
                </td>
              )}
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
