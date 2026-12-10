import { useId, type ReactNode } from 'react'

interface ModalProps {
  title: string
  error?: string | null
  onClose: () => void
  children: ReactNode
}

export function Modal({ title, error, onClose, children }: Readonly<ModalProps>) {
  const titleId = useId()

  return (
    <div className="modal-backdrop">
      <div
        className="modal-card"
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
      >
        <header className="modal-header">
          <h2 id={titleId}>{title}</h2>
          <button
            type="button"
            className="btn-ghost"
            onClick={onClose}
            aria-label="Fechar janela"
          >
            ×
          </button>
        </header>
        {error && (
          <div className="alert-error" role="alert">
            {error}
          </div>
        )}
        <div className="modal-body">{children}</div>
      </div>
    </div>
  )
}
