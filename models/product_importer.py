import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import json
import re


# =========================================================
# STORE DETECTION
# =========================================================

def detect_store(url):

    domain = urlparse(url).netloc.lower()
    domain = domain.replace("www.", "")

    stores = {
        "myntra.com": "Myntra",
        "ajio.com": "AJIO",
        "amazon.in": "Amazon",
        "amazon.com": "Amazon",
        "flipkart.com": "Flipkart",
        "hm.com": "H&M",
        "zara.com": "Zara",
        "nykaafashion.com": "Nykaa Fashion",
        "meesho.com": "Meesho"
    }

    for domain_name, store_name in stores.items():

        if domain_name in domain:
            return store_name

    return domain.split(".")[0].title()


# =========================================================
# META HELPER
# =========================================================

def get_meta(
    soup,
    property_name=None,
    name=None
):

    if property_name:

        tag = soup.find(
            "meta",
            attrs={
                "property": property_name
            }
        )

    else:

        tag = soup.find(
            "meta",
            attrs={
                "name": name
            }
        )

    if tag:
        return tag.get("content")

    return None


# =========================================================
# JSON-LD PRODUCT SEARCH
# =========================================================

def find_product_json(data):

    if isinstance(data, dict):

        product_type = data.get("@type")

        if (
            product_type == "Product"
            or (
                isinstance(product_type, list)
                and "Product" in product_type
            )
        ):
            return data

        # @graph is common
        graph = data.get("@graph")

        if isinstance(graph, list):

            for entry in graph:

                result = find_product_json(
                    entry
                )

                if result:
                    return result

        # Recursively inspect nested structures
        for value in data.values():

            if isinstance(
                value,
                (dict, list)
            ):

                result = find_product_json(
                    value
                )

                if result:
                    return result


    elif isinstance(data, list):

        for entry in data:

            result = find_product_json(
                entry
            )

            if result:
                return result


    return None


# =========================================================
# READ JSON-LD
# =========================================================

def extract_json_ld(soup):

    scripts = soup.find_all(
        "script",
        type="application/ld+json"
    )

    for script in scripts:

        try:

            raw = script.string

            if not raw:
                continue

            data = json.loads(
                raw.strip()
            )

            product = find_product_json(
                data
            )

            if product:
                return product

        except Exception:
            continue

    return None


# =========================================================
# PRICE FROM PRODUCT JSON
# =========================================================

def extract_offer_price(product):

    offers = product.get(
        "offers"
    )

    if not offers:
        return ""


    if isinstance(offers, list):

        if not offers:
            return ""

        offers = offers[0]


    if isinstance(offers, dict):

        price = (
            offers.get("price")
            or
            offers.get("lowPrice")
            or
            offers.get("highPrice")
        )

        if price is not None:
            return str(price)


    return ""


# =========================================================
# IMAGE FROM PRODUCT JSON
# =========================================================

def extract_product_image(product):

    image = product.get(
        "image"
    )

    if isinstance(image, str):
        return image


    if isinstance(image, list):

        if image:

            first = image[0]

            if isinstance(first, str):
                return first

            if isinstance(first, dict):

                return (
                    first.get("url")
                    or
                    first.get("contentUrl")
                    or
                    ""
                )


    if isinstance(image, dict):

        return (
            image.get("url")
            or
            image.get("contentUrl")
            or
            ""
        )


    return ""


# =========================================================
# BASIC EMBEDDED JSON FALLBACK
# =========================================================

def extract_embedded_product_data(
    html,
    result
):

    # Some ecommerce sites put product information
    # inside JavaScript rather than normal HTML.

    patterns = {

        "name": [
            r'"productName"\s*:\s*"([^"]+)"',
            r'"name"\s*:\s*"([^"]+)"'
        ],

        "price": [
            r'"discountedPrice"\s*:\s*([0-9.]+)',
            r'"sellingPrice"\s*:\s*([0-9.]+)',
            r'"price"\s*:\s*([0-9.]+)'
        ],

        "image": [
            r'"imageURL"\s*:\s*"([^"]+)"',
            r'"imageUrl"\s*:\s*"([^"]+)"',
            r'"image"\s*:\s*"([^"]+\.(?:jpg|jpeg|png|webp)[^"]*)"'
        ]
    }


    for field, field_patterns in patterns.items():

        if result.get(field):
            continue

        for pattern in field_patterns:

            match = re.search(
                pattern,
                html,
                flags=re.IGNORECASE
            )

            if match:

                value = match.group(1)

                # Handle JSON escaped URLs
                value = value.replace(
                    "\\/",
                    "/"
                )

                result[field] = value

                break


# =========================================================
# MAIN IMPORT FUNCTION
# =========================================================

def import_product(url):

    result = {

        "success": False,

        "name": "",

        "price": "",

        "image": "",

        "store":
            detect_store(url),

        "url":
            url,

        "error": ""
    }


    headers = {

        "User-Agent": (
            "Mozilla/5.0 "
            "(Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 "
            "(KHTML, like Gecko) "
            "Chrome/142.0.0.0 "
            "Safari/537.36"
        ),

        "Accept":
            "text/html,application/xhtml+xml,"
            "application/xml;q=0.9,"
            "image/avif,image/webp,*/*;q=0.8",

        "Accept-Language":
            "en-IN,en-US;q=0.9,en;q=0.8",

        "Cache-Control":
            "no-cache"
    }


    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=20,
            allow_redirects=True
        )


        if not response.ok:

            result["error"] = (
                f"Store returned "
                f"HTTP {response.status_code}."
            )

            return result


        page_html = response.text


        soup = BeautifulSoup(
            page_html,
            "html.parser"
        )


        # =================================================
        # METHOD 1 — OPEN GRAPH
        # =================================================

        result["name"] = (
            get_meta(
                soup,
                property_name="og:title"
            )
            or
            get_meta(
                soup,
                name="twitter:title"
            )
            or
            ""
        )


        result["image"] = (
            get_meta(
                soup,
                property_name="og:image"
            )
            or
            get_meta(
                soup,
                name="twitter:image"
            )
            or
            ""
        )


        result["price"] = (
            get_meta(
                soup,
                property_name=
                    "product:price:amount"
            )
            or
            get_meta(
                soup,
                property_name=
                    "og:price:amount"
            )
            or
            ""
        )


        # =================================================
        # METHOD 2 — JSON-LD
        # =================================================

        product = extract_json_ld(
            soup
        )


        if product:

            if not result["name"]:

                result["name"] = str(
                    product.get(
                        "name",
                        ""
                    )
                )


            if not result["image"]:

                result["image"] = (
                    extract_product_image(
                        product
                    )
                )


            if not result["price"]:

                result["price"] = (
                    extract_offer_price(
                        product
                    )
                )


        # =================================================
        # METHOD 3 — EMBEDDED JAVASCRIPT
        # =================================================

        extract_embedded_product_data(
            page_html,
            result
        )


        # =================================================
        # CLEAN VALUES
        # =================================================

        for field in [
            "name",
            "price",
            "image"
        ]:

            value = result.get(
                field,
                ""
            )

            if value:

                result[field] = (
                    str(value)
                    .strip()
                )


        # =================================================
        # RESULT
        # =================================================

        if (
            result["name"]
            or
            result["image"]
        ):

            result["success"] = True


        else:

            result["error"] = (
                "The store did not expose "
                "product information to FitCheck."
            )


        return result


    except requests.RequestException as error:

        result["error"] = (
            f"Connection error: {error}"
        )

        return result


    except Exception as error:

        result["error"] = (
            f"Import error: {error}"
        )

        return result