/* Minimal freestanding runtime linked into every cell.

   A freestanding C environment must provide memcpy, memmove, memset and memcmp, and
   compilers may call them even when the source does not. The Arm EABI also names its
   own aliases. These versions are plain loops. Their control flow depends only on the
   length, which is public in every function of this repository, except memcmp and
   bcmp, which stop at the first difference as a typical C library does. A compiler
   that replaced a constant-time comparison loop with a call to one of them would
   therefore show up as a violation inside the helper.

   ARMv6-M has no 64-bit multiply and no 64-bit shift instructions, so the compiler may
   call __aeabi_lmul, __aeabi_llsl, __aeabi_llsr and __aeabi_lasr there. The multiply
   below has no branch. The shifts branch on the shift amount, which is a constant or a
   public loop index wherever this repository uses them.

   Some third-party files contain divisions (ARMv6-M has no divide instruction) or, at
   -Oz on RV32, 64-bit shifts that the compiler turns into calls. The helpers for these
   exist only so that such files link. They branch on their operands. No function under
   test calls them, and D2 would list the call if one did.

   This file is compiled once per profile by the system clang at -O1 with -fno-builtin,
   so the helpers are the same for every compiler under test. */
#include <stddef.h>
#include <stdint.h>

void *memcpy(void *dst, const void *src, size_t n)
{
    unsigned char *d = dst;
    const unsigned char *s = src;
    for (size_t i = 0; i < n; i++)
        d[i] = s[i];
    return dst;
}

void *memmove(void *dst, const void *src, size_t n)
{
    unsigned char *d = dst;
    const unsigned char *s = src;
    if (d < s) {
        for (size_t i = 0; i < n; i++)
            d[i] = s[i];
    } else {
        for (size_t i = n; i > 0; i--)
            d[i - 1] = s[i - 1];
    }
    return dst;
}

void *memset(void *dst, int c, size_t n)
{
    unsigned char *d = dst;
    for (size_t i = 0; i < n; i++)
        d[i] = (unsigned char)c;
    return dst;
}

int memcmp(const void *a, const void *b, size_t n)
{
    const unsigned char *x = a, *y = b;
    for (size_t i = 0; i < n; i++) {
        if (x[i] != y[i])
            return x[i] < y[i] ? -1 : 1;
    }
    return 0;
}

int bcmp(const void *a, const void *b, size_t n)
{
    return memcmp(a, b, n);
}

#if UINTPTR_MAX == 0xffffffffu
uint64_t __ashldi3(uint64_t x, int n)
{
    uint32_t lo = (uint32_t)x, hi = (uint32_t)(x >> 32);
    if (n >= 32) {
        hi = lo << (n - 32);
        lo = 0;
    } else if (n > 0) {
        hi = (hi << n) | (lo >> (32 - n));
        lo <<= n;
    }
    return ((uint64_t)hi << 32) | lo;
}

uint64_t __lshrdi3(uint64_t x, int n)
{
    uint32_t lo = (uint32_t)x, hi = (uint32_t)(x >> 32);
    if (n >= 32) {
        lo = hi >> (n - 32);
        hi = 0;
    } else if (n > 0) {
        lo = (lo >> n) | (hi << (32 - n));
        hi >>= n;
    }
    return ((uint64_t)hi << 32) | lo;
}
#endif

#if defined(__arm__)
/* Restoring division, quotient in the low and remainder in the high word, which the
   Arm EABI returns in r0 and r1. */
static uint64_t udivmod32(uint32_t n, uint32_t d)
{
    uint32_t q = 0, r = 0;
    for (int i = 31; i >= 0; i--) {
        r = (r << 1) | ((n >> i) & 1u);
        if (r >= d) {
            r -= d;
            q |= 1u << i;
        }
    }
    return ((uint64_t)r << 32) | q;
}
uint32_t __aeabi_uidiv(uint32_t n, uint32_t d) { return (uint32_t)udivmod32(n, d); }
uint64_t __aeabi_uidivmod(uint32_t n, uint32_t d) { return udivmod32(n, d); }

void __aeabi_memcpy(void *d, const void *s, size_t n) { memcpy(d, s, n); }
void __aeabi_memcpy4(void *d, const void *s, size_t n) { memcpy(d, s, n); }
void __aeabi_memcpy8(void *d, const void *s, size_t n) { memcpy(d, s, n); }
void __aeabi_memmove(void *d, const void *s, size_t n) { memmove(d, s, n); }
void __aeabi_memmove4(void *d, const void *s, size_t n) { memmove(d, s, n); }
void __aeabi_memmove8(void *d, const void *s, size_t n) { memmove(d, s, n); }
void __aeabi_memset(void *d, size_t n, int c) { memset(d, c, n); }
void __aeabi_memset4(void *d, size_t n, int c) { memset(d, c, n); }
void __aeabi_memset8(void *d, size_t n, int c) { memset(d, c, n); }
void __aeabi_memclr(void *d, size_t n) { memset(d, 0, n); }
void __aeabi_memclr4(void *d, size_t n) { memset(d, 0, n); }
void __aeabi_memclr8(void *d, size_t n) { memset(d, 0, n); }

/* 64-bit product modulo 2^64 from 16-bit limbs, so that only 32-bit multiplies occur. */
uint64_t __aeabi_lmul(uint64_t a, uint64_t b)
{
    uint32_t al = (uint32_t)a, ah = (uint32_t)(a >> 32);
    uint32_t bl = (uint32_t)b, bh = (uint32_t)(b >> 32);
    uint32_t a0 = al & 0xffffu, a1 = al >> 16, b0 = bl & 0xffffu, b1 = bl >> 16;
    uint64_t low = (uint64_t)(a0 * b0) + ((uint64_t)(a0 * b1) << 16) + ((uint64_t)(a1 * b0) << 16)
                   + ((uint64_t)(a1 * b1) << 32);
    uint32_t cross = al * bh + ah * bl;
    return low + ((uint64_t)cross << 32);
}

uint64_t __aeabi_llsl(uint64_t x, int n)
{
    uint32_t lo = (uint32_t)x, hi = (uint32_t)(x >> 32);
    if (n >= 32) {
        hi = lo << (n - 32);
        lo = 0;
    } else if (n > 0) {
        hi = (hi << n) | (lo >> (32 - n));
        lo <<= n;
    }
    return ((uint64_t)hi << 32) | lo;
}

uint64_t __aeabi_llsr(uint64_t x, int n)
{
    uint32_t lo = (uint32_t)x, hi = (uint32_t)(x >> 32);
    if (n >= 32) {
        lo = hi >> (n - 32);
        hi = 0;
    } else if (n > 0) {
        lo = (lo >> n) | (hi << (32 - n));
        hi >>= n;
    }
    return ((uint64_t)hi << 32) | lo;
}

int64_t __aeabi_lasr(int64_t x, int n)
{
    uint32_t lo = (uint32_t)x;
    int32_t hi = (int32_t)((uint64_t)x >> 32);
    if (n >= 32) {
        lo = (uint32_t)(hi >> (n - 32));
        hi = hi >> 31;
    } else if (n > 0) {
        lo = (lo >> n) | ((uint32_t)hi << (32 - n));
        hi >>= n;
    }
    return (int64_t)(((uint64_t)(uint32_t)hi << 32) | lo);
}
#endif

/* Zero-valued volatile globals for the volatile barrier variant of the corpus. */
volatile uint32_t ctm_zero32 = 0;
volatile uint64_t ctm_zero64 = 0;
