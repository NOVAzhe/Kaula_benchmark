
#include <stdio.h>
#include <stdlib.h>
static unsigned int arena[262144];
static unsigned int top = 5304;
static unsigned int alloc_word(unsigned int words) {
    if (top > 262144 || words > 262144 - top) top = 5304;
    unsigned int idx = top;
    top += words;
    return idx;
}
unsigned int alloc_round(unsigned int rounds) {
    unsigned int acc = 0;
    for (unsigned int i = 0; i < rounds; i++) {
        unsigned int a = alloc_word(16);
        unsigned int b = alloc_word(8);
        arena[a + (i & 15)] = i + 1;
        arena[b + (i & 7)] = i + 7;
        acc += arena[a + (i & 15)] + arena[b + (i & 7)];
    }
    return acc;
}
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int rounds = v ? 120000u : 60000u;
    puts("ready"); fflush(stdout); getchar();
    printf("%u\n", alloc_round(rounds));
    return 0;
}
