/* SHER: Force / MPC OS VST2 effect (mpc-vst-plugins wrapper). Glue between the wrapper and the sound core:
 * parameters, the factory bank plus unlimited user presets, header readouts and the EFF ON lamp.
 * Own code, PolyForm Noncommercial 1.0.0. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <sys/stat.h>
#include "engine.h"
#include "sher_dsp.h"
#include "sher_keys.h"
#include "sher_presets.h"     /* NFACTORY, NFV, FKEY[], FNAME[], FVAL[][] */

#define SR 44100.0f
#define NPRESET_MAX 9999      /* factory + user; the PRESET parameter runs 0..9998 */
#define NUSER_MAX (NPRESET_MAX - NFACTORY)
#define NAMELEN 24
#define DEFAULT_DIR "/sdcard/Synths/L'Cronx - VST - SHER"

typedef struct {
    float v[K_COUNT];
    sher_core core;
    sher_params prm;
    unsigned char pend[K_COUNT]; int pend_scan;
    int sel, nuser, blocks; char path[512];
    unsigned long long frames;   /* audio frames processed: the clock for the debounce below */
    unsigned long long t_arrow, t_pre, t_page; float last_trig[16];
    unsigned rev;   /* display_rev: bumped whenever the engine moves a value by itself (preset load, page, tiles) */
    char (*uname)[NAMELEN + 1]; float (*uval)[NFV];
    pthread_mutex_t plock;
    float last_eff;
} sher_t;

static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline int iv(const sher_t *m, int k) { return (int)lrintf(m->v[k]); }

