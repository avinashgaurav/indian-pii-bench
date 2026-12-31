export class VaultError extends Error {
    constructor() {
        super(...arguments);
        this.name = "VaultError";
    }
}
export const TOKEN_RE = /^\[([A-Z][A-Z0-9_]*?)_([0-9]+)\]$/;
export const formatToken = (type, n) => `[${type}_${n}]`;
/**
 * The reversible mapping between tokens like `[AADHAAR_1]` and real values. Lives in memory;
 * the serialised form is compatible with the Python package.
 */
export class Vault {
    constructor() {
        this.byKey = new Map();
        this.values = new Map();
        this.typesByToken = new Map();
        this.keys = new Map();
        this.counters = new Map();
    }
    get size() {
        return this.values.size;
    }
    has(token) {
        return this.values.has(token);
    }
    tokens() {
        return [...this.values.keys()];
    }
    /** Get or allocate the token for a value. The token never equals text already in `avoid`. */
    tokenFor(type, canonical, original, avoid = "") {
        const k = `${type}\u0000${canonical}`;
        const existing = this.byKey.get(k);
        if (existing !== undefined)
            return existing;
        let n = this.counters.get(type) ?? 0;
        let tok;
        for (;;) {
            n++;
            tok = formatToken(type, n);
            if (!this.values.has(tok) && !avoid.includes(tok))
                break;
        }
        this.counters.set(type, n);
        this.byKey.set(k, tok);
        this.values.set(tok, original);
        this.typesByToken.set(tok, type);
        this.keys.set(tok, canonical);
        return tok;
    }
    get(token) {
        return this.values.get(token);
    }
    typeOf(token) {
        return this.typesByToken.get(token);
    }
    types() {
        return new Set(this.typesByToken.values());
    }
    clear() {
        this.byKey.clear();
        this.values.clear();
        this.typesByToken.clear();
        this.keys.clear();
        this.counters.clear();
    }
    /** Includes the real values. Treat it as sensitive data. */
    toObject() {
        return {
            version: 1,
            entries: [...this.values.entries()].map(([token, value]) => ({
                token,
                type: this.typesByToken.get(token),
                key: this.keys.get(token),
                value,
            })),
            counters: Object.fromEntries(this.counters),
        };
    }
    toJSON() {
        return this.toObject();
    }
    static fromObject(data) {
        const d = data;
        if (!d || typeof d !== "object" || d.version !== 1)
            throw new VaultError("unsupported vault format");
        if (!Array.isArray(d.entries))
            throw new VaultError("corrupt vault");
        const v = new Vault();
        for (const e of d.entries) {
            if (!e ||
                typeof e.token !== "string" ||
                typeof e.type !== "string" ||
                typeof e.key !== "string" ||
                typeof e.value !== "string")
                throw new VaultError("corrupt vault");
            if (!TOKEN_RE.test(e.token))
                throw new VaultError(`bad token ${JSON.stringify(e.token)}`);
            v.byKey.set(`${e.type}\u0000${e.key}`, e.token);
            v.values.set(e.token, e.value);
            v.typesByToken.set(e.token, e.type);
            v.keys.set(e.token, e.key);
        }
        for (const [k, n] of Object.entries(d.counters ?? {}))
            v.counters.set(k, Number(n));
        return v;
    }
    static fromJSON(text) {
        let data;
        try {
            data = JSON.parse(text);
        }
        catch {
            throw new VaultError("vault is not valid JSON");
        }
        return Vault.fromObject(data);
    }
}
Vault.VERSION = 1;
