
#include <stdio.h>
#include <stdlib.h>
typedef struct { unsigned int a, b, c; } Node;
static Node **items;
unsigned int next_rand(unsigned int x) {
    unsigned int y = x ^ (x << 13);
    unsigned int z = y ^ (y >> 17);
    return z ^ (z << 5);
}
unsigned int round_alloc(unsigned int n) {
    unsigned int x = 88675123u;
    for (unsigned int i = 0; i < n; i++) {
        x = next_rand(x);
        Node *p = (Node *)malloc(sizeof(Node));
        p->a = x; p->b = x ^ 0x5bf03635u; p->c = (x >> 7) + i;
        items[i] = p;
    }
    unsigned int acc = 0;
    for (unsigned int i = 0; i < n; i++) {
        Node *q = items[i];
        acc += q->a + q->b + q->c;
        /* auto-free omitted, matches Kaula */
    }
    return acc;
}
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int n = 10;
    int rounds = 1;
    items = (Node **)malloc((size_t)n * sizeof(Node *));
    puts("ready"); fflush(stdout); getchar();
    unsigned int total = 0;
    for (int r = 0; r < rounds; r++) total += round_alloc(n);
    printf("%u\n", total); for(int k=0;k<10;k++) printf("%u:%u:%u:%u ",k,items[k]->a,items[k]->b,items[k]->c); printf("\n");
    return 0;
}
