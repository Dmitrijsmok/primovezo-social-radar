"""Cheap local language checks that keep foreign posts away from the classifier."""

from __future__ import annotations

import re

_LATVIAN_LETTERS = frozenset("āēīūģķļņ")
_FOLD_LATVIAN = str.maketrans("āčēģīķļņšūž", "acegiklnsuz")
_WORD = re.compile(r"[^\W\d_]+")

# Latvian words as typed without diacritics, leaving out ones that are also
# common in English, Spanish, Portuguese or French ("ir", "ar", "un", "no").
_LATVIAN_MARKERS = frozenset(
    """
    vai uz kas kur tikai nav jau lai ari vel pec lidz loti kapec tapec tomer kaut
    esmu esam esat biju bija varu varat nevaru gribu negribu vajag ludzu paldies sveiki labdien
    kads kada kadu kadi kuru kurs kura kuri cik jums manu savu daudz neviens tiesam labak labi
    slikti dargs dargi tagad sodien gads gadu laiks cilveki draugi jautajums
    iesakiet iesakat iesaku ieteikt ieteikumi ieteikums mekleju meklejam izveidot veidot
    taisit pardod pardodu tirgot pirkt maksat izmaksas piegade piegadi klientiem
    veikals veikalu veikala veikali veikalam veikalos
    internetveikals internetveikalu internetveikala
    majaslapa majaslapu majaslapas uznemums uznemuma uznemumu
    latvija latvijas latvijai latviesu latviski
    """.split()
)


def looks_latvian(text: str | None) -> bool:
    """Return True when a post is plausibly written in Latvian.

    Permissive on purpose: it only discards posts with no Latvian signal at all.
    The lead classifier still makes the final language decision.
    """
    if not text:
        return False
    lowered = text.casefold()
    if not _LATVIAN_LETTERS.isdisjoint(lowered):
        return True
    words = {word.translate(_FOLD_LATVIAN) for word in _WORD.findall(lowered)}
    return len(_LATVIAN_MARKERS & words) >= 2
