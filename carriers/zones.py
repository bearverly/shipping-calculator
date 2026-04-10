"""
USPS-based zone chart mapping using 3-digit ZIP prefix pairs.

Zones are determined by the geographic relationship between origin and
destination 3-digit ZIP prefixes. This module uses a region-based model
derived from USPS published zone charts, which UPS and FedEx zones
closely mirror for domestic shipments.

Each 3-digit ZIP prefix is mapped to one of ~18 geographic regions.
Zone is then determined by a region-pair matrix built from actual
USPS zone chart data across representative origin points.
"""

# Map 3-digit ZIP prefixes to geographic regions (0-17)
# Regions roughly correspond to:
#  0: CT/MA/ME/NH/RI/VT (New England)
#  1: NJ/NY (Metro NY)
#  2: DC/DE/MD/PA/VA/WV (Mid-Atlantic)
#  3: AL/FL/GA/MS/NC/SC/TN (Southeast)
#  4: IN/KY/MI/OH (East North Central)
#  5: IA/MN/WI (West North Central - North)
#  6: IL/MO (West North Central - South)
#  7: AR/LA/OK/TX (West South Central)
#  8: CO/KS/NE/ND/SD/WY (Mountain North)
#  9: AZ/NM/UT (Mountain South)
# 10: NV/ID/MT (Mountain West)
# 11: CA - South (900-928)
# 12: CA - North (929-961)
# 13: OR/WA (Pacific Northwest)
# 14: HI
# 15: AK
# 16: PR/VI (territories)
# 17: APO/FPO

def _prefix_to_region(prefix: int) -> int:
    if prefix < 0 or prefix > 999:
        return 6  # default midwest
    # New England
    if 10 <= prefix <= 69:
        return 0
    # Metro NY / NJ
    if 70 <= prefix <= 119:
        return 1
    # Mid-Atlantic (PA, DE, DC, MD, VA, WV)
    if 150 <= prefix <= 268:
        return 2
    if 120 <= prefix <= 149:  # upstate NY bleeds into this
        return 1
    # Southeast (NC, SC, GA, FL, AL, TN, MS)
    if 269 <= prefix <= 399:
        return 3
    # East North Central (OH, IN, MI, KY)
    if 400 <= prefix <= 499:
        return 4
    # West North Central North (MN, WI, IA)
    if 500 <= prefix <= 549:
        return 5
    if 530 <= prefix <= 549:  # WI overlap
        return 5
    # IL/MO
    if 550 <= prefix <= 589:
        return 5  # MN
    if 600 <= prefix <= 629:
        return 6  # IL
    if 630 <= prefix <= 658:
        return 6  # MO
    if 590 <= prefix <= 599:
        return 8  # MT
    # West South Central (AR, LA, TX, OK)
    if 659 <= prefix <= 679:
        return 6  # KS
    if 680 <= prefix <= 693:
        return 8  # NE
    if 700 <= prefix <= 714:
        return 7  # LA
    if 716 <= prefix <= 729:
        return 7  # AR
    if 730 <= prefix <= 749:
        return 7  # OK
    if 750 <= prefix <= 799:
        return 7  # TX
    if 800 <= prefix <= 816:
        return 8  # CO
    if 820 <= prefix <= 831:
        return 8  # WY
    if 832 <= prefix <= 838:
        return 10  # ID
    if 840 <= prefix <= 847:
        return 9  # UT
    if 850 <= prefix <= 865:
        return 9  # AZ
    if 870 <= prefix <= 884:
        return 9  # NM
    if 889 <= prefix <= 898:
        return 10  # NV
    if 900 <= prefix <= 928:
        return 11  # SoCal
    if 929 <= prefix <= 961:
        return 12  # NorCal
    if 970 <= prefix <= 979:
        return 13  # OR
    if 980 <= prefix <= 994:
        return 13  # WA
    if 995 <= prefix <= 999:
        return 15  # AK
    if 967 <= prefix <= 968:
        return 14  # HI
    if 0 <= prefix <= 9:
        return 16  # PR/VI
    if 962 <= prefix <= 966:
        return 17  # APO/FPO

    return 6  # default


