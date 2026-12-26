
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    unsigned int rounds = v ? 20000000u : 10000000u;
    puts("ready"); fflush(stdout); getchar();
    double x = 1.000001, acc = 0.0;
    for (unsigned int i = 0; i < rounds; i++) {
        x = x * 1.0000001 + 0.000001;
        acc += x / (x + 2.0);
    }
    unsigned long long out = (unsigned long long)(acc * 1000.0);
    printf("%llu\n", out);
    return 0;
}
