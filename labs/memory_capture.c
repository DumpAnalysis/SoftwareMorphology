/* Dump a small in-memory record region. No actual use-after-free occurs. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct { uint32_t id, next, live, value; } Record;
_Static_assert(sizeof(Record) == 16, "record size");
static Record region[3] = {{1,16,1,100},{2,32,1,200},{3,UINT32_MAX,1,300}};
static void snapshot(const char *file) {
    FILE *f = fopen(file,"wb");
    if (!f) { perror(file); exit(1); }
    if (fwrite(region,sizeof(Record),3,f)!=3 || fclose(f)!=0) {
        fputs("snapshot failed\n",stderr); exit(1);
    }
    printf("snapshot %s: %zu bytes\n",file,sizeof region);
}
int main(void) {
    uint32_t one=1;
    if (*(unsigned char *)&one!=1) {fputs("requires little endian\n",stderr);return 1;}
    snapshot("normal.bin");
    region[1].live=0; /* logical release, not free() */
    snapshot("fault.bin");
    region[0].next=32; /* unlink logically released node */
    snapshot("fixed.bin");
    return 0;
}
