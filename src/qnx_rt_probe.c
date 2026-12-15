#include <sys/neutrino.h>
#include <sys/syspage.h>
#include <stdint.h>
#include <stdio.h>

int main(void) {
    int chid = ChannelCreate(0);
    if (chid < 0) {
        perror("ChannelCreate");
        return 1;
    }

    uint64_t c0 = ClockCycles();
    uint64_t c1 = ClockCycles();

    printf("QNX Neutrino RT probe\n");
    printf("channel_id=%d\n", chid);
    printf("clock_cycles=%llu\n", (unsigned long long)(c1 - c0));
    printf("cpu_count=%u\n", (unsigned)_syspage_ptr->num_cpu);

    ChannelDestroy(chid);
    return 0;
}
