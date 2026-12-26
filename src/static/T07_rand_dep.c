#include <stdio.h>
#include <stdlib.h>
static unsigned int tab[268435456];
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int rounds = v ? 16000000u : 8000000u;
    unsigned int n = 268435456u;
    for (unsigned int i = 0; i < n; i++) tab[i] = (i * 2654435761u + 1u) & (n - 1);
    puts("ready"); fflush(stdout); getchar();
    unsigned int idx = 0, acc = 0;
    for (unsigned int i = 0; i < rounds; i++) {
        idx = tab[idx];
        acc += idx;
    }
    printf("%u\n", acc);
    return 0;
}
