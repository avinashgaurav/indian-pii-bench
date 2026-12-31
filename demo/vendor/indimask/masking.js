import { Analyzer } from "./analyzer.js";
import { normalize } from "./normalize.js";
import { Policy } from "./policy.js";
import { hmacSha256, toHex, utf8 } from "./sha256.js";
import { entitySpec } from "./spec.js";
import { Vault } from "./vault.js";
export class MaskingError extends Error {
    constructor() {
        super(...arguments);
        this.name = "MaskingError";
    }
}
const collapse = (s) => s.split(/\s+/).filter(Boolean).join(" ");
const onlyDigits = (s) => s.replace(/[^0-9]/g, "");
const CANON = {
    digits: onlyDigits,
    upper: (s) => s.replace(/\s+/g, "").toUpperCase(),
    upper_alnum: (s) => s.toUpperCase().replace(/[^A-Z0-9]/g, ""),
    lower: (s) => s.trim().toLowerCase(),
    phone: (s) => onlyDigits(s).slice(-10),
    name: (s) => collapse(s).toLowerCase(),
    trim: collapse,
};
/** The form used to decide that two matches are the same value. */
export function canonical(type, value) {
    const kind = entitySpec(type)?.canonical ?? "trim";
    return (CANON[kind] ?? collapse)(normalize(value)[0]);
}
const isAlnum = (ch) => /[\p{L}\p{N}]/u.test(ch);
function partial(type, value) {
    const spec = entitySpec(type);
    const style = spec?.partialStyle ?? "last_n";
    const keep = spec?.partialKeep ?? 4;
    if (style === "email" && value.includes("@")) {
        const i = value.lastIndexOf("@");
        const first = Array.from(value.slice(0, i))[0] ?? "*";
        return `${first}***@${value.slice(i + 1)}`;
    }
    if (style === "name") {
        return value
            .split(/\s+/)
            .filter(Boolean)
            .map((w) => `${Array.from(w)[0]}***`)
            .join(" ");
    }
    if (style === "last_n") {
        const chars = Array.from(value);
        let hide = chars.filter(isAlnum).length - keep;
        return chars
            .map((ch) => {
            if (!isAlnum(ch))
                return ch;
            const out = hide > 0 ? "X" : ch;
            hide--;
            return out;
        })
            .join("");
    }
    return `[${type}]`;
}
function hashToken(type, canon, key) {
    return `[${type}:${toHex(hmacSha256(key, utf8(`${type}:${canon}`))).slice(0, 12)}]`;
}
function countsOf(entities) {
    const out = {};
    for (const e of entities)
        out[e.type] = (out[e.type] ?? 0) + 1;
    return Object.fromEntries(Object.entries(out).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)));
}
function auditOf(entities, policy) {
    const actions = {};
    for (const e of entities)
        actions[e.action] = (actions[e.action] ?? 0) + 1;
    return { policy, total: entities.length, entities: countsOf(entities), actions };
}
/** `text` is safe to send; `vault` restores it; `audit()` holds counts only. */
export class MaskResult {
    constructor(text, entities, vault, policy = "default") {
        this.text = text;
        this.entities = entities;
        this.vault = vault;
        this.policy = policy;
    }
    get found() {
        return this.entities.length > 0;
    }
    counts() {
        return countsOf(this.entities);
    }
    audit() {
        return auditOf(this.entities, this.policy);
    }
}
export class JsonMaskResult {
    constructor(value, entities, vault, policy = "default") {
        this.value = value;
        this.entities = entities;
        this.vault = vault;
        this.policy = policy;
    }
    counts() {
        return countsOf(this.entities);
    }
    audit() {
        return auditOf(this.entities, this.policy);
    }
}
/** Analyzer plus policy. Build once and reuse; per-conversation state lives in the vault. */
export class Masker {
    constructor(policy, opts = {}) {
        this.allow = new Map();
        this.policy = policy ?? new Policy();
        this.analyzer =
            opts.analyzer ??
                new Analyzer({
                    entities: this.policy.enabledTypes(),
                    minScore: this.policy.minScore,
                    custom: this.policy.custom,
                    entityMinScores: this.policy.entityMinScores(),
                });
        this.key = typeof opts.hashKey === "string" ? utf8(opts.hashKey) : opts.hashKey;
        const usesHash = this.policy.defaultAction === "hash" || Object.values(this.policy.entities).some((e) => e.action === "hash");
        if (usesHash && (!this.key || this.key.length === 0))
            throw new MaskingError("this policy uses 'hash' but no hashKey was given");
    }
    allowed(e) {
        if (this.policy.allowValues.length === 0)
            return false;
        let set = this.allow.get(e.type);
        if (!set) {
            set = new Set(this.policy.allowValues.map((v) => canonical(e.type, v)));
            this.allow.set(e.type, set);
        }
        return set.has(canonical(e.type, e.text));
    }
    mask(text, vault = new Vault()) {
        const found = this.analyzer.analyze(text);
        let out = "";
        let pos = 0;
        const entities = [];
        for (const e of found) {
            const action = this.allowed(e) ? "allow" : this.policy.actionFor(e.type);
            if (action === "allow")
                continue;
            let rep;
            if (action === "token")
                rep = vault.tokenFor(e.type, canonical(e.type, e.text), e.text, text);
            else if (action === "redact")
                rep = `[${e.type}]`;
            else if (action === "partial")
                rep = partial(e.type, e.text);
            else
                rep = hashToken(e.type, canonical(e.type, e.text), this.key);
            out += text.slice(pos, e.start) + rep;
            pos = e.end;
            entities.push({ ...e, action, replacement: rep });
        }
        out += text.slice(pos);
        return new MaskResult(out, entities, vault, this.policy.name);
    }
    /** Mask every string inside a JSON-like value with one shared vault. */
    maskJson(value, vault = new Vault(), opts = {}) {
        const skip = new Set(opts.skipKeys ?? []);
        const entities = [];
        const walk = (v, depth) => {
            if (depth > 64)
                throw new MaskingError("structure is nested more than 64 levels");
            if (typeof v === "string") {
                const r = this.mask(v, vault);
                entities.push(...r.entities);
                return r.text;
            }
            if (Array.isArray(v))
                return v.map((x) => walk(x, depth + 1));
            if (v !== null && typeof v === "object") {
                const o = {};
                for (const [k, val] of Object.entries(v))
                    o[k] = skip.has(k) ? val : walk(val, depth + 1);
                return o;
            }
            return v;
        };
        return new JsonMaskResult(walk(value, 0), entities, vault, this.policy.name);
    }
}
let defaultMasker;
const getMasker = (policy, hashKey) => {
    if (!policy && hashKey === undefined) {
        defaultMasker ?? (defaultMasker = new Masker());
        return defaultMasker;
    }
    return new Masker(policy, hashKey === undefined ? {} : { hashKey });
};
/** One-call masking. For repeated calls build a `Masker` once. */
export function mask(text, opts = {}) {
    return getMasker(opts.policy, opts.hashKey).mask(text, opts.vault);
}
export function maskJson(value, opts = {}) {
    const extra = opts.skipKeys === undefined ? {} : { skipKeys: opts.skipKeys };
    return getMasker(opts.policy, opts.hashKey).maskJson(value, opts.vault, extra);
}
const escapeRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const BRACKET = "\\[[ \\t]*([A-Za-z][A-Za-z0-9_]*?)_([0-9]+)[ \\t]*\\]";
function unmaskRegex(vault, lenient) {
    if (!lenient)
        return /\[([A-Z][A-Z0-9_]*?)_([0-9]+)\]()()/g;
    const types = [...vault.types()].sort((a, b) => b.length - a.length);
    const bare = types.map(escapeRe).join("|") || "(?!)";
    return new RegExp(`${BRACKET}|(?<![A-Za-z0-9_])(${bare})_([0-9]+)(?![A-Za-z0-9_])`, "gi");
}
/**
 * Put real values back. `lenient` also accepts `[ aadhaar_1 ]` and bare `AADHAAR_1`, which LLMs
 * sometimes produce. Unknown tokens are left untouched. `jsonEscape` escapes each restored value
 * for use inside a JSON string, for tool-call arguments that are JSON text.
 */
