import pandas as pd
import os
import uuid
import json
from datetime import datetime


DATA_FOLDER = "data"
SAVED_OUTFITS_FILE = os.path.join(
    DATA_FOLDER,
    "saved_outfits.csv"
)

os.makedirs(DATA_FOLDER, exist_ok=True)


def load_saved_outfits():

    columns = [
        "id",
        "name",
        "occasion",
        "score",
        "item_ids",
        "created_at"
    ]

    if (
        os.path.exists(SAVED_OUTFITS_FILE)
        and os.path.getsize(SAVED_OUTFITS_FILE) > 0
    ):

        try:
            return pd.read_csv(
                SAVED_OUTFITS_FILE
            )

        except pd.errors.EmptyDataError:
            pass

    return pd.DataFrame(
        columns=columns
    )


def save_outfit(
    name,
    occasion,
    score,
    items
):

    outfits = load_saved_outfits()

    item_ids = [
        str(item["id"])
        for item in items
    ]

    new_outfit = {
        "id": str(uuid.uuid4()),
        "name": name,
        "occasion": occasion,
        "score": score,

        # Store list safely as JSON
        "item_ids": json.dumps(
            item_ids
        ),

        "created_at":
            datetime.now().strftime(
                "%d %b %Y"
            )
    }

    outfits = pd.concat(
        [
            outfits,
            pd.DataFrame([new_outfit])
        ],
        ignore_index=True
    )

    outfits.to_csv(
        SAVED_OUTFITS_FILE,
        index=False
    )


def delete_outfit(outfit_id):

    outfits = load_saved_outfits()

    outfits = outfits[
        outfits["id"].astype(str)
        != str(outfit_id)
    ]

    outfits.to_csv(
        SAVED_OUTFITS_FILE,
        index=False
    )


def outfit_is_saved(items):

    outfits = load_saved_outfits()

    if outfits.empty:
        return False

    current_ids = sorted(
        [
            str(item["id"])
            for item in items
        ]
    )

    for _, outfit in outfits.iterrows():

        try:

            stored_ids = sorted(
                json.loads(
                    outfit["item_ids"]
                )
            )

            if stored_ids == current_ids:
                return True

        except Exception:
            continue

    return False