export const SUPPORTED_POLYMERS = ["PP", "HDPE", "LDPE", "PET", "PVC"] as const;
export type SupportedPolymer = (typeof SUPPORTED_POLYMERS)[number];

export interface MaterialScopeResult {
  supported: boolean;
  normalizedFamily: SupportedPolymer | null;
  status: "SUPPORTED" | "UNSUPPORTED" | "MISSING";
  reason: string;
}

const POLYMER_ALIASES: Record<SupportedPolymer, string[]> = {
  PP: ["pp", "polypropylene", "homopolymer pp", "copolymer pp"],
  HDPE: ["hdpe", "high-density polyethylene", "high density polyethylene", "pe-hd"],
  LDPE: ["ldpe", "low-density polyethylene", "low density polyethylene", "pe-ld", "lldpe"],
  PET: ["pet", "pete", "polyethylene terephthalate"],
  PVC: ["pvc", "polyvinyl chloride", "upvc", "rpvc"],
};

/**
 * Classifies whether a material string falls within SymbioLink's currently
 * supported thermoplastic polymer scope (PP, HDPE, LDPE, PET, PVC).
 * Prevents unsupported streams (e.g., cotton textile waste) from producing
 * misleading polymer compatibility recommendations.
 */
export function classifyMaterialScope(material?: string | null): MaterialScopeResult {
  const raw = (material || "").trim();
  if (!raw) {
    return {
      supported: false,
      normalizedFamily: null,
      status: "MISSING",
      reason: "Polymer family is missing. Specify a material family before running compatibility analysis.",
    };
  }

  const lower = raw.toLowerCase();
  for (const family of SUPPORTED_POLYMERS) {
    const aliases = POLYMER_ALIASES[family];
    if (
      lower === family.toLowerCase() ||
      aliases.some((alias) => lower === alias || lower.includes(alias)) ||
      new RegExp(`\\b${family.toLowerCase()}\\b`, "i").test(raw)
    ) {
      return {
        supported: true,
        normalizedFamily: family,
        status: "SUPPORTED",
        reason: `Supported thermoplastic family (${family}).`,
      };
    }
  }

  return {
    supported: false,
    normalizedFamily: null,
    status: "UNSUPPORTED",
    reason: `"${raw}" is outside the current thermoplastic pilot scope (${SUPPORTED_POLYMERS.join(", ")}). You may retain this record in your facility profile, but polymer compatibility matching is unavailable for this material.`,
  };
}
