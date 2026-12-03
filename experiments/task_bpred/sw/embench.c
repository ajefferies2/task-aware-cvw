/* Embench-IoT kernels for workload 4. Task i runs kernels[i]; each kernel keeps
 * static state, so tasks need different kernels. The Makefile wraps each
 * kernel so one repetition of its benchmark body can run between yields. */
#include "platform.h"

typedef struct {
  void (*init)(void);
  int (*run)(int repetitions);
  int (*verify)(int result);
} kernel_t;

#define KERNEL(name) \
  extern void embench_##name##_init(void); \
  extern int embench_##name##_run(int); \
  extern int embench_##name##_verify(int);
/* A table-driven checksum, a state machine, and very branchy control code. */
KERNEL(crc32) KERNEL(statemate) KERNEL(nsichneu)
#define ENTRY(name) {embench_##name##_init, embench_##name##_run, embench_##name##_verify}
/* Order must match KERNELS in the Makefile. */
static const kernel_t kernels[] = {ENTRY(crc32), ENTRY(statemate), ENTRY(nsichneu)};
#define KERNEL_COUNT (sizeof kernels / sizeof kernels[0])

void embench_init(u32 id) {
  if (id >= KERNEL_COUNT) fail(0x11);
  kernels[id].init();
}

/* One repetition; returns 1 if its result verified. */
u32 embench_run(u32 id) {
  return kernels[id].verify(kernels[id].run(1)) ? 1u : 0u;
}

/* statemate and Embench's support code call memset; no C library is linked. */
void *memset(void *dst, int c, unsigned int n) {
  unsigned char *d = dst;
  while (n--) *d++ = (unsigned char)c;
  return dst;
}
