import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";

import {
  errorMessage,
  listTickets,
  PRIORITIES,
  STATUSES,
  type ListParams,
  type Priority,
  type Status,
} from "./api";
import { useAuth } from "./auth";
import { AdminLogin } from "./components/AdminLogin";
import { CreateTicketForm } from "./components/CreateTicketForm";
import { TicketTable } from "./components/TicketTable";

const PAGE_SIZE = 10;

// debounce, чтобы не слать запрос на каждый символ в поиске.
function useDebounced<T>(value: T, delay = 350): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(id);
  }, [value, delay]);
  return debounced;
}

export default function App() {
  const { username, authHeader, logout } = useAuth();
  const isAdmin = Boolean(authHeader);

  const [search, setSearch] = useState("");
  const [status, setStatus] = useState<Status | "">("");
  const [priority, setPriority] = useState<Priority | "">("");
  const [sort, setSort] = useState<"created_at" | "priority">("created_at");
  const [order, setOrder] = useState<"asc" | "desc">("desc");
  const [page, setPage] = useState(1);

  const [showCreate, setShowCreate] = useState(false);
  const [showLogin, setShowLogin] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const debouncedSearch = useDebounced(search);

  // При смене фильтров возвращаемся на первую страницу.
  useEffect(() => {
    setPage(1);
  }, [debouncedSearch, status, priority, sort, order]);

  const params: ListParams = {
    q: debouncedSearch,
    status,
    priority,
    sort,
    order,
    page,
    page_size: PAGE_SIZE,
  };

  const query = useQuery({
    queryKey: ["tickets", params],
    queryFn: () => listTickets(params),
    placeholderData: keepPreviousData,
  });

  const total = query.data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const items = query.data?.items ?? [];

  return (
    <div className="app">
      <div className="toolbar">
        <h1 style={{ margin: 0 }}>Заявки</h1>
        <div className="spacer" />
        {isAdmin ? (
          <>
            <span>admin: {username}</span>
            <button onClick={logout}>Выйти</button>
          </>
        ) : (
          <button onClick={() => setShowLogin(true)}>Вход админа</button>
        )}
        <button className="primary" onClick={() => setShowCreate(true)}>
          + Заявка
        </button>
      </div>

      <div className="toolbar">
        <input
          placeholder="Поиск по заголовку и описанию"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ minWidth: 240 }}
        />
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value as Status | "")}
        >
          <option value="">Все статусы</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <select
          value={priority}
          onChange={(e) => setPriority(e.target.value as Priority | "")}
        >
          <option value="">Все приоритеты</option>
          {PRIORITIES.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
        <select
          value={sort}
          onChange={(e) =>
            setSort(e.target.value as "created_at" | "priority")
          }
        >
          <option value="created_at">По дате</option>
          <option value="priority">По приоритету</option>
        </select>
        <select
          value={order}
          onChange={(e) => setOrder(e.target.value as "asc" | "desc")}
        >
          <option value="desc">↓ убыв.</option>
          <option value="asc">↑ возр.</option>
        </select>
      </div>

      {actionError && (
        <div className="error" onClick={() => setActionError(null)}>
          {actionError} (клик, чтобы скрыть)
        </div>
      )}

      {query.isLoading ? (
        <div className="state">Загрузка…</div>
      ) : query.isError ? (
        <div className="state error">
          Ошибка загрузки: {errorMessage(query.error)}
          <div>
            <button onClick={() => query.refetch()}>Повторить</button>
          </div>
        </div>
      ) : items.length === 0 ? (
        <div className="state">Заявок нет</div>
      ) : (
        <>
          <TicketTable
            tickets={items}
            isAdmin={isAdmin}
            authHeader={authHeader}
            onError={setActionError}
          />
          <div className="pagination">
            <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
              ← Назад
            </button>
            <span>
              Стр. {page} из {totalPages} (всего {total})
            </span>
            <button
              disabled={page >= totalPages}
              onClick={() => setPage((p) => p + 1)}
            >
              Вперёд →
            </button>
          </div>
        </>
      )}

      {showCreate && <CreateTicketForm onClose={() => setShowCreate(false)} />}
      {showLogin && <AdminLogin onClose={() => setShowLogin(false)} />}
    </div>
  );
}
