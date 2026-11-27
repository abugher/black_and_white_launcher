#!/usr/bin/python3
#
# This was a collaboration with a search assistant.  Watch for hallucinations, poison pills, etc.

from pathlib import Path

TARGETS = [
    Path("Scripts/InfoScript2.txt"),
    Path("CreatureIsle/Scripts/InfoScript2.txt"),
]

general_paragraphs = [
    "When a wonder is completed, belief will increase, expanding your influence.  The wonder also directly expands your influence.",
    "Building a wonder requires seven scaffolds.  The type of a wonder depends on the culture of the village that made the scaffolds.",
    "The size of a wonder depends on the belief of the village where it is built.  Building near an artifact increases the size of a wonder.  The effects of a wonder scale with its size, but so does its cost in wood.",
    "Any more wonders will add to belief, influence, and any other effects.  If a wonder is destroyed, influence and effects are lost, but belief is kept.",
]

VERBOSE_HELP_LINES = [
    "If a creature starts a wonder build site, the type is determined by the village.",
]

culture_lines = [
    (
        "HELP_TEXT_DYK_78",
        "HELP_TEXT_QUESTION_CELTIC_WONDER_01",
        "The Celtic Henge wonder boosts wood from Forest, boosts Storm, and promotes Water to Increase in one village.",
    ),
    (
        "HELP_TEXT_DYK_79",
        "HELP_TEXT_QUESTION_AZTEC_WONDER_01",
        "The Aztec Sun Temple wonder boosts Megablast, Lightning, and all Fireball miracles, boosts prayer power, and promotes Fireball to Increase in one village, but increases all villagers' need for food and healing.",
    ),
    (
        "HELP_TEXT_DYK_80",
        "HELP_TEXT_QUESTION_JAPANESE_WONDER_01",
        "The Japanese Temple wonder boosts Healing, boosts villagers' birth rate, and reduces all villagers' appetite.",
    ),
    (
        "HELP_TEXT_DYK_81",
        "HELP_TEXT_QUESTION_INDIAN_WONDER_01",
        "The Indian wonder boosts Lightning, all villagers' speed, and villagers' birth rate.",
    ),
    (
        "HELP_TEXT_DYK_82",
        "HELP_TEXT_QUESTION_EGYPTIAN_WONDER_01",
        "The Egyptian wonder boosts Winged Creatures, lowers the cost of Teleport, and reduces damage to your creature.",
    ),
    (
        "HELP_TEXT_DYK_83",
        "HELP_TEXT_QUESTION_GREEK_WONDER_01",
        "The Greek Acropolis wonder boosts Wild Beasts and villagers' birth rate.",
    ),
    (
        "HELP_TEXT_DYK_84",
        "HELP_TEXT_QUESTION_NORSE_WONDER_01",
        "The Norse Temple wonder boosts Food, Wood, Water, and Strengthen Creature, boosts food from fields and fish, and reduces the wood cost of all buildings.",
    ),
    (
        "HELP_TEXT_DYK_85",
        "HELP_TEXT_QUESTION_TIBETAN_WONDER_01",
        "The Tibetan Temple wonder boosts Winged Creatures, boosts belief gains, and reduces the cost of Physical and Spiritual Shield.",
    ),
]


def build_replacements() -> dict[str, str]:
    general_block = "\\n\\n".join(general_paragraphs)
    replacements: dict[str, str] = {}
    for dyk_key, f1_key, desc in culture_lines:
        replacements[dyk_key] = f"{desc}\\n\\n{general_block}"
        replacements[f1_key] = desc
    return replacements


def patch_file(path: Path, replacements: dict[str, str]) -> None:
    if not path.exists():
        print(f"Skipping missing file: {path}")
        return

    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xff\xfe")
    body = raw[2:] if has_bom else raw
    text = body.decode("utf-16le")
    newline = "\r\n" if "\r\n" in text else "\n"

    lines = text.split(newline)
    updated_keys: set[str] = set()

    for idx, line in enumerate(lines):
        for key, new_text in replacements.items():
            token = f'"{key}", "'
            if token in line and line.endswith('")'):
                prefix = line.split(token, 1)[0] + token
                lines[idx] = f'{prefix}{new_text}")'
                updated_keys.add(key)
                break

    out_bytes = newline.join(lines).encode("utf-16le")
    if has_bom:
        out_bytes = b"\xff\xfe" + out_bytes
    path.write_bytes(out_bytes)
    print(f"[{path}] Patched {len(updated_keys)}/{len(replacements)} entries")


def main() -> None:
    replacements = build_replacements()
    for target in TARGETS:
        patch_file(target, replacements)


if __name__ == "__main__":
    main()
