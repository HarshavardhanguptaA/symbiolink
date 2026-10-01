export const LoadingState = () => {
  return (
    <div className="flex flex-col items-center justify-center py-32 space-y-8 animate-in fade-in duration-500">
      <div className="relative w-24 h-24">
        <div className="absolute inset-0 rounded-full border-t-2 border-accent animate-spin"></div>
        <div className="absolute inset-2 rounded-full border-r-2 border-muted animate-spin opacity-50" style={{ animationDirection: 'reverse', animationDuration: '1.5s' }}></div>
      </div>
      <div className="text-center space-y-2">
        <h3 className="text-xl font-bold text-white">Analyzing material stream...</h3>
        <div className="text-sm text-muted space-y-1">
          <p className="animate-pulse">01 Matching industrial context</p>
          <p className="animate-pulse delay-150">02 Checking transformation pathways</p>
          <p className="animate-pulse delay-300">03 Reviewing scientific evidence</p>
        </div>
      </div>
    </div>
  );
};
