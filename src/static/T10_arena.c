#include <stdio.h>
#include <stdlib.h>
static unsigned int a[64];
static unsigned int b[32];
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int rounds = v ? 120000u : 60000u;
    puts("ready"); fflush(stdout); getchar();
    unsigned int acc = 0;
    for (unsigned int i = 0; i < rounds; i++) {
        a[i & 15] = i + 1;
        b[i & 7] = i + 7;
        unsigned int x = a[i & 15];
        unsigned int y = b[i & 7];
        acc += x + y;
    }
    printf("%u\n", acc);
    return 0;
}
