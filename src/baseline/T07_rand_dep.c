
#include <stdio.h>
#include <stdlib.h>
#define N 268435456u
static unsigned int *tab;
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int rounds = v ? 16000000u : 8000000u;
    tab = (unsigned int *)malloc((size_t)N * 4);
    for (unsigned int i = 0; i < N; i++) tab[i] = (i * 2654435761u + 1u) & (N - 1);
    puts("ready"); fflush(stdout); getchar();
    unsigned int idx = 0, acc = 0;
    for (unsigned int i = 0; i < rounds; i++) {
        idx = tab[idx];
        acc += idx;
    }
    printf("%u\n", acc);
    return 0;
}