export function unmask(text, vault, opts = {}) {
    if (vault.size === 0 || !text)
        return text;
    const rx = unmaskRegex(vault, opts.lenient ?? true);
    return text.replace(rx, (m, t1, n1, t2, n2) => {
        const t = t1 || t2;
        const n = n1 || n2;
        const value = vault.get(`[${t.toUpperCase()}_${n}]`);
        if (value === undefined)
            return m;
        return opts.jsonEscape ? JSON.stringify(value).slice(1, -1) : value;
    });
}
const isTokenChar = (c) => (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c === 95;
/** Unmask a streamed LLM reply chunk by chunk without ever splitting a token. */
export class StreamUnmasker {
    constructor(vault, opts = {}) {
        this.vault = vault;
        this.opts = opts;
        this.buf = "";
    }
    cut() {
        const b = this.buf;
        const n = b.length;
        const lo = Math.max(0, n - StreamUnmasker.MAX_HOLD);
        const i = b.lastIndexOf("[");
        if (i >= lo && !b.slice(i).includes("]"))
            return i;
        let j = n;
        while (j > lo && isTokenChar(b.charCodeAt(j - 1)))
            j--;
        return j;
    }
    feed(chunk) {
        this.buf += chunk;
        const c = this.cut();
        const ready = this.buf.slice(0, c);
        this.buf = this.buf.slice(c);
        return unmask(ready, this.vault, this.opts);
    }
    flush() {
        const out = unmask(this.buf, this.vault, this.opts);
        this.buf = "";
        return out;
    }
}
StreamUnmasker.MAX_HOLD = 64;