/* ---- presets ---- */
static int ps_total(const sher_t *m) { return NFACTORY + m->nuser; }
static const float *ps_vals(const sher_t *m, int n) { return n < NFACTORY ? FVAL[n] : m->uval[n - NFACTORY]; }
static void ps_label(const sher_t *m, int n, char *b, int len) { snprintf(b, len, "%s", n < NFACTORY ? FNAME[n] : m->uname[n - NFACTORY]); }
static void ps_mark_all(sher_t *m) { for (int i = 0; i < NFV; i++) m->pend[FKEY[i]] = 1; m->pend[K_PRESET] = m->pend[K_PRESET_NAME] = 1; m->pend_scan = 0; }
static void ps_apply(sher_t *m, int n) {
    if (n < 0 || n >= ps_total(m)) return;
    const float *pv = ps_vals(m, n);
    for (int i = 0; i < NFV; i++) m->v[FKEY[i]] = pv[i];
    m->sel = n; ps_mark_all(m);
}
static int ps_same(const sher_t *m, int n) {
    const float *pv = ps_vals(m, n);
    for (int i = 0; i < NFV; i++) if (fabsf(m->v[FKEY[i]] - pv[i]) > 1e-3f * (1 + fabsf(pv[i]))) return 0;
    return 1;
}
static void ps_file_write(sher_t *m) {
    if (!m->path[0]) return;
    char tmp[560]; snprintf(tmp, sizeof tmp, "%s.new", m->path);
    FILE *f = fopen(tmp, "w"); if (!f) return;
    fprintf(f, "#SHER user presets v1:");                       /* key list: a later version can map old files */
    for (int i = 0; i < NFV; i++) fprintf(f, " %s", KEYS[FKEY[i]]);
    fprintf(f, "\n");
    for (int u = 0; u < m->nuser; u++) {
        fprintf(f, "%s\t", m->uname[u]);
        for (int i = 0; i < NFV; i++) fprintf(f, "%g%c", m->uval[u][i], i + 1 < NFV ? ' ' : '\n');
    }
    fclose(f); rename(tmp, m->path);
}
static void ps_file_read(sher_t *m) {
    if (!m->path[0]) return;
    FILE *f = fopen(m->path, "r"); if (!f) return;
    char *line = malloc(16384);
    int map[512], nmap = 0;                                    /* file column -> FKEY index */
    while (line && m->nuser < NUSER_MAX && fgets(line, 16384, f)) {
        if (line[0] == '#') {
            char *q = strchr(line, ':'); nmap = 0;
            for (char *t = q ? strtok(q + 1, " \n") : NULL; t && nmap < 512; t = strtok(NULL, " \n")) {
                int idx = -1; for (int i = 0; i < NFV; i++) if (!strcmp(t, KEYS[FKEY[i]])) idx = i;
                map[nmap++] = idx;
            }
            continue;
        }
        char *tab = strchr(line, '\t'); if (!tab) continue;
        *tab = 0; char *q = tab + 1; float vals[NFV];
        for (int i = 0; i < NFV; i++) vals[i] = KDEF[FKEY[i]];
        int cols = nmap ? nmap : NFV;
        for (int c = 0; c < cols; c++) {
            char *e; float x = strtof(q, &e); if (e == q) break; q = e;
            int idx = nmap ? map[c] : c; if (idx >= 0) vals[idx] = x;
        }
        snprintf(m->uname[m->nuser], NAMELEN + 1, "%s", line);
        memcpy(m->uval[m->nuser], vals, sizeof vals); m->nuser++;
    }
    free(line); fclose(f);
}
static void ps_save_new(sher_t *m) {
    if (m->nuser >= NUSER_MAX) return;
    int u = m->nuser++;
    snprintf(m->uname[u], NAMELEN + 1, "USER %03d", u + 1);
    for (int i = 0; i < NFV; i++) m->uval[u][i] = m->v[FKEY[i]];
    m->sel = NFACTORY + u; ps_file_write(m); ps_mark_all(m);
}
static void ps_overwrite(sher_t *m) {
    if (m->sel < NFACTORY) return;
    int u = m->sel - NFACTORY;
    for (int i = 0; i < NFV; i++) m->uval[u][i] = m->v[FKEY[i]];
    ps_file_write(m); ps_mark_all(m);
}
static void ps_delete(sher_t *m) {
    if (m->sel < NFACTORY) return;
    int u = m->sel - NFACTORY;
    for (int j = u; j + 1 < m->nuser; j++) { memcpy(m->uname[j], m->uname[j + 1], NAMELEN + 1); memcpy(m->uval[j], m->uval[j + 1], sizeof m->uval[j]); }
    m->nuser--; if (m->sel >= ps_total(m)) m->sel = ps_total(m) - 1;
    ps_file_write(m); ps_mark_all(m);
}

/* ---- engine ---- */
static void *eng_create(const char *dir) {
    sher_t *m = calloc(1, sizeof *m);
    if (!m) return NULL;
    m->uname = calloc(NUSER_MAX, sizeof *m->uname); m->uval = calloc(NUSER_MAX, sizeof *m->uval);
    /* user presets live in <plugin folder>/user, which the installer keeps across updates */
    char ud[480]; snprintf(ud, sizeof ud, "%s/user", dir && dir[0] ? dir : DEFAULT_DIR);
    if (dir && dir[0]) { char *sl = strrchr(ud, '/'); if (sl) { *sl = 0; sl = strrchr(ud, '/'); if (sl) snprintf(sl, sizeof ud - (size_t)(sl - ud), "/user"); } }
    mkdir(ud, 0755);
    snprintf(m->path, sizeof m->path, "%s/user_presets.txt", ud);
    if (m->uname && m->uval) ps_file_read(m); else m->path[0] = 0;
    pthread_mutex_init(&m->plock, NULL);
    for (int i = 0; i < K_COUNT; i++) m->v[i] = KDEF[i];
    sher_init(&m->core, SR);
    m->last_eff = -1;
    return m;
}
static void eng_destroy(void *p) {
    sher_t *m = p; if (!m) return;
    pthread_mutex_destroy(&m->plock);
    free(m->uname); free(m->uval); free(m);
}
static void eng_midi(void *p, const uint8_t *msg, int len) { sher_t *m = p; if (m) sher_midi(&m->core, msg, len); }

