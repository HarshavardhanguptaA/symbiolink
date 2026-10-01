import { Layers } from 'lucide-react';

export const Header = () => {
  return (
    <header className="w-full border-b border-border bg-surface sticky top-0 z-50">
      <div className="max-w-[1400px] mx-auto px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Layers className="w-6 h-6 text-accent" />
          <div>
            <h1 className="font-bold text-lg leading-tight tracking-wide">SymbioLink</h1>
            <p className="text-[10px] text-muted tracking-widest uppercase">Industrial Symbiosis Intelligence</p>
          </div>
        </div>
        <div className="hidden md:flex items-center gap-6 text-sm font-medium text-muted">
          <span className="hover:text-foreground cursor-pointer transition-colors">Knowledge Base</span>
          <span className="hover:text-foreground cursor-pointer transition-colors">Evidence Engine</span>
          <span className="bg-background border border-border px-3 py-1 rounded-sm text-xs text-foreground">
            Pilot: Plastics
          </span>
        </div>
      </div>
    </header>
  );
};
