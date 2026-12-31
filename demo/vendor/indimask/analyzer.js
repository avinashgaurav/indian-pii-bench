import { normalize } from "./normalize.js";
import { compileRegex, loadSpec } from "./spec.js";
import { VALIDATORS } from "./validators.js";
export const DEFAULT_MAX_CHARS = 2000000;
const TYPE_RE = /^[A-Z][A-Z0-9_]{1,40}$/;
export function validateCustom(c) {
    if (!TYPE_RE.test(c.type))
        throw new Error(`custom recognizer type must be UPPER_SNAKE_CASE, got ${JSON.stringify(c.type)}`);
    const score = c.score ?? 0.9;
    if (!(score >= 0 && score <= 1))
        throw new Error("custom recognizer score must be between 0 and 1");
    compileRegex(c.pattern, c.flags ?? "", c.group ?? 0);
}
function customToSpec(c, priority) {
    validateCustom(c);
    const points = Math.round((c.score ?? 0.9) * 100);
    const group = c.group ?? 0;
    const requiresContext = c.requiresContext ?? false;
    const context = (c.context ?? []).map((w) => w.toLowerCase());
    return {
        type: c.type,
        label: c.type,
        description: "Custom recognizer",
        patterns: [
            {
                id: `custom:${c.type}`,
                regex: compileRegex(c.pattern, c.flags ?? "", group),
                group,
                baseScore: points,
                requiresContext,
            },
        ],
        validator: null,
        baseScore: points,
        contextBoost: context.length === 0 ? 0 : Math.max(0, 100 - points),
        requiresContext,
        canonical: "trim",
        partialStyle: "last_n",
        partialKeep: 4,
        context,
        windowBefore: 40,
        windowAfter: 20,
        priority,
    };
}
const isWordChar = (code) => (code >= 97 && code <= 122) || (code >= 48 && code <= 57) || (code >= 65 && code <= 90);
function findWord(hay, word) {
    let start = 0;
    for (;;) {
        const i = hay.indexOf(word, start);
        if (i < 0)
            return false;
        const j = i + word.length;
        if ((i === 0 || !isWordChar(hay.charCodeAt(i - 1))) && (j >= hay.length || !isWordChar(hay.charCodeAt(j))))
            return true;
        start = i + 1;
    }
}
/** True if any context word appears within `before` chars before or `after` chars after the span. */
export function hasContext(text, start, end, words, before, after) {
    if (words.length === 0)
        return false;
    const left = text.slice(Math.max(0, start - before), start).toLowerCase();
    const right = text.slice(end, end + after).toLowerCase();
    return words.some((w) => findWord(left, w) || findWord(right, w));
}
/** Finds Indian PII in text. Build once and reuse. */
export class Analyzer {
    constructor(opts = {}) {
        this.spec = opts.spec ?? loadSpec();
        const custom = opts.custom ?? [];
        const known = new Set(this.spec.entities.map((e) => e.type));
        const customTypes = new Set(custom.map((c) => c.type));
        const wanted = opts.entities ? new Set(opts.entities) : new Set([...known, ...customTypes]);
        const unknown = [...wanted].filter((t) => !known.has(t) && !customTypes.has(t)).sort();
        if (unknown.length)
            throw new Error(`unknown entity types: ${unknown.join(", ")}`);
        const base = this.spec.entities.length;
        this.entitiesSpec = [
            ...this.spec.entities.filter((e) => wanted.has(e.type)),
            ...custom.map((c, i) => customToSpec(c, base + i)).filter((e) => wanted.has(e.type)),
        ];
        this.minPoints = Math.round((opts.minScore ?? this.spec.minScore / 100) * 100);
        this.entityMin = {};
        for (const [k, v] of Object.entries(opts.entityMinScores ?? {}))
            this.entityMin[k] = Math.round(v * 100);
        this.maxChars = opts.maxChars ?? DEFAULT_MAX_CHARS;
    }
    get entityTypes() {
        return this.entitiesSpec.map((e) => e.type);
    }
    /** Non-overlapping entities in order of position. */
    analyze(text) {
        if (typeof text !== "string")
            throw new TypeError(`text must be a string, not ${typeof text}`);
        if (text.length > this.maxChars)
            throw new RangeError(`text is ${text.length} chars, over the ${this.maxChars} limit; split it first`);
        if (!text)
            return [];
        const [norm, index] = normalize(text);
        const chosen = resolve(this.candidates(norm));
        return chosen.map((c) => {
            const s = index ? index[c.start] : c.start;
            const e = index ? index[c.end - 1] + 1 : c.end;
            return {
                type: c.type,
                start: s,
                end: e,
                text: text.slice(s, e),
                score: c.points / 100,
                recognizer: c.recognizer,
            };
        });
    }
    candidates(norm) {
        const lists = this.spec.lists;
        const out = [];
        for (const ent of this.entitiesSpec) {
            const validator = ent.validator ? VALIDATORS[ent.validator] : undefined;
            if (ent.validator && !validator)
                throw new Error(`unknown validator ${ent.validator}`);
            const floor = this.entityMin[ent.type] ?? this.minPoints;
            for (const pat of ent.patterns) {
                const rx = pat.regex;
                rx.lastIndex = 0;
                for (let m = rx.exec(norm); m !== null; m = rx.exec(norm)) {
                    if (m[0].length === 0)
                        rx.lastIndex++;
                    let s;
                    let e;
                    if (pat.group > 0) {
                        const span = m.indices?.[pat.group];
                        if (!span)
                            continue;
                        [s, e] = span;
                    }
                    else {
                        s = m.index;
                        e = m.index + m[0].length;
                    }
                    if (e <= s)
                        continue;
                    const value = norm.slice(s, e);
                    let delta = 0;
                    if (validator) {
                        const res = validator(value, lists);
                        if (res === null)
                            continue;
                        delta = res;
                    }
                    const ctx = hasContext(norm, s, e, ent.context, ent.windowBefore, ent.windowAfter);
                    if (pat.requiresContext && !ctx)
                        continue;
                    const points = Math.max(0, Math.min(100, pat.baseScore + delta + (ctx ? ent.contextBoost : 0)));
                    if (points < floor)
                        continue;
                    out.push({ type: ent.type, start: s, end: e, points, priority: ent.priority, recognizer: pat.id });
                }
            }
        }
        return out;
    }
}
/** Longest span wins, then higher score, then spec priority, then earlier start. */
function resolve(cands) {
    cands.sort((a, b) => b.end - b.start - (a.end - a.start) || b.points - a.points || a.priority - b.priority || a.start - b.start);
    const chosen = [];
    for (const c of cands) {
        if (chosen.some((t) => c.start < t.end && t.start < c.end))
            continue;
        chosen.push(c);
    }
    return chosen.sort((a, b) => a.start - b.start || a.end - b.end);
}