static void mark_tiles(sher_t *m);
static void eng_set(void *p, const char *key, const char *val) {
    sher_t *m = p; float x = (float)atof(val);
    if (!strcmp(key, "preset")) {
        int n = (int)(x + .5f); if (n < 0) n = 0; if (n >= ps_total(m)) n = ps_total(m) - 1;
        /* the wheel, a Q-Link or a drag: whatever size the move, one preset per move, and at most one per 120 ms
         * (a Q-Link turn or a touch sends bursts). A big jump (a saved track restoring, automation) lands as sent. */
        if (m->blocks > 200 && n != m->sel && abs(n - m->sel) <= 24) {
            if (m->frames - m->t_pre < 44100ull * 120 / 1000) { mark_tiles(m); return; }
            n = m->sel + (n > m->sel ? 1 : -1);
        }
        m->t_pre = m->frames;
        /* the host sets every parameter when it restores a saved track, before audio runs: only a running instance loads
         * the preset, so a restore keeps the knob values the track was saved with */
        if (m->blocks > 200 && n != m->sel) ps_apply(m, n); else m->sel = n;
        m->v[K_PS_PAGE] = (float)(m->sel / 12);
        mark_tiles(m); return;
    }
    if (!strncmp(key, "pl_", 3) && key[3] >= '1' && key[3] <= '9') {            /* a preset tile: load page*12 + n */
        int n = atoi(key + 3); if (n < 1 || n > 12) return;
        int idx = (int)lrintf(m->v[K_PS_PAGE]) * 12 + n - 1;
        if (x > 0.5f && idx < ps_total(m)) { pthread_mutex_lock(&m->plock); ps_apply(m, idx); pthread_mutex_unlock(&m->plock); mark_tiles(m); }
        return;
    }
    if (!strcmp(key, "ps_page")) {
        int maxp = (ps_total(m) - 1) / 12, cur = (int)lrintf(m->v[K_PS_PAGE]), n = (int)lrintf(clampf(roundf(x), 0, (float)maxp));
        if (n != cur && abs(n - cur) <= 8) {          /* one page per move, at most one per 120 ms */
            if (m->frames - m->t_page < 44100ull * 120 / 1000) { mark_tiles(m); return; }
            n = cur + (n > cur ? 1 : -1);
        }
        m->t_page = m->frames; m->v[K_PS_PAGE] = (float)n; mark_tiles(m); return;
    }
    {   /* the arrows and page buttons: act on a press only, and at most one press per 250 ms, so a held finger,
         * a touch that bounces or the host echoing the button back can never step more than once */
        static const char *const TRG[] = {"ps_prev", "ps_next", "ps_prev10", "ps_next10", "ps_page_prev", "ps_page_next"};
        for (int t = 0; t < 6; t++) if (!strcmp(key, TRG[t])) {
            m->last_trig[t] = x > 0.5f ? 1.f : 0.f;
            if (x <= 0.5f) return;
            if (m->frames - m->t_arrow < 44100ull * 250 / 1000) return;   /* time only: a lost release can't lock the button */
            m->t_arrow = m->frames; break;
        }
    }
    if (x > 0.5f) {
        /* the arrows and page buttons are plain triggers handled here, one move per press */
        int did = 1, d = 0, pg = 0;
        if (!strcmp(key, "ps_prev")) d = -1; else if (!strcmp(key, "ps_next")) d = 1;
        else if (!strcmp(key, "ps_prev10")) d = -10; else if (!strcmp(key, "ps_next10")) d = 10;
        else if (!strcmp(key, "ps_page_prev")) pg = -1; else if (!strcmp(key, "ps_page_next")) pg = 1;
        pthread_mutex_lock(&m->plock);
        if (d) {
            int t = ps_total(m), n = m->sel + d; if (n < 0) n = 0; if (n > t - 1) n = t - 1;
            if (n != m->sel) ps_apply(m, n);
            m->v[K_PS_PAGE] = (float)(m->sel / 12);
        } else if (pg) {
            int maxp = (ps_total(m) - 1) / 12; m->v[K_PS_PAGE] = clampf(m->v[K_PS_PAGE] + pg, 0, (float)maxp);
        } else if (!strcmp(key, "ps_save")) ps_save_new(m); else if (!strcmp(key, "ps_over")) ps_overwrite(m); else if (!strcmp(key, "ps_del")) ps_delete(m); else did = 0;
        pthread_mutex_unlock(&m->plock);
        if (did) { mark_tiles(m); return; }
    }
    if (!strcmp(key, "ps_prev") || !strcmp(key, "ps_next") || !strcmp(key, "ps_prev10") || !strcmp(key, "ps_next10") ||
        !strcmp(key, "ps_page_prev") || !strcmp(key, "ps_page_next") || !strcmp(key, "ps_save") || !strcmp(key, "ps_over") || !strcmp(key, "ps_del"))
        return;   /* the release (0) of a trigger does nothing */
    for (int i = 0; i < K_COUNT; i++) if (!strcmp(key, KEYS[i])) {
        x = clampf(x, KMIN[i], KMAX[i]);
#ifndef SHER_RAW_OPTS
        if (KREV[i]) x = KMAX[i] - roundf(x);   /* the host lists a vertical switch bottom-to-top */
#endif
        m->v[i] = x; return;
    }
}

