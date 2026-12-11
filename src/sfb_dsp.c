/* Dual-filter core. Every constant comes from sfb_tables.h (measured/fitted); see data/MEASUREMENTS.md.
 * Mirrors model/sfb_model.py: input gain -> asymmetric tanh stage with output-DC bias feedback ->
 * two TPT state-variable filters whose damping falls with level (k = d0 - r*S(bp)) -> L/B/H + correction mix ->
 * output pole -> PAR/SER + Out1->Main -> Main valve stage -> DC block -> AR VCA -> BYP/EFF. */
#include <math.h>
#include <string.h>
#include "sfb_dsp.h"
#include "sfb_tables.h"

#define OS 2
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }

static float interp(const float *xs, const float *ys, int n, float x) {
    if (x <= xs[0]) return ys[0];
    for (int i = 1; i < n; i++)
        if (x <= xs[i]) { float t = (x - xs[i-1]) / (xs[i] - xs[i-1]); return ys[i-1] + t * (ys[i] - ys[i-1]); }
    return ys[n-1];
}

/* filter tables are [cut 1..10][res 1..7]; cut interpolates in log for f0/g/fp, linear otherwise */
typedef struct { float f0, k, g, kb, kh, fp; } fparams;
static float tab(const float *t, int ci, int ri) { return t[ci * 7 + ri]; }
static void filter_params(float cut, float res, fparams *o) {
    float c = clampf(cut, 1.f, 10.f) - 1.f; int ci = (int)c; if (ci > 8) ci = 8; float cf = c - ci;
    float r = clampf(res, 1.f, 10.f), rr = (r > 7.f ? 7.f : r) - 1.f; int ri = (int)rr; if (ri > 5) ri = 5; float rf = rr - ri;
    #define CI(T, R, LOG) (LOG ? expf(logf(tab(T,ci,R)) * (1-cf) + logf(tab(T,ci+1,R)) * cf) : tab(T,ci,R) * (1-cf) + tab(T,ci+1,R) * cf)
    o->f0 = CI(F1_F0, ri, 1) * (1-rf) + CI(F1_F0, ri+1, 1) * rf;
    o->g  = CI(F1_G,  ri, 1) * (1-rf) + CI(F1_G,  ri+1, 1) * rf;
    o->fp = CI(F1_FP, ri, 1) * (1-rf) + CI(F1_FP, ri+1, 1) * rf;
    o->kb = CI(F1_KB, ri, 0) * (1-rf) + CI(F1_KB, ri+1, 0) * rf;
    o->kh = CI(F1_KH, ri, 0) * (1-rf) + CI(F1_KH, ri+1, 0) * rf;
    float iq0 = 1.f / CI(F1_Q, ri, 0), iq1 = 1.f / CI(F1_Q, ri+1, 0);
    o->k = iq0 * (1-rf) + iq1 * rf;
    if (r > 7.f) {   /* top of the knob: fitted damping, negative from 9 (self-oscillation) */
        float d7 = 1.f / CI(F1_Q, 6, 0), xs[4] = {7, 8, 9, 10}, ys[4] = {d7, RES_D8, RES_D9, RES_D10};
        o->k = interp(xs, ys, 4, r);
    }
    #undef CI
}

static void mix_weights(float lbh, float bb, float *wl, float *wb, float *wh) {
    lbh = clampf(lbh, 0, 10); bb = clampf(bb, 0, 10);
    if (lbh <= 5) { *wl = 1 - lbh / 5; *wb = lbh / 5; *wh = 0; } else { *wl = 0; *wb = 1 - (lbh - 5) / 5; *wh = (lbh - 5) / 5; }
    if (bb > 5) { float c = (bb - 5) / 5; *wl += c; *wb -= c; *wh += c; } else *wb -= (5 - bb) / 5;
}

/* one oversampled step of a filter; returns the core output (before the output pole) */
static inline float svf_step(sfb_filter *f, float x, float g, float kmin, float a_sat, float kb, float kh,
                             float wl, float wb, float wh, float leak) {
    float av = a_sat * f->bp, S = fabsf(av) < 1e-9f ? 1.f : tanhf(av) / av;
    float r = RES_D0 - kmin, k = RES_D0 - r * S;
    float a1 = 1.f / (1.f + g * (g + k)), a2 = g * a1, a3 = g * a2;
    float v3 = x - f->ic2, v1 = a1 * f->ic1 + a2 * v3, v2 = f->ic2 + a2 * f->ic1 + a3 * v3;
    f->ic1 = 2 * v1 - f->ic1; f->ic2 = 2 * v2 - f->ic2;
    float hp = x - k * v1 - v2; f->bp = v1;
    return (wl - leak) * v2 + wb * kb * v1 + wh * kh * hp;
}

