import { RAW_SPEC } from "./spec.generated.js";
/** Compile a spec regex. Always global; adds the `d` flag when a capture group marks the span. */
export function compileRegex(source, flags = "", group = 0) {
    let f = "g";
    if (flags.includes("i"))
        f += "i";
    if (flags.includes("m"))
        f += "m";
    if (group > 0)
        f += "d";
    return new RegExp(source, f);
}
export function parseSpec(raw) {
    const d = raw.defaults;
    const entities = raw.entities.map((e) => ({
        type: e.type,
        label: e.label,
        description: e.description,
        patterns: e.patterns.map((p) => {
            const group = p.group ?? 0;
            return {
                id: p.id,
                regex: compileRegex(p.regex, p.flags ?? "", group),
                group,
                baseScore: p.base_score ?? e.base_score,
                requiresContext: p.requires_context ?? e.requires_context,
            };
        }),
        validator: e.validator,
        baseScore: e.base_score,
        contextBoost: e.context_boost,
        requiresContext: e.requires_context,
        canonical: e.canonical,
        partialStyle: e.partial?.style ?? "none",
        partialKeep: e.partial?.keep ?? 4,
        context: e.context.map((w) => w.toLowerCase()),
        windowBefore: e.window_before || d.window_before,
        windowAfter: e.window_after || d.window_after,
        priority: e.priority,
    }));
    const lists = {};
    for (const [k, v] of Object.entries(raw.lists))
        lists[k] = new Set(v);
    return { version: raw.spec_version, minScore: d.min_score, defaultAction: d.action, entities, lists };
}
let cached;
/** The bundled spec (parsed once). */
export function loadSpec() {
    cached ?? (cached = parseSpec(RAW_SPEC));
    return cached;
}
export function entitySpec(type) {
    return loadSpec().entities.find((e) => e.type === type);
}