static void mark_tiles(sher_t *m) {
    m->rev++;
    for (int i = 0; i < 12; i++) m->pend[K_PL_1 + i] = 1;
    m->pend[K_PS_PAGE] = m->pend[K_PS_PAGE_TXT] = m->pend[K_PRESET] = m->pend[K_PRESET_NAME] = 1; m->pend_scan = 0;
}
static void fmt_freq(float hz, char *b, int n) {
    if (hz >= 1000) snprintf(b, n, "FREQ 1 \xc2\xb7 %.2f kHz", hz / 1000); else snprintf(b, n, "FREQ 1 \xc2\xb7 %.0f Hz", hz);
}
static int eng_get(void *p, const char *key, char *buf, int n) {
    sher_t *m = p;
    if (!strcmp(key, "display_rev")) { snprintf(buf, n, "%u", m->rev); return (int)strlen(buf); }
    if (!strcmp(key, "preset")) { snprintf(buf, n, "%d", m->sel); return (int)strlen(buf); }
    if (!strcmp(key, "preset_name")) {
        char b[NAMELEN + 2]; int sel = m->sel < ps_total(m) ? m->sel : 0, show = sel, star = 0;
        if (!ps_same(m, sel)) {
            int hit = -1; for (int j = 0; j < NFACTORY && hit < 0; j++) if (ps_same(m, j)) hit = j;
            if (hit >= 0) show = hit; else star = 1;
        }
        ps_label(m, show, b, sizeof b);
        snprintf(buf, n, "%d  %s%s", show + 1, b, star ? "*" : ""); return (int)strlen(buf);
    }
    if (!strncmp(key, "pl_", 3) && key[3] >= '1' && key[3] <= '9') {
        int slot = atoi(key + 3); const char *on = strstr(key, "_on");
        int idx = (int)lrintf(m->v[K_PS_PAGE]) * 12 + slot - 1;
        if (on) { snprintf(buf, n, "%d", idx == m->sel ? 1 : 0); return (int)strlen(buf); }
        if (idx >= ps_total(m)) { snprintf(buf, n, " "); return 1; }
        char b[NAMELEN + 2]; ps_label(m, idx, b, sizeof b);
        snprintf(buf, n, "%d  %s", idx + 1, b); return (int)strlen(buf);
    }
    if (!strcmp(key, "ps_page")) { snprintf(buf, n, "%d", (int)lrintf(m->v[K_PS_PAGE])); return (int)strlen(buf); }
    if (!strcmp(key, "ps_page_txt")) { snprintf(buf, n, "PAGE %d / %d", (int)lrintf(m->v[K_PS_PAGE]) + 1, (ps_total(m) - 1) / 12 + 1); return (int)strlen(buf); }
    if (!strcmp(key, "hdr_freq")) { fmt_freq(m->core.fc1_disp > 0 ? m->core.fc1_disp : 1000, buf, n); return (int)strlen(buf); }
    if (!strcmp(key, "hdr_in")) {
        float db = 20 * log10f(m->core.meter_in + 1e-9f);
        if (db < -60) snprintf(buf, n, "IN -inf dB"); else snprintf(buf, n, "IN %.1f dB", db);
        return (int)strlen(buf);
    }
    for (int i = 0; i < K_COUNT; i++) if (!strcmp(key, KEYS[i])) {
        float x = m->v[i];
#ifndef SHER_RAW_OPTS
        if (KREV[i]) x = KMAX[i] - roundf(x);
#endif
        snprintf(buf, n, "%g", x); return (int)strlen(buf);
    }
    return 0;
}
/* tells the wrapper which parameters a preset load (or the EFF ON lamp) moved, so the screen follows (one key per call) */
int mpc_engine_changed(void *p, char *key, int len) {
    sher_t *m = p; if (!m) return 0;
    for (; m->pend_scan < K_COUNT; m->pend_scan++)
        if (m->pend[m->pend_scan]) { m->pend[m->pend_scan] = 0; snprintf(key, len, "%s", KEYS[m->pend_scan]); m->pend_scan++; return 1; }
    m->pend_scan = 0;
    return 0;
}