static void lp_coefs(float *b, float fs, float fc, float q) {   /* RBJ low-pass: b0 b1 b2 a1 a2 */
    float w = 2 * (float)M_PI * fc / fs, c = cosf(w), al = sinf(w) / (2 * q), a0 = 1 + al;
    b[0] = (1 - c) / 2 / a0; b[1] = (1 - c) / a0; b[2] = b[0]; b[3] = -2 * c / a0; b[4] = (1 - al) / a0;
}
static inline float bq(const float *b, float *z, float x) {   /* transposed direct form II */
    float y = b[0] * x + z[0]; z[0] = b[1] * x - b[3] * y + z[1]; z[1] = b[2] * x - b[4] * y; return y;
}

void sfb_init(sfb_state *s, float fs) {
    memset(s, 0, sizeof *s);
    s->fs = fs; s->fs2 = fs * OS;
    /* 4th-order Butterworth at 0.45*fs (two biquads) for up- and down-sampling */
    lp_coefs(s->ub[0], s->fs2, 0.45f * fs, 0.5412f); lp_coefs(s->ub[1], s->fs2, 0.45f * fs, 1.3066f);
    memcpy(s->db, s->ub, sizeof s->ub);
}

static inline float fast_tan_pi(float x) { return tanf((float)M_PI * x); }

