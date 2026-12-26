
#include <stdio.h>
#include <stdlib.h>
static unsigned char flags[400001];
int main(int argc, char **argv) {
    int v = argc > 1 ? atoi(argv[1]) : 0;
    int limit = v ? 400000 : 200000;
    puts("ready"); fflush(stdout); getchar();
    int cnt = 0;
    for (int i = 2; i <= limit; i++) flags[i] = 0;
    for (int i = 2; i <= limit; i++) {
        if (!flags[i]) {
            cnt++;
            if ((long long)i * i <= limit)
                for (long long j = (long long)i * i; j <= limit; j += i) flags[(int)j] = 1;
        }
    }
    printf("%d\n", cnt);
    return 0;
}
