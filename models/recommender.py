import random


# =========================================================
# COLOR COMPATIBILITY
# =========================================================

NEUTRAL_COLORS = {
    "Black",
    "White",
    "Grey",
    "Brown",
    "Beige"
}


COLOR_MATCHES = {

    "Black": [
        "White", "Grey", "Black", "Blue",
        "Red", "Pink", "Green", "Beige",
        "Yellow", "Purple"
    ],

    "White": [
        "Black", "Blue", "Grey", "Brown",
        "Green", "Red", "Pink", "Beige",
        "Yellow", "Purple"
    ],

    "Blue": [
        "White", "Black", "Grey",
        "Beige", "Brown", "Pink"
    ],

    "Red": [
        "Black", "White", "Grey",
        "Beige"
    ],

    "Green": [
        "White", "Black", "Beige",
        "Brown", "Grey"
    ],

    "Brown": [
        "White", "Beige", "Black",
        "Blue", "Green"
    ],

    "Grey": [
        "White", "Black", "Blue",
        "Pink", "Red", "Green"
    ],

    "Pink": [
        "White", "Black", "Grey",
        "Blue", "Beige"
    ],

    "Yellow": [
        "White", "Black", "Grey",
        "Blue"
    ],

    "Purple": [
        "White", "Black", "Grey",
        "Beige"
    ],

    "Orange": [
        "White", "Black", "Beige",
        "Blue"
    ],

    "Beige": [
        "White", "Black", "Brown",
        "Blue", "Green", "Pink"
    ]
}


# =========================================================
# COLOR SCORE
# =========================================================

def color_score(color1, color2):

    if color1 == "Other" or color2 == "Other":
        return 6

    if color1 == color2:
        return 7

    if (
        color1 in NEUTRAL_COLORS
        or color2 in NEUTRAL_COLORS
    ):
        return 10

    compatible = COLOR_MATCHES.get(
        color1,
        []
    )

    if color2 in compatible:
        return 10

    return 4


# =========================================================
# OCCASION SCORE
# =========================================================

def occasion_score(item, occasion):

    item_occasion = str(
        item.get("occasion", "")
    )

    if item_occasion == occasion:
        return 15

    # College and Casual overlap naturally
    if {
        item_occasion,
        occasion
    } == {
        "College",
        "Casual"
    }:
        return 10

    return 0


# =========================================================
# OUTFIT SCORE
# =========================================================

def calculate_score(
    top,
    bottom,
    shoes=None,
    jacket=None,
    occasion="Casual"
):

    score = 50

    reasons = []

    # -----------------------------------------
    # Top + Bottom color
    # -----------------------------------------

    top_bottom_score = color_score(
        top["color"],
        bottom["color"]
    )

    score += top_bottom_score

    if top_bottom_score >= 10:
        reasons.append(
            f"{top['color']} and "
            f"{bottom['color']} work well together"
        )


    # -----------------------------------------
    # Occasion
    # -----------------------------------------

    top_occ = occasion_score(
        top,
        occasion
    )

    bottom_occ = occasion_score(
        bottom,
        occasion
    )

    score += top_occ
    score += bottom_occ

    if top_occ >= 15 and bottom_occ >= 15:

        reasons.append(
            f"Both pieces are suited for {occasion.lower()} wear"
        )


    # -----------------------------------------
    # Shoes
    # -----------------------------------------

    if shoes is not None:

        shoe_score = max(
            color_score(
                shoes["color"],
                top["color"]
            ),
            color_score(
                shoes["color"],
                bottom["color"]
            )
        )

        score += shoe_score

        score += occasion_score(
            shoes,
            occasion
        )

        if shoe_score >= 10:

            reasons.append(
                f"{shoes['color']} shoes complement the outfit"
            )


    # -----------------------------------------
    # Jacket
    # -----------------------------------------

    if jacket is not None:

        jacket_score = color_score(
            jacket["color"],
            top["color"]
        )

        score += jacket_score

        score += occasion_score(
            jacket,
            occasion
        )

        if jacket_score >= 10:

            reasons.append(
                f"The {jacket['color']} jacket adds a compatible layer"
            )


    # Convert raw score to percentage-like value
    score = min(
        int(score),
        100
    )


    if not reasons:

        reasons.append(
            "These wardrobe pieces create a balanced combination"
        )


    return score, reasons


# =========================================================
# GENERATE OUTFITS
# =========================================================

def generate_outfits(
    wardrobe,
    occasion,
    max_results=6
):

    if wardrobe.empty:
        return []


    records = wardrobe.to_dict(
        "records"
    )


    # Prefer requested occasion
    preferred = [
        item
        for item in records
        if item["occasion"] == occasion
    ]


    # Casual/College compatibility
    if occasion in [
        "Casual",
        "College"
    ]:

        preferred += [
            item
            for item in records
            if (
                item["occasion"]
                in ["Casual", "College"]
                and item not in preferred
            )
        ]


    # Fall back to full wardrobe if needed
    pool = preferred if preferred else records


    tops = [
        item
        for item in pool
        if item["category"] == "Top"
    ]

    bottoms = [
        item
        for item in pool
        if item["category"] == "Bottom"
    ]

    shoes = [
        item
        for item in pool
        if item["category"] == "Shoes"
    ]

    jackets = [
        item
        for item in pool
        if item["category"] == "Jacket"
    ]

    dresses = [
        item
        for item in pool
        if item["category"] == "Dress"
    ]


    outfits = []


    # =====================================================
    # TOP + BOTTOM OUTFITS
    # =====================================================

    for top in tops:

        for bottom in bottoms:

            shoe_options = (
                shoes
                if shoes
                else [None]
            )

            for shoe in shoe_options:

                score, reasons = calculate_score(
                    top,
                    bottom,
                    shoes=shoe,
                    occasion=occasion
                )

                items = [
                    top,
                    bottom
                ]

                if shoe:
                    items.append(shoe)


                outfits.append(
                    {
                        "items": items,
                        "score": score,
                        "reasons": reasons
                    }
                )


    # =====================================================
    # DRESS OUTFITS
    # =====================================================

    for dress in dresses:

        score = 65

        reasons = [
            f"{dress['name']} works as a complete outfit"
        ]

        score += occasion_score(
            dress,
            occasion
        )


        items = [dress]


        if shoes:

            best_shoe = max(
                shoes,
                key=lambda shoe:
                    color_score(
                        dress["color"],
                        shoe["color"]
                    )
            )

            items.append(
                best_shoe
            )

            score += color_score(
                dress["color"],
                best_shoe["color"]
            )

            reasons.append(
                f"{best_shoe['color']} shoes complement the dress"
            )


        outfits.append(
            {
                "items": items,
                "score": min(
                    score,
                    100
                ),
                "reasons": reasons
            }
        )


    # =====================================================
    # SORT
    # =====================================================

    outfits.sort(
        key=lambda outfit:
            outfit["score"],
        reverse=True
    )


    # Randomize outfits with identical scores slightly
    grouped = {}

    for outfit in outfits:

        grouped.setdefault(
            outfit["score"],
            []
        ).append(outfit)


    final_results = []

    for score in sorted(
        grouped.keys(),
        reverse=True
    ):

        group = grouped[score]

        random.shuffle(group)

        final_results.extend(group)


    return final_results[
        :max_results
    ]