void sfb_process(sfb_state *s, const sfb_params *p, const float *in, float *out1, float *main_out, int n) {
    const float fs2 = s->fs2;
    float gin = powf(10.f, interp(IN_KNOB, IN_DB, 12, p->input) / 20.f);
    fparams a, b; filter_params(p->freq1, p->reso1, &a);
    float f2cut = p->freq2, f2res = p->reso2;
    filter_params(f2cut, f2res, &b);
    if (p->harmonics > 0 && p->harmonics < 12) b.f0 = a.f0 * HARM_RATIO[p->harmonics];
    int ci = (int)clampf(roundf(f2cut), 1, 10) - 1, ri = (int)clampf(roundf(f2res), 1, 7) - 1;
    float g2 = powf(10.f, F2_GAIN_DB[ci * 7 + ri] / 20.f), leak2 = powf(10.f, F2_LEAK_DB[ci * 7 + ri] / 20.f);
    float wl1, wb1, wh1, wl2, wb2, wh2; mix_weights(p->lbh1, p->corr1, &wl1, &wb1, &wh1); mix_weights(p->lbh2, p->corr2, &wl2, &wb2, &wh2);
    float pser = clampf(p->par_ser / 10.f, 0, 1), o1m = clampf(p->out1_to_main, 0, 1), wet = clampf(p->byp_eff / 10.f, 0, 1);
    float dc_c = 1 - expf(-2 * (float)M_PI * 5.f / fs2), sc_c = 1 - expf(-2 * (float)M_PI * 10.f / fs2);
    float p1c = 1 - expf(-2 * (float)M_PI * a.fp / fs2), p2c = 1 - expf(-2 * (float)M_PI * b.fp / fs2);
    float lfo_hz = interp(LFO_KNOB, LFO_HZ, 14, p->lfo_speed), lfo_oct = LFO_OCT_PER_UNIT * p->lfo_depth;
    float att = interp(ADSR_KNOB, ADSR_ATT_S, 9, p->adsr_time), dec = 0.04f + 0.036f * p->adsr_time, rel = 0.04f;
    float sus = p->adsr_sens / 5.f;   /* -1..1: negative sustain goes below the base cutoff */
    float ar_att = interp(AR_KNOB, AR_ATT_S, 9, p->ar_time), ar_rel = 0.015f;
    float thr = powf(10.f, p->trig_db / 20.f), trig_c = 1 - expf(-1.f / (0.005f * s->fs));
    float a1s = RES_ASAT, a2s = RES_ASAT * F2_ASAT_SCALE;

    for (int i = 0; i < n; i++) {
        float x = in[i] * gin;
        /* audio trigger (after input gain) for ADSR and AR */
        float ax = fabsf(x); s->trig_lvl += trig_c * (ax - s->trig_lvl);
        int gate = s->trig_lvl > thr;
        if (gate && !s->gate) s->env_stage = 1;
        if (!gate && s->gate) s->env_stage = 4;
        s->gate = gate;
        /* ADSR (runs at host rate) */
        float dt = 1.f / s->fs;
        if (s->env_stage == 1) { s->env += dt / att; if (s->env >= 1) { s->env = 1; s->env_stage = 2; } }
        else if (s->env_stage == 2) { s->env += (sus - s->env) * dt / dec * 4.6f; if (fabsf(s->env - sus) < 1e-3f) s->env_stage = 3; }
        else if (s->env_stage == 4) { s->env += (0 - s->env) * dt / rel * 4.6f; if (fabsf(s->env) < 1e-4f) { s->env = 0; s->env_stage = 0; } }
        /* AR VCA */
        float ar_t = gate ? 1.f : 0.f;
        if (p->ar_on) s->ar += (ar_t - s->ar) * (dt / (ar_t > s->ar ? ar_att : ar_rel)) * 4.6f; else s->ar = 1.f;
        /* LFO: triangle */
        s->lfo_ph += lfo_hz * dt; if (s->lfo_ph >= 1) s->lfo_ph -= 1;
        float tri = 4.f * fabsf(s->lfo_ph - 0.5f) - 1.f;
        float m1 = lfo_oct * tri + ENV_OCT_FULL * p->env1 * s->env;
        float m2 = lfo_oct * tri + ENV_OCT_FULL * p->env2 * s->env;
        float fc1 = clampf(a.f0 * exp2f(m1), 10.f, 0.45f * fs2), fc2 = clampf(b.f0 * exp2f(p->harmonics ? m1 : m2), 10.f, 0.45f * fs2);
        float g1 = fast_tan_pi(fc1 / fs2), g2c = fast_tan_pi(fc2 / fs2);
        float o1acc = 0, mainacc = 0;
        for (int k = 0; k < OS; k++) {
            float u = bq(s->ub[1], s->up[1], bq(s->ub[0], s->up[0], k == 0 ? x * OS : 0.f));
            /* input stage: asymmetric tanh, bias follows the output's DC */
            float v = u + SAT_B - SAT_KFB * s->dc, C = v >= 0 ? SAT_CP : SAT_CN, C0 = SAT_B >= 0 ? SAT_CP : SAT_CN;
            float o = C * tanhf(v / C) - C0 * tanhf(SAT_B / C0);
            s->dc += dc_c * (o - s->dc);
            float sat = SAT_OG * o;
            /* filter 1 */
            float c1 = a.g * svf_step(&s->f1, sat, g1, a.k, a1s, a.kb, a.kh, wl1, wb1, wh1, 0.f);
            s->f1.lp1 += p1c * (c1 - s->f1.lp1);
            float out1v = s->f1.lp1;
            /* SER feed: half of F1 core, ~10 Hz low-cut */
            s->f1.sc += sc_c * (c1 - s->f1.sc);
            float f2in = (1 - pser) * sat + pser * SER_GAIN * (c1 - s->f1.sc);
            float c2 = b.g * svf_step(&s->f2, f2in * g2, g2c, b.k, a2s, b.kb, b.kh, wl2, wb2, wh2, leak2);
            s->f2.lp1 += p2c * (c2 - s->f2.lp1);
            float m = s->f2.lp1 + o1m * O1M_GAIN * (1 - pser) * out1v;
            /* Main valve stage (strong 2nd harmonic), DC block */
            float vv = MAIN_G * m / 1.2135f;   /* 10^(1.68/20): stage fitted without F2's gain */
            float mv = MAIN_GO * MAIN_C * (tanhf((vv + MAIN_B) / MAIN_C) - tanhf(MAIN_B / MAIN_C));
            s->mdc += dc_c * (mv - s->mdc); mv -= s->mdc;
            o1acc = bq(s->db[1], s->dn[1], bq(s->db[0], s->dn[0], out1v));
            mainacc = bq(s->db[1], s->dn[1] + 2, bq(s->db[0], s->dn[0] + 2, mv));
        }
        float vca = s->ar;
        out1[i] = (1 - wet) * in[i] + wet * o1acc * vca;
        main_out[i] = (1 - wet) * in[i] + wet * mainacc * vca;
    }
}
