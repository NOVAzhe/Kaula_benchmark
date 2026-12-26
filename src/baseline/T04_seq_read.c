#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int n = v ? 16777216u : 8388608u;
    unsigned int *d = (unsigned int *)malloc((size_t)n * 4);
    for (unsigned int i = 0; i < n; i++) d[i] = (i * 31u + 7u) & 255u;
    puts("ready"); fflush(stdout); getchar();
    unsigned long long acc = 0;
    for (unsigned int i = 0; i < n; i++) acc += d[i];
    printf("%llu\n", acc);
    free(d);
    return 0;
}
