/* A03. Conditional swap of two eight-word arrays with a mask of 0 - bit. Mirrors the
   cswap step of the X25519 ladder as RFC 7748 Section 5 describes it. */
#include "../ctm.h"

void ct_cswap(uint32_t bit, uint32_t *x, uint32_t *y)
{
    uint32_t mask = CTM_BARRIER32(-bit);
    for (int i = 0; i < 8; i++) {
        uint32_t t = mask & (x[i] ^ y[i]);
        x[i] ^= t;
        y[i] ^= t;
    }
}
