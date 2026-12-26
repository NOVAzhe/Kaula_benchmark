#include <stdio.h>
#include <stdlib.h>
typedef struct { unsigned int a, b, c; } Node;
static Node nodes[400000];
static unsigned int items[400000];
static unsigned int next_rand(unsigned int x) {
    unsigned int y = x ^ (x << 13);
    unsigned int z = y ^ (y >> 17);
    return z ^ (z << 5);
}
static unsigned int round_fill(unsigned int n) {
    unsigned int x = 88675123u;
    for (unsigned int i = 0; i < n; i++) {
        x = next_rand(x);
        nodes[i].a = x;
        nodes[i].b = x ^ 1542469173u;
        nodes[i].c = (x >> 7) + i;
        items[i] = i;
    }
    unsigned int acc = 0;
    for (unsigned int i = 0; i < n; i++) {
        unsigned int k = items[i];
        acc += nodes[k].a + nodes[k].b + nodes[k].c;
    }
    return acc;
}
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int n = v ? 400000u : 200000u;
    int rounds = v ? 3 : 4;
    puts("ready"); fflush(stdout); getchar();
    unsigned int total = 0;
    for (int r = 0; r < rounds; r++) total += round_fill(n);
    printf("%u\n", total);
    return 0;
}
