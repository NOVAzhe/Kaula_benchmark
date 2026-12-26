
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int rounds = v ? 40000000u : 20000000u;
    puts("ready"); fflush(stdout); getchar();
    unsigned int x = 2463534242u, acc = 0;
    for (unsigned int i = 0; i < rounds; i++) {
        x ^= x << 13; x ^= x >> 17; x ^= x << 5;
        acc += (x & 0xffffu) ^ (x >> 16);
    }
    printf("%u\n", acc);
    return 0;
}
