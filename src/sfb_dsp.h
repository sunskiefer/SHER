/* Dual-filter core modelled on measurements of vørm fb01 0.29.3 (see data/MEASUREMENTS.md).
 * Own code. Mono in, two outputs (Out1, Main). Runs its nonlinear part at 2x the host rate. */
#pragma once

typedef struct {
    /* knob values as on the panel */
    float input;              /* 0..10 */
    float freq1, reso1, lbh1, corr1, env1;   /* 1..10, 1..10, 0..10, 0..10, -1..1 */
    float freq2, reso2, lbh2, corr2, env2;
    int   harmonics;          /* 0 = FREE, 1..11 ratios */
    float par_ser;            /* 0..10 */
    float out1_to_main;       /* 0..1 */
    float byp_eff;            /* 0..10, 10 = all effect */
    float lfo_speed, lfo_depth;          /* 0..10, -10..10 */
    float adsr_time, adsr_sens;          /* 0..10, -5..5 */
    float ar_time;                       /* 0..10 */
    int   ar_on;                         /* VCA follows AR when 1, open when 0 */
    float trig_db;                       /* audio trigger threshold, dBFS after input gain */
} sfb_params;

typedef struct {
    float ic1, ic2, bp;       /* SVF state */
    float lp1;                /* output pole */
    float sc;                 /* serial feed low-cut state */
} sfb_filter;

typedef struct {
    float fs, fs2;            /* host and oversampled rates */
    float up[2][4], dn[2][4]; /* 2x resampler biquad states */
    float ub[2][5], db[2][5]; /* their coefficients */
    float dc;                 /* input stage output-DC follower */
    sfb_filter f1, f2;
    float mdc;                /* main stage DC block */
    float lfo_ph;
    float env, env_stage;     /* ADSR: value, stage 0 idle 1 attack 2 decay 3 sustain 4 release */
    float ar;                 /* AR VCA gain */
    float trig_lvl;           /* trigger detector */
    int   gate;
} sfb_state;

void sfb_init(sfb_state *s, float fs);
/* in: mono input; out1/main: outputs (may alias nothing); n frames at fs */
void sfb_process(sfb_state *s, const sfb_params *p, const float *in, float *out1, float *main_out, int n);
