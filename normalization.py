"""Unit normalization adapted from the product image experiments."""

import re
entity_unit_map = {
    'width': ['centimetre', 'foot', 'inch', 'metre', 'millimetre', 'yard'],
    'depth': ['centimetre', 'foot', 'inch', 'metre', 'millimetre', 'yard'],
    'height': ['centimetre', 'foot', 'inch', 'metre', 'millimetre', 'yard'],
    'item_weight': ['gram', 'kilogram', 'ounce', 'pound', 'microgram', 'milligram', 'ton'],
    'maximum_weight_recommendation': ['gram', 'kilogram', 'ounce', 'pound', 'microgram', 'milligram', 'ton'],
    'voltage': ['volt', 'kilovolt', 'millivolt'],
    'wattage': ['watt', 'kilowatt'],
    'item_volume': ['litre', 'millilitre', 'centilitre', 'decilitre', 'microlitre',
                    'gallon', 'fluid ounce', 'pint', 'quart', 'cup', 'cubic foot', 'cubic inch']
}
allowed_units = {unit for entity in entity_unit_map for unit in entity_unit_map[entity]}

conversion_dict = {
    # ---------------------------------------------------------------
    # Multi-character units (longest first to prevent partial matches)
    # ---------------------------------------------------------------
    # Length/Distance
    r'(?<=\d)\s*cubic in\b': ' cubic inch',
    r'(?<=\d)\s*cubic ft\b': ' cubic foot',
    r'(?<=\d)\s*millimetre\b': ' millimetre',  # Explicit full-word matches
    r'(?<=\d)\s*centimetre\b': ' centimetre',
    r'(?<=\d)\s*imp gal\b': ' imperial gallon',
    r'(?<=\d)\s*fl oz\b': ' fluid ounce',
    r'(?<=\d)\s*mm\b': ' millimetre',
    r'(?<=\d)\s*cm\b': ' centimetre',
    r'(?<=\d)\s*ft\b': ' foot',
    r'(?<=\d)\s*yd\b': ' yard',
    r'(?<=\d)\s*in\b': ' inch',
    r'(?<=\d)\s*inch\b': ' inch',
    r'(?<=\d)\s*"': ' inch',
    r'(?i)(?<=\d)\s*kgs?\b': ' kilogram',  # Handles KG/Kgs/kgs
    r'(?i)(?<=\d)\s*lbs?\b': ' pound',     # Handles LB/Lbs/lbs
    r'(?i)inches\b': ' inch',
    # Weight/Mass
    r'(?<=\d)\s*kilogram\b': ' kilogram',
    r'(?<=\d)\s*milligram\b': ' milligram',
    r'(?<=\d)\s*microgram\b': ' microgram',
    r'(?<=\d)\s*kg\b': ' kilogram',
    r'(?<=\d)\s*mg\b': ' milligram',
    r'(?<=\d)\s*µg\b': ' microgram',
    r'(?<=\d)\s*oz\b': ' ounce',
    r'(?<=\d)\s*lb\b': ' pound',

    # Voltage
    r'(?<=\d)\s*([vV])\b': ' volt',
    r'(?<=\d)\s*kilovolt\b': ' kilovolt',
    r'(?<=\d)\s*millivolt\b': ' millivolt',
    r'(?<=\d)\s*kV\b': ' kilovolt',
    r'(?<=\d)\s*mV\b': ' millivolt',



    # Wattage
    r'(?<=\d)\s*kilowatt\b': ' kilowatt',
    r'(?<=\d)\s*kW\b': ' kilowatt',
    r'(?<=\d)\s*W\b': ' watt',

    # Volume
    r'(?<=\d)\s*microlitre\b': ' microlitre',
    r'(?<=\d)\s*millilitre\b': ' millilitre',
    r'(?<=\d)\s*centilitre\b': ' centilitre',
    r'(?<=\d)\s*decilitre\b': ' decilitre',
    r'(?<=\d)\s*µl\b': ' microlitre',
    r'(?<=\d)\s*ml\b': ' millilitre',
    r'(?<=\d)\s*cl\b': ' centilitre',
    r'(?<=\d)\s*dl\b': ' decilitre',
    r'(?<=\d)\s*gal\b': ' gallon',
    r'(?<=\d)\s*pint\b': ' pint',
    r'(?<=\d)\s*quart\b': ' quart',
    r'(?<=\d)\s*cup\b': ' cup',

    # ---------------------------------------------------------------
    # Single-character units (handle last to prevent conflicts)
    # ---------------------------------------------------------------
    # Length/Distance
    r'(?<=\d)\s*m\b': ' metre',  # Only matches when preceded by digit

    # Weight/Mass
    r'(?<=\d)\s*g\b': ' gram',
    r'(?<=\d)\s*ton\b': ' ton',

    # Volume
    r'(?<=\d)\s*l\b': ' litre',
}


def normalize_response(response, entity_name, entity_unit_map, conversion_dict):
    # Handle ranges (e.g., 175-265V)
    range_match = re.search(r'(\d+\.?\d*)\s*[-–—]\s*(\d+\.?\d*)', response)
    if range_match:
        val1, val2 = range_match.groups()
        unit = extract_unit(response, entity_name, conversion_dict)
        return f"[{float(val1):.2f}, {float(val2):.2f}] {unit}"

    # Extract exact numeric value
    value_match = re.search(r'(\d+\.?\d*)', response.replace(',', ''))
    value_str = value_match.group(1) if value_match else None

    # Normalize units with priority
    normalized_response = response
    ordered_patterns = sorted(conversion_dict.keys(), key=lambda x: (-len(x), x))
    for pattern in ordered_patterns:
        normalized_response = re.sub(pattern, conversion_dict[pattern], normalized_response)

    normalized_response = normalized_response.lower()

    # Extract valid units
    valid_units = entity_unit_map[entity_name]
    found_units = [unit for unit in valid_units if re.search(rf'\b{re.escape(unit)}\b', normalized_response)]

    # Format output
    if value_str:
        # Preserve original decimal precision
        formatted_value = f"{float(value_str):.2f}".rstrip('0').rstrip('.') if '.' in value_str else f"{value_str}.0"
        unit = found_units[0] if found_units else valid_units[0]
        return f"{formatted_value} {unit}"

    return f"0.0 {valid_units[0]}"


def extract_unit(text, entity_name, conversion_dict):
    # Helper function for range handling
    temp_text = text
    for pattern in conversion_dict:
        if re.search(pattern, temp_text):
            return conversion_dict[pattern].strip()
    return entity_unit_map[entity_name][0]
