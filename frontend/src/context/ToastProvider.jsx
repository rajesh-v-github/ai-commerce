import { useCallback, useMemo, useRef, useState } from "react";
import { ToastContext } from "./toastContextObject";

let nextToastId = 1;
const EXIT_ANIMATION_MS = 280;

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);
  const timersRef = useRef(new Map());

  const removeToast = useCallback((id) => {
    const existing = timersRef.current.get(id);
    if (existing) {
      window.clearTimeout(existing);
      timersRef.current.delete(id);
    }
    setToasts((prev) => prev.filter((item) => item.id !== id));
  }, []);

  const dismissToast = useCallback(
    (id) => {
      setToasts((prev) =>
        prev.map((item) =>
          item.id === id ? { ...item, exiting: true } : item,
        ),
      );
      window.setTimeout(() => {
        removeToast(id);
      }, EXIT_ANIMATION_MS);
    },
    [removeToast],
  );

  const showToast = useCallback(
    (message, variant = "info", durationMs = 3800) => {
      const id = nextToastId++;
      setToasts((prev) => [
        ...prev.slice(-3),
        { id, message, variant, exiting: false },
      ]);
      if (durationMs > 0) {
        const timer = window.setTimeout(() => {
          dismissToast(id);
        }, durationMs);
        timersRef.current.set(id, timer);
      }
      return id;
    },
    [dismissToast],
  );

  const value = useMemo(
    () => ({ showToast, dismissToast }),
    [showToast, dismissToast],
  );

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="sg-toast-stack" aria-live="polite" aria-atomic="true">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className={`sg-toast sg-toast-${toast.variant}${
              toast.exiting ? " sg-toast-exit" : ""
            }`}
            role="status"
          >
            <i
              className={`bi sg-toast-icon ${
                toast.variant === "success"
                  ? "bi-check-circle-fill"
                  : toast.variant === "danger"
                    ? "bi-exclamation-octagon-fill"
                    : toast.variant === "warning"
                      ? "bi-exclamation-triangle-fill"
                      : "bi-info-circle-fill"
              }`}
              aria-hidden="true"
            ></i>
            <span className="sg-toast-message">{toast.message}</span>
            <button
              type="button"
              className="sg-toast-close"
              onClick={() => dismissToast(toast.id)}
              aria-label="Dismiss notification"
            >
              <i className="bi bi-x-lg" aria-hidden="true"></i>
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}