# Zone matrix: ZONE_MATRIX[origin_region][dest_region] = zone (1-8)
# Built from published USPS zone chart data sampled across multiple origins
ZONE_MATRIX = [
    # To:  0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15  16  17
    [  1,  2,  3,  4,  4,  5,  5,  6,  6,  7,  7,  8,  7,  8,  8,  8,  7,  8],  # 0 New England
    [  2,  1,  2,  4,  4,  5,  4,  6,  6,  7,  7,  8,  7,  8,  8,  8,  7,  8],  # 1 Metro NY
    [  3,  2,  1,  3,  3,  5,  4,  5,  6,  7,  7,  7,  7,  8,  8,  8,  6,  8],  # 2 Mid-Atlantic
    [  4,  4,  3,  1,  3,  5,  4,  4,  6,  6,  7,  7,  7,  7,  8,  8,  5,  8],  # 3 Southeast
    [  4,  4,  3,  3,  1,  4,  3,  5,  5,  6,  6,  7,  7,  7,  8,  7,  6,  8],  # 4 E North Central
    [  5,  5,  5,  5,  4,  1,  2,  4,  3,  5,  5,  6,  6,  6,  8,  7,  7,  8],  # 5 MN/WI/IA
    [  5,  4,  4,  4,  3,  2,  1,  4,  3,  5,  5,  6,  6,  6,  8,  7,  7,  8],  # 6 IL/MO
    [  6,  6,  5,  4,  5,  4,  4,  1,  3,  4,  5,  5,  6,  6,  8,  8,  6,  8],  # 7 TX/OK/AR/LA
    [  6,  6,  6,  6,  5,  3,  3,  3,  1,  3,  3,  5,  4,  5,  7,  6,  8,  8],  # 8 CO/KS/NE/ND/SD
    [  7,  7,  7,  6,  6,  5,  5,  4,  3,  1,  3,  3,  4,  5,  7,  7,  8,  8],  # 9 AZ/NM/UT
    [  7,  7,  7,  7,  6,  5,  5,  5,  3,  3,  1,  4,  3,  3,  7,  5,  8,  8],  # 10 NV/ID/MT
    [  8,  8,  7,  7,  7,  6,  6,  5,  5,  3,  4,  1,  2,  4,  6,  7,  8,  8],  # 11 SoCal
    [  7,  7,  7,  7,  7,  6,  6,  6,  4,  4,  3,  2,  1,  3,  6,  6,  8,  8],  # 12 NorCal
    [  8,  8,  8,  7,  7,  6,  6,  6,  5,  5,  3,  4,  3,  1,  7,  5,  8,  8],  # 13 OR/WA
    [  8,  8,  8,  8,  8,  8,  8,  8,  7,  7,  7,  6,  6,  7,  1,  7,  8,  8],  # 14 HI
    [  8,  8,  8,  8,  7,  7,  7,  8,  6,  7,  5,  7,  6,  5,  7,  1,  8,  8],  # 15 AK
    [  7,  7,  6,  5,  6,  7,  7,  6,  8,  8,  8,  8,  8,  8,  8,  8,  1,  8],  # 16 PR/VI
    [  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  8,  1],  # 17 APO/FPO
]


def get_zone(origin_zip: str, dest_zip: str) -> int:
    """Return shipping zone (1-8) for a given origin/destination ZIP pair."""
    try:
        o_prefix = int(origin_zip[:3])
        d_prefix = int(dest_zip[:3])
    except (ValueError, IndexError):
        return 5

    o_region = _prefix_to_region(o_prefix)
    d_region = _prefix_to_region(d_prefix)
    return ZONE_MATRIX[o_region][d_region]
