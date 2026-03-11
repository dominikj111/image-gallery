import './ErrorMessage.css'

interface ErrorMessageProps {
  message: string
}

export function ErrorMessage({ message }: ErrorMessageProps) {
  return (
    <div className="error-message" role="alert">
      <span className="error-message__icon" aria-hidden="true">😢</span>
      <p className="error-message__title">Oops, something went wrong!</p>
      <p className="error-message__detail">{message}</p>
    </div>
  )
}
