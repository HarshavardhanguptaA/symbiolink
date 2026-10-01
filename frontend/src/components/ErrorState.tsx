import { AlertTriangle } from 'lucide-react';

export const ErrorState = ({ message, onRetry }: { message: string, onRetry: () => void }) => {
  return (
    <div className="bg-surface border border-danger/30 rounded-sm p-12 text-center max-w-2xl mx-auto mt-16">
      <AlertTriangle className="w-16 h-16 text-danger mx-auto mb-6" />
      <h2 className="text-2xl font-bold text-white mb-4">Analysis Error</h2>
      <p className="text-danger mb-8">{message}</p>
      <button onClick={onRetry} className="px-8 py-3 bg-surface hover:bg-background border border-border text-white rounded-sm transition-colors font-medium">
        Go Back
      </button>
    </div>
  );
};
