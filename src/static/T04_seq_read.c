#include <stdio.h>
#include <stdlib.h>
static unsigned int d[16777216];
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int n = v ? 16777216u : 8388608u;
    for (unsigned int i = 0; i < n; i++) d[i] = (i * 31u + 7u) & 255u;
    puts("ready"); fflush(stdout); getchar();
    unsigned long long acc = 0;
    for (unsigned int i = 0; i < n; i++) acc += d[i];
    printf("%llu\n", acc);
    return 0;
}
