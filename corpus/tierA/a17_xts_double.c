/* A17. Multiply a 128-bit XTS tweak by x in GF(2^128): shift left by one and fold the
   lost top bit back as 0x87, with a mask from that bit. Mirrors the XTS tweak update
   that S4 Table 10 lists for Libgcrypt. */
#include "../ctm.h"

void ct_xts_double(const uint64_t *t, uint64_t *out)
{
    uint64_t carry = CTM_BARRIER64(-(t[1] >> 63)) & 0x87u;
    out[1] = (t[1] << 1) | (t[0] >> 63);
    out[0] = (t[0] << 1) ^ carry;
}
