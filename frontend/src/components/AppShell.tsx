import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';

export const AppShell = () => {
  return (
    <div className="min-h-screen bg-surface text-foreground font-sans">
      <Sidebar />
      <div className="lg:ml-64 flex flex-col min-h-screen">
        <header className="h-16 border-b border-border bg-background sticky top-0 z-40 flex items-center justify-between px-8 lg:hidden">
          <div className="font-bold text-lg tracking-wide text-foreground">SymbioLink</div>
        </header>
        <main className="flex-1 p-6 md:p-10 max-w-[1400px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