static void load_params(sher_t *m) {
    sher_params *q = &m->prm; const float *v = m->v;
    q->input = v[K_INPUT]; q->fm = v[K_FM]; q->trig = v[K_TRIG]; q->adsr_a = v[K_ADSR_A]; q->adsr_d = v[K_ADSR_D];
    q->adsr_s = v[K_ADSR_S]; q->adsr_r = v[K_ADSR_R]; q->fol_sens = v[K_FOL_SENS]; q->lfo_speed = v[K_LFO_SPEED];
    q->lfo_depth = v[K_LFO_DEPTH]; q->am = v[K_AM]; q->ar_a = v[K_AR_A]; q->ar_r = v[K_AR_R]; q->par_ser = v[K_PAR_SER];
    q->byp_eff = v[K_BYP_EFF];
    q->f1_freq = v[K_F1_FREQ]; q->f1_env = v[K_F1_ENV]; q->f1_reso = v[K_F1_RESO]; q->f1_lbh = v[K_F1_LBH]; q->f1_corr = v[K_F1_CORR];
    q->f2_freq = v[K_F2_FREQ]; q->f2_env = v[K_F2_ENV]; q->f2_reso = v[K_F2_RESO]; q->f2_lbh = v[K_F2_LBH]; q->f2_corr = v[K_F2_CORR];
    q->harm = iv(m, K_HARM); q->hi_eq = iv(m, K_HI_EQ); q->sens_lim = iv(m, K_SENS_LIM); q->transpose = iv(m, K_TRANSPOSE);
    q->track = iv(m, K_TRACK); q->fm_src_sh = iv(m, K_FM_SRC_SH); q->ar_trig = iv(m, K_AR_TRIG);
    q->mod_src = iv(m, K_MOD_SRC); q->a_rng = iv(m, K_A_RNG); q->d_rng = iv(m, K_D_RNG); q->r_rng = iv(m, K_R_RNG);
    q->cont_t = iv(m, K_CONT_T); q->adsr_fast = iv(m, K_ADSR_FAST); q->ar_on = iv(m, K_AR_ON); q->ar_fast = iv(m, K_AR_FAST);
    q->audio_adsr = iv(m, K_AUDIO_ADSR); q->audio_ar = iv(m, K_AUDIO_AR); q->fol_src = iv(m, K_FOL_SRC); q->trig_src = iv(m, K_TRIG_SRC);
    q->fm_src = iv(m, K_FM_SRC); q->fm_bus = iv(m, K_FM_BUS); q->am_src = iv(m, K_AM_SRC); q->am_bus = iv(m, K_AM_BUS);
    q->lfo_sync = iv(m, K_LFO_SYNC);
    q->trim = v[K_TRIM]; q->noise = v[K_NOISE]; q->hum = v[K_HUM]; q->fm_bleed = v[K_FM_BLEED]; q->fm_sc = v[K_FM_SC];
    q->am_sc = v[K_AM_SC]; q->lfo_bleed = v[K_LFO_BLEED]; q->a2spd = v[K_A2SPD]; q->a2dep = v[K_A2DEP]; q->fol_a = v[K_FOL_A];
    q->fol_r = v[K_FOL_R]; q->fol_focus = v[K_FOL_FOCUS]; q->out1_main = v[K_OUT1_MAIN]; q->asym = v[K_ASYM];
    q->wet = v[K_WET]; q->output = v[K_OUTPUT]; q->eq_low = v[K_EQ_LOW]; q->eq_mid = v[K_EQ_MID]; q->eq_hi = v[K_EQ_HI];
    q->eq_lof = v[K_EQ_LOF]; q->eq_hif = v[K_EQ_HIF]; q->width = v[K_WIDTH]; q->ceiling = v[K_CEILING];
    q->character = iv(m, K_CHARACTER); q->voicing = iv(m, K_VOICING); q->outputs = iv(m, K_OUTPUTS); q->quality = iv(m, K_QUALITY);
    q->eco = iv(m, K_ECO); q->safety = iv(m, K_SAFETY); q->mono_in = iv(m, K_MONO_IN); q->stereo_in = iv(m, K_STEREO_IN);
    q->stereo_out = iv(m, K_STEREO_OUT); q->curve = iv(m, K_CURVE); q->pre_eq = iv(m, K_PRE_EQ); q->power = iv(m, K_POWER);
}

