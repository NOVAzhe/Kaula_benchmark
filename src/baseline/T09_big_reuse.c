#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int n = v ? 16777216u : 8388608u;
    unsigned int *p = (unsigned int *)malloc((size_t)n * 4);
    puts("ready"); fflush(stdout); getchar();
    unsigned int acc = 0;
    for (int r = 0; r < 16; r++) {
        for (unsigned int w = 0; w < n; w += 1024) {
            unsigned int val = (w + (unsigned int)r * 131u + acc) & 255u;
            p[w] = val;
            acc += p[w];
        }
    }
    printf("%u\n", acc);
    free(p);
    return 0;
}
