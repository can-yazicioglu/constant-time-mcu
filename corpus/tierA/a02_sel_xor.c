/* A02. Select written as b XOR (mask AND (a XOR b)), with the control bit already
   0 or 1. Mirrors MUX in BearSSL src/inner.h. */
#include "../ctm.h"

uint32_t ct_sel_xor(uint32_t ctl, uint32_t a, uint32_t b)
{
    uint32_t mask = CTM_BARRIER32(-ctl);
    return b ^ (mask & (a ^ b));
}
