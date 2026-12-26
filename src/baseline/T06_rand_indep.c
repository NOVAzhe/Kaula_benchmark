
#include <stdio.h>
#include <stdlib.h>
#define N 268435456u
static unsigned int *tab;
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int rounds = v ? 16000000u : 8000000u;
    tab = (unsigned int *)malloc((size_t)N * 4);
    for (unsigned int i = 0; i < N; i++) tab[i] = i * 2654435761u + 1u;
    puts("ready"); fflush(stdout); getchar();
    unsigned int x = 2463534242u, acc = 0;
    for (unsigned int i = 0; i < rounds; i++) {
        x ^= x << 13; x ^= x >> 17; x ^= x << 5;
        acc += tab[x & (N - 1)];
    }
    printf("%u\n", acc);
    return 0;
}
