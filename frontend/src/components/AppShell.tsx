import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';

export const AppShell = () => {
  return (
    <div className="min-h-screen bg-surface text-foreground font-sans">
      <Sidebar />
      <div className="lg:ml-64 flex flex-col min-h-screen">
        <main className="flex-1 p-6 md:p-10 max-w-[1400px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
