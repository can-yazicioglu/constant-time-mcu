/* A01. Select between two words with a mask built from one bit, written as
   (a AND mask) OR (b AND NOT mask). Mirrors the select of S1 Figure 1(b) and
   BoringSSL constant_time_select_w without its value barrier. */
#include "../ctm.h"

uint32_t ct_sel_and_or(uint32_t bit, uint32_t a, uint32_t b)
{
    uint32_t mask = CTM_BARRIER32(-(bit & 1u));
    return (a & mask) | (b & ~mask);
}
