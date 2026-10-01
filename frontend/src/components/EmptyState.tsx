import { ShieldX } from 'lucide-react';

export const EmptyState = ({ onReset }: { onReset: () => void }) => {
  return (
    <div className="bg-surface border border-border rounded-sm p-12 text-center max-w-2xl mx-auto mt-16 animate-in fade-in zoom-in duration-500">
      <ShieldX className="w-16 h-16 text-muted mx-auto mb-6" />
      <h2 className="text-2xl font-bold text-white mb-4">No viable pathway identified</h2>
      <p className="text-muted mb-8 text-lg">
        The current SymbioLink knowledge base and evidence set do not support a recommendation for this input.
      </p>
      <div className="bg-background border border-border rounded-sm p-4 mb-8 text-sm text-foreground font-normal">
        This does not mean the material has no possible reuse pathway. It means the current evidence and knowledge base did not support a recommendation.
      </div>
      <button onClick={onReset} className="px-8 py-3 bg-surface hover:bg-background border border-border text-white rounded-sm transition-colors font-medium">
        Start Another Analysis
      </button>
    </div>
  );
};