static void eng_process(void *p, const int16_t *in, int16_t *out, int frames) {
    sher_t *m = p;
    float il[128], ir[128], ol[128], orr[128];
    if (frames > 128) frames = 128;
    for (int i = 0; i < frames; i++) { il[i] = in[2 * i] * (1.f / 32768.f); ir[i] = in[2 * i + 1] * (1.f / 32768.f); }
    load_params(m);
    sher_process(&m->core, &m->prm, il, ir, ol, orr, frames);
    for (int i = 0; i < frames; i++) {
        float l = clampf(ol[i] * 32768.f, -32768.f, 32767.f), r = clampf(orr[i] * 32768.f, -32768.f, 32767.f);
        out[2 * i] = (int16_t)lrintf(l); out[2 * i + 1] = (int16_t)lrintf(r);
    }
    if (m->blocks < 1000000) m->blocks++;
    m->frames += (unsigned long long)frames;
    /* EFF ON lamp: effect engaged (power on and some effect in the mix) */
    float eff = (m->v[K_POWER] < 0.5f && m->v[K_BYP_EFF] > 0.05f) ? 1.f : 0.f;
    if (eff != m->last_eff) { m->last_eff = eff; m->v[K_EFF_ON] = eff; m->pend[K_EFF_ON] = 1; m->rev++; }
}
static void eng_render(void *p, int16_t *out, int frames) { (void)p; memset(out, 0, (size_t)frames * 4); }
static void eng_song_pos(void *p, double ppq, double bpm, int playing, int frames) {
    sher_t *m = p; (void)ppq; (void)playing; (void)frames;
    if (bpm > 20 && bpm < 400) m->core.bpm = bpm;
}
static const mpc_engine_t E = { eng_create, eng_destroy, eng_midi, eng_set, eng_get, eng_render, eng_process, eng_song_pos };
const mpc_engine_t *mpc_engine(void) { return &E; }
