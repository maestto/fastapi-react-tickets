import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import {
  createTicket,
  errorMessage,
  PRIORITIES,
  type Priority,
} from "../api";

export function CreateTicketForm({ onClose }: { onClose: () => void }) {
  const queryClient = useQueryClient();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState<Priority>("normal");

  const mutation = useMutation({
    mutationFn: createTicket,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tickets"] });
      onClose();
    },
  });

  // Клиентская валидация дублирует серверную, чтобы дать быстрый фидбэк.
  const trimmed = title.trim();
  const titleError =
    trimmed.length < 3
      ? "Минимум 3 символа"
      : trimmed.length > 120
        ? "Максимум 120 символов"
        : null;
  const descError =
    description.length > 1000 ? "Максимум 1000 символов" : null;
  const canSubmit = !titleError && !descError && !mutation.isPending;

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!canSubmit) return;
    mutation.mutate({
      title: trimmed,
      description: description.trim() || undefined,
      priority,
    });
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>Новая заявка</h2>
        <form className="form" onSubmit={submit}>
          {mutation.isError && (
            <div className="error">{errorMessage(mutation.error)}</div>
          )}

          <label htmlFor="title">Заголовок *</label>
          <input
            id="title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Кратко опишите проблему"
            autoFocus
          />
          {title.length > 0 && titleError && (
            <span className="field-error">{titleError}</span>
          )}

          <label htmlFor="description">Описание</label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={4}
            placeholder="Необязательно, до 1000 символов"
          />
          {descError && <span className="field-error">{descError}</span>}

          <label htmlFor="priority">Приоритет</label>
          <select
            id="priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value as Priority)}
          >
            {PRIORITIES.map((p) => (
              <option key={p} value={p}>
                {p}
              </option>
            ))}
          </select>

          <div className="row-actions" style={{ marginTop: 8 }}>
            <button type="submit" className="primary" disabled={!canSubmit}>
              {mutation.isPending ? "Создание…" : "Создать"}
            </button>
            <button type="button" onClick={onClose}>
              Отмена
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
