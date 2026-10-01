import { useState, useEffect } from 'react';
import { ExternalLink, Search, X, Loader2 } from 'lucide-react';

export const Evidence = () => {
  const [allRecords, setAllRecords] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/api/evidence')
      .then(res => res.json())
      .then(data => {
        setAllRecords(data.map((r: any) => ({
          title: r.title,
          material: (r.materials && r.materials.length > 0) ? r.materials[0] : (r.material || (r.id?.includes('pp') ? 'PP' : r.id?.includes('hdpe') ? 'HDPE' : '')),
          doi: r.doi || r.source_metadata?.doi,
          status: 'STORED RESEARCH EVIDENCE',
          source: r.source_quality || r.source_metadata?.quality || 'Journal',
          text: r.abstract_or_summary || r.evidence_text || r.summary
        })));
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to load evidence", err);
        setLoading(false);
      });
  }, []);

  const [search, setSearch] = useState('');
  const [filterMat, setFilterMat] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [selectedEv, setSelectedEv] = useState<any>(null);

  const filtered = allRecords.filter(r => {
    if (search && !r.title?.toLowerCase().includes(search.toLowerCase()) && !r.doi?.toLowerCase().includes(search.toLowerCase())) return false;
    if (filterMat && r.material !== filterMat) return false;
    if (filterStatus && r.status !== filterStatus) return false;
    return true;
  });

  return (
    <div className="space-y-8 animate-in fade-in duration-500 max-w-[1000px] relative">
      <div>
        <h1 className="text-3xl font-bold text-foreground tracking-tight">Scientific Evidence</h1>
        <p className="text-secondary mt-1 text-sm font-medium">Scientific evidence records supporting transformation pathways.</p>
      </div>

      <div className="flex flex-col md:flex-row gap-4 mb-6 bg-surface border border-border p-4 rounded-sm">
         <div className="flex-1 bg-white border border-border rounded-sm px-4 flex items-center gap-2">
           <Search className="w-4 h-4 text-muted" />
           <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search title or DOI..." className="w-full py-2.5 text-sm outline-none bg-transparent" />
         </div>
         <select value={filterMat} onChange={e=>setFilterMat(e.target.value)} className="bg-white border border-border px-4 py-2.5 rounded-sm text-sm font-bold text-foreground">
           <option value="">All Materials</option>
           <option value="PP">PP</option>
           <option value="HDPE">HDPE</option>
         </select>
         <select value={filterStatus} onChange={e=>setFilterStatus(e.target.value)} className="bg-white border border-border px-4 py-2.5 rounded-sm text-sm font-bold text-foreground">
           <option value="">All Statuses</option>
           <option value="PEER-REVIEWED">Peer Reviewed</option>
           <option value="UNVERIFIED">Unverified</option>
         </select>
      </div>

      {loading ? (
        <div className="flex flex-col items-center py-12">
          <Loader2 className="w-8 h-8 text-brand animate-spin mb-4" />
          <div className="text-secondary text-sm">Loading evidence records...</div>
        </div>
      ) : (
        <div className="grid gap-6">
          {filtered.map((r, i) => (
            <div key={i} className="bg-white border border-border p-8 rounded-sm flex flex-col md:flex-row justify-between items-start md:items-center gap-6 card-hover cursor-pointer" onClick={() => setSelectedEv(r)}>
              <div className="flex-1">
                 <div className="text-[10px] font-bold text-brand tracking-widest uppercase mb-3 inline-block px-2 py-1 bg-brand-light rounded">
                   {r.status || 'STATUS NOT AVAILABLE'}
                 </div>
                 <h3 className="text-lg font-bold text-foreground mb-2 leading-snug">{r.title || 'Title not available'}</h3>
                 <div className="flex items-center gap-6 text-xs text-secondary font-medium mt-4">
                   <span><span className="font-bold text-foreground">Material:</span> {r.material || 'Not available'}</span>
                   <span className="font-mono"><span className="font-bold text-foreground font-sans">DOI:</span> {r.doi || 'Not available'}</span>
                 </div>
              </div>
              <a href={r.doi ? `https://doi.org/${r.doi}` : '#'} onClick={e => e.stopPropagation()} target="_blank" rel="noreferrer" className="flex items-center gap-2 border-b-2 border-brand pb-1 text-sm text-brand font-bold hover:text-brand-light transition-all shrink-0 uppercase tracking-widest">
                 Open Source <ExternalLink className="w-4 h-4" />
              </a>
            </div>
          ))}
          {filtered.length === 0 && (
            <div className="bg-white border border-border rounded-sm p-12 text-center text-secondary">
              No evidence records match your filters.
            </div>
          )}
        </div>
      )}

      {selectedEv && (
        <div className="fixed inset-0 bg-foreground/20 backdrop-blur-sm z-50 flex items-center justify-center p-6">
          <div className="bg-white border border-border rounded-sm max-w-3xl w-full max-h-[85vh] flex flex-col">
             <div className="p-6 border-b border-border flex justify-between items-start">
                <div>
                   <div className="text-[10px] font-bold text-brand tracking-widest uppercase mb-2 inline-block px-2 py-1 bg-brand-light rounded">
                     {selectedEv.status || 'STATUS NOT AVAILABLE'}
                   </div>
                   <h2 className="text-xl font-bold text-foreground">{selectedEv.title || 'Title not available'}</h2>
                </div>
                <button onClick={() => setSelectedEv(null)} className="p-2 hover:bg-surface rounded-sm"><X className="w-5 h-5"/></button>
             </div>
             <div className="p-6 overflow-y-auto flex-1 space-y-6">
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-surface p-4 rounded border border-border">
                    <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Material</div>
                    <div className="text-sm font-bold text-foreground">{selectedEv.material || 'Not available'}</div>
                  </div>
                  <div className="bg-surface p-4 rounded border border-border">
                    <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-1">Source Quality</div>
                    <div className="text-sm font-bold text-foreground">{selectedEv.source || 'Not available'}</div>
                  </div>
                </div>
                <div>
                  <div className="text-[11px] font-bold text-secondary uppercase tracking-widest mb-2">Evidence Text</div>
                  <p className="text-sm text-foreground leading-relaxed bg-surface p-6 rounded border border-border">
                    {selectedEv.text || 'Text not available.'}
                  </p>
                </div>
             </div>
             <div className="p-6 border-t border-border bg-surface flex justify-between items-center">
                <div className="text-xs font-mono text-secondary">DOI: {selectedEv.doi || 'Not available'}</div>
                {selectedEv.doi && (
                  <a href={`https://doi.org/${selectedEv.doi}`} target="_blank" rel="noreferrer" className="bg-brand text-white text-sm font-bold px-4 py-2 rounded flex items-center gap-2 hover:bg-brand/90">
                    Open Source <ExternalLink className="w-4 h-4"/>
                  </a>
                )}
             </div>
          </div>
        </div>
      )}
    </div>
  );
};
