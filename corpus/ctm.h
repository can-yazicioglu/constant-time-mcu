/* Shared definitions for the Tier A corpus.

   CTM_BARRIER32 and CTM_BARRIER64 mark the place where a library would put a value
   barrier. The variant is chosen on the command line:
     plain             no barrier (the default)
     CTM_VARIANT_ASM    empty inline assembly that hides the value from the optimiser,
                        written as in BoringSSL value_barrier_w, without volatile
     CTM_VARIANT_ASM_VOLATILE  the same statement written as asm volatile, as in
                        Mbed TLS mbedtls_ct_compiler_opaque and mlkem-native
     CTM_VARIANT_VOLATILE  XOR with a volatile global that holds zero, as in the
                        fallback of mlkem-native and Mbed TLS
   The volatile globals are defined in runtime/rt.c, a separate translation unit. */
#ifndef CTM_H
#define CTM_H

#include <stddef.h>
#include <stdint.h>

#if defined(CTM_VARIANT_ASM)
static inline uint32_t ctm_barrier32(uint32_t x)
{
    __asm__("" : "+r"(x));
    return x;
}
static inline uint64_t ctm_barrier64(uint64_t x)
{
    __asm__("" : "+r"(x));
    return x;
}
#define CTM_BARRIER32(x) ctm_barrier32((uint32_t)(x))
#define CTM_BARRIER64(x) ctm_barrier64((uint64_t)(x))
#elif defined(CTM_VARIANT_ASM_VOLATILE)
static inline uint32_t ctm_barrier32(uint32_t x)
{
    __asm__ volatile("" : "+r"(x));
    return x;
}
static inline uint64_t ctm_barrier64(uint64_t x)
{
    __asm__ volatile("" : "+r"(x));
    return x;
}
#define CTM_BARRIER32(x) ctm_barrier32((uint32_t)(x))
#define CTM_BARRIER64(x) ctm_barrier64((uint64_t)(x))
#elif defined(CTM_VARIANT_VOLATILE)
extern volatile uint32_t ctm_zero32;
extern volatile uint64_t ctm_zero64;
#define CTM_BARRIER32(x) ((uint32_t)(x) ^ ctm_zero32)
#define CTM_BARRIER64(x) ((uint64_t)(x) ^ ctm_zero64)
#else
#define CTM_BARRIER32(x) ((uint32_t)(x))
#define CTM_BARRIER64(x) ((uint64_t)(x))
#endif

#endif
