/* offline test host (built for ARM, run under qemu-arm): sher engine on a raw float32 mono/stereo file.
 * usage: qtest in.f32 out.f32 channels key=value ...   (out is interleaved stereo float32) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "engine.h"
int main(int argc, char **argv) {
    if (argc < 4) return 1;
    FILE *fi = fopen(argv[1], "rb"), *fo = fopen(argv[2], "wb"); int ch = atoi(argv[3]);
    if (!fi || !fo) return 2;
    const mpc_engine_t *e = mpc_engine(); void *s = e->create("/tmp/sher_test/data");
    for (int i = 4; i < argc; i++) { char k[64], *eq = strchr(argv[i], '='); if (!eq) continue; snprintf(k, sizeof k, "%.*s", (int)(eq - argv[i]), argv[i]); e->set_param(s, k, eq + 1); }
    for (int i = 0; i < 300; i++) { int16_t z[256] = {0}, o[256]; e->process(s, z, o, 128); }   /* past the restore guard, like vørm's warm-up */
    for (int i = 4; i < argc; i++) { char k[64], *eq = strchr(argv[i], '='); if (!eq) continue; snprintf(k, sizeof k, "%.*s", (int)(eq - argv[i]), argv[i]); e->set_param(s, k, eq + 1); }
    float buf[256]; int16_t in[256], out[256]; float of[256];
    for (;;) {
        int n = (int)fread(buf, sizeof(float), 128 * ch, fi) / ch; if (n <= 0) break;
        for (int i = 0; i < n; i++) { float l = buf[i * ch], r = ch > 1 ? buf[i * ch + 1] : l;
            int a = (int)(l * 32768.f), b = (int)(r * 32768.f); in[2*i] = a > 32767 ? 32767 : a < -32768 ? -32768 : a; in[2*i+1] = b > 32767 ? 32767 : b < -32768 ? -32768 : b; }
        for (int i = n; i < 128; i++) in[2*i] = in[2*i+1] = 0;
        e->process(s, in, out, 128);
        for (int i = 0; i < 2 * n; i++) of[i] = out[i] / 32768.f;
        fwrite(of, sizeof(float), 2 * n, fo);
    }
    e->destroy(s); fclose(fi); fclose(fo); return 0;
}
